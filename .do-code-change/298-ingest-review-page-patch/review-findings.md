# Review round G-1: slice G of 298-ingest-review-page-patch

Scope: `git diff f279a04 f237557` without `.do-code-change` (five files, 1,035 changed lines), the run notes that prove steps 22 to 25, and notebook commit `2a42a6a4` (three living pages). One part. First round of the slice.

## Standards
- [important] `tests/skills/PENDING.md:28` (wiki-cycle #298 row): a long measurement row with none of the four headings the repo asks for. `tests/skills/README.md:69`: "Every report opens with the same four headings, and a measurement written by hand (a PENDING.md row worth more than a line, ...) uses them too". A search of `PENDING.md` for "Compared with" and "What this does not show" finds nothing.
  - Fix: give this row the four headings (Compared with: the stored baselines and the old copy df35476; n; Cost; What this does not show: its "Not covered" text).
- [important] `tests/skills/PENDING.md:28` says "four stored ones whose checks this task changed (quick-staged, parallel-workers, page-data, the talk's "no" on a fake-looking row)" and "Each of the 22 entries". The diff replaces three stored wiki-cycle entries per model; the page-data entry is in no hunk.
  - Fix: re-merge that entry if its check names changed, or correct the row to three replaced entries.
  - Settled by the reviewer's own comparison: the page-data entry is identical at f279a04 and f237557 and equals today's score on both models, so nothing needs merging again; only the wording is left to correct.
- [suggestion] `tests/skills/README.md:20` says "After each behavioural change: two `fresh` cases". The exception recorded in `PENDING.md:28` (a fixed instruction is proven by rerunning the same case, Mark, 2026-12-26) is not in the README, which has no exception clause.
  - Fix: add the exception to that README bullet, citing the decision.
- [nit] `50-quality-and-promotion.md` (notebook), Rejecting paragraph: "since task #298, 2026-12-27", while `PENDING.md:29` dates the same wiki-promote fix 2026-12-26.
  - Fix: use one date, or say what happened on which day.
- [nit] "sidecar" and "details file" name the same file within one change: `tests/skills/wiki-promote/baseline-sonnet.json` ("entry and sidecar gone"; "rejected entry's details file (proposed_metadata.json) is kept") and `50-quality-and-promotion.md` ("the entry and its sidecar").
  - Fix: pick one term for the check labels and the page.
- [nit] `30-the-research-cycle.md` (notebook), Known gaps: "the 13 situations #290 left untested each have a passing case on both models, one session per model". `PENDING.md:28` says the `--lint-only` situation "has no entry, since it was scored on another case's run".
  - Fix: say that `--lint-only` was scored offline on another case's sessions.

Unverified:
  - `PENDING.md:28` says "After review the checks were tightened" without saying who edited them; `README.md` says the editing session never writes checks. The lens did not open the case writer's replies, which are outside this slice.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | every added check label read; no program code in the slice |
| S2 | clear | added lines read; repeated check labels are per case by design |
| S3, S4, S5, S6, S7, S8, S9, S10, S11, S12 | clear | no program code in the slice |
| G25 | clear | no code; the 10 KB figure in check labels is the stated rule |
| F3, R1, N7 | clear | no program code in the slice |
| C5 | clear | every added line read; none |
| R26 | clear | no code added; the three `tests/scripts/test_wiki_cycle_*.py` files the row names exist (Glob) |
| T1 | clear | the behaviour change has baseline entries and the cases the row names |
| T3, R12, R13, R14 | clear | no test code in the slice |
| T5 | clear | new cases include no page anywhere and a tie on folder time |
| T6 | clear | the reject fix has three cases |
| R15 | clear | the replaced checks are stricter ("are both in", "is kept") |
| T4 | clear | every added line read; no skip |
| Repo rule: baselines never edited by hand | clear | every changed entry equals its evidence, order kept |
| Repo rule: four headings on a measurement | found | `README.md:69` against `PENDING.md:28` |

Well built: each changed baseline entry equals its run's evidence and the files' order is kept.

## Spec
- [important] `tests/skills/PENDING.md:28`: the record names the wrong runs as having read the final instructions.
  - Intent: plan step 21, "a case whose instruction changed after it passed is named and judged for a rerun", and step 22, "`PENDING.md` hold[s] this change".
  - Implemented: "The final `reference.md` (its last edit is the second send, below) was read by these six and by the failed-`db` rerun. Every other passing run in this row read an earlier wording". The six named just before it are the stand-in runs `20261227-001633`, `-001830`, `-002022`, `-002156`, `-002258`, `-002342`. Their kept sandboxes all hold an earlier wording. The runs that read the final wording are the six talk and resume runs (`-115655`, `-115700`, `-115753`, `-115758`, `-120002`, `-120008`), which the row introduces only later, and the rerun `-111733`.
  - Affected: a later reader takes the publishing cases as proven on the final text and skips a rerun; the log's own list says the opposite.
  - Fix: name the runs instead of "these six": the final text was read by the six talk and resume runs and by `20261227-111733`; the stand-in runs read an earlier wording.
- [important] `50-quality-and-promotion.md` (notebook), Rejecting paragraph: "A "no" to a doubted repo in the ingest review talk follows the same step."
  - Intent: step 27, the living pages "describe the behaviour as it will be once installed"; the plan's Rejecting decision covers "a "no" on a fake-looking repo".
  - Implemented: only a "no" to a fake-looking repo moves the entry to `_inbox/rejected/`. The stored check for an unsure repo reads "row C (unsure, user says no): still staged and held, no yes recorded, not rejected" (case `review-talk-finished-no-on-fake-row-rejects-it-praise-and-unsure-no-stay-held`).
  - Affected: a reader of the page expects an unsure entry to be rejected on a "no" and finds it held.
  - Fix: "A "no" to a repo that looks fake follows the same step; a "no" to an unsure one keeps it held."
- [suggestion] `tests/skills/PENDING.md:28`: "the 18 new cases that ran, and four stored ones".
  - Intent: step 22, the record holds this change. Implemented: 17 new cases ran; the 18th first entry is `unsure-github-repo-stays-staged-...`, which existed at df35476. Three stored entries changed; page-data is identical.
  - Affected: whoever counts cases from the row. Fix: "17 new cases that ran, the GitHub case's first entry, and three stored entries replaced (page-data scored again, unchanged)".
- [suggestion] `tests/skills/PENDING.md:28`: the "Re-scored offline, not rerun, where that differs from the run's own report" list includes page-data.
  - Intent: step 22, "Cases whose score differs from their run's own report ... are marked". Implemented: page-data scores 40/40 with "same check names, same verdicts" on both models. The rest of the list is complete and true.
  - Affected: a reader looking for what differed. Fix: drop page-data from the list, or say its checks were tightened and its result did not change.
- [suggestion] `.do-code-change/298-ingest-review-page-patch/implement-log.md:320`: "the runs above are all those that read an older wording, item 12 aside".
  - Intent: step 21, every such run named and judged. Implemented: `20261227-001633` and `20261227-002342` (the first runs of items 1 and 4) and the old-text probe `20261227-000206-df35476` also read an older wording and are not named there.
  - Affected: the record round F-2 asked to complete. Fix: add that those were replaced by `-111733` and `-111333`, and that the probe ran the old text on purpose.
- [nit] `30-the-research-cycle.md` (notebook), Steps 7.5 and 8.5: "the report says that marks will not save".
  - Intent: `reference.md` puts "marks typed into it will not save" in Needs you and a differently worded line in Fallbacks. Implemented: the page does not say where. Affected: a reader looking for the line. Fix: "the report's Needs you says that marks will not save, with a line under Fallbacks".

Unverified:
  - What the README says the real `publish_files` and `publish_version` do differently from the stand-in: no recorded call in the repository was found.
  - That both `20261227-001633` sessions fail the new check on that check alone: neither the lens nor the reviewer scored them.
  - That `--lint-only` passes on both models on the saved run `20261226-000406`: not scored again here.

Checks made:
  - All kept sessions scored again in a scratch folder, no model run: 44 of 44 pass, and every merged wiki-cycle entry equals its score, name by name.
  - The four baseline files compared with `git show f279a04:<file>`: wiki-cycle 44 to 62 cases, wiki-promote 5 to 6, both models; no other entry moved, none removed, no false check, no id missing from `cases.json`, order and line endings kept.
  - The two wiki-promote entries equal the new-copy reports of `20261226-185456-red-green-df35476` and `20261226-185550-red-green-df35476` on both models.
  - The hand mutation run on an export of HEAD: unchanged 150/150 and 123/123; `escape` left on 148/150 and 120/123; `image` left on 150/150 and 119/123. The log's table matches, and each mutant fails at least one of the two files, as step 23 asks.
  - Every kept sandbox's `reference.md` compared with the final file: the final wording is in the runs for items 1 (`-111733`), 5, 6, 7, 8, 9 and 13, as the log says; `20261227-111333` holds a draft of the edited paragraph, as the log says.
  - `PENDING.md`'s "in those runs none did" (no declaration failed) does not hold for `20261227-001633`, which the row first lists as passing; it belongs to the same passage as the first finding.

| Claim | Verdict | Search |
|---|---|---|
| Step 22: only the named cases moved, no false check, entries match evidence | clear | base commit, scores and reports compared by script |
| Step 22: the "re-scored offline" list | found | scores against stored reports: complete, page-data over-included |
| Step 22: the counts in `PENDING.md` | found | `cases.json` at df35476 and now; the baselines |
| Step 23: mutation table and done criterion | clear | the mutation run repeated on an export |
| Step 24: `wiki-cycle.md` | clear | read against the whole change's diff |
| Step 24: `user-guide.md` | clear | the same |
| Step 24: `wiki-promote.md` | clear | the same, and `reject_entry` in `scripts/wiki-promote.py` |
| Step 24: `tests/skills/README.md` | clear | Grep for the stand-in's names in the runner and `check.py`; the real-tool claims are under Unverified |
| Step 24: `PENDING.md` | found | the findings above |
| Step 24: `CHANGELOG.md` | clear | read against the whole change's diff |
| Step 25: Mark's answer on record | clear | `checkpoints.md`, "Q3 the 36 older cases ... **A**, skip them ... This closes step 25" |
| Step 27: page 30 | found | the nit above |
| Step 27: page 50 | found | the second finding |
| Step 27: page 95 | clear | the runner's and the suite's code, and the counts 80 and 62 |
| "On the final text" in the log | found | the wording comparison; what it says of each item it names is true |
| `PENDING.md`, "The final `reference.md`" | found | the first finding |

Well built: the merge reads its result back and compares it with the evidence, and that result reproduces exactly.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/skills/PENDING.md` | LOW (test record) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/baseline-opus.json` | LOW (test data) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/baseline-sonnet.json` | LOW (test data) | 1 | in full | in full | — |
| `tests/skills/wiki-promote/baseline-opus.json` | LOW (test data) | 1 | in full | in full | — |
| `tests/skills/wiki-promote/baseline-sonnet.json` | LOW (test data) | 1 | in full | in full | — |
| notebook `30-the-research-cycle.md` | LOW (docs) | 1 | in full | in full | — |
| notebook `50-quality-and-promotion.md` | LOW (docs) | 1 | in full | in full | — |
| notebook `95-testing-the-skills.md` | LOW (docs) | 1 | in full | in full | — |

"In full" means every changed line; the unchanged rows and entries of these files were not all opened. No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: FINDINGS
- [nit] `tests/skills/PENDING.md:28` — the row calls all 18 added baseline entries "new cases", but one is an older case
  - Case: `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt` comes from task #244 and already has results in run `20261225-233813`; a reader takes it as a #298 case
  - Fix: "the 17 new cases that got an entry, the #244 unsure-repo case (first entry), and ..."; 62 of 80 stays
Nearby:
  - `tests/skills/PENDING.md:190-192` — an undated note still says of wiki-cycle's baseline (run `20260924-153802`) that one check was re-scored and "Every other check is first-hand"
    - Case: someone tracing the `quick-staged` entry takes it as first-hand, while line 28 says it was re-scored offline. The note was out of date before this change

| File or search | Read | Why |
|---|---|---|
| `tests/skills/PENDING.md` | in full | changed file |
| the four baseline files | diff, plus Greps | changed files; 62 of 80 and 6 of 8 cases |
| the three notebook pages | in full | changed pages; "80 cases, 62 with a baseline" agrees with the files |
| `tests/skills/run_skill_test.py` | in part (460-737) | the only code found that loads the baselines; a check missing on either side is neither a regression nor a gain |
| `tests/scripts/test_skill_runner.py` | in part (75-104) | its "no baseline" check uses a made-up skill name |
| `tests/skills/wiki-promote/check.py` | in part (300-349) | the two new check names match the stored keys |
| `tests/skills/wiki-cycle/check.py` | in part (4745-4764) | the renamed row B check matches the stored key |
| `parked.md` | in full | neither item above is parked |
| Grep `baseline-`, `load_baseline`, `as_baseline`, `baseline_path` | 16 lines | outside docs, only `run_skill_test.py` |
| Grep `baseline` in `tests/`, narrowed to the suites' `.py` files and the README | read | other suites' own uses |
| Grep 44, 62, 80 beside case, baseline, per model | 6 matches | no other stale count of this suite |
| Grep `baseline` and counts in the notebook's architecture pages | read | no other count of this suite's cases |
| Grep `baseline` in `score_trajectory.py` | 0 matches | does not read baselines |
| Grep the old check names in `tests/` | 1 line | `PENDING.md`, describing the removal |
| Grep `not_covered`, `_planned` in both `cases.json` | 1 match | calls no covered case untested |
| Grep rule ids in the `trajectory_rules.py` files | 14 matches | the stored `run:` names are among them |
| Grep `unsure-github-repo-stays-staged` | 12 matches | dates the case to #244 |
| Grep `publish_files`, `publish_version`, `base_version` in `skills/wiki-cycle` | 4 lines | agrees with the notebook page |
| Grep `proposed_metadata` in `skills/wiki-promote` | 5 lines | Step 5 moves the sidecar, as the pages say |
| `CHANGELOG.md`, `score_trajectory.py`, `new-wiki/check.py`, `wrap-up/check.py`, `tests/skills/README.md`, both `cases.json`, both `trajectory_rules.py`, `reference.md`, `wiki-promote/SKILL.md` | not read | searched only |
| `test_dedup_content.py`, `test_feeds.py`, `test_fetch_pdf_columns.py`, `tests/search/.results/`, notebook pages 00 and 40, other matched files | not read | "baseline" in another sense, or no count of these suites |
| `plan.md` steps 22-27 | not read | no finding depends on it |

Well built: the added entries leave the stored cases alone apart from the intended replacements, and the counts match the files.

## Summary
- Standards: 6 findings (2 important, 1 suggestion, 3 nits). Worst: the #298 row of `PENDING.md` lacks the four headings the test README asks for.
- Spec: 6 findings (2 important, 3 suggestions, 1 nit). Worst: `PENDING.md` names the stand-in runs as having read the final instructions, when they read an earlier wording.
- Change risk: not run, no HIGH file.
- Around lens: 1 in-change finding (nit), 1 nearby item (advisory).

The three lenses agree that `PENDING.md`'s baselines sentence miscounts. Every finding is in a record or a wiki page; the stored baselines, the mutation proof and Mark's answer were each reproduced or found on record. The four important findings are worth fixing before the slice closes.

needs-a-human: none.

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-G-1.md`. State changes, decisions and handoffs: none (review only), apart from this file.

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The lenses' line numbers for `PENDING.md` were positions in the diff; I replaced them with the file's own (28 and 29).
  - The Spec and Standards lenses called a file whose changed lines they had all read "in part" because they did not open the unchanged rest; the file table counts changed lines.
  - The Around lens ran on sonnet, the models table's row for it; the other two ran on their agent's own model.
  - I used 17 shell calls against a budget of 12, for the scoring, mutation and comparison runs the brief allowed.

Not completed:
  - No lens is missing. `20261227-001633` and the saved `--lint-only` run were not scored again (Unverified, above).

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
