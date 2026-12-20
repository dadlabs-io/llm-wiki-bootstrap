# Name review

## Step 1 (one foreground doubt-reviewer, fed by `check-freeze.py names --step 1`)
- test_seed_writes_the_four_files_from_the_gold: OK
- test_status_lists_the_four_missing_files_as_seed: OK
- test_phase_docs_check_lists_the_four_missing_files: OK (its "nothing written" check is toolset-only; the name does not claim it)
- test_one_failed_copy_is_listed_failed_the_other_three_are_written: OK
- test_dry_run_lists_the_four_files_writing_nothing: OVER-CLAIMS ("writing nothing" checked only under the toolset root, not the registry or config). Fixed: the snapshot now covers the whole temp folder; re-frozen with `--unfrozen-reason "name review round 1: ..."`. Not re-reviewed (assertion strengthened only).

## Step 2 (dispatch 3; one foreground doubt-reviewer, names output read from a file; covers the 7 step-2 tests of dispatch 2 and the 11 new ones)
- test_an_edited_file_is_kept_untouched, test_print_summary_prints_edited_kept, test_format_tooling_status_prints_edited_kept_when_current, test_phase_docs_prints_edited_kept, test_text_fingerprint_ignores_the_line_ending, test_a_valid_list_has_no_problems, test_a_package_with_no_seeded_gold_needs_no_list, test_a_broken_list_is_named_in_problems, test_a_broken_list_keeps_every_copy_that_differs_from_the_gold, test_a_broken_list_is_listed_in_failed, test_format_tooling_status_prints_problems_when_current, test_print_summary_prints_problems, test_print_summary_prints_the_seed_count, test_a_broken_list_does_not_stop_a_missing_file_being_created: OK
- test_a_user_file_in_local_is_in_no_list: OVER-CLAIMS ("no list" left out `failed`). Fixed: `failed` added to the lists checked; re-frozen.
- test_a_copy_equal_to_a_caught_up_gold_is_in_no_list: OVER-CLAIMS (only seed and kept checked). Fixed: add, replace, remove, seed, kept, failed all empty; re-frozen.
- test_phase_docs_check_exits_1_for_a_broken_list_naming_it: OVER-CLAIMS (only the "missing" shape ran). Fixed: loops all six shapes; re-frozen.
- test_phase_docs_refresh_exits_1_for_a_broken_list_naming_it: OVER-CLAIMS (only "not JSON" ran). Fixed: loops all six shapes; re-frozen.
- Reviewer's note, not a name finding: `check()` only appends to `results`; the file's last lines exit 1 when any is False (read, `sys.exit(1 if failed else 0)`), so it does fail.
- Strengthened tests not re-reviewed (assertions only added).

## Step 3 (dispatch 3; one foreground doubt-reviewer)
- test_an_untouched_copy_follows_a_newer_gold: OK
- test_an_edited_copy_is_kept_when_the_gold_moves: OK

## Step 4 (dispatch 3; one foreground doubt-reviewer)
- test_overwrite_local_refuses_a_name_outside_the_seeded_list, test_overwrite_local_refuses_when_the_bak_exists, test_overwrite_local_dry_run_changes_nothing, test_overwrite_local_with_check_is_refused, test_overwrite_local_outside_phase_docs_is_refused, test_overwrite_local_replaces_the_edit_with_the_gold_keeping_a_bak: OK (the two refusal tests' cause is pinned only by "flag named, not 'unrecognized'"; the names claim no cause)
- test_overwrite_local_of_a_missing_copy_claims_no_saved_copy: OVER-CLAIMS (only the literal lowercase "saved" checked). Fixed: lower-cased output must hold none of "saved", "backup", "backed up", ".bak"; re-frozen (step 4).

## Step 5 (dispatch 4; one foreground doubt-reviewer, names output read from a file; tests in tests/scripts/test_seeded_gold_files.py)
- test_the_layout_placeholders_are_exactly_the_colour_roles, test_the_colours_page_gives_each_role_its_v1_value, test_each_page_template_names_a_layout_that_ships, test_the_three_markdown_files_have_loadable_frontmatter, test_every_gold_file_fingerprint_is_in_the_list, test_a_gold_change_without_its_fingerprint_prints_the_one_to_add, test_a_fresh_toolset_is_seeded_cleanly_from_the_shipped_gold: OK
- test_the_layout_holds_no_literal_colour: OVER-CLAIMS (only the `<style>` block scanned). Fixed: added a check that the one `<style>` block is the page's only CSS (no `style=` attribute, no second block); re-frozen.
- test_shipped_versions_lists_the_four_seeded_names_with_valid_fingerprints: OVER-CLAIMS ("valid" = format only). Fixed: added a check that each list ends with its gold file's current fingerprint; re-frozen.
- test_the_colour_scan_names_every_kind_of_literal: OVER-CLAIMS (few functions and 2 keywords tried). Fixed: every colour function and every keyword in the list is tried; re-frozen green with its reason. 
- Reviewer's side note, not a name finding: the last test sets `$WIKI_GLOBAL_CONFIG` and never restores it (same as the older seeded tests; the file ends there).
- Strengthened tests not re-reviewed (assertions only added).
