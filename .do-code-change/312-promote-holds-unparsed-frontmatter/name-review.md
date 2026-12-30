# Name review

## Step 1

`NOT CHECKED tests/scripts/test_frontmatter_hold.py::test_frontmatter_hold - the test's source was not found`

The test is a standalone script with no test function, frozen as a whole file. `check-freeze.py names` printed nothing to review, so no reviewer was spawned.

## Fix round 1

One `doubt-reviewer` on the `check-freeze.py names` output.
- `test_search_mode.py::test_gpu_check_that_cannot_be_imported_reports_no_gpu`: over-claims "cannot be imported" (the only check on the cause was that the message names the file). Fixed: the assertion now requires the missing-file error; re-frozen. "reports no GPU" holds. The reviewer could not tell whether a `check()` failure fails the run: it does, the script exits 1 on any failed check (seen red at the freeze).
- `test_frontmatter_hold.py`: NOT CHECKED (a standalone script, no test function).
