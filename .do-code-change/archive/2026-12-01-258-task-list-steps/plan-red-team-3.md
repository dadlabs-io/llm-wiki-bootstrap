# Red-team: plan 258-task-list-steps (round 3)

Written by the orchestrator from the red-team's report (architect, read-only, no sub-reviewer; checked claims against the files itself). Round 2's four plan errors and two low items: applied correctly. Every test line reference holds. Four low plan errors, no choices.

## Kill-assumptions (all low, all plan errors)

1. **Step 7 names usage-page paragraphs that do not exist.** The `--details` sentence is only in `SKILL.md:48`; usage page line 30 is one paragraph holding "Editing a card by hand … ticking a step, adding one" and "A check covers six rules"; show is described at line 16 (no "show paragraph"). Fix: name usage-page lines 14, 16 and 30 (30 gets the hand-edit rewrite and "seven"); drop "the same `--details` sentence".
2. **`INSTALL-INVENTORY.md` row 117 lists the script's subcommands** and needs `step <N> add|tick|untick`, not only "six"→"seven" (read through grep fragments). Fix: step 7 adds `step` to row 117.
3. **No-Log byte-identity wording too narrow.** `add_log` (`_task_cards.py:168`) adds a blank, the heading, a blank and the entry (four lines) on a card with no Log; `step add` under a heading with no blank line inserts a blank too. Fix: "the added lines are the Log entry, plus on a card with no Log a blank line, the heading and a blank line"; the heading-without-blank case as its own stated exception. Also `test_task_cards.py` docstring line 8 ("six rules") goes on the six→seven list.
4. **The two-heading refusal on step commands is stated two ways** (line 31 vs step 3's Failures). Fix: every `step` action refuses (exit 2) on a card with two Steps or two Log headings.

## What holds up

- The Steps column and the NOW prefix; `new_card` writes nothing on a refused `--details`; the size warning stays out of `check()`, `save` and the lint; `check()`'s exit 3 unchanged; the `steps()` section rule agrees with step 5; the new test section's placement and seam (b) import work.

## Could not assess

- No test or script run; the unwritten code; whether old eval rows stay green after the skill text changes (step-8 runs). A `[x]` link text inside a step line judged exotic, not raised.

VERDICT: KILL-ASSUMPTIONS FOUND (four low plan errors; no choices)
