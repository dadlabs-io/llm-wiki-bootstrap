# Morning review — 270-task-card-parts

Every call the run made without you, overnight 2026-12-02, under your instruction ("try your best ... proceed").
Each can be reversed; say which and the run goes back to that step. Details: `requirements.md`, `plan.md`,
`checkpoints.md` in this folder.

## Requirements (what the feature is)

1. **The link** is one field on the part card, `part_of: 269`, set with `add ... --part-of 269` or `set 260 --part-of 269`, cleared with `--part-of ""`. The bigger card keeps no list. *Instead:* a `parts:` list on the bigger card.
2. **One level only:** a part cannot have parts, and a bigger card cannot be a part. *Instead:* any depth.
3. **Bad links are refused as a new rule 8** (not a number, a missing card, the card itself, or a card that is itself a part). `check` lists it, writes adding one are refused. Cost: "seven rules" becomes "eight" across the docs, tests and eval baselines. *Instead:* fold it into rule 4.
4. **NOW line:** `NOW: #269 Deploy … (doing, owner main) - parts 2/11 -> #260 … (doing, owner main) - step 2 of 4: …` (#258's step wording, not "step 2/4"). Current part = first not-done part in ORDER.md; if none is in ORDER.md, no arrow (`parts 2/11` and the bigger card's own step), so a backlogged part is never named as the work (changed after the ponytail review). *Instead:* a second line for the bigger card.
5. **`show` table** gets a `Parts` column: `2/11` on the bigger card, `of #269` on a part. *Instead:* no column.
6. **`show <N>`** prints the card, then its parts list (or "Part of: #269 …"). *Instead:* a `--parts` flag.
7. **`done` on a bigger card with parts still open** behaves exactly as today: no refusal, no warning (the warning was dropped after the ponytail review: you never asked for it and nothing is lost without it). A part counts as done when its status is done or it was removed. *Instead:* a warning line, or refuse.
8. **SessionStart hook unchanged:** if the bigger card sits above its parts in ORDER.md, a new session reads the bigger card, not the current part. The skill says to put the card being worked on top. *Instead:* the hook also names the current part.
9. **Size full, branch `features/270-task-card-parts`** (as #258).

## Plan (how it is built)

10. **Rule 8 kept** (a ponytail reviewer suggested refusing bad links only when typed in the command, which would save the "seven to eight" wording churn but leave a hand-typed bad link unflagged). Kept because of your flag-loudly rule. It is one simple check ("part_of must name another card that is not itself a part").
11. **`--part-of " 3 "`** is trimmed like `--priority`; anything not digits is refused.
12. **The eval tests:** the existing 20 graded rows are left exactly as they are; only the new cases check rule 8. Two cases, not three: the case writer's `fresh` mode allows two, so "add a new card as a part" got no model case (the script tests cover it).
13. **A process slip, no effect on the code:** I saved the ponytail report while red-team round 2 was still in its read-only window, so the read-only guard flagged my own file. Nothing else changed; noted in checkpoints.md.

## Review (decided with you back, 2026-12-02)

14. **A bad link on a bigger card also flags its parts** (review round 1, spec-1). If card 3 has `part_of: 99` (no such card), card 3 is listed by rule 8, and so is every card that names 3 (rule 8 says 3 "is itself a part", since it carries a `part_of` key). Kept as the plan wrote it: the bad card is named loudly, and fixing it clears the rest (your flag-bad-input rule). *Instead:* treat a bigger card whose own link is broken as not a part, so only card 3 is listed.
15. **Left open as nits:** section comments in the test file that name plan steps (changing them would touch every frozen test's hash), and a duplicated front-matter splitter in the eval checker (the case writer's code, saved unchanged).

Excluded: no install (#269), no retrofit of #269 or any card, no reordering, no pane change (agent-builder told after).
