# Checkpoints: 313-new-wiki-registers-search

## Change confirmation — 2026-12-30

Mark, in the terminal, one question at a time; each answer verbatim.

Size: small

1. Re-index at setup (requirements decision 1): "add it and skip the reindex probaly makes sense for now? Although doing a quick reindex isnt too too bad." (a: add only)
2. Which wikis (decision 2): "yesI think both kinds. Why would we not wahnt to add the index? If wee do not have a localk graphiocs cared?" (a: both kinds; told him the add needs no graphics card)
3. When the add fails (decision 3, as reworded after the plan review): "A" (one rule: finish, show the reason, give the command; already on the list counts as done)
4. The paid new-wiki sessions (decision 4): "b" (run them before and after; told him about $10-20 for the two runs, a guess from one September run, and that the read-back line needs a new test case). This reverses the recommendation: requirements.md and plan.md are revised, and the plan reviewed again, before any build.
   Step 3's `Trivial stakes: yes` is withdrawn with it (the read-back line is now tested by a session), so it is not asked.
5. The size (decision 5): "a" (small). The six criteria were shown and all hold.

The seven plan-review corrections were told to him as fixed, the "already exists" one by name.
Load-bearing: yes; question 4 reversed the recommendation and added the paid runs and a test case.

## Second plan review — 2026-12-30
On the plan revised for answer 4: five findings, all plan errors, applied by the session; no choice and no dispute, so nothing more to ask Mark. `--red-green` is replaced by the before-run and the after-run, because every session runs the live clone's script. Two new cases, not one (tests/skills/README.md asks for two): to be told to Mark. Expected $12-20 for both runs, told to him on Discord; asked again before any run that would pass $20.
"Step 3's Trivial stakes" in answer 4 is now step 4.

## Docs step — 2026-12-30
docs: notebook commit 476d52a22a291dbbe66e2d60641a5b4607432fb9 (HEAD before: 6215dd41801ad19231b13ea4401cea3eae57cee6); pages 00, 10, 40 and 95 of `wiki/project/architecture/`.
Left for the docs revisit:
- `tests/skills/PENDING.md`, new-wiki row: the two case ids, both runs' stamps, results and cost, and what no case shows. The row's method and 26-session count are the plan's.
- Page 95: 90 script tests and 265 cases count one new test file and two new cases that did not exist when it was written.
- Page 40, known gaps: the Mac/Linux line rests on qmd's source, not on a run.

## New session cases — 2026-12-30
Written by `eval-case-writer` (mode fresh): `index-add-in-project`, `index-add-fails-user-told`. Saved unchanged but for one narrowing the writer offered: it asked whether "the new wiki folder" is the wiki root or its `wiki/` subfolder and said to drop the other; requirements.md settles it (`wiki/`, what the search helper and the lint match), so both checks accept `wiki/` only. The command must carry the folder's full path (the writer's second question; the requirement says "the exact command").
Tried on seven made-up replies and lists before any paid session: each check passes and fails where it should.

## The after-run: size and order — 2026-12-30
The before-run cost $21.27, over the "I'll ask before going over $20" told to Mark. Asked on Discord: a) four cases, ~$9 (recommended), b) all 13 again, ~$21. Mark: "B".
The after-run moves from step 4's build to after the last review round, before verify and the install: a fix from the review would otherwise mean paying for it twice. The docs revisit runs before the review as usual; the run's stamps, results and costs go into `tests/skills/PENDING.md` once it is done.
