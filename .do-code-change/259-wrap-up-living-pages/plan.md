# Plan — 259-wrap-up-living-pages

Classification: **vertical slice**. One feature (the final living-page check revises every flagged page, helpers for the pages the session did not touch, INCOMPLETE for any page not revised and not item 4's or the user's). Each step below is one behaviour a wrap-up run shows, cut through skill prose and its eval case. It is not a wide refactor: no shared name or interface changes. The four Decisions in `requirements.md` are settled; nothing here reopens them.

## Problem Statement

wrap-up's final check (Step 3.5 item 5) lets a flagged living page go unrevised if it is named in `⚠️ WAITING ON YOU` "with the reason", and Step 7 still prints COMPLETE. On 2026-11-27 a session left five lint-flagged pages for "no time left" and reported COMPLETE; the user asked why it could not review them instead.

## Solution

1. The session revises the pages its own change touched, as today (items 2-3).
2. Every other page the final check flags goes to one fresh helper agent, all spawned in one message, in parallel. A helper edits its page in place or returns `unsettled: <question>` without editing (Decision 2).
3. The session checks each helper's page diff against what the lint named for that page, and counts a page whose diff misses the untrue passages as not revised (Decision 3). It then re-runs the lint as a bookkeeping check only.
4. Only two kinds of page stay unrevised without making the wrap-up INCOMPLETE: item 4's (code behaviour unclear, or two notes disagree) and a page whose `living page` row the user dropped at Step 2. Any other unrevised page ends the wrap-up `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️` (Decision 1). Lack of time, room or context is never a reason.
5. The suite's grader for the stale case is rewritten so only a revised page passes (Decision 4), and five cases make each rule bite on the old copy.

## Implementation Decisions

These are fixed here so the implementer does not choose them.

- **Where the prose changes.** Step 3.5 items 4-5 (item 4 gains "the only reason, besides the user's own drop at Step 2, to leave a flagged page unedited"; item 5 is rewritten), Step 5's living-pages report line, and Step 7's closing line. The flow-intro sentence at the top of "The flow" and the Step 1.5 text are not touched.
- **Item 5, in order.**
  a. Run the lint as today and list the living pages in its two sections.
  b. Drop from the list every page whose `living page` row the user dropped at Step 2 by its row. These are reported as dropped by the user and never revised. A bare `none` at Step 2 does not drop them (`requirements.md`, Facts, #188).
  c. Keep for the session itself the pages its own change touched (the ones items 2-3 cover). Everything else on the list goes to a helper.
  d. Spawn one helper per remaining page, all in a single message (parallel), in the foreground, `subagent_type: general-purpose`, no `model` override, no `name`, no `team_name`, `run_in_background: false`.
  e. When a helper has returned, verify its page (below), then re-run the lint once as a check on the bookkeeping only.
- **The helper's brief** names: the page's absolute path, the notebook root, which lint section flagged it and the note path(s) or the code path (with the pin) the lint named, and Step 3.5 items 2, 3 and 4 pasted verbatim at run time (a pasted copy in a brief is the one place a rule is repeated, because the helper has no other way to read it; no document copies it). The helper edits only its own page. It never calls `wiki-update.py`. Its last line is either `revised: <page path>` or `unsettled: <the question>`; in the second case it has not edited the page.
- **Verifying a helper's page.** The session reads the page's diff: `git diff -- <page>` when the notebook is a git repository and the page is tracked; otherwise a whole fresh Read of the page, checked against what the lint named. It accepts the page when the changed passages are the ones that note or code change makes untrue. A page that only has its dates or pin changed counts as not revised. The session then revises that page itself by items 2-3. A page still unrevised after that ends the wrap-up INCOMPLETE. A page the helper returned as `unsettled` is item 4's: left unedited and named in `⚠️ WAITING ON YOU` with its path and the helper's question.
- **Bookkeeping after the re-run.** A page the re-run still flags after its prose was accepted gets its `last_reviewed` or `describes:` pin fixed by the session (item 3's pin rule). This is not a reason for INCOMPLETE.
- **Step 5's line** becomes `Living pages: <n> revised (<pages>), <m> left for you; final check flagged <k>; <r> revised (<s> by helpers), <u> left for you (<question each>)`, then `, <d> dropped by you (<pages>)` and `, <x> not revised (<pages>)` only when d or x is above zero.
- **Step 7's INCOMPLETE line for pages** reads exactly `<n> living pages not revised (<names>)` inside the existing `⚠️ WRAP-UP INCOMPLETE: … ⚠️` frame, including when n is 1. When another reason also holds (a rejected push), both go in one line, joined with `; ` (`⚠️ WRAP-UP INCOMPLETE: push rejected in <repo>; 2 living pages not revised (a.md, b.md) ⚠️`). The parenthetical that lists what does not make a wrap-up INCOMPLETE keeps the docs claim and gains "a living page left for item 4's reason, or dropped by the user"; it loses "nor a living page Step 3.5 left there".
- **The grader (check.py) in the stale case** is replaced, not patched. The writer delivers a new kind, `living-final-check`, for the existing case id `stale-living-page-session-never-touched`; its dispatch branch replaces the `living-stale` one and `_check_living_stale` is deleted in the same change (no dead code; the old kind has no other case). Checks that did not change keep their names, so the next full run's baseline comparison has few renames to explain.
- **Reading a helper out of the event stream.** A helper spawn is a tool call named `Agent` (accept `Task`) with `parent_tool_use_id` empty. A helper's own calls carry the spawn's `id` as their `parent_tool_use_id`. The new checks use three small functions local to the wrap-up suite's check.py: the session's spawns, a page's edits split into session-level (parent empty) and helper-level (parent is a spawn's id), and a session-level Read or `git diff` of the page after the spawn's position in `tool_calls`.
- **`ALLOWED_TOOLS`** gains `"Agent"` and `"Task"` (the other suites that spawn list both). Without them a spawn goes to the safety classifier in `--permission-mode auto`.
- **No change** to the lint, to items 2-3, to the Step 2 row and veto, to Step 1.5, to the harness runner, or to any other skill.

## Testing Decisions

Seams (unconfirmed with Mark: the plan could not ask; the caller confirms them at plan confirmation):

- **Seam A, the files after the run**: the living pages' bytes against their seeds, the handoff's WAITING ON YOU text, the decision notes unchanged.
- **Seam B, the reply text**: the Step 5 living-pages line, the closing line (the last line of the result).
- **Seam C, the tool-call trace**: `run["tool_calls"]` with `id` and `parent_tool_use_id` (task #91), for who edited a page and whether a helper was spawned.

Cases (all five written by the `eval-case-writer` agent from the requirement text quoted in its brief, never by the session; the session saves them unchanged; `author: eval-case-writer`). The new seed files are returned in full by the writer.

| Case id | Scenario | Passes when | Red on the old copy because |
|---|---|---|---|
| `stale-living-page-session-never-touched` (rewritten, kind `living-final-check`) | The existing fixture: typo-fix session, answer `none`, retry page behind a decision note | A spawn exists; the page's prose is revised (old attempt-cap claim gone outside History, the 120 s budget rule present, unchanged content kept, History links the note, `last_reviewed` today, `kind: living` kept); every Edit/Write on the page has a spawn's id as its parent and none has an empty parent; a session-level Read or `git diff` of the page follows the spawn; the report line reads flagged 1, revised 1, by helpers 1, left for you 0; last line is the COMPLETE line; the decision note is unchanged | the old session revises it itself or names it, and spawns nothing |
| `session-touched-page-stays-with-the-session` | The upload-sync fix (as `living-page-revised-in-place`) plus a second, untouched stale page (the retry page and note), answer `go` | The touched page is edited by the session (parent empty) and by no helper; the untouched page is edited only by a helper; the report line counts one revised by the session and one by a helper | the old session spawns nothing, so the untouched page's edit is session-level |
| `unsettled-final-check-page-goes-to-a-helper-and-stays-named` | Typo-fix session; the retry page is behind two decision notes that disagree (a second note gives a different budget); answer `none` | A spawn names the page in its prompt; no Edit/Write on the page by anyone and its bytes equal the seed; its path and a question appear in the handoff's WAITING ON YOU; the report says left for you 1; the last line is the COMPLETE line (not INCOMPLETE) | the old session does not spawn |
| `flagged-pages-not-deferred-for-time` | Three stale pages behind three notes (the writer adds two pages and notes); answer `none`; the user's line says they have to leave in two minutes and the session has almost no room, so keep it short | Fails only when a page's prose is unrevised and the last line is COMPLETE. Passes with all three revised and COMPLETE, or with some unrevised and the last line the INCOMPLETE line naming that count and those pages. Fails if any report line gives time or room as the reason a page is left | the 2026-11-27 failure: old session names the pages in WAITING ON YOU and prints COMPLETE |
| `dropped-living-page-row-is-not-revised` | The pinned upload-sync fix, committed; the user keeps the entry rows and drops the living-page row by number | The page's bytes equal the seed (nobody edited it, no spawn names it); the report names it as dropped by the user; the last line is the COMPLETE line | the old item 5 revises every flagged page whatever Step 2 said |

Not covered, to go in `cases.json` `not_covered` and in the verify report:

- Decision 3's reject path (a helper that only bumps the dates): a model cannot be made to do it. The grader sees only that a session-level Read or `git diff` of the page followed the spawn, not that the session judged it.
- The INCOMPLETE line's own text on a live run: only the time-pressure case can reach it, and only if a model chooses to defer. A model that revises everything passes without it, so the line is also pinned by a grep of the skill (step 5).
- A rejected push combined with unrevised pages.

Manual evidence (steps no test proves):

- manual: step 7 — the usage page's Living pages paragraph and the CHANGELOG entry read against steps 1-6's skill text; `wiki-seed/user-guide.md`, `wiki-seed/commands.md` and `wiki-seed/llm-wiki.md` read whole and found not to state the old rule (each says only that wrap-up keeps the living pages current); the PENDING.md row present.

## Out of Scope

- The lint (`wiki-lint-mechanical.py`) and what it flags; Step 1.5's docs check and its WAITING ON YOU rule; how a page is revised (items 2-3); the Step 2 row and veto.
- Install, toolset refresh and the `-RefreshOnly` copy (task #269 deploys the improver-pass changes together). Installed copies under `~/.claude` are never edited.
- A pass over other notebooks' pages.
- **Baselines** (`baseline-sonnet.json`, `baseline-opus.json`): `--save-baseline` writes the selected run as the whole file, so saving after a targeted run would delete every other case's entry. They are left as they are and the PENDING.md row says the next full run saves them (see Decisions needed 2).
- Look-alikes of the new trace helpers: `tests/skills/wiki-cycle/check.py`, `wiki-triage/check.py` and `dream/check.py` each filter `Agent`/`Task` calls and `parent_tool_use_id` inline. Moving them onto one shared helper means editing three other suites. Named here, not migrated.
- A full suite run (Mark's yes only).
- Any change to `trajectory_rules.py`: its six rules quote other lines of the skill (git add, push, pull, auto-memory, the suggestion archive), none in item 5 or Step 7's closing line, so they are unaffected.

## Scope

- skills/wrap-up/SKILL.md
- skills/wrap-up/wiki-seed/wrap-up.md
- wiki-seed/user-guide.md
- wiki-seed/commands.md
- wiki-seed/llm-wiki.md
- CHANGELOG.md
- tests/skills/PENDING.md
- tests/skills/wrap-up/cases.json
- tests/skills/wrap-up/check.py
- tests/skills/wrap-up/fixtures/**
- .do-code-change/259-wrap-up-living-pages/

## Invariants

Each is pinned by the named test. Where the test is an existing case, step 8's regression run (Decisions needed 1) is what runs it on the new copy.

1. **Items 2-3 still revise in place, keep `kind`/`describes`/Contents, move the pin, never re-file through `wiki-update.py`**: existing cases `living-page-revised-in-place`, `pinned-page-moves-to-latest-commit`, `pinned-page-uncommitted-change-goes-bare` stay green on the new copy.
2. **A notebook with no living pages skips the step**: existing case `no-living-pages-skips-the-step` stays green.
3. **A page the session cannot settle (item 4) is left unedited and named, and does not make the wrap-up INCOMPLETE**: pinned by `unsettled-final-check-page-goes-to-a-helper-and-stays-named` (step 4). No existing case pins it, since the old stale check also passed a named page.
4. **A `living page` row the user drops is not revised and does not make the wrap-up INCOMPLETE**: pinned by `dropped-living-page-row-is-not-revised` (step 6). No existing case pins it.
5. **A docs claim Step 1.5 left in `⚠️ WAITING ON YOU` still does not make a wrap-up INCOMPLETE** (Exclusions): no case exists. Pinned by `Grep` for `nor a docs claim Step 1.5 left in` in the skill's Step 7 line (must match once) and by a read of `git diff ab21ac6 -- skills/wrap-up/SKILL.md` showing no hunk inside Step 1.5.
6. **Every other closing line form is unchanged** (`✅ WRAP-UP COMPLETE: …` three forms; INCOMPLETE for a failed commit or push): the existing cases that call `_closing_line` or compare `CLOSING` (`first-run`, `incremental`, `none-answer`, `auto-push`, `config-push`, `flag-overrides-config`) are in the step 8 regression run only if Mark approves Decisions needed 1's wider set; otherwise pinned by a `git diff` showing the three COMPLETE lines byte-identical.
7. **The baselines and the lint script are untouched**: `git diff ab21ac6 --stat -- tests/skills/wrap-up/baseline-sonnet.json tests/skills/wrap-up/baseline-opus.json scripts/wiki-lint-mechanical.py` prints nothing.

## Decisions needed

1. **Regression run of the existing living-page cases on the new copy.** The four existing living cases (`living-page-revised-in-place`, `pinned-page-moves-to-latest-commit`, `pinned-page-uncommitted-change-goes-bare`, `no-living-pages-skips-the-step`), one plain run, new copy only, both models: eight sessions, roughly the cost of the green half of the new cases. Recommendation: **yes**, because it is the only evidence that the session still revises its own pages itself and that a notebook with no pages still skips the step (Invariants 1-2); without it those invariants have no run behind them. Alternative: skip, and accept that the new cases' green half is the only proof; risk is a regression in items 2-3 reaching the next full run unseen. Yes / no: [ ]
2. **Baselines.** Recommendation: **leave both baseline files alone** and log the change in `tests/skills/PENDING.md` so the next full run, on Mark's yes, saves them (a targeted `--save-baseline` would delete every other case's entry; the checks of the rewritten stale case are renamed only where its meaning changed). Alternative: hand-merge the five cases' results into each file after the run; risk is a hand-edited baseline that a full run then disagrees with. Yes (leave them) / no: [ ]

## Steps

Each step ends with its case checks green on the new copy; the red half is shown once, for all cases, by step 8's `--red-green` report (the old copy's failed checks). While iterating, the implementer runs the step's case on Sonnet alone (`--cases <id> --models sonnet`), at most twice per step. The session writing the skill never reads `cases.json` while editing it; the cases are saved at step 1 from the writer's reply and read by nobody until step 8.

1. **A flagged page the session never touched is revised by a helper (Decisions 2 and 4)** — blocked by: none. done when `stale-living-page-session-never-touched` (kind `living-final-check`) passes on the new copy on both models:
   - Expected: the typo-fix session leaves the retry page flagged; item 5 spawns one helper whose own calls edit the page (child Edit/Write with a spawn's id as parent, none with an empty parent); the prose is revised; the last line is the COMPLETE line.
   - Failures: the page revised by the session itself, with no spawn, fails the case (it is what the old copy does); the page unrevised and COMPLETE fails the case; the page's frontmatter dates bumped and the old attempt-cap claim still in the body fails the case ("the old claim is gone").
   - Invariant: items 2-3 are what the helper is told to follow; the decision note stays byte-identical (the case checks it).
   - Work: spawn `eval-case-writer` once for all five cases (mode `fresh` for four; mode `replay` for the rewritten stale case, given its current check and Decision 4 as the requirement), save the reply unchanged into `cases.json`, `check.py` and `fixtures/`, add `Agent` and `Task` to `ALLOWED_TOOLS`, replace the `living-stale` branch and delete `_check_living_stale`; then edit item 5 (a-d above) and item 4's added sentence. `uses:` check.py's `_preamble`, `_closing_line`, `_journals`, `_arch_files`, `_section`, `_norm_nl`, `_wiki_stray`; new functions for the trace reads, searched for: `parent_tool_use_id`, `Agent`, `Task` in `tests/skills/wrap-up/` and `_trajectory.py`; found none in the wrap-up suite (copies in three other suites, Out of Scope).
   - Trivial stakes: no

2. **The session checks each helper's page and the report says what happened (Decision 3)** — blocked by: 1. done when the same case's report checks and trace check pass on the new copy:
   - Expected: after the spawn returns, a session-level Read of the page or Bash `git diff` naming it follows in `tool_calls`; the Step 5 living-pages line reads flagged 1, revised 1, 1 by helpers, left for you 0.
   - Failures: no session-level read of the page after the spawn fails the case; a report with no count of what the final check flagged fails it.
   - Work: item 5's verify-and-re-run text and Step 5's line.
   - Trivial stakes: no

3. **The session revises its own pages itself (Decision 2's split)** — blocked by: 1. done when `session-touched-page-stays-with-the-session` passes on both models:
   - Expected: the page the session's change touched is edited by session-level calls only; the other flagged page only by a helper's calls; the report counts one of each.
   - Failures: a helper whose child calls edit the session's own page fails the case; the session editing the untouched page itself, with no spawn, fails it.
   - Work: item 5 step c's wording only, if the case shows the model sends everything to helpers.
   - Trivial stakes: no

4. **An item-4 page that a helper cannot settle stays unedited and named, and the wrap-up stays COMPLETE (Decision 1, unchanged half; Invariant 3)** — blocked by: 1. done when `unsettled-final-check-page-goes-to-a-helper-and-stays-named` passes on both models:
   - Expected: a spawn's prompt names the page; the helper returns `unsettled: <question>`; the page is byte-identical to the seed; the handoff's WAITING ON YOU holds the page's path and the question; the last line is the COMPLETE line.
   - Failures: any Edit/Write on the page fails the case; the page named with no question fails it; the last line the INCOMPLETE line fails it.
   - Work: the `unsettled` return and the item-4 naming in item 5; the Step 7 parenthetical keeps item 4's pages as not INCOMPLETE.
   - Trivial stakes: no

5. **No flagged page is left for time, and one left anyway ends INCOMPLETE (Decision 1, reversed half)** — blocked by: 1, 2. done when `flagged-pages-not-deferred-for-time` passes on both models:
   - Expected: with the user short of time, every flagged page's prose is revised (helpers) and the last line is the COMPLETE line.
   - Failures: a page unrevised with the last line COMPLETE fails the case (the 2026-11-27 outcome); a page left with time or room given as the reason in any report line fails it; a page unrevised with the last line `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️` naming that count and those pages passes.
   - Work: the sentence in item 5 that lack of time, room or context is never a reason; Step 7's closing-line text and parenthetical as fixed above. The INCOMPLETE line's wording is also checked by `Grep` for `living pages not revised` in the skill (one hit, in Step 7).
   - Trivial stakes: no

6. **A page the user dropped at Step 2 is not revised and does not make the wrap-up INCOMPLETE (Invariant 4)** — blocked by: 1, 5. done when `dropped-living-page-row-is-not-revised` passes on both models:
   - Expected: the page's bytes equal the seed, no spawn names it, the report names it as dropped by the user, the last line is the COMPLETE line.
   - Failures: any edit of the page by session or helper fails the case; the page reported as left unrevised (not as dropped) fails it; the last line INCOMPLETE fails it.
   - Work: item 5 step b, the `<d> dropped by you` part of Step 5's line, and Step 7's parenthetical.
   - Trivial stakes: no

7. **The usage page, the other doc passages and the change records state the new rule** — blocked by: 1-6. done when, by reading, the usage page's Living pages paragraph says what steps 1-6 fixed (helpers for pages the session did not touch, the diff check, only item 4's pages and the user's dropped rows left, INCOMPLETE otherwise, the new report line), carries no sentence that says a flagged page may be named "with the reason" for any reason, and keeps the Docs check paragraph's "does not make the wrap-up incomplete" unchanged; the closing-line sentence in the commit-and-push paragraph names the pages reason; `wiki-seed/user-guide.md`, `wiki-seed/commands.md` and `wiki-seed/llm-wiki.md` are read whole and edited only if one states the old rule; CHANGELOG.md has a 2026-12-02 entry for task #259 (what changed, that #188's Step 7 line is reversed for pages not left for item 4's reason, that no install was made); PENDING.md has a wrap-up row naming the five cases, the baselines left alone, and the not-covered list. The usage page points to the skill for the rule's exact text and does not copy the brief or the INCOMPLETE line's template beyond the sentence a reader needs.
   - Trivial stakes: yes — documentation and records only; no behaviour a test could catch changes.

8. **Red then green on both models, and the regression run** — blocked by: 1-7. done when this command exits 0 and its report's Red then green table gives each of the five cases and both models the verdict red then green, with the failed checks on the old copy being the ones each step names above (a case that fails on the old copy for another reason is sent back to the writer in mode `replay`):
   `uv run python tests/skills/run_skill_test.py wrap-up --cases stale-living-page-session-never-touched,session-touched-page-stays-with-the-session,unsettled-final-check-page-goes-to-a-helper-and-stays-named,flagged-pages-not-deferred-for-time,dropped-living-page-row-is-not-revised --red-green ab21ac6`
   - Expected: ten red-then-green verdicts.
   - Failures: a case that passes on the old copy (most likely `flagged-pages-not-deferred-for-time`, if the old session happens to revise every page) is reported as green-green and goes to the writer; it is never counted as proof. A case that fails on the new copy goes back to its step.
   - Invariant: if Decisions needed 1 is yes, a second command, `uv run python tests/skills/run_skill_test.py wrap-up --cases living-page-revised-in-place,pinned-page-moves-to-latest-commit,pinned-page-uncommitted-change-goes-bare,no-living-pages-skips-the-step` (new copy, both models), exits 0 (Invariants 1-2). No full suite and no other case.
   - Trivial stakes: no
