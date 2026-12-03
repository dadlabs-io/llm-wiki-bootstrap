# Review report, round 3 (focused): 268-pdf-title-match

Fixed point 08120a2 (resolves). Rounds 1 and 2 were reviewed; fix round 2 is commit 4ecad61. This round's change under review: `git diff d03fac5 4ecad61 -- . ':!.do-code-change'` (4 files, 10 changed lines by `--numstat`: CHANGELOG.md 2/2, scripts/_pdf_match.py 1/1, skills/wiki-triage/wiki-seed/wiki-triage.md 1/1, tests/scripts/test_attach_pdfs.py 2/1; no untracked files) plus the sites of the findings it addressed. Both lenses ran as `code-reviewer-lens`, unnamed, with `run_in_background: false`; the harness ran them in the background anyway, and the review waited for both completion notifications. The prescan ran clean (review ids, dates, round numbers in Python comments, line width): none raised. Left open by ruling and not re-raised: the round-2 test-only suggestions and nits, the comment at test_attach_pdfs.py:484, and the earlier Unverified items. Line numbers are the working-tree lines the lenses cited.

## Standards

- [nit] `skills/wiki-triage/wiki-seed/wiki-triage.md:39` and `CHANGELOG.md:16` (C2) — both say the error type appears "when the file itself failed to open", but the code's own wording is "when the file could not be read" (`scripts/_pdf_match.py:132`, `:163`), and the `try` at `:143-157` also covers `len(reader.pages)` and the extractor calls after the file opened. Fix: write "when the file could not be read" in both docs so docs and code agree.
- [nit] `scripts/_pdf_match.py:156` (C2 / G4) — `except Exception as exc:  # any file that cannot be read: the caller lists it with this type name`: the `try` also wraps the fetcher calls at `:147-155`, so a fetcher bug would be listed as an unreadable PDF; the comment says only "file", and says nothing of why the catch is broad (the docstring at `:136-140` does). Fix: "any exception while reading the file, the fetcher's extractors included: the caller lists it with this type name".
- [nit] `tests/scripts/test_attach_pdfs.py:31-32` (G4) — `from _samples import tiny_pdf  # noqa: E402` is followed by `from _samples import lines_pdf` with no marker, though both sit after the `sys.path.insert` at line 30 and the file marks each such import (line 134: `import _pdf_match as pm  # noqa: E402`). The repo sets no ruff or flake8 table (the lens found none in the root `pyproject.toml`; no `ruff.toml` at the root), so nothing enforces E402 here, and the fix round removed the new marker because floor-guard refuses a new silenced checker. Fix: either accept the unmarked line (no linter runs; record the trade-off), or merge both names back into the one marked original line if the gate allows a changed import line.

Unverified:
- Whether `extract_page_pdftotext` can raise past its own handler: the lens read only to line 129. I read `scripts/wiki-fetch-pdf.py:123-131`: `subprocess.run(cmd, check=False, ...)` is not guarded, so an `OSError` on launch propagates to the `except` in `opening_text`. Not run.

Checks made:
- The new except comment is accurate about the outcome (`Opening(None, type(exc).__name__)`, no raise) and carries no date, id or round number (C1 clear).
- No `noqa: BLE001` remains on the changed line; `from pypdf import PdfReader` and `_fetcher()` (`:141-142`) stay outside the `try`, so a broken install still raises (R11 clear).
- CHANGELOG.md:16-17 and wiki-triage.md:39 agree with each other and read as plain prose; the only leftover is the "failed to open" wording above.
- `noqa: BLE001 - reason` is a convention in 20 other repo `.py` files (Grep count), so the plain comment departs from the repo's usual marker; the departure is forced by floor-guard and not raised as a finding.

| Rule | Verdict | Search |
|---|---|---|
| 1-18 every-diff rules | clear | diff adds no function, name, parameter group, switch or class; Grep of added lines for commented-out code: none (R26 clear: no new code) |
| Comments and docstrings (C1-C3, R2) | found (C2 twice) | changed comment and doc lines read against the code |
| Error handling (R7-R11, G4) | found (G4, nit) | `except` at `_pdf_match.py:156` read with its `try` |
| Tests (T1, T4, R12-R15) | n/a | import-line change only; no body or skip changed |
| Python PY1-PY11 | found (PY via G4 import line above); PY4-PY6 n/a (no async), PY9 n/a (no test body changed) | `_samples` imports Grep |

Read depth (Standards): `scripts/_pdf_match.py` in part (lines 100-195, every changed line read); `tests/scripts/test_attach_pdfs.py` in part (lines 1-60, 126-145 and Greps; the changed lines 31-32 read); `CHANGELOG.md` in part (lines 10-20, the changed lines); the usage page in part (line 39, the changed line). Every changed line of the part was read, so no retry was owed.

Well built: the handler returns the error as data instead of raising, and its docstring states that contract.

## Spec

- [suggestion] `CHANGELOG.md:16` and `skills/wiki-triage/wiki-seed/wiki-triage.md:39` — the fix for the old "type name on every line" wording overshoots to "when the file itself failed to open", which is narrower than the code.
    Intent: the ruling, `checkpoints.md` round 1: "`why` records the exception's type name and the line reads `PDF text could not be read (<TypeName>)`"; plan.md:21 "(followed by `(<error type name>)` for a damaged file)".
    Implemented: `scripts/_pdf_match.py:143-157` sets the name from any exception in `PdfReader(...)`, the page-1 extractor, and `len(reader.pages)` (`:155`), which runs after page 1's text is read and then discards it; a pdftotext launch `OSError` (`scripts/wiki-fetch-pdf.py:128`, unguarded `subprocess.run`) also lands there. A page-by-page extraction failure inside pypdf is swallowed at `wiki-fetch-pdf.py:137-138` and gives `Opening(None, None)`, no name.
    Affected: a reader of the docs who expects a name exactly when the file failed to open.
    Fix: "when the file cannot be read" in both docs (the Standards lens raises the same wording).
- [suggestion] `.do-code-change/268-pdf-title-match/plan.md:19` and `:21` — "a damaged file comes back with its error's type name" is not true for a file that opens but whose pages fail to extract.
    Intent: plan.md:19 as quoted.
    Implemented: `wiki-fetch-pdf.py:137-138` returns `""` on a pypdf extraction error, so `_pdf_match.py:158` returns `Opening(None, None)` and the line prints no type name. The round-1 ruling fits the code; the plan's "damaged file" is wider.
    Affected: readers of the plan; no runtime effect.
    Fix: reword plan.md to "when the file cannot be opened or read by the reader's own calls", or make the code keep the failure.

Unverified:
- Whether a real PDF with a valid xref but broken `/Pages` raises at `_pdf_match.py:155`, and what a readable-but-damaged PDF returns with and without pdftotext on PATH. Needs a run of `opening_text` on such files; a review runs no test.
- Not raised, out of round: the lens saw that `has_command`, `extract_page_pdftotext` and `extract_page_pypdf` are looked up inside the `try` (`_pdf_match.py:152-155`), so an `AttributeError` from a fetcher lacking one would be reported as a file error. Those lines were not changed by this fix and the file was reviewed in rounds 1 and 2; recorded here, not counted.

Checks made:
- spec-6 (the doc wording against the code): the false claim is gone. Both docs no longer say every unreadable line carries the type name. For (a) garbage bytes, `Opening(None, <TypeName>)` gives the parentheses at `wiki-triage.py:404`; for (b) a readable PDF with no text left, `Opening(None, None)` gives none; both match the docs. The remaining gap is the "itself failed to open" narrowness above, a wording suggestion, not the old defect.
- spec-7 (the count): confirmed. Grep `^def test_`: 19. `check(` call sites: 18 in lines 102-190 and 36 from line 193 on; two of those 36 (lines 534 and 571) sit in two-iteration loops, so 38 new results, 56 in all, which agrees with the checkpoints' 56/56. "The 18 earlier checks stay green unedited" holds for the check bodies; the only edit in the older part of the file is the import line.
- spec-4 (plan Reader signature): plan.md:19 now reads `opening_text(pdf) -> Opening(text, error)`, matching `_pdf_match.py:135` `def opening_text(pdf: Path) -> Opening:`.
- The `unmatched:` line against the code: `scripts/wiki-triage.py:404` `"PDF text read" if w.read else "PDF text could not be read" + (f" ({w.error})" if w.error else "")` matches the CHANGELOG line's shape `(PDF text read | PDF text could not be read, with the error's type name ...; compared with N waiting tickets; closest: ... | no closest ticket)` and the usage page.
- `opening_text`'s docstring: a broken install raises (imports at `:141-142` before the `try`) and a file that cannot be read returns its type name; matches the new except comment.
- Files the plan says stay untouched: `git diff --numstat 08120a2` over `scripts/wiki-fetch-pdf.py`, `scripts/wiki-fetch-drive-folder.py`, `skills/wiki-triage/SKILL.md` returned nothing; this round's diff names only the four files above.
- `lines_pdf` is defined in `tests/scripts/_samples.py` and imported at `test_attach_pdfs.py:32`; `tiny_pdf` is still imported at `:31`; splitting the import changes no behaviour.

| Spec item | Verdict | Search |
|---|---|---|
| S-6 docs vs code wording | found (suggestion) | `_pdf_match.py:143-158`, `wiki-fetch-pdf.py:128-138`, `wiki-triage.py:404` |
| Plan vs code, damaged file | found (suggestion) | plan.md:19, :21 against `wiki-fetch-pdf.py:137-138` |
| S-7 counts | clear | Grep `^def test_` and `check(` call sites, loops read |
| S-8 except comment, broken install raises | clear | `_pdf_match.py:141-143` |
| S-9 imports | clear | `_samples.py` definitions, both uses |
| S-10 plan Reader signature | clear | plan.md:19 against `_pdf_match.py:135` |
| S-11 untouched files | clear | `git diff --numstat` over the three files: empty |

Read depth (Spec): `scripts/_pdf_match.py` in full; `tests/scripts/test_attach_pdfs.py` in full; `tests/scripts/_samples.py` in full; `CHANGELOG.md` in part (12-19); the usage page in part (36-41); `scripts/wiki-triage.py` 358-408 and `scripts/wiki-fetch-pdf.py` 90-91, 123-138 for context; plan, requirements and checkpoints in full.

Well built: the `match()` split keeps its signature, and the 40-line and page-30 cuts are pinned at their boundaries by tests.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_pdf_match.py` | MEDIUM (business logic; one comment changed) | 1 | changed line in full | in full | — |
| `tests/scripts/test_attach_pdfs.py` | LOW (tests, import lines) | 1 | changed lines in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | changed lines in full | changed lines in full | — |
| `skills/wiki-triage/wiki-seed/wiki-triage.md` | LOW (docs) | 1 | changed line in full | changed line in full | — |

No high-risk file; the change-risk lens was not run. Files the earlier rounds reviewed and this fix did not move (`scripts/wiki-triage.py`, `tests/scripts/_samples.py`): out of round, nothing raised in them.

## needs-a-human

None.

## Summary

Standards: 3 findings (3 nit); worst: the docs' "when the file itself failed to open" is narrower than the code (`wiki-triage.md:39`, `CHANGELOG.md:16`). Spec: 2 findings (2 suggestion); worst: the same docs wording against `_pdf_match.py:143-157`, and plan.md:19 promising a name for a damaged file the code returns none for. The axes agree on the docs wording. Spec-6 and spec-7 are fixed in substance (the false "every line" claim is gone; 19 functions and 38 checks verified); the doc wording matches `opening_text` and the `unmatched:` line in the two cases tested, with the one narrowness above. The findings are worth acting on.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
