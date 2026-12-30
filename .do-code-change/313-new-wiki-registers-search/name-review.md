# Name review

## Step 1 (one doubt-reviewer)

All in `tests/scripts/test_new_wiki_search_index.py`.

- `test_logging_qmd_logs_the_arguments_it_was_called_with`: OK
- `test_logging_qmd_answers_as_it_was_told`: OK
- `test_setup_names_one_search_index_per_model`: OK (the reviewer noted the test reads the dict `setup()` returns, not the session's process environment; the check's label says "in the session's environment")
- `test_case_reset_removes_only_its_own_index_files`: OK
- `test_teardown_removes_only_its_own_index_files`: OK
