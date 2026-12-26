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
