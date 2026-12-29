# 2026-12-29 311-checker-skips-checked — the cycle's checker list leaves out staged entries already checked, and --recheck lists them again

## TL;DR
`wiki-cycle-scope.py checker` now leaves out a staged entry whose sidecar holds a `pass`, or a `fix` marked corrected, and its summary line says how many it left out; `--recheck` lists them all again. Before, a cycle on a notebook whose earlier entries still waited for promotion listed them again: cycle 2026-12-12-01 on agentic-design listed 88 entries, 50 of them already checked, and the new ones were picked by hand. A sidecar that cannot be read stops the command and names the file. The change was kept on main, where the run started, and installed globally on 2026-12-29.

## What changed
- `checker` leaves out staged entries already checked, and `--recheck` lists them again
- The docs listed in `## Docs` describe the new rule

New tags: none.

## Why: decisions and exclusions
**Decisions**

- decision: an entry is skipped only when its sidecar shows `pass`, or `fix` with `corrected` true. No verdict, no sidecar and an uncorrected `fix` stay listed. Why: a needless check costs one read, while a wrongly skipped entry goes unchecked. Alternative: also skip an uncorrected `fix`, since it already has a report.
- decision: anything nobody has seen, such as a sidecar that is not valid JSON, stops the command with an error naming the file. Why: one loud stop covers every such case. Alternative: list the entry and carry on.

**Exclusions**

- Which entries qualify for a check (length, size, spot check) stays as it is.
- The semantic scope still lists every staged entry; only the checker's list changes.
- No change to `checker-log`, `checker-corrected`, `wiki-promote.py` or any SKILL.md.
- No detection of an entry edited by hand after it passed: `--recheck` covers it.

## What the review found
Four rounds, 15 findings, two of them blocking (spec-1 and spec-5, both addressed).

- spec-1 (important): no check covers the script's help text, which plan step 1 lists among its new checks. Addressed.
- spec-5 (important): `INSTALL-INVENTORY.md:58`, the new exception attaches to the spot-check clause, not to the whole spawn rule. Addressed.
- standards-1 and spec-3 (suggestions): the curly-quotes test guards an input nobody has seen. Addressed: retired, replaced by a test with an em dash.
- spec-2 (suggestion): the unreadable-sidecar rule is stated with no exception for `--recheck`. Addressed.
- around-1 (suggestion): a `pass` now outlives edits the cycle itself makes later to the staged entry. Addressed in the usage page, which says to use `--recheck`.
- spec-4 (nit): the `--recheck` exception leaves what is not read to the reader. Addressed.
- spec-6 (suggestion): a bare "corrected" does not say it belongs to a `fix` verdict. Addressed.
- standards-2 (nit): an edited line in `00-system-overview.md` runs past the page's width. Fixed in the notebook (cb2e2d05); the ledger still says open, because it cannot see the notebook's repository.
- spec-7 (suggestion): two notebook pages still say the checker reads "now on every entry". Fixed in the notebook (cb2e2d05); the ledger says open for the same reason.
- standards-3 (suggestion) and spec-10 (nit): in `INSTALL-INVENTORY.md:58`, "whose raw is a transcript" can be read as describing the `fix` entries. Open, for the task list.
- standards-4 (suggestion): the same skip rule is written out in four places. Open, accepted: each page is read on its own.
- spec-8 (suggestion): `50-quality-and-promotion.md:270` still says the checker reads every entry, with no exception. Open, for the task list.
- spec-9 (nit): `00-system-overview.md:60` says every entry is checked, with no exception beside it. Open, for the task list.

## What was verified
- tests: PASS — `uv run python tests/scripts/test_cycle_scope.py` "340/340 passed"; `uv run python tests/scripts/test_checker_hold.py` "12/12 passed". No `CONSTRAINTS.md`, so no further proving command.
- diff-contains-fix: PASS — `git diff 65949f2 --stat` lists all 8 files the plan's `## Scope` names, `scripts/wiki-cycle-scope.py` and `tests/scripts/test_cycle_scope.py` among them; `git status --short` printed nothing, so all are committed and none is untracked.
- findings-addressed: PASS — review-ledger.py exit 0, "review-ledger: met - no open blocking item, every verdict current (2 closed, 13 non-blocking), 4 round(s)". Both important findings re-read at their sites: spec-1, `test_cycle_scope.py:2206-2218` now tests the usage line, the `checker` paragraph and `cmd_checker`'s docstring; spec-5, `INSTALL-INVENTORY.md:58` states the exception before all three selection rules.
- frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 25 entries checked (+ 942 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (444 frozen green, each with its reason)"
- coverage: PASS — the table below: every row `existing`, or `manual` where the plan marks it; step 2's install half is the finish's, on its own line. (The table is in verification-result.md.)
- bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (199 added, 77 removed lines checked)"
- in-scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 5 touched file(s), all inside the declared scope"
- tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)", "VERDICT: OFF"
- docs: PASS — compare exit 0, "scope-guard: PASS - 8 file(s) changed or created since 65949f20cf6c, every one named by the plan, and every literal path it names changed"; names exit 0, "docs-check: PASS - no doc names a removed or renamed name; 15 pages flagged for the reader in docs-flagged.md"; reader 15 of 15 `yes`, no `no` row, its sha dab20ae3398ed09e64a1285c375362af9639bd51 equal to the `git log` output taken last before this file.

After verify, the finish installed the change and `--mode status` said installed and current, the global toolset included.

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-29-311-checker-skips-checked/`.

- [budget.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/checkpoints.md)
- [docs-flagged.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/docs-flagged.md)
- [docs-reader.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/docs-reader.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/doubt-log.md)
- [fix-round-1.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/fix-round-1.md)
- [fix-round-3.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/fix-round-3.md)
- [fix-round-4.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/fix-round-4.md)
- [implement-log.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/name-review.md)
- [parked.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/parked.md)
- [plan-review.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/plan-review.md)
- [plan.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/plan.md)
- [pre-review-green.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/pre-review-green.json)
- [readonly-plan-review.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/readonly-plan-review.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-report-round-3.md)
- [review-report-round-4.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/review-report-round-4.md)
- [run.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/scope-baseline.json)
- [style-cleanup.py.txt](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/style-cleanup.py.txt)
- [test-freeze.json](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-29-311-checker-skips-checked/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-12-27 298-ingest-review-page-patch, the previous change](2026-12-27-298-ingest-review-page-patch-the-ingest-review-page-s-13-untested-sit.md)
- [The checker's verdict lives in the sidecar, and promote holds an uncorrected fix](../decisions/checker-verdict-in-the-sidecar-promote-holds-an-uncorrected-fix-2026-10-22.md): this change reads the verdict from there
- [The research cycle](../architecture/30-the-research-cycle.md), Step 2.6
