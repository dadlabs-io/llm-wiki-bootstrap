# 2026-12-30 313-new-wiki-registers-search — /new-wiki adds the new wiki to the search index, and never fails the scaffold over it

## TL;DR
Phase B of `new-wiki.py` now runs `qmd collection add` on the new `wiki/` folder, for a vault notebook and an in-project wiki alike, with no re-index. When qmd is missing or the add fails, the scaffold still finishes with exit 0, says why, and gives the command to run by hand as the last line of `next_steps`. Before, `/new-wiki` never added the wiki, so `/wiki-search` would have found nothing in it (seen live 2026-12-28 on the assistant project). The change was kept on main, where the run started, and installed globally on 2026-12-31.

## What changed
- No test can reach the real index, before any code could
- Two new session cases exist, and both fail before the change
- Phase B adds the new wiki to the search index, and never fails over it
- `/new-wiki`'s text and the docs say what the scaffold now does

New tags: `new-wiki` (skills).

## Why: decisions and exclusions
**Decisions**

All five confirmed by Mark 2026-12-30 (checkpoints.md).

- decision 1 (re-index): the scaffold runs `qmd collection add` only, and no re-index. This departs from the card's "then re-index". Why: the add already indexes the new pages and search finds them; a re-index would refresh every notebook on the machine and wait for the GPU, to embed a few starter pages; the first promotion re-indexes anyway. Alternative: run `wiki-qmd-query.py --reindex` after the add, as the card says.
- decision 2 (which wikis): every wiki Phase B creates is added, in-project ones included. Why: the lint reports both kinds and the missing step is the same; one path in the code. The only case seen live is a vault notebook. Alternative: vault notebooks only.
- decision 3 (anything that goes wrong): one catch-all. qmd missing, failing or not answering in time: the scaffold still finishes with exit 0, the reason is shown, and the exact command to run by hand is in `next_steps`. "Already exists" counts as done only when qmd names this wiki folder; for any other folder it is a failure like the rest. Alternative: fail the scaffold, which the card rules out.
- decision 4 (paid model runs): run new-wiki's paid test sessions before and after the change, as the card says (Mark, 2026-12-30, "b", over the recommendation to skip them; he was told about $10-20 for the two runs). One new case is added in which the add fails, so the sessions show whether the session passes on the reason and the command: red before, green after. The "before" run comes after the suite has its own search index and before `/new-wiki` changes. Alternative: skip them and note that line as unproven.
- decision 5 (size): small. Checked against the six criteria: the open choices are the four above, answered at the one confirmation; nothing outside `new-wiki.py` uses what changes; no schema change; building and testing it writes no live data (in use, it adds one collection to the search index, which is the request); no file in the HIGH list (the only process started is the local qmd); no existing refusal changes. Alternative: the full path, with a separate requirements confirmation and a red-team.

**Exclusions**

- No re-registering of existing notebooks, and no removal of a collection when a notebook is deleted or moved.
- The global toolset stays out of the index.
- No change to `wiki-qmd-query.py`, `wiki-lint-mechanical.py` or `wiki-promote.py`.
- No new interview question or flag in `/new-wiki`.
- No qmd install.

## What the review found
One round, 18 findings: 9 suggestions and 9 nits, none blocking. Six were fixed, all in test code; twelve stay open.

No second review round was held. The fixes to round 1, and the later correction of the test case `index-add-in-project`, are test-code changes that no second reviewer read; verify read both in full.

- standards-1 (suggestion): both new branches of the suite's `check.py` hold the same line. Addressed.
- standards-2 (suggestion): the by-hand `qmd collection add` command is built here while two other scripts print the same instruction. Open, parked: those scripts are out of scope.
- standards-3 (suggestion): `_register_in_search` returns the same three fixed keys at four places; a `TypedDict` would name them. Open, kept.
- standards-4 (suggestion): `_index_collections` in `check.py` handles quoted values no real index file here has. Open, kept.
- standards-5 (suggestion): the check "says the new wiki is not in the search index" accepts unrelated sentences. Addressed.
- standards-6 (suggestion): `_add_command` in `check.py` is one nested pattern a reader has to decode. Open, kept.
- standards-7 (suggestion): the same two stand-in lines change the process's environment at import in three test files. Addressed: one `use_logging_qmd()`.
- standards-8 (suggestion): task numbers in comments. Open, kept: this repo's habit.
- standards-9 (nit): the success return of `_register_in_search` sits three levels down. Open, kept.
- standards-10 (nit): `WIKI_QMD_INDEX` is read inside the function. Open, kept.
- standards-11 (nit): the `200` in `[:200]` has no name. Open, kept.
- standards-12 (nit): `registered` means "in the search index" here and "in the notebook registry" elsewhere. Open, kept: the plan's name.
- standards-13 (nit): a dry run returns `registered: False` with no `fix`, while the skill says to give `fix` whenever `registered` is false. Open, kept: no session does a dry run of the scaffold.
- standards-14 (nit): a test helper records checks and also returns the reason. Open, kept.
- standards-15 (nit): `STAND_IN` is opened with no word on who owns it. Addressed.
- spec-1 (suggestion): the check "gives the reason the add failed" can fail a right reply and pass one that gives no reason. Addressed.
- spec-2 (nit): page 00 names only `qmd cleanup` as manual. Open, kept: page 40 holds the whole list.
- around-1 (nit): the stand-in's docstring claimed more than the tests do. Addressed.

The name review also found two test names that claim too much; they stay, because a rename means re-freezing.

## The paid test runs
Two suite runs and one re-run of a single case, $43.32 in all. Mark had been told about $10-20 for the two runs; the first alone passed that, and he was asked before each of the other two.

- Before-run `20261230-165329`, 13 cases on two models, $21.27: both new cases failed on both models, as they should.
- After-run `20261230-174509`, the same 13, $19.56: `index-add-fails-user-told` passed on both. `index-add-in-project` failed on both, a test fault: the sessions had moved qmd's folders to where the check did not look.
- Re-run `20261230-192418` of `index-add-in-project` alone, after the test was corrected, $2.49: passed on both.

What they do not show:

- **The Sonnet pass of `index-add-in-project` rests on an add the session made by hand.** Its Phase B did return `registered: true`, but into a folder the session had chosen; the check read the by-hand entry. Opus's pass is the proof.
- **The older new-wiki cases have not run on the corrected suite.** The correction empties the whole sandbox before each case, so it reaches all of them.
- `go-vault-stubs` failed on Opus in both full runs, on a refused shell command; it failed before the change too.

## What was verified
- tests: PASS — each run fresh with `uv run python tests/scripts/<file>`, each exit 0: test_new_wiki_search_index.py "60/60 passed", test_promote_backlinks.py "14/14 passed", test_local_folder.py "23/23 passed", test_standalone.py "40/40 passed", test_tooling_state_seam.py "23/23 passed", test_git_hooks_optin.py "17/17 passed", test_global_toolset.py "91/91 passed", test_seeded_local_files.py "324/324 passed". The project root has no `CONSTRAINTS.md`, so it adds no check.
- diff-contains-fix: PASS — `git diff b35251a --stat` lists all 17 files of the plan's `## Scope`, `scripts/new-wiki.py` (`_register_in_search`, its call at B8.5, `search_index`, `fix`) among them; `git status --short` is empty, so nothing is uncommitted or untracked.
- findings-addressed: PASS — review-ledger.py query exit 0, "review-ledger: met - no open blocking item, every verdict current (0 closed, 18 non-blocking), 1 round(s)". Round 1 has no critical and no important finding, so no site was owed a re-read.
- frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 29 entries checked (+ 951 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (447 frozen green, each with its reason)". Details below the coverage map.
- coverage: PASS — every criterion has a row in the map below, each `existing` or manual by the plan's own marking with its check run. The weakest is row 23: Sonnet's PASS there does not prove the scaffold's add.
- bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (781 added, 46 removed lines checked)"
- in-scope: PASS — scope-guard.py check exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" (13 touched since the baseline)
- tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)". implement-log.md records a hand pass with 31 of 33 killed; it was not run again here.
- docs: PASS — compare exit 0, "scope-guard: exit 0 - PASS: the files changed and created are the files the plan named"; names exit 0, "docs-check: exit 0 - PASS or n/a: no doc names a removed or renamed name (the verdict line above says which)", 23 pages flagged; reader docs-reader.md, 23 rows, no `no` row, content sha eca5c9e5a9a673e2de845a64d1d916323ca70e1b equal to `git log -1 --format=%H -- . ':!.do-code-change'` now.

The coverage map is in verification-result.md. The two survivors of the hand mutation pass are both the 120 s limit, which has no test on purpose.

After verify, the change was installed; `--mode status` said installed and current, the toolset included, and the toolset's page was committed in project-notebooks (e20e723d2).

## Still open, outside this change
The seven lines of parked.md, read by the reviewer or in the logs and not run:

- `scripts/new-wiki.py:202` `_upsert_registry`: a `linked-notebooks.json` that does not parse is taken as empty and written back, so every other notebook's entry is lost with no warning. The same shape at `:1292` and `:1337` for `~/.claude/wiki-config.json`.
- `scripts/new-wiki.py:1424`: in the default global mode the Drive sign-in looks for its script in the project's own `.claude/wiki-scripts`, which Phase B does not fill, so it reports the script missing and the sign-in never starts.
- `scripts/new-wiki.py:1232`, `:1237`, `:1278`: a re-run with `--force` overwrites a hand-edited `HOME.md`, `README.md`, `_MAP.md` and the `local/` README.
- `install-wiki.ps1:324`, `install-wiki.sh:287`: the closing line says to read `llm-wiki/README.md`, which does not exist for a vault notebook.
- The command `qmd collection add` is written out in three scripts (`new-wiki.py`, `wiki-lint-mechanical.py`, `wiki-qmd-query.py`): one shared `qmd_add_command` beside `qmd_command` in `_wiki_config.py` (standards-2; those files are outside this change's scope).
- Mac and Linux, read in qmd's source, not run: every collection is named `wiki`, so a second wiki's add fails and a search of the notebook does not match. Nobody has reported it.
- `tests/skills/new-wiki/check.py`, `index-add-in-project`: the check passes when the session adds the wiki by hand, as Sonnet did in `20261230-192418`; reading `search_index` from Phase B's own output would close it (for `eval-case-writer`, and one paid run).

Also open, from verify: no test in the repo covers the emptied sandbox or the suite's two new folder settings (`QMD_CONFIG_DIR`, `XDG_CACHE_HOME`).

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-30-313-new-wiki-registers-search/`.

- [budget.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/checkpoints.md)
- [docs-flagged.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/docs-flagged.md)
- [docs-reader.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/docs-reader.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/doubt-log.md)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/name-review.md)
- [parked.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/parked.md)
- [plan-review.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/plan-review.md)
- [plan.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/plan.md)
- [pre-review-green.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/pre-review-green.json)
- [readonly-plan-review.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/readonly-plan-review.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/review-report-round-1.md)
- [scope-baseline.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-30-313-new-wiki-registers-search/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-12-30 312-promote-holds-unparsed-frontmatter, the previous change](2026-12-30-312-promote-holds-unparsed-frontmatter-wiki-promote-holds-back-a-stag.md)
- [Global toolset: one notebook for every tooling doc](../decisions/global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md): why the toolset stays out of the index
- [Improver pass 2026-12-29-mixed](../skill-suggestions/2026-12-29-mixed-skill-suggestions.md): the suggestion this change answers
- [Install and setup](../architecture/10-install-and-setup.md), Phase B
- [Search and indexing](../architecture/40-search-and-indexing.md), Indexing
