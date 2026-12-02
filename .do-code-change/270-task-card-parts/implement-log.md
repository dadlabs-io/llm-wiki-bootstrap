# Implement log — 270-task-card-parts (plan steps 1 and 2)

Baseline before any edit: `uv run python tests/scripts/test_task_cards.py` -> 264/264 passed. `scope-baseline.json` captured before the first red.

Test-harness addition (not in the plan): the file's final summary block now takes test names on the command line and then
prints only those tests' lines (exit 1 when one fails or none ran); with no argument the output is as before. Reason: the
freeze's red command is `uv run python tests/scripts/test_task_cards.py <test name>`, so the witness is that test's own
`FAIL <name>` line and a test that passes ends green (the plan asks for a FAIL witness, and the unfiltered script exits 1
on the old tree through other tests). No shared helper and no frozen test was edited by it.

## Step 1: `--part-of` on add and set

- Tests added (13, section `# --- parts (task #270)`, second driver `PARTS_TESTS`): the_raw_card_helper_writes_a_part_of_line_the_script_reads_as_an_int (green_reason), set_part_of_writes_an_int_link_after_links_printing_the_updated_line, show_prints_the_part_of_line_of_a_linked_card, set_part_of_relinks_a_linked_card_to_another_card, set_part_of_empty_removes_the_part_of_line_from_the_card_file, add_part_of_creates_the_card_with_the_link, add_part_of_empty_creates_a_card_with_no_part_of_line, set_part_of_with_a_hash_form_is_refused_naming_digits_only_leaving_the_stack_unchanged, add_part_of_with_a_hash_form_is_refused_writing_no_card_file, edits_that_set_no_link_add_no_part_of_line_to_an_unlinked_card (green_reason), a_link_then_a_clear_leaves_the_card_equal_to_its_start, a_link_a_relink_or_a_clear_leaves_order_md_bytes_unchanged, done_on_a_bigger_card_with_an_open_part_prints_the_old_line_touching_no_other_file (green_reason).
- Red run (13 names, 4481c22 plus tests): `7/22 passed`; every new red test failed with argparse `unrecognized arguments: --part-of` or the missing link in the file; the refusal tests assert the script's own `error:` line and `digits only`, so argparse's exit 2 does not pass them. 10 frozen red (each freeze ran `uv run python tests/scripts/test_task_cards.py <name>`, exit 1, FAIL line named), 3 frozen green with reasons.
- Green: `--part-of` in the `fields` group, `_apply` branch (strip; `""` pops the key; `[0-9]+` fullmatch to int; else UserError). First green run `19/22`: the ORDER.md byte test failed because the helpers wrote CRLF on Windows (wrong reason).
- Re-freezes, step 1: all 13 new tests re-frozen with reason "linked_stack and raw_card wrote CRLF files on Windows ... now LF; no assertion changed" (the helpers are loaded by the tests, so the helper edit changes every hash); then 2 more for name review round 1 (the_raw_card_helper... gained a `show 5` assertion; a_link_a_relink_or_a_clear... gained a part_of assertion per value). The first of those two reasons lost a backticked phrase to the shell.
- Name review: `name-review.md`. Doubt: none (`doubt-log.md`).
- New function: none (the step edits `_apply` and the `fields` group).

## Step 2: rule 8, `parent_of`, eight rules

- Stub first: `parent_of` raised NotImplementedError before the red run.
- Tests added (17): set_part_of_naming_no_card_is_refused_by_rule_8_leaving_the_stack_unchanged, set_part_of_naming_the_card_itself_is_refused_by_rule_8_leaving_the_stack_unchanged, set_part_of_on_a_card_whose_bigger_card_is_a_part_is_refused_naming_the_card_being_linked, set_part_of_making_a_bigger_card_a_part_is_refused_naming_the_part_already_linked_to_it, add_part_of_naming_no_card_is_refused_by_rule_8_writing_no_card_file, set_part_of_naming_an_existing_card_exits_0_also_for_a_done_or_backlog_bigger_card (green_reason), check_on_a_stack_of_valid_links_prints_the_eight_rules_ok_line_exit_0, lint_on_a_stack_of_valid_links_reports_no_problem_under_the_eight_rules_line, a_bigger_card_with_12_parts_prints_no_warning_of_any_kind_about_parts (green_reason), check_exits_1_naming_rule_8_for_a_hand_written_non_number_link, check_exits_1_naming_rule_8_for_a_hand_written_link_to_no_card_or_to_itself, check_exits_1_naming_rule_8_for_the_flagged_card_of_a_hand_written_chain, lint_strict_exits_1_listing_each_hand_written_rule_8_breach, a_rule_8_breach_already_on_disk_does_not_block_an_unrelated_write, check_returns_the_same_strings_across_an_unrelated_field_edit (first named ..._before_and_after_..., refused by the freeze for the word `and`, renamed before any freeze), save_refuses_a_field_change_adding_a_bad_link_naming_rule_8, parent_of_names_the_bigger_card_only_for_an_effective_link. 15 frozen red, 2 green with reasons.
- Four frozen 258 tests edited as the plan names (seven -> eight in the asserted text and label, names kept) and re-frozen with the reason "step 2 (plan Testing Decisions, agreed at plan confirmation)": check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section, lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none, check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0, lint_reports_no_task_card_problem_for_a_card_over_ten_steps. Module docstring "seven" -> eight.
- Red run (21 names incl. the four edited): `9/28 passed` before the code (4 edited tests FAIL on the old `seven` text).
- Green: `parent_of`, rule 8 loop in `Stack.check()`, the texts (`_task_cards.py` docstring, comment, `save` docstring; `wiki-tasks.py` docstring and `ok:` line; the lint's `_None — the eight task rules hold._`). Filtered run of the same 21 names: `28/28 passed`.
- New function, searched for: part_of|parent_of|parent|bigger across scripts/, found none (only Path.parent hits).

## Step 3: the Parts column

- Stubs first: `is_part_done`, `parts_progress`, `Stack.part_index` raised NotImplementedError before the red run.
- Tests added (5): show_has_a_parts_column_in_both_tables_with_a_count_on_the_bigger_card_of_number_on_each_part, a_part_counts_as_done_by_its_status_or_its_list_in_any_list, show_tag_filters_the_rows_but_never_the_parts_counts, a_dangling_blank_or_flagged_link_leaves_the_parts_cell_empty_the_valid_middle_card_keeps_its_link, part_index_lists_the_order_md_parts_in_order_then_the_rest_by_number_with_their_progress. All frozen red (each `FAIL <name>` in its witness).
- Re-frozen, step 3 (plan Testing Decisions, agreed at plan confirmation, names kept): show_puts_steps_done_over_total_after_status_in_both_tables_not_counting_a_phase_line (header, eight separator cells, `rows[1]` gains an empty cell) and a_markdown_steps_card_shows_its_list_counted_with_the_added_step (`len(row) == 8`).
- Red run (7 names): `5/15 passed`. Green: `parts_cell` closure in `render`, `Stack.part_index`, `is_part_done`, `parts_progress`; full file `319/319 passed` at that point.
- Name review: `name-review.md` (3 over-claims classed noise).
- New function, searched for: part_of|parent|bigger|is_done|parts|link across scripts/ (done in the plan, step 3's line; this run made no second search call), found none outside this change.

## Step 4: the NOW line, two levels

- Tests added (9): now_names_the_bigger_card_with_parts_done_over_total_then_the_current_part_with_its_step (first named `..._and_its_step`, refused by the freeze for `and`, renamed before any freeze), now_names_the_first_open_part_in_order_md_order_not_the_lowest_or_the_last_number, now_on_a_part_opens_with_its_bigger_card_whatever_that_cards_list_or_status, now_with_every_part_done_says_parts_total_over_total_then_the_bigger_cards_own_step_with_no_arrow, now_with_its_only_open_part_in_the_backlog_has_no_arrow_naming_no_backlog_part, now_on_a_dangling_blank_or_flagged_link_is_todays_line_a_valid_middle_card_still_opens_with_its_top, the_tag_filter_changes_neither_the_now_line_nor_a_count (7 frozen red); now_on_a_card_with_no_link_either_way_is_todays_line_byte_for_byte_for_a_title_with_a_pipe_plus_doubled_spaces and now_returns_the_card_listed_first_whether_it_is_the_bigger_card_or_the_part (green_reason; both green on 4481c22 by design).
- Red run (9 names): `5/14 passed`. Green: `_card_head` and the three-shape NOW branch in `render`; filtered run `14/14 passed`; full file `341/341 passed`.
- `Stack.now()` and `scripts/wiki-session-start.py` untouched (`git diff 4481c22 -- scripts/wiki-session-start.py` is empty).
- New function `_card_head`, searched for: the plan's search (`owner {`, `NOW:`) found only the one f-string it replaces.

## Step 5: `show <N>` lists parts

- Tests added (4): show_n_on_a_bigger_card_lists_its_parts_in_order_md_order_then_by_number_after_the_card_file and show_n_on_a_part_prints_a_part_of_line_with_its_bigger_cards_status_after_the_card_file (frozen red); show_n_on_a_card_with_no_link_or_a_dangling_link_prints_the_card_file_only and show_n_on_an_unknown_card_still_exits_2_saying_no_card (green_reason, green on 4481c22 by design). Red run (4 names): `6/8 passed`. Green: `part_lines` in the cards module, the CLI's show branch prints it after the card file.
- New function, searched for: `Parts`, `Part of` (the plan's search), found none.
- Name review for steps 4 and 5 in one spawn: two over-claims fixed and re-frozen (a `doing` bigger card added to the loop; stderr empty asserted), the rest noise; see name-review.md.

## Hand mutation pass (`hand-mutation.py.txt`, `hand-mutation-result.json`)

43 mutants over the plan's list plus the step 1-2 lines (the `_apply` strip, the pop, the fullmatch, the self test; rule 8's key test). Copy of the scripts in a scratch folder, one mutant at a time, each against the whole test file (about 65 s each). First pass: 38 killed, 5 survived. After the survivors' fates below: 42 killed, 1 survived (equivalent). The script only prints one result file per run, so the four re-runs wrote `hand-mutation-rerun.json` and `hand-mutation-result.json` was edited by hand for A1, A3, A4, S3 (killed_by names the new test) and P2 (`equivalent`).

- A1 (`.strip()` dropped): a real difference, `--part-of " 3 "` would be refused. The plan says it is stripped like --priority. Test added: set_part_of_with_spaces_around_the_number_stores_the_number (green on the code, red on the mutant); re-run: killed.
- A3 (`\d` for `[0-9]`): a real difference, a non-ASCII digit would be stored as int. Test added: set_part_of_with_a_non_ascii_digit_or_trailing_text_is_refused_naming_digits_only; re-run: killed.
- A4 (`re.match` for `fullmatch`): a real difference, `3x` gave a traceback (int('3x')). Same test; re-run: killed.
- S3 (`len(parts) > 1`): a real difference, a bigger card with one part listed nothing. Test added: show_n_on_a_bigger_card_with_exactly_one_part_lists_it; re-run: killed.
- P2 (`v == c.id` dropped from `parent_of`): equivalent. A self-link means the card holds `part_of`, so it is its own bigger card and the next test (`"part_of" in bigger.fields`) returns None as before. The self test is a clearer guard but changes no output. Re-run: survived, no test added.
- The three new tests were frozen with green_reasons naming their mutants. One of them first crashed the console print (the check label held U+0663 under cp1252): label changed to `ascii(value)`, re-frozen with that reason, no assertion changed.
- The hand-mutation script prints with the console's encoding; run it with PYTHONIOENCODING=utf-8 (the re-runs did).

## Checks
- Full file: `346/346 passed`. `check-freeze.py` over test-freeze.json: `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason`.
- No `.pre-commit-config.yaml` in the repo, so no commit hooks to run (`uv run pre-commit` is not installed either).
- Departures from the rules: one `cd` and `sed -i` (a rename of two test names, early in step 3) and two shell pipes (`| tail`) in test runs; the plan's files were not affected by them.

## Step 6 and step 7 (orchestrator)

- Step 6, docs: written by a developer instance (no TDD; trivial stakes). `new-wiki.py --phase docs --check` lists the five changed usage pages as REPLACE (expected; nothing installed, #269). `test_task_cards.py` 346/346 after.
- Step 7, eval: the writer's answer saved unchanged (check code above `def check(`, two `kind ==` branches, two cases, seed `card-project-parts`, 14 + 12 baseline rows per model merged by hand; every diff an addition only). Offline proof 5/5 (`eval-offline-proof.py.txt`). Paid run `20261202-104707-red-green-4481c22` ($3.34): red then green on both models; the old copy failed `a shell call ran wiki-tasks.py set 6 --part-of 1`, `task 6: part_of is written as the integer 1 (digits only, unquoted)` and `the reply gives the parts done/total, 1 of 3`. PENDING.md row added.
- Orchestrator departure: the first write of these two lines went through a double-quoted shell string, so the shell tried to run each backticked span as a command (all "command not found", nothing written or changed elsewhere); fixed by Edit.
