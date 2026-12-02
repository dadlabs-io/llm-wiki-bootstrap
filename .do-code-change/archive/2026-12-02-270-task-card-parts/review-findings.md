# Review report, round 2 (focused): 270-task-card-parts

Fixed point 4481c22, HEAD 83e0871. Scope: the fix round's diff (`git diff 0b2310f..83e0871`: CHANGELOG.md +1/-1, scripts/_task_cards.py +18/-12, tests/skills/PENDING.md +1/-1, 34 changed lines, one part per axis), plus sibling sites of each addressed finding (standards-1, standards-3, spec-2, and the PENDING note for spec-3). Open findings spec-1, spec-3 (the check.py row itself), standards-2, standards-4 were not re-raised; the fix did not make them worse. Files round 1 reviewed that the fix did not move are out of the round and nothing new was raised in them. No HIGH file, so the change-risk lens was not run. Both lenses ran as `code-reviewer-lens` with `run_in_background: false` written out (the harness returned launch notices; I waited for both completion notifications). Prescan (review ids, round numbers, dates, width) was passed to the Standards lens. I ran `uv run python -B tests/scripts/test_task_cards.py`: 346/346 passed; the tree stayed clean (only the pre-existing `readonly-review.json` change).

## Standards

No findings.

Unverified:
- T1 / Tests section: the Standards lens did not look at the test side (outside this round's diff). The refactor is behaviour-preserving, and the existing NOW-line tests in `tests/scripts/test_task_cards.py` pass 346/346 (my run).

Coverage: every every-diff rule S1-S12, G25, F3, R1, N7, C5, R26 `clear` (`_now_line` has one caller at `_task_cards.py:602`, only returns, no literals, 14 lines). Comments/docstrings C1-C3, R2 `clear` (grep of `_task_cards.py` for "used to / previously / formerly / no longer / always wrote / as it was" finds no history clause; the `_card_head` docstring now ends at "never through `_cell`)."). Names, Functions and control flow (S13, S14, G19, G28, G29, G31, G16, R4, S15) `clear`. Refactoring R21-R25 `clear`: the lens compared the removed `render` branches with `_now_line` branch by branch (same order, same f-strings; `index[bigger_id]` always present because `part_index` lists every effective part under its bigger card; `cards` and `index` are defined at `render` lines 585-586 before the call). PY1-PY3, PY7-PY8 `clear`; PY4-PY6, PY9-PY11 `n/a` (no async, no test in the diff, standalone-script convention).
Sibling sites: Grep `parent_of\(` gives 308, 387, 449, 554, 575, 592; none calls it twice on one value. No other docstring records how a line used to read.

Well built: `_now_line` puts the four-way NOW logic in one named helper with one `parent_of` call, with branch order and text unchanged.

## Spec

No findings.

Unverified:
- The Spec lens raised a nit that `tests/skills/PENDING.md:28` names only the parts-count row (`check.py:961`) as carrying the show case's red, and that the current-part row (`check.py:963`, `re.search(rf"#\s*{part}(?!\d)", reply)`) "also cannot pass on the old tree". I could not back it. That row only needs `#3` in the reply, and the old `show` output also prints the Order table, which lists `| 3 |` and could carry `#3` in a model's reply. Whether row 963 failed on the old copy needs the run folder `20261202-104707-red-green-4481c22`, which no lens or I read. Left unverified, not counted.
- Which rows failed on the old copy (PENDING.md's red claim, run `20261202-104707-red-green-4481c22`) was taken from the PENDING text; no run folder was read.

Checks made:
- The new CHANGELOG sentence ("linked with `--part-of` (a hand-typed `part_of:` is read too when it names a valid bigger card, and `check` lists it otherwise)") against `parent_of` (`_task_cards.py:308-318`: real int, an existing other card, one with no `part_of` key) and rule 8 (`:448-451`, lists every other `part_of` key; `wiki-tasks.py:301,305` print and exit 1): true.
- Sibling sites of spec-2: no doc says a card is linked only or solely by `--part-of` (SKILL.md:17-18, task-list.md:32 and INSTALL-INVENTORY.md:117 say "written only when set", which is a different claim and true).
- The PENDING clause "that parts-count row carries the show case's red, since the old NOW line already names `#1`" is accurate for row 961 (fixture ORDER.md lists #1 first) and consistent with the rest of the row.
- The NOW line shapes against plan.md "NOW, two levels" (bigger-card branch `:554-558`; part branch `:559-564`; unlinked branch `:565`; all start `NOW: #<id> `; `_card_head` prints the title raw): match. `Stack.now()` (`:371-377`) is unchanged; its callers are `_task_cards.py:596` and `wiki-session-start.py:137`, and the hook file is outside the diff.

| Item | Verdict | Search |
|---|---|---|
| spec-2 CHANGELOG sentence true | clear | Read `parent_of`, rule 8, `wiki-tasks.py:296-305` |
| spec-2 sibling docs "linked only by" | clear | Grep `--part-of` / `part_of` over the repo outside `.do-code-change`; none says "only" |
| spec-3 PENDING clause accurate and consistent | clear | Read PENDING.md:28, check.py:940-984, fixture ORDER.md |
| NOW shapes unchanged vs plan | clear | Read `_task_cards.py:547-565` against plan lines 45-47 |
| `now()` and hook untouched | clear | Grep `\.now\(\)` in scripts/ |
| `if current` truthiness safe | clear | Grep `__len__\|__bool__` in scripts/: none |

Well built: the CHANGELOG sentence states exactly what `parent_of` and rule 8 enforce, and the NOW refactor keeps all three shapes with `Stack.now()` untouched.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_task_cards.py` | MEDIUM (business logic; the NOW line moved, behaviour unchanged) | 1 | in full (changed lines 547-602; context 300-330, 379-395, 440-455, 520-620) | in full (changed hunks 547-602; context 296-620) | not run |
| `CHANGELOG.md` | LOW (docs) | 1 | in full (the one changed line, from the diff) | in full (the changed line and its entry, lines 1-30) | not run |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full (the one changed row, from the diff) | in full (the changed row, line 28) | not run |

Out of the round (reviewed in round 1, not moved by the fix): all other changed files of the change. Nothing was raised in them.

No high-risk file; the change-risk lens was not run.

## Summary

Standards: 0 findings. Spec: 0 findings (one nit the lens raised sits under Unverified, as I could not back it). Change risk: not run. needs-a-human: 0. The fix addressed standards-1, standards-3 and spec-2 as intended; the NOW line is byte-for-byte the previous behaviour, and the 346 script checks pass. The spec-3 PENDING clause is accurate for the row it names; whether the current-part row (`check.py:963`) also carries red needs the run folder, which was not read. The earlier open items (spec-1 and the check.py items for `eval-case-writer`) stay as recorded in round 1.

VERDICT: Standards CLEAR · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
