# 2026-12-30 312-promote-holds-unparsed-frontmatter — wiki-promote holds back a staged entry whose own frontmatter does not parse

## TL;DR
`wiki-promote.py` now runs the lint's frontmatter check on each staged entry, in `--check` and in the promote loop, and holds one that gives an error: it stays staged, the reason is printed, `--check` exits 1 and a promotion exits 4. Before, on 2026-12-12, `--check` said "88 staged, 0 held" while one entry's title held unescaped inner double quotes; it was promoted and only the lint caught it. The list of errors that filing, the re-gate, the installer and the promote script each built is now one shared function, `frontmatter_errors()`. The change was kept on main, where the run started, and installed globally on 2026-12-30.

## What changed
- An entry whose frontmatter does not parse is held, and the others go through
- `/wiki-promote`'s section on held entries names the new reason and how to release it
- The list of frontmatter errors is built in one place, `frontmatter_errors`, and its four look-alikes call it

New tags: none.

## Why: decisions and exclusions
**Decisions**

- decision (Mark, 2026-12-30): `/wiki-promote` says how to release this hold (correct the entry's frontmatter, re-run), and the three other texts that act on `--check` (`/wiki-cycle`, `/wiki-update`, the `wiki-ingester` agent) each gain one clause saying the fault may be in the entry's frontmatter, not the sidecar. These are recorded as small wording changes in `tests/skills/PENDING.md`, and the behaviour is proven by a script test, with no paid run. Why: the hold is the script's work, and the skill's existing cases already cover a held entry. Alternative: a paid before-and-after run of wiki-promote's cases on both models, as the card's route names.
- decision (Mark, 2026-12-30): anything nobody has seen, such as an entry file that cannot be read, stops the command with the error. Why: one loud stop covers every such case. Alternative: hold that entry and carry on.

**Exclusions**

- The script does not repair the frontmatter; it names the fault and leaves the entry staged.
- No other check of the entry's body or fields at promotion.
- `check_frontmatter_loadable` and the lint stay as they are. `wiki-update.py` and the installer change behaviour in no way but one, below. The line that lists the errors becomes a call to one shared function, with the same result (Mark, 2026-12-30, after review round 1; until then `wiki-update.py` was to stay untouched). The Pre-review lint reads whole changed files, so their older lint errors are cleared too, with no behaviour change; one of them was a real fault, fixed: the installer's GPU-check fallback crashed with a NameError instead of reporting no GPU (told to Mark, 2026-12-30, before the fix round finished; not asked).
- The existing holds (sidecar, checker, unsure repo) and `--reject-all` stay as they are.
- Entries already in the wiki are not touched.

## What the review found
Three rounds, 10 findings, none of them blocking.

- standards-1 (suggestion): edits unrelated to the hold ride along in `wiki-promote.py`. Addressed: named in the CHANGELOG entry.
- standards-2 (suggestion): a test stages a non-UTF-8 entry, a case nobody has seen. Open, kept: it pins Mark's decision that an unreadable file stops the command.
- standards-3 (suggestion): the fixture sidecar breaks the documented sidecar contract. Addressed.
- standards-4 (nit): a test asserts wording in the script's docstring. Open, kept.
- spec-1 (nit): two texts understate what `--check` exiting 0 proves. Addressed.
- around-1 (suggestion): the error-list expression stood in four places. Addressed on Mark's word: one shared function, plan step 3.
- standards-5 (nit): a renamed local variable in the installer is not in the CHANGELOG. Open, kept.
- spec-2 (suggestion): `agents/wiki-ingester/AGENT.md:267` says exit 0 proves a full-path `target_folder`; the script only warns about a bare folder name. Older than this change. Open, for the task list.
- standards-6 (suggestion): the new installer checks in the test repeat one block and part of a list check. Open, test only.
- standards-7 (nit): two module imports in the test have two-letter names. Open, test only.

The first verify run failed on coverage: no test showed that the installer refuses a broken agent. Fix round 2 added it.

## What was verified
- tests: PASS — 76 test files run in this session, each as `uv run python tests/scripts/<name>.py`, all exit 0 with no failed check; test_frontmatter_hold 33/33, test_search_mode 83/83, test_refresh_prunes 11/11 (list below)
- diff-contains-fix: PASS — `git diff ad2a631 --stat` lists all 16 files of plan.md's `## Scope`, all committed at HEAD; `git status --short` printed nothing
- findings-addressed: PASS — review-ledger.py query --cap 3 exit 0, "review-ledger: met - no open blocking item, every verdict current (0 closed, 10 non-blocking), 3 round(s)"
- frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 2 entries checked (+ 949 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (446 frozen green, each with its reason)"
- coverage: PASS — 21 rows below: 19 `existing`, 2 `manual` (rows 10 and 13, both marked manual in `## Testing Decisions`, both checks done), none `proposed` or `none`
- bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (356 added, 52 removed lines checked)"
- in-scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 15 touched file(s), all inside the declared scope"
- tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"
- docs: PASS — compare exit 0, "scope-guard: PASS - 16 file(s) changed or created since ad2a6312d2b3, every one named by the plan, and every literal path it names changed"; names exit 0, "docs-check: PASS - no doc names a removed or renamed name; 29 pages flagged for the reader in docs-flagged.md"; reader: 29 rows, no `no`, and its sha f72192187c311a4a5a21651fb38089d9166d68c2 equals `git log -1 --format=%H -- . ':!.do-code-change'`, run last before this file was written

The coverage table is in verification-result.md. After verify, the finish installed the change; `--mode status` said installed and current, the global toolset included, and the installed `--check` on agentic-design said "11 staged, 0 would be held back".

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-30-312-promote-holds-unparsed-frontmatter/`.

- [budget.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/checkpoints.md)
- [docs-flagged.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/docs-flagged.md)
- [docs-reader.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/docs-reader.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/doubt-log.md)
- [fix-round-1.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/fix-round-1.md)
- [fix-round-2.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/fix-round-2.md)
- [implement-log.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/name-review.md)
- [parked.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/parked.md)
- [plan-review.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/plan-review.md)
- [plan.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/plan.md)
- [pre-review-green.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/pre-review-green.json)
- [readonly-plan-review.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/readonly-plan-review.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/review-report-round-3.md)
- [run.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-30-312-promote-holds-unparsed-frontmatter/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-12-29 311-checker-skips-checked, the previous change](2026-12-29-311-checker-skips-checked-the-cycle-s-checker-list-leaves-out-staged.md)
- [A skill or agent whose frontmatter does not parse is refused at install](../decisions/decision-frontmatter-loadability-gate-2026-09-08.md): the same check now also holds a staged entry
- [wiki-promote held back a bad sidecar](../troubleshooting/wiki-promote-held-back-bad-sidecar-instead-of-wiki-root-2026-09-14.md): the hold this one follows
- [Quality and promotion](../architecture/50-quality-and-promotion.md)
