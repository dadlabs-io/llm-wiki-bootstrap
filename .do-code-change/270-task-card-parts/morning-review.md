# Morning review — 270-task-card-parts

Every call the run made without you, overnight 2026-12-02, under your instruction ("try your best ... proceed").
Each can be reversed; say which and the run goes back to that step. Details: `requirements.md`, `plan.md`,
`checkpoints.md` in this folder.

## Requirements (what the feature is)

1. **The link** is one field on the part card, `part_of: 269`, set with `add ... --part-of 269` or `set 260 --part-of 269`, cleared with `--part-of ""`. The bigger card keeps no list. *Instead:* a `parts:` list on the bigger card.
2. **One level only:** a part cannot have parts, and a bigger card cannot be a part. *Instead:* any depth.
3. **Bad links are refused as a new rule 8** (not a number, a missing card, the card itself, or a card that is itself a part). `check` lists it, writes adding one are refused. Cost: "seven rules" becomes "eight" across the docs, tests and eval baselines. *Instead:* fold it into rule 4.
4. **NOW line:** `NOW: #269 Deploy … (doing, owner main) - parts 2/11 -> #260 … (doing, owner main) - step 2 of 4: …` (#258's step wording, not "step 2/4"). Current part = first not-done part in ORDER.md, else the lowest-numbered not-done part. *Instead:* a second line for the bigger card.
5. **`show` table** gets a `Parts` column: `2/11` on the bigger card, `of #269` on a part. *Instead:* no column.
6. **`show <N>`** prints the card, then its parts list (or "Part of: #269 …"). *Instead:* a `--parts` flag.
7. **`done` on a bigger card with parts still open** succeeds with a warning; never refused. A part counts as done when its status is done or it was removed. *Instead:* refuse.
8. **SessionStart hook unchanged:** if the bigger card sits above its parts in ORDER.md, a new session reads the bigger card, not the current part. The skill says to put the card being worked on top. *Instead:* the hook also names the current part.
9. **Size full, branch `features/270-task-card-parts`** (as #258).

Excluded: no install (#269), no retrofit of #269 or any card, no reordering, no pane change (agent-builder told after).
