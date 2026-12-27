# Checkpoints: 298-ingest-review-page-patch

## Requirements confirmation — 2026-12-26

- Decision 1 (how the five publishing situations are tested), asked with the by-hand alternative. Mark, in the terminal, chose: "Stand-in tool (Recommended)".
- The requirements as a whole. Mark, in the terminal, after being shown the summary, the exclusions and the file: "isnt that the list we alreadyt signed off on, you are just confirming?" The session answered yes, said it would run the full process on its own branch, and asked "Want me to start the patch now?" Mark: "patch please".

Size: full — recommended by the session (Decision 1 adds a stand-in tool server, an open design choice, and more than one skill and script change); accepted by "patch please"
Branch: features/298-ingest-review-page-patch

## Plan confirmation — 2026-12-26

Asked one at a time in the terminal; Mark's chosen option, verbatim:

1. Test seams, saved sessions for the five tightened checks: "Yes, use saved ones (Recommended)"
2. The case writer may replace the named existing checks: "Yes, replace them (Recommended)"
3. `publish_files` for every publish and rebuild: "Every page (Recommended)"
4. The spend, $51.90 planned and $70.80 at most: "Yes (Recommended)"
5. If the old rebuild text already passes: "Accept it, keep the fix (Recommended)"
6. After a fixed instruction: "Same test again (Recommended)"
7. Item 12: "Use the saved run (Recommended)"
8. The red-team's eight disputed points, shown on a page with a note box each (https://claude.ai/artifact/RMCoaS1QaTg4jvifPedA3d). His note on each of the eight: "nothing to do". In the terminal: "ok the list of 8 -- yeah they are minor and not required I agree with you (answsers updated)". All eight disputes are accepted; the plan does not change for them.
9. Trivial stakes for steps 2, 3, 24 and 27, and the sign-off of the plan: "Yes, and start building (Recommended)"

The red-team's four kill-assumptions: the two marked choice are answers 5 and 6 above; the two marked plan error were fixed in the plan before this checkpoint. The plan review's one choice is answer 7; its eight plan errors were fixed before this checkpoint.

Final spend after answer 7: $48.40 planned for 50 sessions, at most $67.30 for 64. Not covered: the 36 older cases and the install, each its own yes.

Load-bearing? Yes for the spend and for what closes the rebuild step; the rest confirmed the plan as written.

Size: full — unchanged

## Docs — 2026-12-26

- Written, before any code: `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `wiki-seed/user-guide.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `tests/skills/README.md`, `tests/skills/PENDING.md`, `CHANGELOG.md`.
- docs: no notebook commit, so no hash and no prior HEAD. The three `wiki:` entries of `## Docs` were not written in this pass: the plan writes them at the final docs pass, after the install (step 27).
- `--report-only`, `--refresh-only` and `--claims-only`: their lines in both usage pages were left as they are; the revisit after slice C changes the line of each mode whose text changed.
- `PENDING.md` and `CHANGELOG.md` claim no result for #298. The revisits fill in run ids, verdicts, costs, case ids and any mode that changed.

## Plan order corrected — 2026-12-26

A plan error the docs step found, fixed by the session: steps 26 (install) and 27 (the three wiki pages) were the wrong way round. Verify's docs layer needs the wiki pages' commit, and the install waits for verify. Step 27 now runs before verify, and step 26 is a finish step. What is built, tested or paid for does not change; Mark is told in the next report.

## Docs revisit, slice A — 2026-12-26

Re-read against the build: `CHANGELOG.md`, `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md`, `tests/skills/README.md`. Differences: none in behaviour. `PENDING.md`'s two #298 rows now name slice A's runs, verdicts, costs and the new case. The README's stand-in section describes slice D, not built yet. No notebook page was touched.

## Style check before review — 2026-12-26

Pre-review's ruff check was red on 75 findings in `tests/skills/wiki-cycle/check.py` (63) and `tests/skills/wiki-promote/check.py` (12), the same 75 as at df35476. Asked: allow the old ones for this patch, or clean up first. Mark: "Clean up all 75 first", then: "I think itszs a good use of time now to cleam this up.. it will pay off in the long term".

Done by the session with `style-cleanup.py.txt`: the variable `l` renamed `ln`, 15 lambdas made functions, four late imports moved up, two unused names removed; one more `l` in `tests/scripts/test_skill_runner.py`, which slice D edits. Each file's syntax tree equals the old one with those edits made to it; eight lines over 120 wrapped, tree unchanged. ruff: 0 findings. `test_skill_runner.py` 60/60, `test_wiki_cycle_nothing_outside.py` 0 failed, `test_left_undone_fixture.py` every check passed, `reject-check-proof.py.txt` 4 of 4. No check's rule or name changed.

## Test spend, the talk row — 2026-12-26

Review round A-1, spec-1: the talk row (step 5) was planned at $1.80 with a stop at $2.70 and ended at $3.08, three sessions (`20261226-185721` $1.96, `20261226-190018` $1.12). Asked whether to go on with the plan as it is, or ask before every rerun. Mark: "Yes, go on (Recommended)": the $3.08 is accepted; the planned total, the maximum and the stop rule stay. From now on a rerun is counted at the dearest price seen for that case, so Mark is asked before a limit is passed. Tests so far: $6.26.

## Docs revisit, slice B — 2026-12-26

Re-read against the build: `CHANGELOG.md`, `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md`, `tests/skills/README.md`. Differences: none that changes a confirmed behaviour. The README's list of what a check can read did not name `run["outputs"]`, which slice B added to the test runner; it does now. `PENDING.md`'s #298 wiki-cycle row said the five tightened checks were still to be scored; it now gives the result, re-scored offline and not rerun. No notebook page was touched, so no hash and no prior HEAD.

## Docs revisit, slice C — 2026-12-26

Re-read against the build: `CHANGELOG.md`, `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md`, `tests/skills/README.md`. Differences: none in behaviour. No mode's text changed, so the lines on `--report-only`, `--refresh-only` and `--claims-only` stay as they are. `PENDING.md`'s #298 wiki-cycle row now names the three modes' runs, their cost and item 12's offline score. No notebook page was touched, so no hash and no prior HEAD.

## Plan step 11 amended, fix round C-1 — 2026-12-26

By the session, from review round C-1; nothing Mark confirmed changes. Item 12's broken result is now a page file in the run folder, or a call that builds or tries to publish; before, it was a call that builds or writes a page file. Reading writes out of shell commands needed a second detector beside the one the page-data case has (standards-4), so it was deleted and the run folder is looked at instead. Not caught any more: a page file written by hand and removed in the same session. The hand-made results are kept as a test (standards-5).

## Docs revisit, slice D — 2026-12-26

Re-read against the build: `CHANGELOG.md` (the #298 entry), `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md` (the #298 rows), `tests/skills/README.md`. Differences: none that changes a confirmed behaviour. The README said the real tools stay denied in every stand-in case; that comes from the wiki-cycle suite, not from the runner, and it now says so. It also says what an empty log does not prove and where the state stays. `PENDING.md` names the stand-in's live session, `CHANGELOG.md` the test added in fix round C-1. No notebook page was touched, so no hash and no prior HEAD.

## Docs revisit, slice E — 2026-12-27

Re-read against the build: `CHANGELOG.md` (the #298 entry), `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md` (the #298 rows), `tests/skills/README.md` (the stand-in's section). Differences: none that changes a confirmed behaviour. `PENDING.md` names the eight cases' runs and cost, the rebuild that is not a clean red then green (Decision 5), and the page's own copy of the report after a failed `db` declaration. `CHANGELOG.md` and the README name the new kept test. No notebook page was touched, so no hash and no prior HEAD.

## Morning page answers, 2026-12-27 (given before going to bed, on the page "llm-wiki-bootstrap: overnight questions")
- Q1 install: **A**, install when the final checks are green. Note: "yes if its all done, please do thjat. We can patch and differences in the mroning"
- Q2 push: **A**, merge into main and push, after the install.
- Q3 the 36 older cases ($133.45 at their last saved costs): **A**, skip them; run one only when a change touches what it tests. This closes step 25.
- Q4 the published page's report when `db` cannot be declared: **C**, in this patch, with one more paid test (about $2). A design change: the page is built again and sent to the same link after the report is corrected.
- Q5 send the pre-review suggestion to agent-builder: **A**. Q6 delete the test page "Ingest review — cycletest 2026-12-26-01": **A**.
- A1 (the talk fixture gets a real page and is rerun) and A2 (no clean red then green for the rebuild): accepted.
- A3 suggestions that only tidy the test code stay open: **A**, and "make a list of the minor ones and make a card with those items on it. We should reimagine it later and see if any make sense to do or are they just backlog items for someday".

## Docs revisit, slice F — 2026-12-27

Re-read against the build: `CHANGELOG.md` (the #298 entry), `tests/skills/PENDING.md` (the #298 rows), `tests/skills/README.md`. The three usage pages were not opened again: slice F changes test files only. Differences: none that changes a confirmed behaviour. `PENDING.md` names the six cases' runs, cost and what they do not show; the other two name the new kept test. No notebook page was touched, so no hash and no prior HEAD.

## Plan scenario row 8 amended, fix round F-1 — 2026-12-27

By the session, from review round F-1; nothing Mark confirmed changes. The project's own page has the newer folder time when the session starts; the resumed cycle then writes into its own run folder, which becomes the newest. What the row asks for, the second notebook's run taken and named, is checked as before.

## Slice F closed after review round F-2 — 2026-12-27

By the session. The ledger halts because it counts the rounds of all slices together (8); slice F had two of its own. Round F-2 left one important finding, a gap in the record, and two nits, all three fixed in the notes and docstrings with no code changed, so no third round was run: a script compared the edited passages in every kept sandbox with the final file, and slice G's review is asked to read the result. The five older verdicts the ledger called stale were re-verified in round F-2.

## Plan step 22 amended — 2026-12-27

By the session; nothing Mark confirmed changes. Every merged wiki-cycle case is compared with its kept session scored on the final checks, not with the run's own report, because checks were added or renamed after some of the runs.

## Docs revisit, slice G, the final pass — 2026-12-27

Re-read: `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `wiki-seed/user-guide.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `tests/skills/README.md`, `tests/skills/PENDING.md`, `CHANGELOG.md`. One difference: `PENDING.md` did not yet name the merged baselines, added. Step 25 is closed by Mark's answer above (skip the 36 older cases).

docs: notebook commit `2a42a6a4` (HEAD before: `e8b02ff3`), the three living pages `30-the-research-cycle.md`, `50-quality-and-promotion.md`, `95-testing-the-skills.md`.

## Fix round G-1 — 2026-12-27

The wiki pages `50-quality-and-promotion.md` (a "no" rejects only a repo that looks fake; an unsure one stays held) and `30-the-research-cycle.md` (two wordings) are corrected: notebook commit `343eb5c3` (HEAD before: `2a42a6a4`). No behaviour differs from the plan.

## Fix round G-2 — 2026-12-27

The reject fix on `50-quality-and-promotion.md` carries its own date, not an install date; one sentence on `30-the-research-cycle.md` reworded: notebook commit 5d10c085 (HEAD before: 343eb5c3). Wording only, eight findings closed; no third round, so the final-text wording of these sentences is read by verify, not by a reviewer.

## Docs reader, before verify — 2026-12-27

`95-testing-the-skills.md` gave an old check count for `test_skill_runner.py` (57, now 78): corrected, notebook commit `6a8ccaa5` (HEAD before: `5d10c085`). `docs-check.py` exits 1 on six lines holding the ordinary word "hits", because a nested helper of that name left `tests/skills/wiki-cycle/check.py`; none of the six means the helper. Not argued past: a named FAIL, put to Mark after verify.

## Docs check on the word "hits": accepted by Mark — 2026-12-27

Asked on Discord whether the failed "removed names" check on the word "hits" is accepted as a false alarm, for this change only, after an explanation of what the helper did and what its removal causes. Mark, 18:59Z: "Yeah the change you are saying is good. Is that implemented or are you doing or do we create a card for it?" Told that this is taken as the OK and will be recorded so unless he meant something else; Mark, 19:00Z: "Perfect. Send them the suggestion." So `docs-check.py`'s exit 1 on the six lines `docs-flagged.md`'s run lists stays a named FAIL, approved. The fix of the script went to agent-builder as a skill suggestion the same day.

## Docs reader after the added test — 2026-12-27

The reader took "The four checks" in `PENDING.md`'s wiki-cycle row for a count of the file's tests; it means the checks of the four narrow modes, and now says so. Wording only.

## Step 26, the install — 2026-12-27

`finish:` step 26, done line met. `new-wiki.py --mode tooling` ran from `e65cea7`; `--mode status` then printed "Global tooling: installed - 20/20 skills, 52/52 scripts, 2/2 agents", toolset `current`, nothing stale. The toolset's three changed pages are committed in the notebooks repository by path: aa3eec35. There is no step 28; the plan ends at 27.

## Finishing decision — 2026-12-27

Merge into main and push, after the install (Mark's page answers Q1 A and Q2 A, above). Verify: `VERDICT: FAIL — docs`, the one named FAIL Mark accepted ("Docs check on the word "hits""), every other layer PASS or off by project setting. Tags, picked by the session as Mark asked (2026-12-20): code-change, skills, wiki-cycle, wiki-promote (new). Revises 2026-12-26-290-ingest-review-page.
