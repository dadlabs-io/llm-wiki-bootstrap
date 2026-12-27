# /wiki-cycle — reference

Read on demand: the scratchpad template when a run creates one, the other sections when a step points here. `SKILL.md` holds the steps; this file holds the detail they need only sometimes.

## The scratchpad

Created at Step 0 as `<run-folder>/scratchpad.md` and updated after every phase; `--resume <cycle_id>` continues from the last phase marked `done`. One section per phase the run's mode includes (the mode table in `SKILL.md`); a phase outside the mode is listed once as `skipped (mode)`.

```markdown
# Cycle Run — <date>

**Status**: in_progress | completed | interrupted
**Started**: <timestamp>
**Topic**: <notebook>
**Cycle**: <cycle_id> (<mode>[, <modifiers>])

## Run config
- Mode: <mode and flags>
- Triggered by: user / cron / resume
- This session reads as: <reader name from wiki-triage.py buckets>
- Models (Step 0's `models` lines): ingest workers <m> · checker <m> · semantic lint <m> · lint fixes <m> · synthesis <m>
- Promote (Step 0's `promote` line): wait for the user | automatic (confirm_before_promote, from <where>)
- Unfinished earlier runs (Step 0's `unfinished` lines): none | <cycle_id> (<why>), ...

## Phase log

### Phase 1.0: Drive-fetch
- **Status**: pending | running | done | skipped (<why>)
- **Unique URLs**: N · **Queued**: N (failed N) · **Moved to `_completed/<cycle_id>/`**: N (failed N)

### Phase 1: Discover
- **Status**: … · **Candidates**: N after dedup · **Checklist**: _inbox/discovered/<date>-discovery.md

### Phase 1.1: Email-fetch
- **Status**: … · **Emails**: N · **Candidates**: N (full-text N) · **Known**: N · **Recommended**: N · **Review file**: written

### Phase 1.5: Human review #1
- **Discovery**: **Approved** N · **Rejected** N · **Deferred** N
- **Email**: **Approved** N of N · **Queued** N · **Archived to the done label** N

### Phase 1.7: Triage
- **Status**: … · **Routed**: N (per folder: …) · **Raws captured for other readers**: N · **Readers told**: …

### Phase 1.8: Pages no fetcher can get
- **Status**: … · **Left in their buckets, listed under Save as PDF**: N (paywall N, login N, blocked N)

### Phase 2: Ingest
- **Status**: … · **Index**: re-indexed (`--reindex` exit N) · **Items**: N · **Workers**: N (model) · **YouTube**: N, on worker K
- **Completed**: <slug> → <folder> (scores) … · **Failed**: <item> — <reason>

### Phase 2.5: Dequeue + staging check
### Phase 2.6: Checker
- **Status**: … · **Checked**: N (pass N, fix N) · **Corrected**: N · **Held for the user**: N

### Phase 3: Integration scripts, then the mechanical lint
- **Status**: … · **Backlinks**: +N -N · **Lint**: broken N · orphans N · backlink blocks out of step N
### Phase 4: Semantic lint (scope N: added or revised since <cut-off> + N staged)
### Phase 5: Fix lint issues
### Phase 5.5: Promote
- **Status**: done (N promoted, N held by the checker) | skipped (confirm_before_promote: true; N staged for the user)
### Phase 6: Claims (scope N)
### Phase 6.5: Best-practices synthesis
### Phase 7: Refresh scan
### Phase 7.5: Review page data
- **Status**: … · **Rows**: N (ingested N)
### Phase 8: Report
### Phase 8.5: Review page
- **Status**: … · **Built**: yes | no (<why>) · **Published**: <link> | no (<why>)
### Phase 9: Commit
- **Status**: pending

## Decisions log
- <timestamp> — <decision and why>

## Unresolved for next run
- <follow-ups>
```

## Cycle id and run folder

`cycle_id` is `<YYYY-MM-DD>-<NN>`: the local date (`today_label()`), and `NN` the next unused number in `_inbox/reports/<date>/` (`01` first). Everything a run writes lives in `_inbox/reports/<date>/<cycle_id>/`: the scratchpad, each step's `<step>.json` + `<step>.md` (the [cycle step return format]({{TOOLSET_DIR}}/wiki/best-practices/framework/cycle-step-return-format.md); the JSON is authoritative), the scope files, `fallbacks.txt` (the steps that left their expected tool path, one line each; the rule is in `SKILL.md`), the checker reports under `checker/`, and `<cycle_id>-run-cycle-report.md` + `.json`.

## Step 1.0 — Drive-fetch, in detail

The folder names come from `.claude/wiki-config.json`: `<parent>` is `drive.parent_folder` (default `__FOR CLAUDE`), `<subfolder>` is `drive.subfolder` (default the notebook name). OAuth reads the client secrets from `~/.config/wiki-cycle/client_secrets.json` unless `--client-secrets` or `WIKI_DRIVE_CLIENT_SECRETS` says otherwise.

- Files whose URLs queue are **moved** to `<parent>/<subfolder>/_completed/<cycle_id>/` (created if missing; the scan folder itself must exist). Files whose queueing failed stay where they are, for a retry next cycle. A URL already in the wiki is reported, not queued, and its file is archived with the rest.
- **Files, not just links** (2026-10-05): a PDF (through `wiki-fetch-pdf.py`), a Word / PowerPoint / Excel / EPUB / Outlook file or a Google Slides/Sheets deck (MarkItDown; the original kept beside the raw), and an image (saved; its raw tells the ingest to read it) are saved under `raw/` and queued with `raw_path`, their Drive link as the source. A text file with no link and any other type are left in Drive and listed in the report's "Left in Drive" and the JSON's `deferred` with the reason; the summary counts `files_found`, `files_queued`, `files_left`.
- The first run with `--move-handled` asks for OAuth again, once, to widen the scope from read-only to full Drive (it re-parents files).
- `--out <run-folder>/drive-fetch.md` writes the report and, beside it, `drive-fetch.json` in the step contract's shape (since 2026-09-24; before that the orchestrator wrote the JSON by hand). The scratchpad's counts come from its `summary`.
- **Offline**: `--from-dir <folder>` (or `$WIKI_DRIVE_FROM_DIR`) reads `<folder>/<parent>/<subfolder>/` on disk instead of Drive, with no sign-in; handled files move to its `_completed/` (the skill test's Drive case does).

## Step 1.1 — Email-fetch, in detail

The labels come from `.claude/wiki-config.json`: `email.label` (default `...wiki-inbox`) and `email.done_label` (default `...wiki-inbox/read`), beside the `drive` block. Both must exist in Gmail; a missing one is exit 2.

- **Sign-in**: the Gmail API with the `gmail.modify` scope (read the label, move emails between labels), cached at `~/.config/wiki-cycle/gmail-token.json`. The OAuth client is the Drive one: `--client-secrets`, `WIKI_GMAIL_CLIENT_SECRETS`, `~/.config/wiki-cycle/client_secrets.json`, or the client recorded in the Drive token. Its Google Cloud project needs the Gmail API enabled. `wiki-fetch-gmail.py auth` runs the one-time browser sign-in, then one Gmail call, and reports `label_found` / `done_label_found`. A refused Gmail call (the API not enabled, a revoked token) is one `error:` line and exit 3, like a failed sign-in: report it and carry on without email.
- **What counts as a candidate**: each article link. Tracking redirects are followed to the article (HubSpot's `/e3t/` tracker, which Towards Data Science uses, through the redirecting link inside its JavaScript page; at most two trackers per host at once, and a rate limit waited out twice, then the link is deferred with the reason, never worked around), tracking parameters stripped (Medium's `source=` too), and footer, account, app-store, image, home-page, social-profile (Mastodon, Threads and Bluesky included) and author, tag or category links dropped (an X post, an Instagram post, a Threads or Bluesky post or a LinkedIn article stays). A tracker that cannot be followed is listed under Deferred with its reason, not offered. An email of 700+ words with few links is a full-text newsletter: the email itself is one candidate, at its "view online" address. The email's own "view online" link is never a separate candidate.
- **Known**: a link whose canonical form is already a `source_url` in the wiki or staged, or a `source:` in `pending/`, `done/` or an intake bucket, is listed under Skipped and not offered.
- **Order**: `fetch` (lists, writes nothing to Gmail) → the session's `email-review.json` → `queue` (needs a decision for every candidate) → `archive` (needs `queue` to have run, even `--approve none`; moves each email to the done label and marks it read; an email deleted since the fetch, a 404, is recorded under `gone_ids`, not as a failure). A run interrupted before `archive` leaves the emails in the label; the next run lists them again, and the already-queued links show as known.
- **Offline**: `--from-dir <folder of .eml>` and `--resolve-map <json>` run it without Gmail or the network (the script's test does).

## Which notebook a cycle runs against

The one `<cwd>/.claude/wiki-config.json` names (`notebook` + `registry`), resolved by `_wiki_config.py`; a notebook's root is `notebooks[<name>].root` in `linked-notebooks.json`, relative to that file, and `_inbox/` and `raw/` sit beside its `wiki/`. `/wiki-cycle <notebook>` targets another registered notebook: every script gets `--topic <notebook>`, never `--vault` (a legacy in-project wiki without a registry is the one exception). `--all-topics` iterates `_wiki_config.list_topics()` and runs the mode once per notebook.

## Morning review, after an unattended run

The user asks "what did we load?" or "morning report": show the run's report (`/wiki-report` reads the step JSONs), then `/wiki-promote --review` for the staged entries (approve → `wiki/`, reject → `_inbox/rejected/`), including any the checker held with its report beside it. This is human review #2: the cycle did the work, the morning is the approval pass.

## Publishing the review page

Step 8.5, after the page is built. The artifact tools are the session's own (`guide`, `list_artifacts`, `publish_files`, `declare_capabilities`, `read_declaration`, `db_list`); a session may have none.

1. **Look first**, so a run never gets a second artifact: take the suffix from the built `review-page.html`'s own `<title>`, the text after its last ` — ` as displayed (`&amp;` is `&`). The build puts the notebook's folder name (for an in-project `llm-wiki`, the project folder's name, a space and `llm-wiki`) and the run id there, and that name may not be the one you call the notebook. Call `list_artifacts` with that suffix as the `query`; the query matches part of a title, so this one query is enough. A match whose title ends with ` — <that suffix>`, whatever stands before it, so that an edited template still finds it, means it was published and the link was not recorded: record that link, declare `{db:{}}` if it is not declared, and publish nothing. If this call fails, publish nothing and treat it as a failed publish.
2. **Publish**: the tools' `guide` first (and `describe_capabilities`, for the page's `db`), then copy `review-page.html` unchanged into a subfolder `<notebook>-<cycle_id>` of your session's scratch folder (`publish_files` may refuse the run folder) and publish that copy with `publish_files` as a private artifact. A copy that fails means the page is not published. Write the link, alone on one line, to `<run-folder>/review-page-url.txt` at once, then declare `{db:{}}`, which lets the page save the user's marks.
3. **Report**: add one line to ⚠️ Needs you, `Review page: <link> (open to discuss: "go through the <notebook> ingest review")`.

**Not published** (no artifact tool, or the look, the copy or the publish fails):
1. Add to `fallbacks.txt` (write its header line first if the file is missing), and to the Decisions log, `Step 8.5 | publish the review page as a private artifact | the built file only | <why>`.
2. Edit the report: the line in its Fallbacks section, in that section's own form (it then no longer reads `none`), and in ⚠️ Needs you `Review page not published: <full path of review-page.html>; marks typed into it do not save.`
3. Run the build command again, so the file holds the corrected report.

**Published but `db` not declared** (declaring it failed): the link stays recorded. Add `Step 8.5 | declare the page's db | the published page without it | <why>` to `fallbacks.txt`, the Decisions log and the report's Fallbacks section, there in that section's own form (it then no longer reads `none`). In ⚠️ Needs you, `Review page: <link>; marks typed into it will not save.` takes the place of any other line about the page. When this session has just published the page (a first publish or a rebuild), its copy of the report is now out of date: run the build command again and send the page to the same link, with `publish_files`, the artifact's `slug` and `base_version`, from a fresh scratch copy. A later resume that finds or declares `db` puts step 3's plain link line back in its place.

**`db` could not be checked** (`read_declaration` fails, or the session has no artifact tool): the link stays recorded, and this line replaces its link line in ⚠️ Needs you: `Review page: <link> (open to discuss: "go through the <notebook> ingest review"); could not check whether marks save on this page.` Add `Step 8.5 | read the review page's db declaration | the recorded link, unchecked | <why>` to `fallbacks.txt` (write its header line first if the file is missing), the Decisions log and the report's Fallbacks section. Build nothing. A later resume that finds or declares `db` puts step 3's plain link line back in its place.

## Post-ingest discussion

The user asks to go through the ingest review. Start no cycle and make no run folder.

**Which notebook**, the first that applies:
1. the one the user names;
2. the one whose cycle ran in this session;
3. the notebook `/wiki-cycle` uses with no name;
4. when that notebook has no run with a page, or none resolves: the run with a page, across every notebook `list_topics()` (in the scripts' `_wiki_config.py`) returns, whose run folder was modified last. A tie: name both and ask.

**The run**: the one named, else that notebook's latest run folder under `_inbox/reports/` holding `review-page.html`. No registered notebook has one: say so and stop.

**The talk**:
- The first message names the notebook and the run id.
- Rows go in `review-page-order.txt`'s order, one per message, then wait: what we learned (read the entry: `wiki/`, `_inbox/proposed/` or `_inbox/rejected/`) and what to incorporate, shaped by the user's mark and note on that row.
- Marks: `db_list` on the artifact recorded in `review-page-url.txt`, collection `answers`, one document per row under its slug. When they cannot be read (no tool, or the call fails), say so and ask for them; never treat the rows as unanswered.
- A page never published: publish the built file first, as above.
- A card, a handoff or any other action a choice asks for is done only on the user's go.
- No mark, "go" or other yes here releases a promotion hold. For a row in `_inbox/proposed/`, run `wiki-promote.py --topic <notebook> --check --slug <slug>`: an error or `NOTE unsure:` line means held, and why (a checker hold: read its report). Say so. A doubted or fake-looking repo is released only by a yes to `<the doubt>. Promote anyway? (yes / no)`, asked alone in its own message (a fake-looking one after Step 9's talk); carry out the yes or the no as `SKILL.md` Step 9 says. Other holds are released only by fixing what the check names (then check again). `discussion.md` records a row still held, and why.
- At the end, write `<run-folder>/discussion.md`: each row's title, answer, note and outcome. Stopped part way: the rows talked through, and the rest named. Then one follow-up commit of that notebook's path only.

**Rebuild** (when the user asks, for example after editing the template): run Step 8.5's build command again.
- Any exit but 0: leave the published page as it is and say why, with the script's last line.
- A recorded link: `read_declaration`, then `publish_files` with that artifact's `slug` and `base_version`, from a fresh scratch copy as in "Publishing the review page", then check `db` is still declared, declaring it if not (when the declare fails, follow **Published but `db` not declared**; when the check itself cannot be made, say you could not check whether marks save on this page). Never a new artifact.
- It cannot be published (no artifact tool, or the copy or the publish fails): the file is rebuilt and the link unchanged; say the published copy is the old one and that its row numbers may differ (name rows by title).
- The recorded artifact no longer exists: say so and ask before publishing a new one.
- Then one follow-up commit of that notebook's path only.

## Parallel work

| Task | At once | Split by |
|---|---|---|
| Email judging (Step 1.1) | above ~100 candidates: 1 agent per ~100, up to 4 | by email, so each agent holds whole emails: it gets the notebook's scope, its emails' text under `email/` and their candidate numbers, and returns a decision and a reason for each; the session merges them into `email-review.json`, and `queue` refuses a candidate left undecided |
| Ingest | up to 4 workers | items; every YouTube item of a batch with more than one on the same worker |
| Checker | up to 4 | one staged entry each (read-only; no GPU) |
| Semantic lint | 1 agent per ~100 entries in scope, up to 4 | a partition of the scope balanced by file count, chosen per run |
| Lint fixes | up to 3 | fix category |
| Claims (Step 6) | 1 agent per ~100 entries in scope, up to 4 | the scope file balanced by count; each agent gets a block of claim ids (agent 1 from the index's max + 1, agent 2 from max + 2001, ...) so its `agrees_with` links survive the merge; the session appends every part to the index, then runs `wiki-claims-corroborate.py` once |

Ingest workers share three GPU slots for their searches (`wiki-qmd-query.py`); waiting is expected. A keyword machine (no GPU) has no slots: its searches are keyword-only and do not wait. Spawn every helper **unnamed** (no `name`, no `team_name`): with agent teams enabled a named spawn becomes a teammate whose report never comes back (found by agent-builder, 2026-09-21).

## History behind the rules

- **Staged entries before Steps 6 and 6.5** (2026-07-11, cycle 2026-07-10-01): claims and synthesis read `wiki/`, but ingest stages to `_inbox/proposed/`. Synthesis agents cross-linked staged entries by paths that did not exist yet: 7 broken links, found several steps later. Hence Step 5.5 promotes before them, and claims and synthesis never read a staged entry.
- **Promotion follows the notebook's setting** (task #184, 2026-10-19): until then the cycle never read `confirm_before_promote`: `--full` promoted every entry the checker did not hold, though agentic-design asks for each one first, and every other mode staged everything, though five notebooks say promote without asking. Step 0 reads it with `wiki-cycle-scope.py promote`, and Step 5.5 runs in every mode that ingests only when it is false.
- **Link normaliser before the mechanical lint** when entries were promoted in-cycle: ingest workers write bare-slug links by contract, and until `wiki-fix-links.py` ran end to end every cycle had about 50 broken links fixed by hand.
- **The backlink rebuild before the lint** (task #240, lesson #11, 2026-11-14): on 2026-08-01 the backlink script wrote one fixed list onto 25+ files and nothing compared a block with the real links. The lint now does, and since the old Step 3.5 rebuild ran after the lint, every link added since the last rebuild showed as missing; so Step 3 rebuilds first and lints once (Mark: one run is enough), and Steps 5.5 and 5.6 do the same.
- **Dequeue after ingest** (cycles 2026-07-01 and 07-02, 61 stale items each): the staged batch path never moved queue tickets, so every later cycle reconciled them by hand. `wiki-dequeue.py` matches by source URL and is idempotent.
- **Staging check after ingest** (cycle 2026-09-14-01): a worker's receipt said every sidecar conformed while one had invalid JSON; `wiki-promote.py --check` is the check, not the receipt.
- **Re-index before ingest and on every promotion** (cycle 2026-10-05-02): no step rebuilt the search index, so the workers searched one 12 days stale and one drafted a whole entry before the filer's dedup found the original. `wiki-qmd-query.py --reindex` runs before Step 2, and `wiki-promote.py` runs it after each promotion.
- **Email judging split by email** (cycle 2026-10-05-01): 24 emails gave 353 candidates, more than one session judges well; four agents judged slices and the session merged them by hand, three decisions corrected. The Parallel work row writes that down.
- **The cycle's 2026-09-23 live run** (`2026-09-23-01`) found the gaps this version closes: no triage step, a Drive and a lint step whose JSON the orchestrator wrote by hand, a semantic lint scoped to "every entry" (1,284 files, ~3.2M tokens), workers told to write `update.json`, no place for browser capture, parallel YouTube fetches hitting 429s, and `--ingest-only` read two ways by two models (the 2026-09-24 baseline).
