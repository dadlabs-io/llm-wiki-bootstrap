# Red-team: plan 258-task-list-steps (round 2, of the revision)

Written by the orchestrator from the red-team's report (fresh architect instance, read-only; readonly-guard check PASS, 840 files, HEAD unchanged). Settled choices were not re-raised. All four findings are plan errors.

## Kill-assumptions (ranked)

1. **Step 7 and `## Scope` cover every file whose text must change.** Missing: `wiki-seed/commands.md:24`, `wiki-seed/llm-wiki.md:36`, `wiki-seed/user-guide.md:33` (they list what `/task-list` does, without the step verbs); `skills/task-list/SKILL.md:3` (description triggers) and the Trigger line and show paragraph of `skills/task-list/wiki-seed/task-list.md`. Fix class: plan error — add them to Scope and step 7 (tick a step, add a step, steps done/total); run `--phase docs --check` over the pack pages too.
2. **Step 7's body paragraph stops the stacking at its source.** `skills/task-list/SKILL.md:47-48` still says "Everything else (the why, the steps, file names, the evidence) goes in `--details`", which is how #84 stacked. Fix class: plan error — step 7 names that sentence and rewrites it so steps go through `step <N> add`, never `--details`; the same check on the usage page.
3. **Byte-identity wording.** (a) Line 91 "a tick changes one box on one line and nothing else" conflicts with `tick --note` adding a Log line. (b) K6's rule (body bytes, front matter by parsed fields, `updated` excepted) was applied in step 3 only, not step 4 or line 91. Fix class: plan error — apply the step-3 rule to line 91 and step 4; the `--note` case compares the body outside the Log, or the body plus exactly one Log line.
4. **The step commands' write path.** Line 31 ("write through touch then save like every other command") conflicts with line 33's early return on an unchanged tick; `run_command`'s tail (`wiki-tasks.py:299-300`) touches and saves every command. Fix class: plan error — line 31 says "except the unchanged return of `set_step`".

Low, folded in: `SECTION_MARKS` (`_task_cards.py:53`) becomes dead once `heading_of` replaces it — delete it in step 1; the hand-mutation list gets "Markdown branch dropped".

## What holds up

- K1-K7 applied correctly (K6 in step 3 only: finding 3). Vault scan, 400 cards: exactly 5 `## Steps` cards; 0 with two Steps or two Log headings under the widened recognizer; only investment-agent #92 and #93 have a line with two or more boxes, both phase lines.
- The size warning never enters `Stack.check()`, `save` or the lint.
- Every task-rule "six" is in Scope; the eval `check.py` row name is a named exception.
- Cited test line numbers match; no existing test asserts the old show header or the "six" text.
- `_hand_edits` exists (`tests/skills/task-list/check.py:380`); the harness tests the repo's scripts, so green before install works.
- `add` with a refused `--details` writes nothing.

## Could not assess

- The unwritten code; whether the skill loads for "tick step" (needs the step-8 eval); agent-builder's pane counts; `framework-docs/wiki-authoring-best-practices.md` beyond a pattern search.
- No standing rule found for: the phase line not counted, `list: done` excluded from the size warning, exit 2 for an unknown label.

VERDICT: KILL-ASSUMPTIONS FOUND
