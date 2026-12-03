# Review report, round 2 (focused) — 266-pdf-page-break-quotes

Fixed point 7a52a7d (resolves). Focused round after round 1 (standards-1 important PY9, standards-2 nit N2, standards-3 suggestion R4, all addressed in fix round 1). Change under review: `git diff 65d00ec HEAD -- scripts tests` (the fix) plus each addressed finding's sibling sites. Spec source: `plan.md` and `requirements.md` in the artifact directory. The prescan exited 0 (review ids, round and Q numbers, dates in Python comments and docstrings, width); neither lens raised those. Both lenses ran as `code-reviewer-lens`, tier not raised; they were launched with `run_in_background: false`, but the harness ran them in the background and both reports came back through hand-backs.

## File table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_entry_checks.py` | MEDIUM (business logic: a helper extracted from the quote check) | 1 | in part (changed lines 525-557 in full; 515-620 read) | in part (356-680 read; the brief's 525-606 in full) | — |
| `tests/scripts/test_quote_page_breaks.py` | LOW (test) | 1 | in full | in full | — |

Out of this round: `CHANGELOG.md`, `framework-docs/wiki-frontmatter-best-practices.md` and `skills/wiki-update/wiki-seed/wiki-update.md` were reviewed in round 1 and the fix did not touch them; nothing is raised in them. In `_entry_checks.py` only the fix's lines (525-557) and the sibling sites were in scope. The lines not read by the Spec lens (490-500, 620-640) are outside the fix.

## Standards

No findings.

Checks made:
- standards-1 (PY9): the test now keeps `result = check_entry_body(...)` (test line 238), reads `result["warnings"]` (line 241) and asserts no "quoted fragment" warning for a quote spanning the page 2-3 break. Every `check_entry_body(` call in the file (lines 57, 238) reads its result.
- standards-2 (N2): `_BARE_DIGITS_RE` at `_entry_checks.py:528`; no `_PAGE_NUMBER_RE` left in `scripts/` or `tests/` (Grep; the remaining hits are in `.do-code-change/` records).
- standards-3 (R4): the walk is `_nearest_non_blank` (531-536); `drop_page_breaks` nests `for i` > `for step` > `if`. One copy of the walk in `scripts/` (Grep for `while 0 <=` and `+= step`).

Unverified:
- The lens read `_entry_checks.py` in part (515-620 and 669-672; the changed lines in full); it did not run the tests.

| Row | Verdict | Search |
|---|---|---|
| S1-S12, G25, F3, R1, N7, C5 | clear / n/a | each added identifier and line read in context; no writes, no flag argument, no commented-out code |
| R26 new code nothing uses | clear | `_nearest_non_blank` called at `_entry_checks.py:552` |
| S2/G5 duplicate walk | clear | Grep of `scripts/` for `+= step`, `while 0 <=`: one copy; `_task_cards.py:299` and `wiki-raw-parts.py:65` are forward-only walks, not copies |
| Comments and docstrings (C1-C3, R2) | clear | helper and function docstrings read against the code |
| Names (N2, N3, N5, N6, R3) | clear | `_BARE_DIGITS_RE`, `_nearest_non_blank` read in context |
| Functions (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | clear | R4 resolved; `drop_page_breaks` is 14 lines |
| Boundary conditions (G3, G33, G26, G2) | clear | first-line and last-line heading tests named |
| Tests (T1, T3-T6, R12-R15) | clear | the strengthened test's assertions read |
| Refactoring and scope (R21-R25) | clear | extraction changes no behaviour (traced by the Spec lens too) |
| Python (PY1-PY3, PY7-PY11) | clear / n/a | PY9 resolved; PY4-PY6 n/a (no async) |
| Test-name rule (no `and` segment) | clear | read the names; no `_and_` |

Well built: the walk is a named helper with one caller, and the new test asserts the body check's actual warning list.

## Spec

No findings. The lens traced the fix against the plan's pinned matching rule, steps 1-4 and the invariants: `_nearest_non_blank` returns the same index as the old inline loop for a first-line and last-line heading, 0/1/3 blank lines and adjacent headings, and returns `None` past either end (the caller's `j is not None` guard covers it); `_BARE_DIGITS_RE` replaced the old name in every use; the strengthened test bites (without the drop, `2`, `page`, `3`, `pypdf` sit between the two sentences and the quote warns "worded differently").

Unverified:
- The lens raised one `[suggestion]` about a form feed: plan.md says a form feed is "not a heading, kept" but `drop_page_breaks` uses `text.splitlines()` (`_entry_checks.py:545`), which splits at `\x0c`, so `"## Page 3 (pdftotext)\x0c"` is read as a heading and dropped, and no test covers it. This is the same item round 1 listed under Unverified as a plan ambiguity. The line is unchanged by the fix (round 1 reviewed it and the fix left it alone), so under the focused-round rule it is not counted as a finding here. Settle with a grep of a fetched PDF raw for `\x0c`; the fetcher writes `-nopgbrk`, so none is expected.
- The test file's checks were traced by hand, not run (a review runs no test).
- `read_raw_text` reads through `Path.read_text` (`_entry_checks.py:398`), which turns CRLF into LF; the plan's Invariant asks only that the heading stay present, which holds. Not a finding.

Checks made:
- The fix's diff (`git diff 65d00ec HEAD -- scripts tests`) read whole: it touches only the rename, the helper extraction and the one test.

| Claim | Verdict | Search |
|---|---|---|
| Matching rule: heading form (`strip()` fullmatch, ASCII) | clear | `_entry_checks.py:527, 548`; form-feed note above |
| Blank-line walk both sides, start and end of text | clear | `_entry_checks.py:531-536, 551-554`; first-line and last-line tests |
| Digits rule on the stripped line | clear | `_entry_checks.py:528, 553` |
| A heading neighbour drops nothing | clear | a heading never fullmatches `[0-9]+` |
| A number between two headings dropped once | clear | `drop` is a set (546, 554) |
| Unchanged return for text with no heading | clear | `_entry_checks.py:555-556`; test of that name |
| `check_quotes` call site, after `split_transcriptions` | clear | `_entry_checks.py:569-570`; Grep `check_quotes(`: one call |
| Step 4 test and Invariant (hash before and after, heading present) | clear | test lines 226-245 |
| Transcription still ends at a `## Page` heading | clear | `split_transcriptions` runs before the drop; tests 206-223 |

Well built: the helper is a faithful extraction of the old loop, and the strengthened test fails if the drop is removed.

## Change risk

No high-risk file: the change-risk lens was not run. `scripts/_entry_checks.py` is MEDIUM (business logic) and the test file is LOW; neither touches auth, authz, sessions or tokens, crypto, payments, an external call or a data migration, and the fix removes no validation. The triage is the file table above.

## Summary

Standards: 0 findings. Spec: 0 findings (one form-feed item carried forward under Unverified from round 1, outside the fix). Change risk: not run. The two lenses agree that the three round-1 items are resolved and behaviour is unchanged. Worth acting on the Unverified form-feed note only if the plan's form-feed sentence should be settled; it does not touch the fix. No file is `not read` by a lens beyond the two `in part` rows above (every changed line of the fix was read in both).

needs-a-human: none.

VERDICT: Standards CLEAR · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
