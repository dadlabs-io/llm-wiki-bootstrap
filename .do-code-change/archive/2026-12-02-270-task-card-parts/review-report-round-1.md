# Review report, round 1: 270-task-card-parts

Fixed point 4481c22 .. HEAD 0b2310f (merge-base 4481c22; working tree clean, no untracked files). 1,290 changed lines over 25 files, so one part per axis. No HIGH file, so the change-risk lens was not run. Both lenses were spawned as `code-reviewer-lens` with `run_in_background: false`. The harness returned launch notices anyway; I waited for each report and assembled after both arrived. Prescan was passed to the Standards lens (review ids, round/Q numbers, dates in Python comments and docstrings, width). Spec lens got plan.md (step 7 as amended: two cases), requirements.md, checkpoints.md, morning-review.md and doubt-log.md, with the instruction not to re-open recorded decisions.

## Standards

- [suggestion] S13 Long Function / G19 Missing explanatory variable: `scripts/_task_cards.py:583-596` (inside `render`). Quote: `elif parent_of(now, cards) is not None:` then `bigger = cards[parent_of(now, cards)]`.
  The four-branch NOW-line decision sits inline in `render`, which also builds both tables, and `parent_of(now, cards)` is called twice.
  Fix: `bigger_id = parent_of(now, cards)` once, and move the NOW branches into `def _now_line(stack, now, cards, index) -> str`, called as `out.append(_now_line(stack, now, cards, index))`.
- [nit] C1 plan and run labels in comments: `tests/scripts/test_task_cards.py:1361` `# --- step 2: rule 8`; `:1572` `# --- step 3: the Parts column`; `:1646` `# --- step 4: ...`; `:1762` `# --- step 5: ...`; `:1815` `# --- added after the hand mutation pass (survivors A1, A3, A4, S3)`; `:1898` the freeze-command note.
  These point at a plan and a mutation run the repo does not carry. (The prescan skips ids, round and Q numbers and dates; "step N" and "survivors A1..." were not obviously covered, so they are listed.)
  Fix: name each section by what it checks (`# --- rule 8: a part's bigger card`, `# --- the Parts column`, `# --- the two-level NOW line`, `# --- show <N> lists the parts`), move the survivor note to the commit message, and reword the argv note as "with test names on the command line, only those tests' lines print".
- [nit] C1 change history in a docstring: `scripts/_task_cards.py:548`, the `_card_head` docstring ends "...as the NOW line always wrote it."
  The clause records how the line used to read; git holds that.
  Fix: end the docstring at "never through `_cell`)."
- [nit] S2 Duplicated Code: `tests/skills/task-list/check.py:835-841` `_front_lines` repeats the splitter in `_card_fields` (`:110-115`).
  `_part_of_raw` needs quotes kept, which `_card_fields` strips, so only the splitter is shared.
  Fix: share one raw-lines helper only if the existing kind's helper may change; otherwise leave it with a one-line comment saying why. These lines were written by `eval-case-writer` and saved unchanged, so any fix goes back to that writer, not the editing session.

Unverified:
- Whether the new `check.py` code was written by `eval-case-writer`, as `tests/skills/README.md` requires. The diff does not show the author; PENDING.md and the run notes say it was.
- `tests/skills/README.md` was read only at lines 15-24 and 110-114.

Coverage (Standards): all 18 every-diff rules, the pasted when-touched sections and the Python rows were checked. `found`: S2 (check.py splitter), C1 (the comments above), S13/G19 (`render`). Every other row `clear`, each with its search recorded by the lens (R26: callers read for `parent_of`, `part_index`, `parts_progress`, `is_part_done`, `part_lines`, `_card_head`, `--part-of`; S7: Grep "seven" over scripts, skills, wiki-seed, seed, tests/scripts and templates left no stale task-rule count except the frozen test name and the deliberately untouched `_card_rules`). PY10 and PY11 `n/a` (standalone-script convention; no coverage claim), PY4-6 `n/a` (no async), Refactoring and Concurrency sections `n/a`. Language note: Python has a section; Markdown and JSON were reviewed on the language-agnostic rules alone.

Well built: the NOW line and `show` parts logic have known-answer tests on both levels, every added function has a caller, and rule 8 is checked by an oracle that reads the card files without importing the script.

Checks made:
- I opened the diff files and the plan to confirm the helper names, the message forms and the `render` hunk the findings cite. All match the lens's quotes.

## Spec

- [suggestion] A dangling or blank link on a bigger card makes its valid parts fail rule 8, and the message misstates why.
  Intent: plan.md "Implementation Decisions", `parent_of` docstring: "one that itself has no `part_of` key"; rule 8 text: "must name another card that is not itself a part".
  Implemented: `scripts/_task_cards.py:316` `    if bigger is None or "part_of" in bigger.fields:`, with rule 8 at `scripts/_task_cards.py:449-451`. Card 3 holding `part_of: 99` makes card 5 (`part_of: 3`) flagged as naming "a card that is itself a part", though 3 is not an effective part. A new `set 7 --part-of 3` is then refused by `save`, and 3's existing parts drop out of the Parts cell and NOW.
  Affected: a user with one bad hand-typed link on a bigger card. No step's failure list or test covers this shape (the chain tests use a valid middle card). This follows the plan's literal wording, so it is a design question for Mark, not a deviation. The implementer's doubt-log records only the `id: true`, duplicate-id, unparseable-target and message-dependence trade-offs; this cascade is not among them.
  Fix: decide whether a bigger card with a dangling key counts as "not a part" (`parent_of` could test the bigger card's effective link instead of the key), or reword the message so it names the cause.
- [nit] CHANGELOG overstates how a link is made. `CHANGELOG.md:17` says "a card is linked only by `--part-of`", but `scripts/_task_cards.py:313-317` accepts any hand-typed int `part_of` as a valid link and `check` prints `ok:`.
  Fix: "a card is linked with `--part-of` (a hand-typed `part_of:` is accepted when it names a valid bigger card, and listed by `check` otherwise)".
- [nit] The part-show eval row "the reply names the bigger card (#1)" cannot tell the old tree from the new. `tests/skills/task-list/check.py:959` `add(f"the reply names the bigger card (#{big})", bool(re.search(rf"#\s*{big}(?!\d)", reply)), ...)`: the old NOW line already names `#1`.
  The red-then-green claim for `part-show-both-levels` therefore rests on the parts-count row (line 961). This is eval-case-writer's code, saved unchanged, so a fix goes back to that writer.
  Fix: say so in the PENDING row, or require the `parts` wording next to `#1`.

Unverified:
- Test counts (346/346, hand mutation 42/43), the red-green run ids and costs in PENDING.md: no test was run in this review.
- `Card.text()` writes `part_of` after `links:`, and `save`'s ORDER.md rewrite keeps bytes on link or clear: `Card.text` and the `save` body were not read by the lens.
- Whether the "current part" row (`check.py:963`) passes on the old tree: depends on a model's reply text.

Coverage (Spec):

| Item | Verdict | Search |
|---|---|---|
| Step 1 (`--part-of`, `_apply`) | clear | `wiki-tasks.py:212-220`, fields group on add and set; tests in the diff |
| Step 2 (rule 8, `parent_of`, ok line, lint line) | clear | `_task_cards.py:308-318, 448-451`; `wiki-tasks.py:301`; `wiki-lint-mechanical.py:988` |
| Step 3 (Parts column, `part_index`, `is_part_done`, `parts_progress`) | clear | `_task_cards.py:379-390, 92-96`, `render` |
| Step 4 (two-level NOW, `_card_head`) | clear | `render` branches against the spec shapes |
| Step 5 (`part_lines`, show branch) | clear | `part_lines`; show branch |
| Step 6 (docs, inventory, CHANGELOG) | found | CHANGELOG:17 nit; Grep "seven" in Scope files leaves only `_card_rules` and the old baseline rows, as the plan allows |
| Step 7 amended (two cases, two kinds, seed, baselines, PENDING) | found | `check.py:959` nit; fixture verified (done 1 of 3, current #3, bigger #1); baselines additions only |
| Invariants (old rules, #101 guard, breach on disk, NOW prefix, no card migrated, `done` unchanged, `now()` and hook untouched, lint clean line) | clear | diff of `check()` adds only rule 8; `save`, `done` and `now()` not in the diff |
| Invariant: ORDER.md bytes unchanged on link or clear | unverified | see Unverified |
| Decisions 1, 2, 3, 5, 6, 7 | clear | as the step rows |
| Decision 4 (two-level NOW) | found | the cascade suggestion above |
| Exclusions | clear | diff file list; no size warning, reorder or hook change |

Well built: the two-level NOW, the Parts column and rule 8 each go through one helper (`parent_of`, `part_index`), and the exact message, ok and lint strings in the plan are matched character for character.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_task_cards.py` | MEDIUM (business logic, new rule, new views) | 1 | in full | in full | not run |
| `scripts/wiki-tasks.py` | MEDIUM (new public CLI flag) | 1 | in full | in full | not run |
| `scripts/wiki-lint-mechanical.py` | LOW (one string) | 1 | in full | in full | not run |
| `tests/scripts/test_task_cards.py` | LOW | 1 | in full | in full | not run |
| `tests/skills/task-list/check.py`, `cases.json`, both baselines | LOW | 1 | in full | in full | not run |
| `tests/skills/task-list/fixtures/card-project-parts/*` (7 files) | LOW | 1 | in full | in full | not run |
| `tests/skills/PENDING.md` | LOW | 1 | in full | in full | not run |
| `skills/task-list/SKILL.md`, `skills/task-list/wiki-seed/task-list.md`, `skills/wiki-lint/SKILL.md`, `skills/wiki-lint/wiki-seed/wiki-lint.md` | LOW (docs) | 1 | in full | in full | not run |
| `wiki-seed/commands.md`, `llm-wiki.md`, `user-guide.md`, `INSTALL-INVENTORY.md`, `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | not run |

No high-risk file (no auth, authz, token, crypto, payment, external call, data migration or removed validation); the change-risk lens was not run.

## Summary

Standards: 4 findings (1 suggestion, 3 nits; the worst is the inline NOW branching in `render`). Spec: 3 findings (1 suggestion, 2 nits; the worst is the dangling-key cascade through `parent_of`). Change risk: not run. needs-a-human: 0. Both eval-suite findings (S2 in `check.py`, the `check.py:959` row) would go back to `eval-case-writer`. No test was run in this review. Advise acting on the Spec suggestion, since it is a decision about behavior, and on the Standards suggestion.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
