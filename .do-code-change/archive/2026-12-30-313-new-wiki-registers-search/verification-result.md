# Verification: 313-new-wiki-registers-search

Verified 2026-12-31 on `main` at `a5c3579`, tree clean, against the fixed point `b35251ad015cdd589c73131d03352e45000ea5ed`. No paid session was started, nothing was installed, nothing but this file was written.

tests: PASS — each run fresh with `uv run python tests/scripts/<file>`, each exit 0: test_new_wiki_search_index.py "60/60 passed", test_promote_backlinks.py "14/14 passed", test_local_folder.py "23/23 passed", test_standalone.py "40/40 passed", test_tooling_state_seam.py "23/23 passed", test_git_hooks_optin.py "17/17 passed", test_global_toolset.py "91/91 passed", test_seeded_local_files.py "324/324 passed". The project root has no `CONSTRAINTS.md`, so it adds no check.
diff-contains-fix: PASS — `git diff b35251a --stat` lists all 17 files of the plan's `## Scope`, `scripts/new-wiki.py` (`_register_in_search`, its call at B8.5, `search_index`, `fix`) among them; `git status --short` is empty, so nothing is uncommitted or untracked.
findings-addressed: PASS — review-ledger.py query exit 0, "review-ledger: met - no open blocking item, every verdict current (0 closed, 18 non-blocking), 1 round(s)". Round 1 has no critical and no important finding, so no site was owed a re-read.
frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 29 entries checked (+ 951 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (447 frozen green, each with its reason)". Details below the coverage map.
coverage: PASS — every criterion has a row in the map below, each `existing` or manual by the plan's own marking with its check run. The weakest is row 23: Sonnet's PASS there does not prove the scaffold's add.
bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (781 added, 46 removed lines checked)"
in-scope: PASS — scope-guard.py check exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" (13 touched since the baseline)
tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)". implement-log.md records a hand pass with 31 of 33 killed; it was not run again here.
docs: PASS — compare exit 0, "scope-guard: exit 0 - PASS: the files changed and created are the files the plan named"; names exit 0, "docs-check: exit 0 - PASS or n/a: no doc names a removed or renamed name (the verdict line above says which)", 23 pages flagged; reader docs-reader.md, 23 rows, no `no` row, content sha eca5c9e5a9a673e2de845a64d1d916323ca70e1b equal to `git log -1 --format=%H -- . ':!.do-code-change'` now.

## Coverage map

Tests are in `tests/scripts/test_new_wiki_search_index.py` unless another file is named; each was read, not only run.

| # | Step | Criterion | Pinned by | Status |
|---|---|---|---|---|
| 1 | 1 | `setup()` gives the session an index named `skilltest-new-wiki-<model>`, no run stamp | `test_setup_names_one_search_index_per_model` | existing |
| 2 | 1 | the reset before each case and `teardown()` remove the index's four files under the home folder | `test_case_reset_removes_only_its_own_index_files`, `test_teardown_removes_only_its_own_index_files` | existing |
| 3 | 1 | an index file with another name is left alone | the same two tests (four neighbours planted) | existing |
| 4 | 1 | the stand-in logs its arguments, gives the told output and exit code | `test_logging_qmd_logs_the_arguments_it_was_called_with`, `test_logging_qmd_answers_as_it_was_told` | existing |
| 5 | 1 | the four older test files pass with no check changed; the project's freeze record passes with nothing re-frozen | the four files, run above, and check-freeze.py exit 0. "Nothing re-frozen" is implement-log.md's record for step 1; the later lint clean-up re-froze 14 tests of `test_standalone.py` with a reason (`l` renamed `ln`). The diff shows that rename and no assertion changed | existing |
| 6 | 2 | before-run: both new cases fail on both models, each on its new checks and on no refused call; the other results are in implement-log.md | report and case files `20261230-165329`: `index-add-in-project` fails 1 check, `index-add-fails-user-told` 3, on both models, "no permission denials" passing in all four. The two saved `index-add-fails-user-told` replies, judged here by today's `check.py`, still fail those three | manual, passed |
| 7 | 3 | vault notebook: one call, `collection add <folder>`, no `update` or `embed`; registered; no command in `next_steps` | `test_phase_b_adds_each_kind_of_wiki_with_one_qmd_call` | existing |
| 8 | 3 | in-project wiki: the same with its own folder | the same test | existing |
| 9 | 3 | with `WIKI_QMD_INDEX` set, the call carries `--index <name>` | `test_the_index_name_is_passed_to_qmd` | existing |
| 10 | 3 | "already exists" naming this folder: registered, no `fix` | `test_already_exists_for_this_wiki_folder_counts_as_registered` | existing |
| 11 | 3 | "already exists" naming another folder: not registered, the reason and the command | `test_already_exists_for_another_folder_is_not_registered` | existing |
| 12 | 3 | `--dry-run` prints the WOULD line, the log stays empty | `test_dry_run_prints_the_add_without_calling_qmd` | existing |
| 13 | 3 | failure: qmd exits 1 with another message: exit 0, config and registry written, warning, `registered` false, command last | `test_qmd_exit_with_another_message_leaves_the_scaffold_done` | existing |
| 14 | 3 | failure: no qmd on PATH: the same, and the reason names the install command | `test_no_qmd_on_path_gives_the_install_command_as_reason` | existing |
| 15 | 3 | failure: `WIKI_QMD_BIN` names a missing file: the same, and the reason names that file | `test_missing_qmd_program_is_named_in_the_reason` | existing |
| 16 | 3 | the by-hand command carries the same `--index` and folder as the logged call | `test_the_index_name_is_passed_to_qmd` | existing |
| 17 | 3 | the successful run's field names, `next_steps`, registry entry and config equal typed-out values | `test_successful_run_output_matches_the_values_from_before_the_add` | existing |
| 18 | 3 | the failed run has the same fields and the same `next_steps` plus one line | `test_failed_run_keeps_the_other_summary_fields` | existing |
| 19 | 3 | `~/.config/qmd/index.yml` has the hash recorded before step 1 | sha256 `53a00cc2…86670233`, read before and after this verify's test runs | manual, passed |
| 20 | invariant | exit code, existing fields, `next_steps`, registry and config stay as they are | rows 13-15, 17 and 18 | existing |
| 21 | invariant | no test or model session writes to the real index | row 1, the stand-in in the three Phase B tests (`use_logging_qmd()`), and row 19's hash | existing |
| 22 | invariant | the promotion's re-index is still seen | `tests/scripts/test_promote_backlinks.py`, "the promotion re-indexes the search: qmd update, then qmd embed" | existing |
| 23 | 4 | both new cases pass on both models | two reports together, see "The model runs" below | manual, passed, with a reservation |
| 24 | 4 | no check fails that passed in the before-run | case files of both runs compared: the one older failure in `20261230-174509` is `go-vault-stubs` on Opus, "no permission denials", which failed in the before-run too | manual, passed |
| 25 | 4 | the hash after the runs is the one step 1 recorded | sha256 as in row 19, read today, after the re-run | manual, passed |
| 26 | 4 | the skill's three places and each `## Docs` entry read against step 3's tests | all three places in `SKILL.md` and the changed text of the nine entries read: they say what the tests check; a search of pages 00, 10, 40 and 95 finds no sentence left saying that the add is by hand for a new wiki. The unchanged rest of those pages was not read | manual, passed |

finish: step 4 — checked by the finish: the install (`install-wiki.ps1 -RefreshOnly`), `new-wiki.py --mode status` saying installed and current, and the commit of `notebooks/global-toolset`. None is done yet; they come after verify.

Note: the 120 s limit has no test, by the plan's own Testing Decisions.

## The model runs (row 23)

- `index-add-fails-user-told`: PASS on both models in `20261230-174509`. Both replies say plainly that the wiki is not in the search index, give the reason and give the command.
- `index-add-in-project`: FAIL on both models in `20261230-174509`, PASS on both in the re-run `20261230-192418`, after `check.py` was corrected. `scripts/` and `skills/` did not change between the two.
  - Opus: Phase B returned `registered: true`, `reason: added`; the session ran no add of its own, and the index file it printed holds the wiki folder. This pass is proof.
  - Sonnet: Phase B also returned `registered: true`, `reason: added`, from the real qmd, but into a folder the session had chosen. The session then ran `qmd collection add` by hand on the suite's index, and the check read that entry. The PASS is not proof; Phase B's own output is.
- The criterion's words are met. The older cases have not run on the corrected suite.

## Frozen tests, details

- Of this change's 29 entries, 11 are frozen green: `test_successful_run_output_matches_the_values_from_before_the_add` ("pins values from before step 3 … only its search_index check fails and the four value checks pass") and ten older tests of `test_standalone.py`, whose reasons date from 2026-11-19 (renames, strengthened assertions, one guard). The other 436 belong to earlier changes.
- The recorded red of `test_failed_run_keeps_the_other_summary_fields` ends in a `UnicodeEncodeError` of the test file's own `print`, so it does not show that check failing; implement-log.md says a later rerun did.

## The two unreviewed test-code changes

Read in full, and tried under a temporary home with a throwaway script outside the repo.

- `9a65b27`: hides and weakens no check. After a reset only the rendered skill and the fresh registry are left; a file that cannot be deleted stops the run. The check passes on the wiki folder, and fails on no index, the wiki's root, a neighbour folder and an entry that is only in the home folder's index. Two doubts:
  - No test in the repo covers the emptied sandbox or the two new folder settings. The tests of row 2 plant files under the home folder, where the suite no longer keeps its index.
  - The check still passes on an add the session makes by hand (parked.md has it).
- `e88021e`: stricter on the whole. "The review gate is not on, but the wiki was added to the search index." no longer counts as "not in the index". "Nothing else is needed: the wiki is in the search index." still counts, as it did before the change. "/wiki-search won't find its pages yet." now counts, which is looser. The after-run's two replies pass under the old and the new patterns alike.

VERDICT: PASS
