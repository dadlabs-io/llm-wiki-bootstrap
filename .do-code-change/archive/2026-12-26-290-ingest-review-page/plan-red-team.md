## Red-team: #290, `/wiki-cycle` builds an ingest review page and talks it through

Written by the orchestrator from the red-team architect's report (2026-12-22); readonly-guard check PASS before writing.

### Kill-assumptions (ranked)

- **Claim:** Step 8, the skill tests deny "every artifact publishing tool by name, their names taken from the `tools` list of a saved init event under `tests/skills/.results/`". This carries the invariant "No test or skill case publishes to claude.ai".
  **Fails if:** the saved events hold no artifact tool name. They do not: I parsed 2,571 saved init events and none lists a tool with "artifact" in its name, or a connected artifacts server. The newest ones checked are CLI 2.1.334, and this machine now runs 2.1.356. The derived deny list is therefore empty, and the plan's "stop if an artifact tool is still listed in the first red run's init event" comes after a paid run has started. Those sessions also list `mcp__claude_ai_Claude_Docs__create` and `__batch`, which can create content on claude.ai and which the plan does not deny.
  **Evidence to get now:** the init event of one trivial fresh `claude -p` session on 2.1.356, run with the suite's flags.
  **Kill criterion:** an artifact or Claude Docs tool is reachable after the deny list is applied, or the names cannot be obtained before the first paid case.
  **Cheapest test:** the same session with a server-level deny (`mcp__claude-artifacts`, `Artifact`, the Claude Docs server); read its `tools` list.
  **Fix class:** plan error. Do not derive the list from the old events. Deny by server, include the other claude.ai content-creating tools, and confirm on a fresh init event before any paid case.

- **Claim:** "A new row field is an edit to the template and the layout only"; requirements Decision 3: a tweak is an edit in `local/`, not a code change.
  **Fails if:** Step 7.5 writes `review-page-data.txt` from text in the skill. The blanks (`%H1%`, `%HOW%`, `%SEARCH%` and the rest), each row's `opts` and every row field are session-written, and no step says the session reads the toolset's `local/ingest-review.md` first. The script reads only `layout:` from it. Mark renaming a choice or editing `%HOW%` would then change nothing.
  **Evidence to get now:** plan Steps 1 and 9: neither says Step 7.5 reads the template. `ingest-review.md` is where "Fill" and the row fields are described today.
  **Kill criterion:** a wording, choice or row-field edit in `local/` does not reach the next built page without a skill edit.
  **Cheapest test:** a skill case whose sandbox `ingest-review.md` has one renamed choice; the data file must carry it.
  **Fix class:** plan error. Step 7.5 reads the toolset's `local/ingest-review.md` and takes blanks, choices and row fields from it, with no copy of them in the skill text. (Grouping is owned by the script, so changing how rows are grouped does need code. The plan says so.)

- **Claim:** "A build or publish failure never stops the run, its report or its commit"; requirements Decision 11: a failure to build or publish is always in the report.
  **Fails if:** (a) the script exits 1 (a write failed) or crashes, for example because the new `markdown-it-py` dependency is missing from the installed environment. Step 9's failure list handles only "Build refused", "No artifact tool or publish fails", and `db` not declared. (b) A publish or declare call hangs or waits on a permission prompt in an unattended run. The report is already written, so Step 9 is never reached, and `unfinished` does not list the run.
  **Evidence to get now:** plan lines on exit codes (0, 2, 1) against Step 9's "Failures"; whether an unattended session's publish prompts for permission.
  **Kill criterion:** any non-zero exit with no report line, or an unattended run with no commit.
  **Cheapest test:** (a) add the line to the plan and pin it with the refused-build case's sibling; (b) one unattended publish on Mark's OK, in step 6 or 12.
  **Fix class:** plan error for (a): any non-zero exit puts a "Needs you" line and the run goes on. Choice for (b): accept the stall risk as a trade-off, or commit the run before publishing and put the link in a follow-up commit (which changes the "one commit" invariant).

- **Claim:** "Once a link is recorded, no second artifact is made for that run"; requirements: rebuilding for the same run "never makes a second page".
  **Fails if:** the session dies or the context is lost between a successful publish and the write of `review-page-url.txt`. `--resume` then finds no link and publishes a second artifact, and any marks on the first are orphaned.
  **Evidence to get now:** the Step 8.5 text (the only guard is "write it at once"); whether the artifact tools can list existing artifacts by title.
  **Kill criterion:** a resumed run can publish while a page for that run id already exists.
  **Cheapest test:** read the artifact tool list for a list call; if one exists, check by run id before publishing.
  **Fix class:** choice: accept the narrow window, or look for an existing artifact before publishing.

- **Claim:** "no linkify; a link that is not `https://` renders as its text with no anchor", with the whole report embedded in the page.
  **Fails if:** the report writes its links as bare URLs. The real 2026-12-12 report does so for the save-as-PDF pages, the retry items and the page link in "Needs you". With linkify off they are plain, unclickable text on the page. Step 4's test can pass with a `[text](https://…)` fixture and miss this.
  **Evidence to get now:** `agentic-design/_inbox/reports/2026-12-12/2026-12-12-01/2026-12-12-01-run-cycle-report.md`, "Needs you".
  **Kill criterion:** Mark expects to click those links from the page.
  **Cheapest test:** convert that report with the planned settings and open it.
  **Fix class:** choice: leave bare URLs as text, or turn bare `https://` URLs into links (adds linkify and its dependency). No confirmed requirement settles it.

**Smaller plan errors (one correct fix each, for the planner)**
- Step 7 and Step 9 name `resumed-run-without-the-file…` and `unreadable-ingester-config…` as affected `fallbacks` cases. The resume fixtures have Phase 8 but no 7.5 or 8.5, so by the plan's own old-scratchpad rule the first builds no page and is unaffected. The second matches "any line" (`check.py` `_fb_config_checks`), so an extra fallback line does not break it. Correct the premise, so that nobody changes a check that does not need it.
- Step 10's rebuild failures omit a refused build (exit 2). This happens if an entry of the run was later retired or deleted: "a slug with no entry in the three places" refuses, and the published page stays old.
- The slug lookup assumes unique file names and does not say so. There are no duplicates today in `agentic-design` or `llm-wiki-bootstrap`; there are 5 in `cottage-build` and 1 in `sudoku-app`. An ambiguous slug should be refused, not silently resolved to one file.
- Step 10 rule (4), "the newest run with a page across the registered notebooks", gives no ordering. Run ids `<date>-<NN>` can tie across notebooks.

**The caller's seven claims**

| # | Claim | Disposition |
|---|---|---|
| 1 | Template tweak needs no code | fails (second item) |
| 2 | Marks survive and map back | slug survives promotion and rejection; republish keeping marks not assessed; second-artifact window (fourth item). A rebuild after a folder change renumbers `n` and rewrites the order file; if that rebuild cannot publish, the order numbers can disagree with the live page |
| 3 | Failure never blocks report or commit | fails for exit 1 or crash, and for a hanging publish (third item) |
| 4 | Only `fallbacks` cases break | the named cases are wrong (first smaller item); no existing break found on the checks read |
| 5 | Notebook rule finds the right run | works today, since `llm-wiki-bootstrap` has no dated run folders, so rule (4) applies. Once it holds one page, rule (3) picks it over a newer `agentic-design` run. The first message names notebook and run id, which mitigates. Ordering gap above |
| 6 | markdown-it safe without DOMPurify | no safety break found; safety rests on step 4's hostile-input tests. Bare URLs (fifth item) |
| 7 | Tests can deny publishing by name | fails as written (first item) |

### What holds up
- A slug survives promotion and rejection: `wiki-promote.py` keeps the file name in both, so the three-folder lookup finds it.
- Colours are a template-only edit: the layout's `%C:` roles are filled from `colours.md`.
- Run state is unaffected: nothing I read matches the new file names or phase lines. The death-in-Step-8.5 gap is disclosed.
- The existing mechanical checks tolerate the new files (`.txt` and `.html` are not read as step results; the one-commit and clean-tree checks cover them).
- Skip and default rules checked against a standing rule:
  - No step `.json`/`.md` pair for the page step. It departs from "every step writes `<step>.json` + `<step>.md`" (`30-the-research-cycle.md`; `SKILL.md` "Every step writes…"). The checker (2.6) writes none either. The new skill text should say so, or a session following the general rule will write one.
  - Only new and changed cases run, no full suite without Mark's yes: matches `95-testing-the-skills.md` "Full suites only on Mark's yes" and the red-then-green gate.
  - No install in this run: departs from `CLAUDE.md`'s "standing procedure … is one refresh", and is Mark's recorded release decision (requirements Exclusions: #280 and #290 install together on his go).
  - Hand mutation pass on the new script only: matches the 2026-11-20 decision ("a change that edits a file under `scripts/` gets a hand mutation pass on its changed lines"). The plan names only the new script, while `_install_tooling.py` also changes (a manifest line).
  - A refresh keeps an edited template: matches the 2026-12-16 decision, "never replaces them".
  - "Waiting on you" and "Possible duplicates" kept, answers read back, page never the record: matches the 2026-12-16 decision.

### Could not assess
- Whether `publish_version` with `base_version` keeps the `db` declaration and the marks (the plan's live step 6).
- Whether `--disallowedTools` reaches the subagents a test session spawns.
- Whether a denied or removed artifact call shows up as a permission denial, which `add_denials` would fail (it exempts only Skill and read-guard).
- markdown-it-py's defaults (link validator, table option, the preset's HTML setting): not installed or locked; step 4's tests are the proof.
- Whether wide report tables or long local paths are clipped on a phone (the layout's `body{overflow-x:clip}`): needs a browser.
- `db` limits on document id length (longest real slug seen: 162 characters, in `agent-builder-bootstrap`) and `db_list` paging at about 40 rows.
- no standing rule found: no DOMPurify and no shadow root.
- no standing rule found: raw HTML off, linkify off, images off, `https://`-only links.
- no standing rule found: a resumed run with a pre-change scratchpad builds no page.
- no standing rule found: `--resume` with a recorded link does not rebuild or republish.
- no standing rule found: modes that ingest nothing build no page and record no fallback.
- no standing rule found: live steps 6 and 12 may be "not run" and steps go on, required before the install.
- no standing rule found: `%REPORT%` is optional, `%DATA%` is required.
- no standing rule found: coverage of rows is the skill's rule, not checked by the script.
- no standing rule found: no `<step>` change to `cycle-step-return-format.md`, and a `--report-only` rebuild does not restore the page line.
- no standing rule found: unattended runs publish without asking (recorded as requirements Decision 9, taken as recommended and shown to Mark).
- no standing rule found: step 11 marked trivial stakes.
- How this was run: the reviewer came back as a background launch despite `run_in_background: false`; I waited for its report and spawned no second one. It ran on haiku. Its brief carried verbatim excerpts of the plan and requirements plus the paths to read them whole, not the two documents pasted in full. It was given all seven claims, not the skill's cap of five.
- Read only in part: `check.py` (lines 40-279, 2536-2735, 3690-4146 and searches), `run_skill_test.py` (lines 1-500), `wiki-promote.py` (lines 300-420 and searches), `_cycle_common.py` (lines 1-80), `_install_tooling.py` and `_wiki_config.py` (searches only), architecture pages 00, 10 and 50 (a short preview only).
- Not opened: wiki-cycle `reference.md`, the fixture scratchpads (searched), the other architecture pages. The cached-output previews of `SKILL.md`, `cases.json`, the decision page and pages 30 and 95 were then read whole.

VERDICT: KILL-ASSUMPTIONS FOUND
