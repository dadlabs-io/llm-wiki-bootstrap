# 2026-12-01 258-task-list-steps — the task list ticks, adds and counts a card's Steps by command, and a Steps or Log heading can no longer be stacked

## TL;DR
Task #258 gives `wiki-tasks.py` three step commands (`step <N> tick`, `untick`, `add`), a Steps column and a current-step tail in `show`, a rule 7 in `check` (two Steps or two Log sections is an error), a refusal of `--details` text that holds a Steps or Log heading (the stacking that left investment-agent #84 with 8 copies), and an over-10-steps warning that never refuses a write. A Steps or Log heading is now recognised by its start, so `**Steps** (note)` and `## Steps` headings count too. Verify passed on every layer except bar-unmoved (floor-guard's `[unfinished-work]` false positive on a quoted `TODO:` in INSTALL-INVENTORY.md row 107, a named FAIL Mark approved), with tests-bite off by the project's setting. It ended as a pull request to main, merged with a merge commit and the step commits kept; nothing is installed yet (task #269 deploys the improver-pass cards together).

## What changed
- A Steps/Log heading is recognised by its start, and `--details` text holding one is refused
- `check` flags two `**Steps**` or two `**Log**` sections (rule 7), and the texts say seven
- `step <N> tick <L> [--note]` and `untick <L>`
- `step <N> add "<title>" [--label L]`
- `show` gives each card's steps and NOW's current step
- `check` lists cards over 10 steps as a warning only
- The skill, usage page, wiki-lint texts, inventory and changelog say what changed
- Eval cases for the skill, red then green on both models

New tags: `task-list` (skills), added to the folder README's table by this change.

## Why: decisions and exclusions
Decisions (requirements.md `## Decisions`, verbatim; the answers Mark gave are in `checkpoints.md`, "Requirements confirmation" and "Plan confirmation": Decision 2 "we will not touch existing ones (unless we decide to when we open) this would just be for new ones", K1 "a", K3 "a", the rest the recommendation):

1. **What is a Steps/Log heading line? (matters most; it decides whether the fix works on the cards in use).**
   Recommendation: a line that STARTS with `**Steps**` or `**Log**` after trimming, so `**Steps** (plan: ...)` counts as a Steps heading. One recognizer used everywhere: where the details end (`_split`), the `--details`/`--append-details` refusal, the duplicate-section check, and the step commands. This also closes the loss hole for the ~25 cards written that way (today `--replace-details` on such a card can replace its Steps). Side effect: for those cards the details now end at the `**Steps** (...)` line, so `--append-details` lands above it, as it does for a bare heading today. A details line that begins with `**Log**` in ordinary prose is refused too (rare; the message names the line).
   Alternative: keep the exact-line match (`**Steps**` alone). Smallest change, but the guard, the duplicate check and `step add` then do nothing for cards headed `**Steps** (note)` (about 25 of 67; #93 and #258 itself), and `step add` would add a second heading to them.

2. **What counts as a step, and what is a phase line? (decides every count: done/total, the size warning, NOW's current step).**
   Recommendation: a step is a line in the Steps section (from the heading to `**Log**` or the end) that holds exactly ONE checkbox, `- [ ]` or `- [x]`, at any indent (so indented sub-bullets like #25's `5.1` count, one each). A line with TWO or more boxes (#93's phase line) is a phase line: not a step, not counted in done/total, the size warning or the current step, and not tickable by the command (hand edit). So #93 counts its 19 single-box lines, never the phase line's four boxes. An unlabelled single-box line (`- [x] Finish`) is a step that counts but cannot be ticked by the command.
   Alternative A: count a phase line as one step, done when its first box is ticked (what the agent-builder pane does), so `show` and the pane always agree. Alternative B: count every box on a phase line as a step. Why not: the phase line is a progress banner, not a task step; counting it would make "first not ticked" name `Plan` before step 1 exists and would inflate the size rule. Cost of my pick: on a card with a phase line, `show` and the pane differ by one (the pane counts it); that is the one place to tell agent-builder.

3. **Label for `step <N> add "<title>"` with no `--label`.**
   Recommendation: continue the card's own scheme. Read each step's label as an optional letter prefix plus a leading number (`3`, `A2`, `S4`; `4b` reads as 4, `5.1` as 5). The new label is the prefix of the last labelled step, with the HIGHEST number on the card plus 1 (`A2` then `A3`; after `5.1` the next is `6`). With no labelled step, the label is `1`. The line is written `- [ ] <label>. <title>` (the format Mark gave, the one the pane reads). An explicit `--label L` is used as given; one already on the card is refused (exit 2).
   Alternative: always the next plain number (step count + 1), which gives `4.` after `A3.` and breaks a letter scheme; or require `--label` whenever the card has any steps (no guessing, more typing).

4. **How is a label read, and what do `tick` / `untick` do on a bad label?**
   Recommendation: a step's label is the first word of its text with a trailing `.`, `:` or `)` removed, accepted only if it contains a digit (`1.` is `1`, `A2.` is `A2`, `5.1 ` is `5.1`, `6.4.12b ` is `6.4.12b`; `Finish` has none). Matching is case-insensitive (`a2` ticks `A2`). An unknown label is exit 2, nothing written, the message listing the labels on the card. A label on two lines is exit 2, nothing written, naming both lines (never guess which). Ticking a step already ticked, or unticking one not ticked, is exit 0, nothing written, saying so (`updated` not touched). `step` on a card with two `**Steps**` headings is exit 2, naming `check`.
   Alternative: unknown label = exit 1 or a warning with exit 0 (a typo then looks like success); an already-ticked step = exit 2 (a retried tick fails). Mark named the unknown-label exit as a point to decide; I recommend exit 2 because every other "no such thing" in this script is exit 2 and the skill says "read the message and fix the call".

5. **`step add` past 10: warn or refuse?**
   Recommendation: warn and still add. A step that makes the count more than 10 is added, exit 0, and the script prints `warning: #<N> now has <k> steps; a task is a small piece with about 8-10 steps: split it into smaller cards` after the usual changed-line. Mark's words were "warns".
   Alternative: refuse (exit 2) past 10 unless `--force`, which enforces the rule but blocks a session in the middle of a real card (investment-agent has cards well past 10, and a session must still be able to add a step there).

6. **How `show` displays steps (the exact column) and the NOW line.**
   Recommendation: a `Steps` column after `Status` in both tables (the order and the backlog): `| # | Task | Owner | Status | Steps | P | Next / waiting on |`, cell `<done>/<total>` (`3/7`), empty for a card with no steps, `7/7` when all are ticked. The NOW line keeps its start and adds the current step after it: `NOW: #258 <title> (doing, owner main) - step 2 of 7: 2. Requirements (clarify) and Mark's answers`, the step's label and title as written (cut at 80 characters with `...`); with every step ticked, `- all 7 steps ticked`; with no steps, the line is exactly as today. "Step 2 of 7" is the step's position among the counted steps (Decision 2).
   Alternative: put `3/7` inside the `Next / waiting on` cell (no new column; that cell is already crowded), or show done/total only on the NOW line. A new column changes the table's shape for everyone who reads `show`; no script parses it (found above), and the eval `card-show` case reads the reply text.

7. **`step add` on a card with no `**Steps**` section.**
   Recommendation: create a bare `**Steps**` heading, a blank line, then the step, placed after the details and above `**Log**` (or at the end of the body when there is no Log), with one blank line before the heading.
   Alternative: refuse and tell the session to add the heading by hand (more friction; the card format makes Steps optional, not forbidden to create).

8. **Where `step add` writes, and the title's limits.**
   Recommendation: the new line goes directly after the last checkbox line (any indent) of the Steps section, as a top-level line (no indent), before the blank line that precedes `**Log**`. If the section has no checkbox line yet, it goes directly under the heading (after one blank line when the heading has none after it). The title is one line: empty or multi-line text is refused (exit 2); no length cap (rough notes; steps in the wild run 200+ characters; Mark's 70/60 limits are for the overview's cells, not the body). Sub-steps (indented) are made by hand.
   Alternative: a `--under <L>` option to nest a sub-step (more to build, not asked); a 120-character cap on step titles (consistent with the overview rule but rejects lines already in the wild).

9. **Log line written by `tick --note`.**
   Recommendation: `- <YYYY-MM-DD>: step <label>: <note>` (for example `- 2026-12-01: step 3: tests green`), through the existing `add_log`, so it sits with the other Log lines; without `--note`, no Log line (the ticked box is the record). `untick` takes no note.
   Alternative: the note alone without "step <label>:" (loses which step); or always log "ticked step 3" even with no note (Log noise on every tick, which Mark did not ask for).

10. **How `check` reports the duplicate-section rule and the over-10 list.**
    Recommendation: the duplicates are a new rule 7 in `Stack.check()` (`rule 7: <file>: 2 **Steps** sections ...`, same for `**Log**`), exit 1, and the success line becomes `ok: the seven task rules hold (N cards checked)`; the texts that say "six rules" change to seven (the script header and docstrings, the lint's line, the skill, the usage page, `wiki-lint`'s skill and usage page). The over-10 list is separate and never an error: after the findings (or after `ok: ...`) it prints `warning: <file>: <k> steps (more than 10): a task is a small piece; split it into smaller cards`, one line per card, for cards with `list: current` or `list: backlog` only (a removed `list: done` card is history and cannot be acted on), counted as in Decision 2; exit 0 when only warnings.
    Alternative A: do not number it: report the duplicates as a separate "body" finding beside the six rules and leave "six" in the docs (less churn, but a success line saying "the six task rules hold" would then not cover what is checked). Alternative B: count `list: done` cards in the warning too (more noise: investment-agent's finished #92 would be listed every run).

11. **What the tests and eval cases cover (the route Mark set: red then green).**
    Recommendation: script tests in a new section of `tests/scripts/test_task_cards.py`: P1's two failing tests first (the stacking `--replace-details` and the two-Steps `check`), then each command and each Decision above (bare and noted headings, a phase line, an unknown label, an add past 10, a card with no Steps, a 20+ step card left untouched by every command). Eval: new cases in `tests/skills/task-list/cases.json` for "tick step 3 of card N" and "add a step to card N" (checking only that nothing is lost and the box or line landed, per #108), run on both models, baselines updated. The paid eval run waits for Mark's go (memory `agreeing-is-not-go`; full suites only on his yes, per the repo CLAUDE.md).
    Alternative: script tests only, eval cases later (skips half of the route Mark named).

Exclusions (requirements.md `## Exclusions`, verbatim):

- No "parts": other cards making up a bigger task, NOW showing two levels, a parent/child field. That is task #270. Nothing here adds a field, a link or a section for it. The size warning's text may say "split into smaller cards"; it does not say how to link them.
- No change to the card format, the YAML fields, ORDER.md, the six existing rules, or the numbering.
- No change to agent-builder's task pane (`mods/task-list-view`). It keeps counting phase lines as one step by their first box; where its numbers differ from `show`'s (Decision 2) is told to agent-builder, not fixed here.
- No migration or rewrite of any existing card: no splitting of cards over 10, no renumbering, no turning `**Steps** (note)` headings into bare ones, no fix to the investment-agent cards.
- No `step remove`, `step rename`, `step move` or `step set`. A wrong step is fixed by hand (allowed).
- No `done` check for unticked steps: `done <N>` still marks a card done whatever its Steps say; `remove` likewise.
- No refusal of checkbox lines (`- [ ]`) inside `--details` text: the guard is for the `**Steps**` / `**Log**` heading lines only (Mark's scope). A details text with loose checkboxes still lands in the details.
- No Steps or size finding in `wiki-lint-mechanical.py`'s report beyond what `Stack.check()` errors already show (duplicates show there, being errors; the over-10 warning does not).
- No change to `wrap-up`, the SessionStart hook, `wiki-triage`, or `show <N>` / `show --details` output (they print the card as it is).
- No way to tick a step with no label (a line like `- [x] Finish`) or a phase line by command: they are ticked by hand.
- No change to the `log` command or the Log's entry format.

Rulings made during the run (`checkpoints.md`): the eval checker gained rule 7 and its row was renamed "the seven rules hold" in the checker and both baselines (a name change, no paid rerun), which reversed the plan's out-of-scope line (review round 1, standards-1); four eval cases of three kinds replaced the plan's three cases of one kind (spec-4, accepted); the install is not part of this run (task #269).

## What the review found
Two review rounds and one fix round; the ledger ended `met` (no open blocking item). 19 findings: `addressed` was fixed in the fix round, `open` is a non-blocking suggestion or nit left unfixed. No finding was `wontfix`, so no fp-check ran.

- standards-1 (important): the eval's rule checker still described and reported six rules, so the new step cases reported a green "the six rules hold" for a card set the rules no longer cover (`tests/skills/task-list/check.py:153`) — addressed (rule 7 added, row renamed "the seven rules hold" in the checker and both baselines)
- standards-2: `Card.steps` and `Card.add_step` locate the Steps section with the same two expressions — addressed (one `_steps_span`)
- standards-3: the same clip rule written twice, with an unnamed 80 and 77 — addressed (one `clip` helper)
- standards-4: a `for` loop in `run_step` that raises on its first item reads as iteration — addressed
- standards-5 (nit): `Card.set_step` mutates `self.body` and returns a tuple under the name "set" — open
- standards-6 (nit): the test file's `today()` is not the repo's `today_label()` — open
- standards-7: the eval checker's rule-7 regex lets `\s` cross a newline, so a bare `#` line then a `Steps` line counts as a heading there but not in the script — open
- standards-8 (nit): two adjacent parentheticals in `task-list.md:30` obscure the sentence — open
- spec-1: `SKILL.md:65` says `add` warns past 10 steps, but only `step add` does — addressed
- spec-2: the docs lose Mark's "at most" in the size rule — addressed
- spec-3: the refusal is described for bold headings only — addressed
- spec-4: the eval set differs from plan step 8 (four cases, three kinds, not three cases, one kind) — open (ruling: accepted, `checkpoints.md`)
- spec-5 (nit): the skill's trigger phrases differ from the plan's wording, intent met — open
- spec-6 (nit): a Steps heading, a blank line, then `**Log**` gets the new step with no blank before the Log — open
- spec-7 (nit): the 93-step test asserts exit codes only and no test combines 12+ steps with indented sub-steps — open
- spec-8 (nit): the `show` sentence says the NOW line "ends with the current step", but with every step ticked it ends "- all N steps ticked" — open
- spec-9 (nit): rule 7's Markdown branch lets `\s` cross a newline (same site as standards-7) — open
- spec-10 (nit): the docs do not say an indented heading line in details is refused too — open
- spec-11 (nit): the docs say `check` warns for any card over 10 but it skips `list: done` cards — open

## What was verified
Run fresh by the architect in verify mode, on `features/258-task-list-steps` at c830040 (plus the one-line noqa fix in 9777be2), fixed point b173e0f; the full text is `verification-result.md`.

tests: PASS - `uv run python tests/scripts/test_task_cards.py` exit 0, last line `264/264 passed`; the whole `tests/scripts` suite, 78 `test_*.py` files run one after another, every file rc=0 and its last line reports every check passed. Not run: the paid eval cases (plan step 8) and the baseline key rename, which the eval harness has no check-only mode for.
diff contains the fix: PASS - `git diff b173e0f --stat -- . ':!.do-code-change'` lists 21 files, 1502 insertions, 75 deletions; every non-run-folder file the plan's steps name is in it and tracked, and each named symbol in `scripts/_task_cards.py` and `scripts/wiki-tasks.py` was found; `SECTION_MARKS` has no hit (deleted as planned).
findings addressed: PASS - `review-ledger.py query --diff-base b173e0f --cap 3`, exit 0, `review-ledger: met - no open blocking item, every verdict current (1 closed, 18 non-blocking), 2 round(s)`.
frozen tests: PASS - `check-freeze.py` exit 0, `frozen-tests layer: PASS — 47 entries checked (+ 556 from earlier changes), all match or unfrozen with a reason (30 retired: deleted on purpose) (285 frozen green, each with its reason)`.
coverage: PASS - every plan step's done criterion maps to an `existing` test in `tests/scripts/test_task_cards.py`, except steps 7 and 8, which the plan marks manual; the guard (`new_details`) and the commands are exercised through the CLI subprocess and `Stack.save`, so no wiring row is `none`.
bar unmoved: FAIL - `floor-guard.py --base b173e0f` exit 1 with two hits. `[silenced-checker]` `# noqa: BLE001` on the new test driver's `except Exception` (`tests/scripts/test_task_cards.py:1181`): real, fixed in 9777be2 (no linter is configured in this repo; the reason kept as a plain comment; 264/264 after). `[unfinished-work]` INSTALL-INVENTORY.md row 107 (`wiki-lint-mechanical.py`): a false positive, the row already quoted `TODO:` at b173e0f and this change only edits "six" to "seven" on that line, which puts the whole line into the diff's added lines. Named exception, approved: Mark, 2026-12-02, "that sounds valid to skip - is that because it looks for TODO and in that file we are explaining TODO?" (answered yes), recorded in `checkpoints.md` ("Verify FAIL, bar unmoved"). The layer stays FAIL; a skill suggestion was filed against `constraint-driven-development`.
in scope: PASS - `scope-guard.py check` exit 0, `scope-guard: PASS - 21 touched file(s), all inside the declared scope`.
tests bite: off - on demand by project setting (Mark, 2026-11-20): `prove_tests_bite.py --check --base b173e0f` exit 4, `VERDICT: OFF`. The hand pass stands beside it: 62 mutants, 59 killed, 3 survived; the re-run killed two of them plus 8 extra mutants, one equivalent (M27, `BOX_RE.sub` without `count=1`), net 70 distinct mutants, 69 killed, 1 equivalent. It ran before fix round 1; the fix round's refactors were not mutated again.

VERDICT: FAIL — bar unmoved (the one named FAIL above, approved by Mark).

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-01-258-task-list-steps/`.

- [budget.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/doubt-log.md)
- [hand-mutation-extra.py.txt](../../../raw/code-changes/2026-12-01-258-task-list-steps/hand-mutation-extra.py.txt)
- [hand-mutation-rerun-result.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/hand-mutation-rerun-result.json)
- [hand-mutation-result.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/hand-mutation-result.json)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-01-258-task-list-steps/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/name-review.md)
- [plan-red-team-2.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/plan-red-team-2.md)
- [plan-red-team-3.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/plan-red-team-3.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/review-report-round-2.md)
- [rule7_probe.py.txt](../../../raw/code-changes/2026-12-01-258-task-list-steps/rule7_probe.py.txt)
- [run.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-01-258-task-list-steps/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-01-258-task-list-steps/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-11-30 255-repo-link-gaps](2026-11-30-255-repo-link-gaps-one-shared-check-refuses-a-link-holding-a-hidden-c.md) — the previous recorded change (not a revision of it; task-card changes #89, #101 and #108 predate the archive and are recorded in the wiki only)
- [Task stack: one card per task and an order file](../decisions/task-stack-one-card-per-task-and-order-file-2026-10-10.md) — the decision whose card format and six rules this change extends to seven
- [A task's details are never overwritten by accident](../components/a-tasks-details-are-never-overwritten-by-accident-2026-10-12.md) — task #101, whose `--details` refusal stays and gets the Steps/Log heading refusal beside it
- [Task cards are rough notes: tests guard loss, not form](../decisions/task-cards-are-rough-notes-tests-guard-loss-not-form-2026-10-12.md) — task #108, the rule that hand edits of a card's Steps stay allowed
