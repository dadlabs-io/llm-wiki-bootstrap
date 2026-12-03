# Review report, round 1: 268-pdf-title-match

Fixed point 08120a2 (resolves; merge-base with HEAD is the same commit). Change under review: working tree against it, `.do-code-change/` left out; no untracked files. 6 files, 514 changed lines (CHANGELOG.md 6, scripts/_pdf_match.py 96, scripts/wiki-triage.py 15, usage page 2, tests/scripts/_samples.py 31, tests/scripts/test_attach_pdfs.py 364): one part per axis. Four commits on the run. Both lenses ran as `code-reviewer-lens`, unnamed, with `run_in_background: false`; the harness ran them in the background anyway, and the review waited for both completion notifications. The review-prescan was reported clean (review ids, dates, round numbers in Python comments, line width), so none of those were raised. Line numbers below are the lenses' working-tree line numbers.

## Standards

- [important] `scripts/_pdf_match.py:142` (R9/G4) — the catch-all `except Exception:  # noqa: BLE001 - any file that cannot be read ...` wraps a `try` (line 132) holding `has_command("pdftotext")`, `by_pdftotext(...)` and `by_pypdf(...)`, so a renamed or broken extractor makes every PDF read as "PDF text could not be read" (`wiki-triage.py:398-402`) with no cause shown. Fix: narrow the `except` to the reader and extraction errors, or record `type(exc).__name__` in the `why` record so the line can say why.
- [suggestion] `scripts/_pdf_match.py:134` and `:138` (G16/G31) — `page, text = (lambda n: by_pdftotext(str(pdf), n)), ""` then `page = lambda n: by_pypdf(reader, n)  # noqa: E731`: one name is rebound between two backends and `later` (line 141) uses whichever was bound last. Fix: two named functions chosen by one `if`, no lint suppression.
- [suggestion] `scripts/_pdf_match.py:154` (G2) — `mine = words(text) if text else words(pdf.stem)`: for an unreadable PDF `_closest` reports a ticket from the file name while `read: False`, so the line can read "PDF text could not be read; ...; closest: ... shares K words". Fix: compute `closest` from text only, and print "no closest ticket" when the text is missing.
- [suggestion] `scripts/_pdf_match.py:157` (PY2/S5) — `why[pdf] = {"read": bool(text), "seen": ..., "closest": ..., "shared": ...}` is a fixed-shape dict read back by string keys at `wiki-triage.py:398` and `:402`. Fix: a `NamedTuple` as the fourth return element.
- [suggestion] `scripts/_pdf_match.py:147` (S9) — `read=opening_text` on `match_by_text`: no caller passes it (`wiki-triage.py:364` omits it; no test calls `match_by_text`). Fix: drop the parameter, or say in the docstring that it is a test seam. Judgement call.
- [suggestion] `scripts/_pdf_match.py:128` (G20) — `opening_text`'s docstring says "Writes nothing", but `_fetcher()` (line 130) re-executes `wiki-fetch-pdf.py`, whose body calls `sys.stdout.reconfigure(...)` (`wiki-fetch-pdf.py:50-51`), a global change on every PDF read that only `_fetcher`'s docstring announces. Fix: say so in `opening_text`'s docstring, or load only the three extractors.
- [suggestion] `tests/scripts/_samples.py:19-23` and `:50-54` (S2) — the xref/trailer writer is in `tiny_pdf` and again in `lines_pdf`. Fix: one shared `_pdf_bytes(objs, streams)` helper.
- [suggestion] `tests/scripts/_samples.py:30`, `:35`, `:45` (G25/G33) — `4 + 2 * i`, `5 + 2 * i` and `streams[(i - 5) // 2]` repeat the object-number layout in three places, the inverse unexplained. Fix: name the first page object number once and derive both.
- [suggestion] `tests/scripts/test_attach_pdfs.py` (added hunk, diff line 546) (C1) — "# Written after the hand mutation pass of this change ... (the pass is in implement-log.md of the run)" is process history pointing at a run file not in the repo; the `# Step 2:` / `# Step 3:` / `# Step 4:` labels in the same file are plan-step history too. Fix: delete them.
- [suggestion] `scripts/wiki-triage.py:398` and `:402` (G19/S2) — the inline pluralisation `'s' * (w['shared'] != 1)` appears twice. Fix: a small `plural(n, word)` helper.
- [suggestion] `CHANGELOG.md:17` (C2) — "gains 13 cases": the file has 17 new `test_` calls. Fix: state the real count or drop the number. (The Spec lens found the same.)
- [nit] `tests/scripts/_samples.py:1` (C2) — the module docstring still says "a one-page PDF" and does not list the multi-page `lines_pdf`. Fix: add it.
- [nit] `tests/scripts/test_attach_pdfs.py` (`test_tag_only_overlap_leaves_the_pdf_unmatched` and `..._split_title_pdf_unmatched`) (S2) — near-duplicate blocks. Fix: loop them as `test_the_opening_lines_stop_at_forty` does.
- [nit] `scripts/_pdf_match.py:107` and `:150` (S2) — `df = Counter(w for t in tickets for w in t["words"])` in both `match` and `match_by_text`. Fix: one helper.
- [nit] `scripts/_pdf_match.py:91` (G16) — `matched, unmatched, ambiguous, taken = [], [], [], set(taken)` rebinds the parameter. Fix: a new local name.
- [nit] `CHANGELOG.md:14` (C2) — heading `### Changed (saved PDFs): ...` breaks the form of the entries above (`### <Title> (task #N)`). Fix: match the form.
- [nit] `tests/scripts/test_attach_pdfs.py` (T5) — `LATER_PAGES = 30` is a boundary with no case (a line recurring only on page 31). Fix: one case.

Unverified:
- R10: `reader = PdfReader(str(pdf))` (`_pdf_match.py:133`) is never closed; whether pypdf holds the file open depends on the installed version, not checked.
- The `lines_pdf` docstring says "50 fit"; not run.
- No test was run by any lens (no shell); "the suite passes" is verify's layer.

| Rule | Verdict | Search |
|---|---|---|
| 1 S1/N1 | clear | every added name read in context |
| 2 S2/G5 | found | xref block, `Counter`, pluralisation, tag-only tests |
| 3 S3/G14 | clear | `_closest`, `_rank` read the matcher's own tickets |
| 4 S4 | clear | the group `(read, seen, closest, shared)` appears once |
| 5 S5 | found | the `why` dict |
| 6 S6/G23 | clear | no new type/mode branch |
| 7 S7 | clear | change confined to matcher, triage, samples, tests |
| 8 S8 | clear | PDF reading reuses the fetcher via `_fetcher` |
| 9 S9 | found | `read=opening_text`; grep of scripts and tests |
| 10 S10/G36 | clear | no chained access |
| 11 S11 | clear | every helper does work |
| 12 S12 | n/a | no subclassing |
| 13 G25 | found | `lines_pdf` object numbers; the two matcher constants are named |
| 14 F3/G15 | clear | no boolean mode parameter added |
| 15 R1 | clear | `_assign` copies `taken`; `match_by_text` writes nothing |
| 16 N7/G20 | found | stdout reconfigure on fetcher load |
| 17 C5 | clear | diff grep: no commented statements |
| 18 R26 | clear | every new function has a caller (matcher, `wiki-triage.py:364`, tests) |
| Comments and docstrings | found (C1, C2) | added comments read; no TODO |
| Names | clear | identifiers read |
| Functions and control flow | found (G19, G16/G31) | S15 clear |
| Classes, modules and boundaries | clear | constants immutable; one pypdf call site |
| Error handling | found (R9, G4) | R8 declared by `str | None`; R10 unverified |
| Boundary conditions and precision | found (G33, G2) | 39/40 boundary tested |
| Tests | found (T5) | others clear (CLI-level, no skips) |
| Refactoring and scope | clear | `_rank`/`_assign` bodies match the old loops; plan asks for the split |
| Python PY1-PY11 | found (PY2) | PY4-PY6 n/a (no async); Markdown has no rules section, judged on repo conventions |

Read depth (Standards): every changed line of every file was read. `_pdf_match.py` and `_samples.py` in full; `test_attach_pdfs.py`, `wiki-triage.py`, CHANGELOG and the usage page "in part" as the lens labelled them: every added line via the diff, unchanged remainder not read.

Well built: `match()` keeps its signature and delegates to `_rank` and `_assign`, whose bodies match the old loops; every new helper has a caller; the new test names state the behaviour they pin.

Checks made:
- the lens's file reads for `_pdf_match.py` and `_samples.py` were of the current working-tree file, the diff file matches the git diff run in the pre-flight (same command output)

## Spec

Intent source: `.do-code-change/268-pdf-title-match/requirements.md` and `plan.md` read whole; `doubt-log.md` read so settled points were not repeated.

- [suggestion] `scripts/_pdf_match.py:129` — the plan's "any failure returns `None`" is not what happens for a missing pypdf or an unloadable fetcher: `from pypdf import PdfReader` (129) and `fetch = _fetcher()` (130) sit before the `try` at 132, so the error leaves `cmd_attach_pdfs` (`wiki-triage.py:364`) and no attach runs.
    Intent: plan.md, Implementation Decisions, "Reader": "Any failure (damaged file, no text on page 1) returns `None`."
    Implemented: `_pdf_match.py:129-132`.
    Affected: a run with an unmatched PDF and a broken install; pypdf is declared (`pyproject.toml:11`), so unlikely. The doubt log's "raise loudly" choice is not in the plan or CHANGELOG.
    Fix: move both inside the `try`, or write the loud-failure choice into the plan/CHANGELOG. (Note the Standards finding at `:142` pulls the other way: the two should be settled together.)
- [suggestion] `CHANGELOG.md:17` — "`tests/scripts/test_attach_pdfs.py` gains 13 cases" is wrong.
    Implemented: 17 new `def test_` functions (`test_attach_pdfs.py:217, 238, 259, 286, 302, 317, 342, 359, 377, 411, 427, 443, 461, 492, 507, 521, 534`) with 34 new `check(` call sites; the "18 earlier checks stay unedited" claim is accurate (the diff touches none of them).
    Fix: state 17 cases / 34 checks, or drop the number.
- [nit] `skills/wiki-triage/wiki-seed/wiki-triage.md`, the "PDFs you saved" paragraph — "leaving out any line that comes back on a later page" is broader than the code, which checks pages 2 to `min(pages, LATER_PAGES = 30)` (`_pdf_match.py:112`, `:141`).
    Fix: "leaving out any line that comes back on pages 2 to 30".

Unverified:
- `scripts/_pdf_match.py:156` — `_closest(mine, tickets)` ignores `taken`, so "closest:" can name a ticket the same run attaches to another PDF; plan Step 4 and requirements line 17 do not say whether taken tickets are excluded. Needs the plan author's decision.
- A name-ambiguous PDF's candidate tickets are not reserved (`taken` holds only name-pass matches), so a text-matched PDF can attach to a ticket an `ambiguous:` line still lists as "equally close". Requirements line 43 ("stays ambiguous") holds literally; whether reservation matters is not in the plan.

| Row | Verdict | Search |
|---|---|---|
| Plan step 1 (page-1 title attaches; dry-run) | found, met | tests `test_attach_pdfs.py:217-272`; `wiki-triage.py:363-366` |
| Plan step 2 (tag guard) | found, met | later-page set `_pdf_match.py:141`; tests 286-340 |
| Plan step 3 (taken tickets, name-ambiguous stays, text tie) | found, met | `_assign` 89-101; tests 342-391 |
| Plan step 4 (why line, unreadable, no tickets) | found, met | `wiki-triage.py:396-402`; tests 411-470 |
| Plan step 5 (usage page, CHANGELOG) | found | the two doc findings above |
| Invariant: `match()` unchanged for every caller | clear | Grep `match\(`: `wiki-triage.py:363`, `wiki-fetch-drive-folder.py:904` unchanged, tests; body `_pdf_match.py:104-108` |
| Invariant: name-ambiguous PDFs never reach the fallback | clear | `wiki-triage.py:364` passes only `unmatched` |
| Invariant: existing 18 checks unedited | clear | hunks touch only lines 16, 24-25, 185 onward |
| Invariant: reading writes nothing | clear | no write in `opening_text`; tests check raw dir and notebook bytes |
| Invariant: floor, STOP, `waiting_tickets`, `set_raw_path` unchanged | clear | no hunk touches `_pdf_match.py:27-75` or `:170-175` |
| Exclusion: Drive route gets no fallback | clear | `wiki-fetch-drive-folder.py:893-910` read, unchanged |
| Exclusion: no fetcher edit, no SKILL.md edit, no new installed file | clear | changed-file list |
| Exclusion: no OCR, no raw for an unmatched PDF | clear | `opening_text` calls only the three extractors |
| Requirement: unreadable PDF listed, exit 0 | clear | `opening_text` returns None; `return 1 if failed` only |
| Requirement: `--dry-run` runs the fallback | clear | `wiki-triage.py:373-375`; test at 259-281 |

Read depth (Spec): every changed line of every file was read via the saved diff; `_pdf_match.py` in full, `wiki-triage.py` 354-414, the Drive caller 893-910, the fetcher 88-139 for context; the test file's working-tree copy was checked by Grep, its added lines read via the diff. The lens labelled the test file, `wiki-triage.py` and the fetcher "in part", meaning the unchanged remainder was not read; no changed line was left unread, so no retry was spawned.

Well built: the name pass is untouched and its ambiguous PDFs never reach the fallback; the shared helpers keep `match()`'s behaviour and the tests pin the tag guard against the real tag-line shapes.

Checks made:
- the "18 earlier checks stay unedited" and "match() unchanged for the Drive caller" claims of the CHANGELOG and plan were checked by the lens against the diff hunks and the Drive caller's lines: both hold.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_pdf_match.py` | MEDIUM (business logic: matching rule) | 1 | in full | in full | — |
| `scripts/wiki-triage.py` | MEDIUM (business logic: command output and flow) | 1 | changed lines in full | changed lines in full | — |
| `tests/scripts/test_attach_pdfs.py` | LOW (tests) | 1 | changed lines in full | changed lines in full | — |
| `tests/scripts/_samples.py` | LOW (tests) | 1 | in full | in full | — |
| `skills/wiki-triage/wiki-seed/wiki-triage.md` | LOW (docs) | 1 | changed lines in full | changed lines in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | changed lines in full | changed lines in full | — |

No high-risk file (no auth, tokens, crypto, payments, external call, migration or removed validation; a local `pdftotext` subprocess and a sibling-script load are not external calls); the change-risk lens was not run.

## needs-a-human

None.

## Summary

Standards: 17 findings (1 important, 10 suggestions, 6 nits... counted as listed: 1 important, 10 suggestion, 6 nit = 17); worst: the broad `except Exception` at `_pdf_match.py:142` makes any extractor defect read as an unreadable PDF. Spec: 3 findings (2 suggestion, 1 nit) and 2 unverified decisions for the plan's author; worst: `opening_text` raises, not returns None, for a missing pypdf or fetcher, against the plan's "any failure returns None". Change risk: not run. The axes agree on the wrong "13 cases" count in CHANGELOG.md:17, and the Standards and Spec findings at `_pdf_match.py:142` and `:129` point in opposite directions on how failure should surface, so they are worth settling together. The findings are worth acting on.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
