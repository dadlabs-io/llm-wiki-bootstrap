# Red-team: plan 258-task-list-steps (round 1)

Written by the orchestrator from the red-team's report (fresh architect instance, read-only; readonly-guard check PASS, 840 files, HEAD unchanged). The reviewer was given the plan and requirements as file paths.

## Kill-assumptions (ranked)

1. **One recognizer for Steps/Log headings closes the loss/stacking hole.** Fails if a card heads its list `## Steps`: `heading_of` returns None, `_split` treats the list as details, `set --replace-details` still replaces the Steps, the guard lets `--details "## Steps\n- [ ] x"` through, `step add` appends a second `**Steps**` section with label `1`, rule 7 sees one heading. Five real cards: investment-agent 78, 79, 80; agent-builder 273; llm-wiki-bootstrap 188 (`## Steps`, four boxes, then `**Log**`). Evidence now: grep; `set --replace-details` on a copy of 188. Kill criterion: any `## Steps` card where a plan command drops or duplicates the list. Cheapest test: a copy of 188 under `--tasks-dir`; `step add`, `show`, `set --replace-details`. Fix class: choice — (a) the recognizer also takes `#+ Steps` / `#+ Log`; (b) the step commands refuse (exit 2) on a card with box lines outside a `**Steps**` section.
2. **An already-ticked step returns exit 0 before touch/save, and `tick --note` logs the note.** Fails if `tick A2 --note "..."` runs on an already-ticked A2: the note is dropped, exit 0 (silent loss, against #108). Cheapest test: tick twice, the second with `--note`. Fix class: choice — (a) log the note anyway; (b) exit 2 when `--note` is given on an unchanged step; (c) exit 0 with a message. Reviewer's lean: (b).
3. **Decision-needed eval rows: (a) no Write/Edit on the card, (b) the note in the Log.** Fails if the skill still allows hand-ticking: a session that hand-edits, as the skill permits, fails row (a); the #108 decision says a hand edit is fine and tests fail only on loss. Fix class: choice — (a) the plan's rows, with the skill saying use `step` first (hand edits still allowed, not preferred); (b) #108-style rows only (only `show` can go red).
4. **Step 2 Expected: "a write that would add a second heading is refused (exit 2, rule 7 named)" as a CLI test.** Fails because no command can add a second heading (the guard, `step add` and `add_log` all prevent it). Fix class: plan error — move it to seam (b): import `Stack`, add a second `**Log**` to a body, `save(before)` raises `UserError` naming rule 7.
5. **`steps()` reads from the first Steps heading to the next Log heading; step 5 says a two-Steps card counts the first section.** The two disagree when two Steps headings have no Log between them. Fix class: plan error — one rule: the section ends at the next Steps or Log heading after the first.
6. **Step 3 invariant "the rest of the body and every other field byte-identical" on hand-written scratch cards.** Fails because `Card.text()` rewrites the front matter in FIELDS order, so seeded cards differ byte-wise after any save. Fix class: plan error — compare the body byte-for-byte and the front matter as parsed fields (`updated` excepted), or create the scratch cards through the script.
7. **(minor) add_step inserts after the last box line, top-level.** Fails if a step has indented non-box continuation lines: the new line lands between the step and its continuation. The pane also counts loose boxes before Steps and indented lines, beyond the phase-line difference the plan names. Fix class: choice, low — insert after the last box line's indented continuation lines, or accept.

## What holds up

- The two-or-more-boxes phase-line rule matches exactly the phase lines on disk; every label scheme in use parses; `next_label` cannot repeat a label.
- No card in any notebook has two `**Log**` lines or more than two combined Steps/Log starts: rule 7 breaks nothing today.
- The size warning stays out of `check()`'s errors (lint 988-990 prints errors only): it cannot refuse a write or trip the lint.
- "six" → "seven" appears only in plan-listed files plus the named out-of-scope eval `check.py`s; `test_not_checked.py:113` asserts only "1 cards checked".
- SessionStart hook (`Stack.now()` only), `wiki-triage.py` (`add` only), the NOW prefix, old `show` assertions, the #101 refusal and the log format are untouched.
- #108 (no form rules on Steps lines), warning-only size rule, paid runs on Mark's go: kept.

## Could not assess

- No test run.
- Whether `test_task_cards.py` is under the test freeze (`test-freeze.json` has no entry for it).
- The 25-of-67 noted-heading figure (grep shows at least 22).
- `.claude/do-code-change.json`'s hand-mutation scope not read by the reviewer.
- `check.py` 480-530 against the reviewer's line numbers (claim 3 conflict unsettled at line level).
- No standing rule found for: Decision 4's exit 2, Decision 8's placement, Decision 7's heading creation, `STEP_LIMIT = 10`'s edge, the 80-character NOW cut.

VERDICT: KILL-ASSUMPTIONS FOUND
