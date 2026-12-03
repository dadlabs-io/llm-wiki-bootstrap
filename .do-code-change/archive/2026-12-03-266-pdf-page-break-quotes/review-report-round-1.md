# Review report, round 1 — 266-pdf-page-break-quotes

Fixed point 7a52a7d (resolves). Change under review: the working tree against it, `.do-code-change/` left out. 5 files, 325 changed lines (one part per axis). No untracked files outside `.do-code-change/`. Spec source: `requirements.md` and `plan.md` in the artifact directory (settled matters read from `checkpoints.md`, `doubt-log.md`, `implement-log.md`). The prescan covered review ids, round and Q numbers and dates in Python comments and docstrings, and the width. The Standards and Spec lenses ran as `code-reviewer-lens` (same tier as the default, not raised). The lenses were launched in the foreground but the harness ran them in the background; both reports came back through their hand-backs.

## File table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_entry_checks.py` | MEDIUM (business logic: a new function in the quote check) | 1 | in full | in full | — |
| `tests/scripts/test_quote_page_breaks.py` (new, 283 lines) | LOW (test) | 1 | in full | in full (read via the diff's `+` lines) | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in part (every changed line, from the diff) | in part (lines 1-40, changed lines 12-19) | — |
| `framework-docs/wiki-frontmatter-best-practices.md` | LOW (docs; version 22 to 23, one clause) | 1 | in part (every changed line, from the diff) | in part (changed lines 9 and 291, from the diff) | — |
| `skills/wiki-update/wiki-seed/wiki-update.md` | LOW (docs, one clause) | 1 | in part (every changed line, from the diff) | in part (changed line 47, from the diff) | — |

Three LOW doc files were read `in part` by both lenses: every changed line of each was read, the unchanged remainder of the file was not opened, and no retry was spawned (each is a one-line or one-section change). Named here as the summary asks.

## Standards

- [important] `tests/scripts/test_quote_page_breaks.py:355` — PY9 — the test `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` calls `check_entry_body('## TL;DR\nx\n\n> "Page two text here"\n', tags=["a", "b", "c"], raw_text=text)` and throws the result away; its only assertions are the text equality and the file hash, so it would pass if the body check began warning on that quote, although its second check's label says the file is the same "after the read and the body check". Fix: assign the result and assert the quote warnings are empty (or count 0) for that call.
- [nit] `scripts/_entry_checks.py:528` — N2 — `_PAGE_NUMBER_RE = re.compile(r"[0-9]+")` is named for a page number but matches any ASCII digit run (the docstring says "whatever its value"; printed book numbers are neither N-1 nor N). Fix: rename to something like `_BARE_DIGITS_RE`.
- [suggestion] `scripts/_entry_checks.py:543` — R4 — `drop_page_breaks` nests three levels (`for i`, `for step in (-1, 1)`, `while`) and does two jobs (find headings, find the nearest non-blank neighbour). Fix: move the neighbour search into a small helper that returns the index of the nearest non-blank line or None.

Unverified:
- Whether `drop_page_breaks` should be private (`_drop_page_breaks`): its only production caller is `check_quotes` (line 564), but `split_transcriptions` and `raw_key` are public with the same single-module use, so the module's convention is mixed. Not raised.
- The wiki page `project/architecture/20-ingesting-a-source.md` (outside the repo, revised by hand at the finish per the plan) still lists the old ignore list; not read, not in the diff.
- The check-freeze rule that a test name has no `and` segment was checked by reading the 21 names (and the Spec lens by Grep for `_and_`: none), not by the tool.

| Row | Verdict | Search |
|---|---|---|
| S1/N1, S2/G5, S3/G14, S4, S5, S6/G23, S7, S8, S9, S10/G36, S11, S12 | clear | each added identifier read in context; Grep for the sibling helpers (`split_transcriptions`, `raw_key(`) found no twin of the neighbour loop; Grep of the "speech fillers" list found its two repo docs both gained the clause |
| G25 magic numbers | clear | only `(-1, 1)` and `[0-9]+` |
| F3/G15 flag argument | clear | one text parameter |
| R1 answers and mutates; N7/G20 hidden side effect | clear | function returns only; no write (Grep) |
| C5 commented-out code | clear | the diff adds no comment lines in code |
| R26 new code nothing uses | clear | Grep `drop_page_breaks`: one production caller, `_entry_checks.py:564`, plus the tests; the plan asks for it |
| Comments and docstrings section (C1, C2, C3, R2) | clear | read; the module docstring clause and the function docstring describe the new code |
| Names section (N2, N3, N5, N6, R3) | found | N2, `_PAGE_NUMBER_RE` |
| Functions section (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | found | R4, `drop_page_breaks` |
| Classes, modules and boundaries section | clear | a text helper beside its caller; two immutable compiled regexes (S17 n/a) |
| Boundary conditions section (G3, G33, G26, G2) | clear | empty text, no heading, first and last line, CRLF, 0/1/3 blank lines all tested |
| Tests section (T1, T3, T5, T6, R12-R15, T4) | found | PY9 finding; T4 clear (no skips); the narrow-drop and boundary cases are pinned |
| Python section (PY1-PY3, PY7, PY8, PY10, PY11) | found | PY9 finding; others clear (stdlib only, plain functions with `check()` and `TESTS` as in `test_quote_pieces.py`); PY4-PY6 n/a (no async) |
| Error handling, Concurrency, Refactoring sections | n/a | not pasted: the diff meets none of their Paste-when lines |
| CHANGELOG shape and framework-version bump | clear | `## 2026-12-03` has Why / What / Tests / Migration; version 22 to 23 beside the doc's text change |

Well built: `drop_page_breaks` states its exact scope in its docstring, its regexes are compiled at module level beside their siblings, and every one of the 21 test functions is in `TESTS`.

## Spec

No findings. The lens checked every plan step, invariant, exclusion and requirement decision against the code and found each implemented as written.

Unverified:
- plan.md line 23 ("A fetcher heading is a level-2 heading and so always ends a transcription section") does not hold for a level-1 `# Transcribed from` section (`split_transcriptions`, `_entry_checks.py:491-496`, ends a section only at a heading of the same or higher level). This is the M24 case the orchestrator ruled out; listed only because the plan sentence is wrong as written. Not counted as a finding.
- plan.md line 28 says a form feed is "not a heading, kept", but the code uses `text.splitlines()` and `line.strip()`, so a form feed beside a heading splits or strips and the heading is dropped. The pinned rule itself produces this; no test covers it; the fetcher writes `-nopgbrk`, so no raw should hold one. Plan ambiguity, not a code defect.
- Plan step 6 says the other texts "never copy the pattern", but the plan's own clause (`## Page N (...)`) is copied into the two docs as the plan specified: the plan is internally inconsistent, the docs match it.
- The step 5 live run and the "two-page raw red first" claim were not re-run by the lens (the raw's lines 94-102 were read and match). The orchestrator's re-run covered `test_quote_page_breaks.py` (55/55) and `test_quote_check.py` (40/40) only; `test_quote_pieces.py` and `test_fetch_pdf_columns.py` green is not checked in this review (a review runs no test).
- The untracked `.do-code-change/266-pdf-page-break-quotes/readonly-review.json` is a workflow artifact, outside the diff and not judged.

Checks made:
- The diff touches exactly the five files plan.md's Scope names (CHANGELOG.md, the framework doc, `_entry_checks.py`, the wiki-update usage page, the new test file); nothing in `scripts/wiki-fetch-pdf.py`, `_repo_raw.py`, `raw_key` or `quote_pieces`.
- The CHANGELOG's claim that the gate, `--regate` and the lint backlog all call `check_quotes` was checked by the lens's Grep: `check_quotes` is called only at `_entry_checks.py:664` (through `check_entry_body`), and `check_entry_body` is called at `wiki-update.py:1196` and `1399` and `wiki-lint-mechanical.py:722`.

| Claim | Verdict | Search |
|---|---|---|
| Step 1 number before the heading | found | named test present and in `TESTS`; `drop_page_breaks` at `_entry_checks.py:531-551`, call at 564 |
| Step 2 after, both sides, none, CRLF, 0/1/3 blank lines | found | the named tests present; walk `for step in (-1, 1)` at 543-548 |
| Step 3 narrow drop guards | found | tests present; exact-form heading regex (527) and ASCII-digits regex (528) |
| Step 4 transcription split and untouched raw | found | `split_transcriptions` unchanged; drop after it at 563-564; the hashing test present |
| Step 5 live proof | unverified | run not repeated (see Unverified) |
| Step 6 docs, CHANGELOG, version | found | `_entry_checks.py:38-42`; framework doc lines 9 and 291; `wiki-update.md:47`; CHANGELOG 12-19 |
| Invariants: warn-only, warning text, raw file, quote side, numbers stay in key, transcription ends at `## Page` | found | cited at `_entry_checks.py` 583-599, 564, 398/422-431, 507-524, and the tests |
| Exclusions | found | diff touches only the five Scope files |
| Requirement Decisions 1-4 and plan Decision 1 | found | `_PAGE_NUMBER_RE.fullmatch(lines[j].strip())` (547); both sides (543-548); docs updated; the drop is in `check_quotes` so every text raw gets it; version 23 |

Well built: the pinned matching rule is implemented exactly (`splitlines`, stripped `fullmatch`, ASCII `[0-9]`, set-based dedupe, unchanged text returned as the same string), the drop sits after the transcription split and before `raw_key`, and each named test is in the tuple.

## Change risk

No high-risk file: the change-risk lens was not run. The one source file is MEDIUM (business logic); no file touches auth, authz, sessions or tokens, crypto, payments, an external call or a data migration. The change loosens a warn-only comparison (it removes no validation or check). Triage table: see the file table above.

## Summary

Standards: 3 findings (worst: important, a test that discards the body check's result and so cannot fail for the thing it names). Spec: 0 findings; four plan-side items and several unrun checks are listed under Unverified. Change risk: not run. The axes do not overlap. Worth acting on the Standards findings; the two minor ones are naming and structure. Three LOW doc files were read in part (every changed line) by both lenses; no needs-a-human entries.

needs-a-human: none.

VERDICT: Standards FINDINGS · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
