# Plan — 270-task-card-parts

Classification: **vertical slice**. Step 1 already gives a user something to try (`set 5 --part-of 3` links a card, `show 5` prints the field); each later step adds one more view or check on the same one-field link. Not a wide refactor. Fixed point: 4481c22 (`scope-baseline.json` at implement). Mutation is on demand (`.claude/do-code-change.json`, signed Mark 2026-11-20): a hand pass on the changed lines after the last code step (6), under Testing Decisions. No schema step in the database sense and no `speed` entry; the one loop-over-data point (render) states its arithmetic in step 3. Requirements Decisions 1-7 were decided by the run under Mark's 2026-12-02 instruction (`checkpoints.md`); this plan builds them as written and reverses none.

## Problem Statement

A task card can hold steps (#258) but a bigger job made of other cards (#269 deploy, with #258-#268 as its parts) has no link: nobody can say "5 is part of 3", `show` cannot tell the two apart, and NOW names one card with no sign of the bigger job it belongs to.

## Solution

One optional field on the part card, `part_of: <the bigger card's number>`, set by `--part-of N` on `add` and `set` (`""` clears it), written only when set. The bigger card keeps no list. A new rule 8 in `check` refuses a bad link on every write and lists a hand-written one. `show` gains a `Parts` column, the NOW line names the bigger card with parts done/total and then the current part with its 258 step tail, `show <N>` lists a bigger card's parts or a part's bigger card, and `done` on a bigger card with open parts warns without refusing. `Stack.now()` and the SessionStart hook are untouched. Docs and the skill say it; three eval cases prove a session uses the flag.

## Implementation Decisions

All of this is in the cards module (`tc`) unless named; the CLI is the one that wraps it. Names, signatures and message forms below are fixed here so the implementer decides none of them.

**The field.** `part_of` is **not** added to `FIELDS`. `Card.text()` already keeps unknown keys after the FIELDS in their own order, so a linked card carries `part_of: 3` after `links:`, and a card never linked carries no `part_of` line: no existing card gains a line (Mark: "existing cards are not migrated"). Clearing **pops the key**; it never stores `""` (that would make `Card.text()` write a blank `part_of:` line).

```python
def parent_of(c: Card) -> int | None:
    v = c.fields.get("part_of")
    return v if type(v) is int else None   # `type is int`: a YAML `true` is a bool, which is an int to isinstance
```

**The flag.** `--part-of` joins the shared `fields` argument group, so `add` and `set` take it and `_apply` handles it once. In `_apply`, when the value is not None: the value is **not stripped**; `""` pops the key; `re.fullmatch(r"[0-9]+", v)` (never `\d`, which takes non-ASCII digits) stores `int(v)`; anything else (`#3`, ` 3`, `3 `, `-3`, `3x`, `٣`) is `UserError("--part-of takes a card number, digits only (3, not #3), or \"\" to clear the link")`, raised before anything is saved. Existence, self and chain are rule 8's, not `_apply`'s: one source for those refusals.

**Rule 8** in `Stack.check()`, a loop of its own after the per-card loop (it needs the id map), over readable cards that have the key `part_of` in `fields`. The first branch that matches wins; each message holds only the card's own file name and its own value, nothing an unrelated write can change (not a title, status, list, or the other card's own link), so `save`'s "new errors not in `before`" test never lets a breach already on disk block an unrelated write:

```
value is None (a blank `part_of:`, or `part_of: #3`, which YAML reads as a comment):
    rule 8: {file}: part_of is blank (remove the line, or give a card number)
value is not `type is int` (a string, a float, a list, a bool):
    rule 8: {file}: part_of {value!r} is not a card number (digits only, like 269)
value == the card's own id:
    rule 8: {file}: part_of {n} is the card itself
value is no card's id:
    rule 8: {file}: part_of {n} names no card
the named card itself has a `part_of` key (it is a part):
    rule 8: {file}: part_of {n} names a card that is itself a part (one level only)
```

A chain is caught from both sides by the last branch, and is reported on the card whose bigger card is itself a part: `set 5 --part-of 3` where 3 is a part is reported on 5; `set 3 --part-of 2` where 5 already names 3 is reported on **5's** file (the message names the card that now breaks), which is accepted. A removed (`list: done`) or backlogged bigger card is still a valid bigger card. The `ok:` line becomes `ok: the eight task rules hold (N cards checked)`; the same word change in the module and CLI docstrings, the `check` usage comment, `save`'s docstring and the lint's `_None — the eight task rules hold._`.

**The effective link.** A link a display uses is *effective* only when the named card exists, is not the card itself, and has no `part_of` key itself. A breach already on disk (self, dangling, chain, blank, wrong type) is treated as no link by every view below and is left to `check` to report; nothing recurses, so nothing loops or crashes. There is **no cached index on `Stack`** (it has no notion of a command, so a cache would go stale after `_apply` or a seam test changes a card). `Stack.part_index()` is a plain method that builds `{bigger id: [parts in the ordered list]}` plus `{part id: bigger id}` from the stack's current cards each time it is called, and returns both; `render` calls it once and passes the result down to every row and the NOW line, and the warning in the CLI calls it once after `_apply` (never `by_id()` or a scan of all cards per row). `parts_of(index, n)` and `parts_progress(index, n)` read a given index. Parts of a bigger card are ordered: those in ORDER.md in ORDER.md order, then the rest by number.

**Done.** `is_part_done(c)` is `c.get("status") == "done" or c.get("list") == "done"` (a removed part is finished; `remove` leaves `status` as it was). `Stack.parts_progress(n) -> (done, total)` counts every effective part in any list. `Stack.now()` keeps its rule (status only) and is not changed.

**NOW, two levels** (`render`, with a small `_card_head(c)` returning `#{id} {title} ({status}, owner {owner})`, the text the line already holds, so one wording is used everywhere; it prints the title **raw, never through `_cell`**, as today's line does, so an unlinked card's line stays byte-equal even with a `|` or doubled spaces in its title). The line is built from `now()`'s card `c`, never recomputed:
- `c` is an effective part of `b` (its bigger card, found by number whatever `b`'s list or status): `NOW: {_card_head(b)} - parts {d}/{t} -> {_card_head(c)}{_now_step(c)}`; `c` itself is the current part.
- `c` has effective parts: the current part `p` is the **first not-done part in the ordered list** (ORDER.md ones first, then by number, so a part that is only in the backlog is the fallback): `NOW: {_card_head(c)} - parts {d}/{t} -> {_card_head(p)}{_now_step(p)}`; every part done: `NOW: {_card_head(c)} - parts {t}/{t}{_now_step(c)}`.
- no effective link either way: exactly the line today (the 258 tail included). The line always starts `NOW: #<id> `, the bigger card's id when there is one.
`--tag` filters table rows only; it never changes a count or the NOW line. `_now_step` is unchanged.

**The Parts column** (`render`): after `Steps`, both tables, header `| # | Task | Owner | Status | Steps | Parts | P | Next / waiting on |` and eight separator cells. Cell: `d/t` on a row that has effective parts, `of #<b>` on an effective part's row, else empty. Counts ignore `--tag`.

**`show <N>`** prints the card file as today (`.rstrip()`), then, only for a card with effective parts or an effective bigger card, a blank line and: `Parts {d}/{t}:` with one line per part `- #{id} {title} ({status})` in the ordered-list order; or `Part of: #{b} {title} ({status})`. Output only; nothing written. Built by one function in the cards module (`part_lines(stack, card)`), used by the CLI.

**The warning.** After the changed line and before `tasks_dir=`, when the command is `done`, or `set` with `--status` given, and the card's status is now done and `parts_progress` shows open parts: `warning: #{id} is marked done but {open} of {total} parts are not done`; exit 0, the card written, the parts untouched. `done`, `remove` and `backlog` on a bigger card never touch its parts or their links; no command reorders ORDER.md for a link. There is no size warning for a bigger card's number of parts and none in `size_warnings()`.

**Helpers.** Reused: `Stack.find`, `Stack.save(before)`, `Stack.touch`, `_apply` (the one place `add` and `set` share), `_now_step`, `_steps_cell` and `tc._cell` (the table cells only, never `_card_head`), `UserError`, `today_label`. New, each searched for (`part_of`, `parent`, `bigger`, `is_done`, `parts`, `link` across the scripts folder): found none outside this change (the `done_above_now` and `now` status tests are the only look-alikes and use `status` alone, deliberately, so they are not migrated): `parent_of`, `Stack.part_index`, `parts_of`, `parts_progress`, `is_part_done`, `part_lines`, `_card_head`. `parent_of` and the index are the one reader of the link for rule 8's valid-int test, `render`, `show <N>` and the warning; no second parser. Look-alikes outside Scope are named under Out of Scope, never migrated.

## Testing Decisions

Seams: (a) `wiki-tasks.py` as a subprocess on a scratch `--tasks-dir`, through the test file's existing `run`, `card`, `snapshot`, `refused`, `mk_stack`, `put_card`, `body_of`, `fields_of`, `cells` (every command, every refusal, a refusal asserting `snapshot` unchanged); (b) `_task_cards` imported directly as `tcm` (`Stack.check`, `Stack.save(before)`, `Stack.now`, `part_index`, `parts_of`, `parts_progress`, rule 8's exact strings, the ordered-list rule, the effective-link rule, and the index lifetime: a card linked after a first `part_index()` call shows in the next call's result); (c) the lint as a subprocess through the existing `run_lint`; (d) the eval harness `tests/skills/run_skill_test.py task-list` for the skill's behaviour.

Proving command for steps 1-6: `uv run python tests/scripts/test_task_cards.py` (a standalone script: module-level checks, last line `N/N passed`, exit 1 on a failure; `pytest` does not fit it). The developer runs that file once per step. The **whole `tests/scripts` suite runs once, at the very end, after step 8's files are saved and the baselines merged, with nothing else running and no eval session running** (about 15 minutes; steps 7 and 8 edit the inventory, the pack pages and `tests/skills` files that neighbouring script tests such as the install-manifest test may read); it does not run per step. Every command in the run is run alone, never chained.

**Where the new checks go, and what must not be edited.** The freeze (`check-freeze.py`, `hash_scope: test+module`, merged into the project record `.do-code-change/test-freeze.json`, which holds the 258 tests' entries) hashes each test with the source of every module-level name it loads. So: the existing shared helpers and constants (`run`, `card`, `snapshot`, `seed`, `put_card`, `mk_stack`, `body_of`, `fields_of`, `cells`, `refused`, `today`, `check`, `results`, `RULE_7_CARDS`, `SHAPE_93`, `n_steps`, `STEPS_TESTS`, the lint's `run_lint`, `tcm`) are **not edited**; the new checks are new top-level functions in a new `# --- parts (task #270)` section before the final summary, with their own small helpers (one to write a card with a raw `part_of` line for hand-written breaches, one for a linked stack), their own `PARTS_TESTS` list and a second driver loop that mirrors the first (a raising test is one FAIL line). Each new test is frozen with its red witness (`check-freeze.py freeze --red-command`, as 258 did).

**Existing tests that assert the old behaviour are updated with the change** (Mark's rule "code change means test change"); each is a frozen 258 test, re-frozen with a reason recorded in `implement-log.md`, its **name kept** (a rename means retire plus a new freeze, which this change does not need), only its assertion text or cell count changed:
- step 2: `check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section` (the ok line says eight), `lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none` (the lint line says eight), `check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0` (the ok line), `lint_reports_no_task_card_problem_for_a_card_over_ten_steps` (the lint line); the module docstring's "runs seven rules" becomes eight (a docstring, not a test);
- step 3: `show_puts_steps_done_over_total_after_status_in_both_tables_not_counting_a_phase_line` (the header and the eight separator cells, and the `rows[1]` list gains one empty cell) and `a_markdown_steps_card_shows_its_list_counted_with_the_added_step` (`len(row) == 8`).
No other existing check changes (a grep of the file for table-row assertions found none that reaches the Steps cell or past it; the others are prefixes such as `| 12 |`); the `NOW: #20 ` assertions and the `| 5 | Swap the embedding model | main |` row prefix stay true (cards that link to nothing; the prefix ends before the new column).

Hand mutation (not a step; `.claude/do-code-change.json`): after step 6's green, on a scratch copy, one change at a time, pattern of `.do-code-change/archive/2026-12-01-258-task-list-steps/hand-mutation.py.txt`: `type(v) is int` to `isinstance(v, int)`; `[0-9]+` to `\d+`; the value stripped; the key popped to `""`; each of rule 8's five branches dropped in turn, and the blank branch dropped; the chain branch limited to one direction; the effective-link "parent has no `part_of`" test dropped; ordered list without the ORDER.md-first rule; `is_part_done` to status only and to list only; the NOW two-level line using the last not-done part; the "NOW is a part" branch dropped; the all-done branch dropped; `d/t` swapped; the Parts cell `of #` branch dropped; `part_lines` ordering; the warning's `set` without `--status` condition; the warning on `done` dropped; `done` touching the parts. Script and result saved in the run folder; each survivor explained in `implement-log.md`.

manual: step 7 — each doc line read against the code it describes and against the printed messages (the docs point to the script's text and never copy a message or the rule text); `uv run python scripts/new-wiki.py --phase docs --check` clean over the usage pages and the three pack pages; recorded in `implement-log.md`. (`--check` only reports; nothing is installed.)
manual: step 8 — the red and green eval runs on both models and the baseline diff (the old 20 rows only renamed, the three new cases merged), recorded in `implement-log.md`; the cases, the three new check kinds and the independent rule 8 oracle are written by `eval-case-writer` and saved unchanged (`tests/skills/README.md`: the session that changes a skill never writes the checks that grade it), never the editing session.

## Out of Scope

- No install, no `-RefreshOnly`, no `--mode tooling` (task #269 deploys the improver-pass cards together). No retrofitting: #269, #258-#268 and every existing card are not given a `part_of` or changed in any way; no migration.
- No nesting past two levels; no automatic reordering of ORDER.md for a link; no new command (`part add`, `parts tick`); no refusal of `done` because parts are open; no size warning for many parts; no change to the 70/60 limits, numbering, ORDER.md's format, `show --waiting`, `show --details`, `show --tag` beyond the new column, `log`, the `step` commands, `wrap-up`, `wiki-triage`.
- No change to the SessionStart hook or `Stack.now()` (so when a bigger card sits above its parts in ORDER.md the hook names the bigger card; the skill says to put the part being worked on top).
- Look-alikes outside Scope, named and not migrated: `tests/skills/wrap-up/check.py`'s own six-rule card parser (its owner's call whether it learns rule 8); `tests/skills/task-list/check.py`'s `_split_body` and `_steps` (independent oracles by design); agent-builder's `mods/task-list-view/hooks/parse.js` (it reads `part_of` as an unknown key and ignores it; telling agent-builder about the field is a handoff after the PR, not code here); `render_waiting` in the CLI (shows no parts).

## Scope

- scripts/_task_cards.py
- scripts/wiki-tasks.py
- scripts/wiki-lint-mechanical.py
- tests/scripts/test_task_cards.py
- tests/skills/task-list/cases.json
- tests/skills/task-list/check.py
- tests/skills/task-list/baseline-opus.json
- tests/skills/task-list/baseline-sonnet.json
- tests/skills/task-list/fixtures/**
- tests/skills/PENDING.md
- skills/task-list/SKILL.md
- skills/task-list/wiki-seed/task-list.md
- skills/wiki-lint/SKILL.md
- skills/wiki-lint/wiki-seed/wiki-lint.md
- wiki-seed/commands.md
- wiki-seed/llm-wiki.md
- wiki-seed/user-guide.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- .do-code-change/270-task-card-parts/

Outside the repository (the scope guard cannot see it): the global toolset's how-to copies follow by the re-install, which is task #269's, not this run's.

## Invariants

- The six old rules and rule 7 behave as before: the rule-by-rule checks (`edits(...)`, lines 289-315 of the test file), the rule-5 refusal case (199-202) and the breach-already-there case (321) stay green and unedited each step; so does #258's rule-7 set (`check_exits_1_naming_rule_7...`, `save_refuses_a_write_that_adds_a_second_steps_or_log_heading...`, `a_rule_7_breach_already_on_a_card_does_not_block_an_unrelated_write`).
- #101: `--details` on a card with details is refused without `--replace-details` (lines 246-252); the details guard for Steps/Log heading lines (258 step 1 tests) stays green and unedited.
- A write that adds a breach is refused; a breach already on disk never blocks an unrelated write: pinned for rule 8 by step 2's `Failures:` bullet.
- `NOW: #<id> ` still starts the NOW line (lines 147, 167, 208); a card with no link either way shows the line exactly as today (step 4); the backlog row prefix (176) is unchanged.
- No existing card is changed: after any command that does not set `--part-of`, no card file holds a `part_of` line unless it held one before (step 1's byte check, by the **comparison rule**: body compared as bytes, front matter as parsed fields with `updated` excepted, since `Card.text()` rewrites front matter in FIELDS order); a link made then cleared leaves the card equal to its start by the same rule.
- ORDER.md bytes are unchanged by `--part-of` set or cleared (step 1) and by `done`/`remove`/`backlog` on a bigger card's parts (step 6).
- `Stack.now()` and the SessionStart hook are not edited: `scripts/wiki-session-start.py` has an empty diff against 4481c22 at verify, and a direct test (step 4) shows `now()` still returns the bigger card when it sits above its parts.
- The lint's clean line stays `**Task cards (`tasks/`)**: 0` for a stack with valid links (step 2).

## Decisions needed

None. A blank `part_of:` or `part_of: #3` (YAML reads `#3` as a comment, so it loads blank) is an empty value read from a file: rule 8 flags it under the rule that outside input always names empty and malformed values as refused failures, so it is not a choice. The seven Decisions in `requirements.md` are settled by the run for Mark's morning review, and nothing in the requirements has a simpler approach that meets all of them (the alternatives each Decision recorded were weighed there).

## Steps

1. **`add` and `set` take `--part-of N`: a card is linked, re-linked or unlinked, and a bad form is refused** (`--part-of` on the shared `fields` group, `_apply`, `parent_of`) — done when the new link checks in `tests/scripts/test_task_cards.py` pass (run `uv run python tests/scripts/test_task_cards.py`), the first of them red before the code. uses: `_apply`, `Card.fields`, `Card.text`, the `fields` group (all existing); new function `parent_of`, searched for: `part_of`, `parent`, found none. The tests link only to cards that exist; refusing a link to no card is step 2.
   - Expected: on a stack of unlinked cards, `set 5 --part-of 3` exits 0, prints the updated line, and card 5's front matter parses with `part_of == 3` (an int) and its file text holds `part_of: 3` after the `links:` line; `show 5` prints it; `set 5 --part-of 4` re-links; `set 5 --part-of ""` exits 0 and card 5's file text holds no `part_of` at all; `add "T" --part-of 3` creates the card with `part_of: 3`; `add "T" --part-of ""` creates a card with no `part_of` line.
   - Failures (exit 2, `snapshot` unchanged, the message naming the form): `#3`, ` 3`, `3 `, `3x`, `-3`, `٣`, `3.5` on `set`; `#3` on `add` with no card file written and next-id unchanged.
   - Invariant: no existing card is migrated: `set 12 --next x` and `set 12 --priority P1` on a card that has no link leave its file text with no `part_of`; a link then clear leaves the card equal to its start (comparison rule); ORDER.md bytes unchanged by a link, a re-link and a clear.
   Trivial stakes: no

2. **A bad link is refused by every write and listed by `check` and the lint; the texts say eight** (rule 8 in `Stack.check`, the `ok:` line, the lint line, docstrings) — done when the new rule 8 checks pass, the first red before the code, and the four updated frozen tests named under Testing Decisions pass. blocked by: 1. uses: `Stack.check`, `Stack.save(before)` (the refusal), `UserError`, the lint's existing `Stack.check()` reader (no lint code change but the line 988 word), `mk_stack`, `run_lint`. Loop sizing: `check()` runs twice per write and rule 8 adds one lookup per card in the id map `check()` builds once (about 300 cards in the largest project), never a scan of all cards per card.
   - Expected: `set 5 --part-of 3` for an existing card 3 that is not itself a part exits 0 (a `list: done` or backlog bigger card is valid too); a stack of valid links prints `ok: the eight task rules hold (N cards checked)` exit 0; the lint prints `**Task cards (`tasks/`)**: 0` and `_None — the eight task rules hold._`; a stack with a bigger card holding 12 parts prints no warning of any kind about parts.
   - Failures (each exit 2, `snapshot` unchanged, the message holding the exact rule 8 form from Implementation Decisions): `set 5 --part-of 99` (names no card); `set 5 --part-of 5` (the card itself); chain, direction i: `set 6 --part-of 5` where 5 is already a part of 3 (reported on 6's file, `names a card that is itself a part`); chain, direction ii: `set 3 --part-of 2` where 5 already names 3 (reported on **5's** file); `add "T" --part-of 99` writes no card file and leaves next-id unchanged. Hand-written, each `check` exits 1 naming the card by file and the right branch, and the lint with `--strict` exits 1 listing it: `part_of: "3"`, `part_of: true`, `part_of: 3.5`, `part_of: [3]`, a blank `part_of:`, `part_of: #3`, `part_of: 0`, a self link, a dangling link, a chain.
   - Invariant: a breach already on disk does not block an unrelated write (`set 1 --next x` on a stack holding a hand-written bad link exits 0 and the bad link is still listed by `check`); and `Stack.check()` returns the same strings before and after an unrelated field edit (`set 5 --next y`, a status change on the bigger card), so no rule 8 message holds a value such an edit can change; direct seam (b): `save(before)` raises `UserError` naming rule 8 for a body-free field change adding a bad link. Rules 1-7 stay green.
   Trivial stakes: no

3. **`show` has a `Parts` column in both tables** (`render`, `Stack.part_links`, `Stack.parts_of`, `Stack.parts_progress`, `is_part_done`) — done when the new column checks and the two updated frozen tests named under Testing Decisions pass, the new checks red before the code. blocked by: 2. uses: `tc._cell`, `render` (existing); new functions `Stack.part_index`, `parts_of`, `parts_progress`, `is_part_done`, searched for: `part_of`, `parent`, `bigger`, `is_done`, `parts`, found none. Loop sizing: `render` loops once per ORDER.md row and per backlog card (about 300 cards in the largest project); it calls `part_index()` once, so each row is one dict lookup, not a scan of all cards per row. The seam (b) lifetime check lives here: link a card, call `part_index()`, link another card, call it again, and the second result holds the new link.
   - Expected: both tables carry `| Parts |` after `Steps` with eight separator cells; a bigger card with 3 parts of which 1 is done shows `1/3`; each part's row shows `of #<b>`; an unlinked row shows an empty cell; a part counts as done when its status is done or its list is done, counted in any list (a backlog part counts); `--tag pilot` filters rows but the counts do not change; the cells around Parts are where they were (`rows[1]` shape with one more cell).
   - Failures: a hand-written self link, a dangling link, a chain and a blank key each leave that row's Parts cell empty, `show` exits 0, nothing hangs or crashes (the effective-link rule).
   - Invariant: the NOW assertions (lines 147, 167, 208) and the row prefix (176) stay green and unedited.
   Trivial stakes: no

4. **The NOW line shows the bigger card with parts done/total, then the current part with its step** (`render`, `_card_head`) — done when the new NOW checks pass, red first. blocked by: 3. uses: `_now_step`, `Stack.now`, `Stack.part_index`, `parts_of`, `parts_progress` (step 3); new function `_card_head`, searched for: `owner {`, `NOW:`, found only the one f-string in `render`, which it replaces.
   - Expected: NOW a bigger card with parts 2 of 11 done, current part #260 with 4 steps, 2 ticked: `NOW: #269 <title> (doing, owner main) - parts 2/11 -> #260 <title> (ready, owner main) - step 3 of 4: <text>`; the current part is the first not-done part in ORDER.md order, and when none of its not-done parts is in ORDER.md the lowest-numbered not-done part in the backlog; NOW a part (it is first not done in ORDER.md): the same line, opening with its bigger card whatever that card's list or status, the NOW card itself as the current part; all parts done: `NOW: #269 <title> (...) - parts 11/11` followed by the bigger card's own step tail; the current part with no steps: no step tail; a card with no link either way: exactly today's line, 258 tail included, byte-equal even when its title holds a `|` and doubled spaces (one check, so `_card_head` cannot go through `_cell`); `--tag` leaves the line and the counts as they are. Direct seam (b): `Stack.now()` still returns the bigger card when it sits above its parts in ORDER.md, and a part when the part is above.
   - Failures: a NOW card that is a hand-written self link, a dangling link or a chain shows today's line, exit 0, no crash, no loop.
   - Invariant: `now()` and the hook file are not edited (empty diff of `scripts/wiki-session-start.py`); lines 147-208 stay green.
   Trivial stakes: no

5. **`show <N>` lists a bigger card's parts or a part's bigger card** (`part_lines`, the CLI's show branch) — done when the new show-N checks pass, red first. blocked by: 3. uses: `parts_of`, `parts_progress`, `Stack.find`; new function `part_lines`, searched for: `Parts`, `Part of`, found none.
   - Expected: for a bigger card, after the card file as today, a blank line, `Parts 2/11:` and one `- #260 <title> (<status>)` line per part, ORDER.md ones first in ORDER.md order, then the rest by number; for a part, a blank line and `Part of: #269 <title> (<status>)`; a card with no link prints exactly as today (byte-equal to the file text, `.rstrip()`); nothing is written (`snapshot` unchanged).
   - Failures: `show 5` for a card with a dangling or self link prints exactly as today (no `Part of` line, exit 0); `show 99` still exits 2 `no card #99`.
   - Invariant: `show <N>` for an unlinked card is byte-equal to the file text.
   Trivial stakes: no

6. **`done` on a bigger card with open parts warns and still marks it** (the CLI's `run_command` tail) — done when the new warning checks pass, red first. blocked by: 3. uses: `Stack.part_index` and `parts_progress` (step 3), called once after `_apply` has changed the card. After this step's green the developer runs the hand mutation pass (the whole suite waits for the very end, after step 8).
   - Expected: `done 269` with 9 of 11 parts not done exits 0, writes the card, prints the changed line, then `warning: #269 is marked done but 9 of 11 parts are not done`, then `tasks_dir=`; `set 269 --status done` the same; the parts and ORDER.md are byte-identical afterwards, as are the parts' links; `done 269` with all parts done prints no warning; `done` on a card with no parts prints no warning.
   - Failures: `set 269 --next x` on an already-done bigger card (no `--status`) prints no warning; `remove 269 --confirmed` and `backlog 269` print no warning and leave the parts alone (the warning is for `done` and `set --status` only); a bigger card with a dangling hand-written part link counts only effective parts and never crashes.
   - Invariant: `done` on a plain card behaves as before (the existing `done` checks stay green and unedited); `done` is never refused for open parts.
   Trivial stakes: no

7. **The skill, the usage pages, the lint texts, the inventory and the changelog say what changed** (`blocked by: 1-6`) — done as `manual: step 7`.
   - `skills/task-list/SKILL.md`: the `description` gains the triggers "make 5 a part of 3", "what are the parts of 269", "unlink 5"; the card paragraph names the optional `part_of` field (written only when set) beside the steps line; line 19's definition of NOW ("the first card in ORDER.md whose status is not done") says that when that card is a part the line opens with its bigger card, and the usage page's equivalent sentence the same (a grep of both files for "NOW is" at this step finds none left describing only the single card); the command block says `add` and `set` take `--part-of N` (`""` clears); the "From what the user said" table gains "make 5 a part of 3" and "take 5 out of 3" rows; "seven rules" becomes eight; the `show` paragraph says each card's row has its parts and NOW names the bigger card, then the current part and its step; a short size rule beside the existing one, in Mark's words: steps are small pieces inside one task, parts are other cards that make up a bigger job, separate pieces of work get separate cards, and the 10 steps is a guideline, not a cap; the "while working a task" bullet says to put the part being worked on top (`order <N> --top`) so NOW and the session's startup read name that part, and that a bigger card above its parts is itself NOW; `done` on a bigger card warns when parts are open and never refuses. It points to the script's printed messages and does not copy rule 8's text.
   - `skills/task-list/wiki-seed/task-list.md`, the Trigger line, the Input / Output line (the Parts column, NOW's two levels) and the long paragraph at the end of "Steps" ("seven" becomes eight; the check's list gains "a part's bigger card exists, is not the card itself and is not itself a part"); `wiki-seed/commands.md`, `wiki-seed/llm-wiki.md`, `wiki-seed/user-guide.md`: the `/task-list` rows gain "make 5 a part of 3" and the parts shown in the list; `skills/wiki-lint/SKILL.md` and `skills/wiki-lint/wiki-seed/wiki-lint.md`: "seven rules" becomes eight and the usage page's list gains the part link; `INSTALL-INVENTORY.md` rows for the lint (107), the `wiki-tasks.py` script (117, which gains `--part-of`, the Parts column and the two-level NOW, "seven" becomes eight) and the task-stack test row (123, "seven" becomes eight); `CHANGELOG.md`: one entry for #270, Migration "re-run the refresh; no card is rewritten; a card is linked only by `--part-of`".
   Trivial stakes: yes — documentation only; no behaviour a test could catch

8. **Eval cases for the skill, red then green on both models; the checker and both baselines follow the rule count** (`blocked by: 1-7` for the green run; the paid runs run tonight under the requester's approval in `checkpoints.md`) — done as `manual: step 8`.
   - Written by `eval-case-writer` from the requirement (never the skill or the diff), saved unchanged: a new seed `tests/skills/task-list/fixtures/card-project-parts/` (a bigger card with some parts, one done, a step list on the current part, and unlinked cards; `card-project` is not edited, every existing case reads it), three cases in `cases.json` in three new kinds, one kind per check: "make task 6 a part of task 1" (`part-link-by-command`, `card-part-link`), "add a task ... as part of task 1" (`part-add-by-flag`, `card-part-add`), "what's NOW" showing both levels (`part-show-both-levels`, `card-part-show`, the reply names the bigger card, its parts count and the current part). The brief to `eval-case-writer` also asks for the check code, and the session saves what comes back unchanged: the three new kinds in `check.py` (files only, `part_of` landed on the right card or the new card with its other fields and every other card untouched, the rules hold, plus the rows that make a case red on the old tree: a shell call ran `wiki-tasks.py ... --part-of`, no `--details` re-send, and no Write/Edit on a card (`_hand_edits(run)`), so a hand-typed `part_of: 1` on the old tree fails) and rule 8 inside `_card_rules` as an independent oracle (digits only, names an existing card, not itself, not itself a part; read from the files, never importing the script). The editing session does only the mechanical rename, recorded as such in `implement-log.md`: the row `the seven rules hold` becomes `the eight rules hold` at its four sites and the docstring of `_card_rules` ("The seven rules of the card design") says eight; both baseline JSONs get the same key rename on their 20 rows, and the three new cases are **merged in by hand** (`--save-baseline` rewrites a baseline with only the run's cases, the 258 lesson). A row is added to `tests/skills/PENDING.md` as the README asks for a behavioural change.
   - Expected: `uv run python tests/skills/run_skill_test.py task-list --cases part-link-by-command,part-add-by-flag,part-show-both-levels --red-green 4481c22` ends red then green on both models, the failing row named in `implement-log.md`; the old 20 rows keep their values (rename only); the full suite does not run (it runs only on Mark's yes).
   - Failures: a new case green on 4481c22 proves nothing and goes back to the writer (mode `replay`); an old case regressing is a fix round, not a baseline edit.
   Trivial stakes: no

## Risks

- **Rule count churn:** "seven" to "eight" in about 20 places (code, docstrings, usage pages, inventory, four test assertions, the eval checker's rule and row, both baselines). A site missed is found by `Grep "seven"` over the Scope files at step 7 and 8, `CHANGELOG` history lines excepted.
- **Frozen-test edits:** six frozen 258 tests change; each is re-frozen with a recorded reason. If the freeze's module-level hash reaches a name this plan treats as untouched, verify's frozen-tests layer names the test; the developer then re-freezes it with a reason (never silently).
- **A bigger card above its parts:** the hook names the bigger card, not the current part; this is Decision 4's accepted gap, handled by the skill telling a session to put the part first. Stated for Mark's review.
- **`part_of: #3` reads as blank** in YAML; covered by Decisions needed 1.
- **Not read / read in part by me:** the unread parts of `test_task_cards.py` (lines 130-340 and 454-560, 689-990); `wiki-lint-mechanical.py` read by grep at the `Stack.check()` use (lines 520-534, 980-994 by line number from a grep, not opened); `cases.json` lines 1-179, `CHANGELOG.md` lines 1-30, `INSTALL-INVENTORY.md` and the two wiki-lint docs by grep fragments; `wiki-session-start.py` not read (its use of `Stack.now()` is from requirements.md); `check-freeze.py` by grep of its docstring and fingerprint functions only; the 258 `implement-log.md` by grep only. I ran no test and no spike. I did not read the architect journal or reading list this run (the brief gave the inputs) and did not consult the wiki.
- **Agent-builder's pane** reads `part_of` as an unknown key and ignores it (requirements Fact, from `parse.js`); showing parts there is agent-builder's half.
