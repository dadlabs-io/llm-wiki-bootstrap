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
