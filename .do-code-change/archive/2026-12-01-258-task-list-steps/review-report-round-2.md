# Review report, round 2 (focused): 258-task-list-steps

Fixed point b173e0f (resolves); round-1 commit 315e8ed. Scope from `review-ledger.py changed`: 7 files (about 110 changed lines, one part per axis). Both lenses ran in the foreground by flag, came back as launch notices, and were waited for; they ran although the diff is small, since no diff is small enough to skip them. No lens was raised above the default tier. Round-1 items left open on purpose (standards-5, -6, spec-4 to -8) were not re-raised. Files the fix did not move (tests/scripts/test_task_cards.py, cases.json, fixtures, other docs) are out of this round and nothing new was raised in them. Spec source: plan.md, requirements.md, checkpoints.md.

## Standards

- [suggestion] `tests/skills/task-list/check.py:157` - S2/G5 (two recognisers disagree on one input) - the rule-7 regex lets `\s` cross a newline, so a body holding a line `#` followed by a line `Steps` counts as a Steps heading in the eval checker but not in the script.
  Quote: `heads = re.findall(rf"^\s*(?:\*\*{kind}\*\*|#+\s+{kind}\b)", body, re.M)`; `heading_of` works per stripped line (`scripts/_task_cards.py:67-75`), so `heading_of("#")` is None.
  Fix: `^[ \t]*(?:\*\*{kind}\*\*|#+[ \t]+{kind}\b)` so the match stays on one line. (The second implementation is deliberate per plan.md; only the disagreement is flagged.)
- [nit] `skills/task-list/wiki-seed/task-list.md:30` - G16 - two adjacent parentheticals obscure the sentence: "a card with more than 10 draws a warning (from `step add` and from `check`) (never a refusal) to cut the detail".
  Fix: "draws a warning, from `step add` and from `check` (never a refusal), to cut the detail".

Unverified:
- `scripts/wiki-list-add.py:272` and `scripts/_entry_checks.py:558` repeat the clip shape with a different ellipsis glyph in other modules; not sibling sites of the named finding, not confirmed as the same rule.
- `tests/skills/wrap-up/check.py:447` still counts the card design as six rules; outside the task-list eval; whether wrap-up should carry rule 7 is its owner's decision.

Checks made:
- `duplicate_sections()` (`scripts/_task_cards.py:205-208`) returns kinds in `("Steps", "Log")` order, so `dups[0][0]` in `run_step` is the first item the old loop raised on.
- Both baseline diffs against 315e8ed are only the key rename `"the six rules hold": true,` to `"the seven rules hold": true,` on the same 20 lines each (-U0 diff read for both).
- Grep for "six rules" outside `.do-code-change/`: only CHANGELOG history lines and `tests/skills/wrap-up/check.py` remain.

Read depth (Standards): `_task_cards.py` in full, `check.py` in full; `wiki-tasks.py`, `SKILL.md`, `task-list.md` and both baselines read at every changed line (hunks), not whole files; baseline-sonnet confirmed by Grep of its 20 lines plus the diff I read.

| Row | Verdict | Search |
|---|---|---|
| S1-S12, G25, F3, R1, N7, C5 | clear | new names `_steps_span`, `clip`, `span`, `dups` read in scope; both helpers pure |
| S2 Duplicated Code | found (regex edge, above); fix's own dedupe clear | Grep `== "Steps"` and `[:77]`, `<= 80` in scripts/: only the helpers and `wiki-tasks.py:98,110` calls remain |
| R26 New code nothing uses | clear | `_steps_span` at `_task_cards.py:214,239`; `clip` at `:502` and `wiki-tasks.py:98,110` |
| Comments C1-C3, R2 | clear | `check.py:156` comment matches its regex; docstring "seven" matches |
| Names N2-N6, R3 | clear | `clip` public concept, `_steps_span` private mechanism |
| Functions, Classes, Error handling R7-R11, G4 | clear | `run_step` raises on the same condition with the same kind |
| Boundaries G3, G33, G26, G2 | clear | `clip` traced at 80, 81 and the `width - 3` cut |
| Tests T1, T3-T6, R12-R15, T4 | clear | production change pinned by `tests/scripts/test_task_cards.py:1026-1028` (77/80 characters) |
| Refactoring R21-R25 | clear | each replaced site traced, same output |
| PY1-PY11 | clear | PY2, PY4-PY6 n/a; no async, no dict shape |
| Markdown, JSON | reviewed on every-diff rules | no pasted section exists |

Well built: `_steps_span` and `clip` are small, pure, and carry the behaviour of the copies they replace; the rule-7 check matches `heading_of` on every input but the bare `#` edge.

## Spec

- [nit] `tests/skills/task-list/check.py:157` - rule 7's Markdown branch lets `\s` cross a newline (same site as the Standards suggestion).
  Intent: plan.md step 8 and the round-1 ruling "a heading read as the script reads it" (checkpoints.md, Review round 1).
  Implemented: `scripts/_task_cards.py:55,75` matches one stripped line, so `heading_of("#")` is None.
  Affected: only the eval grader, on an unusual body.
  Fix: `#+[ \t]+{kind}\b`.
- [nit] `skills/task-list/SKILL.md:53-56` and `skills/task-list/wiki-seed/task-list.md:30` - the docs list the refused heading forms but not that an indented heading line is refused too.
  Intent: plan.md step 1 and K1 (every heading form named).
  Implemented: `scripts/_task_cards.py:70` `s = line.strip()`, so `  ## Steps` in details is refused.
  Affected: a session writing an indented heading in details is refused without the docs saying so.
  Fix: add "(also indented)" to both, or leave the silence.
- [nit] `skills/task-list/wiki-seed/task-list.md:30` and `skills/task-list/SKILL.md:66` - "a card with more than 10 draws a warning (from `step add` and from `check`)".
  Intent: plan.md step 6 ("a `list: done` card of 20 steps is not listed").
  Implemented: `scripts/_task_cards.py:419` limits `check`'s warning to current and backlog cards; `scripts/wiki-tasks.py:238` warns `step add` on any card.
  Affected: a done card over 10 steps gets the `step add` warning but not the `check` one; the docs do not say so.
  Fix: "a current or backlog card", or leave as is (the plan allows the behaviour).

Unverified:
- The baselines' only change is the key rename: confirmed by me from the diffs (see Checks made), not by the lens.
- `run_step` `dups[0][0]` equals the old loop's first item: confirmed by me (see Standards, Checks made), not by the lens.
- The old clip expression at the `#101` site and the steps site (`[:77]`) is known from the run's mutation record (`hand-mutation-result.json:13,293`) and the round-1 diff, not from HEAD.
- `CHANGELOG.md:16`, `INSTALL-INVENTORY.md:47,117` matched a size search but were not read; not moved this round.

Checks made:
- plan.md Scope lists all seven moved files (lines 65-75); the plan's Out of Scope no longer holds the eval checker's six-rules exception (Grep "six" in plan.md: lines 61 and 91 name only other oracles and the script's own six rules).
- The two baseline diffs carry the same index hashes (e24df48 to 40d3318) and the same 20 renamed keys.

Read depth (Spec): all seven files `in full`; plan, requirements, checkpoints in full.

| Claim | Verdict | Search |
|---|---|---|
| C1 warn placement (spec-1) | found (nit) | Grep `10 steps`, `past 10`, `8-10` repo-wide outside .do-code-change; SKILL.md:65-66, task-list.md:30, `wiki-tasks.py:238`, `_task_cards.py:417-419` |
| C2 size wording (spec-2) | clear | `8-10` in scripts/, skills/, tests/; "at most about 8-10 steps" in both docs; `SPLIT_ADVICE` equals plan text |
| C3 heading forms (spec-3) | found (nit, indent) | `heading_of`, `new_details` guard, both docs |
| C4 eval rule 7 and rename | found (nit) | `the seven rules hold` at check.py:228,339,427,582 and 20 rows in each baseline; old key count 0 |
| C5 refactors keep behaviour | clear | Grep `[:77]`, `== "Steps"`; `clip` and `_steps_span` call sites |
| C6 scope and plan consistency | clear | Scope list; Grep "six" in plan.md |

Well built: one recogniser (`heading_of`) and one step parser (`steps()` via `_steps_span`) remain, and the size text is one constant the docs do not copy.

## Change risk

No high-risk file; the change-risk lens was not run.

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_task_cards.py` | MEDIUM (business logic, shared by every write) | 1 | in full | in full | n/a |
| `scripts/wiki-tasks.py` | MEDIUM (step command, details guard) | 1 | changed lines | in full | n/a |
| `skills/task-list/SKILL.md`, `skills/task-list/wiki-seed/task-list.md` | LOW (docs) | 1 | changed lines | in full | n/a |
| `tests/skills/task-list/check.py` | LOW (tests) | 1 | in full | in full | n/a |
| `tests/skills/task-list/baseline-opus.json`, `baseline-sonnet.json` | LOW (tests) | 1 | changed lines (20 each) | in full | n/a |

Not in this round (earlier round reviewed them, the fix did not move them): all other files of the change. No auth, session, crypto, payment, external call, migration or removed validation, so no file is HIGH.

## Summary

Standards: 2 findings (worst: suggestion, the rule-7 regex in `check.py:157` can disagree with `heading_of` on a bare `#` line followed by `Steps`). Spec: 3 findings, all nit (the same regex edge; docs silent on indented heading lines; docs say `check` warns for any card over 10 but it skips done cards). Change risk: not run. The axes agree on one site, `check.py:157`; worth fixing there. The round-1 items addressed by the fix (standards-1 to -4, spec-1 to -3) were each found fixed, with no behaviour change in the refactors and no regression in the sibling sites searched. Every file the lenses read at changed lines only is named in the file table.

needs-a-human: none.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
