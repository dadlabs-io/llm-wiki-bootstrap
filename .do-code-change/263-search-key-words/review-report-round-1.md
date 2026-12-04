# Review round 1: 263-search-key-words

Change: `git diff a8043d9..HEAD -- . ':(exclude).do-code-change'` (fixed point a8043d9 resolves; diff non-empty; no untracked files; 7 commits, `git log a8043d9..HEAD`). Size: 10 changed lines in 3 files (`git diff --numstat`), one part per axis. Spec source: `.do-code-change/263-search-key-words/requirements.md` and `plan.md` (plan step 4 waived, `checkpoints.md`). The lenses ran as two foreground-flagged `code-reviewer-lens` spawns; the harness ran them in the background anyway and both reports came back by notification. Lens model: the default tier, not raised. File name note: the brief named `review-round-1.md`; the write hook refuses any name but `review-report*.md`, so the report is `review-report-round-1.md`.

## Standards

- [important] `tests/skills/PENDING.md:28` and `CHANGELOG.md:17` (T1, documented standard `tests/skills/README.md:3`, "Red then green always; anything more is asked first", and README:20 "two `fresh` cases"): a behavioural change (a worker's exit-124 rule, `skills/wiki-update/SKILL.md:41`) ships with no red-then-green case and no proof of any kind in the diff, unlike PENDING rows 31 and 32, which kept red-first script tests.
    - The record is truthful: PENDING says "no model case, on Mark's waiver (2026-12-04...)". The breach lands when #269 installs it.
    - Fix: run the new cases red then green, or add a named waiver clause to `tests/skills/README.md` and keep the record. Whether to waive is Mark's call.
- [suggestion] `CHANGELOG.md:18` ("nothing was installed, the install is deferred to task #269"): `CLAUDE.md` Conventions says that after a change to a skill the standing procedure is one refresh. The deferral is recorded. Fix: none beyond keeping the gate; cite it with the finding above.
- [suggestion] `tests/skills/PENDING.md:28` ("Aligns the skill to `agents/wiki-ingester/AGENT.md:144-147`"): overstates the match. The skill adds "names the retry in the item's Notes", which AGENT.md:144-147 lacks, and AGENT.md also covers exit 75, which the skill does not. Fix: say "aligns, except the Notes clause and the exit-75 split".
- [suggestion] `skills/wiki-update/SKILL.md:41`: a separate procedure sits inside the one "no fallback" hard-rule bullet, and "(a delegated ingest worker's 124 is the one exception, below)" points into the same bullet. Fix: make the worker exception its own sub-bullet under the hard rule.
- [nit] `skills/wiki-update/SKILL.md:41`: the bullet opens "On a full machine, if ... 124", but the new sentence "retries once on 124" carries no scope, and `scripts/wiki-qmd-query.py:933-936` gives a keyword-mode timeout the same exit 124. Fix: start the sentence "On a full machine, a delegated ingest worker...".
- [nit] `CHANGELOG.md:14`, R3: the heading says "A parallel ingest worker"; SKILL.md:41 and CHANGELOG.md:16 say "delegated ingest worker". Fix: use "delegated ingest worker" in the heading.
- [nit] `tests/skills/PENDING.md:28`: the Skill cell reads "wiki-update (the rule's source, unedited: the wiki-ingester agent)", a description, not a skill name. Fix: `wiki-update`, with the source note moved to the Change cell.

Unverified:
- `CHANGELOG.md:15` "15 timeouts across 6 cycles, every one recovered on one retry": no cycle report was in the brief (requirements.md Source B lists it).
- `tests/skills/PENDING.md:28` the Discord quote "thats just testing if we can wait...": not checkable from the repo (checkpoints.md quotes the same words).
- `tests/skills/PENDING.md:28` "drafted and then deleted unrun": no trace in the diff (checkpoints.md says so).
- `skills/wiki-discover/SKILL.md:111` ("exit 75/124 is a stop-and-report"): not confirmed that discover never runs as a delegated worker.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | new terms read in context; "delegated" and "parallel" grepped repo-wide |
| S2 Duplicated Code | clear | grep of "full search unavailable", "stop and report", "124" across skills, agents, wiki-seed, scripts: the only worker copy is AGENT.md:144-147 (the planned second copy) |
| S3-S6, S8-S12 | n/a | no code, no branch, no module |
| S7 Shotgun Surgery | clear | one rule line plus two records; AGENT.md unchanged by design |
| G25 Magic numbers | clear | 124 and 75 glossed at SKILL.md:41 |
| F3, R1, N7 | n/a | no code |
| C5 Commented-out code | clear | diff read |
| R26 New code nothing uses | n/a | no function, class or constant added |
| R3 two words, one concept | found | nit on "parallel" vs "delegated" |
| T1 Behaviour changed, no test | found | first finding |
| T3, T6, R12-R15 | n/a | no test code, no bug fix |
| T4 Test skipped | clear | no skip added |
| T5 Boundaries untested | found | second-124, exit 75, session 124 paths have no case; under T1 |
| CHANGELOG entry format | clear | matches the entries below it; newest first |
| PENDING row format | clear | four cells, newest row at top |
| tests/skills/README.md | found | first finding |

No language section applies (Markdown only); reviewed on the language-agnostic rules alone.
Read depth: the lens labelled each file "in part" but states every changed line was read whole (CHANGELOG 12-18, SKILL.md line 41, PENDING line 28); that is every changed line, so no retry was spawned.
Well built: the CHANGELOG entry and PENDING row follow their formats and record the missing test and its waiver openly; the new sentence's "stop and report" claim is backed by `scripts/wiki-qmd-query.py:965`, and its `failed: full search unavailable` wording matches AGENT.md:145.

## Spec

- [important] `skills/wiki-search/SKILL.md:36`: the plan says wiki-search "contradicts nothing for workers", but line 36 tells workers to stop on any failure ("Everyone — the session and parallel ingest workers alike — uses the full search ... If it fails on a full machine, **stop and report it**").
    - Intent: plan.md "`wiki-search`'s text ... contradicts nothing for workers" and "that file's only candidate line, 36, says nothing about 124 for workers".
    - Implemented: line 36 names parallel ingest workers; the change does not touch it.
    - Affected: a worker that reads this skill gets the old stop rule (whether workers read it is unverified).
    - Fix: add one clause pointing to the wiki-update exception, or correct the plan's claim and record the conflict in its Out of Scope.
    - Orchestrator note (Checks made below): the "fails on a full machine" sentence follows the line's GPU preflight discussion, so its reach to a search timeout is arguable.
- [important] `CHANGELOG.md:17` and `tests/skills/PENDING.md:28`: both call the paid-run skip "Mark's waiver", while checkpoints.md says "Read as the waiver: no paid run (nothing was spent)" and Mark's last plan answer was "run it".
    - Intent: plan Decisions needed, "Skipping it is a waiver only Mark gives."
    - Implemented: the waiver is the orchestrator's reading of Mark's messages about test plumbing, not a stated waiver.
    - Affected: the record that gates a behavioural skill change reads as settled when it is inferred.
    - Fix: say "read by the orchestrator from Mark's 2026-12-04 messages" in both lines, and get Mark's explicit yes or no.
- [nit] `tests/skills/PENDING.md:28`: "a fake `qmd` that hangs on purpose were drafted and then deleted unrun"; checkpoints.md says the fake was "smoke-tested free (logged the call, exit 124)", so the fake was run. Fix: "the cases were deleted unrun; the fake was smoke-tested (exit 124)".
- [suggestion] `skills/wiki-update/SKILL.md:41` keeps exit 75 as stop and report for workers while `agents/wiki-ingester/AGENT.md:144` says wait a minute and try once more on 75 or 124; Decision 3 calls AGENT.md the rule the text aligns to. The plan (Out of Scope) and the CHANGELOG disclose and park this. Fix: none in this change; record a follow-up decision on 75 for workers.

Unverified:
- Whether a worker reads `skills/wiki-search/SKILL.md` (basis of the first finding).
- "Real workers already retry, because AGENT.md is their system prompt" and "15 of 15 counted timeouts recovered on one retry": cycle reports and the spawn path were not read by the lens.

Checks made:
- `git diff --word-diff=porcelain -U0 a8043d9 -- skills/wiki-update/SKILL.md`: the only removed token is `it;`, replaced by `it (a delegated ingest worker's 124 is the one exception, below);`; the new sentence sits between "...to get past a failure." and "On any machine, ...". Every word of the old line 41 survives. The inserted sentence equals the plan's pinned text.
- `git diff --stat a8043d9` over `agents`, `scripts`, `skills/wiki-discover`, `skills/wiki-cycle`, `skills/wiki-search`, `wiki-seed`, `tests/skills/wiki-update`: empty. Nothing outside Scope moved; `git diff --numstat` lists only CHANGELOG.md, skills/wiki-update/SKILL.md and tests/skills/PENDING.md.
- Added line has no `key words` and no `keyword`; the removed line holds three `keyword` occurrences and all three remain (Invariants 3 and 4).
- `skills/wiki-search/SKILL.md:36` read: its "stop and report it" follows the sentence about the GPU check ("runs this same GPU check"); the later sentence "Everyone — the session and parallel ingest workers alike — uses the full search; there is no keyword fallback" is about search mode, not the timeout. This bears on the severity of the first Spec finding; the finding stands as the lens reported it.

| Claim | Verdict | Search |
|---|---|---|
| Plan step 1 (line 41 edit, word for word) | clear | line 41 read; word-diff above |
| Plan step 2 (CHANGELOG entry above 2026-12-03) | clear | CHANGELOG lines 1-25 |
| Plan step 3 (PENDING row) | clear | PENDING lines 20-34; wording findings above |
| Plan step 4 (paid run) | n/a, dropped | checkpoints.md last section |
| Decision 1 (retry once on 124) | clear | sentence read against AGENT.md:144-147 |
| Decision 2 (same words, no key words) | clear | no "key" in the sentence |
| Decision 3 (AGENT.md is the rule) | found | exit 75 finding |
| Decision 4 (helper unchanged) | clear | `scripts/wiki-qmd-query.py:965` still prints "stop and report"; `git diff --stat` for scripts empty |
| Invariants 1-4 | clear | line 41 read; word-diff |
| Invariant 5 (nothing outside Scope moved) | clear | orchestrator `git diff --stat` above |
| Out of Scope: wiki-search:36 | found | first finding |
| Out of Scope: wiki-discover:111, wiki-cycle:115, AGENT.md | clear | `git diff --stat` empty; Grep |

Read depth: CHANGELOG.md in part (1-25, the entry whole), SKILL.md in part (41, 51, 54; changed line whole), PENDING.md in part (20-34; changed row whole). Every changed line read.
Well built: the inserted sentence keeps the old line's refusals and matches AGENT.md:144-147 on the one-minute wait, the same words, the `failed: full search unavailable` wording and the fewer-workers receipt note.

## Change risk

File table:

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `skills/wiki-update/SKILL.md` | LOW (instruction prose; no auth, token, crypto, payment, external call or migration, no check removed) | 1 | in full | in full | not run |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | not run |
| `tests/skills/PENDING.md` | LOW (test log) | 1 | in full | in full | not run |

No high-risk file; the change-risk lens was not run. (Orchestrator judgement: the skill line changes a rule that stops a failing search, but it removes no check; stop and report stays for sessions, preflight failures, exit 75 and error output.)

## Summary

Standards: 7 findings (1 important: no red-then-green case, recorded as a waiver; 3 suggestions; 3 nits). Spec: 4 findings (worst: 2 important, the wiki-search:36 conflict the plan said did not exist, and the "Mark's waiver" wording for what checkpoints.md calls a reading). The axes agree on the waiver record: Standards on the missing proof, Spec on how the record words it. Worth acting on both before the change moves on. The orchestrator's own comparisons (word-diff, `--stat`, invariant counts) found line 41's old words intact and nothing outside Scope moved. needs-a-human: 0. Three of the lens's unverified claims rest on cycle reports not read here.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
