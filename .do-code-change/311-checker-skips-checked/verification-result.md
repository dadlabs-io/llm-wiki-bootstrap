# Verification result: 311-checker-skips-checked

Fixed point 65949f2, HEAD e824ab5, branch main, tree clean before this file was written. Run 2026-12-29 by an architect who did not write the change.

## Layers

tests: PASS — `uv run python tests/scripts/test_cycle_scope.py` "340/340 passed"; `uv run python tests/scripts/test_checker_hold.py` "12/12 passed". No `CONSTRAINTS.md`, so no further proving command.
diff-contains-fix: PASS — `git diff 65949f2 --stat` lists all 8 files the plan's `## Scope` names, `scripts/wiki-cycle-scope.py` and `tests/scripts/test_cycle_scope.py` among them; `git status --short` printed nothing, so all are committed and none is untracked.
findings-addressed: PASS — review-ledger.py exit 0, "review-ledger: met - no open blocking item, every verdict current (2 closed, 13 non-blocking), 4 round(s)". Both important findings re-read at their sites: spec-1, `test_cycle_scope.py:2206-2218` now tests the usage line, the `checker` paragraph and `cmd_checker`'s docstring; spec-5, `INSTALL-INVENTORY.md:58` states the exception before all three selection rules.
frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 25 entries checked (+ 942 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (444 frozen green, each with its reason)"
coverage: PASS — the table below: every row `existing`, or `manual` where the plan marks it; step 2's install half is the finish's, on its own line.
bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (199 added, 77 removed lines checked)"
in-scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 5 touched file(s), all inside the declared scope"
tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)", "VERDICT: OFF"
docs: PASS — compare exit 0, "scope-guard: PASS - 8 file(s) changed or created since 65949f20cf6c, every one named by the plan, and every literal path it names changed"; names exit 0, "docs-check: PASS - no doc names a removed or renamed name; 15 pages flagged for the reader in docs-flagged.md"; reader 15 of 15 `yes`, no `no` row, its sha dab20ae3398ed09e64a1285c375362af9639bd51 equal to the `git log` output taken last before this file.

## Coverage map

Tests are in `tests/scripts/test_cycle_scope.py` unless named; each was read.

| Step | Rule | Expected, with its negative | Test | Status |
|---|---|---|---|---|
| 1 | checked entries are left out | of `pass`, `fix` corrected, `fix` uncorrected and none, only the last two are in the scope file | checker_leaves_out_entries_already_checked (first check) | existing |
| 1 | the summary line | "2 of 4 staged entries", 2 already checked, names `--recheck` | the same (second check, whole line compared) | existing |
| 1 | `--recheck` | all four are listed; the line has no "already checked" text | checker_recheck_lists_checked_entries (two checks) | existing |
| 1 | failure: a sidecar that is not JSON | exit 1, one error line naming the file | checker_stops_on_an_unreadable_sidecar (first check) | existing |
| 1 | the same failure | no scope file is written | the same (second check) | existing |
| 1 | the help text says the same | usage line, `checker` paragraph and `cmd_checker`'s docstring | checker_docstrings_name_recheck_beside_already_checked_entries (three checks: the words are there, not the full rule) | existing |
| Invariant 1 | no verdict: the length, size and spot-check rules as before | long transcript, big raw and spot check are picked; short, small and raw-less entries are not | the `checker:`, `checker #105`, `checker at 5 minutes` and `checker #202` checks, lines 139-199 | existing |
| Invariant 2 | an uncorrected `fix` is still held from promotion | `--check` exit 1, `--auto` exit 4, it stays staged; the passed one is promoted | `tests/scripts/test_checker_hold.py`, section 2 | existing |
| 2 | each doc line read against step 1's tests | no line says more than the tests or the code show | manual check run here, below | manual (plan-marked) |

finish: step 2 — checked by the finish. This is its install half only: `install-wiki.ps1 -RefreshOnly`, then `--mode status` installed and current.

**Step 2's manual check.** I read the changed lines of the six repository docs and the two notebook pages against the tests above. Claims no test pins, read in the code:
- "`--recheck` reads no sidecar": `cmd_checker` tests `not args.recheck and already_checked(...)`, so the lookup is never reached.
- "ingested again is checked again": `scripts/wiki-update.py:1279-1310` builds the sidecar new, with no `checker` key.
- "all of them since 2026-10-31": the installed `wiki-checker-config.json` holds `sample_every` 1.

## Beside the layers

- **Install.** `uv run python scripts/new-wiki.py --mode status` says `stale` now: `wiki-cycle-scope.py` and three toolset docs (`wiki-cycle.md`, `wiki-checker.md`, `cycle-step-return-format.md`), all files of this change. Giving that half to the finish is a judgment: the skill gives no row to what is done only after verify passes, and the dispatch says the install is planned then, but `plan.md` does not say so. The finish must show it installed and current.
- **The retired test.** `checker_leaves_out_a_passed_entry_whose_sidecar_holds_curly_quotes` passes the script as retired with a reason and gone. The skill describes a retirement as on the user's word; `checkpoints.md` says this one was "not asked of Mark" and rests on review findings standards-1 and spec-3. It was new in this run, and the em-dash test in its place makes the same assertion. `checker_reads_a_utf8_sidecar` was also retired, as a rename.
- **Frozen green in this run's file**, reasons as recorded and not re-run here:
  - the em-dash test: "coverage of code already written; fails on a planted copy that reads the sidecar as ascii (336/340, four planted bugs, four failures)"
  - the docstring test: "the help text already existed; each of its three checks fails on a planted copy without the words (336/340, four planted bugs, four failures)"
  - the two retired tests: coverage of code already written, to kill the mutant that reads the sidecar as ascii
  - five from earlier changes, re-frozen here with their older reasons: unfinished_names_runs_without_report, unfinished_offers_only_the_close_out_without_a_scratchpad, mark_interrupted_rewrites_the_first_status_line_only, unfinished_offers_resume_or_close_as_one_choice, left_undone_reads_a_step_result_with_no_status_as_unknown
  - a sixth, the same way: left_undone_mode_table_matches_skill
  - the other green entries are earlier changes', in `.do-code-change/test-freeze.json`
- **The 18 re-frozen tests** give "style only" as the reason. I compared the two versions of the file as syntax trees, reading `l` as `ln`: apart from the new block, three assignments lost their unused name and kept their call, and nothing else differs.
- **Freeze limit.** `checked_nb` and `checker_run`, the new tests' helpers, are nested in the file's `with` block; `implement-log.md` says no frozen hash covers them.
- **Mutation.** `implement-log.md` reports a hand pass of 29 mutants, 27 killed; the survivors are M14 (`OSError` not caught) and M15 (`AttributeError` not caught). That is the implementer's claim, not re-run here, and not the layer's verdict.
- **Open, non-blocking.** standards-2 and spec-7 read `open` only because the ledger cannot see the notebook; its commit cb2e2d05 changed both sites as asked. The five round-4 findings are unfixed: the wording ones are in `parked.md`, the repeated rule is accepted in `checkpoints.md`.
- **A disagreement on one page.** The docs reader says `50-quality-and-promotion.md:270` holds; review round 4 (spec-8, a suggestion) says it lacks the exception. The layer follows the reader's rows, and the line is parked.

VERDICT: PASS
