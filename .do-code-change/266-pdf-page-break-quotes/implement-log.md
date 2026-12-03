# Implement log — 266-pdf-page-break-quotes

Scope baseline captured before the first red: `scope-baseline.json` (`scope-guard: baseline c41bcb7ba6df captured (HEAD 012ffb6aac48 ...)`).
Search before the new function: Grep over scripts/ for `page.?break|pagebreak|form.?feed|page_head|## Page` (case-insensitive) found
only `scripts/wiki-fetch-pdf.py:273` (the writer, out of scope). new function, searched for: page break, pagebreak, form feed, page_head, ## Page, found none.

Test file: `tests/scripts/test_quote_page_breaks.py`, run as `uv run python tests/scripts/test_quote_page_breaks.py`; the freeze's `--red-command`
for every red below is that command (the file exits 1 and prints a `FAIL <test name>` line).
Mutation setting: `.claude/do-code-change.json` says `"mutation": "on-demand"` (Mark, 2026-11-20); its scope note says a change that edits
scripts/ gets a hand mutation pass on the changed lines, recorded here: see "Hand mutation pass". No `prove_tests_bite.py` run. No signed
`step_gates` in that file; none run.

## Step 1 — number before the heading
- RED `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading`:
  `FAIL ...: the whole sentence across the break is not reported  [['1 quoted fragment(s) on `>` lines worded differently from the raw source (e.g. "the committee agreed that the budget should rise sharply over the next three yea...`; `0/1 passed`. Frozen with its red (exit 1). No stub was needed: the test calls the existing `check_quotes`.
- GREEN: `drop_page_breaks` (heading + nearest non-blank line above when digits-only) and `own_text = drop_page_breaks(own_text)` after `split_transcriptions` in `check_quotes`. `1/1 passed`.
- Failures guards (green when written, bite proven with a scratch copy where `check_quotes` returns `[]`, both failed; frozen with `--green-reason`):
  `check_quotes_still_warns_for_a_wrong_word_across_a_page_break`, `check_entry_body_keeps_a_page_break_misquote_a_warning`. `3/3 passed`.
- The "no heading -> text unchanged" Failure of step 1 is step 3's `drop_page_breaks_returns_a_text_with_no_heading_unchanged`.

## Step 2 — number after, both sides, blank lines, edges
- RED `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading`: `FAIL ...: the whole sentence across the break is not reported [['1 quoted fragment(s) ... worded differently ...`; frozen red.
- RED `check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides`: same failure line; frozen red.
- RED `drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines`: `FAIL ...: 0 blank line(s) between the heading and its number [['first', 'half', '12', 'second', 'half']]` (and 1, 3); frozen red. Run at that point: `3/8 passed`.
- GREEN: the upward walk became `for step in (-1, 1)`. `8/8 passed`.
- Guards (green when written; each bite proven by a scratch mutant, frozen with `--green-reason`): `..._with_no_number_beside_the_heading` (heading kept: no_drop), `drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines` (only the line just above: before_only_blank), `drop_page_breaks_keeps_the_text_when_the_heading_is_the_first_line` (wrap to the last line: wrap_index), `..._last_line` (no upper bound: IndexError), `check_quotes_is_clean_for_a_quote_across_a_page_break_with_crlf_line_ends` (LF split and unstripped heading: no_strip; the test also calls `drop_page_breaks` directly because `check_quotes` normalises line ends in `split_transcriptions` first).

## Step 3 — the drop is narrow (all guards)
- `check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading` (mutant: drop every digits-only line), `check_quotes_still_warns_across_a_draft_page_heading` (mutant: heading accepts `(draft)`), `check_quotes_still_warns_when_the_page_number_has_other_characters` (mutant: number accepts 12a, `- 12 -`, iv, `12 percent`, 3.5; all ten cases failed), `check_quotes_still_warns_for_a_quote_that_carries_the_heading_words` (mutant: quote side strips the heading words), `drop_page_breaks_returns_a_text_with_no_heading_unchanged` (mutant: re-split and rejoin). All failed under their mutant; frozen green with those reasons. `33/33 passed` when written.
- Name review round 1 on `drop_page_breaks_returns_a_text_with_no_heading_unchanged` (over-claim): five more headingless inputs added, re-frozen with an unfreeze reason.
- Two more guards came from the hand mutation pass (below): `drop_page_breaks_keeps_a_line_that_is_not_the_fetchers_exact_heading`, `drop_page_breaks_drops_a_heading_of_each_method_whatever_its_padding`.

## Step 4 — transcription split and the raw file (all guards)
- `check_quotes_still_ends_a_transcription_at_a_page_heading` (mutants: no transcription split; drop before split), `check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription` (mutant: drop before the split), `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` (mutants: read_raw_text drops the breaks; read_raw_text writes the file back). Name review round 1 on the first (over-claim) and a note on the third (the quote handed to `check_entry_body` was not in the raw): second assertion added, quote fixed, both re-frozen with unfreeze reasons.

## Step 5 — live proof (read-only; scratch script `live_proof.py` in the scratchpad: the fixed point's code is read with `git show 7a52a7d:scripts/_entry_checks.py` and exec'd as a module, nothing written to the repo or the raw)
- Raw: `C:/github.com/project-notebooks/notebooks/agentic-design/raw/2026-10-05-22573675ada52a8ca8a97a1a4b4326b2f208a071.md`.
- Sentence across the page 2 to page 3 break, raw lines 94-102: line 94 "...This work demonstrates that AI systems can notice anomalies in primary biological data", line 96 the page number `2` (indented), line 99 `## Page 3 (pdftotext)`, line 101 "and surface them as a human expert would, easing the curation bottleneck in genome mining at a large", line 102 "scale." Quoted whole: "This work demonstrates that AI systems can notice anomalies in primary biological data and surface them as a human expert would, easing the curation bottleneck in genome mining at a large scale."
- Command: `uv run python <scratchpad>/live_proof.py`. Output:
  ```
  before (7a52a7d) | correct sentence: 1 warning(s)
      1 quoted fragment(s) on `>` lines worded differently from the raw source (e.g. "This work demonstrates that AI systems can notice anomalies
  before (7a52a7d) | one word changed: 1 warning(s)
      1 quoted fragment(s) on `>` lines worded differently from the raw source (e.g. "This work demonstrates that AI systems can notice anomalies
  after (working tree) | correct sentence: 0 warning(s)
  after (working tree) | one word changed: 1 warning(s)
      1 quoted fragment(s) on `>` lines worded differently from the raw source (e.g. "This work demonstrates that AI systems can notice anomalies
  raw sha256 unchanged: True
  ```
  (the changed word: "easing" -> "hindering".) Expected before: one warning; after: none; one word changed still warns. All three hold.

## Step 6 — docs
- `framework-docs/wiki-frontmatter-best-practices.md` line 291 clause added, `framework-version: 22` -> `23` (line 9); `skills/wiki-update/wiki-seed/wiki-update.md` line 47 clause added; `_entry_checks.py` module docstring "fidelity" lines (38-42) gained the clause; `drop_page_breaks`'s docstring states the rule (the other texts say what is ignored and do not copy the pattern); `CHANGELOG.md` has a `## 2026-12-03` section with the entry in the file's own shape (Why / What / Tests / Migration: none to run now, install waits for #269). Wiki page 20 not touched.

## Hand mutation pass (the on-demand setting's scope note; script `hand-mutation.py.txt`, result `hand-mutation-result.json`)
Mutants planted one at a time in a scratch copy of `scripts/_entry_checks.py`; killed when any of the four suites exits non-zero. Final run: `total 27, killed 22, survived 5` (M0 canary killed). A first run had 11 survivors; the six killable ones (M1, M2, M3, M13, M14, M15) got the two guards named in step 3, after which all six were killed. Survivors left:
- M5 (`_PAGE_NUMBER_RE` `[0-9]+` -> `[0-9]*`): equivalent; it only sees a stripped non-blank line, and `[0-9]*` full-matches only digits there too.
- M8 (`0 <= j < len(lines)` -> `j >= 0 and j < len(lines)` in the while): the same condition written another way.
- M9 (drops `0 <=` from the `if`): equivalent; j can only be -1 there, `drop.add(-1)` adds an index the final filter (`0..n-1`) never matches.
- M26 (`splitlines()` -> `split("\n")`): equivalent for the key; the only difference is a stray `\r` on kept lines, which `_squash` ignores (and `check_quotes` has already normalised line ends through `split_transcriptions`). It would differ for form feeds and other splitlines separators, which the plan leaves out.
- M24 (also dropping page breaks from the transcribed text): not killed, and no test written. The plan says the transcribed text is never passed through the drop because a level-2 heading always ends a transcription; that holds for `## Transcribed from` sections but a level-1 `# Transcribed from ...` section is not ended by a `## Page` heading, so its text could hold fetcher headings and would then not have them dropped. The plan did not ask for that case; a test would pin behaviour the plan did not decide. Named for the plan in the hand-back.
