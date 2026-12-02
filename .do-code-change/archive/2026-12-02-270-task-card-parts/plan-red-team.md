## Red-team: add `part_of` links between task cards (rule 8, a Parts column, a two-level NOW line, `show <N>` parts, a done warning), per plan 270-task-card-parts

(Round 1. Written by the orchestrator from the architect's hand-back, unchanged in substance; readonly-guard check exit 0 before this file was written.)

The reviewer (`red-team-reviewer`, one tier down) came back as a launch notice; the architect waited for its completion and took its report from there, checked each attack against the plan and the code. Nothing was written and no file was changed.

### Kill-assumptions (ranked)

- **Claim:** Step 8 and Testing Decisions: "`check.py` gains these three kinds ... `_card_rules` gains its own independent rule 8 ... the row `the seven rules hold` is renamed ... at its four sites". Only "the cases are written by `eval-case-writer`, never the editing session."
  **Fails if:** the editing session writes the new check kinds and the rule 8 oracle itself. `tests/skills/README.md` line 17: "The session that changes a skill never writes or edits the cases that grade its change"; line 21: a new kind's check "comes back" from the writer, saved unchanged, "an existing kind is never changed". `_card_rules` is shared by the existing kinds (`tests/skills/task-list/check.py:152`, rows at 228, 339, 427, 582). The plan names no author for the check code or the oracle.
  **Evidence to get now:** `tests/skills/README.md` lines 17-23; plan.md line 171.
  **Kill criterion:** the check code and the rule 8 oracle are written by the implementing session.
  **Cheapest test:** put the three check branches and the rule 8 text into the `eval-case-writer` brief, save what comes back unchanged; the mechanical row rename stays with the session, as 258 did.
  **Fix class:** plan error.

- **Claim:** NOW, "no effective link either way: exactly the line today"; Helpers says `_card_head` reuses "`tc._cell`, `_now_step`, `_steps_cell`".
  **Fails if:** `_card_head` goes through `_cell`. Today's NOW line prints the title raw (`_task_cards.py:515`); `_cell` collapses whitespace and escapes `|` (`:480-481`). The NOW tests all use "Card 1", so none could catch it.
  **Kill criterion:** `_card_head` calls `_cell`.
  **Cheapest test:** one NOW check, unlinked card, title with `|` and doubled spaces, byte-equal to the old line.
  **Fix class:** plan error.

- **Claim:** Step 7 lists every SKILL.md edit; "Trivial stakes: yes — documentation only".
  **Fails if:** `skills/task-list/SKILL.md:19` ("NOW is the first card in ORDER.md whose status is not done") is left: when that card is a part, the line now opens with its bigger card's id. Not in step 7's list. The `Trivial stakes: yes` label sits oddly with README line 3; step 8 carries the proof.
  **Kill criterion:** after step 7, line 19 still describes only the single-card NOW.
  **Cheapest test:** grep SKILL.md and the usage page for "NOW is" at step 7.
  **Fix class:** plan error (line 19); the label is a choice.

- **Claim:** "the index behind it ... built **once per command**".
  **Fails if:** the index is a cached attribute on `Stack`, which has no notion of a command: a seam (b) test that sets `part_of` then calls `parts_of`/`parts_progress` reads a stale index; step 6's warning computes `parts_progress` after `_apply` changed the card in the same `Stack`.
  **Kill criterion:** a seam (b) check that mutates a card then reads parts shows a stale result.
  **Cheapest test:** state the lifetime (built by `render` and the warning and passed in, or invalidated by `touch`); one seam (b) check linking a card after the index exists.
  **Fix class:** plan error.

- **Claim:** "the row `the seven rules hold` is renamed ... at its four sites".
  **Fails if:** the docstring `tests/skills/task-list/check.py:153` ("The seven rules of the card design") is left behind.
  **Fix class:** plan error (name the docstring).

- **Claim:** nothing is installed; the toolset follows #269's re-install.
  **Fails if:** the repo CLAUDE.md refresh procedure applies ("After any change ... one refresh: `.\install-wiki.ps1 -RefreshOnly`").
  **Evidence:** requirements.md Exclusions record the skip as Mark's call (#269 deploys the improver-pass cards together).
  **Fix class:** choice.

### What holds up

- Rule 8's messages hold only the card's own file name and value; `save` writes by `c.path`, never renames (`_task_cards.py:435-444`); only `add`/`set` touch `part_of`, so no unrelated write flips a rule 8 message.
- A chain is caught from both sides by the last branch; direction ii reported on the other card's file, accepted.
- `part_of` outside `FIELDS` behaves as claimed (`Card.text`, `_task_cards.py:186-197`): lands after `links`; popping leaves no line; `--part-of` joins the shared `fields` group (`wiki-tasks.py:369-373, 398, 411`).
- The six frozen tests named exist in `.do-code-change/test-freeze.json`; the "seven" sites and column-index uses in `test_task_cards.py` match (593-616, 997-1049, 1065-1123); `cells()` used only at 1009 and 1048; `NOW: #20 ` and `| 5 | ` prefixes unaffected; `run_lint` reuse works.
- The lint reads `Stack.check()` (`wiki-lint-mechanical.py:527-528`); only line 988's wording changes.
- Step order holds; the header test change lands in step 3 with the column.
- Mutation pass after step 6 matches `.claude/do-code-change.json`.
- `--red-green` exports the old scripts and skill while `check.py` and the seeds come from the working tree.
- Paid red-then-green runs approved in `checkpoints.md`.

### Could not assess

Skip/drop/default rules against the standing rules (repo CLAUDE.md, `.claude/do-code-change.json`, `tests/skills/README.md`):
- no standing rule found: `part_of` written only when set (Mark's "existing cards are not migrated").
- no standing rule found: `--part-of ""` clears (`--priority ""` precedent).
- no standing rule found: the value is not stripped (the `--priority` precedent strips, `wiki-tasks.py:207`; a deliberate choice).
- no standing rule found: removed or backlogged bigger card still valid.
- no standing rule found: `--tag` never changes counts or NOW.
- no standing rule found: a part counts done on status OR list.
- no standing rule found: no size warning for many parts.
- no standing rule found: hook and `Stack.now()` untouched.
- no standing rule found: `tests/skills/wrap-up/check.py`'s six-rule parser not migrated (whether it stumbles on `part_of` not read).
- no standing rule found: mutation only after step 6 (`.claude/do-code-change.json` agrees).
- Conflicts: step 7's "Trivial stakes: yes" vs README line 3; the install skip vs the CLAUDE.md refresh procedure.

Not assessed: whether wrap-up parses `done`'s output (it may gain a `warning:` line); whether rule 8 in `_card_rules` newly fails any of the 20 existing eval rows (needs a run); the length of the `--red-command` red phase; one odd form, per the requester's rule: a digits-only `--part-of` of more than 4300 digits makes `int()` raise `ValueError`, not caught as a refusal.

VERDICT: KILL-ASSUMPTIONS FOUND
