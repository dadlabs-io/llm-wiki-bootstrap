# Name review - 258-task-list-steps

## Step 1 (one doubt-reviewer, briefed with `check-freeze.py names` output, read from a file)

Over-claims reported, none edited (no test changed, so no re-freeze); each is recorded as a trade-off or handed back:
- `add_with_a_log_heading_line_in_details_leaves_the_stack_byte_identical`: `snapshot()` compares decoded text of `*.md` under tasks/ (universal newlines; no other file types, nothing outside the folder), so "byte identical" is text-identical. Trade-off accepted: the script writes only through `atomic_write_text` of cards and ORDER.md, and the name is the plan's comparison-rule wording. Handed back for a rename if wanted (`..._leaves_every_md_file_unchanged`).
- `done_details_with_a_steps_heading_line_is_refused_...`: one heading form and one flag on the `done` path (the sibling `set` test has all forms); `done` shares `new_details` with `set`. Trade-off accepted.
- `details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line`: one fixed text; the check label calls `**Logs**` mid-line though it starts its line. Trade-off accepted; label wording noted.
- `replace_details_keeps_...`: name holds; the label says "only the details change" but only the body is compared (fields and ORDER.md not). Handed back.
- `heading_of_reads_...`: no `__Steps__`, italic or tab-indented rows; coverage gap, not a false claim.
- The reviewer could not settle whether helpers repeat at module level (they are defined once; the dump repeats them per test) or that `tcm` is imported (it is, earlier in the file).
Holds: the `set` Steps and Log tests, the `log_appends...` test, the 80-character cut test.
