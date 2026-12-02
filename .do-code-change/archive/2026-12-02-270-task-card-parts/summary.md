# 2026-12-02 270-task-card-parts — a task card can be a part of a bigger card, and NOW shows both levels

## TL;DR
Task #270 lets a card name its bigger card with one field, `part_of: <N>`, set by `wiki-tasks.py add/set --part-of N` (digits only; `""` clears), and adds rule 8 (a part's bigger card exists, is not the card itself and is not itself a part), a `Parts` column in `show`, a two-level NOW line (`NOW: #1 … - parts 1/3 -> #3 … - step 3 of 4: …`) and `show <N>` listing a bigger card's parts or a part's bigger card; no existing card is changed. It was built overnight under Mark's "try your best" instruction, every call the run made without him listed in `morning-review.md`. Verify passed on every layer except bar-unmoved (floor-guard's `[unfinished-work]` false positive on the quoted `TODO:` in INSTALL-INVENTORY.md row 107, the same as #258's, a named FAIL Mark approved), with tests-bite off by the project's setting. It ended as a pull request to main, left open for Mark's merge; nothing is installed (task #269).

## What changed
- `add` and `set` take `--part-of N`: a card is linked, re-linked or unlinked, and a bad form is refused
- A bad link is refused by every write and listed by `check` and the lint; the texts say eight
- `show` has a `Parts` column in both tables
- The NOW line shows the bigger card with parts done/total, then the current part with its step
- `show <N>` lists a bigger card's parts or a part's bigger card
- The skill, the usage pages, the lint texts, the inventory and the changelog say what changed
- Eval cases for the skill, red then green on both models; the three new cases join both baselines (amended at implement: two cases, `part-link-by-command` and `part-show-both-levels`)

New tags: none (`task-list` and `wiki-lint` exist since #258).

## Why: decisions and exclusions
Decisions (requirements.md `## Decisions`, verbatim; all decided by the run under Mark's 2026-12-02 instruction and listed for him in `morning-review.md`, items 1-15 with the plan and review calls; on his return he approved the verify exception and raised no objection to the list):

All decided by the run under Mark's 2026-12-02 instruction; each is written to be reversed in the morning. Ordered by how much each changes what is built.

1. **The link: one field on the part card, `part_of: <bigger card's number>`, set by `--part-of N` on `add` and `set`.** (matters most)
   Recommendation: as the Facts say (the part names its bigger card; no list on the bigger card; written only when set). The field name is `part_of`, the flag `--part-of`, matching Mark's example.
   Alternative: a `parts: [..]` list on the bigger card (the bigger card then must be edited for each part; two cards change per link, so a hand edit can leave them disagreeing), or both fields (two lists to keep in sync).

2. **One level only.** A card that is a part cannot itself have parts, and a bigger card cannot be a part. `add`/`set` that would make a chain are refused, exit 2.
   Recommendation: two levels, as Mark wrote ("two levels, each small"). A chain would also make "the bigger card" and the NOW line ambiguous.
   Alternative: any depth (NOW would show a chain `#A ... -> #B ... -> #C`; more to build and read, not asked).

3. **The refusals are a new rule 8 in `Stack.check()`, named `rule 8`.** `part_of` on a card must be a card number, name an existing card, not name the card itself, and name a card that is not itself a part. `check` exit 1 lists it; `save` refuses a write that adds one (exit 2, the rule named); the lint shows it.
   Recommendation: rule 8, reported as `rule 8: <file>: part_of ...`. Mark's flag-loudly rule wants the bad reference refused, and a link between two cards is not what rule 4 (required fields, fixed words) says. Cost, stated plainly: "seven" becomes "eight" in about 20 places: `wiki-tasks.py` (:38, :291), `_task_cards.py` (:22, :360, :436), `wiki-lint-mechanical.py:988`, the skill `SKILL.md:26` and `wiki-lint`'s `SKILL.md:41` and usage page, `task-list.md:30`, INSTALL-INVENTORY rows, the four test assertions in `test_task_cards.py`, and the eval checker's `_card_rules` and "the seven rules hold" row in both baselines (a name change, no paid rerun, as in 258).
   Alternative: fold the check into rule 4 (no renumbering, no text churn, same refusal; but rule 4's words then no longer describe it), or a separate never-refusing warning list (a bad link would then only be noticed, not stopped).

4. **The NOW line shows both levels.**
   Recommendation: `NOW: #269 <title> (<status>, owner <owner>) - parts 2/11 -> #260 <part title> (<status>, owner <owner>)` followed by the part's own step tail from 258 unchanged (` - step 2 of 4: <text>`, or ` - all 4 steps ticked`, or nothing with no steps). Mark's `step 2/4` is the illustration; the 258 wording stays so one wording is used everywhere. Rules:
   - NOW card is a bigger card (some card names it): the current part is the first not-done part in ORDER.md order; if none of its not-done parts is in ORDER.md, there is no current part: the line shows `parts d/t` and the bigger card's own step tail, as when all parts are done (revised 2026-12-02 after the ponytail review: a backlogged part is set-aside work and is never named as NOW's work).
   - NOW card is itself a part: the line opens with its bigger card (found by number, whatever that card's list or status) and the NOW card is the current part. By the definition of `now()` it is the first not-done part in ORDER.md order, so both cases give the same shape.
   - All parts done (`parts 11/11`): no arrow; the bigger card's own step tail follows.
   - The current part has no steps: no step tail.
   - A card with no link either way: the line is exactly as today.
   Alternative: keep NOW as is and put the bigger card in a second line (`Part of #269 (2/11)`), which leaves the existing line and its tests alone but is not Mark's one-line example.
   Not settled from the code (for Mark): when NOW is a bigger card placed above its parts in ORDER.md, `now()` and so the SessionStart hook name the bigger card, and the session is told to read that card, not the current part. The skill already says a card being worked goes to the top (`order <N> --top`), which makes the part NOW; this change leaves the hook alone and says so in the skill. Alternative: make the hook also list the current part's card (a hook change, a new reader of the link).

5. **How `show` lists parts.**
   Recommendation: a `Parts` column after `Steps` in both tables: `2/11` on a bigger card's row, `of #269` on a part's row, empty otherwise. ORDER.md is not regrouped. The header changes to `| # | Task | Owner | Status | Steps | Parts | P | Next / waiting on |` and the test asserting the old header (`test_task_cards.py:1005`, with whatever frozen-test reason it needs) is updated with the change.
   Alternative: no new column; parts shown only by `show <N>` and the NOW line (smaller diff, the overview then hides the link).

6. **`show <N>` prints the card, then its parts.**
   Recommendation: the card file as today, then a blank line and, for a bigger card, `Parts 2/11:` and one line per part `- #260 <title> (<status>)` in ORDER.md order, then the rest by number; for a part, `Part of: #269 <title> (<status>)`. A card with no link prints exactly as today. This is output only; nothing is written to the card.
   Alternative: leave `show <N>` verbatim and add `show <N> --parts`; or no listing in `show <N>` at all (Mark: "how show lists them" is then answered by the table only).

7. **What marking a bigger card done does with parts left open, and what counts as a part's done.**
   Decided (revised 2026-12-02 after the ponytail review, was a warning): `done <P>` and `set <P> --status done` behave exactly as today: no refusal and no warning. The requester never asked for a warning, nothing is lost without it (the parts stay, and NOW moves to them), and `wrap-up` never reads `done`'s output. Parts done/total counts every card naming the bigger card in any list; done is status done or list done (Facts).
   Alternatives: a `warning:` line after the changed line (the first recommendation), or refuse `done` until the parts are done (a user's word "it is done" is then argued with by the script).

Exclusions (requirements.md `## Exclusions`, verbatim):

- No install, and no refresh of the global tooling: task #269 deploys the improver-pass cards together. The usage docs and skill are edited in this repo only.
- No retrofitting: #269, #258-#268 and every existing card are not given a `part_of` or changed in any way. No migration.
- No automatic reordering of ORDER.md when a link is made, changed or cleared; where a bigger card sits among its parts is the user's call by `order`.
- No nesting beyond two levels (Decision 2): no "parts of parts", no grand-parent shown.
- No change to the SessionStart hook: it still reads ORDER.md and the single `Stack.now()` card. When NOW is a bigger card above its parts, the session reads the bigger card, not the current part's (flagged for Mark, Decision 4).
- No change to agent-builder's task pane (`mods/task-list-view`); it ignores `part_of`. Telling agent-builder about the field is a handoff after the PR, not code here.
- No new command (`part add`, `parts tick`, ...), and no command that makes a bigger card's `done` depend on its parts: `done` never refuses (Decision 7).
- No size warning for a bigger card's number of parts, and nothing in `size_warnings()` about parts.
- No change to `wrap-up`, `wiki-triage`, `log`, the `step` commands, the 70/60 title and next limits, the numbering, ORDER.md's format, or `show --waiting`'s columns.
- No change to `show --details` and `show --tag` beyond the new column.
- No change to the existing six rules' checks (rule 7 and the others behave as before).

Rulings made during the run (`checkpoints.md`, `morning-review.md`): rule 8 kept over a ponytail suggestion to refuse bad links only on the command line; the eval checker's existing rows and rule count left untouched (rule 8 is judged by the new kinds only); two eval cases, not three (the writer's `fresh` mode allows two; "add a new card as a part" has no model case); a bad link on a bigger card also flags its parts (review spec-1, kept as planned); the install is not part of this run (task #269).

## What the review found
Two review rounds and one fix round; the ledger ended `met` (no open blocking item). 7 findings, none critical or important: `addressed` was fixed in the fix round, `open` is a non-blocking suggestion or nit left unfixed with its reason in `morning-review.md`. No finding was `wontfix`, so no fp-check ran. Round 2 (focused on the fix) found nothing.

- standards-1 (suggestion): the four-branch NOW decision inline in `render`, `parent_of(now, cards)` called twice — addressed (`_now_line`, one call)
- standards-2 (nit): section comments in the test file name plan steps and the mutation run — open (editing them would touch every frozen test's hash)
- standards-3 (nit): the `_card_head` docstring records change history — addressed
- standards-4 (nit): the eval checker's `_front_lines` repeats `_card_fields`' splitter — open (eval-case-writer's code, saved unchanged)
- spec-1 (suggestion): a dangling or blank link on a bigger card makes its valid parts fail rule 8 too — open (kept as planned: the bad card is named, fixing it clears the rest; morning-review item 14)
- spec-2 (nit): the CHANGELOG said a card is linked "only by `--part-of`", but a valid hand-typed link is read too — addressed
- spec-3 (nit): the part-show eval row "names the bigger card (#1)" cannot tell the old tree from the new — open in `check.py` (the writer's code); the PENDING.md row now says the parts-count row carries the case's red

## What was verified
Run fresh by the architect in verify mode, on `features/270-task-card-parts` at 9728922, fixed point 4481c22; the full text, with the coverage table, is `verification-result.md`.

tests: PASS — `uv run python tests/scripts/test_task_cards.py` run fresh: `346/346 passed`, no `FAIL` line. Whole `tests/scripts` suite, once, each of the 78 `test_*.py` files run alone (a runner script in the session scratchpad ran `uv run python tests/scripts/<file>` one after another, nothing else running): every file exit 0, no `FAIL` line, no traceback. No failure, so no comparison against 4481c22 was needed. The paid eval was not re-run; its report is read under the step 7 row below.

diff-contains-fix: PASS — `git diff 4481c22 --stat -- . :!.do-code-change` lists every file the plan's `## Scope` names as a change; 25 files, 1234 insertions, 55 deletions; `git status --short` prints nothing (nothing untracked, nothing uncommitted). Invariant "the hook is not edited": `git diff 4481c22 --stat -- scripts/wiki-session-start.py` printed nothing (empty diff).

findings-addressed: PASS — `review-ledger.py query --diff-base 4481c22 --cap 3`: `review-ledger: met - no open blocking item, every verdict current (0 closed, 7 non-blocking), 2 round(s)` / `review-ledger: exit 0 - met`. All seven items are `suggestion` or `nit`; there is no open `critical` or `important` finding.

frozen tests: PASS — `frozen-tests layer: PASS — 57 entries checked (+ 603 from earlier changes), all match or unfrozen with a reason (30 retired: deleted on purpose) (295 frozen green, each with its reason)` / `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason`.

coverage: PASS — every plan done criterion maps to an `existing` test confirmed by reading it in `tests/scripts/test_task_cards.py` (lines 1184-1912), none `proposed`, none `none`. Step 6 and step 7 are `manual:` in `## Testing Decisions` (below). A policy shadow check: `parent_of`'s direct test (row 2.i) is separate from each wiring, which has its own row (check/CLI, save, render, show N, lint).

Step 7 (manual, evidence): `tests/skills/.results/task-list/20261202-104707-red-green-4481c22/report.md` read, not re-run: both new cases red on the old copy and green on the new, on sonnet and opus ("red then green: proves the change", old failures `a shell call ran wiki-tasks.py set 6 --part-of 1`, `task 6: part_of is written as the integer 1 (digits only, unquoted)`, `the reply gives the parts done/total, 1 of 3`); 0 regressions, 0 newly passing against the baseline; $3.34.

bar-unmoved: FAIL — `floor-guard.py --base 4481c22`: `floor-guard: 1 floor violation(s): [unfinished-work] INSTALL-INVENTORY.md: | `wiki-lint-mechanical.py` | Deterministic lint: broken links, orphans, frontmatter loadability, body checks (warn-only ...` / `floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception`. Suspected tool false positive, named as a finding and not the verdict: the flagged row (INSTALL-INVENTORY.md line 107) is an existing description of the stale-pending lint that already contained "`not yet built` / `TODO:` in tier `self`" at 4481c22; this change edited the same row (the "seven task rules" clause became "eight", plus the #270 note), so the guard reads the row's `TODO:` token as an added line. Named exception, approved after verify: Mark, 2026-12-02, "oh if it has a fix in the queue thats all good. Okay so sounds like we can skip both" (recorded in `checkpoints.md`, "Verify FAIL, bar unmoved"); the fix to floor-guard is with agent-builder.

in-scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/270-task-card-parts`: `scope-guard: PASS - 25 touched file(s), all inside the declared scope (...)`, no `[no-match]` warning, last line `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`.

tests-bite: off — on demand by project setting (Mark, 2026-11-20), `prove_tests_bite.py --check --base 4481c22` exit 4: `VERDICT: OFF`. The hand mutation pass was run (43 mutants; `hand-mutation-result.json`, `implement-log.md`): 42 killed, 1 survivor (P2, `v == c.id` dropped from `parent_of`, explained as equivalent).

VERDICT: FAIL — bar-unmoved (the one named FAIL above, approved by Mark).

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-02-270-task-card-parts/`.

- [budget.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/doubt-log.md)
- [eval-offline-proof.py.txt](../../../raw/code-changes/2026-12-02-270-task-card-parts/eval-offline-proof.py.txt)
- [hand-mutation-rerun.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/hand-mutation-rerun.json)
- [hand-mutation-result.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/hand-mutation-result.json)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-02-270-task-card-parts/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/implement-log.md)
- [morning-review.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/morning-review.md)
- [name-review.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/name-review.md)
- [plan-ponytail-review.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/plan-ponytail-review.md)
- [plan-red-team-2.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/plan-red-team-2.md)
- [plan-red-team-3.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/plan-red-team-3.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/review-report-round-2.md)
- [scope-baseline.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-02-270-task-card-parts/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-02-270-task-card-parts/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- revises: [2026-12-01 258-task-list-steps](2026-12-01-258-task-list-steps-the-task-list-ticks-adds-and-counts-a-card-s-step.md) — the previous recorded change; its Steps column and NOW step tail are extended here, its exclusion "No 'parts' … That is task #270" is the work this change does, and its rule count goes from seven to eight
- [Tasks are small pieces: steps inside a card, parts are cards](../decisions/tasks-are-small-pieces-steps-inside-a-card-parts-are-cards-2026-12-01.md) — Mark's decision this change implements (parts are other cards; 10 steps a guideline; existing cards not migrated)
- [Task stack: one card per task and an order file](../decisions/task-stack-one-card-per-task-and-order-file-2026-10-10.md) — the card format and rules this change extends with `part_of` and rule 8
- [Task cards are rough notes: tests guard loss, not form](../decisions/task-cards-are-rough-notes-tests-guard-loss-not-form-2026-10-12.md) — why a hand-typed link stays allowed and is only checked
