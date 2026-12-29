# Checkpoints: wiki-cycle's checker list skips entries already checked (task #311)

## Change confirmation — 2026-12-29

Asked in Mark's Discord DM (message 1587522490450710641), four numbered questions. The answer (message 1587551843955900609, 19:24:14Z), verbatim:

> 1- yes
> 2- yes
> 3- yes
> 4- yes

- 1, decision accepted: an entry the checker flagged and nobody has corrected stays on the list.
- 2, decision accepted: a record file that cannot be read stops the command and names the file.
- 3, size accepted: run as a small change.
- 4, step 2 (docs) accepted as trivial stakes: wording only, no mutation pass. Step 1 still gets one.
- The plan review's five plan errors were applied to `plan.md` first and reported as fixed; none disputed.

Size: small

Load-bearing: question 1 mattered (it decides what can go unchecked); the rest were not.

## Docs step — 2026-12-29

- All seven `## Docs` entries written, by the session (the code goes to a `developer` instance).
- docs: notebook commit cb8a2665442a9d2552f4ed1a3de718a04e462792 (HEAD before: deb34f13a3343259d89d6276c741aa3d7aed37a0), holding `wiki/project/architecture/30-the-research-cycle.md` only.

## Docs revisit — 2026-12-29

- Each `## Docs` entry's change re-read against the built script (its diff and `checker --help`): wiki-cycle.md, wiki-checker.md, cycle-step-return-format.md, INSTALL-INVENTORY.md, CHANGELOG.md, PENDING.md and the notebook's 30-the-research-cycle.md.
- Differences found: none. No page changed, so no notebook commit this pass (notebook HEAD 704e9c9e35e09eddd65a7166632dd4d31f890be9).
- Implement step: `test_cycle_scope.py` 337/337 and `test_checker_hold.py` 12/12, run by the session. The Python pack's format gate is red on both files (the repo has no ruff config); left as is.

## Pre-review, first run red — 2026-12-29

- Red: review-prescan (a date in the help text, on a line this change edited) and ruff (60 findings in `tests/scripts/test_cycle_scope.py`: 57 E741, 3 F841; 58 of them older than this change). Both test files green in the same run.
- Fixed by the session. The date is dropped. The old findings are cleaned as Mark chose for the same case on #298 ("Clean up all 75 first ... it will pay off in the long term"); not asked again. `style-cleanup.py.txt`: `l` renamed `ln`, three unused names dropped with their calls kept, the syntax tree otherwise equal. No check's rule or name changed.
- 18 tests frozen by earlier changes re-frozen with that reason. Lines over 120 characters left as they are: the file has many and the repo sets no width.

## Review round 1 and fix round 1 — 2026-12-29

- Round 1: one blocking finding (spec-1, no test reads the help text), four suggestions; no high-risk file, coverage and the nearby section both pass. All five fixed by the session (`fix-round-1.md`); two nearby items in `parked.md`.
- The curly-quotes test, new in this run, is retired and replaced by one with an em dash, on the review's evidence (standards-1, spec-3); not asked of Mark.
- `test_cycle_scope.py` 340/340 on the script, 336/340 on a copy with four planted bugs.
- docs: notebook commit 12b363f2298dc7bbb4fb6e76da880f1d6fb6394a (HEAD before: 704e9c9e35e09eddd65a7166632dd4d31f890be9), holding `wiki/project/architecture/30-the-research-cycle.md` only.

## Review round 2 and fix round 2 (docs only) — 2026-12-29

- Round 2: all five fixes hold, one nit (spec-4, "reads none" against "reads no sidecar"), left as it is. Ledger: met.
- The docs reader, first pass, answered `no` on two notebook pages: `00-system-overview.md` line 124 and `30-the-research-cycle.md` line 22 both said every staged entry with a raw goes to the checker. Both corrected by the session; no code, test or repository doc changed. `plan.md`'s `## Docs` amended in place: the overview page added, the cycle page's entry now names its summary too.
- That pass did not read every passage; a second, fresh reader gets them all in one file.
- docs: notebook commit 113face4633be376e5a19a8bf4a6868f4a0c9901 (HEAD before: 12b363f2298dc7bbb4fb6e76da880f1d6fb6394a), holding those two pages only.

Size: full — second fix round

## Fix round 3 (wording only) — 2026-12-29

- The second docs reader read every passage: 14 pages `yes`, one `no`, INSTALL-INVENTORY.md's `wiki-checker` row. Corrected, with spec-4's wording in the same round (`fix-round-3.md`).

## Review round 3 and fix round 4 (wording only) — 2026-12-29

- Round 3: one blocking finding, spec-5 (the inventory row's exception stood in the wrong place), three smaller ones. All four fixed, and one sentence the docs reader named (`fix-round-4.md`). No design-question file: 2 blocking findings over all rounds, the rule needs 6 in one file.
- spec-7 and standards-2 are sited only in the notebook and fixed in its commit cb2e2d05. `review-ledger.py fixed` looks only at this repository, so it cannot see them move; both are non-blocking and left `open` in the ledger for that reason alone.
- docs: notebook commit cb2e2d054da08f0c5618706eeaf674fb084331c9 (HEAD before: 92b4e7e53d1d9bed65b8c4524c148b29e1c291fe, another session's commit), holding `00-system-overview.md` and `30-the-research-cycle.md` only.

## Review round 4 — 2026-12-29

- All four fixes hold; two suggestions on Standards, one suggestion and two nits on Spec, none blocking. Not fixed; the wording ones are in `parked.md`. The other (the same rule written in four places) is accepted: each page is read on its own.
- Docs reader at content commit dab20ae: 15 of 15 pages `yes` (`docs-reader.md`).

## Finish steps — 2026-12-29

- finish: step 2 — met. The global install ran (`new-wiki.py --mode tooling`, the Python behind `install-wiki.ps1 -RefreshOnly`); `--mode status` then says installed and current, the global toolset included; the installed `wiki-cycle-scope.py` is byte-identical to the repository's (`cmp`). The three toolset pages are committed in project-notebooks as 6f479751.

## Finishing decision — 2026-12-29

keep — verify VERDICT: PASS (verification-result.md), on the branch the run started on

- Tags, picked by the session (Mark, 2026-12-20: pick them, file, then tell him): `code-change`, `skills`, `wiki-cycle`. No new tag row.
- Revises no earlier recorded change.
- Not pushed: pushing is asked for by name.
