# Name review

## Step 1 (one doubt-reviewer, haiku)

- test_three_rows_build_a_page: ok
- test_the_table_shows_each_row_under_its_folder: ok
- test_a_rejected_entry_still_builds: ok
- test_the_ingest_template_describes_a_discussion_page: over-claims (no assertion checked the discussion purpose). Fixed: assertion added; re-frozen.
- test_the_review_page_builder_is_installed: over-claims (the reviewer read the checked file as the source; it is the install destination, which the brief did not make clear). Assertion added all the same: the installed copy equals the package's script; re-frozen.

## Step 3 (one doubt-reviewer, haiku)

- test_a_bad_data_file_is_refused: ok
- test_a_bad_slug_is_refused: ok, with a weak assertion noted (path cases could pass on a "no entry" message). Fixed: "path" is now required; re-frozen.
- test_a_slug_matching_two_files_is_refused: ok
- test_a_missing_template_is_refused: over-claims (two layout-line cases are not missing files). Fixed: moved to test_a_bad_layout_line_is_refused; both frozen again.
- test_a_page_that_cannot_be_filled_is_refused: ok
- test_a_failed_write_exits_one: ok

## Step 4 (one doubt-reviewer, haiku)

- test_a_layout_with_the_report_blank_needs_the_report_file: ok
- test_the_run_report_is_at_the_bottom_of_the_page: over-claims "at the bottom". Fixed: #report must be main's last element.
- test_a_layout_without_the_report_shows_no_report_link: could pass vacuously. Fixed: the header shows no link at all.
- test_markup_in_the_report_is_shown_as_text: the raw img tag not asserted as text. Fixed.
- test_a_bare_https_url_is_a_link: ok
- test_a_wide_report_can_be_read_on_a_phone: a narrow desktop window. Fixed: is_mobile and has_touch. Cut-off content is what it checks; a scrolling box counts as readable (plan.md's wording).
- test_the_overnight_template_leaves_the_report_empty: ok

## Step 5 (one doubt-reviewer, haiku)

- test_a_mark_survives_a_reload, test_loading_writes_nothing, test_the_controls_wait_for_the_saved_marks, test_one_write_per_row_is_under_way_at_a_time, test_an_overnight_page_saves_under_the_row_number, test_a_page_that_cannot_save_says_so, test_a_rejected_write_is_reported: ok
- test_a_later_snapshot_leaves_a_marked_row_alone: over-claims (only an unsaved mark, note not checked). Fixed: renamed to test_a_later_snapshot_leaves_an_unsaved_mark_alone, note assertion added, old entry retired.
- test_documents_that_do_not_load_stop_every_write: over-claims "every write" (clicks only). Fixed: a typed note added.

## Step 5, the two tests added afterwards (one doubt-reviewer, haiku)

- test_the_warning_goes_once_the_retry_saves: over-claims the timing (end state only). Fixed: the warning is checked still there between the click and the save.
- test_a_write_that_throws_is_reported: ok
- Also re-frozen after the hand-back review: test_a_wide_report_can_be_read_on_a_phone could not fail (same name, check repaired and seen failing).

## Step 2 (one doubt-reviewer, haiku)

- test_sections_are_headed_lists_after_the_table: over-claims (no position check against the table, no list-under-heading check). Fixed: assertions added; re-frozen.
- test_the_ingest_template_names_the_two_sections: over-claims (names not tied to the `sections` bullet). Fixed: assertion made stricter; re-frozen.

## Fix round 1 (doubt-reviewer, haiku), the new and changed builder, template and layout tests

- test_a_staged_entry_with_no_folder_is_not_called_rejected: OK.
- test_a_row_field_of_the_wrong_shape_is_refused, test_a_section_of_the_wrong_shape_is_refused: OK.
- test_a_figure_of_the_wrong_shape_is_refused: not settled (the brief elided its cases); its assertions are `refused`'s, naming the file and `figs` for every case.
- test_a_row_without_its_optional_fields_builds, test_a_figure_value_written_as_text_builds: OK.
- test_each_page_template_names_a_layout_that_ships: OK (the "ships" assertion, `is_file()` and `SEEDED_FILE_NAMES`, was a placeholder in the brief; it is in the code).
- test_a_layout_without_the_saving_code_is_refused: over-claims (it also covers the sections part): renamed test_a_layout_without_the_saving_code_or_the_sections_part_is_refused.
- test_the_overnight_template_says_how_its_marks_save: over-claims (two fragments): the assertions now pin both instruction sentences.
- The harness check "seeded local files" (test_skill_runner.py): NOT CHECKED, module-level code.

## Fix round 2 (doubt-reviewer, haiku)

- test_a_row_without_its_optional_fields_builds: OK
- test_a_layout_marker_in_the_other_quote_style_builds: OK
- test_a_row_with_no_status_or_pick_shows_nothing_in_their_place: OK (the reviewer could not see the layout behind `td.pk` and column 3)
- test_a_bad_data_file_is_refused: OK
- test_a_row_field_of_the_wrong_shape_is_refused: OK
- test_a_section_of_the_wrong_shape_is_refused: OK
- test_a_figure_of_the_wrong_shape_is_refused: OK

## Fix round 4 (one doubt-reviewer, haiku)

- test_an_in_project_wiki_is_titled_by_its_project_folder: OK
- test_a_waiting_row_with_no_status_shows_a_waiting_badge: OK
- test_a_registry_notebook_is_titled_by_its_own_folder: over-claims "registry notebook". Renamed to test_a_project_root_key_does_not_change_the_title_suffix; old entry retired; the new name's freeze was refused by the auto mode classifier and is not done.
- test_a_relative_vault_root_still_names_the_project_folder: added after the review, not sent to a reviewer.

## Fix round 3 (doubt-reviewer, haiku)

- test_a_held_row_with_no_status_shows_a_held_badge: holds.
- test_only_a_held_row_is_coloured_as_waiting: over-claims (table only; the held row's status words and `w` flag were not told apart). Fixed: renamed to test_the_waiting_colour_follows_the_w_flag, checks the table and the details, and the status words disagree with the flag; old entry retired. The renamed test was not sent back to a reviewer.

## Fix round 5 (one doubt-reviewer, haiku)

- test_an_in_project_wiki_is_titled_by_its_project_folder: OK
- test_a_linked_llm_wiki_is_titled_by_the_folder_holding_the_link: OK
- test_an_in_project_wiki_is_titled_apart_from_a_registry_notebook_of_its_name: OK
- test_a_relative_vault_root_still_names_the_project_folder: called over-claiming (nothing checks that `vault_root: "."`
  shaped the result). Not renamed: the relative root is the test's input and the title is its assertion, and it is the
  only test that fails under the hand mutant `nb.parent.name` (the path not made absolute), so the relative path does
  reach the guarded line.
