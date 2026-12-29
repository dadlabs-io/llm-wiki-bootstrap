# Implement log — 311-checker-skips-checked

## Step 1 — 2026-12-29
- Changed: `scripts/wiki-cycle-scope.py` (new `already_checked`; `cmd_checker` leaves those out and counts them; `--recheck`; usage line, `checker` paragraph, docstring), `tests/scripts/test_cycle_scope.py` (helpers `checked_nb`, `checker_run`; four tests).
- Cycles, each frozen in `test-freeze.json`: leaves out checked entries (red 330/332, green 332/332); `--recheck` (red 332/334 on the unrecognised argument, green 334/334); unreadable sidecar (red 335/336 on a traceback, green 336/336). One coverage test frozen green (curly quotes in a sidecar), renamed after name review.
- `tests/scripts/test_checker_hold.py`: 12/12, not edited.
- Freeze limit: `checked_nb` and `checker_run` are nested in the file's `with` block, so no frozen hash covers them.
- Help text has no test; read with `checker --help` and in the diff.
- Python pack: `scaffolding-python-projects --check` 4/14; `gating-python-changes --tier fast --changed --base 65949f2` red at gate 1 (ruff format on both files; E741 shown in existing test code, and the new `checker_run` helper uses `l` the same way, so it draws it too; the full list was never printed), then the gate script crashed printing (cp1252 UnicodeEncodeError). The repo has no ruff config; `ruff check scripts/wiki-cycle-scope.py` alone: All checks passed. No `.pre-commit-config.yaml`, no `CONSTRAINTS.md`, no `step_gates`.

## Mutation pass (by hand)
- `prove_tests_bite.py` cannot reach `scripts/`. One bug at a time in a temporary copy of `scripts/`, the test file pointed at it with `WIKI_SCOPE_SCRIPT`; killed when the file does not exit 0. Unmutated copy first: 337/337. The repo script's sha256 was the same before and after.
- 29 mutants (M0 a canary on an unchanged line): 27 killed, 2 survived.

| id | change | result |
|---|---|---|
| M0 | canary: `if not (raw and raw.is_file())` loses `not` | killed |
| M1 | no sidecar returns True | killed |
| M2 | `sc is None` -> `sc is not None` | killed |
| M3 | slug from `.name`, not `.stem` | killed |
| M4 | `checker` key misspelt | killed |
| M5 | sidecar read as ascii | killed |
| M6 | `== "pass"` -> `!= "pass"` | killed |
| M7 | `"pass"` -> `"passed"` | killed |
| M8 | `or` -> `and` between pass and fix | killed |
| M9 | `"fix" and` -> `"fix" or` | killed |
| M10 | `"fix"` -> `"fixed"` | killed |
| M11 | `corrected` always True | killed |
| M12 | `corrected` negated | killed |
| M13 | `ValueError` not caught | killed |
| M14 | `OSError` not caught | survived |
| M15 | `AttributeError` not caught | survived |
| M16 | the stop returns False | killed |
| M17 | the stop returns True | killed |
| M18 | the error does not name the file | killed |
| M19 | the error takes two lines | killed |
| M20 | `not args.recheck` -> `args.recheck` | killed |
| M21 | `--recheck` ignored | killed |
| M22 | left-out entry not counted | killed |
| M23 | no `continue` after leaving out | killed |
| M24 | suffix always printed | killed |
| M25 | suffix condition negated | killed |
| M26 | total leaves out the left-out entries | killed |
| M27 | suffix not printed | killed |
| M28 | `--recheck` `store_false` | killed |

- M14, M15, reason: not equivalent (an unopenable sidecar, or one that is not an object, would end in a traceback: still a stop, without the one line). Neither has been seen; the plan and the brief ask for one catch-all with its one test, so no test per shape.
