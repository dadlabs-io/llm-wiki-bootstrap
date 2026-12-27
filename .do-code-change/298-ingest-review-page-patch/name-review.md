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
