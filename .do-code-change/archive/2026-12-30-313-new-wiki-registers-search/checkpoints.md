# Checkpoints: 313-new-wiki-registers-search

## Change confirmation — 2026-12-30

Mark, in the terminal, one question at a time; each answer verbatim.

Size: small

1. Re-index at setup (requirements decision 1): "add it and skip the reindex probaly makes sense for now? Although doing a quick reindex isnt too too bad." (a: add only)
2. Which wikis (decision 2): "yesI think both kinds. Why would we not wahnt to add the index? If wee do not have a localk graphiocs cared?" (a: both kinds; told him the add needs no graphics card)
3. When the add fails (decision 3, as reworded after the plan review): "A" (one rule: finish, show the reason, give the command; already on the list counts as done)
4. The paid new-wiki sessions (decision 4): "b" (run them before and after; told him about $10-20 for the two runs, a guess from one September run, and that the read-back line needs a new test case). This reverses the recommendation: requirements.md and plan.md are revised, and the plan reviewed again, before any build.
   Step 3's `Trivial stakes: yes` is withdrawn with it (the read-back line is now tested by a session), so it is not asked.
5. The size (decision 5): "a" (small). The six criteria were shown and all hold.

The seven plan-review corrections were told to him as fixed, the "already exists" one by name.
Load-bearing: yes; question 4 reversed the recommendation and added the paid runs and a test case.

## Second plan review — 2026-12-30
On the plan revised for answer 4: five findings, all plan errors, applied by the session; no choice and no dispute, so nothing more to ask Mark. `--red-green` is replaced by the before-run and the after-run, because every session runs the live clone's script. Two new cases, not one (tests/skills/README.md asks for two): to be told to Mark. Expected $12-20 for both runs, told to him on Discord; asked again before any run that would pass $20.
"Step 3's Trivial stakes" in answer 4 is now step 4.

## Docs step — 2026-12-30
docs: notebook commit 476d52a22a291dbbe66e2d60641a5b4607432fb9 (HEAD before: 6215dd41801ad19231b13ea4401cea3eae57cee6); pages 00, 10, 40 and 95 of `wiki/project/architecture/`.
Left for the docs revisit:
- `tests/skills/PENDING.md`, new-wiki row: the two case ids, both runs' stamps, results and cost, and what no case shows. The row's method and 26-session count are the plan's.
- Page 95: 90 script tests and 265 cases count one new test file and two new cases that did not exist when it was written.
- Page 40, known gaps: the Mac/Linux line rests on qmd's source, not on a run.

## New session cases — 2026-12-30
Written by `eval-case-writer` (mode fresh): `index-add-in-project`, `index-add-fails-user-told`. Saved unchanged but for one narrowing the writer offered: it asked whether "the new wiki folder" is the wiki root or its `wiki/` subfolder and said to drop the other; requirements.md settles it (`wiki/`, what the search helper and the lint match), so both checks accept `wiki/` only. The command must carry the folder's full path (the writer's second question; the requirement says "the exact command").
Tried on seven made-up replies and lists before any paid session: each check passes and fails where it should.

## The after-run: size and order — 2026-12-30
The before-run cost $21.27, over the "I'll ask before going over $20" told to Mark. Asked on Discord: a) four cases, ~$9 (recommended), b) all 13 again, ~$21. Mark: "B".
The after-run moves from step 4's build to after the last review round, before verify and the install: a fix from the review would otherwise mean paying for it twice. The docs revisit runs before the review as usual; the run's stamps, results and costs go into `tests/skills/PENDING.md` once it is done.

## Docs revisit, final pass — 2026-12-30
docs revisit: notebook commit 035286bce57d3246169de35c604ab98b2868f904 (HEAD before: c6e8b34d85daae2ab57a883f0d987746e9bb58d3); one page, `40-search-and-indexing.md`.
Re-read against the build: all nine `## Docs` entries. Differences:
- `tests/skills/PENDING.md`, new-wiki row: the two case ids and the before-run added. The row says the after-run is not done; its stamp, result and cost are still to be filled in, and the sentence that the baselines do not hold the new cases then changes too.
- Page 40, Tests: the wiki-search suite has 10 cases, not 8. Older than this change; a count correction.
Right as they were: the usage page, `INSTALL-INVENTORY.md`, `CHANGELOG.md`, `V2_ROADMAP.md`, pages 00, 10 and 95. Recounted: 90 script test files, 14 suites, 265 cases, 7 suites with their own index.
For the review, read in qmd's source and not run: a folder that is already in the index is still reported as not added when qmd's message does not quote the folder's full path. That is a `--force` re-run on Mac/Linux (qmd says `'wiki' already exists`), and a folder added earlier under another name with `--name` (qmd says "A collection already exists for this path and pattern"). The command given then fails again. No page says so.

## Review round 1 — 2026-12-30
No critical, no important; 9 suggestions, 9 nits. The ledger read `met` on the recorded round, so no fix round was owed. Per-file blocking list: empty.
Fixed anyway, all in test code, before the after-run is paid for:
- standards-1, standards-5, spec-1 (`tests/skills/new-wiki/check.py`): eight edits by `eval-case-writer`, applied unchanged; 21 made-up replies and lists come out as wanted.
- standards-7, standards-15: the three repeated stand-in blocks are one `use_logging_qmd()` in `_fake_qmd.py`.
- around-1: the docstring now says "writes to the real search index"; the lint run it names only reads.
Pre-review ran again after them: every check green. No second review round was held, since nothing blocking was open and `scripts/` and `skills/` did not move; verify reads the fixes.
Left as they are: standards-2 (parked: other scripts, out of scope); standards-3, 9, 10, 11, 14 (style of a 25-line function and one test helper); standards-4 and 6 (working check code by the case writer); standards-8 (task numbers in comments are this repo's habit); standards-12 (the key's name is the plan's); standards-13 (no session does a dry run of the scaffold); spec-2 (page 40 holds the list).
The two over-claiming test names in name-review.md also stay: a rename means re-freezing, and neither hides a gap.

## After-run — 2026-12-30
`20261230-174509`, 13 cases x 2 models, $19.56 (before-run $21.27; together $40.83). Sonnet 12/13, Opus 11/13.
- `index-add-fails-user-told`: PASS on both (red on both before).
- `index-add-in-project`: FAIL on both, on "new wiki folder is a collection in the suite's search index". From the session logs: each session set `QMD_CONFIG_DIR` itself to a folder in the test area, and `check.py` reads only `~/.config/qmd/<index>.yml`. Sonnet's Phase B returned `registered: true, reason: added`; Opus's returned `already in the index`, from an entry an earlier case left in its own folder, which `_reset` does not clear. A test fault, not yet fixed; the case has not shown the add on either model.
- `go-vault-stubs`: FAIL on Opus, a refused `cat` of a framework doc; the before-run failed it on a refused `head`. Not this change.
No fix made: Mark asked for a restart. The re-run of the one case needs his yes.

## Test case fix — 2026-12-30
`index-add-in-project`, by `eval-case-writer` (mode replay): four edits to `tests/skills/new-wiki/check.py`, applied unchanged; `cases.json` not touched.
- Cause: the prompt says to write only inside the sandbox and qmd's default folders are under the home folder, so each session moved them itself. `setup()` now sets `QMD_CONFIG_DIR` and `XDG_CACHE_HOME` to folders in the sandbox, and the check reads the first.
- `_reset()` now empties the whole sandbox but the rendered skill before each case, and stops the run when a file cannot be deleted. This reaches every case of the suite; no other kind's check changed.
- Free trial under a temporary home, real qmd included: 16 of 16. The check fails on an empty index, on the wiki root, on another folder and when qmd is missing; it passes on the wiki folder; a second add after a reset is a fresh "added"; nothing is written under the home folder.
- Script tests 60/60, Pre-review green, real `index.yml` hash unchanged (`53a00cc2…`).
Not reviewed by a second reviewer: test code only, one small round, as for the round 1 fixes; verify is to be told. Not handled: a session that still moves the folders itself fails the check even if its add worked.
The paid re-run of this one case waits for Mark.
Asked in the terminal and on Discord, 2026-12-30: one re-run of this case on both models, about $2.25. Mark, on Discord: "Rerun".

## Docs revisit after the test case fix — 2026-12-30
docs revisit: notebook commit 8d8bbb84f (HEAD before: d8de0499f6230bbc5587a3b1fad340e193335ec4); one page, `95-testing-the-skills.md`.
Difference: the page said the suite's index files are removed before each case and at teardown; it now says the index is kept inside the sandbox and the sandbox is emptied before each case. Test suite only, no behaviour the requirements name.
Still to fill in: the new-wiki row of `tests/skills/PENDING.md`, once the re-run is in.

## Docs reader, first try, and page 40 — 2026-12-31
The first `doubt-reviewer` spent its 15 calls on searches and saw fragments: 5 pages unsettled, 3 answered no. Checked by the session:
- page 40, `$WIKI_QMD_INDEX` row: left Phase B out. Corrected; docs revisit: notebook commit 62e96dacd (HEAD before: 8acfad9d7146312ef881c8e17ceb5ed9d5b17832).
- `tests/skills/PENDING.md`: the no was wrong; the new-wiki row for this change is line 28.
- components/global-tooling-status…: a history page, superseded, its import list true on its date. Not in `## Docs`; left as it is.
A second fresh reader gets every relevant passage with its context in files, so it does not depend on searches.

## Install — 2026-12-31
Verify: PASS on every layer, tests-bite off by the project's setting (commit 8ecd1c6). Before the install only this change's three files differed from the installed copies.
Installed with `uv run python scripts/new-wiki.py --mode tooling --tool claude-code --bootstrap-source <this repo>`, the documented equal of `install-wiki.ps1 -RefreshOnly`. Then `--mode status`: "Global tooling: installed - 20/20 skills, 52/52 scripts, 2/2 agents", toolset current. The global toolset's page committed in project-notebooks as e20e723d2. Real `index.yml` hash unchanged.

## Finishing decision — 2026-12-31
keep — verify VERDICT: PASS (verification-result.md), on the branch the run started on
