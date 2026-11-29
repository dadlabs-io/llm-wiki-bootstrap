# Name review — 244-repo-ingest-code-check

Step 5b of `tdd-implementation`, run by the orchestrator over steps 1-9: one `doubt-reviewer` per test file, briefed with
the `check-freeze.py names` output alone and the contract "each test's name claims nothing its assertions do not check".
This file records the verdicts the orchestrator handed to the fix dispatch (fix round 1) and what was done about each. This
dispatch spawned no reviewer of its own. No plan step fixes any of these names, so a rename needed no plan amendment. A
split or rename of a frozen test is an unfreeze with the reason "name review: split so the name states its assertions":
the new names are frozen green with the old name's red witness left on its retired entry, the old names are retired, and
no assertion is weakened or dropped.

## tests/scripts/test_fetch_repo_code.py (steps 1, 2)
- `fetched_raw_lists_main_code_under_code_headings_in_selection_order`: over-claims, hides the fence check and the `files:` / `code_files:` / `code_kb:` checks. Split: the name keeps the exit and the order; `fetched_code_is_fenced_with_its_extension_whole_to_its_last_line`; `fetched_raw_header_counts_prose_files_code_files_plus_code_kb`.
- `size_summary_lists_extension_rows_plus_the_left_out_files_with_reasons`: over-claims. Split into `size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files` and `left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out` (taken files absent from the list).
- `repo_without_readme_saves_with_the_no_readme_line_plus_docs_plus_code`: over-claims. Split into `repo_without_readme_saves_with_the_no_readme_line` and `repo_without_readme_still_saves_every_prose_file_plus_the_code`.
- `repo_with_code_only_saves_with_the_no_readme_line`: hides the code saved, the counts and the missing left-out list. The name now covers only the no-README line; `repo_with_code_only_saves_its_code_counting_no_prose_file` and `repo_with_code_only_has_no_left_out_list` take the rest.
- `code_file_at_exactly_the_cap_is_taken_one_byte_over_is_listed_as_left_out`: two facts. Split into `code_file_at_exactly_the_cap_is_taken_whole` and `code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short`.
- Judged sound, unchanged: `code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one`, `code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names`, `code_fence_outgrows_the_longest_backtick_run_in_the_file`, `left_out_list_stops_at_the_100_largest_then_counts_the_rest`, `docs_only_repo_saves_with_the_no_code_line`, `repo_with_neither_prose_nor_code_exits_2_with_no_raw`, `clone_failure_exits_3_with_no_raw`.

## tests/scripts/test_repo_url_stop.py (step 3)
- `tree_issues_orgs_plus_other_hosts_are_not_taken_for_a_repo`: two seams in one name. Split into `github_repo_url_gives_none_for_non_repo_links` and `maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged` (an `and` segment is refused by the freeze).
- `bare_repo_url_forms_are_refused_by_fetch_only_with_the_fetcher_named`: hides "no raw written". Renamed `bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw`.
- `plain_source_bare_repo_url_is_refused_with_no_entry_written`: hides the fetcher named and no raw. Renamed `plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw`.
- `repo_raw_filed_through_raw_path_is_filed_as_before`: claims a comparison with the old behaviour it does not assert, and hides the `type: github-repo` condition. Renamed `github_repo_type_raw_through_raw_path_files_the_entry`.
- Judged sound, unchanged: `github_repo_url_names_owner_plus_repo_for_each_bare_form`, `blob_gist_links_rewrite_to_their_raw_file`, `earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal`, `readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher`.

## tests/scripts/test_quote_pieces.py (step 4)
- `quote_pieces_gives_nothing_for_no_quote_or_a_block_under_four_words`: two facts. Split into `quote_pieces_gives_nothing_for_a_body_with_no_quote_lines` and `quote_pieces_skips_a_block_under_four_words`.
- `raw_key_finds_a_curly_quoted_entity_piece_in_the_plain_raw`: a second, unnamed `raw_key` normalisation assertion. That assertion moved to `raw_key_lowercases_the_text_joining_its_words` (the first draft of that name had an `and` segment and was refused by the freeze).
- Judged sound, unchanged: `quote_pieces_gives_one_key_per_piece_between_ellipses`, `quote_pieces_takes_an_unquoted_block_whole_minus_its_attribution`.

## tests/scripts/test_repo_raw.py (step 5)
- `trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest`: hides the heading-lookalike line kept in the README, the byte-identical header and size summary, the `trimmed:` / `kept_files:` frontmatter, the space URL-quoted, and the quoted code dropped. Split: the name keeps the counts and the whole sections; `trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme`, `trim_drops_the_unnamed_docs_plus_the_quoted_code_file`, `trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted`, `trim_leaves_the_header_size_summary_url_plus_commit_byte_identical`, `trim_adds_trimmed_plus_kept_files_to_the_frontmatter`.
- Judged sound, unchanged names: the other trim tests and `repo_raw_helper_ships_with_the_scripts`. (Their bodies changed in fix round 1 only through the `trim()` helper, see implement-log.md.)

## tests/scripts/test_repo_trim_wiring.py (steps 6, 7)
- `promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files`: claims quote-keeping but its entry has no `>` quote. A real coverage gap (Decision C: a quote keeps doc sections). The name stands and the test now strengthens: the entry gains a `>` quote of `docs/usage.md`, named nowhere else, and the test asserts the README and that doc are kept.
- Judged sound, unchanged: the other six tests.

## tests/scripts/test_wiki_update_fixture_repos.py (step 12)
One doubt-reviewer, foreground, briefed with `check-freeze.py names` output alone.
- `seed_folder_is_cloned_from_its_github_url_through_the_env_mapping`: over-claims, no assertion on the mapping. Added: `ctx["env"]` holds the seed's clone URL as a `GIT_CONFIG_VALUE`. Re-frozen with a reason.
- `two_seed_folders_get_two_numbered_env_mappings`: fits, but values were compared sorted, not paired. Added a check that each URL maps to its own seed folder. Re-frozen.
- `seed_folder_holding_neither_readme_nor_code_is_still_a_repo`: over-claims, `git -C` can find a parent repo. Now also requires the folder's own `.git`. Re-frozen.
- `clone_without_the_env_mapping_exits_3_with_no_raw`: over-claims "clone failed". Now also requires the fetcher's `git clone failed` message. Re-frozen. (Network dependence named by the reviewer: offline it fails the clone too, still exit 3; online the owner does not exist, HEAD 404.)
- Fits, unchanged: `seed_folder_named_without_double_underscore_raises_naming_the_folder`, `existing_sandbox_repo_folder_raises_leaving_its_content_untouched`.

## tests/scripts/test_unsure_hold.py (steps 8, 9)
- `unsure_stages_the_entry_on_a_notebook_that_files_directly_recording_the_doubt`: also hides the printed reason line. Split into `unsure_stages_the_entry_on_a_notebook_that_files_directly`, `unsure_prints_that_the_entry_is_staged_held_for_the_users_yes`, `unsure_records_the_reason_plus_a_null_yes_in_the_sidecar`.
- `auto_holds_an_unsure_entry_naming_the_reason_in_the_promote_json_row`: hides exit 4 / HELD and the hint check. Split into `auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed`, `auto_hold_of_an_unsure_entry_does_not_say_to_fix_the_sidecar`, `auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command`.
- `unsure_yes_records_the_yes_moving_nothing_then_auto_promotes`: two facts. Split into `unsure_yes_records_the_yes_moving_nothing` and `auto_promotes_an_unsure_entry_once_its_yes_is_recorded`.
- `review_prints_the_unsure_line_plus_p_promotes_without_unsure_yes`: two facts. Split into `review_prints_the_unsure_line_with_the_reason` and `review_p_promotes_an_unsure_entry_without_unsure_yes`. The requested assertion that P records `yes_at` is not made: the promotion deletes the sidecar right after `_write_unsure_yes` wrote it, so nothing is left to read (see implement-log.md, "Not implementable").
- `unsure_yes_for_a_slug_that_is_not_unsure_exits_2_writing_nothing`: covers two cases. Split into `unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error` and `unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged`.
- `auto_without_a_slug_holds_the_unsure_entry_while_the_others_promote`: hides exit 4. Renamed `auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry`.
- Judged sound, unchanged: `unsure_with_a_blank_reason_exits_2_writing_nothing`, `unsure_with_direct_is_a_parser_error_writing_nothing`, `unsure_with_fetch_only_is_a_parser_error_writing_nothing`, `review_s_leaves_an_unsure_entry_staged_with_yes_at_null`, `check_notes_an_unsure_entry_without_counting_it_a_problem`, `unsure_entry_with_a_real_problem_is_held_with_the_real_problem`.
- New in fix round 1 (written with names stating their assertions): `auto_holds_an_entry_whose_sidecar_unsure_is_not_an_object`, `auto_keeps_holding_while_yes_at_is_not_a_non_blank_string`, `review_leaves_an_unsure_entry_staged_for_an_empty_line_or_unrecognised_input`, `review_empty_line_still_promotes_an_ordinary_entry`.

## tests/scripts/test_repo_url_stop.py (fix round 2)
One doubt-reviewer, foreground, briefed with the two test bodies. Findings reconciled against the bodies:
- `hand_written_summary_for_a_bare_repo_link_with_no_raw_path_is_refused_naming_the_fetcher`: under-claims, the second check (no entry, no raw written) is not in the name. Renamed `..._exits_2_naming_the_fetcher_writing_no_entry_or_raw`. The reviewer's doubt whether `.git` / `?tab=readme` are "bare" is settled by `github_repo_url`'s own test (`github_repo_url_names_owner_plus_repo_for_each_bare_form` lists them as bare forms).
- `local_summary_with_no_raw_path_for_other_source_links_is_still_filed`: "other" has no referent. Renamed `local_summary_with_no_raw_path_is_filed_for_a_page_blob_or_issues_source_link`. Its content-not-checked point is true and not a claim of the name.
- Re-frozen under the new names with `--green-reason`, old names retired.

## tests/scripts/test_repo_url_stop.py (fix round 6)
One doubt-reviewer (haiku, foreground), briefed with `check-freeze.py names --step fix-6` output (read from a scratchpad file). Seven tests: five ok. Two over-claimed "writing nothing" (they listed files under `vault/nb` only): `page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing` and `no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing`. Fix: both now list the whole vault (`files_under(vault)`), re-frozen with `--unfrozen-reason "name review round 1: ..."`; names unchanged. Re-run 70/70.
