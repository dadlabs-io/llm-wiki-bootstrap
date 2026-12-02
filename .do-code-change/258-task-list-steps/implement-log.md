# implement-log - 258-task-list-steps

Baseline: `scope-baseline.json` at 7798bd3 (captured before the first red; the brief's path to scope-guard.py did not exist, the copy under `~/.claude/skills/verifying-before-done/scripts/` was used). Freeze file: `test-freeze.json` here. Before the change `tests/scripts/test_task_cards.py` was 72/72 passed. No CONSTRAINTS.md. No .pre-commit-config.yaml in the repo. pyproject.toml is the tooling environment only (`package = false`, no ruff/pyright/pytest config): the python pack's gate was not run (nothing to gate against).

## Step 1 - `heading_of`, `_split`, `add_log`, the details guard
- Tests (top-level functions in a new `# --- steps` section of `tests/scripts/test_task_cards.py`, run by a driver that turns a raising test into one FAIL): 8 frozen red (witness: the whole script exits 1, the FAIL lines of each test read in the red run), 1 frozen green with a reason (`details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line`, bite to be shown by the hand mutants in the plan).
- Stub first: `heading_of` raised NotImplementedError. Red run: 75/116 passed; every new test failed for the right reason (set/done/append exit 0 and the steps lost; `log` stacked a second `**Log**` under `**Log** (2026)` / `## Log`; `heading_of` raised NotImplementedError). `set --details` without `--replace-details` was already refused by #101 but without `step N add` in the message, so the tests asserting that message were red.
- Green: `uv run python tests/scripts/test_task_cards.py` -> `117/117 passed`. `SECTION_MARKS` deleted (nothing else read it).
- new function, searched for: heading_of, SECTION_MARKS, checkbox, `\[ \]`, Steps, found none (the plan's own search; `SECTION_MARKS` replaced).
- Doubt: `doubt-log.md` (heading_of and the guard: no clause failed). Name review: `name-review.md`.
- Gap for the plan: on `add`, the refusal message points to `step <N> add` with the id the card would have had; card N is never written.

## Step 2 - rule 7, "seven" texts, the add-refusal wording (orchestrator ruling, checkpoints.md)
- 6 tests frozen red (witness: the whole script exits 1, each test's FAIL lines in the run). Red run: `119/132 passed` before the lint test's fixture got an entry page and its clean assertion was moved off the lint's exit code (the lint exits 3 in a scratch project: no qmd collection), then `... 119/132 passed` with every new test red for its own reason: `ok: the six task rules hold` where rule 7 was expected, `save` accepted a second heading, the add refusal said `step 100 add`.
- Green: `132/132 passed`. Texts changed: `_task_cards.py` docstring and comments, `wiki-tasks.py` usage and the `ok:` line, `wiki-lint-mechanical.py` line 988, the test file's line 8.
- Name review: one test strengthened and re-frozen (see `name-review.md`). Doubt: no non-trivial decision.

## Step 3 - `step <N> tick|untick <L> [--note]`
- Stubs first (`Step`, `label_of`, `Card.steps`, `Card.set_step` raising NotImplementedError); 12 tests frozen red. Red run: `132/178 passed` (the `step` command was an argparse invalid choice, refusals asserted the script's own `error:` line so none passed by accident; `steps_reads...` raised NotImplementedError).
- Green: first run `176/181` (the harness compared `''` with `None` in `fields_of`); fixed in the helper, two tests re-frozen with that reason; then `181/181 passed`.
- new function, searched for: label_of, set_step, steps(, `\[ \]`, found none (Grep over scripts/: only `_task_cards.py` and two unrelated files).

## Step 4 - `step <N> add "<title>" [--label L]`
- Stubs first (`next_label`, `Card.add_step`); 10 tests frozen red. Red run: `182/228 passed`.
- Green: `231/231 passed`; after the name review strengthened one test, `233/233 passed` (52 s alone).
- Doubt cycle on `add_step`: no actionable finding (`doubt-log.md`). Name review: `name-review.md`.

## Whole tests/scripts suite, once, at the end of the dispatch
78 files run one after another (`uv run python <file>`): 77 exit 0 with every check passed (counts in the hand-back). `test_task_cards.py` hit the 280 s per-file limit of the loop while three reviewer runs and waits shared the machine (rc 124, no result line); alone it ran `233/233 passed` in 52 s.
