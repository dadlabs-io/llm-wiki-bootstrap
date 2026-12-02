# Requirements: 270-task-card-parts (a card's parts are other cards; NOW shows both levels)

Fixed point: 4481c22 (main). Requester: Mark (card #270, `C:/github.com/project-notebooks/notebooks/llm-wiki-bootstrap/wiki/tasks/270-task-list-a-card-s-parts-are-other-cards-now-shows.md`).
The requester is away until late morning (his 2026-12-02 instruction, `checkpoints.md`). No question was asked. Every call
that is a real choice is a Decision below, written `decided by the run under Mark's 2026-12-02 instruction` with its
alternative, so he can reverse it in the morning. Nothing is installed (task #269).

## Facts

### What Mark settled
- user confirmed (Mark, 2026-12-01, card #270): two levels, each small. A card's steps are small pieces inside one task (#258, merged). A card's parts are other cards that make up a bigger job (example: #269 deploy, with #258-#268 as its parts).
- user confirmed (card #270): showing both while working: NOW names the bigger card with parts done/total, then the current part with its current step. His example: `NOW: #269 Deploy ... parts 2/11 -> #260 ... step 2/4`.
- user confirmed (card #270): to settle at the start: how a card names its parts or its bigger card (a field on the part, e.g. `--part-of 269`), and how `show` lists them.
- user confirmed (Mark, 2026-12-01; wiki `project/decisions/tasks-are-small-pieces-steps-inside-a-card-parts-are-cards-2026-12-01.md`): size rule. "A task is a small piece ... they can be part of a bigger task." The 10 steps is a guideline, not a cap ("if we need more steps thats okay"). Separate pieces of work get separate cards.
- user confirmed (same page): "Existing cards are not migrated": "we will not touch existing ones ... this would just be for new ones".
- user confirmed (Mark, 2026-12-02, `checkpoints.md`): "try your best to get as far as you can on 270 ... Proceed with development after the planning." The run decides the open calls and lists them for his morning review; it stops at the Finishing decision with the PR open and installs nothing.

### Earlier records and the wiki (read in this run)
- earlier change `2026-12-01-258-task-list-steps` (requirements.md, and the wiki record `project/code-changes/2026-12-01-258-task-list-steps-...md`): Exclusion "No 'parts': other cards making up a bigger task, NOW showing two levels, a parent/child field. That is task #270. Nothing here adds a field, a link or a section for it." This change is that deferred work; it reverses no Decision or Exclusion. Its other recorded points this change must keep: the NOW line starts `NOW: #<id> `; `check` errors are the rules and exit 1, warnings never refuse a write; `show <N>` printed the card as it is; no command rewrites more than the one thing it names.
- earlier change 258, Decision 6: `show` got a `Steps` column in both tables and a current-step tail on NOW (`- step 2 of 7: <label and title as written, cut at 80 chars>`; `- all N steps ticked`; nothing with no steps). The two-level NOW line builds on that tail, unchanged.
- earlier change 258 record: the rule count went six to seven there, and the same run had to change the eval checker's row name and both baselines (review finding standards-1). The same cost applies to an eighth rule (Decision 3).
- wiki `project/decisions/task-stack-one-card-per-task-and-order-file-2026-10-10.md` and wiki `project/decisions/task-cards-are-rough-notes-tests-guard-loss-not-form-2026-10-12.md` (Mark, #108): card format is YAML fields, details, **Steps**, **Log**; hand edits are free; tests guard loss, not form. A card that names a missing or wrong part is a bad reference, not a form question.
- wiki: no other entry on a parent/child field, `part_of` or "parts" of a card than the decision page above and cards #258/#270 (Grep of `wiki/` for `part_of|part-of|parts of|subtask|parent card|bigger card`; the other hits are about unrelated subjects; the hit list was not each opened). Earlier `.do-code-change/archive/*/requirements.md` (11 files): only 258's mentions parts.

### What the code does today (read in full this run)
- found in `scripts/_task_cards.py` `FIELDS` (line 45) and `Card.text` (lines 186-197): every key in `FIELDS` is written on every save, blank or not (`key:` with nothing); keys not in `FIELDS` are kept after them in their own order. `Card.load` keeps unknown keys. So a key added to `FIELDS` would put an empty line on every existing card the script next touches.
- found in `Stack.check` (lines 361-413): returns error strings for the seven rules; `Stack.save(before)` refuses (exit 2) any write whose `check()` has an error the pre-write `check()` lacked. A breach already on disk never blocks an unrelated write. `size_warnings()` is the separate never-refusing list `check` prints after the findings.
- found in `Stack.now` (lines 347-353): the first card in ORDER.md whose status is not done. `scripts/wiki-session-start.py:137` calls `tc.Stack(tasks).now()` and has each new session read ORDER.md and that one card only; `render` is the other caller. Nothing else calls `now()`.
- found in `render` (lines 506-533): NOW line `NOW: #<id> <title> (<status>, owner <owner>)` plus `_now_step`; two tables with header `| # | Task | Owner | Status | Steps | P | Next / waiting on |`.
- found in `scripts/wiki-tasks.py`: `add` and `set` share the `fields` argument group (`--priority`, `--tags`, `--waiting-on`, `--link`) and `_apply`, so one flag there serves both. `--priority ""` clears the priority (line 209). `done <N>` marks status done and prints no warning. `remove` sets `list: done` and leaves `status` as it was (line 344). `show <N>` prints the card file verbatim (line 272). `step add` already prints a `warning:` line after the changed line and still exits 0 (lines 238-239). Exit 2 is bad input, an unknown number.
- found in `scripts/wiki-lint-mechanical.py` lines 527-528 and 988: the lint prints every string `Stack.check()` returns as a task-card problem and `_None — the seven task rules hold._` when empty.
- found in `tests/scripts/test_task_cards.py`: line 1005 asserts the exact table header above; lines 600, 616, 1071, 1123 assert "the seven task rules hold" text; the `NOW: #20 ` assertions (lines 147-208) use cards that link to nothing, so a line that starts `NOW: #<id> ` for them stays true.
- found in `tests/skills/task-list/check.py` (grep this run): its own `_card_rules` (line 152, "The seven rules of the card design") and a row named "the seven rules hold" (lines 228, 339, 427, 582) which both baseline JSONs carry (20 rows each). A new rule needs that checker and both baselines changed too.
- found in `C:/github.com/agent-builder-bootstrap/mods/task-list-view/hooks/parse.js` (read in full): the pane reads each card's YAML lines with `^([A-Za-z_]+):(.*)$` into a map and uses only the fields it names (id, title, owner, list, status, next, waiting_on), so `part_of: 269` is read and ignored; an absent key changes nothing. The pane's own NOW and groups come from ORDER.md and card status, never the new field. The pane's half of showing parts is agent-builder's, not this change's.
- earlier change 258 (found there): `wrap-up` calls `done` and `log` only, `wiki-triage` calls `add` only; neither parses `show`. A `--part-of` flag that is optional breaks neither.
- Existing callers of what changes, searched across the repo (`Stack.check`, `Stack.now`, `render`, `FIELDS`, `_task_cards`): `wiki-tasks.py`, `wiki-lint-mechanical.py`, `wiki-session-start.py`, `_install_tooling.py` (copies the two files), the two test drivers above. No other caller.

### Follows from a stated rule (shown at confirmation, not asked)
- follows from Mark's rule "existing cards are not migrated" and the code fact on `Card.text`: `part_of` is not added to `FIELDS`. The key is written on a card only when it is set, and clearing it deletes the key (no blank `part_of:` line). No existing card gains a line.
- follows from the existing convention (`--priority ""` clears the priority, `wiki-tasks.py:209`): `set <N> --part-of ""` clears the link.
- follows from Mark's card ("a field on the part, e.g. --part-of 269"): the link is one field on the part card, set by `add ... --part-of N` and `set N --part-of M`. The bigger card keeps no list of its parts, so there are never two lists to keep in sync.
- follows from Mark's rule "flag bad input loudly, don't chase every malformed form" (2026-11-30, #255): `--part-of` takes a card number as digits only (`269`, not `#269`); anything else is refused, exit 2, nothing written, with the message naming the form. A part_of that names no card, or names the card itself, is refused the same way. No handling for odd forms.
- follows from the skill's two rules ("fields and ORDER.md change only through the script"; "a task leaves the list only on the user's word"): linking and unlinking go through `add`/`set` only; no new command; `done`, `remove` and `backlog` on a bigger card do not touch its parts or their links, and no command reorders ORDER.md for the link.
- follows from `list: done` meaning "the user's word that it is finished with" (the module docstring) and `remove` leaving `status` alone: a part counts as done when its `status` is `done` OR its `list` is `done`.
- follows from the code fact that `Stack.now()` feeds the SessionStart hook: `Stack.now()` is not changed. The two-level view is built in `render` from `now()`'s card, so the hook still names the same one NOW card (see Exclusions).
- follows from Mark's example (the bigger card named first) and from `Stack.now()` staying put: when the NOW card is itself a part, its line still opens with the bigger card's `#id`; when the NOW card is a card with no link either way, the line is exactly as today (the 258 tail included).
- follows from the 258 rule "a hand edit is caught by `check`, every write is refused if it adds a breach": a hand-written bad `part_of` is listed by `check` (exit 1) and shown by the lint, and never blocks a write that does not add a breach.
- follows from Mark's size rule ("the 10 is a guideline, not a cap") and the example of 11 parts: no warning for a bigger card with many parts.
- follows from 258's route (red then green; skill eval cases both models; hand mutation pass on the changed lines): script tests are written failing first in `tests/scripts/test_task_cards.py`; skill-test cases for "make 5 a part of 3" are added red then green; the eval checker and baselines follow the rule count (Decision 3).

## Exclusions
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

## Decisions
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

## Size
Proposed: **full**, against the workflow's six criteria. It fails four, so there is no small path:
- schema change: yes. A new card field (`part_of`) and a new rule 8 with its message form.
- nothing outside the change uses what it changes: fails. `Stack.check()` is called by `wiki-lint-mechanical.py` and by every write through `Stack.save`; `Stack.now()` by the SessionStart hook; the eval checker (`tests/skills/task-list/check.py`) and both baselines carry the rule count; agent-builder's pane reads the card.
- no existing refusal changed: a new kind of breach is refused by `save` on every command (added, not changed, but a new refusal on existing commands).
- no open design decision: fails; seven Decisions above, decided by the run for Mark's review.
- Passes: no live-data write (tests use temp folders; no existing card is written), and no HIGH-risk file was identified from the code read (no auth, secrets or install logic is touched; `_install_tooling.py` is not edited).
