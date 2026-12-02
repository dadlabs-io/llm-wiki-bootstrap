# Ponytail plan review — 270-task-card-parts (run alongside red-team round 2)

Read-only general-purpose agent applying `C:/github.com/ponytail/skills/ponytail/SKILL.md` and
`skills/ponytail-review/SKILL.md` by hand to plan.md (as revised after round 1), as #255 did. Written by the
orchestrator from the hand-back.

1. plan error — rule 8's oracle inside `_card_rules` changes every existing eval kind (`tests/skills/README.md:21`
   "an existing kind is never changed"; `_card_rules` called at check.py:228, 339, 427, 582). Smallest change: rule 8's
   oracle only in the three new kinds; `_card_rules`, its docstring, the row name and both baselines' 20 rows untouched.
2. plan error — the helpers named three ways (`Stack.part_index()` + free `parts_of(index, n)`/`parts_progress(index,
   n)`; `Stack.parts_progress(n)`; `Stack.part_links/parts_of/parts_progress`). Name each once with its signature.
3. plan error — the warning "after `_apply`", but `done` never calls `_apply` (`wiki-tasks.py:317-323`). Compute it in
   `run_command`'s tail after `stack.save(before)` and `print(changed)`, before `print(where)` (357-359).
4. question for the requester — rule 8 vs refusing in `_apply` only (a hand-typed bad link would then show as no link,
   not listed by `check`); removes the seven-to-eight churn. Against 258's "a hand edit is caught by check".
5. simplification — rule 8 as one branch: "has a `part_of` key but is not an effective part", one message with file
   and value; tests: dangling, self, chain both directions; the ten-form list is the chase-every-form pattern.
6. simplification — strip `--part-of` like `--priority` (`wiki-tasks.py:207`), keep `[0-9]+` fullmatch; one refusal
   test (`#3`).
7. simplification — the index-lifetime test guards a cache the plan rules out; `parts_of` is `index.get(n, [])`, inline it.
8. question for the requester — the NOW backlog fallback points at set-aside work: with no not-done part in ORDER.md,
   print `parts d/t` plus the bigger card's own step tail (same path as all-done). The `done` warning was not asked
   for and loses nothing without it (wrap-up never reads `done`'s output: `skills/wrap-up/SKILL.md`).

What holds up: `part_of` outside FIELDS, popping clears; the shared `fields` group; `type(v) is int`; the index once
per render; rule 8 messages never block an unrelated write; `_card_head` raw title; `now()` and the hook untouched;
step order; old tests updated with the change.

Not applied: ponytail-review's Must/Should/Nice and `Lean: -N lines` (a diff method). Not opened:
test_task_cards.py, cases.json, fixtures, baselines, wiki-lint-mechanical.py.

Verdict: buildable once 1-3 are fixed; 4 and 8 are decisions; 5-7 optional trims.
