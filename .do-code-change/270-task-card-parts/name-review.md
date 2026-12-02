# Name review

## Step 1 (one foreground doubt-reviewer, haiku, fed `check-freeze.py names --step 1` output only)

OK: set_part_of_writes_an_int_link_after_links_printing_the_updated_line; show_prints_the_part_of_line_of_a_linked_card;
set_part_of_relinks_a_linked_card_to_another_card; set_part_of_empty_removes_the_part_of_line_from_the_card_file;
add_part_of_creates_the_card_with_the_link; add_part_of_empty_creates_a_card_with_no_part_of_line;
add_part_of_with_a_hash_form_is_refused_writing_no_card_file; edits_that_set_no_link_add_no_part_of_line_to_an_unlinked_card.

Over-claims:
- the_raw_card_helper_writes_a_part_of_line_the_script_reads_as_an_int: no call ran the script -> fixed (added a `show 5` assertion), re-frozen.
- a_link_a_relink_or_a_clear_leaves_order_md_bytes_unchanged: only exit code and bytes checked, not that part_of changed -> fixed (assertion per value), re-frozen.
- set_part_of_with_a_hash_form_..._leaving_the_stack_unchanged, done_on_a_bigger_card_..._touching_no_other_file: "unchanged"/"no other file" is checked through the shared `snapshot` (.md files, text mode). Accepted: the stack is only .md files; `snapshot` is a helper the plan forbids editing.
- a_link_then_a_clear_leaves_the_card_equal_to_its_start: "equal" is the plan's comparison rule (parsed fields without `updated`, body). Accepted as the plan words it.

## Step 2 (same reviewer set-up, 21 tests: 17 new and the 4 edited 258 tests)

18 OK. Over-claims:
- a_bigger_card_with_12_parts_prints_no_warning_of_any_kind_about_parts: only two substrings of stdout checked -> fixed (stdout exactly the ok line and tasks_dir=, stderr empty), re-frozen.
- check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section: the name says "seven", the assertion says eight. Plan-fixed 258 name (the plan keeps names; a rename is retire plus new freeze): NOT renamed, named here for the plan.
- check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0: asserts the done 20-step card is not warned, the name says "each card". Same: 258's name, assertion of 258 untouched except the ok line; not renamed, named for the plan.

## Step 3 (7 tests: 5 new, 2 edited 258; one doubt-reviewer, haiku, helpers shown once)

OK: show_has_a_parts_column_in_both_tables_..., show_tag_filters_the_rows_but_never_the_parts_counts, a_markdown_steps_card_shows_its_list_counted_with_the_added_step.
Findings, all classed noise (no change): a_part_counts_as_done_by_its_status_or_its_list_in_any_list ("in any list": LISTS is current, backlog, done and the fixture uses all three); part_index_lists_..._backlog_and_removed_ones_by_number ("removed" is `list: done`, card 6); a_dangling_blank_or_flagged_link_... ("flagged" is the plan's word for the chain's card 5, whose cell is asserted empty).
Steps 4 and 5 were reviewed in one spawn (13 tests, helpers described, sources pasted by hand, not the `names` printout, which repeats the helpers per test): 8 OK. Over-claims fixed: now_on_a_part_opens_..._list_or_status (a `doing` bigger card added, re-frozen); show_n_on_a_card_with_no_link_or_a_dangling_link_... ("only": stderr must be empty, re-frozen). Noise, no change: "byte for byte" and "today's line" (the literal is the hand-computed line of 4481c22, an independent source, and the freeze's green_reason records it ran green there); "flagged" (the plan's word for the chain's card); "still" in show_n_on_an_unknown_card_still_exits_2 (the plan's Failures line).

The three tests added after the mutation pass (set_part_of_with_spaces_around_the_number_stores_the_number, set_part_of_with_a_non_ascii_digit_or_trailing_text_is_refused_naming_digits_only, show_n_on_a_bigger_card_with_exactly_one_part_lists_it) were NOT sent to a reviewer: each name states one input and the one thing asserted. Reported as a skipped step.

Could not settle (reviewer lacked SHAPE_93 and the helper bodies): the phase-line and both-tables clauses of the 258 test, unchanged by this step except the cell count.
