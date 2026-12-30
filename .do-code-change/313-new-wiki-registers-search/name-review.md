# Name review

## Step 1 (one doubt-reviewer)

All in `tests/scripts/test_new_wiki_search_index.py`.

- `test_logging_qmd_logs_the_arguments_it_was_called_with`: OK
- `test_logging_qmd_answers_as_it_was_told`: OK
- `test_setup_names_one_search_index_per_model`: OK (the reviewer noted the test reads the dict `setup()` returns, not the session's process environment; the check's label says "in the session's environment")
- `test_case_reset_removes_only_its_own_index_files`: OK
- `test_teardown_removes_only_its_own_index_files`: OK

## Step 3 (one doubt-reviewer)

All in `tests/scripts/test_new_wiki_search_index.py`.

- `test_dry_run_prints_the_add_without_calling_qmd`: OK
- `test_phase_b_adds_each_kind_of_wiki_with_one_qmd_call`: OK
- `test_successful_run_output_matches_the_values_from_before_the_add`: OVER-CLAIMS (the summary's field names and order are compared, not the other fields' values; `next_steps`, the registry entry and the config are compared by value). Open: the developer's brief says to stop before any re-freeze.
- `test_qmd_exit_with_another_message_leaves_the_scaffold_done`: OVER-CLAIMS, narrow ("scaffold done" is checked as exit 0, the config and the registry entry, which is the plan's own wording; no wiki folder or file is checked). Open, as above.
- `test_no_qmd_on_path_gives_the_install_command_as_reason`: OK
- `test_missing_qmd_program_is_named_in_the_reason`: OK
- `test_already_exists_for_another_folder_is_not_registered`: OK
- `test_failed_run_keeps_the_other_summary_fields`: OK
- `test_the_index_name_is_passed_to_qmd`: OK
- `test_already_exists_for_this_wiki_folder_counts_as_registered`: OK
