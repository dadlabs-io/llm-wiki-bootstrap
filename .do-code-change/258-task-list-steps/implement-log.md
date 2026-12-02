# implement-log - 258-task-list-steps

Baseline: `scope-baseline.json` at 7798bd3 (captured before the first red; the brief's path to scope-guard.py did not exist, the copy under `~/.claude/skills/verifying-before-done/scripts/` was used). Freeze file: `test-freeze.json` here. Before the change `tests/scripts/test_task_cards.py` was 72/72 passed. No CONSTRAINTS.md. No .pre-commit-config.yaml in the repo. pyproject.toml is the tooling environment only (`package = false`, no ruff/pyright/pytest config): the python pack's gate was not run (nothing to gate against).

## Step 1 - `heading_of`, `_split`, `add_log`, the details guard
- Tests (top-level functions in a new `# --- steps` section of `tests/scripts/test_task_cards.py`, run by a driver that turns a raising test into one FAIL): 8 frozen red (witness: the whole script exits 1, the FAIL lines of each test read in the red run), 1 frozen green with a reason (`details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line`, bite to be shown by the hand mutants in the plan).
- Stub first: `heading_of` raised NotImplementedError. Red run: 75/116 passed; every new test failed for the right reason (set/done/append exit 0 and the steps lost; `log` stacked a second `**Log**` under `**Log** (2026)` / `## Log`; `heading_of` raised NotImplementedError). `set --details` without `--replace-details` was already refused by #101 but without `step N add` in the message, so the tests asserting that message were red.
- Green: `uv run python tests/scripts/test_task_cards.py` -> `117/117 passed`. `SECTION_MARKS` deleted (nothing else read it).
- new function, searched for: heading_of, SECTION_MARKS, checkbox, `\[ \]`, Steps, found none (the plan's own search; `SECTION_MARKS` replaced).
- Doubt: `doubt-log.md` (heading_of and the guard: no clause failed). Name review: `name-review.md`.
- Gap for the plan: on `add`, the refusal message points to `step <N> add` with the id the card would have had; card N is never written.
