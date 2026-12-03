# Name review (tdd-implementation step 5b), one block per step

Each block: one fresh foreground `doubt-reviewer`, briefed with the tests' source and shared names only, contract "each test's name claims nothing its assertions do not check". Steps 5 and 6 have no test.

## Step 1
- `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading`: holds.
- `check_quotes_still_warns_for_a_wrong_word_across_a_page_break`: holds ("still" implies a baseline the test does not assert; not counted).
- `check_entry_body_keeps_a_page_break_misquote_a_warning`: holds.
- Could not settle (test strength, not name): the first test could pass for an unrelated reason; answered by its red run before the change.

## Step 2
All eight assertions' names hold (`..._with_the_number_after_the_heading`, `..._with_a_number_on_both_sides`, `drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines`, `..._with_no_number_beside_the_heading`, `drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines`, `..._heading_is_the_first_line`, `..._heading_is_the_last_line`, `..._with_crlf_line_ends`). Notes only: the first-line and CRLF tests assert more than their names say (under-claiming, outside the contract). No change.

## Step 3 (round 1)
- Over-claim: `drop_page_breaks_returns_a_text_with_no_heading_unchanged` (inputs were only lone-number shapes). The plan fixes this name, so the assertions were strengthened (five more headingless inputs: empty, prose, bare `12`, draft heading, near-miss headings) and the test re-frozen with an unfreeze reason.
- Holds: `check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading`, `check_quotes_still_warns_across_a_draft_page_heading`, `check_quotes_still_warns_when_the_page_number_has_other_characters`, `check_quotes_still_warns_for_a_quote_that_carries_the_heading_words`. Reviewer's open point, not an over-claim: three of these assert only that a warning appears, so by themselves they do not show the heading or number is the cause; the bite runs (a scratch copy that widens the rule failed each) are the control.
- Addendum (two tests added after the hand mutation pass): `drop_page_breaks_keeps_a_line_that_is_not_the_fetchers_exact_heading` holds. `drop_page_breaks_drops_a_heading_of_each_method_whatever_its_padding` over-claims (five padding shapes asserted; comparison whitespace-blind): the plan does not fix this name, so it was renamed to `drop_page_breaks_drops_a_heading_of_each_method_padded_with_spaces_or_a_tab` (old entry retired in the freeze file with the reason, new entry frozen), assertions unchanged.

## Step 4 (round 1)
- Over-claim: `check_quotes_still_ends_a_transcription_at_a_page_heading` (its one assertion showed only that the slide quote sat inside the transcription). The plan fixes the name, so a second assertion was added (a quote from the text after the heading is own text); re-frozen with an unfreeze reason. A scratch copy that drops page breaks before the split now fails it.
- Holds: `check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription` (caveat: `got == []` could also hold for an unmatched quote; the sibling assertion with the transcription warning and the scratch drop-before-split failure show the boundary is what it checks), `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` (reviewer noted the `check_entry_body` call used a quote absent from the raw and its result is unasserted; the quote was changed to words the raw holds, the call exists to prove the file's bytes are untouched after the check runs, and the test was re-frozen with an unfreeze reason).
