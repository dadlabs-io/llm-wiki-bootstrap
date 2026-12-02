## Red-team (round 2): `part_of` links between task cards, revised plan 270-task-card-parts

(Written by the orchestrator from the architect's hand-back. readonly-guard check exit 1 named one file only,
`plan-ponytail-review.md`, which the orchestrator itself wrote during the window; ruling in checkpoints.md.)

The reviewer (`red-team-reviewer`, haiku) came back as a launch notice; the architect took its report from the
completion notification and checked each attack against the plan and the code. Round-1 choices not re-raised.

### Kill-assumptions (ranked)

- **Claim:** "Names, signatures and message forms below are fixed here so the implementer decides none of them."
  **Fails if:** the plan names the same helpers two ways (drift introduced by the round-1 index-lifetime fix):
  `Stack.part_links` (step 3 heading) exists nowhere else, elsewhere `Stack.part_index()`; `parts_progress` is
  `Stack.parts_progress(n)` (line 46) and `parts_progress(index, n)` (line 44), and with no cached index the `(n)`
  form has nothing to read; `parts_of` the same split; `parent_of` is called "the one reader" for rule 8's valid-int
  test, but rule 8's blank and wrong-type branches must read the raw value, since `parent_of` returns None for all.
  **Kill criterion:** after revision any of `parts_of`, `parts_progress`, `part_index` still has two homes or signatures.
  **Cheapest test:** grep the revised plan for each new name: one definition, one calling form.
  **Fix class:** plan error.

### Round-1 plan errors: each fixed in the plan text

| Round-1 error | Verdict | Evidence |
|---|---|---|
| Eval check code and oracle had no author | Fixed | Step 8 gives them to `eval-case-writer`, saved unchanged |
| `_card_head` through `_cell` | Fixed | title raw, byte-equal check (`_task_cards.py:515`) |
| Index lifetime | Fixed | no cached index, rebuilt per call |
| `SKILL.md:19`, `check.py:153` | Fixed | named in steps 7 and 8 |

### What holds up

- Rule 8 messages and `save`: only the card's own file and value; `save` refuses only errors not in `before`
  (`_task_cards.py:437`), `before` taken ahead of `_apply` (`wiki-tasks.py:297`); chain direction ii is refused on
  a write as planned; `add` can only remove a dangling-link message.
- The effective-link rule matches rule 8's chain branch, cannot recurse; a card cannot be both bigger card and part.
- `part_of` outside `FIELDS` lands after `links:`; popping leaves no line.
- Warning placement between `print(changed)` and `print(where)` (`wiki-tasks.py:358-359`).
- The six frozen tests exist; "seven" sites 600, 616, 1071, 1123; header 1005; `rows[1]` 1014; `len(row) == 7` 1049;
  the NOW assertions at 1022-1032, 1050 are unlinked cards; no other test site for "seven task rules" or "Steps | P |".
- Test-file helpers exist as named; `tcm` is an in-block import (line 400), so the freeze does not reach
  `_task_cards.py`; `run_lint` (line 367) reuse works; a new section with a second driver loop fits.
- `check.py` rename sites 228, 339, 427, 582 and docstring 153; 20 rows per baseline.
- Step order holds; step 1's ORDER.md-bytes invariant testable with `mk_stack`.

### Could not assess

- A new linked-stack helper must write ORDER.md with the real titles (`save` rewrites ORDER.md via `order_text`,
  `_task_cards.py:444`), else the "ORDER.md bytes unchanged" checks fail for the wrong reason (implementation note).
- Neighbouring script tests outside Scope (`test_not_checked.py` 104-111, `test_install_manifest.py`,
  `test_standalone.py`): no "seven" in them; settled by the end-of-run suite.
- A stale red witness in the freeze record (`test-freeze.json:10827`, `:10843`) names
  `lint_lists_a_rule_7_breach_and_fails_strict_where_a_clean_stack_passes`, not in the test file; whether
  `check-freeze.py` objects was not tested.
- The README does not literally allow a mechanical row rename plus a hand-merged baseline (258 precedent; decided).
- Odd form: >4300 digits (decided round 1). Skip/drop/default rules: no standing rule found for any (as round 1).

VERDICT: KILL-ASSUMPTIONS FOUND
