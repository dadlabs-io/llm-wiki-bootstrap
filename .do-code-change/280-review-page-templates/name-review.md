# Name review

## Step 1 (one foreground doubt-reviewer, fed by `check-freeze.py names --step 1`)
- test_seed_writes_the_four_files_from_the_gold: OK
- test_status_lists_the_four_missing_files_as_seed: OK
- test_phase_docs_check_lists_the_four_missing_files: OK (its "nothing written" check is toolset-only; the name does not claim it)
- test_one_failed_copy_is_listed_failed_the_other_three_are_written: OK
- test_dry_run_lists_the_four_files_writing_nothing: OVER-CLAIMS ("writing nothing" checked only under the toolset root, not the registry or config). Fixed: the snapshot now covers the whole temp folder; re-frozen with `--unfrozen-reason "name review round 1: ..."`. Not re-reviewed (assertion strengthened only).
