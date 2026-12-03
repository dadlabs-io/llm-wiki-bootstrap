# Review report, round 2 (focused): 268-pdf-title-match

Fixed point 08120a2 (resolves). Round 1 was reviewed; fix round 1 is commit 80e0adb. This round's change under review: `git diff addd0d2 80e0adb -- . ':!.do-code-change'` (6 files, 133 lines added or removed; no untracked files) plus the sibling sites of each addressed finding. Both lenses ran as `code-reviewer-lens`, unnamed, with `run_in_background: false`; the harness ran them in the background anyway, and the review waited for both completion notifications. Review-prescan ran clean (review ids, dates, round numbers in Python comments, line width): none raised. Left open by ruling and not re-raised: standards-3, -7, -13, and the two Spec Unverified items. Line numbers are the working-tree lines the lenses cited.

## Standards

- [suggestion] `tests/scripts/test_attach_pdfs.py:557` (R15 / PY9) — `issubclass(getattr(pypdf.errors, named.group(1), type), Exception)` passes for any pypdf error class name, so a line that always printed another pypdf class would still pass. Fix: after one run, pin the name the garbage bytes produce, or compute `type(exc).__name__` from `PdfReader` on the same bytes in the test and assert equality.
- [suggestion] `tests/scripts/test_attach_pdfs.py:552` (S2 / G5) — `(saved / "Medium.pdf").write_bytes(b"this is not a pdf at all")` repeats the setup and run of `test_an_unreadable_pdf_is_listed_with_that_reason` (line ~451). Fix: put the regex check in that existing test so one triage run serves both.
- [nit] `tests/scripts/test_attach_pdfs.py:483` (C2) — "# Behaviours the checks above leave unpinned: ..." still describes the block by the coverage pass that produced it. Fix: "# Tests for: which of two text matches wins, one PDF per ticket, the 40-line and page-30 cuts, the pypdf path, the error type in the line."
- [nit] `scripts/_pdf_match.py:161` (N3 / R3) — `class Why(NamedTuple)` names a fallback read's result by the question it answers. Fix: a domain name such as `FallbackResult`.
- [nit] `scripts/wiki-triage.py:404` (N1) — local `read` is a status string beside the boolean field `w.read`. Fix: `status`.
- [nit] `scripts/_pdf_match.py:181` (S4) — `Why(bool(opening.text), len(tickets), closest, shared, opening.error)`: `seen` and `shared` are both int, so a swap compiles silently. Fix: keyword arguments at this call.

Unverified:
- The class name pypdf raises for `b"this is not a pdf at all"` (implement-log says `PdfStreamError`); settled by one run printing it. Not run (review runs no test).
- CHANGELOG.md:17 "the 18 earlier checks stay green unedited": the lens could not count; see Checks made for the git comparison.
- A readable PDF whose pages extract no text gives `Opening(None, None)`, so its line reads "PDF text could not be read" with no type name; whether that is intended is not confirmed (the plan's line bullet reserves the parentheses for "a damaged file").

Checks made:
- Each addressed round-1 finding (standards-1, -2, -4, -5, -6, -8, -9, -10, -11, -12, -14, -15, -16, -17, and the usage-page wording) was confirmed fixed with a search; the lens's table: S1 `_pdf_match.py:156-157` keeps `type(exc).__name__`, pypdf import and `_fetcher()` at 141-142 stay outside the `try`; S2 two named readers at 146-154, Grep `E731` finds no rebound name in the change; S4 `Why` NamedTuple at 161-168, no string-keyed read left in `scripts/`; S5 `match_by_text(pdfs, tickets, taken)` at 171, both callers pass three arguments; S6 docstring at 139-140; S8 `first_page = 4` at `_samples.py:31`, lines 33/38/48 agree; S9 no `Step [0-9]` left in `test_attach_pdfs.py`; S10 Grep `'s' \*` in `scripts/`: only `plural` at `wiki-triage.py:355-356`; S11 Grep "13 cases": none, the file has 19 `^def test_`; S12 `_samples.py:1-3`; S14 one `Counter(w for t in ...)` site at 79-81; S15 `claimed` at `_assign` 97-106; S16 CHANGELOG heading matches the entry below it; S17 `test_the_later_pages_stop_at_thirty` tests page 30 (unmatched) and page 31 (attached); usage page "pages 2 to 30" matches `range(2, min(len(reader.pages), LATER_PAGES) + 1)`.
- The Standards lens also raised, under S9, other test files that carry the same "hand mutation pass" header (`test_fetch_repo_code.py:369`, `test_quote_pieces.py:94`, `test_repo_raw.py:369`, `test_repo_trim_wiring.py:220`, `test_repo_url_stop.py:208`, `test_unsure_hold.py:407`, `test_cycle_scope.py:1981`, `test_task_cards.py:1815`). They are not in this change and not in a file round 1 reviewed, so they are not findings of this round; recorded here, not counted.

| Rule | Verdict | Search |
|---|---|---|
| 1 S1/N1 | found (nit, `read`) | new identifiers read in context |
| 2 S2/G5 | found (suggestion, duplicated test) | test setups compared |
| 3 S3/G14 | clear | new functions read |
| 4 S4 | found (nit, `Why(...)` call) | `Why` is the one grouping |
| 5 S5 | clear | `Opening` and `Why` name the values |
| 6 S6/G23 | clear | branches read |
| 7 S7 | clear | diff is one feature |
| 8 S8 | clear | no new responsibility |
| 9 S9 | clear | each helper has a caller |
| 10 S10/G36 | clear | `w.closest['path']` is one level |
| 11 S11 | clear | none |
| 12 S12 | n/a | no subclass |
| 13 G25 | clear | `LATER_PAGES`, `first_page` named |
| 14 F3/G15 | clear | none added |
| 15 R1 | clear | `_assign` copies `taken` |
| 16 N7/G20 | clear | docstring states the stdout change |
| 17 C5 | clear | diff read |
| 18 R26 | clear | Grep: `Opening`, `Why`, `_doc_freq`, `plural` each used; new tests called at module level |
| Comments and docstrings | found (C2, line 483) | added comments read |
| Names | found (N3, N1) | grep `why` in `wiki-triage.py` |
| Functions and control flow | clear | added functions read; nested defs depth 2 |
| Classes, modules and boundaries | clear | new module-level names read |
| Error handling | clear | R9: type name kept; R11: the pypdf import and `_fetcher()` were already outside the `try` before the fix |
| Boundary conditions and precision | clear | page-30 boundary read, range checked |
| Tests | found (R15, S2 above) | grep skips: none |
| Refactoring and scope | clear | `opening_text` keeps the pdftotext-then-pypdf order |
| Python PY1-PY11 | found (PY9 via R15) | PY4-PY6 n/a, no async |

Read depth (Standards): `scripts/_pdf_match.py` in full; `scripts/wiki-triage.py` in part (lines 340-425, every changed line read); `tests/scripts/_samples.py` in full; `tests/scripts/test_attach_pdfs.py` in full; `CHANGELOG.md` in part (lines 10-20, the changed lines); the usage page in part (line 39, the changed line).

Well built: `Opening` and `Why` replace a `None` sentinel and a string-keyed dict with named fields, and `test_the_later_pages_stop_at_thirty` checks both sides of the page-30 cut.

## Spec

- [suggestion] `.do-code-change/268-pdf-title-match/plan.md:19` — the Reader bullet still gives the old return type.
    Intent: plan.md, Implementation Decisions, "**Reader** `opening_text(pdf) -> str | None`, in the matcher module."
    Implemented: `scripts/_pdf_match.py:135` `def opening_text(pdf: Path) -> Opening:`, returning `Opening(text, error)` at `:157-158`.
    Affected: a reader of the plan's interface expects `str | None`; no runtime effect. The implement-log says the Reader line was updated in place; its signature was not.
    Fix: change it to `opening_text(pdf) -> Opening` and name `Opening(text, error)`.
- [suggestion] `tests/scripts/test_attach_pdfs.py:555-557` — the error-type test does not pin the name the run produces.
    Intent: checkpoints.md, standards-1 ruling: "the cause is kept: `why` records the exception's type name and the line reads `PDF text could not be read (<TypeName>)`."
    Implemented: `named = re.search(r"PDF text could not be read \((\w+)\); compared", line)` then `issubclass(getattr(pypdf.errors, named.group(1), type), Exception)`, which passes for any pypdf error class name.
    Affected: a mutant that always prints `PdfReadError` passes; the ruled behaviour (the exception's own type) is only half pinned. Same site as the Standards R15 finding.
    Fix: compute the expected name from `PdfReader` on the same bytes in the test and assert `named.group(1) == expected`.
- [nit] `CHANGELOG.md:16` and `skills/wiki-triage/wiki-seed/wiki-triage.md:39` — both docs put the error type on every "could not be read" line.
    Intent: plan.md line bullet: "`PDF text could not be read` (followed by `(<error type name>)` for a damaged file)".
    Implemented: `scripts/wiki-triage.py:404` adds the parentheses only `if w.error`; a readable PDF with no text left (`Opening(None, None)`) prints none.
    Affected: a reader of the docs expects a type name on every such line. The code matches the plan; the docs are the outliers.
    Fix: CHANGELOG "(<error type> for a damaged file)"; usage page "(and its error type, for a damaged file)".
- [nit] `CHANGELOG.md:17` — "gains 19 cases" mixes units with "the 18 earlier checks".
    Implemented: 19 is the count of new `def test_` functions (none before line 192); the `check(` calls went from 18 to 56 (implement-log 56/56), so 38 are new. The Tests line also names none of the six behaviours added after the first draft (better of two text matches, one PDF per ticket, the 40-line cut, the page-30 cut, the pypdf path, the error type in the line).
    Affected: a reader counting checks gets 38, not 19.
    Fix: "gains 19 test functions (38 checks)", and name or summarise the six.

Unverified:
- A file pypdf opens but whose pages extract no text gets `Opening(None, None)` with no type name (`_pdf_match.py:152-155`; the fetcher's extractors return ""); whether the plan's "a damaged file comes back with its error's type name" covers it needs a run on such a PDF.
- The name `PdfStreamError` for the garbage-bytes test (implement-log) was not run.

Checks made:
- spec-1 (a broken install raises, the per-file failure is caught): confirmed; the pypdf import and `_fetcher()` sit before the `try` at `_pdf_match.py:141-143`, the plan's Reader text says "a broken install (pypdf missing, the fetcher script not loadable) raises", the docstring says the same.
- spec-2 (count): confirmed that 19 equals the new `def test_` functions (Grep `^def test_`: 19, the first at `test_attach_pdfs.py:220`, below the section header at 192); the unit wording is the nit above.
- spec-3 (pages 2 to 30): confirmed against `LATER_PAGES = 30` (`_pdf_match.py:118`) and the `range(2, min(len(reader.pages), LATER_PAGES) + 1)` at `:155`.
- Files the plan says stay untouched: `git diff --numstat 08120a2` over `scripts/wiki-fetch-pdf.py`, `scripts/wiki-fetch-drive-folder.py` and `skills/wiki-triage/SKILL.md` returned nothing for any of them; `tests/scripts/test_attach_pdfs.py` shows 394 added and 1 removed lines against the fixed point, so the 18 earlier checks are unedited apart from one changed line (the import block).
- `match()` for the Drive caller: Grep `match\(` found `wiki-fetch-drive-folder.py:904` (3-tuple unpack, unchanged), `wiki-triage.py:367`, the test's three calls; `_pdf_match.py:110-114` keeps the signature and result.
- The `Why` shape `(read, seen, closest, shared, error)` matches plan.md's signature block (line 16).
- The page-30/31 test hits the boundary: a 31-page PDF, `body[page - 2]` puts the line on page `page`; `{alpha, bravo}` is 2 shared words, under `MIN_SHARED = 3`, while page 31 keeps all four words.

| Spec item | Verdict | Search |
|---|---|---|
| spec-1 broken install raises | clear | `_pdf_match.py:141-143` |
| spec-2 count | found (nit, unit) | Grep `^def test_`; implement-log 56/56 |
| spec-3 pages 2 to 30 | clear | `LATER_PAGES`, the `range(...)` |
| Plan Reader vs code | found | plan.md:19 against `_pdf_match.py:135` |
| Plan line bullet vs code and docs | found (nit) | `wiki-triage.py:404` against CHANGELOG:16 and the usage page |
| `Why` shape | clear | plan.md:16 against `_pdf_match.py:161-168` |
| Invariant: `match()` for every caller | clear | Grep `match\(` |
| Invariant: reading writes nothing | clear | no write in `opening_text`; module-level `reconfigure` only at fetcher :50-53 |
| Exclusions: no fetcher, SKILL.md or Drive edit | clear | git numstat above |
| Error-type test pins the ruling | found | `test_attach_pdfs.py:555-557` |
| Page-30/31 boundary test | clear | read against `ECHO_TICKET` and the words rule |

Read depth (Spec): `scripts/_pdf_match.py` in full; `scripts/wiki-triage.py` in part (350-420, the changed lines 355-406); `tests/scripts/_samples.py` and `test_attach_pdfs.py` in full; the usage page in full; `CHANGELOG.md` in part (12-20); the Drive caller 898-907 and fetcher 36-56, 90-94, 123-158 for context; plan, requirements, checkpoints and implement-log in full.

Well built: the page-30/31 pin tests the exact boundary, the Drive caller's `match()` contract is unchanged, and the reader's broken-install imports sit outside the `try`, as the ruling asked.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_pdf_match.py` | MEDIUM (business logic: matching rule, new return types) | 1 | in full | in full | — |
| `scripts/wiki-triage.py` | MEDIUM (command output) | 1 | changed lines in full | changed lines in full | — |
| `tests/scripts/test_attach_pdfs.py` | LOW (tests) | 1 | in full | in full | — |
| `tests/scripts/_samples.py` | LOW (tests) | 1 | in full | in full | — |
| `skills/wiki-triage/wiki-seed/wiki-triage.md` | LOW (docs) | 1 | changed line in full | changed line in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | changed lines in full | changed lines in full | — |

No high-risk file (a local `pdftotext` subprocess and a sibling-script load are not external calls; no removed validation); the change-risk lens was not run. Files the fix round did not move: none of the round's six files was left out; the round's scope is the fix diff plus siblings, and nothing new was raised outside it.

## needs-a-human

None.

## Summary

Standards: 6 findings (2 suggestion, 4 nit); worst: the error-type test accepts any pypdf class name (`test_attach_pdfs.py:557`). Spec: 4 findings (2 suggestion, 2 nit); worst: plan.md:19 still gives `opening_text` the old `str | None` return type, and the same error-type test pins only half the ruled behaviour. The axes agree on the error-type test. Every addressed round-1 finding was confirmed fixed (listed under Standards `Checks made:`). The findings are worth acting on.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
