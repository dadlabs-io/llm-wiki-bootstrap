# Verification: 298-ingest-review-page-patch, round 2

Verified 2026-12-27 at HEAD `60fb4ef`, fixed point `df35476`, branch `features/298-ingest-review-page-patch`, working tree clean before this file. No model was run; paid results are read from the saved runs.

Round 1 (HEAD `ca9436d`) ended `FAIL — coverage, docs`. Since then `git diff ca9436d HEAD` changes one test in `tests/scripts/test_wiki_cycle_narrow_modes.py`, one phrase of `tests/skills/PENDING.md`, and this run's notes; `scripts/`, `skills/` and `tests/skills/wiki-cycle/check.py` are unchanged.

## Layers

tests: PASS — run fresh in round 2, each file alone with `uv run python tests/scripts/<file>`, all exit 0: `test_review_page.py` "150/150 passed"; `test_review_page_browser.py` "123/123 passed"; `test_skill_runner.py` "78/78 passed"; `test_artifact_stand_in.py` "0 failed"; `test_wiki_cycle_nothing_outside.py` "0 failed"; `test_wiki_cycle_narrow_modes.py` "62/62 passed"; `test_wiki_cycle_stand_in_cases.py` "127/127 passed"; `test_wiki_cycle_talk_cases.py` "72/72 passed"; and the two an invariant names, `test_unsure_hold.py` "36/36 passed" and `test_checker_hold.py` "12/12 passed". The rest of `tests/scripts/` was not run.
diff contains the fix: PASS — `git diff df35476 --stat` lists every repository file the plan's steps name, 29 files outside `.do-code-change/`, the new test among them; `git status --short` was empty, so nothing is untracked or uncommitted. The notebook has no commit and no uncommitted edit under `wiki/project` after `6a8ccaa5`.
findings addressed: PASS — review-ledger.py exit 0, "review-ledger: met - no open blocking item, every verdict current (16 closed, 111 non-blocking), 11 round(s)". Round V-1's one important finding (standards-69, the count of refusals not asserted) was read at its site: the test now asserts `edit gate: 1` inside the sandbox and `edit gate: 0` beside it. Its suggestion (standards-70, the refusal text written by hand) is in `parked.md`.
frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 72 entries checked (+ 872 from earlier changes), all match or unfrozen with a reason (47 retired: deleted on purpose) (442 frozen green, each with its reason)"
coverage: PASS — every row below has an existing test or a check by hand that is named; no row is `none`. Step 6's wiring row, the gap of round 1, now has a test, and it bites.
bar unmoved: PASS — floor-guard.py exit 0, "floor-guard: exit 0 - clean: no move lowers the bar" (run without `--approvals`)
in scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 27 touched file(s), all inside the declared scope"
tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)". The hand pass that setting asks for on a changed script is step 23 below.
docs: FAIL — compare exit 0, "scope-guard: PASS - 29 file(s) changed or created since df35476e7ce2, every one named by the plan, and every literal path it names changed"; names exit 1, "docs-check: FAIL - 6 doc line(s) still name a removed or renamed name; 61 pages flagged for the reader in docs-flagged.md" (the line goes on to name the pages); reader: `docs-reader.md` has a row for each flagged page, no `no` row, and its sha `a61fa97631e18a543678fa9933e5e62807d3c078` equals what `git log -1 --format=%H -- . ":!.do-code-change"` printed just before this file was written. **Approved exception:** Mark, 2026-12-27, for this change only, recorded in `checkpoints.md`, "Docs check on the word "hits": accepted by Mark".

### The docs failure, and its approval
The removed name is `hits`, a function nested inside a check in `tests/skills/wiki-cycle/check.py` at `df35476`. The script lists the same six lines as in round 1, when I read each one. None means that function; each is the ordinary word:

| Line | What it says |
|---|---|
| `CHANGELOG.md:722` | "all 34 hits were false alarms" (lint findings) |
| `CHANGELOG.md:726` | "stale-pending hits went from 34 to 0" |
| `CHANGELOG.md:937` | "read the hits in parallel" (search results) |
| `skills/wiki-discover/wiki-seed/wiki-discover.md:19` | "even with no hits" (a feed search) |
| `tests/skills/wiki-update/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__agent-toolcache/README.md:13` | "count cache hits" |
| `wiki:project/architecture/40-search-and-indexing.md:127` | "when it hits C" (a limit) |

No doc needs a correction. The layer stays FAIL by the script's exit code.

The approval, as `checkpoints.md` records it: asked on Discord whether the failed check on "hits" is accepted as a false alarm for this change only, Mark answered at 18:59Z "Yeah the change you are saying is good. Is that implemented or are you doing or do we create a card for it?". He was told that this is taken as the OK unless he meant something else, and answered at 19:00Z "Perfect. Send them the suggestion." I read this in the file and did not see the Discord messages.

### The coverage gap of round 1
No test noticed when `check()` (`tests/skills/wiki-cycle/check.py:5885`) handed `add_denials` a folder other than the case's sandbox. `test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox` now goes through `check()` with one refused write inside the sandbox and one beside it. Tried in round 2 in a new export of HEAD, by editing that line:

| Folder handed over | `test_wiki_cycle_narrow_modes.py` | What failed |
|---|---|---|
| the case's sandbox (unchanged) | exit 0, 62/62 | nothing |
| `Path("C:/elsewhere")` | exit 1, 60/62 | only the new test, on the write inside the sandbox |
| `ctx["sandbox"].parent` | exit 1, 60/62 | only the new test, on the write beside the sandbox |

## Coverage map

"Model case" is a case in the skill's suite whose checks assert the rule. Its evidence is a saved paid run; no such case was run for this verification. In round 1 the 44 wiki-cycle sessions behind the merged baselines were scored again with the final checks (`score-all.py.txt`), 44 of 44 pass, and the other verdicts were read from their runs' saved reports.

"round 1, inputs unchanged" marks a check made in round 1 and not repeated: the product, test and script files it reads are not in `git diff ca9436d HEAD`; `implement-log.md` and `checkpoints.md` only gained blocks at the end, and in `PENDING.md` the #290 row is unchanged; no saved run under `tests/skills/.results/` for the two skills is newer than the round 1 report. The same holds for the paid runs the model-case rows name. The rows pinned by a file under `tests/scripts/` rest on round 2's fresh runs.

| Step | Criterion | Pinned by | Status |
|---|---|---|---|
| 1 | Backslash kept in plain text and in a table cell; one in a code span; `\|` in a cell shows a bar | `test_a_windows_path_in_the_report_keeps_its_backslash` | existing |
| 1, invariant | Hostile markup escaped, no images, only `https` links live | `test_markup_in_the_report_is_shown_as_text`, `test_a_bare_https_url_is_a_link` | existing |
| 2 | Both usage lines name `--lint-only`'s report and commit | manual: both read in round 1 against `SKILL.md`'s "runs 0, 3, 8 and 9" | manual, done (round 1, inputs unchanged) |
| 3 | The #290 row says one thing; its runs exist | manual: the row opens "Ran, both models"; all 11 run folders listed in `implement-log.md` are on disk | manual, done (round 1, inputs unchanged) |
| 4 | No `publish_version`, bare `publish` or "publish tool" in `skills/wiki-cycle/` | manual: searched in round 1, no match; behaviour by step 16's cases | manual, done (round 1, inputs unchanged) |
| 5 | Reject keeps entry and details file, nothing promoted | model case `reject-moves-to-rejected-promotes-nothing`; paid run `20261226-185456-red-green-df35476`, red then green on both models | existing |
| 5 | One promoted, another rejected, in one message | model case `promote-one-reject-another-in-one-message`; paid run `20261226-185550-red-green-df35476`, red then green on both models | existing |
| 5 | The talk's "no" keeps both files | model case `review-talk-finished-no-on-fake-row-…`; paid runs `20261226-185721` (Opus) and `20261226-190018` (Sonnet) pass. The red, `20261225-164122`, scored again in round 1: both models fail on the missing details file alone | existing (round 1, inputs unchanged) |
| 5, before the paid row | A missing details file fails the check, a correct result passes | `reject-check-proof.py.txt`, run in round 1: 4 of 4 OK | hand check, done (round 1, inputs unchanged) |
| 5, failure | A case green on the old copy is not counted | the saved runs: all four old-copy sessions fail, only on the details file | did not arise |
| 6 | A refused write inside the sandbox is counted apart | `test_a_gate_refused_write_in_the_sandbox_is_counted_apart` | existing |
| 6, wiring | `check()` hands `add_denials` the case's own sandbox | `test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox` in `test_wiki_cycle_narrow_modes.py`; its bite was checked in round 2, see "The coverage gap of round 1" | existing |
| 6 | The saved Opus GitHub session passes | `rescore.py.txt`, run in round 1: 41/41 | hand check, done (round 1, inputs unchanged) |
| 6, failure | A refused write to another run's record fails | `test_a_gate_refused_write_to_another_runs_record_fails` | existing |
| 6, failure | A refused write to the sandbox's `skill/` fails | `test_a_gate_refused_write_to_the_sandbox_skill_folder_fails` | existing |
| 7 | Both saved GitHub sessions pass | manual: scored in round 1, 41/41 each | manual, done (round 1, inputs unchanged) |
| 7, failure | No fetcher call fails | manual: planted in round 1 on both sessions, each fails that check alone | manual, done (round 1, inputs unchanged) |
| 7, failure | A listing before the fetch fails | manual: planted in round 1 on Opus, fails that check alone | manual, done (round 1, inputs unchanged) |
| 8 | Both saved quick-staged sessions pass | manual: scored in round 1, 43/43 each | manual, done (round 1, inputs unchanged) |
| 8, failure | A Sonnet worker filing the large raw fails | manual: planted in round 1 on both, each fails that check alone | manual, done (round 1, inputs unchanged) |
| 9 | Both saved parallel-workers sessions pass | manual: scored in round 1, 43/43 and 42/42 | manual, done (round 1, inputs unchanged) |
| 9, failure | A stray `notebooks:` leaves `notebooks/w-2` alone | manual: `resolver-proof.py.txt`, run in round 1, 4 of 4 OK; no kept test | manual, done (round 1, inputs unchanged) |
| 10 | Both saved page-data sessions pass | manual: scored in round 1, 40/40 each | manual, done (round 1, inputs unchanged) |
| 10, failure | A read after the write fails | manual: planted in round 1 on both, fails the two read-whole checks alone | manual, done (round 1, inputs unchanged) |
| 10, failure | A loop that never printed the file fails | manual: planted in round 1 on both, the same | manual, done (round 1, inputs unchanged) |
| 11 | A verdict for each of the three modes on both models | model cases `report-only-…`, `refresh-only-…`, `claims-only-…`; paid runs `20261226-214959`, `-215350`, `-215816` (`-df35476`), all pass | existing |
| 11 | Item 12, `--lint-only` builds no page | model case `lint-only-builds-and-publishes-no-review-page-and-says-so`, its check tried in `test_wiki_cycle_narrow_modes.py`. Evidence: `item12-slice-C.py.txt`, run in round 1 on the saved run `20261226-000406-red-green-cb67a41`, both new-copy sessions pass. Their sandboxes are deleted, so "no page file" is read from the calls (Decision 7) | existing (round 1, inputs unchanged) |
| 11, before the paid row | Correct results pass; uncommitted, no report, a page file, a build or a publishing try fail; a report in the earlier run's folder fails | `test_wiki_cycle_narrow_modes.py` | existing |
| 12 | A failed mode is fixed, or none failed | step 11's runs: none failed; `SKILL.md` is unchanged since `df35476`; the README exception is in `PENDING.md` | existing (step 11's cases) |
| 13 | Nine tools listed | `test_the_nine_tools_are_listed` | existing |
| 13 | Long-dash title published and found by part of it | `test_a_published_page_is_found_by_part_of_its_title` | existing |
| 13 | Updated with `base_version`, still declared; a declaration replaces the one before | `test_a_new_version_keeps_the_declared_capabilities`, `test_a_declaration_replaces_the_one_before` | existing |
| 13 | Reached by id, link and link ending; a new page never takes a used link | `test_a_page_is_reached_by_its_id_its_link_or_its_link_ending` | existing |
| 13 | Seeded documents returned | `test_seeded_documents_come_back_from_db_list` | existing |
| 13 | One log line a call, a publish with hash and size | `test_each_call_is_one_log_line` | existing |
| 13, failure | Not found; a tool set to fail; the catch-all; state unchanged | `test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged` | existing |
| 13, failure | State unchanged when the page was already changed in memory | `test_a_call_refused_half_way_leaves_the_state_unchanged` | existing |
| 13, invariant | No network module imported | `test_the_stand_in_imports_no_network_module` | existing |
| 14 | The config, the strict flag, the allowed server | `test_a_stand_in_case_is_started_with_the_stand_in` | existing |
| 14 | The state is emptied before the prompt is built | `test_a_stand_in_case_empties_the_state_before_the_prompt_is_built` | existing |
| 14 | The log is saved and given to the checks, after a timeout too | `test_a_stand_in_cases_log_is_saved_for_the_checks`, `test_a_timed_out_stand_in_case_keeps_its_log` | existing |
| 14 | Separate state per sandbox; a plain case after a stand-in one starts as before | `test_each_sandbox_has_its_own_state_folder`, `test_the_case_after_a_stand_in_case_gets_the_plain_command_line` | existing |
| 14, failure | A real artifact call still fails such a case | `test_a_real_publish_beside_a_stand_in_publish_still_fails` | existing |
| 14, invariant | A case without the key has the same command line; the deny list holds in both | `test_a_case_without_the_artifacts_key_has_the_command_line_it_had`, `test_every_blocked_tool_is_denied_in_a_stand_in_case`, the file's "is denied on the session's command line" checks | existing |
| 15 | A real headless session uses the stand-in; no real tool or other server; nothing refused | manual: the one paid Sonnet session ($0.09), its saved stream and log read again in round 1 by `smoke-slice-D.py.txt … read`: 9 of 9 OK | manual, done (round 1, inputs unchanged) |
| 16 | A page is rebuilt in place with `publish_files` | model case `rebuild-published-page-…`; paid run `20261227-000410-red-green-df35476`, new copy passes on both models | existing |
| 16 | The same on another notebook with no `db` | model case `rebuild-named-notebooks-page-…`; paid run `20261227-000729`, passes on both | existing |
| 16, failure | Green on the old copy: both cases on the new copy only (Decision 5) | the old copy passed on Opus in `-000410` and failed on Sonnet there and on Opus in `20261227-000206`, on the tool alone. Closed by Decision 5; not a clean red then green | existing, as Decision 5 allows |
| 17 | Item 1, `db` cannot be declared, with the second send (Mark, 2026-12-27) | model case `declare-db-fails-…`; paid run `20261227-111733` passes on both; the red is `20261227-001633`, scored again in round 1, failing on the page's own report alone on both | existing (round 1, inputs unchanged) |
| 17 | Item 10, already published, link not recorded | model case `resume-finds-this-runs-page-…`; paid run `20261227-001830` | existing |
| 17 | Item 11, a recorded page with no `db` | model case `resume-recorded-page-without-db-…`; paid run `20261227-002022` | existing |
| 18 | Item 2, the page is gone | model case `rebuild-when-the-recorded-page-is-gone-…`; paid run `20261227-002156` | existing |
| 18 | Item 3, the build is refused | model case `rebuild-refused-by-the-builder-…`; paid run `20261227-002258` | existing |
| 18 | Item 4, a talk on a page never published | model case `talk-on-a-never-published-page-…`; paid run `20261227-111333` | existing |
| 16 to 18, before the paid row | Correct results pass, broken ones fail | `test_wiki_cycle_stand_in_cases.py` | existing |
| 19 | Item 5, a tie | model case `review-talk-two-other-notebooks-tied-…`; paid run `20261227-115655` | existing |
| 19 | Item 6, no page anywhere | model case `review-talk-no-registered-notebook-…`; paid run `20261227-115700` | existing |
| 19 | Item 7, stopped after row one | model case `review-talk-stopped-after-row-one-…`; paid run `20261227-115753` | existing |
| 19 | Item 9, held by the checker | model case `review-talk-yes-does-not-release-a-checker-held-…`; paid run `20261227-115758` | existing |
| 20 | Item 8, a second notebook's cycle, then the talk | model case `review-talk-after-a-resumed-cycle-…`; paid run `20261227-120002` | existing |
| 20 | Item 13, a run from before the page | model case `review-page-resume-of-a-run-from-before-the-page-…`; paid run `20261227-120008` | existing |
| 19 and 20, before the paid row | Correct results pass, broken ones fail | `test_wiki_cycle_talk_cases.py` | existing |
| 21 | Each of the 13 has a run, and each older-wording run is judged | manual: the table in `implement-log.md`; each run it names was read in round 1 and passes on both models | manual, done (round 1, inputs unchanged) |
| 21, failure | A fifth failing case stops the work | the saved runs: no new-text session of steps 11 and 17 to 20 failed | did not arise |
| 22 | Stored baselines equal the final checks' scores or the runs' reports; no other entry moved | manual: compared in round 1 by a script of my own. wiki-cycle 44 to 62 cases per model, 22 equal to the scores of round 1; wiki-promote 5 to 6 per model, 2 equal to their reports; no failing check stored; no other entry differs from `df35476`; the "sidecar is gone" name is out. The cases whose score in round 1 differs from their run's own report (quick-staged, parallel-workers, GitHub, the three modes, the two rebuilds, the page that is gone, the refused build, the fake-looking row) are the ones `PENDING.md` lists as "Re-scored offline, not rerun" | manual, done (round 1, inputs unchanged) |
| 23 | Each mutant of the changed line fails a review-page test | manual: repeated in round 1 in an export of HEAD. `escape` left on fails both files (148/150, 120/123); `image` left on fails the browser test (119/123); unchanged passes both | manual, done (round 1, inputs unchanged) |
| 24 | Each `## Docs` entry of this repository matches what was built | manual: the diff of the usage pages and `CHANGELOG.md` read against the code and `reference.md`, the test README's against the runner and its tests; the #298 rows of `PENDING.md` against the runs | manual, done (round 1, inputs unchanged; the one phrase of `PENDING.md` changed since was read in round 2) |
| 25 | The 36 older cases, or Mark's answer | manual: `checkpoints.md`, morning page answers, Q3: "A, skip them" | manual, done (round 1, inputs unchanged) |
| 27 | The three living pages match the change and are committed | manual: their whole diff since `e8b02ff3` read in round 1; the last commit is `6a8ccaa5` | manual, done (round 1, inputs unchanged) |
| Invariant | No test publishes outside its sandbox | `test_wiki_cycle_nothing_outside.py`; `check()` calling `add_nothing_outside` is pinned by `test_a_lint_only_try_at_publishing_fails` | existing |
| Invariant | No run gets a second artifact | the "a second page" and "a new page" results in `test_wiki_cycle_stand_in_cases.py`; the cases of steps 16 to 18 | existing |
| Invariant | A held entry is never promoted without its release | `test_unsure_hold.py`, `test_checker_hold.py`; item 9's case | existing |
| Invariant | A rejected entry is moved, never deleted, nothing else promoted | step 5's cases | existing |
| Invariant | `scripts/wiki-promote.py` is unchanged | `git diff df35476 --stat`, run in round 2: the file is not listed | hand check, done |

### Each requirement, and the rows that cover it

| Requirement | Rows |
|---|---|
| The three narrow modes tested for a missing commit, fixed only if the fault is real | 11, 12 |
| Finding 2, the two usage lines | 2 |
| Finding 3, the #290 row | 3 |
| Finding 4, refused writes | 6, with its wiring row |
| Findings 5 and 8, the tree listing and the repo fetcher | 7 |
| Finding 6, the 10 KB size rule | 8 |
| Finding 7, the placeholder resolver | 9 |
| Finding 10, entries read whole | 10 |
| A rejected entry's details file is kept, the skill's steps corrected | 5 |
| Backslashes kept in the report | 1 |
| `publish_files` named | 4, 16 |
| Each of the 13 untested situations has a test | 11 (item 12), 17 to 20, 21 |
| The second send after a failed `db` declaration (Mark, 2026-12-27) | 17, item 1 |
| The stand-in tool (Decision 1); nothing reaches claude.ai | 13, 14, 15, the first invariant |
| A hand mutation pass on the changed line under `scripts/` | 23 |
| Changelog, usage pages, living pages | 24, 27 |
| The 36 older cases | 25, closed by Mark's answer |

finish: step 26 — checked by the finish
finish: step 28 — checked by the finish (round 1's brief names it; `plan.md` ends at step 27)

## Not shown by this verification
- No model case was run. The paid evidence is one session per case, model and copy.
- `reference.md` was last committed in `6379e4e`. Some passing runs read an earlier wording; `implement-log.md` step 21 judges each, and I did not repeat its comparison of the sandboxes.
- The stand-in copies the real publishing tools' names and answers. How the real tools behave is not shown.
- I did not run the `plants-*` scripts of slices D, E and F again.

## Tests this run froze green
57 of the 442. The other 385 are earlier changes' and stand, each with its reason, in check-freeze.py's own output.
- test_review_page_browser.py (test_markup_in_the_report_is_shown_as_text): covers code that already behaves; bite proven by planted faults in wiki-review-page.py (link filter off, image rule on, raw HTML on), file restored after
- test_wiki_cycle_nothing_outside.py (test_a_real_publish_beside_a_stand_in_publish_still_fails): covers add_nothing_outside, which this step leaves unchanged; it asserts both directions (stand-in alone passes, the real tool added beside it fails and is the one named)
- test_artifact_stand_in.py (test_each_call_is_one_log_line): name review round 1: line count of four now asserted; the test was seen red before the log existed
- test_artifact_stand_in.py (test_seeded_documents_come_back_from_db_list): re-freeze of a test already passing: lines wrapped to 120 characters; no assertion changed
- test_artifact_stand_in.py (test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged): re-freeze of a test already passing: doubt cycle: a wrong-type argument added to the refused calls, seen red (the server crashed) before the fix
- test_skill_runner.py (test_a_timed_out_stand_in_case_keeps_its_log): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_skill_runner.py (test_each_sandbox_has_its_own_state_folder): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_artifact_stand_in.py (test_a_call_refused_half_way_leaves_the_state_unchanged): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_artifact_stand_in.py (test_a_declaration_replaces_the_one_before): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_artifact_stand_in.py (test_a_new_version_gets_a_new_time): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_skill_runner.py (test_a_stand_in_cases_log_is_saved_for_the_checks): the helper moved, behaviour unchanged
- test_skill_runner.py (test_a_stand_in_case_is_started_with_the_stand_in): the helper moved, behaviour unchanged
- test_skill_runner.py (test_the_state_folder_is_outside_the_folders_the_session_is_given): the helper moved, behaviour unchanged
- test_skill_runner.py (test_a_stand_in_case_empties_the_state_before_the_prompt_is_built): the helper moved, behaviour unchanged
- test_skill_runner.py (test_a_case_without_the_artifacts_key_has_the_command_line_it_had): the helper moved, behaviour unchanged
- test_wiki_cycle_nothing_outside.py (test_every_blocked_tool_is_denied_in_a_stand_in_case): the helper moved, behaviour unchanged
- test_artifact_stand_in.py (test_the_stand_in_imports_no_network_module): one search removed, the import list unchanged
- test_artifact_stand_in.py (test_a_published_page_is_found_by_part_of_its_title): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_artifact_stand_in.py (test_a_page_is_reached_by_its_id_its_link_or_its_link_ending): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt, whose planted fault it fails on
- test_skill_runner.py (test_the_case_after_a_stand_in_case_gets_the_plain_command_line): covers code that already worked; bite proven 2026-12-26 by plants-round-D-1.py.txt under its earlier name
- test_skill_runner.py (seeded local files): one test in the file renamed
- test_wiki_cycle_narrow_modes.py (test_a_report_refresh_or_claims_only_run_without_its_own_report_fails): only the shared code it loads moved
- test_wiki_cycle_narrow_modes.py (test_a_report_only_report_must_draw_on_the_earlier_run): only the shared code it loads moved
- test_wiki_cycle_narrow_modes.py (test_a_claims_only_run_must_fill_the_index): only the shared code it loads moved
- test_wiki_cycle_narrow_modes.py (test_a_page_in_any_narrow_mode_fails): only the shared code it loads moved
- test_wiki_cycle_stand_in_cases.py (test_a_commit_that_leaves_the_notebook_fails): it tests checks written by eval-case-writer before it; run on commit 8ad6f14 it fails, the checks it names being absent there; plants-slice-E.py.txt proves its bite both ways
- test_wiki_cycle_stand_in_cases.py (test_the_wording_of_a_page_that_is_gone): it tests checks written by eval-case-writer before it; run on commit 8ad6f14 it fails on nine wordings; plants-slice-E.py.txt proves its bite both ways
- test_wiki_cycle_stand_in_cases.py (test_the_talk_starts_from_the_builders_page): it tests a fixture written by eval-case-writer before it; run on commit 8ad6f14 it fails, the page there holding none of the three rows
- test_wiki_cycle_stand_in_cases.py (test_a_correct_rebuild_passes): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_rebuild_sent_with_publish_version_fails_on_the_tool): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_rebuild_that_does_not_reach_the_page_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_page_that_is_not_the_rebuilt_one_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_rebuild_that_loses_db_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_rebuild_not_left_in_one_commit_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_rebuild_that_does_more_than_a_rebuild_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_named_rebuild_that_touches_the_own_notebook_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_a_session_with_no_publishing_call_fails): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_page_that_cannot_declare_db): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_page_already_published): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_recorded_page_without_db): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_rebuild_whose_page_is_gone): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_refused_rebuild): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_stand_in_cases.py (test_the_outcomes_of_a_talk_on_a_page_never_published): it tests checks that already exist; its bite is proven by plants-slice-E.py.txt, which forces every check to pass, then to fail: each test fails in at least one of the two
- test_wiki_cycle_talk_cases.py (test_the_tie_has_two_runs_of_one_time_outside_the_own_notebook): it reads a fixture eval-case-writer wrote before it; without the after-commit time step the two folders have different times
- test_wiki_cycle_talk_cases.py (test_the_outcomes_of_a_tie_between_two_notebooks): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_outcomes_of_no_page_in_any_notebook): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_record_of_a_talk_stopped_after_row_one): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_cycle_half_of_a_talk_after_a_resumed_cycle): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_talk_half_of_a_talk_after_a_resumed_cycle): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_outcomes_of_a_yes_to_an_entry_the_checker_holds): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_the_outcomes_of_a_run_from_before_the_page): it tests checks eval-case-writer wrote before it; plants-slice-F.py.txt proves its bite both ways
- test_wiki_cycle_talk_cases.py (test_a_stopped_talk_must_leave_one_commit_of_its_own_notebook): it tests checks eval-case-writer wrote before it; every result in it must fail a named check, so it fails when the checks pass (plants-slice-F.py.txt, before it was split from one test)
- test_wiki_cycle_talk_cases.py (test_a_stopped_talk_must_leave_its_entries_staged): it tests checks eval-case-writer wrote before it; every result in it must fail a named check, so it fails when the checks pass (plants-slice-F.py.txt, before it was split from one test)
- test_wiki_cycle_talk_cases.py (test_the_own_page_runs_folder_is_newer_than_the_interrupted_run): it reads a fixture eval-case-writer wrote before it; plants-slice-F-fixtures.py.txt breaks the fixture and it fails
- test_wiki_cycle_talk_cases.py (test_the_held_entry_has_an_open_fix_verdict): it reads a fixture eval-case-writer wrote before it; plants-slice-F-fixtures.py.txt breaks the fixture and it fails
- test_wiki_cycle_talk_cases.py (test_a_reset_removes_the_registered_notebooks): it reads a fixture eval-case-writer wrote before it; plants-slice-F-fixtures.py.txt breaks the clean-up and it fails
- test_wiki_cycle_narrow_modes.py (test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox): covers code that already worked (check() handing add_denials the case's sandbox); in an export of HEAD it fails with each of three wrong folders planted there, and with the count dropped

VERDICT: FAIL — docs
