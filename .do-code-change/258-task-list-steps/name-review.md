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

## Step 2 (one doubt-reviewer, `check-freeze.py names` output read from a file)
- `add_details_with_a_heading_line_does_not_point_to_the_card_it_never_wrote`: over-claim (only `step 100`/`log 100` forbidden). Fixed: the check forbids any `100` in stderr; re-frozen with `--unfrozen-reason "name review round 1: ..."`.
- `save_refuses_a_write_..._naming_rule_7`: "nothing written" is `snapshot()` over `*.md` under tasks/ only. Trade-off accepted (the file's one comparison helper, steps 1-4).
- `lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none`: the clean half asserts the report lines, not an exit 0 (the lint exits 3 in a scratch project: no qmd collection), and the breach half does not assert the absence of the `_None` line. Trade-off accepted; the exit 3 is the lint's own "part checked nothing", unrelated to rule 7.
- `check_prints_the_seven_rules_ok_line_for_hand_edited_steps_...`: holds (caveat: the hand-edited body is covered through the ok line).
- Holds: `check_exits_1_naming_rule_7_...`, `a_rule_7_breach_already_on_a_card_...`.

## Step 3
- `untick_restores_the_box_that_tick_set`: over-claim (tick's effect unchecked). Fixed: tick's exit and the ticked box are asserted; re-frozen with a reason.
- `tick_on_an_already_ticked_step_exits_0_saying_so_writing_nothing`: "writing nothing" is `snapshot()` over `*.md` by content. Trade-off accepted (as above).
- The note-whitespace collapse (`"tests   green"` to one space) is the plan's `' '.join(t.split())`; noise.
- Harness fix, not a name finding: `fields_of` now reads `None` as `""` (a card written by `Card.text()` has `next:` bare where `put_card` wrote `''`); two tests re-frozen with that reason.
- Holds: the other nine.

## Step 4
- `step_add_refuses_an_unknown_card_or_a_card_with_two_steps_or_log_headings`: over-claim (the noted and Markdown second-heading forms staged but unused). Fixed: all four forms asserted; re-frozen with a reason.
- `step_add_refuses_a_bad_title_label_or_note_writing_nothing`: "writing nothing" by `snapshot()` over `*.md`. Trade-off accepted.
- `add_past_ten_steps_writes_the_line_then_warns_with_the_count`: "without a warning" is read on stdout only. Trade-off accepted (the script prints no warning to stderr).
- Holds: the other seven. `tcm` is defined at module level earlier in the file (the dump does not list it).
