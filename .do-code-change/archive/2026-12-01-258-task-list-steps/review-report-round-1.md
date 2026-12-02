# Review report, round 1: 258-task-list-steps

Fixed point b173e0f (resolves). Change under review: working tree against b173e0f, `.do-code-change/` left out; no untracked files; 14 commits b173e0f..HEAD. About 1,620 changed lines, one part per axis (under the 3,000 cap). Spec source: plan.md and requirements.md in the run folder (plus checkpoints.md and doubt-log.md given to the Spec lens; the install moved to task #269 was not raised). The prescan is clean; the Standards lens skipped what it covers. Both lenses ran in the foreground by flag, came back as launch notices, and were waited for. No lens was raised above the default tier.

## Standards

- [important] `tests/skills/task-list/check.py:153` - C2 - the eval's rule checker still describes and reports six rules, so the new step cases report a green "the six rules hold" for a card set the rules no longer cover.
  Quote: `"""The six rules of the card design; returns the violations (empty when all hold)."""`, with `add("the six rules hold", not _card_rules(...))` at lines 224, 335, 423 and 578; `_card_rules` (lines 163-186) checks rules 1-6 only; the new baselines carry the same row name (`baseline-opus.json` lines 289, 320, 341).
  Fix: add a rule-7 check (two `**Steps**` or two `**Log**` headings) to `_card_rules`, then rename the docstring and the row to "seven".
  Note from the orchestrating review (not a lens finding): plan.md "Out of Scope" names `check.py`'s `_card_rules` and the row name as an independent oracle left on purpose (renaming churns 17 rows per baseline); the finding stands as a documented-intent question for a person.
- [suggestion] `scripts/_task_cards.py`, `Card.steps` and `Card.add_step` - S2 - both locate the Steps section with the same two expressions: `start = next((i for i, ln in enumerate(lines) if heading_of(ln) == "Steps"), None)` and `end = next((i for i in range(start + 1, len(lines)) if heading_of(lines[i])), len(lines))`.
  Fix: one `_steps_span(lines) -> (start, end) | None` helper used by both.
- [suggestion] `scripts/_task_cards.py` `_now_step` and `scripts/wiki-tasks.py` `new_details` - S2 (and G25 for the unnamed 80 and 77) - the same clip rule written twice: `s.text if len(s.text) <= 80 else s.text[:77] + "..."` and `shown if len(shown) <= 80 else shown[:77] + "..."`.
  Fix: one `clip(text, width=80)` helper in `_task_cards.py`, called from both.
- [suggestion] `scripts/wiki-tasks.py` `run_step` - G16 - a `for kind, _ in c.duplicate_sections():` loop that raises on its first item reads as iteration.
  Fix: `dups = c.duplicate_sections()`, then `if dups:` and raise on `dups[0]`.
- [nit] `scripts/_task_cards.py` `Card.set_step` - R1 - mutates `self.body` and returns `tuple[str, bool]` under the name "set".
  Fix: return nothing and read the line from `steps()`, or name the return in the docstring.
- [nit] `tests/scripts/test_task_cards.py` `today()` - repo date convention - `return datetime.date.today().strftime("%Y-%m-%d")`; the repo's date-label helper is `today_label()` in `scripts/_wiki_config.py:57`.
  Fix: import `today_label` and use it for the expected date.

Unverified:
- `skills/task-list/SKILL.md` still says `last_reviewed: 2026-10-12` after a behaviour change; the pasted conventions do not say a change must bump it. Settle by checking the skill-review convention.
- `baseline-sonnet.json` was taken as identical to the opus diff (same blob hash e24df48, which I confirmed from the two diff headers); the lens did not re-read it.
- The R26 check used the diff's own call sites, not a repo-wide Grep; every new function has a caller in the diff (`heading_of`, `label_of`, `next_label`, `Step`, `duplicate_sections`, `steps`, `add_step`, `set_step`, `size_warnings`, `run_step`, `_steps_cell`, `_now_step`, `STEP_LIMIT`, `SPLIT_ADVICE`).

Checks made:
- `git rev-parse b173e0f` resolves; `git ls-files --others --exclude-standard` lists no untracked file outside `.do-code-change/`.
- The two baseline diffs carry the same index hash (`e24df48`) and the same 74 added lines.

Read depth (Standards): every file `in full`, except `baseline-opus.json` `in part` (lines 270-358, the added block) and `baseline-sonnet.json` `not read` (identity with opus per the diff header).

Coverage (the lens's table, rows folded):

| Row | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | new names read in context |
| S2 Duplicated Code | found | the two findings above |
| S3-S12 (Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest) | clear | diff read; no subclasses; rule-7 wording only in the expected files |
| G25 Magic numbers | found | 80 and 77, folded into the S2 clip finding |
| F3 Flag Argument | clear | no boolean mode parameter |
| R1 Answers and mutates | found | `set_step` (nit) |
| N7 Hidden Side Effect | clear | `add_step`, `set_step` names say the write |
| C5 Commented-out Code | clear | diff |
| R26 New code nothing uses | clear | diff call sites (see Unverified) |
| C1 / C2 / C3 / R2 | C2 found; rest clear | `check.py:153`; C1: "task #258" is an issue reference; no TODO |
| N2 / N3 / N5 / N6 / R3 | clear | diff |
| S13 / S14 / G19 / G28 / G29 / R4 / G31 / G34 | clear | `run_step`, `new_details` read in full |
| G16 | found | `run_step` loop |
| S15 Dead Code | clear | `SECTION_MARKS` deleted; found only in `.do-code-change` notes |
| S16 / S17 / G8 / G35 and other Classes rows | clear | diff |
| R7-R11, G4 Error handling | clear | refusals carry context |
| G3 / G33 / G26 / G2 Boundaries | clear | `next_label` with empty, one-label, non-numeric lists read |
| T1 / T3 / T5 / T6 / R12-R15 / T4 | clear | each new branch has a named test; no skips |
| PY1-PY11 | clear | PY9 expected values are literals; PY10 plain functions |
| Markdown and JSON | reviewed on every-diff rules | no pasted section exists |
| Refactoring and scope, Concurrency | n/a | not a refactor; no concurrency |

Well built: the step parser is one recogniser (`heading_of`) reused by the cut, the log, the rule-7 check and the details guard, and the new behaviour has tests that fail without it.

## Spec

- [suggestion] `skills/task-list/SKILL.md:65` - the doc says `add` warns past 10 steps, but only `step add` does.
  Intent: plan.md step 4 "the 11th and each later step prints `warning:`"; requirements Decision 5 (`step add` past 10).
  Implemented: quote "`add` and `check` warn past 10 steps; they never refuse."; the warning prints only in `run_step` (`scripts/wiki-tasks.py:239-240`); a new card from `add` holds no steps.
  Affected: a session reading the skill expects `add` to warn.
  Fix: "`step add` and `check` warn past 10 steps".
- [suggestion] `skills/task-list/SKILL.md:64` and `skills/task-list/wiki-seed/task-list.md:529` - Mark's size words lose "at most".
  Intent: plan.md step 7 "at most about 8-10 steps; more means too much detail or the task should be split into smaller cards".
  Implemented: SKILL.md:64 "about 8-10 steps. More means too much detail, or the task should be split"; task-list.md:529 "about 8-10 steps; a card with more than 10 draws a warning".
  Affected: the size rule "in Mark's words" becomes an approximation, not a ceiling.
  Fix: restore "at most about 8-10 steps" and Mark's wording in both files.
- [suggestion] `skills/task-list/SKILL.md:52-53` - the refusal is described for bold headings only.
  Intent: plan.md step 1 and K1 (Markdown and noted headings count).
  Implemented: quote "`--details` text holding a `**Steps**` or `**Log**` line is refused"; the guard uses `heading_of` (`scripts/_task_cards.py`, `scripts/wiki-tasks.py` `new_details`), which also refuses `**Steps** (note)` and `## Steps`.
  Affected: a session that puts `## Steps` or `**Log** (2026)` in details is refused without the skill saying so.
  Fix: name all forms, for example "a `**Steps**`, `**Log**`, `## Steps` or `## Log` line (noted headings too)".
- [suggestion] `tests/skills/task-list/cases.json` (new entries after line 198) and `tests/skills/task-list/check.py` (`check()` dispatch) - the eval set differs from plan step 8.
  Intent: plan.md step 8 "three cases ... (new kind `card-step`) ... (existing `card-show`, `shown` holds `2/4`-style cells)".
  Implemented: four cases (`step-tick-by-command`, `step-tick-note-in-log`, `step-add-by-command`, `step-show-current-step`), three kinds (`card-step-tick`, `card-step-add`, `card-step-show`), the show case not using `card-show`.
  Affected: the planned eval set and the baselines (four rows where the plan names three; plan step 8 plus K3 name two further rows, so four may be the intended count, which no checkpoint states).
  Fix: record the change by ruling in checkpoints.md, or cut to the planned set.
- [nit] `skills/task-list/SKILL.md:3` (description) and `skills/task-list/wiki-seed/task-list.md:517` - trigger phrases are "tick step A2 on 12", "add a step to 12", "how many steps are done", not the plan's "tick a step", "add a step", "steps done/total". Intent met; wording differs.
  Fix: optional; add the plan's phrases.
- [nit] `scripts/_task_cards.py:242-245` (`add_step`) - a Steps heading, a blank line, then `**Log**` gets the new step with no blank before the Log ("**Steps**\n\n**Log**" becomes "**Steps**\n\n- [ ] 1. New\n**Log**").
  Affected: cosmetic; no plan line requires the blank.
  Fix: insert a blank after the new line when the next line is a heading.
- [nit] `tests/scripts/test_task_cards.py` `a_card_of_93_steps_never_makes_a_write_or_check_refuse` asserts exit codes only, and no added test combines 12+ steps with indented sub-steps.
  Intent: plan.md Invariants "A card over 10 steps ... is untouched by every command except the one named" and step 4 "keeps every other line byte-for-byte".
  Fix: add the byte check and the combined case.
- [nit] `skills/task-list/SKILL.md` (the `show` sentence) says the NOW line "ends with the current step"; with every step ticked it ends "- all N steps ticked" (`_task_cards.py:491`).
  Fix: "ends with the current step, or says all are ticked".

Unverified:
- The test suite passes (the 117/117 claim is the implementer's account in implement-log.md); not run.
- Eval red and green on both models (plan step 8); not run; the baseline rows are the producer's record.
- `step-show-current-step` may already pass on the old tree (a session could read the card body and answer); only the red run settles it.
- `tcm` and `run_lint` resolve at module level in test_task_cards.py (`run_lint` is defined in the `with` block); not run.
- `baseline-sonnet.json` was not read by the lens (same blob as opus).

Coverage:

| Row | Verdict | Search |
|---|---|---|
| Step 1 (recogniser, details guard) | clear | `_task_cards.py`, `wiki-tasks.py` `new_details` read; Grep `heading_of\|SECTION_MARKS` in scripts/ (none left) |
| Step 2 (rule 7, "seven" texts) | clear | `check()`, lint hunk, rule-7 tests |
| Step 3 (tick/untick, unchanged early return) | clear | `set_step`; `run_step` returns before touch and save |
| Step 4 (add, placement, labels) | found (nit) | `add_step`; box-less Log |
| Step 5 (show column, NOW tail) | clear | `render`; Grep `NOW: ` in scripts/ |
| Step 6 (size warning outside check) | clear | Grep `size_warnings`: two hits |
| Step 7 (docs) | found (suggestion x3, nit x2) | SKILL.md, task-list.md |
| Step 8 (eval) | found (suggestion) | cases.json, check.py; not run |
| Invariants (#101 order, save refuses new breaches only, `NOW: #<id> `, lint clean line, one box per tick, phase line never counted) | clear | code and named tests |
| Invariant add changes one line; card over 10 untouched | found (nit) | `add_step`; the 93-step test |
| Exclusions and Out of Scope (no parts, format, migration, remove/rename/move/set, done check, loose-checkbox refusal, unlabelled tick, show `<N>`, log, wrap-up, hook, triage, pane) | clear | diff read; subparser choices add/tick/untick |
| Scope list vs changed files | clear | every changed file is in plan.md Scope |
| Decisions 1-4, 6-10; K1, K2, K7; add-refusal ruling | clear | file:line reads in the lens table |
| Decision 5 | found (suggestion) | SKILL.md:65 |
| Decision 11, K3 | found (suggestion) | cases.json, check.py; `_hand_edits` row present |
| Install moved to #269 | n/a | excluded by the brief |

Read depth (Spec): every file `in full`; `baseline-opus.json` lines 270-358; `baseline-sonnet.json` `not read`.

Well built: one recogniser feeds `_split`, `add_log`, the guard, rule 7 and `steps()`; one step parser feeds show, the warning and add; the warning stays out of `check()`, so no write is refused for size.

## Change risk

No high-risk file; the change-risk lens was not run.

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_task_cards.py` | MEDIUM (business logic, state, shared by every write via `Stack.save`) | 1 | in full | in full | n/a |
| `scripts/wiki-tasks.py` | MEDIUM (new `step` command, details guard) | 1 | in full | in full | n/a |
| `scripts/wiki-lint-mechanical.py` | LOW (one string) | 1 | in full | in full | n/a |
| `skills/task-list/SKILL.md`, `skills/task-list/wiki-seed/task-list.md`, `skills/wiki-lint/SKILL.md`, `skills/wiki-lint/wiki-seed/wiki-lint.md` | LOW (docs) | 1 | in full | in full | n/a |
| `wiki-seed/commands.md`, `wiki-seed/llm-wiki.md`, `wiki-seed/user-guide.md`, `INSTALL-INVENTORY.md`, `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | n/a |
| `tests/scripts/test_task_cards.py` | LOW (tests) | 1 | in full | in full | n/a |
| `tests/skills/task-list/cases.json`, `check.py`, four fixtures | LOW (tests) | 1 | in full | in full | n/a |
| `tests/skills/task-list/baseline-opus.json` | LOW (tests) | 1 | in part (270-358) | in full (270-358) | n/a |
| `tests/skills/task-list/baseline-sonnet.json` | LOW (tests) | 1 | not read (same blob as opus) | not read | n/a |

Triage found no auth, session or token, crypto, payment, external call, data migration or removed validation, so no file is HIGH. Nothing in this change is in the `needs-a-human` bucket.

## Summary

Standards: 6 findings (worst: important, `check.py:153` still checks and names six rules). Spec: 8 findings (worst: suggestion; four suggestion, four nit, mostly documentation drift from the code and plan step 8's eval set differing from the plan). Change risk: not run. The axes touch the same place once: the six-rules wording in the eval's `check.py` (Standards) and the plan's step 8 eval-set shape (Spec). Both axes' findings are worth acting on before the change moves on. Not read in full by either lens: `baseline-sonnet.json` (same blob as opus, hash confirmed by the diff header) and `baseline-opus.json` outside the added block.

needs-a-human: none.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
