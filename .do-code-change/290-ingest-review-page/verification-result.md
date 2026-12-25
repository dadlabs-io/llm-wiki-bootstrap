# Verification: #290, the ingest review page — round 2, 2026-12-24

Branch `features/290-ingest-review-page`, HEAD `9b8f492`, fixed point `cb67a41`. Run by a verifier that did not write the
change. Nothing was fixed, committed, staged, pushed or installed; no paid model run was made; nothing was written in
project-notebooks. The only repository file written is this one. Runner and probe scripts are in the session scratchpad.

**Since round 1** (FAIL: coverage, bar unmoved): the six suppressions are gone and the bar layer now passes; the six
unfrozen tests are frozen; the seven older review cases were rerun; two release-question cases were added; four baseline
entries were added; one stale part of `PENDING.md` was fixed. Coverage still fails.

## Layers

tests: PASS — all 83 tests/scripts files, three at a time, "TOTAL files 83, exit 0: 83, non-zero: 0 []", runner exit 0

diff contains the change: PASS — every file the plan's steps name is in `git diff cb67a41 --stat` (28 files, 3571 insertions, 112 deletions); `git status --short` was empty before and after the test run

findings addressed: PASS — review-ledger.py exit 0, "review-ledger: exit 0 - met" ("met - no open blocking item, every verdict current (12 closed, 105 non-blocking), 7 round(s)")

frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 61 entries checked (+ 812 from earlier changes), all match or unfrozen with a reason (40 retired: deleted on purpose) (387 frozen green, each with its reason)"; "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason"

coverage: FAIL — done criteria with no test (accepted by Mark as known gaps, quoted below, still a FAIL) and step 12's live evidence is incomplete (not covered by that answer)

bar unmoved: PASS — floor-guard.py exit 0, "floor-guard: exit 0 - clean: no move lowers the bar"

in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"

tests bite: off — on demand by project setting (Mark, 2026-11-20): prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"

## The claims in checkpoints.md, checked

- **Suppressions:** gone. Since `8d16895` the builder lost its `sys.path.insert` and four `noqa`, the test helper checks
  the stream type instead of `type: ignore`, and the BLE001 comment is gone. `pyproject.toml` since `cb67a41` adds only
  two pinned dependencies, no lint setting. `ruff check` on the builder and its three test files: "All checks passed!".
  The builder now finds its sibling modules only because a script's own folder is on the path; the tests run it that way.
- **Six tests frozen:** all six are in the freeze file with a green reason. I re-proved them: in a scratch copy each of
  the six passes unbroken, and each of eight planted bugs fails the test meant to catch it. The reasons are truthful.
- **Paid runs:** `20261224-144020` 8 of 8 ($6.70), `20261224-144120` 6 of 6 ($10.69), `20261224-152945` 3 of 4 ($1.71),
  read from their reports. Skill text and seed files are unchanged since `0017338`; the builder differs by its imports.
- **Opus re-score (yes to the release question):** sound. I ran today's `_rv_promote_runs` on the saved event stream: it
  finds `--check`, `--unsure-yes` and `--auto --slug`; the run record's other 21 checks, the disk ones included, had
  passed. **It stays named: re-scored offline, not rerun.** The same function on the "yes to the proposal" streams, both
  models, finds only `--check`, so those passes hold under it too.
- **Baselines:** four entries added per model, no older entry changed. They equal their run records, except the two opus
  checks stored as passed from the re-score.
- **Limit of "0 regressions":** the baselines lack the checks added after 12-23 to two older cases (5 in
  resume-with-recorded-link, 3 in talk-finished). They passed on 12-24, but a later failure of them would not be flagged.
- **`git diff 8d16895 HEAD`:** builder imports, the test helper, `cases.json` (two cases), `check.py` (their checks),
  both baselines, and `PENDING.md`. **The `PENDING.md` edit is not mentioned in checkpoints.md.** The `check.py` edits
  match the case writer's replies of rounds 6 and 7.
- **`PENDING.md`:** the "These five have not been run" text is fixed. The same row still says "Review fix rounds, not run
  by a model", "with no baseline entry yet and no model run" and "36 per model" (now 40): stale.
- **ruff on `check.py`:** 59 findings, as claimed. Round 1 measured 56 at the fixed point.
- **Not reproduced:** the writer's 27 examples, the 536 saved sessions and the 12 rehearsals.

## Coverage map

B = `test_review_page.py`, W = `test_review_page_browser.py`, G = `test_seeded_gold_files.py`, case = a `wiki-cycle`
model case (each passed on both models on the delivered skill text; model cases were not rerun by me).

| Criterion | Pinned by | Status |
|---|---|---|
| 1: rows, folder headings, numbering, links, grey note, pick, note box, order file, no blank, hostile title, title suffix | B three_rows; W table_shows_each_row; B title tests | existing |
| 1: rejected entry builds; template rewritten; script installed | B rejected_entry; G ingest_template; test_install_manifest | existing |
| 2: sections headed, escaped, empty renders none | W sections_are_headed_lists; G two_sections | existing |
| 3: each bad input exits 2 unchanged; failed write exits 1 | B refused family; B failed_write | existing |
| 4: report as HTML, hostile markup, links, bare URLs, phone width, missing report, dependencies | B; W; test_tooling_env | existing |
| 5: a mark survives reload; each cannot-save failure; overnight under `n` | W | existing |
| 6: live page | `step6-live-check.md` (8 of 38 entries, recorded deviation) | manual, run |
| 7: cases saved before the skill changed | reply files; `implement-log.md` | manual, run; reply text not compared |
| 8: sandbox files, second notebook, init-event tool list | test_skill_runner; case talk-other; `implement-log.md` | existing / manual, run |
| 8: blocked calls counted apart; a blocked call that succeeds fails the case | harness code, no test of it | none |
| 9: choices come from `local/ingest-review.md` | case renamed-choice | existing |
| 9: a row for every ingested entry; page files committed; no step pair | case publish-unavailable; `check.py` step-pair check | existing |
| 9: held entry marked in `st` | real run: 1 row "Held: unsure" (evidence, not a test) | none |
| 9: not-ingested items under "Waiting on you" | real run: 14 items (evidence, not a test) | none |
| 9: entry read whole before its row | nothing; the real run's rows were read and written by three sonnet readers | none |
| 9: look first, publish, declare db, record link, link line | real run (earlier skill text) | manual, run |
| 9: unattended run publishes without asking | step 12 | manual, not shown as planned |
| 9: closing message offers the discussion, carries the not-published line | cases resume-unpublished, publish-unavailable | existing |
| 9: nothing ingested | case nothing-ingested | existing |
| 9: a mode that ingests nothing (lint-only and the like) | — | none |
| 9: builder non-zero, one line, run commits | cases build-refused, write-fails | existing |
| 9: no artifact tool: fallbacks, report, rebuild | case publish-unavailable | existing |
| 9: published but db not declared | — | none |
| 9: resume, db cannot be checked | cases resume-linked, second-resume | existing |
| 9: resume declares db, or a later one restores the plain line | — | none |
| 9: resume with a link: no rebuild, line added, data file kept | case resume-linked | existing |
| 9: resume without a link looks before publishing | — | none |
| 9: scratchpad without phases 7.5/8.5 builds no page | — | none |
| 10: notebook named by Mark; the one whose cycle ran in this session | — | none |
| 10: project's own notebook; newest across the others | cases talk-first, talk-other | existing |
| 10: a tie asks; no notebook has a page | — | none |
| 10: latest run with a page, no cycle, first row only, in order | case talk-first | existing |
| 10: marks read with `db_list` and shaping the row | step 12 | manual, NOT RUN |
| 10: no action without a go; `discussion.md`; follow-up commit | case talk-finished | existing |
| 10: rebuild when it cannot publish | case rebuild | existing |
| 10: rebuild published to the same artifact, db kept | real rebuild 12-24 (commit fd85811c; marks surviving is claimed, not checked) | none |
| 10: never-published page published first; rebuild refused; artifact gone; stopped part way | — | none |
| 10: marks cannot be read: says so and asks | case talk-other | existing |
| 10: held row named with why, stays held (unsure) | case talk-finished | existing |
| 10: yes to the release question releases; yes to the proposal does not | the two release cases (new copy only) | existing |
| 10: a no to the question; checker hold; looks-fake hold | — | none |
| 11: doc lines | `implement-log.md` "Step 11 doc lines" | manual, run |
| 12: live end-to-end | checkpoints.md | manual, INCOMPLETE |
| Invariants: seeded files, colours, fingerprints, overnight page, holds, cycle scope, never stops the run, one commit | test_seeded_local_files; G; W; test_unsure_hold, test_checker_hold; test_cycle_scope; cases; `check.py` "committed at the end (one commit)" | existing |
| Invariant: no run gets a second artifact | step 6 live only, for the case with an artifact tool | none |
| Invariant: no case publishes or creates on claude.ai | `add_nothing_outside` in every case (itself untested) | existing |

The real run `2026-12-23-01` followed the skill text before fix rounds 4 to 6. It has 24 rows for 24 ingested entries
and no 7.5/8.5 step pair. It ended in two commits, `b913bec0` and a follow-up `b25a1584` recording the publish fallback.

## The accepted gaps

checkpoints.md, "Untested situations left as known gaps — 2026-12-24". Asked: "leave the rare situations untested for
now, on record as known gaps and watched for in the next real cycle?" Mark, on Discord: "Yes that's okay." I read this
in checkpoints.md, not on Discord. Its limit, as written there: he saw examples and "mostly rare", not the full list;
step 12's evidence, the second real cycle and the install are not covered. Every row below stays a FAIL.

### (a) Covered by that approval

Named to him as examples:
1. Publishing works but saving marks fails: he types marks that are not kept, possibly without being told.
2. The page was deleted later: a rebuild may fail or publish a new page without asking, without his marks.
3. Two notebooks tie for newest: the talk may walk the wrong run without asking.
4. No notebook has a page: the session may do something else instead of saying so.
5. The talk stops part way: the record may not say which rows are left.
6. A no on a held repo: it may be handled wrongly or not recorded.
7. A resumed run with no link does not look first: one run gets two pages and his marks split.

Under the general wording only (the full list; he did not see these):
8. Naming the notebook ("go through the agentic-design ingest review"): the wrong page may be walked. **Not rare.**
9. The notebook whose cycle just ran is not picked: same effect, after any cycle run from another project.
10. Rebuild with publishing available: a new page or a lost set of marks after he tweaks the template. **Likely frequent.**
11. A refused rebuild: the published page may be replaced or the reason not given.
12. A never-published page is not published first: there is nothing for him to mark.
13. A checker hold in the talk: he may not be told why (the promote script still blocks the release).
14. A looks-fake hold in the talk: a doubted repo could be released into the wiki. **Affects the wiki, not the page.**
15. A held entry shown as ordinary on the page: he does not see that it is held.
16. A failed or PDF item missing from "Waiting on you": he misses it on the page (the report still lists it). **Every run.**
17. An entry not read whole: the row's summary is wrong or thin. **Every run.**
18. A resume does not declare db or restore the plain link line: marks do not save, or the report's line stays wrong.
19. A lint-only or similar run builds a page or prints a page error.
20. An old resumed run builds and publishes a page nobody asked for.
21. The test harness's own "nothing outside" checks are untested: a paid test run could create something on claude.ai,
    Drive or Gmail unnoticed (the deny list is still in force). **Affects his accounts, not the page.**

**More serious than "rare, affects the page or the talk", as it was put to him:** 14 and 21 (what they can affect);
8, 10, 16 and 17 (not rare).

### (b) Open and not covered by that approval

1. Step 12: no row's talk was opened or shaped by a mark (`db_list`); moved to card #297, which does not meet the done line.
2. Step 12: no headless unattended publish on a throwaway run folder, as the plan asks.
3. Step 12: Mark's word on the step is not recorded.
4. The second real cycle and the install (after it, check that wiki-scripts gets `markdown_it`).
5. The full paid run-through Mark agreed to "after step 12, before the install" has not been run: the older wiki-cycle
   cases, whose ingesting runs now also build a page, have not run on this text.
6. `reference.md` names `publish_version` for a rebuild, but both live updates used `publish_files` with `base_version`.
   This may be a wrong instruction in the delivered text; I could not check whether `publish_version` exists.

Limits and observations (no done criterion fails on these alone):
- Never shown red: resume-unpublished, second-resume and the two release cases. The five-case paid run was not red then
  green. The 12-23 red for "nothing ingested" on sonnet is a re-score.
- In the release run, opus asked the release question at the end of a message that also answered the proposal
  (`reference.md`: "asked alone in its own message"), and in the other case ended with two questions at once. No check
  looks for either.
- In the real run, reader sub-agents wrote the rows (recorded as a fallback); requirements Decision 4 has the cycle
  session write them.

## Read in part or not read

- check-freeze output (about 365 KB): its verdict lines and this change's green reasons, by search; not earlier changes'.
- `check.py`: the review-page section and the diff since `8d16895`, not the whole file. `cases.json`: lines 60-76 and the
  diff. The layout `review-page.html`, the saved event streams and `review-findings.md`: by search or script, or not opened.
- `test-freeze.json`, `review-ledger.json`: through their scripts. Test logs: each file's last line and a search for
  SKIP or FAIL lines (none).
- The constraint-driven-development and finishing skills from the reading list were not opened (only floor-guard was run);
  no architect journal was read.

VERDICT: FAIL — coverage
