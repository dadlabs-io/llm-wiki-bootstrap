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

## Fix round 1 (review round 1; rulings in checkpoints.md "Review round 1")
- standards-1 (blocking): `tests/skills/task-list/check.py` `_card_rules` gains rule 7 (one regex per section over each card body: a line starting `**Steps**`/`**Log**`, or `#+ Steps|Log`; message `7: <file> has <n> <Steps|Log> sections`); docstring and the four `add("the six rules hold", ...)` rows say seven. Red first: a probe script (scratchpad `rule7_probe.py`, not added to the repo: the eval checker has no self-test or test file) importing check.py and running `_card_rules` on seeded cards: red 4 of 6 cases FAIL (two bold Steps, two Log, bold + `## Steps`, two Markdown Log not flagged), the 2 clean cards ok; green 6/6 ok. Search: `grep six rules|six task rules|seven` over tests/skills: the task-list sites were check.py (docstring + 4 rows, all fixed) and the key `"the six rules hold"` 20 times in each of baseline-sonnet.json and baseline-opus.json (renamed, values unchanged; `grep -rn "six rules hold" tests/skills/task-list` now finds nothing). Left alone: `tests/skills/wrap-up/check.py` (its own six-rule parser, out of scope). The three fixture seeds were run through `_card_rules`: no rule-7 hit. The eval harness has no check-only mode, so the baselines' renamed key is unrun against a model.
  - Witness kept in the run folder: `rule7_probe.py`. Red output (before the code): `FAIL two bold Steps []`, `FAIL two Log []`, `FAIL bold + markdown Steps []`, `FAIL two markdown Log []`, `ok   one each []`, `ok   mid-line mention []`. Green output (after): `ok   two bold Steps ['7: 1-t.md has 2 Steps sections']`, `ok   two Log ['7: 1-t.md has 2 Log sections']`, `ok   bold + markdown Steps ['7: 1-t.md has 2 Steps sections']`, `ok   two markdown Log ['7: 1-t.md has 2 Log sections']`, `ok   one each []`, `ok   mid-line mention []`.
- standards-2: `_steps_span(lines)` in `scripts/_task_cards.py`, used by `Card.steps` and `Card.add_step`. Search: `== "Steps"` in scripts/: only the helper (the other two hits in wiki-tasks.py are the guard message's `kind == "Steps"`, a different thing).
- standards-3: `clip(text, width=80)` in `scripts/_task_cards.py`, used by `_now_step` and, in `scripts/wiki-tasks.py` `new_details`, at two sites: the refusal message's `shown` and the #101 message's `first` (the second site was not in the finding; same rule, so fixed the same way). Search: `\[:77\]`, `<= 80` in scripts/: the only other hit, `wiki-list-add.py:272`, is in a file the change never touched (also `< 80` and a different ellipsis): outside the change, not fixed.
- standards-4: `run_step`'s loop is `dups = c.duplicate_sections()` then `if dups:` raising on `dups[0][0]`. Search: `for .* in .*duplicate_sections` in scripts/: the one other use, `Stack.check`, iterates all of them (a real loop).
- spec-1, spec-2, spec-3: `skills/task-list/SKILL.md` (lines 52-54 the refusal in every form; 64-66 `at most about 8-10 steps`, `step add` and `check` warn) and `skills/task-list/wiki-seed/task-list.md` (line 30: the refusal in every form, `at most about 8-10 steps`, the warning from `step add` and `check`). Search: `8-10 steps`, `warn past`, the old `**Steps**` or `**Log**` line wording over the repo outside .do-code-change: the remaining hits are `SPLIT_ADVICE` (script message text, asserted by frozen tests, a message not Mark's wording) and CHANGELOG.md line 15, the history of the bug (not the rule).
- plan.md rewritten in place for the two rulings (step 8: four cases in three kinds, `_card_rules` seven rules, re-install is #269; the Out of Scope line about the six-rules oracle dropped).
- Design: no mechanism added; two helpers (`_steps_span`, `clip`) replace duplicated expressions.
- Test run: `uv run python tests/scripts/test_task_cards.py` -> `264/264 passed` after the refactors.
