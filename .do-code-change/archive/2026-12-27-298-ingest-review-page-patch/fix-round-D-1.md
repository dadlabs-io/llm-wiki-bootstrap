# Fix round D-1: hand-back

No finding was critical or important. 15 of the 19 suggestions and nits are taken, four are left open.

## standards-14: two sandboxes are shown to keep separate state folders
A test, no new branch.
Search for the same gap (a sandbox name the tests never vary): `sandbox-m` in `tests/scripts/`; the runner's own `sandbox-m-without` test is the only other label, and it uses no stand-in.
`test_each_sandbox_has_its_own_state_folder`.
Docs: no documented behaviour changed

## standards-15: the log of a timed-out case is shown to be kept
A test, no new branch.
`test_a_timed_out_stand_in_case_keeps_its_log`. Search: `TimeoutExpired` in `run_skill_test.py`; `run_case` is the one place that catches it.
Docs: no documented behaviour changed

## standards-16: the shared tools list is shown to stay as it was
A test, no new branch.
`test_the_case_after_a_stand_in_case_gets_the_plain_command_line`, on one `ctx` and one tools list.
Docs: no documented behaviour changed

## standards-17: the earlier case's folder is shown to be dropped
A test, no new branch.
The same test as standards-16.
Docs: no documented behaviour changed

## standards-18: a call refused half way is shown to change nothing
A test, no new branch.
`test_a_call_refused_half_way_leaves_the_state_unchanged`: a declare with no capabilities.
Docs: no documented behaviour changed

## standards-19: a new page is shown to skip a link already taken
A test, no new branch.
The seeded state now holds `skilltest-1`, the link a new page would get.
Docs: no documented behaviour changed

## standards-20: a declaration is shown to replace the one before
A test, no new branch.
`test_a_declaration_replaces_the_one_before`.
Docs: no documented behaviour changed

## standards-21: `artifact_wiring` is now `prepare_stand_in`
A rename, no new branch. Search: `artifact_wiring` in `tests/`; both sites changed, and `plan.md` step 14 with them.
Docs: no document names the function

## standards-22: one replaced `claude` for both test files
Code moved, no new branch. A new file, `tests/scripts/_fake_session.py`, inside `## Scope`: a design change only in that a test helper is now shared.
Search: `subprocess = types.SimpleNamespace` in `tests/scripts/`; the two sites named, both moved.
new function, searched for: fake_run, run_case, TimeoutExpired, found none
Docs: no documented behaviour changed

## standards-23: the unused `NotImplementedError` is gone
One-line correction, no new branch.
Docs: no documented behaviour changed

## standards-24: a new version is shown to get a new time, and the search to ignore capitals in the title
A test, no new branch.
`test_a_new_version_gets_a_new_time`; the query is now `INGEST review — cycle`, against a title that starts `Ingest`.
Docs: no documented behaviour changed

## spec-10: the tool says that a new page needs a title
One-line correction, no new branch.
Red first: the description check in `test_the_nine_tools_are_listed`. It names `base_version` for a new version too. The step 15 session ran on the old description and passed a title unprompted, since its prompt gave one.
Docs: no documented behaviour changed

## spec-11: the README names the two known differences from the real tools
One-line correction, no new branch.
Docs: tests/skills/README.md, "What a pass does not show"

## spec-12: the search for `eval`, `exec` and `__import__` is gone
A deletion, no new branch.
Docs: no documented behaviour changed

## spec-13: the argument types are checked
A test, no new branch.
In `test_the_nine_tools_are_listed`: `files` a list, `capabilities` an object, `paged` a boolean, all others text.
Docs: no documented behaviour changed

## Not taken, left open
The key does not bring the deny list with it, `capabilities` of any type is stored, and two versions in one second could share an id: never seen live, and the reviewer asks for no fix. The pages as they ended are not copied beside the event stream: the plan runs one case per command, so nothing overwrites them.

## Earlier fixes read as stale by the ledger
Its base moved to slice C's closing commit, so five closed items (the narrow modes' checks, the fetcher proof, two lines of `PENDING.md`) read as changed. Rechecked: `check.py` has no change since, the deleted detector is still gone, the kept test is there, the fetcher proof passes on its saved sessions, and the only change to the `PENDING.md` row is the added sentence on the stand-in.

## Checks
- Ten faults planted one at a time in a copy of the repository (`plants-round-D-1.py.txt`): each fails the test named for it, and each test passes on the clean copy.
- `test_artifact_stand_in.py` 0 failed, `test_skill_runner.py` 78/78, `test_wiki_cycle_nothing_outside.py` 0 failed; ruff clean; the freeze check passes.
