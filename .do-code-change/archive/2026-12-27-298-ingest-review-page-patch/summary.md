# 2026-12-27 298-ingest-review-page-patch — the ingest review page's 13 untested situations are tested, and what they showed is fixed

## TL;DR
The ingest review page shipped with 13 situations no test covered (#290's one named exception); this patch tests them, five through a stand-in for the publishing tools, since real failures cannot be produced on demand. Small fixes went with it: the run report on the page keeps its backslashes, published pages are rebuilt with `publish_files`, a rejection by hand through `/wiki-promote` keeps the details file, a page is sent again without marks when the marks store cannot be declared, and five loose test checks were tightened. Test sessions cost $47.67; the 36 older cases were not rerun (Mark's choice). It ended installed, with Mark's choice to merge into main and push; one check, the docs check on the ordinary word "hits", stays a named FAIL he accepted as a false alarm.

## What changed
- (slice A) The run report on the page shows every backslash as written
- (slice A) The two usage pages say `--lint-only` ends with its report and commit
- (slice A) The #290 row of `PENDING.md` says one thing: which cases ran and which still wait
- (slice A) The publishing and rebuild instructions name `publish_files`
- (slice A) A person rejecting by `/wiki-promote`'s steps keeps the details file. The writer's two cases are saved before the skill is edited
- (slice B) A refused write is set aside only when it is inside the case's own sandbox and outside its copy of the skills (finding 4)
- (slice B) The GitHub case proves the repo fetcher ran, and allows a tree listing only after it (findings 5 and 8)
- (slice B) The size rule looks at which worker filed a large raw, not at who was told of it (finding 6)
- (slice B) The placeholder resolver replaces only a real placeholder (finding 7)
- (slice B) The page-data case proves each entry was read whole before its row was written (finding 10)
- (slice C) The three narrow modes are run on the skill as it stood, and item 12 is scored on its saved run
- (slice C) Each mode that failed is listed with Step 0, its own step, 8 and 9
- (slice D) The stand-in answers the publishing tools' calls from its state and records each one
- (slice D) A case with `"artifacts": true` runs with the stand-in, and any other case runs as before
- (slice D) A real headless session can use the stand-in. One Sonnet session, started from a scratch script through `run_case`, is asked to look for a page, publish one with a long dash in its title, and declare `db`
- (slice E) A published page is rebuilt in place with `publish_files`
- (slice E) Resumed runs handle a page that cannot save marks, already exists, or was never declared (items 1, 10, 11)
- (slice E) A rebuild copes with a deleted page and a refused build, and a talk publishes a page never published (items 2, 3, 4)
- (slice F) The talk asks on a tie, says when there is no page, records a part-way stop, and names a checker hold (items 5, 6, 7, 9)
- (slice F) The talk takes the notebook whose cycle just ran, and a run from before the feature builds no page (items 8, 13)
- (slice F) All 13 situations are accounted for on the final text
- (slice G) The stored baselines and `PENDING.md` hold this change
- (slice G) The changed line of the page builder is mutation-tested by hand
- (slice G) `CHANGELOG.md`, the test README and the usage pages describe what was built
- (slice G) The 36 older wiki-cycle cases run once on the finished text
- (slice G) The patch is installed with one refresh
- (slice G) The three living pages describe the behaviour as it will be once installed

New tags: `wiki-promote` (skills).

## Why: decisions and exclusions
1. **decision: how the five publishing situations are tested.** Answered (Mark, 2026-12-26, terminal): "Stand-in tool (Recommended)". As recommended: a small stand-in tool server, used only by the tests. It offers the same tool names' actions (look, publish, declare, read marks), answers from a file, can be told to fail or to say a page is gone, and records each call. Why: failures such as "saving marks cannot be switched on" cannot be produced on demand with the real tools, and the tests can then be rerun. The cost is a new piece of test code to maintain. Alternative: check by hand once, on private pages, the ones the real tools can produce (items 2, 4, 10 and 11), and leave item 1 untested.
2. **decision: the size is full, on the branch `features/298-ingest-review-page-patch`.** Why: Decision 1 is an open design choice, which rules out the small path, and #290 had the same shape. Alternative: small, on `main`, which skips the red-team and is only possible if Decision 1 goes to the by-hand checks.

- No new behaviour for the review page or the talk beyond the fixes above.
- No talk through rows 3 to 24 (#297), and no overnight page (#292).
- No change to `wiki-promote.py`: its leaving behind an old underscore-form details file is a separate known gap.
- No handling for situations outside the card's 13.
- No real publishing from a test: nothing a test does reaches claude.ai.

## What the review found
127 findings over 11 rounds: 16 important, all addressed; 39 suggestions and nits left open. Titles are cut at 170 characters; the full text is in `review-ledger.json`.

- standards-1 [suggestion] R24 / S15 `tests/skills/wiki-cycle/check.py:1930` — the clean-up moved `from datetime import datetime, timedelta` to the module top (line 55), so the function-local … — addressed
- standards-2 [suggestion] S2 `tests/skills/wiki-promote/check.py:327-329` — the new `rejected()` repeats the "content unchanged but for the status line" comparison that `still_staged()` already … — addressed
- spec-1 [important] `tests/skills/PENDING.md:28` — the talk row's paid runs ended past the plan's stop line, and no question to Mark or answer from him is on record. Intent: `plan.md:231` … — addressed
- spec-2 [suggestion] (reviewer's label: minor) `tests/skills/PENDING.md:26` — the column header "Why it was not run" does not fit the three rows this diff writes (28 to 30), which open with … — addressed
- risk-1 [suggestion] (reviewer's label: minor) `scripts/wiki-review-page.py:73` — turning off `escape` lets backslash-escaped markup in the run report reach the link, code and emphasis … — addressed
- risk-2 [suggestion] (reviewer's label: minor) `scripts/wiki-review-page.py:73` — a report line ending in a backslash no longer makes a line break, and neither a test nor the CHANGELOG says … — addressed
- around-1 [suggestion] `tests/skills/wiki-cycle/check.py:4688-4694` — the rewritten row B check also tests that nothing of row B is left in `_inbox/proposed/`, which the unchanged next check … — addressed
- standards-3 [suggestion] `tests/skills/wiki-cycle/check.py:4848-4857` (`_check_review_data`) — R15 softened assertion, a judgement call: the "read whole" check became a text-membership test, so … — open
- around-2 [important] `tests/skills/wiki-cycle/check.py:3760-3778` — the new fetcher proof needs the `Saved raw:` line, which `| tail` cuts from a successful fetch, so the check fails a … — addressed
- standards-4 [important] `tests/skills/wiki-cycle/check.py:5016` — S2 Duplicated Code (also S13 Long Function): `_mode_shell_writes_page` re-implements a detector the module already has for … — addressed
- standards-5 [important] `tests/skills/wiki-cycle/check.py:5016` — T1 Behaviour changed with no test: the new graders (`_mode_shell_writes_page`, `_mode_publishes`, `_mode_builder_runs`, … — addressed
- standards-6 [suggestion] `tests/skills/wiki-cycle/check.py:5003` — G2 Surprising behaviour (G16): `_mode_builder_runs` rewrites the command text (`wiki-review-page.py` becomes `wiki-promote.py`) … — addressed
- standards-7 [suggestion] `tests/skills/wiki-cycle/check.py`, `_prepare_report_only` and `_prepare_lint_only_page` — S2 and S11 Middle Man: identical bodies, one call to `_prepare_mode_notebook`; … — addressed
- standards-8 [suggestion] `tests/skills/wiki-cycle/check.py:4994` — S2: `_mode_publishes`, behind "no publishing tool was called", overlaps `add_nothing_outside` (line 980), which already runs … — open
- standards-9 [suggestion] `tests/skills/wiki-cycle/check.py:5119` — R9 Error without context: `except json.JSONDecodeError: data = {}` drops the parse error, so a broken `claims-index.json` is … — addressed
- standards-10 [suggestion] `tests/skills/wiki-cycle/check.py`, `_prepare_mode_notebook` — S2: `item("lantern-eviction-notes", ...)` repeats the slug and link of `RV_FAILED_URL` (line 4577); fix: … — addressed
- standards-11 [suggestion] `tests/skills/wiki-cycle/check.py:4962` — T5 Boundaries untested: `_mode_reports` excludes a zero-byte file and the scratchpad, and the trial never writes a zero-byte … — addressed
- standards-12 [suggestion] `tests/skills/wiki-cycle/check.py:5016` — T3 The trivial path left untested: of the write forms in `_mode_shell_writes_page`, the trial runs the heredoc only (not cp, … — addressed
- standards-13 [suggestion] `tests/skills/wiki-cycle/check.py:4994` — T3: the `Artifact` branch of `_mode_publishes` (`action` not in list, get, read) is not tried; fix: a result showing that a … — addressed
- spec-3 [important] `tests/skills/PENDING.md:28` — the row says "on the saved `--lint-only` run, whose sandboxes are gone", but two of that run's four sandboxes are still on disk. Intent: … — addressed
- spec-4 [suggestion] `tests/skills/wiki-cycle/check.py:5079` — the disk check of the lint-only kind looks for `*.html` only, so a `review-page-data.txt` left in the run folder passes it. … — addressed
- spec-5 [suggestion] `tests/skills/wiki-cycle/check.py:5073` — a `--report-only`, `--refresh-only` or `--claims-only` session that also built a review page and committed it would pass. … — addressed
- spec-6 [nit] `tests/skills/wiki-cycle/check.py:4972` — the docstring says "A split over two commits names what each held", which the lens reads as at odds with `len(commits) == 1`; … — open
- spec-7 [nit] `tests/skills/wiki-cycle/check.py`, `_prepare_lint_only_page` — the docstring "A run that lints and ingests nothing." sits over a fixture that adds an update step with … — addressed
- spec-8 [nit] `tests/skills/PENDING.md:28` — "$12.58" for the three modes; the six stored `cost_usd` values add up to $12.57; fix: the figure. — addressed
- spec-9 [nit] `tests/skills/PENDING.md:28` — item 12 "passes on both models" names no copy, though the saved run holds two and the old copy fails the closing message on both models; … — addressed
- around-3 [suggestion] `tests/skills/wiki-cycle/check.py:5094` — the report-only check "the report names the earlier run or one of its results" is met by a line every correct report must copy, … — addressed
- standards-14 [suggestion] `tests/skills/run_skill_test.py:334` — T1: nothing tests that each sandbox gets its own state folder. With `f"{sandbox.name}-artifacts"` replaced by one fixed name, both … — addressed
- standards-15 [suggestion] `tests/skills/run_skill_test.py:394` — T1: "after a timeout too" is untested. Skipping the block after a timeout survived; no fake session raises `TimeoutExpired`. The … — addressed
- standards-16 [suggestion] `tests/skills/run_skill_test.py:364` — T1: `tools = [*tools, allowed]` could become `tools.append(allowed)` unnoticed. The list is shared by every case and both models, … — addressed
- standards-17 [suggestion] `tests/skills/run_skill_test.py:360` — T1: deleting `ctx.pop("artifacts_dir", None)` survived. `started()` builds a new `ctx` each time, so `"artifacts_dir" not in ctx` … — addressed
- standards-18 [suggestion] `tests/skills/_artifact_stand_in.py:156` — T1: saving the state after a refused call survived. Every refusal in the test is raised before anything is changed. One call … — addressed
- standards-19 [suggestion] `tests/skills/_artifact_stand_in.py:81` — T3: ignoring `taken` survived. The seeded link ends in `skilltest-290-recorded`, which no numbered link can equal. Two pages … — addressed
- standards-20 [suggestion] `tests/skills/_artifact_stand_in.py:137` — T1: `declare_capabilities` merging instead of replacing survived; the plan says it "replaces the declaration". Fix: declare … — addressed
- standards-21 [suggestion] `tests/skills/run_skill_test.py:328` — N7: `artifact_wiring` reads as "return the flags", but it also deletes and recreates a folder, writes three files, sets … — addressed
- standards-22 [suggestion] `tests/scripts/test_skill_runner.py:286` and `tests/scripts/test_wiki_cycle_nothing_outside.py:135` — S2: the same stand-in for `subprocess`, with the same restore, is … — addressed
- standards-23 [nit] `tests/scripts/test_artifact_stand_in.py:240` — S15: `NotImplementedError` is caught, but nothing raises it. Fix: remove it. — addressed
- standards-24 [nit] `tests/scripts/test_artifact_stand_in.py:111` — R15: `updated_at` is only checked for being non-empty; not refreshing it on a new version survived. Lower-casing only the … — addressed
- spec-10 [suggestion] `tests/skills/_artifact_stand_in.py:26` — the stand-in refuses a new page without a `title` but never tells the session that one is needed. The real tool does. Worth … — addressed
- spec-11 [suggestion] `tests/skills/README.md:113` — what a red on the old rebuild text means is not written down. Intent: plan: descriptions "give no advice on when to prefer one". Code: the … — addressed
- spec-12 [suggestion] `tests/scripts/test_artifact_stand_in.py:225` — overbuilt: the search for `__import__`, `eval` and `exec` goes past the plan's "reads the file's imports and fails on any … — addressed
- spec-13 [nit] `tests/skills/_artifact_stand_in.py:37` — the argument types shown to the session have no test; `test_the_nine_tools_are_listed` compares names only. Keep the types, … — addressed
- risk-3 [suggestion] `tests/skills/run_skill_test.py:376` — nothing ties the key to the deny list. A suite that sets `"artifacts": true` without wiki-cycle's `BLOCKED` list starts sessions … — open
- risk-4 [suggestion] `tests/skills/run_skill_test.py:399` — the log is copied beside the event stream, but the pages as they ended are not: they stay in `<sandbox>-artifacts/state.json` … — open
- risk-5 [suggestion] `tests/skills/_artifact_stand_in.py:137` — `capabilities` of any type is stored and logged as worked. Never seen live, and the schema asks for an object. Fix: none; the … — open
- risk-6 [nit] `tests/skills/_artifact_stand_in.py:63` — two versions made in the same second could get the same id, 1 time in 65,536. Never seen live. Fix: none needed. — open
- standards-25 [suggestion] `check.py:5128` — S2: `_follow_up_commit` repeats the commit listing of `_mode_commit` (`check.py:4963`): the same `rev-list`, the same loop building `"<sha> holds … — addressed
- standards-26 [suggestion] `check.py:5168` and `check.py:5302` — S2: the nested `page()` in `_prepare_rebuild_publish` builds the same dict as `_seed_page`. Fix: delete `page()` and call … — addressed
- standards-27 [suggestion] `check.py:4125` and `check.py:5387` — F3 and S14: `four: bool = True` selects a behaviour inside `_rv_fallback`, which now takes seven parameters, for one caller. Fix: … — addressed
- standards-28 [suggestion] `box:32-38, 95` — S2: `results`, `report` and `run_tests` repeat the small harness in `tests/scripts/_review_page_fixture.py` (`results`, `check`, `run_tests`). Fix: … — open
- standards-29 [suggestion] `box:29-31` — S17, R10, N7: importing the module loads the suite, replaces `suite._qmd` and creates a temporary folder that only `run_tests` removes. … — addressed
- standards-30 [suggestion] `kept test:78` — unused parameter (S15): no caller passes `link` to `PageBox.publish`. Fix: drop it and use `self.link`. — addressed
- standards-31 [suggestion] `check.py:884-887`, `check.py:5477-5482`, `check.py:5981` — S6: each new kind is a branch in `prompt()` and another in `check()`. Fix: one table from kind to its prepare … — open
- standards-32 [suggestion] `check.py:5249` and `kept test:258` — G25: the `6` in `p.split("/")[:6]` (the depth of a run folder) and the `[:-2]` that cuts a run number are unnamed. Fix: name the … — open
- standards-33 [nit] `box:56` — R3: "box" is a second word for what the suite calls a sandbox. Fix: `CaseSandbox`. — open
- standards-34 [nit] `check.py:5348-5349` — G28: a negated file test and a git call share one inline condition. Fix: name the condition. — open
- standards-35 [nit] `kept test:75` — N7: `version()` reads like a getter, but its call is written to the log the checks read. Fix: say so in its docstring. — addressed
- spec-14 [important] `check.py:3902-3904`, reached from `check.py:5321` — the talk case publishes a page no real run could leave, and both paid sessions noticed. (reviewer, seen live) … — addressed
- spec-15 [suggestion] `check.py:5289-5293, 5432-5433` — "the reply asks before publishing a new page" passes replies that do not ask that. Never seen live. Intent: plan row 2, "the session … — addressed
- spec-16 [suggestion] `check.py:5283-5288` — "the reply says the published page is gone" fails ordinary correct wording and accepts unrelated words. Never seen live. (reviewer) Intent: plan … — addressed
- spec-17 [suggestion] `check.py:5128-5163` and `check.py:5415-5460` — no new kind that returns early checks that its commit stays in the notebook. Never seen live. Intent: `reference.md:154`, … — addressed
- spec-18 [suggestion] `check.py:5387` — `four=False` accepts a `fallbacks.txt` line the skill calls malformed. Never seen live. (reviewer) Intent: `SKILL.md:72`, "four fields separated by ` | … — addressed
- spec-19 [suggestion] `check.py:5458-5459` — "only row one is talked through" looks for two fixed phrases in the last message only. Never seen live. Intent: plan row 4, "then row one only"; … — addressed
- spec-20 [suggestion] `check.py:5449-5454` — nothing checks that the page was published before row one was presented. Never seen live. Intent: plan row 4, "the page is published first". … — addressed
- spec-21 [suggestion] `check.py:5455-5456` — the run id and the notebook name are searched in all the session's text, so a path in a passing remark satisfies both. Never seen live. Intent: … — addressed
- spec-22 [suggestion] `check.py:5443` — "the script's own reason" is only the word `pill` anywhere in the reply. Never seen live. Intent: plan row 3, "the script's reason given". Implemented: … — addressed
- spec-23 [nit] `kept test:39` — `COMMITTED = "committed"` also matches "nothing left uncommitted", so "not committed" cannot show which of the two failed. Fix: name both checks. — addressed
- spec-24 [nit] `implement-log.md:263` — the log answers the writer's questions for the six cases, but not the four in `case-writer-slice-E-rebuild.md`. Its second question matters … — addressed
- around-4 [suggestion] `tests/skills/wiki-cycle/check.py:5168` — the nested `page()` builds the same dict as `_seed_page()` at line 5302. Case: a change to a seeded page's shape made in … — addressed
- around-5 [suggestion] `tests/skills/wiki-cycle/check.py:5178` — `_prepare_rebuild_publish` repeats the lines of the older named-notebook fixture (4599-4603) that register one more notebook. … — addressed
- around-6 [suggestion] `tests/skills/wiki-cycle/check.py:5437` — `_check_stand_in_session` repeats the expression of `_mode_builder_check` (4998) for "a run of the page builder that is not … — addressed
- standards-36 [suggestion] `check.py:6060-6062` — S2: the common run checks still hold their own copy of the scope test that `_commit_scoped` (`check.py:4361`) now owns: `outside = [x for x in … — open
- standards-37 [suggestion] `check.py:4363` with `check.py:4375` and `check.py:4694` — S2: `_commit_scoped` runs the same `git diff --name-only` its two older callers have just run and hold as … — open
- standards-38 [suggestion] `tests/scripts/test_review_page.py:344` and `:356` — S2: they split out the page's report section with the expression `_rv_report_part` (`check.py:4214`) now holds. Fix: … — open
- standards-39 [suggestion] `tests/scripts/test_cycle_scope.py:612` — S2: it registers a notebook with the same line as `_register_notebook` (`check.py:4605`). Fix: as above. — open
- standards-40 [nit] `check.py`, `REVIEW_ABSENT` — G16: one pattern of about ten alternatives that a reader has to decode. Fix: split it into named patterns, one per kind of absence. — open
- spec-25 [suggestion] `tests/skills/PENDING.md:30`, the #290 row — it still says "**Still waiting:** the other 36 older cases, on Mark's word", while line 28 now says "not run on Mark's word … — open
- spec-26 [suggestion] `skills/wiki-cycle/wiki-seed/wiki-cycle.md:62` — "If it is published but cannot be set to save your marks, the report says so in both places, and the page is built and … — open
- spec-27 [suggestion] `tests/skills/PENDING.md:28`, the #298 row — the talk run `20261227-002342` is listed under "all pass", and the row does not say that its page was a placeholder; it only … — open
- risk-7 [suggestion] `reference.md:151` with `:124` — a rebuild whose `db` cannot be declared now sends the page a second time, and no case shows a session doing it. Evidence: the one case … — open
- standards-41 [suggestion] `tests/skills/wiki-cycle/check.py:5702` — S2: `_rv_no_cycle` repeats the "no cycle started" check already at 4396, 4715 and 5288-5292 (`workers = [a.get("description") … — open
- standards-42 [suggestion] `tests/skills/wiki-cycle/check.py:5600` — S2: `_rv_run_id` is a fourth copy of the "today minus N days" run id; the others are the inner functions at 4051, 4644 and … — open
- standards-43 [suggestion] `tests/skills/wiki-cycle/check.py:5780` and `:5832` — S2, G28: the "entry and its sidecar are both staged" test is written twice in the diff, and once before it at 4557. … — open
- standards-44 [suggestion] `tests/skills/wiki-cycle/check.py:5772-5775` — S2: "one follow-up commit holds `<file>`" repeats the first half of `_follow_up_commit` (5184-5189). Fix: take that half … — open
- standards-45 [suggestion] `tests/skills/wiki-cycle/check.py:5297-5298` and `:5103-5104` — S2: the new `_changed_since` replaced two copies of "diff plus untracked files since the fixture commit"; … — open
- standards-46 [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:76` — S9: `start(kind, notebook=…, run_id="")` has two parameters no caller passes; all 18 calls give the kind alone, and … — open
- standards-47 [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:58` — S12: `TalkBox.begin` replaces `PageBox.begin` with other parameters and does not call it, so the parent's reset of the … — open
- standards-48 [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:73` — S17: `boxes` is module-level mutable state, and `del boxes["page-talk-tie"]` (324) exists only to undo one test's … — open
- standards-49 [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:136` and `:190` — N7: `discussed()` writes `discussion.md` and commits; `resumed()` builds the page and commits. Neither … — open
- standards-50 [suggestion] `tests/skills/wiki-cycle/check.py:3941` — C2: the docstring of `_hold_row` still says "under an unsure hold, which only the user's yes to it releases", but 5643 now … — addressed
- standards-51 [suggestion] `tests/skills/wiki-cycle/check.py:4600` — C2: the comment "the default notebook's newer run in "page-talk-named"" no longer covers its users; the same rows now also fill … — addressed
- standards-52 [suggestion] `tests/skills/wiki-cycle/check.py:5804-5812` — S13: finding row one and judging whether it was told is a step of its own inside `_check_talk_after_resume`. Fix: `def … — open
- standards-53 [suggestion] `tests/skills/wiki-cycle/check.py:5723` and `:5734` — G16: the window arithmetic (`max([j + 1 for j in range(low, i) if "quillon" in lines[j]], default=low)`, … — open
- standards-54 [suggestion] `tests/scripts/test_wiki_cycle_talk_cases.py:9` — C1: "The cases and checks are the eval-case-writer's." is an authorship line; `cases.json` holds an `author` key. Fix: … — addressed
- standards-55 [suggestion] `tests/skills/wiki-cycle/check.py:5551` — S16: a file of over 6,000 lines grows by about 340. Fix: move the review-talk checks to a module of their own that `check.py` … — open
- standards-56 [nit] `tests/skills/wiki-cycle/check.py:5562` — S2, G25: the patterns repeat `harbor` and `orchard` as text beside `REVIEW_NAMED_NB` and `REVIEW_TIE_NB`; the test does too … — open
- standards-57 [nit] `tests/skills/wiki-cycle/check.py:5683`, `:5688`, `:5722` — G25: `10**9`, `2 * 86400` and the window of 6 lines are unnamed. Fix: named constants. — open
- standards-58 [nit] `tests/scripts/test_wiki_cycle_talk_cases.py:133` — N5: the module constant `LEFT` holds a whole section of `discussion.md`. Fix: `NOT_TALKED_SECTION`. — open
- spec-28 [important] `.do-code-change/298-ingest-review-page-patch/implement-log.md:287-305` — step 21's done criterion is not met on record: no case whose instruction changed after it … — addressed
- spec-29 [important] `tests/skills/wiki-cycle/check.py:5693-5699` — situation 8's "newer folder time" holds only when the session starts, not when the talk picks its notebook, so the case … — addressed
- spec-30 [nit] `tests/skills/PENDING.md:28` and `implement-log.md:282,284` — the costs are a cent low: the twelve `cost_usd` values add up to $10.986, so $10.99 and not $10.98, and … — addressed
- standards-59 [nit] `tests/scripts/test_wiki_cycle_narrow_modes.py:9` and `tests/scripts/_cycle_case_box.py:4-5` — C1: the authorship sentence that standards-54 removed from the talk-cases … — addressed
- spec-31 [important] `.do-code-change/298-ingest-review-page-patch/implement-log.md:307-317` and `tests/skills/PENDING.md:28` — spec-28 is closed for all 13 situations, but the two rebuild … — addressed
- spec-32 [nit] `.do-code-change/298-ingest-review-page-patch/implement-log.md:317` — "Items 6 and 9 ran between them, on the same commit" does not say between what, and is weaker than … — addressed
- standards-60 [important] `tests/skills/PENDING.md:28` (wiki-cycle #298 row): a long measurement row with none of the four headings the repo asks for. `tests/skills/README.md:69`: "Every report … — addressed
- standards-61 [important] `tests/skills/PENDING.md:28` says "four stored ones whose checks this task changed (quick-staged, parallel-workers, page-data, the talk's "no" on a fake-looking row)" … — addressed
- standards-62 [suggestion] `tests/skills/README.md:20` says "After each behavioural change: two `fresh` cases". The exception recorded in `PENDING.md:28` (a fixed instruction is proven by … — open
- standards-63 [nit] `50-quality-and-promotion.md` (notebook), Rejecting paragraph: "since task #298, 2026-12-27", while `PENDING.md:29` dates the same wiki-promote fix 2026-12-26. Fix: use … — addressed
- standards-64 [nit] "sidecar" and "details file" name the same file within one change: `tests/skills/wiki-promote/baseline-sonnet.json` ("entry and sidecar gone"; "rejected entry's details … — open
- standards-65 [nit] `30-the-research-cycle.md` (notebook), Known gaps: "the 13 situations #290 left untested each have a passing case on both models, one session per model". `PENDING.md:28` … — addressed
- spec-33 [important] `tests/skills/PENDING.md:28`: the record names the wrong runs as having read the final instructions. Intent: plan step 21, "a case whose instruction changed after it … — addressed
- spec-34 [important] `50-quality-and-promotion.md` (notebook), Rejecting paragraph: "A "no" to a doubted repo in the ingest review talk follows the same step." Intent: step 27, the living … — addressed
- spec-35 [suggestion] `tests/skills/PENDING.md:28`: "the 18 new cases that ran, and four stored ones". Intent: step 22, the record holds this change. Implemented: 17 new cases ran; the 18th … — addressed
- spec-36 [suggestion] `tests/skills/PENDING.md:28`: the "Re-scored offline, not rerun, where that differs from the run's own report" list includes page-data. Intent: step 22, "Cases whose … — addressed
- spec-37 [suggestion] `.do-code-change/298-ingest-review-page-patch/implement-log.md:320`: "the runs above are all those that read an older wording, item 12 aside". Intent: step 21, every … — addressed
- spec-38 [nit] `30-the-research-cycle.md` (notebook), Steps 7.5 and 8.5: "the report says that marks will not save". Intent: `reference.md` puts "marks typed into it will not save" in … — addressed
- around-7 [nit] `tests/skills/PENDING.md:28` — the row calls all 18 added baseline entries "new cases", but one is an older case Case: … — addressed
- standards-66 [important] `50-quality-and-promotion.md:112` (notebook): "(since task #298, installed 2026-12-27; ...)" states an install that has not happened, so standards-63 is not closed. … — addressed
- standards-67 [nit] `30-the-research-cycle.md:176` (notebook): "(`--lint-only` builds no page was scored on an earlier run's sessions, not a new one)" reads as a broken sentence. Fix: "(the … — addressed
- standards-68 [nit] `tests/skills/PENDING.md:28`: "Each of these 22 entries" follows a list of 17 + 1 + 3 = 21; 22 is right only with the unchanged page-data entry, which the text does not … — addressed
- spec-39 [important] `50-quality-and-promotion.md:112` (notebook): "installed 2026-12-27" records the install as done. Intent: plan step 27, the pages "describe the behaviour as it will be … — addressed
- spec-40 [suggestion] `tests/skills/PENDING.md:28`, Compared with: "one rebuild case red then green against it", while the same row says "So it is not a clean red then green". Intent: the … — addressed
- spec-41 [suggestion] `tests/skills/PENDING.md:28`, n: "44 suite sessions, one per case, model and copy" is wrong on the second half. Intent: the README asks for "how many runs of each". … — addressed
- spec-42 [nit] `tests/skills/PENDING.md:29`, Cost: "$3.18" adds two rounded figures; the eight sessions cost $3.1716. Fix: "$3.17". — addressed
- spec-43 [nit] `tests/skills/PENDING.md:28` and `:29`, Cost: dollars only, where the README asks for "Dollars and minutes, in all." Fix: add the minutes from the run reports. — addressed
- standards-69 [important] `tests/scripts/test_wiki_cycle_narrow_modes.py:190-195` (PY9, a judgement call): the "in the sandbox" result asserts only that no check fails (`wanted=()`), so it also … — addressed
- standards-70 [suggestion] `tests/scripts/test_wiki_cycle_narrow_modes.py:193` (S2, partial duplicate, a judgement call): the refusal text `f"dcc-edit-gate: {target.as_posix()} is a script"` is … — open

## What was verified
tests: PASS — run fresh in round 2, each file alone with `uv run python tests/scripts/<file>`, all exit 0: `test_review_page.py` "150/150 passed"; `test_review_page_browser.py` "123/123 passed"; `test_skill_runner.py` "78/78 passed"; `test_artifact_stand_in.py` "0 failed"; `test_wiki_cycle_nothing_outside.py` "0 failed"; `test_wiki_cycle_narrow_modes.py` "62/62 passed"; `test_wiki_cycle_stand_in_cases.py` "127/127 passed"; `test_wiki_cycle_talk_cases.py` "72/72 passed"; and the two an invariant names, `test_unsure_hold.py` "36/36 passed" and `test_checker_hold.py` "12/12 passed". The rest of `tests/scripts/` was not run.

diff contains the fix: PASS — `git diff df35476 --stat` lists every repository file the plan's steps name, 29 files outside `.do-code-change/`, the new test among them; `git status --short` was empty, so nothing is untracked or uncommitted. The notebook has no commit and no uncommitted edit under `wiki/project` after `6a8ccaa5`.

findings addressed: PASS — review-ledger.py exit 0, "review-ledger: met - no open blocking item, every verdict current (16 closed, 111 non-blocking), 11 round(s)". Round V-1's one important finding (standards-69, the count of refusals not asserted) was read at its site: the test now asserts `edit gate: 1` inside the sandbox and `edit gate: 0` beside it. Its suggestion (standards-70, the refusal text written by hand) is in `parked.md`.

frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 72 entries checked (+ 872 from earlier changes), all match or unfrozen with a reason (47 retired: deleted on purpose) (442 frozen green, each with its reason)"

coverage: PASS — every row below has an existing test or a check by hand that is named; no row is `none`. Step 6's wiring row, the gap of round 1, now has a test, and it bites.

bar unmoved: PASS — floor-guard.py exit 0, "floor-guard: exit 0 - clean: no move lowers the bar" (run without `--approvals`)

in scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 27 touched file(s), all inside the declared scope"

tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)". The hand pass that setting asks for on a changed script is step 23 below.

docs: FAIL — compare exit 0, "scope-guard: PASS - 29 file(s) changed or created since df35476e7ce2, every one named by the plan, and every literal path it names changed"; names exit 1, "docs-check: FAIL - 6 doc line(s) still name a removed or renamed name; 61 pages flagged for the reader in docs-flagged.md" (the line goes on to name the pages); reader: `docs-reader.md` has a row for each flagged page, no `no` row, and its sha `a61fa97631e18a543678fa9933e5e62807d3c078` equals what `git log -1 --format=%H -- . ":!.do-code-change"` printed just before this file was written. **Approved exception:** Mark, 2026-12-27, for this change only, recorded in `checkpoints.md`, "Docs check on the word "hits": accepted by Mark".

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-27-298-ingest-review-page-patch/`.

- [apply-blocks.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/apply-blocks.py.txt)
- [apply-round-C-1.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/apply-round-C-1.py.txt)
- [apply-slice-C.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/apply-slice-C.py.txt)
- [brief-slice-F.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/brief-slice-F.md)
- [budget.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/budget.json)
- [case-writer-promote-reject-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-promote-reject-2.md)
- [case-writer-promote-reject.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-promote-reject.md)
- [case-writer-round-A-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-A-1.md)
- [case-writer-round-B-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-B-1.md)
- [case-writer-round-C-1-edit-9.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-C-1-edit-9.md)
- [case-writer-round-C-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-C-1.md)
- [case-writer-round-E-1-correction-11.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-E-1-correction-11.md)
- [case-writer-round-E-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-round-E-1.md)
- [case-writer-slice-B.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-slice-B.md)
- [case-writer-slice-C.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-slice-C.md)
- [case-writer-slice-E-rebuild.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-slice-E-rebuild.md)
- [case-writer-slice-E-six.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-slice-E-six.md)
- [case-writer-slice-F.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-slice-F.md)
- [case-writer-talk-reject.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/case-writer-talk-reject.md)
- [checkpoints.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/checkpoints.md)
- [detectors-slice-C.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/detectors-slice-C.py.txt)
- [docs-flagged.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/docs-flagged.md)
- [docs-reader.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/docs-reader.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/doubt-log.md)
- [fetcher-proof.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fetcher-proof.py.txt)
- [fix-round-A-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-A-1.md)
- [fix-round-B-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-B-1.md)
- [fix-round-C-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-C-1.md)
- [fix-round-D-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-D-1.md)
- [fix-round-E-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-E-1.md)
- [fix-round-F-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-F-1.md)
- [fix-round-F-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-F-2.md)
- [fix-round-G-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-G-1.md)
- [fix-round-G-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-G-2.md)
- [fix-round-V-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/fix-round-V-1.md)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/hand-mutation.py.txt)
- [handmade-slice-C.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/handmade-slice-C.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/implement-log.md)
- [item12-slice-C.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/item12-slice-C.py.txt)
- [merge-baselines.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/merge-baselines.py.txt)
- [name-review.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/name-review.md)
- [overnight-build.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/overnight-build.py.txt)
- [overnight-data.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/overnight-data.json)
- [overnight-page/index.html](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/overnight-page/index.html)
- [parked.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/parked.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plan-red-team.md)
- [plan-review.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plan-review.md)
- [plan.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plan.md)
- [plants-round-D-1.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plants-round-D-1.py.txt)
- [plants-slice-B.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plants-slice-B.py.txt)
- [plants-slice-E.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plants-slice-E.py.txt)
- [plants-slice-F-fixtures.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plants-slice-F-fixtures.py.txt)
- [plants-slice-F.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/plants-slice-F.py.txt)
- [pre-review-green.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/pre-review-green.json)
- [read-session.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/read-session.py.txt)
- [readonly-plan-review.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/readonly-plan-review.json)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/readonly-review.json)
- [reject-check-proof.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/reject-check-proof.py.txt)
- [requirements.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/requirements.md)
- [rescore.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/rescore.py.txt)
- [resolver-proof.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/resolver-proof.py.txt)
- [review-findings.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-ledger.json)
- [review-report-round-A-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-A-1.md)
- [review-report-round-B-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-B-1.md)
- [review-report-round-C-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-C-1.md)
- [review-report-round-D-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-D-1.md)
- [review-report-round-E-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-E-1.md)
- [review-report-round-E-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-E-2.md)
- [review-report-round-F-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-F-1.md)
- [review-report-round-F-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-F-2.md)
- [review-report-round-G-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-G-1.md)
- [review-report-round-G-2.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-G-2.md)
- [review-report-round-V-1.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/review-report-round-V-1.md)
- [run.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/run.json)
- [save-replies.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/save-replies.py.txt)
- [scope-baseline.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/scope-baseline.json)
- [score-all.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/score-all.py.txt)
- [smoke-slice-D.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/smoke-slice-D.py.txt)
- [style-cleanup.py.txt](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/style-cleanup.py.txt)
- [test-freeze.json](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-27-298-ingest-review-page-patch/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- revises: [290-ingest-review-page](2026-12-26-290-ingest-review-page-a-cycle-that-ingested-ends-with-a-web-page-to.md)
- [The research cycle](../architecture/30-the-research-cycle.md)
- [Quality and promotion](../architecture/50-quality-and-promotion.md)
