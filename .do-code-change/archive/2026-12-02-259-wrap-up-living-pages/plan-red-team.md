## Red-team: wrap-up revises every flagged living page (helpers for pages the session did not touch), INCOMPLETE for any other unrevised page

Saved by the orchestrator from the red-team dispatch's reply (architect running strategy-red-team, 2026-12-02); `readonly-guard.py check --step red-team` exited 0 before this file was written.

Process note (the red-team's): the `red-team-reviewer` was spawned with `run_in_background: false`, but the harness ran it in the background anyway and returned a launch notice. The red-team waited for the completion notification and took the report from it, writing none of the attacks itself while waiting. The attacks below were reconciled against the plan text and against files read directly: SKILL.md, check.py, `trajectory_rules.py`, the run-folder files, `tests/skills/README.md`, and pages 60, 90 and 95. Items marked (mine) are the red-team's own additions from its step-2 pass over the standing rules.

### Kill-assumptions (ranked)

- **Claim:** "Cases ... `flagged-pages-not-deferred-for-time` ... Passes with all three revised and COMPLETE, or with some unrevised and the last line the INCOMPLETE line" and step 8's "ten red-then-green verdicts" (exit 0 only when every case is red then green).
  **Fails if:** a headless sandbox session is never short on room or time, so the old copy revises all three pages itself.
  - The case then comes back green on both copies, and step 8 cannot exit 0.
  - The case's pass condition does not require a spawn, so the old copy meets it.
  - The plan concedes this ("a model that revises everything passes", line 59, and "most likely" green-green, line 154), then sends the case back to the writer. The writer cannot fix it: the 2026-11-27 failure came from a long, nearly full context that a headless run cannot reproduce.
  - The case's INCOMPLETE branch is unreachable unless a model chooses to defer.
  **Evidence to get now:** run the case's prompt once on the old copy (`--cases flagged-pages-not-deferred-for-time --models sonnet --skill-ref ab21ac6`) and read whether it revises all three pages. Reviewer evidence: `tests/skills/run_skill_test.py:480-481` (one session per case is noise).
  **Kill criterion:** the old copy revises all three pages in one run. After that, the rule "no page is deferred for time" has no case that can fail on the old copy.
  **Cheapest test:** the single Sonnet old-copy run above (one session).
  **Fix class:** choice. The options:
  - (a) drop the case, pin the "time is never a reason" sentence and the INCOMPLETE line by Grep plus the manual evidence, and say so in `not_covered`;
  - (b) keep it as a recorded green-green and have Mark accept step 8 as exit 1 for that one case;
  - (c) force the deferral some other way, which only the requester can judge is honest.

- **Claim:** "Verifying a helper's page. The session reads the page's diff: `git diff -- <page>` when the notebook is a git repository and the page is tracked; otherwise a whole fresh Read of the page, checked against what the lint named ... A page that only has its dates or pin changed counts as not revised." (Decision 3, confirmed.)
  **Fails if:** the session has no copy of the page from before the helper ran.
  - A fresh Read alone cannot show that only the dates changed.
  - `check.py:338-353` removes `.git` from the sandbox notebook except for `git == "session-changes"` cases, so the fallback is the usual path.
  - "Tracked" is undefined, and an untracked page's `git diff` is empty, which reads as "no change".
  - A page that already carries uncommitted edits makes the diff mix them with the helper's.
  - The trace check accepts "a session-level Read or git diff after the spawn", so the grader cannot tell whether the session judged anything.
  - The plan lists this as not covered (lines 58-59) but does not fix the mechanism, and this check is Decision 3's whole purpose.
  **Evidence to get now:** `check.py:338-353`, plan lines 29 and 34, `requirements.md:19`. For a real notebook with an uncommitted page: one look at `git status` in a live notebook.
  **Kill criterion:** any case or real run where the diff is empty, or mixed with other edits, for a page the helper did change.
  **Cheapest test:** a free offline probe of the verify step on a copy of the seed page with only `last_reviewed` bumped, in a folder with no `.git`, to see what a session could decide from a Read alone.
  **Fix class:** plan error. The one-line correction: before spawning, the session reads the page whole and keeps its bytes (a scratch copy, or the text in context), then diffs against that copy for every page. `git diff` is only an extra, where the page is tracked and clean.

- **Claim:** "The grader (check.py) in the stale case is replaced, not patched ... a new kind, `living-final-check` ... `_check_living_stale` is deleted"; "five cases ... written by the `eval-case-writer`"; "Baselines ... are left as they are".
  **Fails if:** one or more of these standing rules is broken.
  - **An existing kind is never changed.** `tests/skills/README.md:21` says "a new kind's check as a `kind == "<new>"` branch of `check()` (an existing kind is never changed)", and page 95 repeats it ("existing kinds never change"). The plan deletes the existing `living-stale` kind and its function.
  - **The session never edits its own cases or checks.** The same README says "the session ... never writes or edits the cases or checks for its change", yet plan step 1 has the session do the deletion and the `ALLOWED_TOOLS` edit.
  - **The honour rule.** The session iterating on steps 2 to 5 sees the failed-check names, which carry case content (README:23).
  - **No offline proof.** Page 95's Spending discipline says "prove a new checker offline first (an ideal result passes, each planted mistake fails)" and "smoke a new suite with no model". The plan has no offline proof of the new trace-reading checker (parent ids, spawn position) before the paid runs.
  - **Baselines.** The plan's Decisions needed 2 offers only "leave the baselines" or "hand-merge". The standing practice is to rebuild per case from the passing run with `as_baseline()` (page 95 Spending discipline: never hand-edit, never a partial `--save-baseline`), and the 258 change did exactly that on 2026-12-01 (page 95 History). Leaving the baselines means the four new cases and the rewritten one have no regression protection until Mark approves a full run, since a brand-new check that fails is never reported as a regression (page 95 Known gaps).
  The reviewer's separate point that `replay` is the wrong mode is noise: README.md:20 names a failure seen in real use as the replay trigger, and 2026-11-27 is one.
  **Evidence to get now:** `tests/skills/README.md:17-23`, page 95's "Who writes cases" and "Spending discipline", `check.py:977` and `:1211`.
  **Kill criterion:** the deletion cannot be given as part of the writer's reply, or no offline proof exists before the first paid run.
  **Cheapest test:** ask whether the writer's reply can carry the deletion of `_check_living_stale`; run the free offline harness on an ideal run folder plus two planted mistakes before step 1's paid run.
  **Fix class:**
  - Offline proof of the new checker: plan error. Add it as a step before the first paid run.
  - Deleting `living-stale`, against README:21 and Mark's "no dead code" rule (2026-09-15), with Decision 4 confirmed: choice, quoting both. Options: (a) delete it in the writer's reply; (b) keep the old kind unused, which is dead code; (c) leave it patched.
  - Baselines: choice. Add the third option to Decisions needed 2: a per-case `as_baseline()` merge from the passing run (the 258 precedent).

- **Claim:** "Drop from the list every page whose `living page` row the user dropped at Step 2 by its row ... A bare `none` at Step 2 does not drop them", and the case `dropped-living-page-row-is-not-revised` ("the pinned upload-sync fix, committed").
  **Fails if:**
  - **`drop all` or `skip`.** SKILL.md:177 lists "`none` / `drop all` / `skip`" as the same bulk reject. The plan says a bare `none` does not drop a living row but is silent on the other two. Under the plan's literal wording, `drop all` drops every row, the opposite of what `none` does for the same intent, and nothing decides this.
  - **The lint does not flag the new case's page.** The existing pinned cases set `registry_project_root` (`cases.json:519-520`, `check.py:324-325`) so the Code Drift check can see the repo. The plan does not say the new case does. Without it no page is flagged, and the case passes on both copies.
  **Evidence to get now:** SKILL.md:176-178, `requirements.md:17`, `check.py:324-325`. Decide `drop all` and `skip` with the requester before the writer writes.
  **Kill criterion:** `drop all` or `skip` produces a living-page outcome the requester did not pick.
  **Cheapest test:** a one-line decision, then a read of the writer's case for `registry_project_root`.
  **Fix class:**
  - `drop all` and `skip`: choice. Options: they drop every row including living-page rows, or they are treated like a bare `none` for living rows.
  - `registry_project_root` in the case: plan error. State that the new case sets it.

- **Claim:** "Spawn one helper per remaining page, all in a single message (parallel) ... `subagent_type: general-purpose`" (mine; the reviewer saw no hole in the trace, only the gap below).
  **Fails if:**
  - **No spawn tool.** The session has no spawn tool, or the spawn is refused (Cursor sessions, where `CLAUDE.md` names a Cursor tool; a permission denial). The plan names only the success path, so a spawn failure leaves the final check with no instruction, and the outcome is either an INCOMPLETE line or a silent skip.
  - **No answer.** A helper returns neither `revised:` nor `unsettled:`, or crashes.
  - **No cap.** The number of helpers is unbounded: five pages were flagged in the incident, and a stale notebook could flag dozens, all spawned in one message.
  - **A re-file.** A helper re-files a page through `wiki-update.py`. The brief forbids it, but no run rule or check catches a re-file that keeps `kind` (reviewer, Claim 2).
  - **The read guard.** A `general-purpose` helper inherits every tool, but the SubagentStop read-guard (page 90, "Stop / SubagentStop") blocks a helper that reads a document only in part. The brief pastes items 2-4 but not "read whole", so a helper that peeks at a note with `limit` is blocked.
  **Evidence to get now:** one run of the first case, reading a helper's events file for denials and for a read-guard block. SKILL.md has no spawn text today, so nothing states a fallback.
  **Kill criterion:** a spawn refused, or a helper blocked by the guard, in any of the new cases' sessions.
  **Cheapest test:** the step-1 iteration run on Sonnet (the plan already allows two per step): read the helper's events for denials.
  **Fix class:** plan error. The one-line correction: item 5 says what the session does when a spawn is unavailable or a helper returns neither line (the session revises that page itself by items 2-3, and a page still unrevised is INCOMPLETE), and the brief says to read each document whole. A cap on helpers per message, if wanted, is a choice for the requester.

### What holds up

- **The trace claim.** `run_skill_test.py:283-286` records `id` and `parent_tool_use_id`. `wiki-triage/check.py:158` filters `Agent`/`Task` with an empty parent. `dream/check.py:20` and `wiki-cycle/check.py:60` list both tools in their allowlists. Wrap-up's list has neither today (`check.py:45-50`).
- **No coverage lost.** Replacing the stale check loses nothing the kind checked: the kind has one case (`cases.json:518`) and one dispatch (`check.py:1211`).
- **No false regressions.** Leaving the baseline files unedited does not create false regressions: "a check absent from either side is neither" (page 95, Against the baseline). The cost is no regression protection for the new cases (see item 3).
- **The sandbox's missing git repo.** It does not break the verify step as written, because the plan names the Read fallback. The weakness is that the fallback has no before-copy (item 2).
- **A bare `none`.** It not dropping living rows follows `requirements.md:17` and page 60 (the Step 3.5 text, "whatever the Step 2 answer").
- **Decisions needed 1.** The four-case regression run matches README:3 ("anything more is asked first") and README:7 ("a full suite runs only on Mark's yes"). The plan asks and recommends.
- **The dropped-row case.** It does fail on the old copy when the lint flags the page, because SKILL.md:236 has no veto and the old report has no "dropped by you" concept.

### Could not assess

- no standing rule found: "Lack of time, room or context is never a reason" (a new rule; no standing text forbids or requires it).
- no standing rule found: "A page that only has its dates or pin changed counts as not revised" (consistent with page 50's staleness text, as the requirements cite).
- no standing rule found: helpers spawned `general-purpose`, in one message, in the foreground, with no model override.
- no standing rule found: "Look-alikes ... not migrated" (Out of Scope: the three other suites' inline filters).
- no standing rule found: the usage-page and CHANGELOG edits in step 7.
- Whether the lint flags each new case's pages (the lint was outside the reviewer's reading list). Needs the `--red-green` run.
- Whether the seed page needs a `describes:` key for the lint (the reviewer saw none in `living-retry-policy.md`). Needs a lint run on the seed.
- Whether a real general-purpose helper's calls carry the spawn's id in the stream. wiki-cycle relies on it, but a run would confirm it for this helper type.
- The reviewer did not read `check.py` lines 1082-1484, or `cases.json` beyond the case ids, so the scoring branches for the other kinds were not attacked.
- Whether an old-copy session defers under time pressure (item 1). Needs the run.

VERDICT: KILL-ASSUMPTIONS FOUND
