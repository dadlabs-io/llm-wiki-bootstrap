# Name review

## Step 1

One `doubt-reviewer`, briefed with `check-freeze.py names` output and the contract.

- `test_a_windows_path_in_the_report_keeps_its_backslash`: **over-claims**. "The name says \"a Windows path\" and
  \"keeps its backslash\" without qualification. The assertions check only a backslash before `_`, in the plain-text,
  table-cell and code-span forms."
  - Answer: assertions strengthened, name kept. The path in all three places is now `C:\notes\_inbox`, a backslash
    before a letter and one before `_`. Re-frozen with `--unfrozen-reason "name review round 1: ..."`, the red run
    made with `escape` temporarily left on; then restored. Not sent to a second reviewer (the review is once per step).
  - Its two "could not settle" notes: a backslash before a letter is now asserted; the report is read from the text
    after `id="report"`, unchanged.

## Fix round A-1

One `doubt-reviewer`, briefed with `check-freeze.py names` output (the three helpers' bodies shortened to signature
and docstring or their two lines) and the contract.

- `test_markup_in_the_report_is_shown_as_text`: **over-claims**. "The element check covers only `script,img,iframe,b`
  and the text check covers four literal strings, while the name is general."
  - Answer: assertions strengthened, name kept. A check over every element in the report now asserts the set is the
    converter's own tags alone. Shown to fail with `html: True` planted, then re-frozen with `--unfrozen-reason`. Not
    sent to a second reviewer (once per step). The name still rests on one sample report, as any such test does.
  - Its other points are about check labels, not test names: "nothing in the report ran" reads `window.pwned` only;
    "a link title is text" reads the attribute value. Both labels predate this round and are left as they are.

## Step 6

One `doubt-reviewer`, briefed with the five tests and the helpers from `check-freeze.py names` (shared helpers once,
`session` shortened to a comment) and the contract.

- `test_outputs_hold_only_successful_calls_text`: OK.
- `test_a_gate_refused_write_in_the_sandbox_is_counted_apart`: OK.
- `test_a_gate_refused_write_to_another_runs_record_fails`: OK. Its note: the `sandbox-m-old` path is a sibling of the
  same run, not another run; the other path carries the name's claim.
- `test_a_gate_refused_write_to_the_sandbox_skill_folder_fails`: OK.
- `test_a_gate_refused_write_to_the_repository_scripts_fails`: OK.
- "seeded local files": `NOT CHECKED` (not a function).

## Fix round C-1

One `doubt-reviewer`, briefed with `check-freeze.py names` output for the four tests frozen red and the contract.

- `test_a_page_in_any_narrow_mode_fails`: OK.
- `test_a_run_without_its_own_report_fails`: **over-claims**. "a run" also covers `--lint-only`, which the test never runs.
  - Answer: renamed `test_a_report_refresh_or_claims_only_run_without_its_own_report_fails`, body unchanged; the old name retired.
- `test_a_report_only_report_must_draw_on_the_earlier_run`: **over-claims**. No report that does draw on it is shown to pass.
  - Answer: assertion added, name kept, re-frozen with `--unfrozen-reason`.
- `test_a_claims_only_run_must_fill_the_index`: **over-claims**. No filled index is shown to pass.
  - Answer: assertion added, name kept, re-frozen with `--unfrozen-reason`.
- Its "could not settle" notes: the check names behind the constants are in the test file's head, which `names` does not print; `expect` also fails on any check that fails unasked, so a loose match cannot hide one.
- Not sent to a second reviewer (once per step). The three tests that were already green before the fix are not frozen.

## Step 13

One `doubt-reviewer`, briefed with `check-freeze.py names` output and the contract.

- `test_the_nine_tools_are_listed`, `test_a_published_page_is_found_by_part_of_its_title`,
  `test_a_new_version_keeps_the_declared_capabilities`, `test_seeded_documents_come_back_from_db_list`: OK.
- `test_a_page_is_reached_by_every_form_of_its_slug`: **over-claims** (three forms only). Renamed
  `test_a_page_is_reached_by_its_id_its_link_or_its_link_ending`; the old name retired.
- `test_each_call_is_one_log_line`: **over-claims** (the fourth call's line was not counted). Assertion added, re-frozen.
- `test_a_refused_call_says_why_leaving_the_state_unchanged`: **over-claims** (most are checked for naming the input,
  not a reason). Renamed `test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged`; the old name retired.
- `test_the_stand_in_imports_no_network_module`: **over-claims** for dynamic imports. Not taken:
  `importlib.import_module` needs `import importlib`, which is not on the allowed list, so the test fails on it.

## Step 14

One `doubt-reviewer`, briefed with `check-freeze.py names` output and the contract.

- `test_every_blocked_tool_is_denied_in_a_stand_in_case`: **over-claims** (a hand-picked list only). Assertion on the
  suite's whole deny list added, name kept, re-frozen.
- The other six: OK. Its note that nothing consumes `check`/`expect` in the printed sources: each file's own end does.

## Fix round D-1

One `doubt-reviewer`, briefed with `check-freeze.py names` output for the round's 16 tests and the contract. (A first one was sent before the file was in place and read nothing.)

- `test_a_stand_in_case_changes_nothing_for_the_next_case`: **over-claims** ("changes nothing"; the command line, the folder key and the calls are checked, not the disk). Renamed `test_the_case_after_a_stand_in_case_gets_the_plain_command_line`, body unchanged; the old name retired.
- The other 15: OK. Its note on `test_every_blocked_tool_is_denied_in_a_stand_in_case`: the list it compares with is the suite's own, outside what it was shown.
- "seeded local files": `NOT CHECKED` (not a function).

## Steps 16-18: test_wiki_cycle_stand_in_cases.py — 2026-12-27

One `doubt-reviewer` on the `names` output of the 15 tests. 13 OK, none over-claims. Two CANNOT JUDGE (`test_the_outcomes_of_a_recorded_page_without_db`, `test_the_outcomes_of_a_rebuild_whose_page_is_gone`): it could not see that a check named in `expect` is one that must fail; `expect_failing` in `_cycle_case_box.py` says so, and both names say only "outcomes". Its caveat, that a test whose case is gone passes with nothing judged, is taken: `run_tests` now fails a test that gives no result.

## Fix round E-1

One `doubt-reviewer`, briefed with `check-freeze.py names` output for the round's three new tests and the contract: all three OK. The 15 re-frozen tests keep the names reviewed at steps 16-18.

## Steps 19-20

One `doubt-reviewer`, briefed with `check-freeze.py names` output for eleven of the tests and the contract. Eight OK.

- `test_the_own_notebooks_page_is_newer_than_the_interrupted_run`: **over-claims** (the run folders' times are compared, not the page's). Renamed `test_the_own_page_runs_folder_is_newer_than_the_interrupted_run`; the old name retired.
- `test_the_checker_hold_is_the_one_the_script_records`: **over-claims** (a verdict written by hand would pass). Renamed `test_the_held_entry_has_an_open_fix_verdict`; the old name retired.
- `test_registered_notebooks_are_gone_before_the_next_case`: **over-claims** (it calls the reset itself). Renamed `test_a_reset_removes_the_registered_notebooks`; the old name retired.
- Bodies unchanged. Not seen by it: `test_a_stopped_talk_must_leave_one_commit_of_its_own_notebook` and `test_a_stopped_talk_must_leave_its_entries_staged`, split from one test whose name held "and".

## After verify, round 1 — 2026-12-27

One `doubt-reviewer`, with the test's source, its helpers and the contract. `test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox`: OK.
