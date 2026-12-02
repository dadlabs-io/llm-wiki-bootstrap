## Red-team (round 3): the twice-revised plan for `part_of` links (270-task-card-parts)

(Written by the orchestrator from the architect's hand-back; readonly-guard check exit 0 before this file was written.)

Earlier plan errors fixed in the text: helper names (one name, one signature; `parent_of(c, cards)` callers all hold
a `cards` dict, `_task_cards.py:394`, `:510`); the eval oracle (`_card_rules`, docstring, row, 20 baseline rows
untouched); the warning error moot (warning dropped). Seven small plan errors remain, no choices.

### Kill-assumptions (ranked)

1. **Chain middle card.** Steps 3 and 4 say a chain member shows today's line and an empty Parts cell. Fails for the
   unflagged middle: 3 part_of 2 (2 has no part_of), 5 part_of 3 -> 3 is a valid part (`of #2`, two-level NOW);
   only the flagged card (6 in direction i, 5 in direction ii) gets today's line and an empty cell. Fix: say "the
   flagged card", and that the middle card still shows `of #2` and the two-level line. Plan error.
2. **Red witnesses for tests green on the old tree.** `check-freeze.py` `not_red` (490-512) accepts any non-zero exit
   whose output holds the test's name; the driver prints `PASS <name>` for every test and exits 1 on the old tree
   because other new tests fail, so a PASS line satisfies the witness. Green on 4481c22 and not listed: step 4's
   byte-equal NOW line for an unlinked card, step 5's byte-equal `show <N>` for an unlinked card. Fix: list them as
   `green_reason` freezes (or fold into a red test); a red witness must show `FAIL <name>`. Plan error.
3. **`--part-of "#3"` refusal on the old tree.** On 4481c22 `--part-of` is an unknown option: argparse exits 2 with
   its own message (`wiki-tasks.py:369-373`, `:430`), so exit 2 + unchanged snapshot pass for the wrong reason.
   Fix: assert the message words ("digits only", `--part-of`). Plan error.
4. **The `done` invariant.** If "before" is computed from an unlinked twin, the link is not tested. Fix: hardcode the
   literal `updated #3 | ... | done | ...` line; write the link as a raw line. Plan error.
5. **Stale cross-references.** Invariants line 111 points to step 2's `Failures:` bullet; the check is in its
   `Invariant:` bullet. Line numbers: row prefix is `test_task_cards.py:149` (backlog rows 177-179), NOW lines off
   by one or two (209). Fix: correct, or cite check names. Plan error (cosmetic).
6. **`run_lint` without `--vault`.** `run_lint` (367-370) closes over the module block's `proj` (326), gone later;
   existing calls pass `--vault` (614, 619, 1121). Fix: each new lint call passes `--vault <its proj>`. Plan error.
7. **Linked-stack helpers via `put_card`/`mk_stack` kwargs.** `put_card` reads only title, owner, list, status and
   fixes tags to `[]` (415-417, 430-431): no link written, checks pass vacuously. Fix: helpers write front matter as
   raw YAML text. Plan error.

### What holds up

Rule 8 and `save` (`_task_cards.py:437-439`), both chain directions caught; the six frozen tests exist (593, 603, 997,
1041, 1065, 1110) and `test_fingerprint` hashes only top-level names, so `tcm` and `run_lint` are not hashed; only
1005, 1014, 1049 reach the Steps cell; every "seven" site in Scope or the deliberately untouched eval checker;
`now()`'s only hook caller `wiki-session-start.py:137`; step order 1-7 and the mutation pass after step 5; step 7
mechanics (`check()` dispatches per kind; `_card_rules` ignores `part_of`; `_hand_edits` exists, check.py:384).

### Could not assess

argparse's exact exit/message on 4481c22 (not run); neighbouring tests/scripts tests (end-of-run suite);
`wiki-lint-mechanical.py --strict` exit on task problems (strict path not read); the paid eval runs; the odd form
`-3` (left out under the standing rule). No standing rule found for any skip/drop/exempt/default rule.

VERDICT: KILL-ASSUMPTIONS FOUND
