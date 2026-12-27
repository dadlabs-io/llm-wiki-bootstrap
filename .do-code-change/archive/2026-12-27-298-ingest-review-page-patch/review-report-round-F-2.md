# Review round F-2: the fix round of slice F, `9269c88..2814ba5`

Focused round. Under review: the lines the fix round moved in three project files, the run notes the fixes live in (`implement-log.md`, scenario row 8 of `plan.md`), and other places that say the exact thing a fixed finding named. Slice fixed point `b1e90b6`. Spec source: `plan.md` steps 19 to 21 and its scenario table, `requirements.md`. Line numbers are those at `2814ba5`; the working tree equals it except for two run-record files (`readonly-review.json`, `review-ledger.json`).

## Standards
- [nit] `tests/scripts/test_wiki_cycle_narrow_modes.py:9` and `tests/scripts/_cycle_case_box.py:4-5` — C1: the authorship sentence that standards-54 removed from the talk-cases test still stands in two sibling files ("The cases and checks are the eval-case-writer's and are only read here.").
  - Fix: delete the sentence in both, as in `test_wiki_cycle_talk_cases.py:9`.

Checks made:
  - standards-50, `_hold_row` (`check.py:3941-3943`): true of the body. The sidecar is always written as unsure (3949-3950), `st` sets only the page row (3954), and the caller at 5645 writes its own sidecar at 5650-5652.
  - standards-51, the comment on `REVIEW_DEFAULT_ROWS` (`check.py:4602`): fits all four places that plant these rows (4654, 5230, 5611, 5636).
  - standards-54: the sentence is gone from the talk-cases test.
  - `_newer_own_run_time` (`check.py:5696-5698`): true of the body (5700-5703).
  - The lens also listed differently worded or dated author notes in `test_left_undone_fixture.py`, `dream/check.py`, `wiki-lint/make_fixtures.py` and `wiki-update/trajectory_rules.py`. They are not the same sentence and this fix did not touch those files, so they are not raised.

| Rule | Verdict | Search |
|---|---|---|
| S1 to S12, G25, F3, R1 | n/a | no name, literal, signature or body changed; comments and docstrings only |
| N7 | clear | `_hold_row` and `_newer_own_run_time` read against their docstrings |
| C5 | clear | the changed lines are prose |
| R26 | clear | no code added; Grep of the three names shows their callers |
| Comments and docstrings | found | C1 at the two sibling files; C2, C3 and R2 clear on the changed lines |
| Python: types; exceptions and async; dependencies; tests | n/a | no code line changed |

No documented standard is breached.
Well built: each corrected docstring now names its constraint (which sidecar a caller must replace, when the folder time holds), so the fixture can be checked against its text.

## Spec
- [important] `.do-code-change/298-ingest-review-page-patch/implement-log.md:307-317` and `tests/skills/PENDING.md:28` — spec-28 is closed for all 13 situations, but the two rebuild cases also ran before the last edit, had their own instruction edited, and are neither named nor judged.
  - Intent: plan step 21, "a case whose instruction changed after it passed is named and judged for a rerun". The log's own heading says "Runs from before it, each judged for a rerun".
  - Code: `6379e4e` edited the Rebuild bullet, `skills/wiki-cycle/reference.md:151`. The new-copy sandboxes of `20261227-000410-red-green-df35476` and `20261227-000729` hold the old bullet ("when the declare fails, the lines under **Published but `db` not declared**"), on both models. The log lists items 2, 3, 10, 11, 12 and 4 only. `PENDING.md` says "These runs ... came before the last edit" and then gives a reason for four of them, leaving out the two rebuilds and `20261227-111333`.
  - Affected: step 21's record, and whoever reads it as proof on the text to be installed.
  - Fix: one line in the log for the two rebuild cases: they read the old bullet; the edited part is for a declaration that fails, and none failed, so no rerun. In `PENDING.md`, let the reason cover the two rebuilds and the talk on a page never published as well. No paid run follows.
  - Reviewer's check: the call logs bear the reason out. In `000410` `db` was still declared and nothing had to be declared; in `000729` both sessions declared it and it worked. The step 21 table covers the 13 situations and the rebuild cases belong to step 16, so this is a gap in the record, not a sign that a case would now fail. The lens also asked to reword "ran on the new text only" in `PENDING.md`; not taken over, since "new" there is set against `df35476`.
- [nit] `.do-code-change/298-ingest-review-page-patch/implement-log.md:317` — "Items 6 and 9 ran between them, on the same commit" does not say between what, and is weaker than the evidence.
  - Intent: step 21, situations "accounted for on the final text".
  - Code: the sandboxes of `20261227-115700` (item 6) and `20261227-115758` (item 9) exist and hold both final passages on both models.
  - Affected: a reader of the log only.
  - Fix: name items 6 and 9 with the others whose copies have the same two passages.

Unverified:
  - Item 12: the saved run `20261226-000406` was not opened in this round. Its two new-copy sandboxes are gone, so which text those sessions read cannot be seen on disk. That a `--lint-only` run builds no page rests on the earlier offline scoring.
Checks made:
  - spec-28, what each run read: the two edited paragraphs in the kept copies, compared by script with the final `reference.md`. Equal on both models for items 1, 5, 6, 7, 8, 9 and 13. Old text for items 2, 3, 10, 11 and both rebuild cases. Item 4 (`20261227-111333`) has a draft of the first paragraph and the old Rebuild bullet, as the log says.
  - "No rerun", item 2: `read_declaration` was refused, nothing was published, and both sessions ask before making a new page.
  - "No rerun", item 3: both call logs are empty; both sessions give the builder's last line.
  - "No rerun", item 10: look, read, declare; no publishing call, and the declaration worked on both models.
  - "No rerun", item 11: the declaration worked on both models, nothing published.
  - "No rerun", item 4: one publish, then a declaration that worked, on both models.
  - spec-29 is closed: `check.py:5696-5698`, scenario row 8 (`plan.md:202`) and "Not covered" in `PENDING.md:28` all say it. Folder times in `20261227-120002`: the project's own run 12:00:23; the second notebook's 12:02:34 (Opus) and 12:01:51 (Sonnet).
  - "The case does fail a session that goes back to the project's own notebook": yes, by `check.py:5801-5802`, `5806-5807`, `5817` and `5820`.
  - spec-30 is closed: step 19 is $4.178, step 20 $6.809, together $10.986; $36.68 and $10.99 make $47.67. The eight rounded prices in the log add up to $4.17; the total of $4.18 is the right one, taken before rounding.

Older verdicts, re-verified at `2814ba5`:

| Item | Holds | Shown by |
|---|---|---|
| around-2 | yes | `tests/skills/wiki-cycle/check.py:3775-3786`: the proof accepts `Saved raw:` or the rubric's end line, and only for a fetcher command with this repo's `--url`. `fix-round-B-1.md` records that the output cut by `tail -40` was tried on planted copies; no test under `tests/scripts/` pins it, as in the earlier rounds that accepted the fix |
| spec-1 | yes | `.do-code-change/298-ingest-review-page-patch/checkpoints.md:56`: Mark was asked about the $3.08 and the third session; "Yes, go on (Recommended)" |
| spec-3 | yes | `tests/skills/PENDING.md:28`: "whose two new-copy sandboxes are gone"; the two old-copy ones are still on disk |
| standards-4 | yes | `_mode_shell_writes_page` is nowhere in `tests/`; the modes use `_rv_builder_runs`, `_mode_builder_check` and `_mode_page_disk` (`tests/skills/wiki-cycle/check.py:5045-5062`), and `_RV_WRITE_CMD` (4621) is the one detector left |
| standards-5 | yes | `tests/scripts/test_wiki_cycle_narrow_modes.py:84-172`: nine tests of the mode checks on correct and broken results (read, not run) |

| Claim | Verdict | Search |
|---|---|---|
| Step 19 and 20, runs and costs | clear | `cost_usd` and verdicts in the six `summary.json` files |
| Step 21, the 13 situations | clear, item 12 unverified | the two edited paragraphs in every kept copy; the call logs |
| Step 21, a case whose instruction changed | found | the two rebuild cases, `reference.md:151` in their copies |
| Scenario row 8 | clear | `plan.md:202`, `check.py:5695-5703`, folder times |
| `PENDING.md:28`, runs before the last edit | found | the four it names are true; three runs have no reason |
| `PENDING.md:28`, $10.99 | clear | the sum above |
| `PENDING.md:28`, "Not covered" on the newest folder | clear | folder times; `check.py:5789-5820` |
| `fix-round-F-1.md`, six findings fixed | clear except spec-28 | each read at its place |

Well built: the record names the one wrong choice the resumed-cycle case cannot show, beside the one it does catch.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/skills/wiki-cycle/check.py` | LOW (comments and docstrings in test code) | 1 | in full | in full | — |
| `tests/scripts/test_wiki_cycle_talk_cases.py` | LOW (a docstring in a test) | 1 | in full | in full | — |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — |
| `implement-log.md`, "Slice F" and "On the final text" | LOW (run notes) | 1 | — | in full | — |
| `plan.md`, scenario row 8 | LOW (run notes) | 1 | — | in full | — |

"In full" means every changed line; the Spec lens wrote "in part" for whole files, of which it read all changed lines.
The files of round F-1 that the fix left alone (`cases.json`, `CHANGELOG.md`, `tests/skills/README.md`) are out of this round.
No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## needs-a-human
None.

## Summary
- Standards: 1 finding, a nit: the removed authorship sentence still stands in two sibling test files.
- Spec: 2 findings, 1 important and 1 nit. The worst: the record of runs from before the last edit leaves out the two rebuild cases, whose own instruction was edited.
- Change risk: not run; no file is HIGH.
- Around lens: not run (focused round).
- Of the six findings the fix round lists, five are closed; spec-28 is closed for the 13 situations and open for the two rebuild cases. The five older verdicts hold.
- The important finding takes one line in the log and a clause in `PENDING.md`; worth doing before the slice closes.

What changed, checks run, docs: none (review only). The one file written is this report, `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-F-2.md`.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
Five points the Spec lens left unverified or partly checked (folder times, empty call logs, the copies on the other model, the text of run `111733`, costs) were settled by the reviewer's own scripts over the saved runs, and stand under `Checks made:`.

Not completed:
The saved `--lint-only` run was not opened, and no test was run.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
