# Checkpoints — 263-search-key-words

Fixed point: a8043d9 (main, clean tree at the run start, 2026-12-03). Run budget started (caps from the signed
`.claude/do-code-change.json`, cost a notice). Task #263 set to doing. Started on Mark's word (Discord DM,
2026-12-03): "Remove from they list and proceed work 263".

## Requirements confirmation: Decision 1 (worker retry) — 2026-12-04

Put to Mark (terminal; Discord DM same text): can a parallel ingest worker retry a timed-out search once, then stop and
report it as failed? Interactive sessions keep stop-at-once. Recommended yes (both docs agree; what workers already do;
15 of 15 counted timeouts recovered on one retry); alternative no (delete AGENT.md's retry). Mark, verbatim: "yes thats a
perfect fix". This narrows the 2026-11-15 #240 stop rule for workers only, on Mark's word. Decision 3 (AGENT.md in
scope, aligned to the one rule) follows from it.

## Requirements confirmation: Decisions 2-4, size, branch — 2026-12-04

Decision 2 put (terminal): on retry, same words (recommended) or the card's key words? Mark, verbatim: "yeah first time
it times out we retry, then we report if it happens again". Read as a plain retry of the same search: no key-words
rewording anywhere. Decision 4 (helper message and code unchanged, docstring as needed) was stated as the orchestrator's
call "unless you object"; no objection. Decision 3 follows from 1. requirements.md rewritten in place.
Size: full — criterion 6 fails (an existing stop rule, `wiki-update/SKILL.md:41`, changes for workers); the change itself
is small (prose aligning the skill to AGENT.md). Production files: about 2 (skill text; AGENT.md only if its wording must).
Branch: stays on main (Mark's standing pattern on this repo; no feature branch asked for).
Load-bearing (non-binding): lightly — a docs rule every ingest worker follows, no code.

## Red-team rulings (orchestrator) — 2026-12-04

Red-team VERDICT: KILL-ASSUMPTIONS FOUND (7). Read-only guard PASS. Rulings, before Plan confirmation:
- KA2 (exit 75): counted first. `~/.cache/wiki-qmd/searches.jsonl`: 0 rows with rc 75 or a gpu-busy outcome in 7,743
  logged searches (7 `error` rows, none a slot failure). It has never happened, so it is parked, not asked (Mark's
  "how many times has this happened" rule, 2026-12-03).
- KA3 (helper message): the skill sentence says a worker retries once even though the helper's message says stop;
  no script change (Decision 4).
- KA4: the clause is aligned word for word with `AGENT.md:146` ("never filed without its cross-links"); no drift test
  (extra work Mark did not ask for).
- KA5: the sentence names who a worker is ("a delegated ingest worker, which searches with `--caller wiki-ingester`").
- KA6: a retry is named in the item's Notes, under the existing fallback-reporting rule (#240 Decision 5, Mark
  2026-11-15); no new mechanism.
- KA7: the two Invariant checks are scoped to added lines.
- KA1 (paid run): the plan's wording is corrected: red-then-green is the standing default, skipping it is a waiver only
  Mark gives. Put to Mark at Plan confirmation.
- Named deferral: `-RefreshOnly` and the install are left to #269 (shown to Mark at Plan confirmation).

## Plan confirmation — 2026-12-04

Put to Mark (terminal; Discord DM same text): run the standing paid red-then-green (about $8, half an hour, new test
plumbing to fake a timeout; it may not go red on the old copy) or waive it (my pick). Mark, verbatim (terminal): "run
it". Decision 1 is answered: step 4 goes ahead, which is also his explicit go for the paid run (about $8.3 plus the
hung-search minutes; a rerun or a third case is a new ask). The named deferral stood with the plan as shown: the
install, `-RefreshOnly` and `--mode status` are left to task #269. Plan confirmed as revised at c70843f.
Next: `eval-case-writer` (mode `fresh`, scenarios 1 and 2) for the two cases, the `WIKI_QMD_BIN` seed wrapper and the
`setup()` env line; steps 1-3 by the developer; then step 4 `--red-green a8043d9`.

## Plan confirmation amended: the paid run waived — 2026-12-04

The writer's cases, checks and a fake `qmd` (hangs on purpose) were saved and the fake smoke-tested free (logged the
call, exit 124). Its question (`sleep` is not pre-approved in test sessions) went to Mark. Mark (terminal): "you casnnot
wait 1 minute and then rerun it?", then "ah test... how do we test that it fails to load thoughj? I think it might not
be something we can validly test, but we can moniutor it to see how it works", then (Discord): "thats just testing if
we can wait. it doesnt really do what we want". Read as the waiver: no paid run (nothing was spent). The test files
were reverted and deleted unrun; step 4 is dropped; step 3's PENDING.md row and the CHANGELOG Tests line say the next
real cycles are the check.

## Review round 1 rulings (orchestrator) — 2026-12-04

Report `review-report-round-1.md`: Standards FINDINGS, Spec FINDINGS, change risk not run (no HIGH file), needs-a-human 0.
Fixed (records only; SKILL.md untouched): PENDING Skill cell is `wiki-update`, the source note moved to Change; "aligns
on 124, adding the Notes clause; exit 75 unmatched (parked)"; the fake was smoke-tested, the cases deleted unrun.
CHANGELOG heading says "delegated"; its Tests line quotes Mark's words.
Not changed, with reason:
- T1 (no red-then-green): Mark's waiver. He answered "monitor instead, or run it?" with "thats just testing if we can
  wait. it doesnt really do what we want", after "we can moniutor it". Recorded as his waiver, quoted in both records;
  told him on Discord so he can correct it.
- Sub-bullet / "On a full machine" scoping (suggestion, nit): the sentence is Mark-confirmed pinned text; it already
  sits in the full-machine rule. Left as is.
- wiki-search:36: its "If it fails on a full machine, stop and report" is the GPU/CUDA check (the sentence goes on to
  the CUDA fix); its "workers alike" sentence is about search mode (no keyword fallback), which this change keeps. No
  contradiction for a 124; the plan's claim stands. wiki-search stays out of Scope (Decision 2).
- Exit 75 for workers: already parked (parked.md).

## Pre-finish gate — 2026-12-04

Verify: FAIL on two named exceptions (tests: no proving run; in scope: not checked, no baseline captured at implement,
the orchestrator's miss; `git diff a8043d9 --stat` shows only the three Scope files). Put to Mark (terminal and Discord):
"OK to finish with those two exceptions?" Mark, verbatim (terminal): "all sound good. please compelte remove from task
list and /wrap-up". Both exceptions accepted; the tests waiver is now his explicit word. Finish: keep on main, push.

## Finishing decision — 2026-12-04

keep — verify VERDICT: FAIL on two named exceptions (tests: no proving run, waived; in scope: not checked, no baseline captured), both approved by Mark (see Pre-finish gate above), on the branch the run started on (main, no features/ branch was made). Mark's choice: keep on main, no branch, no PR. Pushing is the orchestrator's, not the finish's. Not installed: -RefreshOnly and --mode status are task #269. parked.md: exit 75 for workers (never seen in 7,743 logged searches) and any other line in it, listed in the record for Mark to put on his own list. Record tags: code-change, skills, wiki-update. Revises: none.
