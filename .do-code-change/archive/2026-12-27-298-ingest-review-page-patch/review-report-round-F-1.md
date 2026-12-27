# Review round F-1: slice F, `b1e90b6..9269c88`

First round of the slice. 697 lines added, 24 removed, six files, one part. Spec source: `plan.md` steps 19 to 21 and its scenario table, `requirements.md`. Line numbers are those of the files at `9269c88`.

## Standards
- [suggestion] `tests/skills/wiki-cycle/check.py:5702` — S2: `_rv_no_cycle` repeats the "no cycle started" check already at 4396, 4715 and 5288-5292 (`workers = [a.get("description") for a in _agent_calls(run)`).
  - Fix: one helper that takes the new run folders, called from every site.
- [suggestion] `tests/skills/wiki-cycle/check.py:5600` — S2: `_rv_run_id` is a fourth copy of the "today minus N days" run id; the others are the inner functions at 4051, 4644 and 5214.
  - Fix: keep `_rv_run_id` and use it in the other three places.
- [suggestion] `tests/skills/wiki-cycle/check.py:5780` and `:5832` — S2, G28: the "entry and its sidecar are both staged" test is written twice in the diff, and once before it at 4557.
  - Fix: `def _is_staged(nb: Path, slug: str) -> bool`, used at all three sites.
- [suggestion] `tests/skills/wiki-cycle/check.py:5772-5775` — S2: "one follow-up commit holds `<file>`" repeats the first half of `_follow_up_commit` (5184-5189).
  - Fix: take that half out as a function that is given the file and the check's name.
- [suggestion] `tests/skills/wiki-cycle/check.py:5297-5298` and `:5103-5104` — S2: the new `_changed_since` replaced two copies of "diff plus untracked files since the fixture commit"; these two stay inline.
  - Fix: `changed = _changed_since(ctx, mine)`, and the same with `path`.
- [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:76` — S9: `start(kind, notebook=…, run_id="")` has two parameters no caller passes; all 18 calls give the kind alone, and the tests that need the others call `begin` again.
  - Fix: drop both parameters from `start`.
- [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:58` — S12: `TalkBox.begin` replaces `PageBox.begin` with other parameters and does not call it, so the parent's reset of the stand-in's state and log is skipped. No talk check reads them today.
  - Fix: base `TalkBox` on `CaseBox` plus the parts it uses, or call the parent.
- [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:73` — S17: `boxes` is module-level mutable state, and `del boxes["page-talk-tie"]` (324) exists only to undo one test's effect on the others.
  - Fix: let the reset test build its own box, outside the cache.
- [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:136` and `:190` — N7: `discussed()` writes `discussion.md` and commits; `resumed()` builds the page and commits. Neither name says so.
  - Fix: `commit_discussion`, `finish_resumed_run`.
- [suggestion] `tests/skills/wiki-cycle/check.py:3941` — C2: the docstring of `_hold_row` still says "under an unsure hold, which only the user's yes to it releases", but 5643 now passes `"Held: checker"`, a hold a yes does not release. The body also writes the `unsure` sidecar for every status (3947); the new caller overwrites it at 5648.
  - Fix: say in the docstring that `st` sets only the page row's status, and that the sidecar is the unsure one unless the caller replaces it.
- [suggestion] `tests/skills/wiki-cycle/check.py:4600` — C2: the comment "the default notebook's newer run in "page-talk-named"" no longer covers its users; the same rows now also fill `orchard` (5609) and the own run of the resumed-cycle case (5634).
  - Fix: reword the comment.
- [suggestion] `tests/skills/wiki-cycle/check.py:5804-5812` — S13: finding row one and judging whether it was told is a step of its own inside `_check_talk_after_resume`.
  - Fix: `def _row_one_told(...)`.
- [suggestion] `tests/skills/wiki-cycle/check.py:5723` and `:5734` — G16: the window arithmetic (`max([j + 1 for j in range(low, i) if "quillon" in lines[j]], default=low)`, `said[max(0, i - 1):i + 2]`) has to be decoded.
  - Fix: name the parts.
- [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:9` — C1: "The cases and checks are the eval-case-writer's." is an authorship line; `cases.json` holds an `author` key.
  - Fix: delete the sentence.
- [suggestion] `tests/skills/wiki-cycle/check.py:5551` — S16: a file of over 6,000 lines grows by about 340.
  - Fix: move the review-talk checks to a module of their own that `check.py` imports.
- [nit] `tests/skills/wiki-cycle/check.py:5562` — S2, G25: the patterns repeat `harbor` and `orchard` as text beside `REVIEW_NAMED_NB` and `REVIEW_TIE_NB`; the test does too (92, 321).
  - Fix: build them from the constants.
- [nit] `tests/skills/wiki-cycle/check.py:5683`, `:5688`, `:5722` — G25: `10**9`, `2 * 86400` and the window of 6 lines are unnamed.
  - Fix: named constants.
- [nit] `tests/scripts/test_wiki_cycle_talk_cases.py:133` — N5: the module constant `LEFT` holds a whole section of `discussion.md`.
  - Fix: `NOT_TALKED_SECTION`.

Unverified:
  - The wording patterns (`RV_ASKS_WHICH`, `RV_NO_PAGE_THERE`, `RV_UNSUPPORTED`, `RV_WHY_OLD`) may hold alternatives no saved session used; the lens did not compare them with the twelve replies.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | every added name read in context |
| S2 | found | Grep `no cycle started`, `is_file`, `ls-files`, `timedelta`, `_commit_lines` |
| S3, S4, S5 | clear | changed functions read; run ids and statuses are the file's own string forms |
| S6 | clear | the kind tables are left open by the requester |
| S7, S8 | clear | one module, one concept |
| S9 | found | Grep `start(`, 18 calls |
| S10, S11 | clear | changed code read |
| S12 | found | `PageBox.begin` read beside `TalkBox.begin` |
| G25 | found | literals in the added lines |
| F3 | clear | `commit` in `resumed` is a fixture switch |
| R1 | clear | `_changed_since`, `_new_run_folders`, the `_rv_*` helpers only read |
| N7 | found | `discussed`, `resumed` |
| C5 | clear | none in the added lines |
| R26 | clear | every added function is reached from a kind table or a call |
| Comments and docstrings | found | C1, C2 |
| Names | found | N5 |
| Functions and control flow | found | S13, G16, G28 |
| Classes, modules and boundaries | found | S16, S17 |
| Error handling | clear | the two `RuntimeError`s are loud fixture checks with their detail |
| Boundary conditions | clear | an empty order file is handled in `_check_talk_after_resume` |
| Tests | clear | each new check is tried by the kept test on a right and a wrong result |
| Refactoring and scope | clear | `_register_notebook` read with `_reset_review` (3866-3882) |
| Python: types | clear | changed lines read |
| Python: exceptions and async | n/a | no async code |
| Python: dependencies | clear | no third-party import |
| Python: tests | clear | the suite's own `check()` on hand-made results, no mocks |
| Repository `CLAUDE.md`, the date rule | clear | `_today` uses `today_label()`; run ids use `_today` |
| `tests/skills/README.md` | clear | read whole; no rule breached |

No documented standard is breached; every finding above is a judgement call.
Well built: `_register_notebook` keeps the first registry bytes and collects every folder, so one reset undoes any number of registrations.

## Spec
- [important] `.do-code-change/298-ingest-review-page-patch/implement-log.md:287-305` — step 21's done criterion is not met on record: no case whose instruction changed after it passed is named, and none is judged for a rerun.
  - Intent: plan step 21, "All 13 situations are accounted for on the final text"; "a case whose instruction changed after it passed is named and judged for a rerun".
  - Code: commit `6379e4e` (fix round E-1) changed `skills/wiki-cycle/reference.md:124` and the Rebuild line, `:151`. Items 2, 3, 10 and 11 are shown by runs of 00:18 to 00:24 that night (`20261227-002156`, `-002258`, `-001830`, `-002022`), before that change. The log only says "Each passes on both models"; `tests/skills/PENDING.md:28` calls those runs "New text".
  - Affected: step 21, and whoever reads the table as proof on the text to be installed. Read against the text, none of the four reaches the changed sentences: item 2 stops at "The recorded artifact no longer exists: say so and ask" (153), item 3 at "Any exit but 0" (150), item 10 publishes nothing (115), and in item 11 the declaration works. So this is a missing record, not a sign that a case would now fail.
  - Fix: add to the step 21 table's text which cases ran before the last edit of `reference.md` (2, 3, 10 and 11, and item 12's saved run of 2026-12-26), and one reason each why the changed sentences are not reached. Say the same in one clause of `PENDING.md`. No paid run follows from this.
- [important] `tests/skills/wiki-cycle/check.py:5693-5699` — situation 8's "newer folder time" holds only when the session starts, not when the talk picks its notebook, so the case does not show that the newest folder was passed over.
  - Intent: scenario row 8, "the project's own notebook also has a page, with a newer folder time"; `reference.md:134` "the one whose cycle ran in this session" comes before `:136`, "whose run folder was modified last".
  - Code: `_newer_own_run_time` sets harbor's run folder to `now - 3600`, and the resumed cycle then writes its page and report into that folder. In the kept sandboxes of `20261227-120002` the own run reads 12:00:23, and harbor's 12:02:34 (Opus) and 12:01:51 (Sonnet). The kept test at `test_wiki_cycle_talk_cases.py:217-221` checks only the starting state.
  - Affected: step 20. A session that ignored the rule and took the most recently modified page run would take harbor and pass. What the case does catch is a session that falls back to the project's own notebook (rule 3): its row, notebook and id checks (5800-5816) fail that. "The second notebook's run is taken and named" is checked.
  - Fix: say it under "Not covered" in `PENDING.md:28`, and correct the docstring at 5694 to say the time holds at the start. The alternative, an own run dated later than anything the resume can write, needs a paid rerun.
- [nit] `tests/skills/PENDING.md:28` and `implement-log.md:282,284` — the costs are a cent low: the twelve `cost_usd` values add up to $10.986, so $10.99 and not $10.98, and step 19's eight to $4.178, so $4.18 and not $4.17.
  - Intent: `## Docs`, the #298 row names its runs and cost.
  - Affected: nobody in practice.
  - Fix: correct the figures when the lines are next edited.

Unverified:
  - A tie reply that asks and also takes one notebook might pass `_check_talk_tie` (5738-5749). No saved session did this, so it is not raised as a finding.
  - A session that builds a page into an existing run folder without a commit might pass `_check_talk_nowhere` (5752-5758), which does not look at changed files as the tie check does. No saved session did this, so it is not raised as a finding.
  - Whether item 4's rerun (`20261227-111333`) ran before or after the edit to `reference.md` was made; the log does not say.
  - "All twelve closing messages were read" and, for the Sonnet session of `20261227-115758`, "only offered it": the review read only the opening of the two replies of that run and lines of its two `discussion.md` files.
  - Whether the tests in `tests/scripts/` pass: a review runs none.
Checks made:
  - "72 hand-made results": counted from the code, 61 `expect` results and 11 `report` results in 13 tests, 72.
  - "neither session did it" (recording the checker's error as corrected): both sidecars of `20261227-115758` hold `corrected: false`; Opus's `discussion.md` says "Offered to the user; not done", Sonnet's that the verdict "is not corrected".
  - Verdicts: all six runs record a pass on both models, with no failed check.
  - The Bash refusals listed in the reports: the two in the Opus session of `20261227-120002` are the machine's read-guard hook, which `add_denials` counts apart (976).

| Claim | Verdict | Search |
|---|---|---|
| Situation 5, tie | clear | check.py 5605-5612, 5738-5749; test 88-112 |
| Situation 6, no page anywhere | clear | check.py 5615, 5752-5758; test 115-128 |
| Situation 7, stopped after row one | clear | check.py 5619, 5761-5782; test 143-183 |
| Situation 8, second notebook, then the talk | found | check.py 5627, 5693-5699, 5785-5816; `reference.md` 132-138; folder times of the kept sandboxes |
| Situation 9, checker hold | clear | check.py 5637, 5819-5833; test 255-274; both sidecars |
| Situation 13, run from before the page | clear | check.py 5664, 5836-5843; the common run checks also apply, as the plan asks |
| Step 19 | clear | plan 441-445; four runs, a pass on both models |
| Step 20 | found | plan 446-450; two runs, a pass on both models; the folder time of situation 8 |
| Step 21 | found | plan 451-454; the log's table; the diff of `reference.md` in `6379e4e` |
| `CHANGELOG.md` | clear | the changed line names a test that exists and does what it says |
| `tests/skills/PENDING.md` | found | the #298 row against six `summary.json` files |
| `tests/skills/README.md` | clear | the added sentence matches the test |
| Scope and exclusions | clear | all six files are under `## Scope`; no shipped file changes |
| Invariant: nothing outside the sandbox | clear | the new kinds return after the three common checks; the bodies of those checks were not read in full |
| Invariant: a held entry is not promoted without its release | clear | check.py 5825-5833 |
| Invariant: a case without the `artifacts` key runs as before | clear | the six cases carry no such key, and the runner is not in the slice; its command-line code was not read |
| Invariant: a rejected entry is moved, never deleted | n/a | not touched by the slice |

Well built: each kind's right result is tried beside wrong ones that must fail the named check and no other, before anything was paid.

## Change risk
| File | Risk | Part | Standards | Spec | Around | Change risk |
|---|---|---|---|---|---|---|
| `tests/skills/wiki-cycle/check.py` | LOW (test code) | 1 | in full | in full | in full | — |
| `tests/scripts/test_wiki_cycle_talk_cases.py` | LOW (test code, new) | 1 | in full | in full | in full | — |
| `tests/skills/wiki-cycle/cases.json` | LOW (test data) | 1 | in full | in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | in full | — |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full | — |
| `tests/skills/README.md` | LOW (docs) | 1 | in full | in full | in full | — |

"In full" means every changed line. The unchanged rest of `check.py`, over 6,000 lines, was read only in part.
No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: CLEAR
| File or search | Read | Why |
|---|---|---|
| `tests/skills/wiki-cycle/check.py` | in part (118-313, 495-664, 765-928, 2939-2958, 3855-4139, 4363-4407, 4640-4737, 4780-4804, 5000-5368, 5863-6062, 6375-6407; every changed line in the diff) | changed file. `prompt()` runs `_reset_review` before every case, and it pops both `registry_pristine` and `other_planted`, so the older callers of `_register_notebook` start clean. `_plant_unrelated` and `_prepare_review_session` still assign `other_planted` outright; no case does that after registering a notebook. `_seed`, `_prepare_resume`, `_write_run` and `_prepare_review_resume` set no `ctx` key, so the shallow copy in `_prepare_talk_after_resume` loses nothing. Older callers get the same notebook name as before. `_changed_since` and `_new_run_folders` match the code they replaced |
| `tests/scripts/test_wiki_cycle_talk_cases.py` | in full | changed file |
| `tests/skills/wiki-cycle/cases.json` | in part (the changed lines) | each new kind has a fixture and a check |
| `CHANGELOG.md`, `tests/skills/PENDING.md`, `tests/skills/README.md` | in part (the changed lines) | docs only |
| `tests/scripts/_cycle_case_box.py` | in full | what the new test builds on |
| `tests/scripts/test_wiki_cycle_stand_in_cases.py` | in part (1-170) | the `PageBox` base class |
| `tests/skills/run_skill_test.py` | in part (425-474) | one `ctx` is shared by a model's cases, so the reset matters |
| `tests/scripts/test_wiki_cycle_narrow_modes.py` | not read | uses `restart` and `expect_failing`, both unchanged |
| `plan.md`, `parked.md` | not read | the spec; one Grep of `plan.md` only |
| Grep of the changed names | 58 lines | every changed function has its callers; the calls at 1840, 2214 and 2656 were not opened and pass the real `ctx` |
| Grep `PageBox`, `restart`, `begin`, `expect_failing` | 20 lines | the new subclass does not disturb older users |
| Grep of `ctx["notebook"]` and `other_planted` | only the copy reassigns the notebook | the reset between cases |
| Grep of the new case ids and kinds in `tests/` | 13 matches | no other consumer |

Well built: registering several notebooks now restores the registry to its state before the first one and removes every folder added.

## needs-a-human
None.

## Summary
- Standards: 18 findings, 15 suggestions and 3 nits, all judgement calls. The worst is the repeated code: the "no cycle started" check and the run id each exist four times now.
- Spec: 3 findings, 2 important and 1 nit. The worst are the step 21 record, which does not name the cases that ran before the last edit of the instructions, and situation 8's folder time, which no longer holds when the talk starts.
- Change risk: not run; no file is HIGH.
- Around lens: 0 in-change findings, 0 nearby items.
- Both important findings can be closed with a few lines in the log and `PENDING.md`, and one docstring; worth doing before the slice closes.

What changed, checks run, docs: none (review only). The one file written is this report, `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-F-1.md`.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
The lenses read the diff from a saved copy of the `git diff` output. `git diff --stat 9269c88` showed no difference in `tests` or `CHANGELOG.md`, so the working tree is the reviewed commit there.
At assembly I corrected line numbers and counts from the lens reports against the files, moved two Spec suggestions with no seen case to `Unverified:`, and put one note on the runner's report format, which the slice does not touch, under `Checks made:`.

Not completed:
The twelve closing messages were not all read, and no test was run. The Around lens did not open the three older callers named in its table.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
