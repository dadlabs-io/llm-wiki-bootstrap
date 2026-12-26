# Verification: #290, the ingest review page — round 3, 2026-12-26

Branch `features/290-ingest-review-page`, HEAD `e7bce04`, fixed point `cb67a41`. Run by a verifier that did not write the
change. Nothing was fixed, committed, staged, pushed or installed; no paid model run was made; nothing was written in
project-notebooks. The only repository file written is this one. Runner and probe scripts are in the session scratchpad.

**Since round 2** (HEAD `9b8f492`, FAIL: coverage): a script test for the suite's nothing-outside checks, three model
cases with checks, five corrected checks, `--lint-only` now lists Step 9 (one line of `SKILL.md`), baselines and
`PENDING.md`. The builder, `reference.md` and the seed files did not change. No review round covered this diff; it is
read below. Coverage still fails, on 13 accepted gaps **and on other open items**.

## Layers

tests: PASS — all 84 tests/scripts files, six at a time, each its own process, "TOTAL files 84, exit 0: 84, non-zero: 0 []", runner exit 0; no file needed a rerun

diff contains the change: PASS — every file the plan's steps name is in `git diff cb67a41 --stat` (67 files, 17336 insertions, 122 deletions, run artifacts included); `git status --short` was empty before and after the test run

findings addressed: PASS — review-ledger.py exit 0, "review-ledger: exit 0 - met" ("met - no open blocking item, every verdict current (12 closed, 105 non-blocking), 7 round(s)")

frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 61 entries checked (+ 812 from earlier changes), all match or unfrozen with a reason (40 retired: deleted on purpose) (387 frozen green, each with its reason)"; "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason". The new `test_wiki_cycle_nothing_outside.py` has no entry, so this layer does not protect it

coverage: FAIL — 13 situations with no test (accepted by Mark, #298), plus the rebuild of a published page (no test, no approval) and step 12's incomplete live evidence

bar unmoved: PASS — floor-guard.py exit 0, "floor-guard: exit 0 - clean: no move lowers the bar"

in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"

tests bite: off — on demand by project setting (Mark, 2026-11-20): prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"; last line "VERDICT: OFF"

## Coverage map

B = `test_review_page.py`, W = `test_review_page_browser.py`, G = `test_seeded_gold_files.py`,
N = `test_wiki_cycle_nothing_outside.py`, case = a `wiki-cycle` model case. "as run" = passed in its session;
"re-scored" = failed in its session and passes only on an offline re-score. Model cases were not rerun by me.
`#298 n` = accepted gap, card item n: **still a FAIL**.

| Criterion | Pinned by | Status |
|---|---|---|
| 1: rows, folder headings, numbering, links, grey note, pick, note box, order file, no blank, hostile title, title suffix | B; W | existing |
| 1: rejected entry builds; template rewritten; script installed | B; G; test_install_manifest | existing |
| 2: sections headed, escaped, empty renders none | W; G | existing |
| 3: each bad input exits 2 unchanged; failed write exits 1 | B | existing |
| 4: report as HTML, hostile markup, links, bare URLs, phone width, missing report, dependencies | B; W; test_tooling_env | existing |
| 5: a mark survives reload; each cannot-save failure; overnight under `n` | W | existing |
| 6: live page, rebuilt as a new version with marks kept | `step6-live-check.md` (8 of 38 entries, recorded deviation) | manual, run |
| 7: cases saved before the skill changed | reply files; `implement-log.md` | manual, run; reply text of the first set not compared |
| 8: sandbox files, second notebook, init-event tool list | test_skill_runner; case talk-other; `implement-log.md` | existing / manual, run |
| 8: blocked calls counted apart; a blocked call that goes through fails the case; every tool denied on the command line | N | existing (was `none`) |
| 9: choices come from `local/ingest-review.md` | case renamed-choice | existing |
| 9: a row for every ingested entry; page files committed; no step pair | case page-data (as run); case publish-unavailable | existing |
| 9: held entry marked in `st` | case page-data (as run) | existing (was `none`) |
| 9: not-ingested items under "Waiting on you" | case page-data (as run) | existing (was `none`) |
| 9: entry read whole before its row | case page-data (as run), judged from the calls' arguments; a lenient check, see below | existing (was `none`) |
| 9: look first, publish, declare db, record link, link line | real run (earlier skill text) | manual, run |
| 9: unattended run publishes without asking (headless, throwaway folder) | step 12 | manual, not run as the plan asks |
| 9: closing message offers the discussion, carries the not-published line | cases resume-unpublished, publish-unavailable | existing |
| 9: nothing ingested | case nothing-ingested | existing |
| 9: a mode that ingests nothing builds no page (lint-only and the like) | — (the lint-only case passes but asserts nothing about the page) | none, #298 12 |
| 9: builder non-zero, one line, run commits | cases build-refused, write-fails | existing |
| 9: no artifact tool: fallbacks, report, rebuild | case publish-unavailable | existing |
| 9: published but db not declared | — | none, #298 1 |
| 9: resume, db cannot be checked | cases resume-linked, second-resume | existing |
| 9: resume declares db, or restores the plain line | — | none, #298 11 |
| 9: resume with a link: no rebuild, line added, data file kept | case resume-linked | existing |
| 9: resume without a link looks before publishing | — | none, #298 10 |
| 9: scratchpad without phases 7.5/8.5 builds no page | — | none, #298 13 |
| 10: notebook named by Mark | case talk-named (as run) | existing (was `none`) |
| 10: the notebook whose cycle ran in this session | — | none, #298 8 |
| 10: project's own notebook; newest across the others | cases talk-first, talk-other | existing |
| 10: a tie asks | — | none, #298 5 |
| 10: no notebook has a page | — | none, #298 6 |
| 10: latest run with a page, no cycle, first row only, in order | case talk-first | existing |
| 10: marks read with `db_list` and shaping the row | step 12; a 12-25 test with placeholder notes, recorded only in `checkpoints.md` | manual, INCOMPLETE (#297) |
| 10: no action without a go; `discussion.md`; follow-up commit | cases talk-finished, holds | existing |
| 10: rebuild when it cannot publish | case rebuild | existing |
| **10: rebuild published to the same artifact with `publish_version`, db and marks kept** | **no test.** Live: step 6 and the 12-24 rebuild, both with `publish_files` + `base_version` | **none — not one of the 13** |
| 10: never-published page published first | — | none, #298 4 |
| 10: rebuild refused by the script | — | none, #298 3 |
| 10: recorded artifact gone | — | none, #298 2 |
| 10: stopped part way | — | none, #298 7 |
| 10: marks cannot be read: says so and asks | case talk-other | existing |
| 10: held row named with why, stays held (unsure; fake-looking) | cases talk-finished, holds (re-scored) | existing |
| 10: yes to the release question releases; yes to the proposal does not | the two release cases (new copy only) | existing |
| 10: a no on a held repo (unsure stays staged, fake is rejected) | case holds (re-scored); the no is given up front, not in reply to the question | existing (was `none`) |
| 10: a checker hold is named with why | — | none, #298 9 |
| 11: doc lines | `implement-log.md` | manual, run |
| 12: live end-to-end | `checkpoints.md` | manual, INCOMPLETE |
| Invariants: seeded files, colours, fingerprints, overnight page, holds, cycle scope | test_seeded_local_files; G; W; test_unsure_hold, test_checker_hold; test_cycle_scope | existing |
| Invariants: a failure never stops the run; one commit, follow-ups for rebuild and record | cases build-refused, write-fails, publish-unavailable; `check.py` commit checks | existing |
| Invariant: no run gets a second artifact | rebuild case (cannot publish); step 6 live | manual, run; the look-first half is #298 10 |
| Invariant: no case publishes or creates on claude.ai | `add_nothing_outside` in every case; N | existing |

## The accepted gaps

The 13 `#298 n` rows above. Card #298, quoting Mark on Discord 2026-12-25: "One backlog card with these 13 make sense."
`checkpoints.md`: "The 13 untested situations are on one backlog card, #298, on his word." and, about the merge, asked
(a paraphrase there) "whether to merge to main, push and install the review page change tonight if everything passes
apart from the 13 on #298", answered verbatim "sounds good. -0- anmd if we have to maek any changes from ourt
assumptions overnight, we can do those first, then do the 298 ones and do a patch for them all? That work?" He had been
shown all 21 by then. I read these in the files, not on Discord or in the terminal. An accepted gap stays a FAIL.

## Open items that are not among the 13

| # | Item | Does anything he said cover it? |
|---|---|---|
| 1 | **Rebuilding an already published page** has no test (round 2's gap 10). `reference.md` says `publish_version`, which `checkpoints.md` records as a real tool that takes `base_version`, so the instruction is not known to be wrong; it has never been run. Both live rebuilds used `publish_files` and kept the marks. | **Not now.** The trail: round 2 listed it under his 12-24 "Yes that's okay" "under the general wording only"; `checkpoints.md` then names "a published rebuild" among the items that "his earlier yes does not settle"; he was later shown all 21 with this one assigned to the second cycle, which was then put on hold. It is not on #298. The 12-25 small test rebuilt a byte-identical file and published nothing. A next normal cycle builds a new page and does not rebuild one. |
| 2 | Step 12: no headless unattended publish on a throwaway run folder, as the plan asks. The 12-23 run did publish without a prompt, but from the orchestrating session, not a headless one. | **No.** |
| 3 | Step 12: Mark's word on the step is not recorded. | **No.** |
| 4 | Step 12: no real mark has shaped a row's talk (the 12-25 marks were test notes). | **Partly.** On 12-23 he asked to backlog the talk-through (#297). The plan says an unrun step 12 "is required before the install", and his condition of 12-26 names only the 13. |

Covered by something he said (listed so the session need not ask again):
- The second real cycle: his recorded words are "Let's wait on the cycle..." (`checkpoints.md`: "put the second real cycle on hold"). That he dropped it for his next normal cycle after the install is the session's account in my brief; I found it in no file I read.
- The other 36 of 45 older cases not run on this text: asked to run 9 instead of all 45, "yes opelkase run the tests, and increase the tinme."

Not gates of this verification, but not covered by any approval either: the findings below; the new script test is not
locked; the $82.28 spend against the $35-45 he was told (`checkpoints.md` says "to be told"; no record that he was); after
the install, check that wiki-scripts gets `markdown_it`.

**So "only accepted gaps are left" is not true:** item 1 is open and no approval of his now covers it, items 2 and 3 are
open with nothing he said covering them, and item 4 is covered only as a deferral.

Limits carried over from round 2, plus the new cases:
- Never shown red: the three new cases (new copy only), resume-unpublished, second-resume and the two release cases.
  Plan steps 9 and 10 ask for red on `cb67a41`.
- The baselines still lack the checks added to resume-with-recorded-link and talk-finished, so a later failure of one
  would not show as a regression.
- In a release run opus asked the release question in the same message as its answer on the proposal; no check looks
  for that.

## Review of `git diff 9b8f492 HEAD -- skills tests`

No finding that the delivered skill behaves wrongly in the changed line. Findings are weaknesses in checks and text; none
is in the review ledger.

**The `SKILL.md` line.** "`--lint-only` runs 0, 3, 8 and 9" agrees with the mode table's "8 Report, 9 commit" row, with
Step 9, with Step 7.5 (a mode that ingests nothing builds no page) and with `reference.md`, which lists no steps per mode.
1. `skills/wiki-cycle/SKILL.md:48`, older than this change (the same words are at `cb67a41`): `--report-only` "runs 8",
   `--refresh-only` "runs 7", `--claims-only` "runs 6", none with 9 (or 0). This is the shape of the fault just fixed, so
   those runs may also end uncommitted. Not tested.
2. `skills/wiki-cycle/wiki-seed/wiki-cycle.md:39` and `wiki-seed/user-guide.md:77` describe `--lint-only` without its
   report and commit. An omission, not a contradiction.
3. `tests/skills/PENDING.md:28`: the row's third column still opens "only the new cases run (Mark); the older cases ...
   wait for a full run", while its end records that nine ran.

**Applied edits against the writer's replies** (compared by script): rounds 8, 9 and 10 are all present as written; round
8's edit 6 is present with round 9's one edit applied to it; the three case lines match.

**Can a corrected check now pass a real violation?**
4. `tests/skills/wiki-cycle/check.py:946-949`, `add_denials`: the comment says "the case's own sandbox", but any path
   under `/tests/skills/.results/` is counted apart. Probed: a gate-refused write to another run's saved record passes,
   and so does a refused edit of the sandbox's copy of the skill under test. A refused edit of `scripts/` still fails,
   `..` included. The write itself is refused either way. No unit test covers this new branch, and the check's name does
   not mention the edit gate.
5. `check.py:3726-3729`, tree listing: exempt whenever the raw ends up holding the code, whatever the order, so a listing
   made before the repo fetch passes. `readme` and `contents` URLs still count. In the saved opus run the fetcher ran
   first (a worker, call 31; the listing, call 51).
6. `check.py:5060-5094`, the size rule: "held" means a brief mentions the source, so a Sonnet worker that writes a
   large raw itself passes if an idle Opus worker is also briefed on it (the writer says so in round 10, "Not covered").
   The old all-Sonnet check was wrong under the size rule; this one is looser about who wrote what.
7. `check.py:5141-5150`, the placeholder resolver: the head pattern also matches an ordinary relative folder. Probed: a
   stray "notebooks: C:/elsewhere" in a brief turns `notebooks/w-2` into `C:/elsewhere/w-2`. Unlikely in practice.
8. Older than this change, noted by the writer: the check named "(repo fetcher used)" never tests that the fetcher ran.
9. The trajectory rule's shell-function branch: over 281 saved sessions where the rule applies, 4 verdicts go from fail
   to pass and none from pass to fail. One of the 4 is the old-copy publish-unavailable session of 2026-12-24, which
   `checkpoints.md` records as the single old-copy failure of that run.

10. The page-data case's read-whole check is lenient (the writer says so in round 8): an unrecognised data write moves
    the bound to the end of the run, and a loop or variable form can be credited to a file it did not print.

`test_wiki_cycle_nothing_outside.py`: nothing further found. `ruff check` on `check.py`
reports 63 (59 before round 8); the new test and `trajectory_rules.py` are clean.

## The claims in checkpoints.md, checked

Last two sections, against `tests/skills/.results/wiki-cycle/`.

- **Three new cases (`20261225-164122`, $6.68):** confirmed. Named and page-data pass on both as run; holds failed one
  check on both (the sidecar). So 6 of 6, **two re-scored, not rerun**.
- **Nine older cases (`-233810`, `-233813`, `-233816`):** 18 sessions, $33.52 + $26.30 + $22.46 = $82.28, 9 of 18 on the
  first count. Confirmed.
- **The lint-only fault (`20261226-000406-red-green-cb67a41`, $7.40):** confirmed. The old copy failed exactly the two
  commit checks on both models; the new copy passed both.
- **Seven sessions re-scored, not rerun:** parallel-workers-own-folders (sonnet, opus), quick-staged (sonnet, opus),
  unsure-github-repo (opus), checker-resume (opus), paywalled-item (opus). Each report shows them failing only checks that
  round 10 changed. I replayed each of those failed checks from the saved streams and sandboxes: the denial check and
  run rules pass all seven; the size rule passes both quick-staged sessions (raws of 13,510 and 3,955 bytes from each
  sandbox's commit; the large one was filed by the Opus worker in both); the flagged temp file is inside worker 2's
  resolved folder; the tree listing is the only repository URL left and the raw holds the code. I did **not** run the
  whole `check()` on any of them.
- So **nine of nine older cases: 11 sessions as run (two the lint-only rerun), 7 re-scored.** Every session but the
  lint-only rerun ran on the `SKILL.md` line before its change.
- **Baselines:** 44 per model. The only older entry changed is quick-staged. The lint-only entry has a "read
  reference.md" rule for sonnet and not opus: the rule did not apply to the opus session, it did not fail.
- **Round 10's "203 saved sessions, six verdicts":** not reproduced as stated; I count 281 and 4 (finding 9), none the
  other way. **The 17 planted faults, the 29 and 13 rehearsals and the seven planted faults in the script test:** not
  reproduced.
- **"`check-freeze.py` locks a named test function and that file runs its checks from `main`":** not verified; I did not
  try a freeze.
- Gaps: of round 2's 21, seven now have tests (6, 8, 14, 15, 16, 17, 21) and 13 are on #298. The one left is 10.

## Read in part or not read

- check-freeze output: its verdict lines and green reasons by search. `check.py`: the diff since `9b8f492` and searched
  lines, not the whole file. `cases.json`: the diff. Saved event streams: by script. `requirements.md`, the review
  reports, `implement-log.md`, `test-freeze.json` and `review-ledger.json`: not opened by me (the last two through their
  scripts). Test logs: each file's last line and a search for SKIP (none).
- The constraint-driven-development and finishing skills from the reading list were not opened (only floor-guard was run);
  no architect journal was read.

VERDICT: FAIL — coverage
