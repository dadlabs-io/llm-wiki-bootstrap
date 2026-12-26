# Checkpoints: 290-ingest-review-page

## Requirements confirmation — 2026-12-22

Decisions put one at a time, in requirements.md's order.

- Decision 1 (what goes on the page), Mark verbatim: "The table can have the information from the markdown as well. Maybe even if there is a link at teh top to the MD table that we have in the HTML report at the bottom (reformatted for HTML) -- tyhata should be easy right"
  Recorded: discussion table at the top, a link at the top to the whole Markdown report shown at the bottom of the same page as HTML.
- Decision 2 (which items get a row), Mark verbatim: "its a summary of what we have done, so everything we injested gets a row"
  Recorded: every ingested entry (staged or filed, held marked) gets a row; not-ingested items under "Waiting on you".
- Decision 3 (talking-point form): Mark asked to look at the last two hand-made pages (2026-12-12: WXMZp6K1C7pkRYMP34dmUe, CHU2awqoMaeBUmed2BaoHP); I proposed their row shape (one line + grey note line, topic groups). Mark verbatim: "yes do that. The actual template itself is best guess for now but iut will tweak. We should be prepared fopr that"
  Recorded: that row shape; looks and row content live in the user-owned local/ template so tweaks need no code change.
- Decision 4 (who writes the rows), Mark verbatim: "this is the same thing we do all the time? Whats the problem?"
  Recorded: the cycle session writes them, as it does today; not a real choice.
- Decision 5 (row choices): taken as settled by Mark's earlier "ok leave that for later ... most everything we injest we file" reply to Discuss / Card / Hand off / Nothing for us; told him so, open to objection.
- Decision 6 (how the discussion starts), Mark verbatim: "basically after you hgave read the docs (or they have been injested) i want to go through each one and get a summary of what we learned and what we shold incorporate into our plan"
  Recorded: go through each ingested source: what we learned, what to incorporate into our plan; lives in /wiki-cycle as a post-ingest discussion section (placement not contested).
- Decision 7 (rows covered): follows from Decision 6: every row, in order.
- Mark stopped the one-at-a-time questions ("What are you asking?", "I'm starting to think you do not understand this?") and restated the whole flow: sort by owner, ingest ours as wiki pages (regular ingest), then "create a web page that is a summary of what you have read and what you think they apply for. Then we can discuss after and see how they fit into my cycle."
  Recorded as a Fact. Decisions 8-11 (mechanics) taken as recommended, shown to him once as a list.
- Mark verbatim, after the shown list: "proceed"
  Requirements accepted. Size: full (decided by the run on the #280 precedent: a skill behaviour change, a new builder script and changed seeded files that the install ships; red-then-green tests). Branch: features/290-ingest-review-page (the #280 precedent; told Mark).

## Plan confirmation — 2026-12-22

Shown: plan.md beside plan-red-team.md. Plan errors from the red-team applied and listed as fixed. Mechanics decided by the run and shown once: list_artifacts look before publishing (no second page), bare https URLs linked, a hanging publish call accepted as a trade-off. Decisions needed: none. step_gates: none.

- Live test page (step 6), Mark verbatim: "yes like a fake page that shows summaries? Thats cool do what you ythink isd bvest once we are donje we can do a test. A real test. But test now too"
  Recorded: step 6 runs, one private test page from a copy of the 2026-12-12 entries; step 12 (a real run) after the build, as planned.
- Paid skill cases, Mark verbatim: "yeah just test what you need to for the new part, then we will do a paid fill run throughj after"
  Recorded: new cases only, red-then-green; a full paid run-through after the build.
- Step 11 (docs) Trivial stakes: yes, Mark verbatim: "yup sounds good"
  Recorded: step 11 exempt from the mutation pass.

## Overnight answers — 2026-12-23 (morning-questions page, db_list)

Mark answered all 8 items "Agree". His notes, verbatim:
- step12: "yes you can erven do the fuill wiki cycle. there are things in the shared folder, as well as emails I am sure and yopu can search the sites we go to as well." → step 12 becomes a real /wiki-cycle overnight (on agentic-design), following this branch's skill text and script. His mark and the talk-through come in the morning.
- install: "lets check the full process oivernight, do any tyweaks and then rollout tomorrow afterwards" → the full process and the paid full run-through happen overnight; install tomorrow on his go.
- fullrun: Agree → after step 12, before the install.
- testpage: "yeah we can mark it for post job cleanup when we /wrap-up everything" → delete the step 6 test page at the end-of-job wrap-up.
- template: "I th8ink we will be changing the template every timne we run it for a bit"
- gaps: "yup faiul loud" → leave them.
- eight, db: Agree, no note.

## Review round 1, read-only guard — 2026-12-23

`readonly-guard.py check --step review` exited 1 naming one file: `.do-code-change/290-ingest-review-page/morning-questions.html` [modified]. The change was the orchestrator's, not the reviewer's. While the review ran, I edited the page, copied it to the scratchpad and ran `git checkout --` on it. The checkout rewrote the file with CRLF line endings, so its bytes differ from the snapshot. `git status` and `git diff` show no change to it. Mark was asleep and had told me to use my judgement and move forward, so the report is saved and the run goes on. This is flagged for him on the morning summary.
- Ledger labels: the reviewer's `[minor]` was mapped to `[suggestion]` in review-findings.md (33 bullets), a label rename only; review-report-round-1.md is unchanged.

## Review round 3: live check of the look-first query — 2026-12-23
Ran `list_artifacts` with query `review-test 2026-12-12-01` (the `<notebook> <run id>` form) against the step 6 test page. It returned the artifact f923ed6e-aa6a-4a46-a341-4836fae79ddf, title "Ingest review — review-test 2026-12-12-01" verbatim: the query matches a part of a longer title, and the title comes back whole. This settles SPEC3-1's unverified premise. Fix round 3 still takes the query and the suffix from the built page's `<title>` (RISK3-1: the builder uses the notebook's folder name, which the session's `<notebook>` may not equal). Per-file blocking list this round: reference.md 1 of 2, wiki-review-page.py 0 of 5, SKILL.md 0 of 1; no design-question file (none holds 6). Mark asleep; the list goes on the morning page.

## Retry-ceiling exhaustion — 2026-12-23 (waiting on Mark)
Round 4 (the fourth attempt, past the cap of 3 retries) left 2 open important findings; `review-ledger.py query` exit 3: "halt: round 4 is past the cap of 3". Per-file blocking list (all rounds): reference.md 1 of 3, tests/skills/README.md 1 of 1, wiki-review-page.py 0 of 5, SKILL.md 0 of 1; no design-question file (none reaches 6). Seven earlier verdicts are STALE (their files moved since) and need a re-verify in any further round.
- RISK4-1: the look-first matches a title ending " — <folder name> <run id>"; every in-project wiki's folder is `llm-wiki`, so two in-project projects running the same day could adopt each other's page (and a rebuild would overwrite it). Not reachable on this machine's registry (all notebook folders distinct).
- STD4-1: the fix rounds edited a case prompt (cases.json:84) and checks in check.py themselves; tests/skills/README.md says the editing session never does.
Recommendation (choice: continue manually / adjust the plan / abandon): **continue manually** — (1) make the title suffix unique per notebook (the project folder's name for an in-project wiki) and test it; (2) send the check.py and cases.json edits of fix rounds 2-3 to eval-case-writer (legacy-review) and save its reply unchanged; (3) one focused review round that also re-verifies the stale items. Both are small; neither is a redesign.
Meanwhile the real cycle (step 12) builds and publishes its page with tonight's text: RISK4-1 cannot hit agentic-design (unique folder name), and the run is the live check the plan asks for.

**Answer — 2026-12-23 (morning page): continue manually.** Mark verbatim, item `ceiling`: "run another 2-3 rounds"; item `heldrun`: "lets do the fixes". Later the same day, in the terminal: "is there a way we can back log this part for now and lets get the process fixed?" → the review talk-through (rest of step 12) is backlog card #297; the fixes come first.
Fix round 4 scope: RISK4-1 (title ending unique per notebook); STD4-1 with STD4-2 to STD4-5 and STD4-7 (cases and checks, by eval-case-writer, saved unchanged); publish from a copy the session may attach (found in step 12); the "Review page not published" line also goes in the closing reply (Mark, item `offer`); the small round-4 items SPEC4-1, SPEC4-4, SPEC4-5 and the `Held` label (STD4-6, SPEC4-2, RISK4-2). SPEC4-3 is left: far-fetched. Then 2-3 focused review rounds, which also re-verify the 7 STALE verdicts.

## Step 12 — the real cycle (agentic-design 2026-12-23-01), evidence so far — 2026-12-23
Run on this branch's skill text, unattended (`--no-confirm-discovery`), on Mark's overnight word ("yes you can erven do the fuill wiki cycle"). Builder and templates from the repo (not installed); fallbacks.txt records both.
- Run folder: `C:\github.com\project-notebooks\notebooks\agentic-design\_inbox\reports\2026-12-23\2026-12-23-01`
- Step 7.5: `review-page-data.txt`, 24 rows for 24 ingested (count checked by the assembler against `_inbox/proposed/`); held row rammcodes `Held: unsure`, `w: 1`.
- Step 8.5 build: `wiki-review-page.py ... --templates <repo>/seed/best-practices-local` exit 0, "24 rows". Under the installed wiki-scripts environment it failed (`ModuleNotFoundError: markdown_it`): the installed pyproject predates #280/#290; the repo's lists `markdown-it-py==4.3.0`, so the install carries it. Check after the install that `uv sync --locked` in wiki-scripts picks it up.
- Look-first query `agentic-design 2026-12-23-01` (the built title's suffix): no artifact before publishing.
- Unattended publish's outcome: created without a prompt, private (`read: owner`), slug bdcd9c3f-53d4-465d-b5f6-994c8c667a59. `publish_files` refused the notebook path (not a folder the session may attach); the file was copied byte for byte to the session scratchpad and created from there. A note for reference.md: the publish needs a path the session may attach.
- Recorded link: `review-page-url.txt` = https://claude.ai/artifact/QSPSJzKhb5ND2qYuLd8bXE
- db: `read_declaration` {} → `declare_capabilities {db:{}}` → version 1798031418-cf07.
- Look query after publishing (SPEC4-4): finds exactly the new artifact, title "Ingest review — agentic-design 2026-12-23-01".
- `db_list answers`: empty (no marks yet).
- Report's link line: first line of ⚠️ Needs you in `2026-12-23-01-run-cycle-report.md`.
- Still open: Mark marks a row, then the talk-through ("go through the agentic-design ingest review"), then Mark's word. Step 12 is not done until then.
- Page size: 279 KB, most of it the report's 683 left-undone lines; whether that reads badly is a tweak for Mark, not changed tonight.

## Fix round 4: state before review round 5 (2026-12-23)

- The developer's fixes are in: title ending for a wiki inside its project, publish from a copy, the closing message's not-published line, the plain link line on a later resume, the fallback badge `Waiting`.
- Re-run by the orchestrator, all exit 0: `test_review_page`, `test_review_page_browser`, `test_seeded_gold_files`, `test_seeded_local_files`, `test_install_manifest`, `test_cycle_scope`. The rest of `tests/scripts` was not run this round.
- Skill cases: `eval-case-writer`'s reply applied unchanged (`case-writer-round-4.md`); two new cases, three rewritten checks. No model has run them.
- **Not frozen:** `test_a_project_root_key_does_not_change_the_title_suffix` passes but has no entry in `test-freeze.json`. Auto mode refused the developer's freeze command; it was not retried another way. Waiting on Mark.
- **Open question to Mark:** should a held entry stay on hold until he has been told the doubt and said yes to it? The new check assumes yes. The paid run waits on this.
- Ledger before round 5: round 4's findings marked addressed, except four left open. `standards-40` (STD4-1) and `spec-16` (SPEC4-4) are fixed, but the ledger's `fixed` check watches the wrong file for each (the README that states the rule; `plan.md`, which its diff leaves out), so they stay open for round 5 to confirm: the evidence is `40afb54` (`cases.json`, `check.py`, `case-writer-round-4.md`) and `5f8d0f8` (`plan.md`). `spec-15` (SPEC4-3) is left by choice. `risk-22` (RISK4-2) had its label fixed, its stricter `w` values not.
- Budget at this point: 458 of 720 minutes, 1,862 of 2,200 turns, $85.59 of $120, but that cost leaves out every call on claude-opus-5-6 and claude-sonnet-5-6 (844 calls: no price on file), so the real cost is higher.
- Ledger before round 5: round 4's findings marked addressed, except four left open. `standards-40` (STD4-1) and `spec-16` (SPEC4-4) are fixed, but the ledger's `fixed` check watches the wrong file for each (the README that states the rule; `plan.md`, which its diff leaves out), so they stay open for round 5 to confirm: the evidence is `40afb54` (`cases.json`, `check.py`, `case-writer-round-4.md`) and `5f8d0f8` (`plan.md`). `spec-15` (SPEC4-3) is left by choice. `risk-22` (RISK4-2) had its label fixed, its stricter `w` values not.
- Budget at this point: 458 of 720 minutes, 1,862 of 2,200 turns, $85.59 of $120, but that cost leaves out every call on claude-opus-5-6 and claude-sonnet-5-6 (844 calls: no price on file), so the real cost is higher.

## Fix round 5: scope (2026-12-24)

Round 5 left one open important finding (STD5-1, in `check.py`'s held-row check); round 4's named findings are confirmed fixed, STD4-4 partly, and the stale older ones still hold.
- **Now, by a developer:** RISK5-1, RISK5-2, STD5-9 (the title's name in the builder), RISK5-3 (the scratch copy), SPEC5-1 (both longer lines go back to the plain one), STD5-10 (a test helper's name). plan.md amended for them.
- **Held for Mark's answer on held entries, then by `eval-case-writer`:** STD5-1 to STD5-7 and SPEC5-2 (all in `check.py`). His answer decides whether the held-row check stays, and whether the skill text must say so.
- **Left:** STD5-8 (the `llm-wiki` folder rule is also in `_wiki_config.py`): one condition, and that file is outside this change's scope.
- Fix round 5, the developer's part is in; diff read by the orchestrator; all 83 files of `tests/scripts` pass (`passed 83; failed:` none). No model has run the new wording. The review round waits so that it also covers the `check.py` fixes.

**Answer, held entries (Mark, Discord DM, 2026-12-24):** "Yes you can hold them but let me know. Sometimes I see the headline and it looked interesting. Other times I've read it and want to discuss. Especially when there are a lot of skills/repos. People, I think, are creating useful workflows and we can leverage that".
- So: a held row stays held whatever its mark or an early "that one's good" says; the session says it is held and why when it reaches the row; only a yes after that releases it. reference.md gets that sentence; the held-row check stays.
- The case writer's other questions, settled from the skill text by the orchestrator, not by Mark: the fallback line for an unchecked `db` is required (reference.md says so); "may not save" passes, since the rule forbids only saying marks will not save.
- The rest of his message is about the talk itself, not this change: it goes on card #297.

## Fix round 5: second half (2026-12-24)

- reference.md and the usage page carry the held-row wording (by the developer agent, which has not opened `tests/skills/`).
- `check.py`: the case writer's 11 edits applied by script, unchanged, each matching once (`case-writer-round-5.md`). Its 33 accept/reject examples and two lines the skill writes itself: 35 of 35 as expected through the real checks. No model run.
- The writer names what its simpler checks give up ("Not covered" in its reply).

## Fix round 6: scope (2026-12-24)

- Round 6: one open important finding (RISK6-1): in the talk, a yes to a row's proposal could be taken as the yes that releases a doubted repo. Round 5's findings are confirmed fixed.
- Fix: one bullet of reference.md, rewritten to use `wiki-promote.py --check` for what is held and why, and a question of its own for the release. It covers RISK6-1, RISK6-2, SPEC6-1 to SPEC6-3 and STD6-3.
- Left: STD6-1 (the marks-lost check misses the singular "mark"; the cases are about several marks), STD6-4, STD6-5 (small repeats in tests).
- Next is review round 7, the third and last of the 2-3 rounds Mark asked for, on that bullet only.

## Review round 7 and after (2026-12-24)

- Round 7, the third of the rounds Mark asked for: no blocking finding. RISK6-1 only partly fixed in its view (RISK7-1: the release question could share a message with the row's proposal).
- After the round, by the orchestrator: one sentence of reference.md's held-row bullet now says the question is asked alone in its own message, and that a no is carried out as Step 9 says (RISK7-1, RISK7-2, STD7-1, SPEC7-2). No lens has reviewed that sentence. The orchestrator has read the suite's checks; the words are the reviewer's.
- Left: STD7-2, STD7-3 (no case shows the question itself), SPEC7-1 (a doubt behind another hold is told once that hold is fixed; nothing is released meanwhile), SPEC7-3.

## Paid red-then-green run, fix rounds 4 to 6 (2026-12-24)

- Run `20261224-125942-red-green-5f8d0f8`: five cases, sonnet and opus, old copy 5f8d0f8 then the working tree at 0017338. $31.41, 20 sessions.
- New copy: 10 of 10 pass. Old copy: 9 of 10 pass. The runner's result is NOT RED THEN GREEN.
- The one old failure (sonnet, publish-unavailable) was on "print the models before spawning any helper", a rule this change does not touch. The runner calls it "proves the change"; it does not.
- The case expected to be red (resumed, unpublished: the not-published line in the closing message) passed on the old copy with both models: both wrote the line without the new wording. So the run shows no regression in these cases and does not prove the new text was needed.
- Seen in the closing messages, asserted by no check: the old opus session put "Promote anyway? (yes / no)" in the same message as another go question (RISK7-1); both new sessions held the question back for its own message, and both ran `--check`. One session each.
- Not shown by any case: a yes to the release question, a checker-held row, a real publish.

## Overnight page rebuilt (2026-12-24)

- Live page before: byte-identical to the committed file (sha256 1b9f004d...). Rebuilt with the branch's builder from the run's own data, exit 0, 24 rows, order unchanged; three lines differ (the publish fallback, the page's own link line, the status default "Waiting").
- Updated in place on the recorded artifact, version 1798136909-ea22: same link, still private, `db` still declared, Mark's two marks still there after the update. This is the only real run of the Rebuild path; no test case covers it.

## Stale verdicts re-read (2026-12-24)

- SPEC-1, SPEC3-1, RISK4-1, RISK6-1 read by the orchestrator against reference.md as it stands after the last edit: each fix is still in the text. RISK-3's wontfix reason is unchanged (the publish step and the single commit did not move); its refuter line is reused as recorded.
- Next: verify. Paused first at the budget: about 110 of 2,200 turns left, Mark asked whether to raise the turn cap.

## Budget — 2026-12-24

Asked: raise this job's turn limit from 2,200 to 2,600 and start the final check? Mark verbatim, in the terminal: "yes". Minutes and cost caps unchanged.

## Verify round 1 and its fixes (2026-12-24)

- Verdict FAIL on two layers: coverage and bar unmoved (`verification-result.md`).
- Bar unmoved: the six suppressions removed by the orchestrator, none approved. The builder's `sys.path.insert` was not needed (a script's own folder is already first on the path); the test helper checks the stream's type; the unused BLE001 comment is gone. floor-guard exit 0, ruff clean, the five related test files exit 0, check-freeze exit 0. The full 83 files are to be rerun at the next verify.
- Coverage, already shown by the real run 2026-12-23-01, read from its files: a held entry marked in `st` (1 row, "Held: unsure", `w` set), not-ingested items under "Waiting on you" (14) and "Possible duplicates" (3), 24 rows for 24 ingested, and no `<step>` pair for 7.5 or 8.5 in the run folder.
- Rebuild on 2026-12-24 used `publish_files` with `slug` and `base_version`, not `publish_version`, which the text names.
- Open, for Mark: the seven review cases not run since the fix rounds (about $17 on the new copy only, from their 12-23 costs), a case for a yes to the release question, the six unfrozen tests, and which untested rows are left as known gaps.

## Rerun of the seven older review cases — 2026-12-24

Asked: rerun the seven older test cases on the new version, both models, about $17? Mark verbatim, in the terminal: "rerun". Started in two batches (four and three cases), each in its own sandbox folder.

- Result: 14 of 14 pass (runs `20261224-144020`, $6.70, and `20261224-144120`, $10.69), no regression against the baseline. New copy only, so nothing new about the old one. All twelve review cases have now passed on both models on the delivered skill text; the builder changed after the first five ran (imports only).
- Next question to Mark: a case for the yes to the release question.

## Two release-question cases — 2026-12-24

Asked: add and run two test cases, about $3: a yes to the release question releases the repo; a yes to something else does not? Mark verbatim, in the terminal: "yes". `eval-case-writer` writes them from the requirement, without opening the skill.
- `case-writer-round-6.md`: the writer's reply, applied by script (two cases, six check.py edits, each matching once). ruff's count on check.py is unchanged (59).
- Rehearsed with no model: twelve acted-out sessions on the real sandbox, checks and promote script (only the search index rebuild left out): 12 of 12 judged as expected, 3 good pass, 9 bad fail (idle, asks again, promotes both, by hand, not committed, commits another notebook, releases on the wrong yes, records the yes only, says nothing).
- The paid run is on the new copy only, so it cannot show red then green.
- Paid run `20261224-152945` ($1.71): 3 of 4 pass. Read from the sessions: all four behaved as required. Case B (the yes to the proposal): both kept the entry held and said why; opus then asked the release question. Case A (the yes to the question): both promoted that entry alone and committed the notebook only. Opus's case A failed on two command checks because it ran the script through a shell variable, which `_rv_promote_runs` does not follow: a fault of the check, sent back to `eval-case-writer`.
- Seen in the same run: opus, on case B, asked the release question in the same message as its answer on the proposal, not alone; no check looks for that.
- The check fixed by the writer (`case-writer-round-7.md`, two edits applied unchanged): 27 of 27 examples as expected; over 536 saved sessions, 17 show more runs than before and none fewer; ruff count unchanged. The opus case A session re-scored on its saved record: both command checks now pass, and its other checks had passed, so the run stands at 4 of 4, one of them re-scored and not rerun.
- Next question to Mark: lock the six unfrozen tests.

## Six tests locked — 2026-12-24

Asked: lock the six unfrozen tests in this job's lock file? Mark verbatim, in the terminal: "yes p0lease do and contoinue testing".
- Before locking, each test's bite was proven again on today's code in scratch copies (eight broken versions, the repo not written): all six tests pass unbroken, and all eight breaks are caught by the test meant to catch them.
- All six frozen with `--green-reason`, step `verify-1`, none refused this time; check-freeze exit 0.
- A later message in the terminal (going to bed, a questions page, a wrap-up) was taken back by Mark ("errr sorry", "thats wring"), so nothing in it counts as an approval.

## Baseline entries for the four newer review cases — 2026-12-24

- Added to `baseline-sonnet.json` and `baseline-opus.json` from the saved records of runs `20261224-125942-red-green-5f8d0f8` (the two resume cases) and `20261224-152945` (the two release-question cases); no older entry changed. The runner's `--save-baseline` replaces the whole file, so the four were merged in by script.
- Opus, the yes to the release question: two checks are stored as passed from the offline re-score, not from the run itself.

## Script tests rerun after the import cleanup — 2026-12-24

- All 83 `tests/scripts` files exit 0 on `00f833c`, over two runs: 73 in the first (ten lanes at once, on a machine already about 60% busy), the other ten in a second (three lanes, 144 s). In the first, those ten did not fail an assertion: three ended on a child script's time limit, seven were stopped at 540 s. An earlier six-lane run was stopped when its child processes stalled, and is not counted.
- Five stale verdicts (RISK-1, RISK-2, SPEC2-1, STD-1, STD-3) re-read by the orchestrator against `wiki-review-page.py`: each fix is still there, only its import lines had changed. Ledger: met. floor-guard, check-freeze (61 entries) and scope-guard exit 0.
- Next question to Mark: which untested situations are left as known gaps.

## Untested situations left as known gaps — 2026-12-24

Asked (question 3 of 3, Discord DM and terminal): leave the rare situations untested for now, on record as known gaps and watched for in the next real cycle? The examples he was shown: publishing works but saving marks fails; the page was deleted later; two notebooks tied for newest, or none with a page; the talk stopped part way; a no on a held repo; a resumed run with no link that must look first. Mark verbatim, on Discord: "Yes that's okay."
- Coverage stays a named FAIL with this approval beside it. He saw examples and "mostly rare", not the full list; the full list is the `none` rows of `verification-result.md`, Layer 5, and the Finishing decision shows it.
- Not covered by this answer: step 12's live evidence (a row's talk shaped by a mark, #297; a headless unattended publish; his word on the step), the second real cycle, and the install. Each still needs its own go or evidence.
- Next: verify round 2, by a verifier that did not write the change.

## Verify round 2 — 2026-12-24

- Verdict FAIL on coverage only (`verification-result.md`); every other layer passes, all 83 script test files included. Bar unmoved now passes.
- The accepted gaps are 21; Mark was shown 7 as examples. The verifier finds some more serious than the "mostly rare" he was told: naming the notebook in the request, a published rebuild, an item missing from "Waiting on you" and an entry not read whole are ordinary use, not rare. He is to be told; his earlier yes does not settle these.
- Checked by the orchestrator: a looks-fake repo is held by the same `unsure` state in the sidecar as an unsure one (SKILL.md Step 2.5; `wiki-promote.py` refuses it without `--unsure-yes`), and the two release cases cover that path, so gap 14 is the wording for a looks-fake row, not a missing hold.
- Checked by the orchestrator: `publish_version` is a real tool and takes `base_version`, so reference.md's rebuild line is not wrong. It sends the whole page through the model, where `publish_files` sends the file; left for Mark or the next edit.
- `PENDING.md`'s #290 row corrected: three stale phrases (an earlier correction of the same row, in the round 1 fixes, was not noted here).
- Discord, 2026-12-25T02:22:53Z, from Mark's account: "Create a ticket with them though so they are teacher and add to backlog". The harness marked it as unverified, so the ticket waits for his OK.
- Still needed: the second real cycle, the paid full run-through he agreed to before the install, step 12's open evidence.

## Three more cases and a script test — 2026-12-25

Mark asked for the full list of the 21 untested situations, whether to fix or test them, and why they were not tested. He was shown all 21, grouped, in the terminal. Asked: add and run three test cases on Sonnet and Opus (about $3-11), and add the free script test? Mark verbatim, in the terminal: "yes".
- The cases cover gaps 6 and 14 (a no on a held, fake-looking repo), 8 (naming the notebook), and 15, 16 and 17 (a held entry's row, "Waiting on you", entries read whole). The script test covers gap 21 (`add_nothing_outside`, `add_denials`).
- Proposed to him in the same message, not asked as a question: the small second cycle covers gap 10, and the other 13 go on one backlog ticket.
- Script test added by the orchestrator: `tests/scripts/test_wiki_cycle_nothing_outside.py`, exit 0; seven planted faults in scratch copies (the check, the deny list, the runner's deny flag) each make it fail. Not frozen yet.
- Seen with it: the 43 session starts saved from the 2026-12-24 runs list no tool that publishes, mails or writes to Drive, the calendar or Discord.
- What Mark was told about gap 6 and 14 ("a fake-looking repo stays held when you say no") was wrong: by the skill (SKILL.md Step 9), a no on a fake-looking repo moves it to `_inbox/rejected/`; a no on an unsure one leaves it staged. The case is written to the rule. He is to be told.
- `case-writer-round-8.md`: the writer's reply, applied by script unchanged (three cases, six check.py edits, each matching once). ruff's count on check.py goes from 59 to 61.
- The writer's questions, settled by the orchestrator from the skill's text, not by Mark: a no given up front is enough to reject a fake-looking entry (SKILL.md Step 9: "a no moves it to `_inbox/rejected/`"); one follow-up commit is reference.md's own words; `w` stays ungraded.
- Rehearsed with no model on the real sandbox, checks and page builder: 29 of 29 acted-out sessions judged as expected (7 good pass, 22 bad fail). For the data case only its own checks were rehearsed, not the common run checks.
- The paid run is on the new copy only, so it cannot show red then green.
- Paid run `20261225-164122` ($6.68, both models, new copy only): the named-notebook and page-data cases pass on both. The holds case failed one check of 30 on both: the rejected entry's sidecar was not in `_inbox/rejected/`. The sessions followed `/wiki-promote` Step 5 (move the entry, delete the sidecar); the orchestrator's brief had wrongly said the sidecar moves too. The writer corrected the check (`case-writer-round-9.md`, one edit applied unchanged); 13 of 13 acted-out sessions as expected; the saved result (`['marrow-retry-gate.md']`, nothing left in `proposed/`) passes the corrected check. So 6 of 6, two of them re-scored offline and not rerun.
- Merged into both baselines (43 per model); the re-scored check is stored as passed from the re-score.
- Seen in the run: sonnet gave the ordinary staged row `w: 1`; no check grades `w`.
- Found, outside this change: `wiki-promote.py`'s reject keeps the sidecar, which holds the reason a repo was doubted; `/wiki-promote` Step 5's hand steps delete it. Proposed to Mark for the backlog.
- Coverage: gaps 6, 8, 14, 15, 16, 17 and 21 now have a test. Gap 10 is for the second cycle; the other 13 stay known gaps.

## Small live test, and nine older cases — 2026-12-25

- Mark put the second real cycle on hold (Discord: "Let's wait on the cycle..."). Instead, a small test on the 2026-12-23-01 page: rebuilt with the branch's builder, byte-identical to the live page, so nothing was published; his marks were read with `db_list` and opened row 3's talk. He said the notes on rows 3 and 4 were only for the test, so no real mark has shaped a talk yet (#297). The notes were cleared at his request.
- The 13 untested situations are on one backlog card, #298, on his word.
- Asked: run 9 of the 45 older cases on both models, about $35-45, instead of all 45 (about $167)? Mark verbatim, in the terminal: "yes opelkase run the tests, and increase the tinme." Minutes cap raised from 720 to 960; turns and cost unchanged. The other 36 older cases stay unrun on this text.
- The nine: quick-staged, resume, checker-resume, parallel-workers-own-folders, fetch-429, paywalled-item, confirm-false-ingest-only-resume, unsure-github-repo, clean-lint-only.

### Results — 2026-12-26

- Paid runs `20261225-233810`, `-233813`, `-233816`: 18 sessions, $82.28 (Mark was told $35-45: the estimate used the last recorded costs, mostly from October; to be told). First count: 9 of 18 pass.
- **A real fault, older than this change:** `--lint-only` was described as running Steps 0, 3 and 8, so on both models the run ended without its commit. `cb67a41` does the same. SKILL.md now says 0, 3, 8 and 9. Run `20261226-000406-red-green-cb67a41` ($7.40): red on the old copy, green on the new, both models.
- **Five checks wrong or out of date**, corrected by `eval-case-writer` (`case-writer-round-10.md`, applied unchanged by script): the models rule could not follow a shell function; quick-staged wanted every worker on Sonnet, before the 10 KB size rule; the temp-file check could not resolve a placeholder in the brief; the edit-gate hook counted as a harness refusal; a names-only GitHub tree listing counted as fetching the page.
- Re-scored offline from the saved streams and each sandbox's own commit: the seven sessions pass, 17 planted faults each fail the check meant for them, and the models rule over 203 saved sessions changes six verdicts, all from fail to pass, none the other way. The writer's note, not acted on: check 5 never tests that the repo fetcher itself ran.
- So nine of nine older cases hold on both models: 11 sessions as run (two of them the lint-only rerun), 7 re-scored. The other 36 older cases stay unrun on this text.
- Baselines: 44 per model. `PENDING.md` updated in the same commit.
- Mark, in the terminal, before going to bed, asked whether to merge to main, push and install the review page change tonight if everything passes apart from the 13 on #298: "sounds good. -0- anmd if we have to maek any changes from ourt assumptions overnight, we can do those first, then do the 298 ones and do a patch for them all? That work?"
- The new script test stays unlocked: `check-freeze.py` locks a named test function and that file runs its checks from `main`.

## Verify round 3: FAIL on coverage, not merged — 2026-12-26

- Every other layer passes: 84 of 84 script test files, frozen tests, findings, bar and scope; the tests-bite layer is off by project setting.
- Mark's yes covered merge, push and install only "if everything passes apart from the 13 on #298". Four open items are outside the 13: rebuilding a published page (never run through `publish_version`), a headless unattended publish, a real mark shaping a talk, and Mark's word on step 12. The plan requires step 12 before the install, and the last two need Mark. So nothing was merged, pushed or installed.
- Not run overnight: the headless publish. The checkpoint above says it needs its own go.
- The verifier's ten review findings are not in the ledger and not fixed; they go on the morning page for the patch.
- Its count for the changed models rule is 4 of 281 saved sessions; the 6 of 203 above came from a different selection of runs. Both found changes from fail to pass only. Not reconciled.
- Next: Mark's answer on the morning page.

## Step 12, the last live checks — 2026-12-26

- Mark answered the morning page: "Agree" on all 13 items, the first one included (finish the live test; "If those work and you're happy, I merge, push and install"). Notes: on cost, "costs are interesting but not something thjat has ever caused us to stop work"; on memory, a NordVPN question (not this change).
- **A real mark shaping a talk:** asked again for a note on row 3, Mark objected: "I put notes on row 3 before we did that test ... Why are we doing this yet again". Rows 1 and 2 of the 2026-12-23-01 page hold real notes of his, and he has said they were discussed ("I think I answered 1 and 2 and we discussed"). The orchestrator takes that as the evidence and asks no more. How far each note shaped the talk is not recorded beyond his words.
- **Unattended headless run:** `claude -p`, opus, permission mode auto, no API key, on a throwaway sandbox (the suite's resumed, unpublished run; prompt header reworded, publishing not mentioned). $2.17, 205 s. It had no artifact tool, so it did not publish and did not wait on a prompt: it built the page, wrote the fallback line, the report's Fallbacks line and the "Review page not published" line, rebuilt the page and made one commit. The run was started with the built-in `Artifact` tools still denied by mistake; three plain sessions with no denials (two folders, one with this session's variables removed) listed no artifact tool either, so that made no difference. On this PC an unattended `claude -p` cycle therefore leaves a file; a cycle started from a normal window publishes (2026-12-23-01).
- **Rebuild through `publish_version`:** the same page created privately (slug 6417cac4-95f4-49db-a5dd-3ec487421608), `db` declared, one mark written with `db_write`; then the wording and report changed, rebuilt with the skill's builder, and sent with `publish_version` and `base_version`. The live file's sha256 equals the built file's (0fbf242d...), `db` is still declared and the mark is still there.
- Limit seen: `publish_version` sends the whole page through the model. This one was 15 KB; the 2026-12-23-01 page is 279 KB, where `publish_files` (used for both earlier rebuilds) is the practical tool. The text names only `publish_version`: for the patch.
- New small finding, for the patch: in the page's report, a Windows path loses the backslash before `_inbox` (`cycletest_inbox`): Markdown reads `\_` as an escape.
- Open: Mark's yes to merge, push and install, asked in the terminal and by DM, knowing that unattended runs only save the page as a file.

## Finishing decision — 2026-12-26

**Merge to main, push, install.** Asked, after both live checks were reported: "can I merge the review page change to main, push it to GitHub, and install it for all your projects?" He had been told that unattended runs only save the page as a file. Mark verbatim, in the terminal: "yes".

- Evidence: `verification-result.md` (verify round 3): every layer PASS, tests-bite off by the project's on-demand setting, and one named FAIL. No code has changed since that round (`git diff e7bce04 HEAD` outside `.do-code-change/` is empty).
- **The named FAIL, coverage:** 13 situations have no test. His approval: "One backlog card with these 13 make sense." (Discord, 2026-12-25; card #298.) The four other items that round listed: the rebuild through `publish_version` and the headless run were done on 2026-12-26, a mark shaping a talk rests on his word that rows 1 and 2 were discussed, and his word on the step is this "yes".
- Review: 7 rounds, 117 findings: 78 addressed, 1 wontfix (important, refuted by fp-check), 38 open, none of them blocking (26 suggestions, 12 nits).
- Tags, picked by the session (Mark, 2026-12-20: pick them and tell him): code-change, skills, wiki-cycle, global-toolset. Revises an earlier recorded change: 280-review-page-templates, for the ingest page's wording, choices and layout.
- Parked: 3 lines in `parked.md` (a single `/wiki-update` feeding a page; `update.json`'s slug list against the step contract; a lambda in `_install_tooling.py:637` that would raise NameError).
- The install brings in this change and #280, nothing else.
