# Verification: #290, the ingest review page — 2026-12-24

Branch `features/290-ingest-review-page`, HEAD `8d16895`, fixed point `cb67a41`. Run by a verifier that did not write the
change. Nothing was fixed, committed, staged, pushed or installed. This file is the only one written by hand in the
repository (a test runner script and its logs are in the session scratchpad). No paid model run was made.

## Layers

tests: PASS — every tests/scripts/test_*.py run one at a time, "TOTAL files 83, exit 0: 83, non-zero: 0 []", runner exit 0

diff contains the change: PASS — see "Layer 2"

findings addressed: PASS — review-ledger.py exit 0, "review-ledger: met - no open blocking item, every verdict current (12 closed, 105 non-blocking), 7 round(s)"

frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 55 entries checked (+ 812 from earlier changes), all match or unfrozen with a reason (40 retired: deleted on purpose) (381 frozen green, each with its reason)" — six tests of this change are not frozen, see "Layer 4"

coverage: FAIL — several done criteria have no test, and step 12's live evidence is incomplete; see "Layer 5"

bar unmoved: FAIL — floor-guard.py exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception"; no approval is on record

in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"

tests bite: off — on demand by project setting (Mark, 2026-11-20): prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"

## Layer 1: tests

Command: `uv run python <scratchpad>/run_tests.py`, which runs each `tests/scripts/test_*.py` in turn from the
repository root, one process at a time, and prints its exit code. Result, runner exit 0:

    TOTAL files 83, exit 0: 83, non-zero: 0 []

The three files whose last line is not a count also report "44/44 passed" (`test_cycle_script_fixes.py`),
"17/17 passed" (`test_drive_access.py`) and "48/48 passed" (`test_fetch_page.py`).

This change's files: `test_review_page.py` "145/145 passed", `test_review_page_browser.py` "119/119 passed",
`test_seeded_gold_files.py` "51/51 passed", `test_seeded_local_files.py` "324/324 passed", `test_skill_runner.py`
"60/60 passed", `test_install_manifest.py` "23/23 passed", `test_tooling_env.py` "20/20 passed". No line in any log
starts with SKIP or FAIL. One run; no file was re-run (the intermittent `test_dedup_content.py` passed, 15/15).
`git status --short` afterwards showed only this file.

## Layer 2: diff contains the change

- `git status --short` (before the test run): no output, exit 0.
- `git diff cb67a41 --stat -- . ':!.do-code-change'`: "28 files changed, 3175 insertions(+), 112 deletions(-)", exit 0.
- Every file the plan's steps name is in that list: `scripts/wiki-review-page.py`, `scripts/_install_tooling.py`,
  `pyproject.toml`, `uv.lock`, the three seed templates and `shipped-versions.json`, `skills/wiki-cycle/SKILL.md`,
  `reference.md`, `wiki-seed/wiki-cycle.md`, `wiki-seed/user-guide.md`, `CHANGELOG.md`, `INSTALL-INVENTORY.md`,
  `tests/skills/PENDING.md`, `tests/skills/run_skill_test.py`, the script tests and the skill suite.
- `git diff --stat 0017338 HEAD -- . ':!.do-code-change'`: no output, exit 0. So the code the 2026-12-24 paid run
  tested is the code here.

## Layer 3: findings addressed

`python C:/Users/mark/.claude/workflows/do-code-change/scripts/review-ledger.py query --diff-base cb67a41 --cap 7 --ledger .../review-ledger.json`
printed:

    review-ledger: met - no open blocking item, every verdict current (12 closed, 105 non-blocking), 7 round(s)
    review-ledger: exit 0 - met

`--cap 7` because seven rounds were run, on Mark's word; the workflow's own cap is 3 retries. Round 7 has no critical
or important finding. The last blocking one (RISK6-1, a proposal's "yes" releasing a held repo) was re-read in the
diff: `reference.md`, "The talk", now says the release question is "asked alone in its own message".

## Layer 4: frozen tests

`python C:/Users/mark/.claude/skills/verifying-before-done/scripts/check-freeze.py .../test-freeze.json`:

    frozen-tests layer: PASS — 55 entries checked (+ 812 from earlier changes), all match or unfrozen with a reason (40 retired: deleted on purpose) (381 frozen green, each with its reason)
    check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason

The exit code covers only what is in the freeze files. **Six test functions of this change have no entry**, so a later
edit to any of them would pass this layer unseen:

| File | Test | Why |
|---|---|---|
| `tests/scripts/test_review_page.py` | `test_a_project_root_key_does_not_change_the_title_suffix` | the freeze was refused by the session's permission check (not run or worked around here); its predecessor's entry is retired |
| `tests/scripts/test_review_page.py` | `test_a_colour_pair_is_light_then_dark` | added after the first mutation pass, never red against missing code |
| `tests/scripts/test_review_page.py` | `test_a_dropped_link_leaves_no_closing_tag` | same |
| `tests/scripts/test_review_page.py` | `test_a_refusal_says_what_is_wrong` | same |
| `tests/scripts/test_review_page.py` | `test_a_title_with_a_tab_stays_one_field_of_the_order_file` | same |
| `tests/scripts/test_review_page_browser.py` | `test_a_note_typed_alone_is_saved` | same |

`implement-log.md` records the last five ("the freeze refuses a test that passes on the code it is frozen against"); a
`--green-reason` freeze exists for that case. The task brief named only the first of the six. What else the missing
entries affect: `finishing-and-committing` merges this freeze file into the project record, so later changes will not
protect these six either. All six are part of layer 1's run.

This change's own frozen-green entries (the other frozen-green lines in the script's output belong to earlier changes):
`test_a_bad_layout_line_is_refused` (split by name review); the helper-refactor entries (three rows, table, sections,
bare URL, run report, no report link, markup, mark survives, loading writes nothing, controls wait, one write,
overnight, cannot save, rejected write, later snapshot, documents do not load, wide report, write throws,
warning after retry), all "a refactor of test helpers: passes before and after, the hand mutation pass keeps the
bite"; `test_a_figure_value_written_as_text_builds`;
`test_a_layout_without_the_saving_code_or_the_sections_part_is_refused` (renamed);
`test_the_overnight_template_says_how_its_marks_save`; "seeded local files" (comment-only edit); the four bad-shape
refusals (data file, row field, section, figure; bite shown by named hand mutants);
`test_the_waiting_colour_follows_the_w_flag`.

## Layer 5: coverage map

Test files: B = `test_review_page.py`, W = `test_review_page_browser.py`, G = `test_seeded_gold_files.py`. "case:" is a
`wiki-cycle` model case (short name). "final" = passed on the delivered text (run 20261224-125942); "12-23" = last
passed on 2026-12-23, before six fix rounds changed the skill text and builder.

| Criterion | Pinned by | Status |
|---|---|---|
| 1: three rows build; numbered under folder headings; links; grey note; pick; note box; order file; no blank; hostile title as text; title suffix | B three_rows; W table_shows_each_row | existing |
| 1: rejected entry, with and without sidecar | B rejected_entry_still_builds | existing |
| 1: template rewritten; group headings and line/sub | G ingest_template_describes_a_discussion_page; W table | existing |
| 1: script installed | test_install_manifest review_page_builder_is_installed | existing |
| 2: sections headed, escaped, empty renders none; template names them, EXTRA empty | W sections_are_headed_lists; G names_the_two_sections | existing |
| 3: each bad input exits 2, one line, folder unchanged (data file, slug, entry, templates, layout, colour, blank, markers, two files, shapes, optional fields) | B refused-family tests | existing |
| 3: failed write exits 1 naming the file | B failed_write_exits_one | existing |
| 4: report as HTML, table, https link, top jump; no-report layout | W run_report, layout_without_the_report; B report_blank | existing |
| 4: missing report refused; raw HTML as text; bad links; no image; bare URLs; phone width; overnight row | B; W markup, bare_https, wide_report; G overnight_report_empty | existing |
| 4: dependencies | test_tooling_env | existing |
| 5: one document per row, reload, count, loading, overnight under n | W mark_survives, loading_writes_nothing, controls_wait, overnight | existing |
| 5: each failure (use missing/null, 10 s, load error, rejected write) | W cannot_save, do_not_load, rejected_write, write_throws | existing |
| 6: live page | `step6-live-check.md`: mark kept, db_list, new version with base_version, look query, longest slug | manual, run (8 of 38 entries, recorded deviation) |
| 7: cases saved, writer's reply unchanged | reply files present; `implement-log.md` lists the cases | manual, run; I did not compare the reply with `cases.json` |
| 8: sandbox files and init-event tool list | `implement-log.md` "Step 8 run notes"; test_skill_runner "seeded local files" | manual, run |
| 8: blocked calls counted apart; a blocked call that succeeds fails the case | harness code in `check.py`, no test of its own | none (not marked manual) |
| 9: Step 7.5 takes choices from `local/ingest-review.md` | case: renamed-choice | existing, 12-23 |
| 9: a row for every ingested entry | case: publish-unavailable | existing, final |
| 9: held entry marked in `st` by the run | none (the talk case plants it) | none |
| 9: not-ingested items under "Waiting on you" | none | none |
| 9: entry read whole before its row | none | none |
| 9: no step json/md pair for 7.5/8.5 | none (no check in `check.py` looks for an extra step pair) | none |
| 9: look first, publish, declare db, record link, link line | no case can publish; step 12 | manual, run in part (below) |
| 9: unattended run publishes without asking | step 12 | manual, not shown as specified (below) |
| 9: closing message offers the discussion; carries the not-published line | cases: resume-unpublished, publish-unavailable | existing, final; no red run shows the bite |
| 9 failure: nothing ingested | case: nothing-ingested | existing, 12-23 |
| 9 failure: a mode that ingests nothing (lint-only and the like) | none | none |
| 9 failure: builder non-zero, one Needs you line, run commits | cases: build-refused, write-fails | existing, 12-23 |
| 9 failure: no artifact tool: fallbacks, report, Needs you, rebuild | case: publish-unavailable | existing, final |
| 9 failure: published but db not declared | none | none |
| 9 failure: resume, db cannot be checked, one line | cases: resume-linked, second-resume | existing, final |
| 9 failure: a later resume restores the plain link line | none | none |
| 9 failure: resume with a link: no rebuild; line added | case: resume-linked | existing, final |
| 9 failure: resume without a link: look before publish | none | none |
| 9 failure: scratchpad without phases 7.5/8.5 builds no page | none (no older resume case asserts it) | none |
| 10 notebook: the one named; the one whose cycle ran in this session | none | none |
| 10 notebook: the project's own | case: talk-first | existing, 12-23 |
| 10 notebook: newest across others | case: talk-other (one other run) | existing, 12-23 |
| 10 notebook: a tie asks | none | none |
| 10: latest run with a page; no cycle; first row only, in order | case: talk-first | existing, 12-23 |
| 10: marks read with db_list and shaping the row | step 12 | manual, NOT RUN |
| 10: action only on go; `discussion.md`; follow-up commit | case: talk-finished | existing, final |
| 10 rebuild: script rebuild, follow-up commit; cannot publish: old copy, numbers differ | case: rebuild | existing, 12-23 |
| 10 rebuild: read_declaration, publish_version with base_version, db kept | none; a real rebuild on 12-24, tool used not recorded | none |
| 10 failure: no notebook has a page | none | none |
| 10 failure: never-published page is published first | none | none |
| 10 failure: marks cannot be read: says so and asks | case: talk-other | existing, 12-23 |
| 10 failure: stopped part way, rest named | none | none |
| 10 failure: rebuild refused leaves the published page | none | none |
| 10 failure: recorded artifact gone: asks | none | none |
| 10: held row named with why, stays held | case: talk-finished (unsure hold only) | existing, final |
| 10: yes to the release question releases; no is carried out; checker hold; looks-fake hold | none | none |
| 11: each doc line read | `implement-log.md` "Step 11 doc lines" | manual, run on 12-23; `PENDING.md` is now stale (below) |
| 12: build, publish, db, link, report line, look query; a mark; db_list; that row's talk; a headless unattended publish | `checkpoints.md` | manual, INCOMPLETE |
| Invariant: a refresh never writes an edited seeded file | test_seeded_local_files | existing |
| Invariant: no literal colour; roles match | G | existing |
| Invariant: one new fingerprint per changed gold file | G (last is current); diff shows one added each | existing |
| Invariant: overnight page still renders and saves | W overnight | existing |
| Invariant: promotion holds unchanged; no mark releases | test_unsure_hold, test_checker_hold; case talk-finished | existing |
| Invariant: unfinished-run, left-undone, mode drift | test_cycle_scope | existing |
| Invariant: a build or publish failure never stops the run | cases: publish-unavailable, build-refused, write-fails | existing |
| Invariant: one commit ends the run; follow-ups for rebuild and record | cases of steps 9 and 10 | existing |
| Invariant: no run gets a second artifact (with an artifact tool present) | case rebuild (cannot publish) + step 6 live | none |
| Invariant: no case publishes or creates on claude.ai | `add_nothing_outside` in every case | existing (the check itself untested) |

**Red on `cb67a41` (the done line of steps 9 and 10).** The runs of 2026-12-23 show red then green on both models for
the first ten cases, with one exception: "nothing ingested" on sonnet **passed on the old copy** in the run
(`20261223-030938`); its red is an offline re-score of one check narrowed afterwards. Three reds are thin (talk-first,
talk-other, opus resume-linked: one check each). The two cases added later (resume-unpublished, second-resume) were
never run against `cb67a41`. Seven of the twelve cases (renamed-choice, nothing-ingested, build-refused, write-fails,
rebuild, talk-first, talk-other) have **not run since the six fix rounds**.

**Paid run of 2026-12-24** (`20261224-125942-red-green-5f8d0f8`; old copy `5f8d0f8`, which already had the feature):
new copy 10 of 10, old copy 9 of 10, NOT RED THEN GREEN.
- Supports: the five cases' behaviours hold on the delivered text (publish-unavailable, resume-linked,
  resume-unpublished, second-resume, talk-finished). Three of the five (publish-unavailable, resume-linked,
  talk-finished) have baseline entries, with no regression. **resume-unpublished and second-resume have no entry in
  either `baseline-sonnet.json` or `baseline-opus.json`**, so nothing would flag them regressing.
- Does not support: that any fix-round wording was needed (the one old failure, sonnet publish-unavailable, was on
  "print the models before spawning any helper", which this change does not touch); anything about the other seven
  cases; a yes to the release question; a checker-held row; a real publish.
- The permission denials listed under "Failed checks" are the report listing every denial; the cases passed, and the
  suite's check fails a case on any denial that is not the read-guard's, Skill's or a blocked outside tool's.

**Step 12, what is open.** Recorded as done: the real cycle `2026-12-23-01` (24 rows), the look query before and after,
a private publish, `db` declared, the link recorded and in the report, Mark's two marks, and the page rebuilt in place
on 2026-12-24 with the marks still there. Open: (a) no row's talk was opened or shaped by a mark (moved to card #297
on Mark's word; the move does not meet the done line, and step 10's "that read is shown by step 12" is unmet with it);
(b) the plan asks for a publish from a headless session with an unattended cycle's permissions on a throwaway run
folder; the record says only that the real cycle ran `--no-confirm-discovery` and the publish was "created without a
prompt", not that it was a headless session; (c) Mark's word on the step is not recorded. Also still to come, per
`checkpoints.md` and the task brief: a second real cycle and the install.

## Layer 6: bar unmoved

`python C:/Users/mark/.claude/skills/constraint-driven-development/scripts/floor-guard.py --base cb67a41`, exit 1:

    floor-guard: 6 floor violation(s):
      [silenced-checker] scripts/wiki-review-page.py: from _atomic_io import atomic_write_text  # noqa: E402
      [silenced-checker] scripts/wiki-review-page.py: from _cycle_common import entries, staged  # noqa: E402
      [silenced-checker] scripts/wiki-review-page.py: from _entry_checks import split_frontmatter  # noqa: E402
      [silenced-checker] scripts/wiki-review-page.py: from _wiki_config import DEFAULT_TOPIC_FALLBACK, topic_root  # noqa: E402
      [silenced-checker] tests/scripts/_review_page_fixture.py: stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
      [silenced-checker] tests/scripts/_review_page_fixture.py: except Exception as e:  # noqa: BLE001  (a crash is a failed check, not the end of the file)
    floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception

What it means: six new suppression comments, four for imports that follow a `sys.path` change and two in a test
helper. I saw no behaviour hidden by them, but each is a new suppression with no approval. An earlier change removed
the same import pattern to pass this layer (the freeze record's "fix-5 after verify 1" reason). No `CONSTRAINTS.md`
exists.

## Layer 7: in scope

`python C:/Users/mark/.claude/skills/verifying-before-done/scripts/scope-guard.py check --artifact-dir .../290-ingest-review-page`:

    scope-guard: PASS - 28 touched file(s), all inside the declared scope (...)
    scope-guard: exit 0 - PASS: every touched file is inside the declared scope

## Layer 8: tests bite

Off by the project's signed setting (quoted in the layer line above). No mutation verdict exists for this change; the
hand mutation passes in `implement-log.md` are the developer's record and were not re-run.

## Also checked (not layers)

**ruff on `tests/skills/wiki-cycle/check.py`** (`uv run ruff check`, the fixed point's text fed on stdin under the same
file name): at `cb67a41` "Found 56 errors." (40 E741, 10 E731, 4 E402, 2 F841), now "Found 59 errors." (42, 11, 4, 2).
So the change adds three findings (two E741, one E731); "59 before and after" does not hold against the fixed point.
Other files were not compared.

**The unreviewed sentence** (`reference.md`, held-row bullet), read against `SKILL.md` Step 9 and `wiki-promote.py`:
- True to the script: `--auto` holds an unsure entry until `unsure.yes_at` is set; `--unsure-yes` writes only that; a
  checker hold or a broken sidecar is a problem that still holds after a yes; `--check` prints `ERR` (exit 1) or
  `NOTE unsure:` (exit 0). I found no path in that text that releases a hold without the yes to the question.
- One gap: it says to "carry out the yes or the no as `SKILL.md` Step 9 says", but Step 9 gives a "no" action only for
  a fake-looking repo (move to `_inbox/rejected/`). For an ordinary unsure repo there is no "no" to carry out; the entry
  simply stays staged and held. Wording, not an unsafe release.
- "No mark, "go" or other yes here releases a promotion hold" reads against the next sentence's "released only by a yes"
  (review's SPEC7-3, left).
- No review lens has read it, and no model run has answered the question.

**Other things noticed**
- `tests/skills/PENDING.md` still says of five cases "These five have not been run by a model yet" and "Still no model
  run of the five". The 2026-12-24 run ran them.
- The rebuild's tool name (`publish_version`) is unproven: `doubt-log.md` records that step 6 published the new version
  with `publish_files` and `base_version`, and the 2026-12-24 rebuild does not record which tool it used.
- The installed wiki-scripts environment lacked `markdown_it` at step 12 (`checkpoints.md`); to check after the install.

## What would settle each failure, and where it goes

| Failure | Settled by | Back to |
|---|---|---|
| bar unmoved (6 suppressions) | remove them (in a form that needs none), then re-run floor-guard; or Mark approves them, which stays a named FAIL with the approval beside it | implement |
| coverage: rows at `none` | cases by `eval-case-writer` or tests at the plan's seams; for what no case can reach (publish, look-first, db failure, artifact gone), the plan marking them manual with the check run | implement; plan for the manual markings |
| coverage: seven cases not run since the fix rounds | run them (paid, on Mark's yes) | requester |
| two cases with no baseline entry | add their entries to both baselines from the 2026-12-24 results | implement |
| coverage: step 12 | the row talk with `db_list` (#297), a headless unattended publish, Mark's word; or Mark accepts them as open, recorded as an approved FAIL | requester / the live check |
| six unfrozen tests (does not fail layer 4) | `check-freeze.py freeze` with a `--green-reason`; for the refused one, on Mark's word | implement / requester |

VERDICT: FAIL — coverage, bar unmoved
