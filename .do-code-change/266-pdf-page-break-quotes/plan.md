## Classification

Vertical slice (one behaviour of one check: a quote across a PDF page break is found). Every step is a demoable increment through the whole path (raw text in, `check_quotes` warnings out), not a layer.

## Problem Statement

The quote check reports a correct quote of a sentence that spans a PDF page break as "worded differently", because the PDF fetcher writes `## Page N (method)` between pages, often with the printed page number on a line beside it, and the words "Page", the number and the method become tokens inside the raw's key. The author splits a correct quote in two to get past the warning (task #266, improver pass 2026-12-01-mixed P8).

## Solution

Before `check_quotes` turns the source's own text into its key, it drops, from that text only, each `## Page N (pdftotext|pypdf|ocr)` heading line and the bare-number line nearest the heading on each side. Nothing else about the check changes: the quote side, the warning texts, the severity and the raw file on disk stay as they are.

## Implementation Decisions

Requirements Decisions 1-4 are not yet confirmed by the requester. This plan is written on their recommendations: (1) any bare digits-only number on the nearest non-blank line beside the heading, whatever its value; (2) both sides of the heading; (3) docs updated; (4) every text raw gets the drop. A different answer at confirmation rewrites the step it touches: D1 "only N-1 or N" rewrites the matching rule below and steps 1 and 2; D2 "before only" removes step 2's after-heading cases; D3 "code only" removes step 6; D4 "fetcher raws only" adds a frontmatter test to the rule in step 1 and a Failure to it.

**Where the drop sits: inside `check_quotes`, on the source's own text, after `split_transcriptions` and before `raw_key`.** Why this site and not the others:
- `_squash` is shared with the quote side (`quote_pieces`), so a drop there changes the quote, which the card rules out.
- `raw_key` is shared with the repo-raw trim (`_repo_raw.py:187`). A drop there would change what that caller sees, for a raw (a repository section) that never holds fetcher headings. `check_quotes` is the one caller that needs it.
- `read_raw_text` misses every direct `check_quotes` call (the tests, an in-memory raw) and runs before `split_transcriptions`, which a dropped `## Page` heading would break: the heading is what ends a `## Transcribed from` section today (requirements Facts, `_entry_checks.py:482-495`).
- In `check_quotes` the drop reaches every caller of the check at once: the filing gate and `--regate` in `wiki-update.py` and the lint backlog in `wiki-lint-mechanical.py`, all through `check_entry_body`, plus the direct test calls. `raw_key`'s other caller, the repo-raw trim, is untouched.

The drop runs on the own text only. A fetcher heading is a level-2 heading and so always ends a transcription section before the drop would see it; the transcribed text is never passed through it.

**New function `drop_page_breaks(text)` in `_entry_checks.py`, searched for: `Page`, `page break`, `## Page`, `pagebreak`, `form feed`, `page_head` in scripts/ and tests/scripts/: found none** (the only `## Page` in scripts/ is the writer, `wiki-fetch-pdf.py:273`; `_LINE_HEADING_RE`, `_TIMESTAMP_RE` and `_squash` do other jobs and cannot be reused for a line-pair rule). Only `check_quotes` needs it, so it is not a shared helper and has no migrate step; the fetcher's writer is outside Scope and keeps its own f-string (Out of Scope: sharing the format string between writer and reader).

**The matching rule, pinned (the implementer does not choose it):**
- Split with `text.splitlines()`; a line is a heading when `line.strip()` fully matches `## Page [0-9]+ \((?:pdftotext|pypdf|ocr)\)`. Exactly that form: any other text on the line, a different level, `## Page 3 (draft)`, `Page 3 of 40`, a roman numeral, a form feed: not a heading, kept.
- For each heading line: drop it; then take the nearest non-blank line above it and the nearest non-blank line below it (blank = empty after `strip()`; any number of blank lines between is allowed). Each is dropped when `line.strip()` fully matches `[0-9]+` (ASCII digits only: `12`, `   12`, a book number like `213`; not `12a`, `- 12 -`, `iv`, `3.5`, `12 percent`). A nearest non-blank line that is itself a heading, or the start or end of the text, drops nothing.
- A number between two headings is dropped once. Nothing else is dropped: a bare number not beside a heading stays.
- Returns `"\n".join(kept lines)`; text with no heading is returned unchanged (same string, not re-split).
- In `check_quotes`: `own_text = drop_page_breaks(own_text)` right after `split_transcriptions` returns, nothing else changed.

Docs: the repo raises `framework-version` when a framework-contract doc's text changes (`CHANGELOG.md`: the frontmatter spec 11 to 12 for its body-check list, 4 to 5, 15, 21; git log `3eefe7e` for the same file). The plan raises `wiki-frontmatter-best-practices.md` from 22 to 23, put to the requester as the one Decision below.

## Testing Decisions

Seams (to be confirmed with the requester at Change confirmation):
- Seam A: `check_quotes(body, raw_text)` with an in-memory two-page raw written in the fetcher's own form. The behaviour the card asks for, and the public interface every caller uses.
- Seam B: `drop_page_breaks(text)` directly, for the matching rule's edges.
- Seam C: `read_raw_text` on a file in a temp folder, then `check_entry_body`, for "the raw file is never rewritten" and the file-path route the gate takes.

New tests go in a new file `tests/scripts/test_quote_page_breaks.py`, in `test_quote_pieces.py`'s style (plain script, named test functions, a `check(name, ok, detail)` helper, a `TESTS` tuple, exit 1 on a failure), run as `uv run python tests/scripts/test_quote_page_breaks.py`. Test names carry no `and` segment (`check-freeze.py` refuses one). The existing suites are the invariant runs: `uv run python tests/scripts/test_quote_check.py`, `uv run python tests/scripts/test_quote_pieces.py`, `uv run python tests/scripts/test_fetch_pdf_columns.py` (skips itself without `pdftotext`; it stays green under any raw-side change).

Red then green: steps 1, 2 and 4's after-the-fix cases are red today (each warns "worded differently" on a correct quote). Step 3's cases and some of step 4's pass the moment they are written (today's behaviour already keeps what they check), so they are guards, not red tests: the implementer proves each bites by briefly widening the rule (drop every lone number; drop a `(draft)` heading) and seeing it fail, then freezes it; the mutation layer re-checks them.

manual: step 5 — the live run's before and after `check_quotes` output on the real raw, quoted in the run notes
manual: step 6 — the three docs read against step 1's matching rule, and `git diff` of the `framework-version` line

## Out of Scope

- The fetcher's output, and sharing its heading format between writer and reader: `scripts/wiki-fetch-pdf.py` still writes what it writes; a look-alike of the heading text lives there and stays.
- Any existing raw file, any re-fetch, any re-check or re-filing of the Yoon et al. ART entry, any sweep of a notebook's backlog for quotes that warned only for this reason.
- Any other page-marker form: roman numerals, "Page N of M", "- N -", running headers or footers, form feeds, a number printed with a word. A quote across a break written with one still warns.
- The quote side (`quote_pieces`, `_squash` on a quote piece, `QUOTE_MIN_TOKENS`, ellipsis and bracket splitting, the transcription split) and the readers of VTT, SRT, HTML, ipynb, folder and image raws.
- The severity (a quote problem stays a warning) and the warning text.
- `_repo_raw.py` and `raw_key` (the repo-raw trim): unchanged.
- #267 (the numbers check on an H1).
- Wiki page 20 (`project/architecture/20-ingesting-a-source.md`, in the notebook, outside the repo): revised by hand at the finish.
- Install and any `tests/skills` or paid run: the re-install is #269.

## Scope

- scripts/_entry_checks.py
- tests/scripts/test_quote_page_breaks.py
- framework-docs/wiki-frontmatter-best-practices.md
- skills/wiki-update/wiki-seed/wiki-update.md
- CHANGELOG.md

## Invariants

- The quote check stays warn-only: a quote problem is a warning, never an error. Pinned by the existing `a quote problem is a warning, never an error` check in `test_quote_check.py`.
- The warning text and its three outcome labels are unchanged. Pinned by the existing `gate: prints the quote warning`, `warning names the fragment` and the `kinds(...)` checks in `test_quote_check.py`, which read the texts.
- The raw file on disk is never rewritten and `read_raw_text` returns it as written (the heading still present). Pinned by step 4's `Invariant` test (no test pins this today).
- The quote side is unchanged. Pinned by the existing `test_quote_pieces.py` suite (`quote_pieces_*`, `raw_key_lowercases_the_text_joining_its_words`) and step 3's test that a quote carrying the heading's words still warns.
- Numbers inside the raw stay in the key: `timestamps inside the raw are ignored` and the `ARTICLE` fixture's "13 points" (`test_quote_check.py`).
- A transcription section still ends at the next heading of the same or a higher level, `## Page` headings included. Pinned by the existing `image text: the next heading ends the transcription` check and by step 4's test.
- The three existing quote suites and `test_fetch_pdf_columns.py` stay green after every step.

## Decisions needed

1. **Raise `framework-docs/wiki-frontmatter-best-practices.md` `framework-version` from 22 to 23?** Recommended: yes. The repo's own record raises the number whenever such a doc's text changes (`CHANGELOG.md` entries for versions 4 to 5, 11 to 12, 15, 21; `3eefe7e` is the latest on this file), and the install's drift check reads it. Alternative: leave 22 (less to explain, but the installed copy and the gold would then differ in text under one version, which the refresh cannot tell apart). Risk of the alternative: a notebook's copy is not refreshed by number. Yes / no: [ ]

The four requirements Decisions are confirmed at the same stop; the plan stands on their recommendations (see Implementation Decisions).

## Steps

1. A correct quote that spans a page break is clean when the page number sits before the heading — done when `test_quote_page_breaks.py`'s `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading` passes. The raw is the fetcher's shape `"...first half of the sentence\n\n   12\n\n\n## Page 13 (pdftotext)\n\nsecond half of it..."`; red today with "1 quoted fragment(s) ... worded differently".
   - uses: `split_transcriptions`, `raw_key`, `quote_pieces` (all in `_entry_checks.py`); new function `drop_page_breaks`, searched for: `Page`, `page break`, `## Page`, `pagebreak`, `form feed`, `page_head`, found none.
   - Expected: the quote of the whole sentence across the break returns `[]`; the heading words and the number are gone from the key and nothing else is.
   - Failures: no heading in the raw → the text is returned unchanged (`drop_page_breaks("a\n\n12\n\nb") == "a\n\n12\n\nb"`); the quote still wrong in one word across the break → still "worded differently" (the drop does not loosen the match); the same raw through `check_entry_body` → a warning for a misquote stays a warning, never an error.
   - Invariant: the existing quote suites stay green.
   - Trivial stakes: no

2. The same quote is clean when the number sits after the heading, on both sides, and with more or fewer blank lines — done when `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading`, `check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides` and `check_quotes_is_clean_for_a_quote_across_a_page_break_with_no_number_beside_the_heading` pass. Raws: `"...half\n\n\n## Page 13 (pdftotext)\n\n13\n\nsecond..."`, a number on each side (printed `213` before, `13` after), and a heading with prose on both sides.
   - Expected: each returns `[]`; blank lines between a number and its heading (none, one, three) all drop it.
   - Failures: a heading as the first or last line of the raw (no non-blank line on one side) → no crash, the raw's text is otherwise intact; a `\r\n` raw (the same raw with CRLF line ends) → clean.
   - Invariant: the existing quote suites stay green.
   - Trivial stakes: no

3. The drop is narrow: only the fetcher's heading and a bare number beside it go — done when `check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading`, `check_quotes_still_warns_across_a_draft_page_heading`, `check_quotes_still_warns_when_the_page_number_has_other_characters`, `check_quotes_still_warns_for_a_quote_that_carries_the_heading_words` and `drop_page_breaks_returns_a_text_with_no_heading_unchanged` pass. These are guards (green when written; the implementer proves each bites by widening the rule once, then freezes it).
   - Expected: a raw `"rose by\n\n12\n\nthen fell sharply today"` with a quote of `rose by 12 then fell sharply today` is clean (the lone 12 stays in the key) and a quote of `rose by then fell sharply today` still warns; a `## Page 3 (draft)` heading and the number beside it stay, so a quote skipping them still warns; a line `12a`, `- 12 -`, `iv`, `12 percent` or `3.5` beside a fetcher heading is kept, so a quote skipping it still warns.
   - Failures: a quote that carries the heading's own words (`... first half Page 13 pdftotext second half`) → still a warning (the quote side is not stripped).
   - Invariant: `quote_pieces` and `_squash` unchanged: the existing `test_quote_pieces.py` suite stays green.
   - Trivial stakes: no

4. The transcription split and the raw file are untouched — done when `check_quotes_still_ends_a_transcription_at_a_page_heading`, `check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription` and `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` pass.
   - Expected: a raw `"Own text.\n\n## Transcribed from s1.png by w, 2026-10-06\n\nSlide words here too.\n\n12\n\n## Page 5 (pdftotext)\n\nThe next page's own text goes on."` gives a clean result for a quote from "The next page's own text goes on" (own text, not a transcription warning), and a quote from "Slide words here too" still gets the one transcription-of-an-image warning.
   - Failures: none beyond the Expected (no input here can be refused).
   - Invariant: a file written to a temp folder with page headings and numbers reads back byte-for-byte equal to its bytes after `read_raw_text` and `check_entry_body` ran on it (hash compared before and after, the file untouched); `read_raw_text(path)` still holds `## Page 2 (pdftotext)`. The existing `image text: the next heading ends the transcription` check stays green.
   - Trivial stakes: no

5. The change is shown on a real PDF raw — done when, run once, `check_quotes` over `read_raw_text` of `C:/github.com/project-notebooks/notebooks/agentic-design/raw/2026-10-05-22573675ada52a8ca8a97a1a4b4326b2f208a071.md` with one sentence of that raw that spans one of its page breaks, quoted whole (the implementer picks the sentence from the file and records its line numbers), prints one "worded differently" warning on the code before step 1 (`git stash` is not used; the before run uses `git show <fixed-point>:scripts/_entry_checks.py` loaded as a module from the scratchpad) and `[]` on the changed code. Read-only: the raw is not written; no entry is filed. Evidence quoted in `checkpoints.md`.
   - Expected: before: one warning naming the fragment; after: no warning.
   - Failures: the same sentence quoted with one word changed → still a warning after the change.
   - Trivial stakes: yes — a read-only run on a real file; it changes no code and no test
   - blocked by: 1, 2

6. The docs say a page break is tolerated — done when the three docs are changed as below, read against step 1's matching rule. `framework-docs/wiki-frontmatter-best-practices.md:291` and `skills/wiki-update/wiki-seed/wiki-update.md:47` each add one clause to the ignore-list: a PDF page's `## Page N (...)` heading and the bare page number beside it. The `_entry_checks.py` module docstring (its "fidelity" line, 38-40) gets the same clause, and `drop_page_breaks`'s docstring is the one place that states the rule (the other texts say what is ignored and point there, never copy the pattern). `CHANGELOG.md` gets a `2026-12-03` entry in the file's own shape (Why / What / Tests / Migration: none to run now, the install waits for #269). `framework-version` goes 22 to 23 when Decision 1 is yes. Wiki page 20 is not touched here.
   - Expected: `git diff` shows the clause in each of the three places, the docstring, one CHANGELOG entry, and (Decision 1 yes) `framework-version: 23`.
   - Failures: none (docs only).
   - Trivial stakes: yes — wording in docs and a version number; no behaviour a test could catch
   - blocked by: 1, 2, 3

Requirements walk-through: every Fact's constraint has a step (number before: 1; after, both sides: 2; heading-only: 2; kept elsewhere, other headings, quote side: 3; transcription order, raw untouched: 4; live proof: 5; docs, CHANGELOG, version: 6; the Exclusions are Out of Scope above).
