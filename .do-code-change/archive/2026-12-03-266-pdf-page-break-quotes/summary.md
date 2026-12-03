# 2026-12-03 266-pdf-page-break-quotes — the quote check ignores a PDF page's heading and page number, so a quote across a page break is no longer reported

## TL;DR
The ingest gate's quote check reported a correct quote of a sentence that spans a PDF page break as "worded differently", because the PDF fetcher writes a `## Page N (pdftotext|pypdf|ocr)` line, often after a bare page number, between the pages. On the raw side only, the comparison now drops that heading and the bare page number beside it (a new `drop_page_breaks` in `scripts/_entry_checks.py`, called in `check_quotes` after the transcription split); the quote side, the warning text, the warn-only severity and the raw file on disk are unchanged. Verify passed on every layer (tests-bite off by the project's on-demand setting); the change is kept on main, nothing installed (the re-install is task #269).

## What changed
- A correct quote that spans a page break is clean when the page number sits before the heading
- The same quote is clean when the number sits after the heading, on both sides, and with more or fewer blank lines
- The drop is narrow: only the fetcher's heading and a bare number beside it go
- The transcription split and the raw file are untouched
- The change is shown on a real PDF raw
- The docs say a page break is tolerated

New tags: none (`code-change`, `skills` and `wiki-update` are already in the README's table).

## Why: decisions and exclusions
Decisions (most important first):

1. **Which bare number counts as a page number (matters most).** Decision: drop the number on the nearest non-blank line beside the heading whatever its value (digits only, whitespace around it allowed). Chosen because 942 of about 3,070 lines before a heading hold a printed book page number that is neither N-1 nor N (the session's survey), and a rule that dropped only N-1 or N would leave those quotes still flagged. Alternative: drop it only when it equals N-1 or N (a safer match, but it leaves about a third of the before-heading cases failing). The cost to say plainly: a real lone number at a break, such as "rose by / 12 / ## Page 13 (pdftotext) / percent", is dropped too, so a quote that includes that 12 would then be reported.
2. **Both sides of the heading at once.** Decision: when the nearest non-blank line on each side of a heading is a bare number, drop both (the survey found them before the heading in about 3,070 cases and after it in about 206, so neither side alone covers the raws). Alternative: drop only the one before the heading (fewer real numbers lost on the page's first line, but the 206 after-heading cases, 84 of them equal to N, keep failing). Depends on Decision 1 (it only applies to what counts as a number).
3. **Docs that list what the comparison ignores.** Decision: add the PDF page headings and the page number beside one to the ignore-list in `framework-docs/wiki-frontmatter-best-practices.md:291`, `skills/wiki-update/wiki-seed/wiki-update.md:47` and a `CHANGELOG.md` entry; wiki page 20 (outside the repo) is revised by hand, as #244 did. Chosen because a user reading the gate's description would otherwise not know a page break is tolerated. Alternative: code only, leave the docs. The planner checks whether editing a framework-contract doc means raising its `framework-version` (now 22), as an earlier change did or did not; if it does, that is a separate small question.
4. **Which raws get the drop (low priority).** Decision: every text raw, not only PDF-fetcher raws, since the survey found `## Page N (...)` only in the fetcher's output and the exact form (digits and a method in parentheses) is unlikely elsewhere. Alternative: only a raw whose frontmatter carries the fetcher's `extraction_*` fields (more targeted, but a hand-saved or older raw without them would still warn).

Exclusions:

- No change to the PDF fetcher's output: `scripts/wiki-fetch-pdf.py` still writes `## Page N (method)` between pages.
- No rewrite of any existing raw file, and no re-fetch.
- No re-check or re-filing of the Yoon et al. ART entry (agentic-design), and no sweep of agentic-design's or any other notebook's backlog for quotes that warned only for this reason.
- No other page-marker form: no roman numerals, "Page N of M", "- N -", running headers or footers, form-feed characters (U+000C), or a page number printed with a word.
- No change to the quote side: `quote_pieces`, `_squash` on a quote piece, `QUOTE_MIN_TOKENS`, the ellipsis and bracket splitting, or the transcription split.
- No change to how VTT, SRT, HTML, ipynb, folder or image raws are read.
- No change to the severity: a quote problem stays a warning and never an error.
- Nothing from #267 (P9, the numbers check on an H1): same module, separate card.
- No install, no `tests/skills` run, no paid run (see above).

## What the review found
Two rounds (round 2 focused: Standards CLEAR, Spec CLEAR, Change risk not run). Round 1 findings, from `review-ledger.json`:

- standards-1 [important] — PY9, the `read_raw_text` test threw away `check_entry_body`'s result; verdict: addressed (the result is kept and the test asserts no quote warning across the page 2-3 break).
- standards-2 [nit] — N2, `_PAGE_NUMBER_RE` named for a page number but matching any digit run; verdict: addressed (renamed `_BARE_DIGITS_RE`).
- standards-3 [suggestion] — R4, `drop_page_breaks` nested three levels and did two jobs; verdict: addressed (the neighbour search moved to `_nearest_non_blank`).

One item carried as Unverified in both rounds: `splitlines()` splits at a form feed (U+000C), which plan.md called "kept"; the fetcher writes `-nopgbrk`, so no raw holds one. Not a finding; on the morning page.

## What was verified
tests: PASS — four suites run fresh from the repo root, each `uv run python <file>`: `tests/scripts/test_quote_page_breaks.py` "56/56 passed"; `tests/scripts/test_quote_check.py` "40/40 passed"; `tests/scripts/test_quote_pieces.py` "11/11 passed"; `tests/scripts/test_fetch_pdf_columns.py` "4/4 passed" (ran, did not skip). No FAIL line in any. Each ran once. The plan has no `CONSTRAINTS.md` check to add.

diff-contains-fix: PASS — `git diff 7a52a7d --stat` lists all five files `plan.md` `## Scope` names: `scripts/_entry_checks.py` (38 lines changed), `tests/scripts/test_quote_page_breaks.py` (287 added), `framework-docs/wiki-frontmatter-best-practices.md` (4), `skills/wiki-update/wiki-seed/wiki-update.md` (2), `CHANGELOG.md` (8 added); the rest are `.do-code-change/266-pdf-page-break-quotes/` records. `git status --short` printed nothing: no untracked or uncommitted file, so the fix is in HEAD on main.

findings-addressed: PASS — `review-ledger.py query --diff-base 7a52a7d --cap 3` printed `review-ledger: met - no open blocking item, every verdict current (1 closed, 2 non-blocking), 2 round(s)` and `review-ledger: exit 0 - met`. The one important finding (standards-1, PY9) has verdict `addressed`; the nit (standards-2) and the suggestion (standards-3) are `addressed`; they are not part of this layer.

frozen-tests-unmodified: PASS — `check-freeze.py .do-code-change/266-pdf-page-break-quotes/test-freeze.json` exit 0, last line `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason`; "frozen-tests layer: PASS — 22 entries checked (+ 654 from earlier changes), all match or unfrozen with a reason (31 retired: deleted on purpose) (314 frozen green, each with its reason)".

coverage: PASS — every done criterion has an `existing` test; the two manual lines (live proof on a real PDF raw, docs) are marked manual in `plan.md` and their checks were run: before 1 warning, after 0, one word changed still warns, raw sha256 unchanged. No row is `proposed` or `none`; no policy shadow.

bar-unmoved: PASS — `floor-guard.py --base 7a52a7d` exit 0; output "floor-guard: clean (335 added, 4 removed lines checked)", last line `floor-guard: exit 0 - clean: no move lowers the bar`.

in-scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/266-pdf-page-break-quotes` exit 0; "scope-guard: PASS - 5 touched file(s), all inside the declared scope (scripts/_entry_checks.py, tests/scripts/test_quote_page_breaks.py, framework-docs/wiki-frontmatter-best-practices.md, skills/wiki-update/wiki-seed/wiki-update.md, CHANGELOG.md)", last line `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`.

tests-bite: off — on demand by project setting (Mark, 2026-11-20); `prove_tests_bite.py --check --base 7a52a7d` exit 4, "VERDICT: OFF". Beside it, not a verdict: the implement step's hand mutation pass: 27 mutants, 22 killed, 5 survived (M5, M8, M9, M26 recorded as equivalent; M24, a level-1 `# Transcribed from` section, ruled by the run under Mark's 2026-12-03 instruction as no handling).

VERDICT: PASS

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-03-266-pdf-page-break-quotes/`.

- [budget.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/doubt-log.md)
- [hand-mutation-result.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/hand-mutation-result.json)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/name-review.md)
- [plan.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/plan.md)
- [readonly-review.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/review-report-round-2.md)
- [run.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-03-266-pdf-page-break-quotes/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-12-01 258-task-list-steps](2026-12-01-258-task-list-steps-the-task-list-ticks-adds-and-counts-a-card-s-step.md) (the previous change summary; this change does not revise it)
- [The ingest gate checks blockquotes against the raw, warn-only](../decisions/the-ingest-gate-checks-blockquotes-against-the-raw-warn-only-word-tokens-and-its.md)
- [Ingesting a source](../architecture/20-ingesting-a-source.md)
