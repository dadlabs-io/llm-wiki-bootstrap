# Checkpoints — 270-task-card-parts

Fixed point: 4481c22 (main, clean tree at the run start, 2026-12-02 ~00:30 local).

## Standing instruction from the requester — 2026-12-02

Mark, terminal, verbatim, before going to bed (back late morning):

> yes alothough I amn headed to bed. Id like you to try your best to get as far as you can on 270. Please review break into subtasks. And proceed. Proceed with development after hte planning. Give it a few reviews to try to iron out any issues. You cna use ponytail to help as well. Although you hav eto do it manually (yuo can ask agenmt-builder for help). I will not be here until late morning, but I want you to trty your bnest to get this feature completed. You can test (budgets are eased, I just reset and we have 100% of our quota to use in 1 day).

How the run reads it (recorded so every later checkpoint can cite it):

- Requirements confirmation and Plan confirmation are passed by the run on its own recommendations, each call
  written as `decided by the run under Mark's 2026-12-02 instruction` with its alternative, and every one listed in
  `morning-review.md` for Mark to reverse in the morning.
- "a few reviews": up to three red-team rounds on the plan plus one ponytail review (done by hand: a read-only agent
  applies `C:/github.com/ponytail/skills/ponytail/SKILL.md` and `skills/ponytail-review/SKILL.md` to the final plan,
  folded in like a red-team round, as #255 did); the code review rounds run to the workflow's ceiling.
- "You can test": paid skill cases red then green on both models are approved.
- Not covered, so the run stops for Mark: the Retry-ceiling and Budget checkpoints, any named FAIL at Pre-finish, and
  the merge itself (the Finishing decision leaves the PR open and unmerged). Nothing is installed (task #269).

## Requirements confirmation — 2026-12-02

Not put to Mark (asleep); decided by the run under his 2026-12-02 instruction above, each listed in `morning-review.md`.

- Decisions 1-7: the recommendation, as written in requirements.md (part_of on the part; one level; rule 8; two-level
  NOW line with 258's step tail; a Parts column; `show <N>` lists parts; `done` on a bigger card warns, never refuses).
- The clarifier's three unsettled points, taken as assumed: hook unchanged (a bigger card above its parts makes the
  bigger card NOW; the skill says to put the card being worked on top); fallback current part = lowest-numbered
  not-done part in any list; rule 8 rather than folding into rule 4.
- The `follows from` Facts: shown in morning-review.md; none objected to (no requester present).

Load-bearing (non-binding opinion): moderately — the shared task script every bot's list runs on; a new optional field, the format otherwise unchanged.

Size: full — four criteria fail (schema change: a new field and rule 8; outside users: lint, hook, eval checker, pane; a new refusal on existing commands; open Decisions). Decided by the run (Mark's instruction; #258 was full on the same grounds and he said "full yes").
Branch: features/270-task-card-parts — decided by the run (as #258, which Mark took onto a features branch).

## Plan confirmation, round 1 — 2026-12-02

Red-team round 1 (`plan-red-team.md`): four plan errors (eval check code and rule 8 oracle authored by the
writer; `_card_head` must not use `_cell`; the parts index lifetime; SKILL.md line 19 and check.py:153) go back to
the planner without a question. Choices, decided by the run under Mark's 2026-12-02 instruction (in morning-review.md):
- Install deferral vs the CLAUDE.md refresh procedure: keep the deferral (Mark's own call: #269 deploys the
  improver-pass cards together).
- Step 7 `Trivial stakes: yes`: kept (docs only; the behaviour is proved by step 8's red-then-green).
- `--part-of` value not stripped (unlike `--priority`): kept, digits only, refused loudly.
- A >4300-digit `--part-of` raising ValueError: not handled (Mark's flag-loudly rule; it fails loudly already).
Next: planner revises plan.md in place, red-team round 2.

## Plan confirmation, round 2 + ponytail — 2026-12-02

Read-only guard, round 2: `check` exit 1 naming one file, `plan-ponytail-review.md` [added]. Orchestrator ruling: the
orchestrator wrote that file itself (the ponytail hand-back, saved while round 2 was still running); neither reviewer
wrote anything. Nothing reverted; the run goes on. Lesson: save a parallel reviewer's report only after the window's
`check`. (Mark not present; listed in morning-review.md.)

Red-team round 2 (`plan-red-team-2.md`): one plan error (helper names in two forms). Ponytail (`plan-ponytail-review.md`):
three plan errors, two questions for the requester, three simplifications. Decided by the run under Mark's 2026-12-02
instruction (each in morning-review.md):
- Plan errors applied: one name and signature per helper (RT2 + P2); the eval rule 8 oracle lives only in the three new
  kinds, `_card_rules`, its docstring, the "the seven rules hold" row and both baselines' 20 rows untouched (P1,
  README:21 "an existing kind is never changed"; reverses round 1's rename plan for the eval files only).
- P4 (drop rule 8, refuse only in `_apply`): NOT taken. Rule 8 stays (Decision 3): a hand-typed bad link must be
  listed by `check` (Mark's flag-loudly rule; 258's "a hand edit is caught by check").
- P5 taken: rule 8 is one branch, "has a `part_of` key but is not an effective part", one message with file and value;
  tests: dangling, self, chain both directions, one hand-written non-number.
- P6 taken: `--part-of` is stripped like `--priority`, digits-only fullmatch kept; one refusal test (`#3`).
- P7 taken: `parts_of` inlined (`index.get(n, [])`); the index-lifetime test dropped (no cache exists to go stale).
- P8a taken (revises Decision 4's fallback): with no not-done part in ORDER.md, NOW shows `parts d/t` plus the bigger
  card's own step tail (the all-done path); a backlogged part is never named as current work. requirements.md rewritten.
- P8b taken (reverses Decision 7): no warning on `done`; `done` and `set --status done` on a bigger card behave exactly
  as today. Step 6 goes. requirements.md rewritten. (Mark never asked for it; nothing is lost without it.)
- RT2 implementation note passed on: the linked-stack test helper writes ORDER.md with the real titles.
Next: planner revises plan.md in place, red-team round 3 (the last planned).

## Plan confirmation, final — 2026-12-02

Red-team round 3 (`plan-red-team-3.md`): seven plan errors, all at test-detail level (which card a chain flags, red
witnesses for tests green on the old tree, an argparse exit 2 that passes for the wrong reason, a literal for the
`done` invariant, stale line references, `run_lint --vault`, helpers writing raw YAML), no choices. The planner
applies them without a question (Fix class: plan error). No round 4: three rounds plus the ponytail review is the
"few reviews" Mark asked for, and round 3 found no design or scope error; the review rounds of the code come next.
Decided by the run under Mark's 2026-12-02 instruction: plan confirmed once the planner's revision lands; implement
starts. Trivial stakes: step 6 (docs) yes, as recorded in round 1; every other step no.

Load-bearing (non-binding opinion): moderately — the shared task script; the format is unchanged except an optional field.

## Implement, orchestrator ruling — 2026-12-02 (eval cases)

- The eval-case-writer's `fresh` mode adds two cases per edit, not the plan's three. Ruling: two cases,
  `part-link-by-command` (card-part-link) and `part-show-both-levels` (card-part-show); `part-add-by-flag` dropped
  (`add --part-of` runs the same `_apply` path as `set`, covered by the script tests). plan.md step 7 rewritten to
  match when the cases are saved. The writer was briefed while plan step 1-2's dispatch ran; its answer is saved only
  after that dispatch hands back (no file written meanwhile).

## Verify FAIL, bar unmoved — 2026-12-02

- verification-result.md: VERDICT FAIL, bar unmoved (floor-guard exit 1), one hit; every other layer PASS (tests-bite OFF by the signed on-demand setting; hand pass 42/43 + 1 equivalent).
- [unfinished-work] INSTALL-INVENTORY.md row 107 (`wiki-lint-mechanical.py`): false positive, the same as #258's. The row already quoted `TODO:` at 4481c22 (it documents what the lint flags); this change only edits "seven" to "eight" and adds a #270 note on that line (word diff shown to Mark), and floor-guard matches `TODO` anywhere on a changed line. floor-guard has no approval path for this rule. The fix (compare the line's count before and after) is already with agent-builder (skill suggestion `constraint-driven-development--floor-guard-py-flagged-unfinished-work.md`, sent 2026-12-02).
- Mark, verbatim: "why do you say it was a false alarm?" (answered with the word diff), "This false alarm is going to trigger every time ... shouldn't we then fix it now" (answered: yes it recurs; the fix is agent-builder's, installed copies are not hand-edited), then "oh if it has a fix in the queue thats all good. Okay so sounds like we can skip both". Approved: the bar-unmoved layer stays a named FAIL for row 107, with this approval beside it; no extra ping to agent-builder.

## Finishing decision — 2026-12-02

- Verify: every layer PASS except bar-unmoved, a named FAIL approved by Mark (entry above). Tests-bite OFF by the signed on-demand setting.
- Option: open a PR, left unmerged for Mark's merge (the standing instruction's reading, checkpoints.md top: the merge is Mark's). Step commits kept.
- Record tags: code-change, group skills, `task-list`, `wiki-lint` (rows that exist since #258). Revises an earlier recorded change: yes, #258 (`2026-12-01-258-task-list-steps`, the Steps column and NOW's current step this change extends).
- No install in this run (task #269). Pushing llm-wiki-bootstrap is authorised (Mark, 2026-12-01).
