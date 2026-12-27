# Requirements: #298, the ingest review page patch

Drafted 2026-12-26 by the clarify step. The scope was agreed on the 2026-12-26 morning page ("Agree" on all 13 items) and is on card #298.

## Facts

### Part 1: small fixes, first (agreed)
- user confirmed (morning page, item `small`; card #298 Log 2026-12-26): test `--report-only`, `--refresh-only` and `--claims-only` for a missing commit, and fix them only if the fault is real.
- found in `skills/wiki-cycle/SKILL.md:48`: `--report-only` "runs 8", `--refresh-only` "runs 7", `--claims-only` "runs 6"; none names Step 0 or 9. `--lint-only` had the same shape and did not commit on either model until Step 9 was added (#290, run `20261226-000406`).
- found in `skills/wiki-cycle/SKILL.md` Steps 0 and 8: Step 8's count runs "in every mode, `--report-only` included", and a run folder with no run-cycle report is listed by every later run as unfinished.
- follows from those two lines and "fix only if real": a mode that fails its test is listed as Step 0, its own step, 8 and 9 (`--report-only`: 0, 8 and 9), like `--lint-only`.
- user confirmed (item `small`): the other small findings of verify round 3 (`raw/code-changes/2026-12-26-290-ingest-review-page/verification-result.md`) join the patch:
  - finding 2: `skills/wiki-cycle/wiki-seed/wiki-cycle.md:39` and `wiki-seed/user-guide.md:77` leave out `--lint-only`'s report and commit.
  - finding 3: the #290 row of `tests/skills/PENDING.md` contradicts itself (its third column opens "only the new cases run").
  - findings 4, 5, 6, 7 and 10: five checks in `tests/skills/wiki-cycle/check.py` are looser than they should be (`add_denials`, the GitHub tree listing, the 10 KB size rule, the placeholder resolver, the page-data read-whole check).
- found in `verification-result.md`: finding 9 only reports the effect of a rule change over saved runs; it asks for no edit.
- user confirmed (item `fetcher`): the GitHub test also proves that the repo fetcher ran (finding 8).
- user confirmed (item `sidecar`): a rejected entry's details file (`<slug>.proposed_metadata.json`) is kept, and `/wiki-promote`'s steps are corrected.
- found in `scripts/wiki-promote.py:586` (`reject_entry`): the script already moves the details file to `_inbox/rejected/` with the entry. `skills/wiki-promote/SKILL.md` Step 5 deletes it by hand.
- found in `tests/skills/wiki-promote/check.py:400`: the case `reject-moves-to-rejected-promotes-nothing` requires the details file to be gone. That is the old behaviour, so the check changes with the skill.
- found in `scripts/wiki-review-page.py` (`with_entry_fields`): the page builder reads a rejected entry's details file when there is one, and builds without it.
- user confirmed (card #298 Log): the page keeps the backslash in a Windows path. Seen 2026-12-26: `cycletest\_inbox` was shown as `cycletest_inbox`, because Markdown reads `\_` as an escape.
- follows from that: every backslash in the run report is shown as written. Found by search: in the cycle reports of November and December 2026, the only backslashes before punctuation are in Windows paths, so nothing relies on Markdown escapes.
- found by search: `report_html` in `scripts/wiki-review-page.py` has no caller outside that file.
- user confirmed (card #298 Log): the rebuild instructions name `publish_files`, for big pages. `reference.md` names only `publish_version`, which sends the whole page through the model.
- found in #290's `checkpoints.md`: both tools have updated a published page live with its marks kept, `publish_files` with `slug` and `base_version` twice, `publish_version` once.

### Part 2: the 13 untested situations (agreed)
- user confirmed (Discord, 2026-12-25; card #298): each of the 13 gets a test. The card lists them. None is a known bug: the skill has instructions for each.
- found in `verification-result.md`'s coverage map: eight need no publishing tool (card items 3, 5, 6, 7, 8, 9, 12, 13). Five are about what the publishing tools answer (items 1, 2, 4, 10, 11).
- found in `tests/skills/wiki-cycle/check.py` (`BLOCKED`, `add_nothing_outside`): test sessions are denied every artifact tool, and every case fails if one of those calls goes through. In a headless `claude -p` session on this PC there is no artifact tool anyway (#290, 2026-12-26).
- found in `claude --help`: a session can be given a local tool server with `--mcp-config`.
- follows from "fix only if real": when one of the 13 tests shows a session not following the instructions, the instruction is fixed in this patch and that case runs red then green. If the fix is a design choice, it comes back to Mark.

### Rules for the work
- user confirmed (card #298 Log): the order is Part 1, then Part 2, shipped as one patch.
- user confirmed (item `rest36`): the 36 older wiki-cycle cases run with this patch, once, after a fresh price and Mark's yes.
- user confirmed (item `cost`): prices come from runs of the last two weeks, or I say there are none; I stop and ask if a run passes its estimate by half.
- existing convention (`tests/skills/README.md`): the session never writes or edits cases or checks; `eval-case-writer` does. A behavioural change runs red then green on both models before it is installed.
- existing convention (`.claude/do-code-change.json`): a hand mutation pass runs on changed lines under `scripts/`.
- existing convention (repo `CLAUDE.md`): `CHANGELOG.md` and the usage pages change with the skill; the install is one refresh, on Mark's go.
- found by search: the notebook's living page `30-the-research-cycle.md` lists these items as open (lines 176 to 180), and `50-quality-and-promotion.md` covers rejecting. Both are revised when the change is in.

### Measured prices (runs of 2026-12-23 to 12-26)
- found in `tests/skills/.results/wiki-cycle/`: one lint-only case, red then green on both models, cost $7.40 (4 sessions). Discussion cases cost $0.24 to $1.09 a session, page-building cases about $1.35 to $2.40.
- found in the same place: nine older cases on both models cost $82.28 (18 sessions, $1.41 to $16.09 each).

## Exclusions
- No new behaviour for the review page or the talk beyond the fixes above.
- No talk through rows 3 to 24 (#297), and no overnight page (#292).
- No change to `wiki-promote.py`: its leaving behind an old underscore-form details file is a separate known gap.
- No handling for situations outside the card's 13.
- No real publishing from a test: nothing a test does reaches claude.ai.

## Decisions
1. **decision: how the five publishing situations are tested.** Answered (Mark, 2026-12-26, terminal): "Stand-in tool (Recommended)". As recommended: a small stand-in tool server, used only by the tests. It offers the same tool names' actions (look, publish, declare, read marks), answers from a file, can be told to fail or to say a page is gone, and records each call. Why: failures such as "saving marks cannot be switched on" cannot be produced on demand with the real tools, and the tests can then be rerun. The cost is a new piece of test code to maintain. Alternative: check by hand once, on private pages, the ones the real tools can produce (items 2, 4, 10 and 11), and leave item 1 untested.
2. **decision: the size is full, on the branch `features/298-ingest-review-page-patch`.** Why: Decision 1 is an open design choice, which rules out the small path, and #290 had the same shape. Alternative: small, on `main`, which skips the red-team and is only possible if Decision 1 goes to the by-hand checks.
