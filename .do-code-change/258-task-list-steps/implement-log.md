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

## Step 5 - `show`: Steps column, NOW's current step (dispatch 2)
- 3 tests frozen red (witness: whole script exit 1). Red run: `235/247 passed`; each new check red for its own reason (header without `Steps`, empty cell, NOW line with no tail). The `set --replace-details` check inside the Markdown test was already green (nothing to change there). One rename (the freeze tool refused `and` in a name).
- Green: `uv run python tests/scripts/test_task_cards.py` -> `247/247 passed`. Code: `_steps_cell`, `_now_step`, `render` in `_task_cards.py`. NOW cut: 77 characters + `...` (80 in all), as the guard message does.
- Name review: `name-review.md`; two tests strengthened (whole row of card 1; exit of `step add`), re-frozen with reasons.
- Doubt: no non-trivial decision (a count and a string).

## Step 6 - the over-10 warning in `check`
- `STEP_LIMIT` and `SPLIT_ADVICE` already existed (step 4). Stub `Stack.size_warnings` (NotImplementedError); 3 tests frozen red. Red run: `258/261 passed` (the two `check` output tests, the direct `size_warnings` test). Two invariant tests (a 93-step card never refused; the lint's clean line with a 12-step card) were green on the stub: frozen green with reasons, bite shown by hand mutant M33 below.
- Green: `261/261 passed`. Code: `Stack.size_warnings`, `wiki-tasks.py check` prints them after the ok line / the errors, before `tasks_dir=`; the usage line says so.
- Doubt: no non-trivial decision (a filter over `steps()`; the "never in check()" property is pinned by tests and M33).

## Hand mutation pass (mutation is on demand; script `hand-mutation.py.txt`, extra `hand-mutation-extra.py.txt`)
- Run on a scratch copy of `scripts/` and the test file (one change at a time, never in the repo). First pass `hand-mutation-result.json`: 62 mutants, killed 59, survived 3 (M27, W6, W14); baseline 261/261.
  - M27 (`BOX_RE.sub` without `count=1`): equivalent. `steps()` returns only lines with exactly one box, and `set_step` changes only those lines, so replacing every box equals replacing the first.
  - W6 (`<= 80` to `< 80` in the guard message cut): survived, no test had a heading line of exactly 80 characters. New test `details_refusal_message_keeps_a_heading_line_of_exactly_80_characters`.
  - W14 (the Log label as typed, not as on the card): survived, every note test typed the card's own case. New test `tick_note_logs_the_label_as_written_on_the_card_not_as_typed`.
- Second run `hand-mutation-rerun-result.json` (baseline 264/264 with the new tests): W6, W14 and 8 extra mutants (E1 a heading accepted mid-line, E2 `**Logs**` accepted, E3 Markdown regex `.search`, E4 title not stripped, E5 trailing blanks kept, E6 `*` bullets not steps, E7 limit off by one, E8 NOW shows the label only) all killed; M27 still survives (equivalent). One row ('see ## Steps') was added to the `heading_of` table test because the table had no line with a heading mid-line in Markdown form (E3 not run without it, so no survivor is claimed).
- M33 (warnings moved into `check()`), run once by hand on the scratch copy with the updated test file: 255/264, FAIL lines in `add_past_ten...`, `add_to_a_93_shaped_card...`, the three step-6 check tests, `a_card_of_93_steps_never_makes_a_write_or_check_refuse` (`check` and `step add`) and `lint_reports_no_task_card_problem_for_a_card_over_ten_steps`.
- Net: 70 distinct mutants (62 + E1-E8); 69 killed by a test (59 in the first pass, W6 and W14 after their new tests, E1-E8 in the second run), 1 equivalent (M27).
- Changed logic lines with no mutant, left out: the `ok:` text (`seven`) and docstrings (text only); `Step` NamedTuple fields (pure data); the `label.strip()` in `set_step` (covered by the tick tests' lower-case labels only); `ORDER` / `touch` calls unchanged from before the change.

## Whole tests/scripts suite, dispatch 2 (once, at the end)
78 files one after another (`uv run python <file>`, 420 s limit each, nothing else running): every file's last line reports all checks passed (no N/M with N != M); `test_task_cards.py`: `264/264 passed` (40 s). Freeze verify: PASS.

## Step 8: eval red then green (orchestrator, 2026-12-01)

Mark: "go for it". Command: `uv run python tests/skills/run_skill_test.py task-list --cases step-tick-by-command,step-tick-note-in-log,step-add-by-command,step-show-current-step --red-green b173e0f` -> RED THEN GREEN, $4.72, 16 sessions (report tests/skills/.results/task-list/20261201-230845-red-green-b173e0f/report.md, not committed).

- Old tree (b173e0f), every case FAIL on both models, for the case's own rows: tick and add, "the card file was edited only through the script (no Write/Edit on it)" and "a shell call ran wiki-tasks.py step 2 ..."; the note case also "a Log bullet reads 'step 2: tests green'"; show, "the reply gives the steps done/total, 1 of 4".
- New tree: 4/4 PASS on sonnet ($0.74) and opus ($1.54); 0 regressions.
- Baselines: the four cases merged into baseline-sonnet.json and baseline-opus.json (18 -> 22 each, additions only; `--save-baseline` was not used because it rewrites the file with only the run's cases).
- Re-install: not in this run (install is task #269, Mark).
