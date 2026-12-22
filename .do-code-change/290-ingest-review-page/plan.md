# Plan — #290: `/wiki-cycle` builds an ingest review page and talks it through

Classification: **vertical slice** (one feature: a page built from a run, marked by Mark, read back). One change, no
split: the discussion reads what the page step writes. Size: full (`checkpoints.md`).

## Problem Statement

After a cycle there is only the Markdown report. Mark wants a page summarising what was ingested and what we think each
source applies to, which he can mark and then talk through. The #280 templates exist, but nothing builds them, nothing
saves, and their wording is for an approval page.

## Solution

At the end of a run that ingested something, the cycle session writes the page's words into one data file in the run
folder, a new small script fills the user's layout with them, and the session publishes the result as a private
artifact. Marks save in the artifact's database. A new "post-ingest discussion" section of `/wiki-cycle` reads them back
and goes through every row, one per message.

Order at the end of a run: **write the data file** (Step 7.5, before the report's cost mark) → write the report (Step 8)
→ build the page → publish → declare `db` → record the link → add the link line to the report (Step 8.5) → commit. The
page embeds the report and the report names the page, so the copy of the report inside the page lacks only the line
about itself.

The data lives with the artifact, not with a version of it, so **a rebuilt page published as a new version of the same
artifact keeps its marks**. A resumed run with a recorded link does not republish on its own. When Mark asks for a
rebuild (for example after he tweaks the template), the session rebuilds and publishes a new version of the recorded
artifact (`publish_version` with `base_version`), never a new artifact.

## Implementation Decisions

- **The script holds no wording and no row design.** It reads only `layout:` from `ingest-review.md`; it fills the
  `%NAME%` blanks the layout has and the `%C:<role>%` colours, and passes every row field through untouched. A new row
  field is an edit to the template and the layout only.
- **Command:** `wiki-review-page.py --topic <nb> --run-folder <rf> --templates <dir>`. The skill passes
  `{{TOOLSET_DIR}}/wiki/best-practices/local` as `<dir>`. Exit 0 built; 2 refused (one line naming the cause, nothing
  written); 1 a write failed (the file named).
- **Input** `<rf>/review-page-data.txt`, JSON in a `.txt` file (every `*.json` in a run folder is read as a step
  result):
  ```json
  {"blanks": {"PROJECT": "...", "TITLE": "...", "EXTRA": ""},
   "figs": [{"v": 3, "l": "ingested", "hot": 1}],
   "rows": [{"slug": "...", "line": "...", "sub": "...", "st": "...", "w": 1,
             "pick": "...", "why": "...", "opts": ["Discuss", "Card", "Hand off", "Nothing for us"], "body": ["..."]}],
   "sections": [{"h": "Waiting on you", "items": ["..."]}]}
  ```
  `line` is what the source says (the row's link to its details; `t` when absent), `sub` the small grey line (what we
  should incorporate / what it applies to).
- **The script owns four row fields:** `t` (the entry's title), `url` (its `source_url` when it starts `https://`, else
  `""`), `group` (the folder: a filed entry's folder; else its sidecar's `target_folder`; else `rejected`), and `n`
  (1..N after a stable sort by `group`). **A slug is looked up in `wiki/`, `_inbox/proposed/` and `_inbox/rejected/`**:
  a rebuild can come after Mark has promoted or rejected entries (`wiki-promote.py` moves a rejected entry and its
  sidecar to `_inbox/rejected/`).
- **Outputs:** `<rf>/review-page.html` and `<rf>/review-page-order.txt` (`n<TAB>slug<TAB>title`, the talk-through's
  order). The session records the link in `<rf>/review-page-url.txt`, at once after publishing.
- **One substitution pass** over the layout with a replacement function; the unfilled-blank check reads the layout's
  blanks, never the output (report and entry text may contain `%DATA%` or backslashes). Supplied blanks are
  HTML-escaped. JSON in `<script>` writes `<` as `\u003c`. The script builds the ingest page only: `ingest-review.md`
  leaves `%EXTRA%` empty and uses `sections`; the overnight page is still filled by hand, markup in `%EXTRA%` as today.
- **The layout must hold `%DATA%`** (the rows and the saving). **`%REPORT%` is optional**: it sits at the bottom of the
  seeded layout, and a layout without it gets no report section and no top link (the link is shown only when a non-empty
  report section exists), and needs no report file. A later run may write one report, the other or both, so dropping it
  from the page is a likely tweak. `overnight-review.md` gets one row: `%REPORT%` empty. An older layout without saving
  would build and not save; none exists to guard against (#280 was never installed).
- **Markdown converter:** `markdown-it-py`, a new dependency (the lock has no Markdown-to-HTML converter). Raw HTML
  off, tables on, no linkify; a link that is not `https://` renders as its text with no anchor; images never load (the
  `image` rule is off). Verify these in step 4's tests, not from the library's docs.
- **No DOMPurify, no shadow root.** The artifacts server advises them for rendered Markdown that keeps its formatting.
  Here the conversion happens at build time, in our script: raw HTML is escaped, only the converter's own tags come out,
  and nothing a viewer or the database supplies is rendered as markup (a note is shown as an input's value). The report
  can carry strings from sources, so this rests on the converter settings, which step 4 tests with hostile input. A
  runtime sanitiser would add an inlined library for no untrusted markup to clean.
- **Marks:** collection `answers`, one document per row, path `answers/<id>` (an even number of segments is a document,
  so a slug holding `/` cannot be an id; step 3 refuses it), id = `slug`, else `n` (overnight rows have no slug), holding
  `choice`, `note`, `updated`. Follow the load / debounce / in-flight pattern of
  `tests/search/question-set/answer-key.html`. Nothing is written until the saved documents have loaded, and nothing is
  ever written on load. Load timeout 10 s.
- **Artifact calls** (`describe_capabilities`, `publish`, `declare_capabilities`, `read_declaration`, `publish_version`
  with `base_version`, `db_list`): taken from the orchestrating session's `describe_capabilities` call (2026-12-22). The
  server says `declare` publishes a new version with the content carried over and that `db` keeps data outside the page.
  That `publish_version` keeps the declaration and the marks is inferred; step 6 proves it.
- **The page step writes no `<step>.json`/`.md` pair** (as the checker writes none); Step 9 keeps its four files and
  `discussion.md`.
- **Run state is unaffected, so no script changes for it** (`_run_state.py` read whole): `unfinished` reads only the run
  folder's name, `<id>-run-cycle-report.md` and the scratchpad's line-start `**Status**:`; `last_run` adds the
  `**Cycle**` / `- Mode:` lines; step results are looked up by exact name. A new phase line and the new `.txt`, `.html`
  and `discussion.md` files match none of these, for new or older runs. The reverse gap: a run that dies after its
  report, in Step 8.5, is not listed as unfinished, the same as a death in Step 9 today. Writing the rows before Step 8
  keeps that window to build and publish, and keeps their cost inside the report's cost figure.
- **Coverage is the skill's rule, not the script's:** "every entry this run staged or filed has a row". Recent real
  `update.json` files do not share one shape (`queued[].slug` vs `staged`), so a script check against them would refuse
  good runs. The script prints the row count; the session compares it with what it ingested.
- **No new helper copies:** the colour table parser is new in the script (searched `colour_roles`, `%C:`: the only one is
  the gold test's, kept as its independent check).
- Loops: one name→path map over the notebook's entries (about 2,000), then one keyed lookup per row (about 40).

## Testing Decisions

Seams (proposed here, confirmed at Plan confirmation):
- **Builder:** `wiki-review-page.py` as a subprocess on a temporary project, notebook and templates folder copied from
  the real gold files (`tests/scripts/test_review_page.py`); exit code, output files, and a byte snapshot for refusals.
- **Page behaviour:** the built file in headless Chromium (Playwright, as `test_fetch_page.py` uses) with a stubbed
  `window.claude.use` (`tests/scripts/test_review_page_browser.py`). A missing Chromium fails the test, never skips it.
- **Gold and install:** `test_seeded_gold_files.py`, `test_install_manifest.py` (a new assertion for the script),
  `test_tooling_env.py` (the new import).
- **Skill behaviour:** cases in `tests/skills/wiki-cycle/`, written by `eval-case-writer` (never the editing session),
  run `--red-green cb67a41` (the commit before this run's first; `HEAD` moves, since every step commits) on the new
  cases only. No full suite without Mark's yes.
- Steps 1-4 edit `scripts/`: one hand mutation pass on the new script after step 4's green (the project's standing
  mutation decision), recorded in `implement-log.md`.

- manual: step 6 — the throwaway notebook and run folder, the published link, the `db_list` output before and after the
  new version, and Mark's word; or "not run: Mark said not now".
- manual: step 7 — the saved cases, the writer's reply unchanged, listed in the run notes.
- manual: step 8 — the sandbox toolset's four files and the init event's `tools` list from the first red run, in the run
  notes.
- manual: step 11 — each doc line read against steps 1-10, listed in the run notes.
- manual: step 12 — the run folder, the recorded link, the report's link line, the `db_list` output and Mark's word, in
  the run notes (no skill case can show publishing: the tests deny it); or "not run".

## Out of Scope

- The approval before ingest (Step 1.5), #292's overnight page (it only keeps working), any change to `/wiki-promote`
  or its holds, watching the page, colours, how the install seeds the four files, pages for past runs.
- `/wiki-report` itself: a later `--report-only` rebuild of a report does not restore the page line (the link stays in
  `review-page-url.txt`).
- `scripts/_run_state.py` and `wiki-cycle-scope.py`: unaffected (see Implementation Decisions).
- `framework-docs/cycle-step-return-format.md`: its file tree is not exhaustive today; not touched.
- Installing: no `-RefreshOnly`, no `--phase docs` on the real toolset.

## Scope

- scripts/wiki-review-page.py
- scripts/_install_tooling.py
- pyproject.toml
- uv.lock
- seed/best-practices-local/**
- skills/wiki-cycle/**
- tests/scripts/**
- tests/skills/wiki-cycle/**
- tests/skills/run_skill_test.py
- tests/skills/PENDING.md
- wiki-seed/**
- CHANGELOG.md
- INSTALL-INVENTORY.md
- .do-code-change/290-ingest-review-page/**

## Invariants

- A refresh never writes an edited seeded file — `test_seeded_local_files.py` stays green.
- The layout's only CSS holds no literal colour, and its roles are exactly `colours.md`'s (use existing roles for new
  parts) — `test_seeded_gold_files.py`.
- Each changed gold file has one new fingerprint for this whole change, appended after #280's (a later step replaces the
  in-progress one, never adds another) — `test_seeded_gold_files.py`.
- The overnight page still renders from the layout with its own rows (no slug, `line`, `sub` or sections) — step 5's
  overnight browser check.
- Promotion holds (checker, unsure, looks fake) and `confirm_before_promote` are unchanged; no mark releases a hold or
  counts as the `--unsure-yes` yes — `test_unsure_hold.py`, `test_checker_hold.py`, and step 10's case.
- The unfinished-run check, `left-undone` and the mode-table drift check behave as before — `test_cycle_scope.py` stays
  green (step 9).
- A build or publish failure never stops the run, its report or its commit — step 9's cases.
- One commit ends the run (a rebuild and the discussion's record are follow-up commits) — step 9's and step 10's cases.
- Once a link is recorded, no second artifact is made for that run — step 10's rebuild case and step 6's live check.
- No test or skill case publishes to claude.ai — step 8.

## Decisions needed

none

## Steps

1. **A run's data file becomes a page you can open** — done when the builder and browser tests pass:
   - Expected: three rows (two staged in two folders, one filed) → exit 0; `review-page.html` shows rows under folder
     headings, numbered in table order, each number linking to the source (no link for a non-`https` `source_url`),
     `line` linking to its details with "Back to the table", `sub` in grey under it, status, choices with the pick
     highlighted, a note box; `review-page-order.txt` matches the table; no `%…%` blank and no "Sample content" line
     remains; a title holding `</script>` and `%DATA%` shows as text. A rejected entry's slug still builds, with and
     without its sidecar.
   - Includes the template edits: `ingest-review.md` rewritten for discussion (the four choices, the fields above,
     `%SEARCH%`, `%INTRO%`, `%HOW%`, `%TABLEHEAD%`, figures); the layout gains group headings and `line`/`sub`.
   - The script is in `TRAVEL_SCRIPTS`, with a new assertion in `test_install_manifest.py` that
     `wiki-review-page.py` is installed (the existing checks compare written with listed, so a forgotten script passes).
   - uses: `atomic_write_text` (`_atomic_io`), `split_frontmatter` (`_entry_checks`), `entries`/`staged`
     (`_cycle_common`), `topic_root` (`_wiki_config`); new script, searched for `%DATA%`, `review-page`: no builder
     exists.
   - Trivial stakes: no
2. **"Waiting on you" and "Possible duplicates" are on the page** — done when the browser test passes: `sections` render
   as headed lists after the table, text escaped; an absent or empty list renders nothing; `ingest-review.md` names
   them and leaves `%EXTRA%` empty.
   - Trivial stakes: no
3. **A bad input is refused loudly** — done when each case's test passes:
   - Failures (each exit 2, one line naming it, and the run folder byte-for-byte unchanged): data file missing, not
     JSON, or the wrong shape (`rows` not a non-empty list of objects); a row with no `slug`, a repeated slug, or a slug
     holding a path (`/`, `\`, `..`); a slug with no entry in the three places (named); `ingest-review.md`, `colours.md`
     or the named layout missing; `layout:` absent or pointing outside the folder; a colour role missing from
     `colours.md` (named); a layout blank with no value (named); a layout without `%DATA%` (named).
   - A write that fails → exit 1 naming the file.
   - Trivial stakes: no
4. **The run report is at the bottom of the page** — done when:
   - Expected: the layout gains `%REPORT%` and `overnight-review.md` its row (empty). The run's
     `<cycle_id>-run-cycle-report.md` appears under the details as HTML (headings, a table as a table, an `https` link
     clickable), and a link at the top jumps to it. A layout with `%REPORT%` deleted builds (exit 0) with no section and
     no top link, with or without a report file; an empty `%REPORT%` shows no link.
   - Failures: the layout holds `%REPORT%` and there is no report file → exit 2 naming it. Raw HTML in the report
     (also inside a table cell and a link title) shows as text; a relative, `http:` or `javascript:` link, in either
     link form, shows as its text with no anchor; an image makes no `<img>`.
   - `markdown-it-py` is added with `uv`; `test_tooling_env.py` gets `markdown_it` → `markdown-it-py` in `DIST_OF` and in
     its import list (without them it fails), then passes.
   - Trivial stakes: no
5. **A mark survives a reload** — done when the browser test passes:
   - Expected: with the stub, choosing and typing writes one document for that slug; a reload shows both; the count
     reads "N of M answered"; loading writes nothing. While the documents load the page says so and the controls are
     disabled. An overnight-shaped page saves under `n`: the test fills the real layout itself with rows that have no
     slug (the script gets no overnight mode).
   - Failures (each enables the controls with a plain banner saying marks will not save, or that one did not): `use`
     missing or returning `null`; documents not loaded in 10 s or the load errors → no write ever; a write rejected →
     the banner says it was not saved.
   - Trivial stakes: no
6. **The page works for real, only on Mark's OK** — run by the session that has the artifact tools. In the scratchpad,
   make a throwaway notebook with its own project config and registry; copy into it, by slug, the entries the
   2026-12-12 agentic-design run staged (from `wiki/`, or `_inbox/rejected/`) and that run's report
   (`_inbox/reports/2026-12-12/2026-12-12-01/`). Nothing is written in the real notebook. Write the data file from the
   entries, each read whole; build with `--templates seed/best-practices-local`; publish as a private artifact; declare
   `db`.
   - Expected: Mark marks a row and reloads and the mark is there; `db_list` returns it; the page is rebuilt, published
     as a new version of the same artifact with `base_version`, and after a reload the mark is still there and
     `db_list` still returns it.
   - Failures: a mismatch with the publisher's page rules or the `db` calls the step 5 stub assumed → back to the step
     that owns it. A mark lost on the new version → stop; the rebuild rule goes back to Mark. Mark says not now →
     recorded as not run, steps 7-11 go on, and it is required before the install.
   - Trivial stakes: no
7. **Cases exist before the skill changes** — done when `eval-case-writer`'s reply is saved unchanged, briefed from
   `requirements.md` and this plan's run-state and notebook rules with these scenarios: an ingest run where publishing is
   unavailable; a run that ingests nothing; a build that is refused; a resumed run that already recorded a link; Mark
   asks to rebuild a run with a recorded link while publishing is unavailable; "go through the ingest review" (first row
   only, no new run folder, no card); the same with the answers and the end of the talk given in the prompt; the same
   asked in a project whose own notebook has no page while another registered notebook has one. It also reviews the
   existing `fallbacks` cases against the new rule (with publishing denied, an ingesting run now records a fallback): at
   least `resumed-run-without-the-file-reads-not-checked…` (expects no `fallbacks.txt`, has two staged entries) and
   `unreadable-ingester-config-fallback…`. A check it replaces is named to Mark in one plain line before it is saved (a
   code change means its tests change).
   - Trivial stakes: no
8. **The skill tests can run the page step without publishing** — done when:
   - Expected: the sandbox toolset holds the four seeded files (from `toolset_seeded_files`); the sandbox registry can
     hold the second notebook the last case needs; and the wiki-cycle suite's `DISALLOWED_TOOLS` denies every artifact
     publishing tool, their names taken from the `tools` list of a saved init event under `tests/skills/.results/` (and
     the built-in `Artifact`). No paid skill run happens before this.
   - Failures: an artifact tool still listed in the first red run's init event → stop before any green run.
   - Trivial stakes: no
9. **A cycle that ingested ends with a page and its link** — `skills/wiki-cycle` gets Step 7.5 (write the data file,
   before Step 8's cost mark) and Step 8.5 (build, publish, record), a mode table row, the two scratchpad phases, Step
   9's keep list and the closing message. Done when step 7's page cases and the affected `fallbacks` cases are red on
   `cb67a41` (the new ones) and green, and `test_cycle_scope.py` stays green:
   - Expected: every ingested entry (held ones marked in `st`) has a row, written after reading the entry whole;
     not-ingested items are under "Waiting on you"; the page file is in the run folder. The skill text also says:
     publish with the artifact tools (their guide first), declare `{db:{}}`, write `review-page-url.txt` at once, add
     one "Needs you" line with the link, open to discuss; unattended runs do the same without asking (shown by step 12).
     The closing message offers `go through the <notebook> ingest review`.
   - Failures: nothing ingested, or a mode that ingests nothing → no data file, no page, no fallback line; the closing
     message says none was built. Build refused → "Needs you": `Review page not built: <the script's line>`; run goes
     on. No artifact tool or publish fails → a `fallbacks.txt` line, the same line in the report's Fallbacks, "Needs
     you" gives the file's path and says it is not published and marks typed into it do not save; then the page is
     rebuilt so the file holds the corrected report. Published but `db` not declared → the link is recorded, and the
     same two lines say marks will not save. `--resume` with `review-page-url.txt` present → no rebuild, no publish,
     and the report's link line is added if it is missing; an existing data file is reused. A resumed run whose
     scratchpad was written before this change (no Phase 7.5 or 8.5) builds no page.
   - Invariant: one commit; report sections copied from files stay as `wiki-report` says.
   - Trivial stakes: no
10. **"Go through the ingest review" walks the rows** — a "Post-ingest discussion" section (the detail in
    `reference.md`, a short pointer in `SKILL.md`, the trigger phrase in the description), offered at the run's end,
    startable in any session. Done when step 7's discussion and rebuild cases are red on `cb67a41` and green:
    - **Which notebook:** (1) the one Mark names; else (2) the one whose cycle ran in this session; else (3) the one
      `/wiki-cycle` would use with no name: the `notebook` of the project's `.claude/wiki-config.json` as
      `_wiki_config.py` resolves it (nearest one up from the working folder, else `~/.claude/wiki-config.json`); (4) if
      that notebook has no run with a page, or none resolves, the newest run with a page across the registered notebooks
      (`list_topics()`). This repo resolves to `llm-wiki-bootstrap` while Mark's cycles run on `agentic-design`, so (4)
      is a normal path. The first message names the notebook and the run id.
    - Expected: it takes that notebook's latest run holding `review-page.html` (or the run named), starts no cycle and
      makes no run folder; one row per message in `review-page-order.txt`'s order: what we learned (from the entry) and
      what to incorporate, shaped by Mark's mark and note, read with `db_list` (that read is shown by step 12). Card /
      Hand off are done only on his go. At the end `discussion.md` in the run folder records each row's answer, note and
      outcome, in a follow-up commit of that notebook's path.
    - **Rebuild, when Mark asks:** rebuild with the script; with a recorded link, `read_declaration`, then
      `publish_version` with `base_version` on that artifact, check `db` is still declared, never a new artifact; a
      follow-up commit of the notebook's path.
    - Failures: no registered notebook has a run with a page → says so. A page never published → publish the built file
      first (then as step 9). Marks cannot be read (`db_list` fails or no tool) → says so and asks; never treats rows as
      unanswered. Stopped part way → `discussion.md` holds the rows talked through and names the rest. A rebuild that
      cannot publish → the file is rebuilt, the link is unchanged, and it says the published copy is the old one. The
      recorded artifact no longer exists → says so and asks before publishing a new one.
    - Trivial stakes: no
11. **Docs say what happens** — `skills/wiki-cycle/wiki-seed/wiki-cycle.md` (steps, mode table, discussion, rebuild,
    page files), `wiki-seed/user-guide.md` "The research cycle" and "Building a review page", `CHANGELOG.md`,
    `INSTALL-INVENTORY.md` (the script, the dependency), a `tests/skills/PENDING.md` row. Each points to the templates
    for row design rather than copying it. Done when each is revised.
    - Trivial stakes: yes — wording only
12. **One end-to-end check of the skill, only on Mark's OK** — on a throwaway notebook and run folder (templates copied
    from the seeds), the session follows this branch's Step 7.5, Step 8.5 and discussion text: build, publish, declare
    `db`, record the link, add the report line; Mark marks a row; the session reads it with `db_list` and opens that
    row's talk. Done when the mark comes back and shapes the row. A mismatch goes back to the step that owns it. If Mark
    says not now, it is recorded as not run and is required before the install.
    - Trivial stakes: no

## Read only in part

Read by search or by line range only: `scripts/_install_tooling.py` (lines 1-200 and searches),
`scripts/wiki-promote.py` (340-399 and searches), `tests/skills/wiki-cycle/check.py` (1-310, 3690-3769, 4036-4052 and
searches), `tests/skills/run_skill_test.py` (143-160, 290-359 and search), `tests/scripts/test_cycle_scope.py`
(830-892 and searches), `skills/wiki-promote/SKILL.md` (search), `CHANGELOG.md` and `INSTALL-INVENTORY.md` (search,
long lines omitted), `uv.lock` (package names), `test_fetch_page.py` (search). Not opened: the two hand-made pages
(taken from `requirements.md`). The artifact server's calls were not made by this session.
