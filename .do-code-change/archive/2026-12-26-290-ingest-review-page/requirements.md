# Requirements: #290, `/wiki-cycle` builds an HTML ingest review page for a post-ingest discussion

Drafted 2026-12-22 by the clarify step with no requester to answer. Not yet confirmed: the Decisions are put to Mark one at a time, in the order written.

## Facts

### Confirmed by Mark today
- user confirmed (Mark, 2026-12-22): the page is about after ingest. The approval before ingest (wiki-cycle Step 1.5) stays in chat as it is; approving on an HTML page is a later idea.
- user confirmed (Mark, 2026-12-22): the standard run report stays. For now a run writes both the Markdown report (as today, via `/wiki-report`) and the HTML page. Choosing one, the other or both, or adding other forms, comes later.
- user confirmed (Mark, 2026-12-22): one page per run, the report and the discussion together: a brief table at the top with enough talking points to discuss from, and each row clicks open to its details. "Do your best using the template we have ... we can tweak it as we go."
- follows from the line above ("the table ... enough talking points ... brief"): the talking points appear in the table itself, and the details hold the fuller version.
- user confirmed (Mark, 2026-12-22): the page's purpose is a post-ingest discussion (what each source means for our process, anything to talk over). Mark marks rows and adds notes; afterwards they are talked through and decided.
- user confirmed (Mark, 2026-12-22: "there is an option for a post-injest discussion"; card #290 log: "optional"): the discussion is optional. The run never waits for it or requires it.
- user confirmed, reversing the choice set of the 2026-12-12 intake-review decision and of `ingest-review.md` as #280 shipped it (Discuss, File, Card, Hand off, Reject): filing stays in the normal promote step ("most everything we ingest we file"), so File and Reject drop out of the page. The row choices are about meaning.
- user confirmed, reversing #280's Exclusion "No change to the v1 layout or wording" for what this page needs: the #280 template is the starting point and is tweaked as we go (card #290 log, 2026-12-22: `ingest-review.md` changes to match before the first install).
- user confirmed (Mark, 2026-12-22): answers are acted on only after the talk-through and on Mark's go (agreeing is not go). The page is never the record.
- user confirmed (Mark, 2026-12-22): the overnight-run page is card #292, later; it reuses this change's saving and read-back. It is not part of this change.
- user confirmed (card #290 log, Mark 2026-12-16 and 2026-12-21): #280 and #290 install together as one release; #280 is merged to main (`cb67a41`) and not installed.

- user confirmed (Mark, 2026-12-22, restating the whole thing): the cycle first sorts the list by owner (llm-wiki, agent-builder, etc.); then it ingests the sources that are ours (agent-builder ingests its own) and makes a wiki page for each — the regular ingest, unchanged. The web page is "a summary of what you have read and what you think they apply for. Then we can discuss after and see how they fit into my cycle." So the page's rows are the sources this session ingested; for each, what it says and what we think it applies to.

### Earlier records
- wiki `project/decisions/html-review-pages-and-user-owned-colours-and-templates-2026-12-16.md`: review pages are HTML artifact pages, the wiki stays Markdown; one layout (project name first, summary table answered in place, click a title for details, "Back to the table", "N of M answered", extra sections "Waiting on you" and "Possible duplicates"); answers are stored with the artifact `db` capability and read back by the session, which "writes the results into cards or tickets. The page is never the record." A one or two sentence overview per row is named as a later tweak.
- wiki `project/decisions/intake-review-row-by-row-named-repos-looked-up-tool-facts-on-the-tool-s-page-2026-12-12.md`: per row, a few plain lines: what the source says, what it would mean for us, and main's pick; Mark and main go through the table one row at a time. It says of #280: "The per-row format stays; only the medium changes."
- earlier change `2026-12-21-280-review-page-templates`: four files are seeded into the global toolset's `wiki/best-practices/local/` (`colours.md`, `review-page.html`, `ingest-review.md`, `overnight-review.md`); they are the user's. A refresh replaces an unedited copy and keeps an edited one (`edited, kept: <file>`). The colour values exist only in `colours.md`. Its Exclusions left the building of the page and the saving and reading back of answers to #290.
- earlier changes `2026-11-14-240-unfinished-run-check`, `2026-11-15-240-report-fallbacks`, `2026-11-18-240-loud-backlogs`: the run report's sections include Fallbacks, then Left undone, then "Needs you" last; a new run-folder side file is plain text or Markdown because `*.json` files there are step results under the cycle contract.
- earlier change `2026-11-29-244-repo-ingest-code-check`: an unsure or looks-fake repo entry is staged and held until the user's yes (`wiki-promote.py --unsure-yes`); an attended run raises each after the report.
- wiki, 2026-12-12 run (`agentic-design/_inbox/reports/2026-12-12/2026-12-12-01/`): the run staged 38 entries and failed 3; its report linked a hand-made two-table page from its recommendations and "Needs you". So a page may hold around 40 rows.
- No earlier change record or wiki entry found that settles when a cycle builds a review page, what happens without an artifacts server, or where the talk-through is written.

### What the code and templates do today
- found in `seed/best-practices-local/review-page.html`: columns are `#`, item, Status, My pick, Your answer, Note; each row has `n`, `url`, `t`, `st`, `w`, `pick`, `why`, `opts`, `body`; answers live only in memory (`const ans={}`), nothing saves; a fixed line reads "Sample content, to try the layout; on the real page your answers save and I read them back."; a row is identified only by its position number `n`; the table has no place for talking points (only the title, linking to the details below); "details" are sections under the table reached by a jump, all shown; row text is HTML-escaped by the page's `esc()`.
- found in `seed/best-practices-local/ingest-review.md`: its `%SEARCH%`, `%INTRO%`, `%HOW%`, `%TABLEHEAD%` ("Decide each item"), the sample figure "to decide" and `opts` all describe an approval page; all need rewording for a discussion page, not `opts` alone.
- found in `seed/best-practices-local/overnight-review.md`: it uses the same layout with its own blanks and options A, B, C, Other. A change to the layout reaches it.
- found by search of the repository (`review-page`, `ingest-review`, `colours.md`): outside the seed files, only the install scripts, their tests and docs name these files. No skill builds a page today.
- found in the global toolset on disk: `wiki/best-practices/local/` holds only `README.md`, so no edited copy of these four files exists on this machine; the first install seeds this change's versions.
- found in `tests/scripts/test_seeded_gold_files.py`: it pins the layout's colour placeholders to the roles of `colours.md`, each page template's `layout:` and first line, and that each gold file's current fingerprint is last in `shipped-versions.json`. So a changed gold file gets its new fingerprint appended.
- found in `skills/wiki-cycle/SKILL.md`: Step 8 writes the report through `/wiki-report`; Step 9 deletes files no step or script writes, commits the notebook's path once, and nothing is changed after it; "show the report and offer to act" follows the commit, and a released unsure repo goes in a follow-up commit of the notebook's path. Modes that ingest are quick, `--full`, `--ingest-only` and `--prompt-for-urls`.
- found in `skills/wiki-cycle/SKILL.md` (the Fallbacks rule): a step that uses a substitute for its expected path is listed in the report's Fallbacks.
- found in `skills/wiki-cycle/SKILL.md` Step 2 and `agents/wiki-ingester/AGENT.md` Output: the session gets one receipt line per item from the workers (slug, folder, tier, notes); the deep reading stays in the worker's context.
- found in `agentic-design/_inbox/reports/2026-12-12/2026-12-12-01/update.json`: `staged` is a list of bare slugs. No run-folder step file seen holds titles, links, summaries or "what it means for us"; titles and links come from the entries (in `_inbox/proposed/` or `wiki/`), and the meaning and the pick have to be written by the run.
- found in `skills/wiki-update/SKILL.md` step 4: an entry has a `## TL;DR` and, only when there is something to say, `## Our reading`.
- found in `skills/wiki-cycle/reference.md` "Morning review, after an unattended run" and `skills/wiki-promote/SKILL.md`: the morning review is the report, then `/wiki-promote --review`. Neither reads any page.
- found in `framework-docs/cycle-step-return-format.md` and `tests/skills/wiki-cycle/check.py` (lines 3719-3739): every run-folder `*.json` other than three named files is checked as a step result.
- found in `tests/search/question-set/answer-key.html`: an existing page in this repository that saves: `claude.use("db")`, one document per item written as the user ticks, a banner when the view cannot save, a message when storage is full. `tests/search/question-set.py` (docstring, by search) has an `import` command that turns the saved rows into a file.
- found in the artifacts server's describe_capabilities, 2026-12-22 (as supplied by the orchestrating session; not called here): a page is published by the Claude session with MCP tools, private to Mark by default; a page that keeps data is published, then declares `{db:{}}`; `claude.use("db")` is null when unavailable; one document per item, never seed data on load, loading state with a timeout; the session reads answers with `db_list` / `db_get` / `db_query`; JSON inside `<script>` writes each `<` as `\u003c`; links only when `https://`. A script cannot publish, and some unattended runs may have no artifacts server.

### Follows from a stated rule (shown at confirmation, not asked)
- follows from "the page's purpose is a post-ingest discussion": a mode that ingests nothing (`--discover-only`, `--lint-only`, `--report-only`, `--claims-only`, `--refresh-only`) creates no new page.
- follows from "one page per run": the page covers this run only, not the older staged backlog or other readers' buckets, and it does not collect rows across runs.
- follows from "one page per run" and "Mark marks rows and adds notes": building the page again for the same run (`--resume`, or asked by hand) never makes a second page and never discards saved answers. Not verified: that publishing a new version keeps the saved data. The plan checks it; if it does not, the published page is left as it is.
- follows from "each row clicks open to its details" and the v1 layout Mark approved: clicking a row's title jumps to its details below the table, with "Back to the table".
- follows from the 2026-12-12 decision ("The per-row format stays") and the template: each row keeps a suggested pick with a short reason.
- follows from "filing stays in the normal promote step": promotion, its holds (checker, unsure, looks fake) and `confirm_before_promote` work exactly as today, and the talk-through may happen before or after promoting. No answer on the page releases a hold or counts as the yes for `--unsure-yes`.
- follows from "agreeing is not go": marking a row, or agreeing to it in the talk, creates no card and sends no handoff until Mark says to.
- follows from "ask decisions one at a time, with plain background": the talk-through takes one row per message.
- follows from the 2026-12-16 decision ("the page is never the record"): nothing in the wiki depends on the page still existing.
- follows from Mark's rule "flag bad input loudly": an unfilled blank, a colour role missing from `colours.md`, a missing template file, or an edited older template that lacks what the builder needs stops the page build with a message naming it. The run, its Markdown report and its commit carry on, and the report always says the page was not built.
- follows from #280 ("the colour values exist only in `colours.md`", the files are the user's): the page is built from the toolset's `local/` copies, edited ones included.
- follows from Step 9 ("keep every other file in the run folder"): the built HTML file is a named file of the run folder and is committed with the run; a published link is recorded in the run folder before the commit, so a later session can find the page.
- follows from the Fallbacks rule (applies if Decision 10's recommendation is taken): a run that could not publish and kept a local file is listed in Fallbacks.
- follows from "keep scope tight" and "#292 reuses this change's saving": the saving is built into the shared layout; the overnight page keeps working without talking points and gets no other new behaviour.
- follows from "a code change means its tests change with it" and "red then green before any install": the builder gets script tests; `/wiki-cycle`'s new behaviour gets new cases written by `eval-case-writer` and run red then green before install; a paid run or a full suite waits for Mark's yes. A headless case may have no artifacts server, so live saving and read-back needs one manual check, which the plan must carry.
- follows from the repository's conventions (CLAUDE.md): the wiki-cycle usage page (and wiki-report's if the report changes), `user-guide.md` "Building a review page", `CHANGELOG.md` and `INSTALL-INVENTORY.md` are updated, and any new script is listed in the install manifest. The notebook's living pages follow at wrap-up.

### Decided by the run (not visible in use; open to objection)
- decided by the run under Mark's "Do your best using the template we have and go with something ... We can tweak it as we go" (2026-12-22): a script fills the template rather than the model writing HTML; script and file names; how rows are passed to it (not a `*.json` step result in the run folder); escaping; the layout of the saved documents, keyed by the entry's slug so an answer stays tied to its entry after promotion or rejection; the loading timeout.

## Exclusions

- No HTML page for the approval before ingest; Step 1.5 is unchanged.
- No overnight questions page and no change to what `overnight-review.md` asks (#292).
- No setting to choose Markdown, HTML or both.
- No filing, rejecting or promoting from the page, and no change to `/wiki-promote` or its holds.
- No automatic action on answers: nothing watches the page.
- No page for a single `/wiki-update` or a `/wrap-up` outside a cycle.
- No change to the colours, to per-project colours, or to how the install seeds and keeps the four files.
- No retrofit: runs finished before this change get no page from the cycle.
- No install in this run (`-RefreshOnly` is not run); the release with #280 is a separate step on Mark's go.

## Decisions

Most important first. A dependent Decision sits after the one it depends on. All are unconfirmed.

1. **Decision: what "the report and the discussion together" puts on the page.** Answered (Mark, 2026-12-22): the discussion table at the top, with a link at the top to the run's whole Markdown report, which is on the same page at the bottom, reformatted as HTML ("The table can have the information from the markdown as well"). So lint, health, cost, fallbacks and left-undone are on the page too, in that bottom section. The rows' details and "Waiting on you" / "Possible duplicates" sit between them. Decided by the run: the Markdown is converted with a standard converter, not one we write; its links follow the page's https-only rule.

2. **Decision: which items get a row (follows 1).** Answered (Mark, 2026-12-22): "its a summary of what we have done, so everything we injested gets a row": every entry the run ingested (staged or filed, held ones marked), as recommended; items not ingested (failed, waiting on a PDF) go under "Waiting on you". Was recommended: one row for every entry this run staged or filed, with held, unsure and looks-fake ones marked in the Status column; items that failed or need a saved PDF are listed under "Waiting on you", with no row. Why: the discussion is about what a source says, and a failed one has said nothing yet. Alternative: every source the run touched gets a row, ingested or not (as the 2026-12-12 two-table page did).

3. **Decision: the form of the talking points in the table (follows 2).** Answered (Mark, 2026-12-22: "yes do that. The actual template itself is best guess for now but iut will tweak. We should be prepared fopr that"): the row shape of the two hand-made 2026-12-12 pages (artifacts WXMZp6K1C7pkRYMP34dmUe and CHU2awqoMaeBUmed2BaoHP): the number links to the source; one line on what the source says, with a small grey line under it carrying our note (what it may mean for us, a likely duplicate, a contradiction); status; then the choices and the note box; rows grouped under topic headings (from the folder each entry is filed to). The page is a best guess that will be tweaked often, so the build must be ready for that: how the page looks and what a row shows live in the user-owned template files in `local/`, so a tweak is an edit there, not a code change. Was recommended: one or two sentences under the title, what the source says and what it may mean for us (marked as our reading), then status, pick, choices and note. The overnight table is unchanged. Alternative: separate "What it says" and "What it may mean for us" columns.

4. **Decision: where "what it means for us" comes from (follows 3).** Answered (Mark, 2026-12-22: "this is the same thing we do all the time? Whats the problem?"): the cycle session writes the rows, as it already does for its report and for the 2026-12-12 pages; not a new cost worth asking about. Was recommended: the cycle session reads each of the run's entries in full and writes its row from the entry and what it already knows of our process, with no new research pass; on a 40-entry run this costs noticeably more tokens. Alternative: the ingest workers hand back the talking points in their receipts (cheaper for the session; a worker knows the source well and our process little).

5. **Decision: the row choices.** Recommended: Discuss / Card / Hand off / Nothing for us, plus the note. Alternative: only Discuss / Nothing for us plus the note, with card or hand off decided in the talk.

6. **Decision: how the discussion starts.** Answered in substance (Mark, 2026-12-22: "basically after you hgave read the docs (or they have been injested) i want to go through each one and get a summary of what we learned and what we shold incorporate into our plan"): after the run (or after the entries are ingested), we go through each ingested source; for each, a summary of what we learned and what we should incorporate into our plan. So the row's grey note is "what we should incorporate". Where the steps live was not contested: taken as recommended, a post-ingest discussion section of `/wiki-cycle`, offered at the run's end and startable in any later session. Was recommended: you ask in any session ("let's go through the ingest review"); the steps are a named post-ingest discussion section of `/wiki-cycle`, which finds the latest run's page (or the run you name) and reads the answers. The cycle offers it when it ends. Alternative: a new skill or command of its own, or a step inside `/wiki-promote`'s review.

7. **Decision: which rows the talk-through covers (follows 5 and 6).** Answered by Decision 6's answer ("go through each one"): every row, in table order, one at a time; Mark's marks and notes on the page shape what each row's talk covers. This reverses the recommendation below. Was recommended: one at a time, the rows marked Discuss, Card or Hand off and any row with a note; "Nothing for us" rows are not reopened; unanswered rows are listed by title and you say whether to take any. Alternative: every row in order, as on 2026-12-12.

_Decisions 8-11 are mechanics; after Mark's "What are you asking?" (2026-12-22) they are taken as recommended and shown to him once as a list, open to objection._

8. **Decision: what is written down after the talk (follows 6).** Taken as recommended. Recommended: the actions you give the go on become task cards or handoff notes, and a short Markdown file in the run folder records each row's answer, note and outcome, committed in a follow-up commit of the notebook's path (the run's one commit is already made by then, as with a released unsure repo). Why: the page is never the record, and "Nothing for us" would otherwise leave no trace. Alternative: cards and handoffs only.

9. **Decision: when the page is published.** Taken as recommended. Recommended: every run that ingested at least one entry builds and publishes it without asking, unattended runs included, after the report is written (the page holds the report, per Decision 1) and before the commit; a run that ingested nothing gets no page and says so. Publishing puts the run's summaries on claude.ai, private to you. Alternative: build the file every time and publish only when you ask.

10. **Decision: a run with no artifacts server, or a failed publish (follows 9).** Taken as recommended. Recommended: the run completes; the HTML file stays in the run folder; the report gives its path and says it is not published and that answers typed into the file do not save (the page says so too); a later session can publish it. Alternative: build no page at all there; the report only says so.

11. **Decision: where the link to a successfully built page is given (follows 9).** Taken as recommended. A failure to build or publish is always in the report; this is only about a page that worked. Recommended: one line in the report's "Needs you", as something open to discuss, and in the closing message. Alternative: the closing message only, so a successful run's report reads as it does today.

## Not read, or read in part

This section is about what the clarify step read; it adds no requirement.

- Searched or read in part only: `CHANGELOG.md`, `INSTALL-INVENTORY.md`, `wiki-seed/user-guide.md`, `wiki-seed/install.md`, `wiki-seed/commands.md` (some matching lines came back omitted as too long); `tests/skills/wiki-cycle/check.py` (search, and lines 3718-3757); `tests/search/question-set.py` (search); the notebook's architecture pages, `handoff.md`, `active-context.md` and session journals (search, some matches omitted); `scripts/_install_tooling.py` (not opened here; known through #280's record).
- Not opened: `scripts/wiki-cycle-scope.py`, `tests/skills/wiki-cycle/cases.json`, `scripts/new-wiki.py`.
- No product-manager journal exists for this notebook (`wiki/sessions/product-manager/` has no files).
