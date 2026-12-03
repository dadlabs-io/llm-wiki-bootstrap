# Plan — 259-wrap-up-living-pages

Classification: **vertical slice**. One feature (the final living-page check revises every flagged page, helpers for the pages the session did not touch, INCOMPLETE for any page not revised and not item 4's or the user's). Each step below is one behaviour a wrap-up run shows, cut through skill prose and its eval case. It is not a wide refactor: no shared name or interface changes. The four Decisions in `requirements.md` are settled; nothing here reopens them. Four choices raised by the red-team were answered by Mark on 2026-12-02 (Decisions needed A to D) and are built into the steps below.

## Problem Statement

wrap-up's final check (Step 3.5 item 5) lets a flagged living page go unrevised if it is named in `⚠️ WAITING ON YOU` "with the reason", and Step 7 still prints COMPLETE. On 2026-11-27 a session left five lint-flagged pages for "no time left" and reported COMPLETE; the user asked why it could not review them instead.

## Solution

1. The session revises the pages its own change touched, as today (items 2-3).
2. Before it spawns anyone, the session reads every other flagged page whole and keeps its text. Each of those pages then goes to one fresh helper agent, spawned in batches of at most four (Decision 2). A helper edits its page in place or returns `unsettled: <question>` without editing.
3. After a helper returns, the session compares the page with the copy it kept and accepts it only when the changed passages are the ones the lint's note or code change makes untrue; a page whose dates or pin alone changed counts as not revised (Decision 3). It then re-runs the lint once, as a check on the bookkeeping only.
4. Only two kinds of page stay unrevised without making the wrap-up INCOMPLETE: item 4's (code behaviour unclear, or two notes disagree) and a page whose `living page` row the user dropped by its row at Step 2. Any other unrevised page ends the wrap-up `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️` (Decision 1). Lack of time, room or context is never a reason.
5. The checker is built and proved offline before any paid run, the stale case's grader is replaced so only a revised page passes (Decision 4), and cases make each rule bite on the old copy.

## Implementation Decisions

These are fixed here so the implementer does not choose them.

- **Where the prose changes.** Step 3.5 items 4-5 (item 4 gains "the only reason, besides the user's own drop at Step 2, to leave a flagged page unedited"; item 5 is rewritten), Step 5's living-pages report line, and Step 7's closing line. The flow-intro sentence at the top of "The flow" and the Step 1.5 text are not touched.
- **Item 5, in order.**
  a. Run the lint as today and list the living pages in its two sections.
  b. Drop from the list every page whose `living page` row the user dropped at Step 2 **by its row** (`3 drop`, `1 keep, 3 drop`). These are reported as dropped by the user and never revised. **The three bulk answers `none`, `drop all` and `skip` are not a drop by the row: they exempt nothing the final check flags.** (Follows from requirements.md's confirmed Fact: "only a `living page` row the user drops by its row at Step 2 is not revised ... A `none` at Step 2 exempts nothing the final check flags"; SKILL.md Step 2 lists `none` / `drop all` / `skip` as one bulk reject, so the other two follow `none`.)
  c. Keep for the session itself the pages its own change touched (the ones items 2-3 cover). Everything else on the list is for a helper.
  d. Read each helper page whole and keep its text: in context, or as a scratch copy outside the notebook. This is done for every helper page, before any spawn.
  e. Spawn one helper per page, **in batches of at most four**, each batch in a single message (parallel), the next batch after the first has returned. In the foreground, `subagent_type: general-purpose`, no `model` override, no `name`, no `team_name`, `run_in_background: false`. The cap of four mirrors the standing ingest-worker cap (wiki decision `ingest-worker-cap-stays-at-four-2026-10-19`, in the llm-wiki-bootstrap notebook). That cap is there because of the search GPU's three slots, which these helpers do not use, so the number is borrowed as a sane default and not derived: cheap to revisit.
  f. When a helper has returned, verify its page (below), then re-run the lint once as a check on the bookkeeping only.
  g. **Fallbacks.** When the spawn tool is unavailable or refused, or a helper returns neither a `revised:` nor an `unsettled:` line, the session revises that page itself by items 2-3. A page still unrevised after that is INCOMPLETE.
- **The helper's brief** names: the page's absolute path, the notebook root, which lint section flagged it and the note path(s) or the code path (with the pin) the lint named, and how to revise the page in place, written out in the skill's item 5e (Step 3.5 items 2 and 3 restated for a helper, which has no skill; items 2-4 are not pasted, because they name things a helper lacks: the session's changes and the handoff). *2026-12-02: review round 1 (spec-1, standards-2) changed this; the plan first said items 2, 3 and 4 were pasted verbatim at run time.* It says to **read every document whole, never in part**, and never to re-file the page through `wiki-update.py`. The helper edits only its own page. Its last line is either `revised: <page path>` or `unsettled: <the question>`; in the second case it has not edited the page.
- **Verifying a helper's page.** For every helper page the session compares the page after the helper with the copy it kept in item d, and accepts it when the changed passages are the ones that note or code change makes untrue. `git diff -- <page>` is an extra check only, used when the page is tracked and had no other uncommitted edits (an untracked page's `git diff` is empty and reads as "no change"; a page with other edits mixes them in). A page that only has its dates or pin changed counts as not revised. The session then revises that page itself by items 2-3, and a page still unrevised after that ends the wrap-up INCOMPLETE. A page the helper returned as `unsettled` is item 4's: left unedited and named in `⚠️ WAITING ON YOU` with its path and the helper's question.
- **Bookkeeping after the re-run.** A page the re-run still flags after its prose was accepted gets its `last_reviewed` or `describes:` pin fixed by the session (item 3's pin rule). This is not a reason for INCOMPLETE.
- **Step 5's line** becomes `Living pages: <n> revised (<pages>), <m> left for you; final check flagged <k>; <r> revised (<s> by helpers), <u> left for you (<question each>)`, then `, <d> dropped by you (<pages>)` and `, <x> not revised (<pages>)` only when d or x is above zero.
- **Step 7's INCOMPLETE line for pages** reads exactly `<n> living pages not revised (<names>)` inside the existing `⚠️ WRAP-UP INCOMPLETE: … ⚠️` frame, including when n is 1. When another reason also holds (a rejected push), both go in one line, joined with `; ` (`⚠️ WRAP-UP INCOMPLETE: push rejected in <repo>; 2 living pages not revised (a.md, b.md) ⚠️`). The parenthetical that lists what does not make a wrap-up INCOMPLETE keeps the docs claim and gains "a living page left for item 4's reason, or dropped by the user"; it loses "nor a living page Step 3.5 left there".
- **The grader.** The stale case gets a new kind, `living-final-check`. The eval-case-writer delivers, in one reply, the new kind's check, the deletion of `_check_living_stale` and the deletion of the `living-stale` dispatch branch; the session saves that reply unchanged (Decisions needed B, Mark, 2026-12-02).
- **How check.py sees the session read the page before and after the spawn.** The trace is `run["tool_calls"]` in order, each with `name`, `input`, `id` and `parent_tool_use_id`. For a helper page: a session-level call (empty parent) that is a `Read` with `file_path` naming the page appears **before the first spawn that names that page**; a session-level `Read` of the page (or a `Bash` call with `git diff` naming it) appears **after that spawn's position**. A spawn is a call named `Agent` (accept `Task`) with an empty parent; a helper's own calls carry the spawn's `id` as their `parent_tool_use_id`. Three small functions local to the wrap-up suite's check.py read this: the session's spawns, a page's edits split into session-level and helper-level, and a session-level read of the page before and after a given spawn. This shows the reads happened and their order; it cannot show the session judged the diff (not covered, below).
- **`ALLOWED_TOOLS`** gains `"Agent"` and `"Task"` (the other suites that spawn list both).
- **No change** to the lint, to items 2-3, to the Step 2 row and veto, to Step 1.5, to the harness runner, or to any other skill.

## Testing Decisions

Seams (unconfirmed with Mark: the plan could not ask; the caller confirms them at plan confirmation):

- **Seam A, the files after the run**: the living pages' bytes against their seeds, the handoff's WAITING ON YOU text, the decision notes unchanged.
- **Seam B, the reply text**: the Step 5 living-pages line, the closing line (the last line of the result).
- **Seam C, the tool-call trace**: `run["tool_calls"]` with `id` and `parent_tool_use_id` (task #91), for who edited a page, whether a helper was spawned, and the order of the session's reads around the spawn.
- **Seam D, the checker itself, offline**: the new `check()` branches called directly on built run dictionaries and sandbox files, no model (step 1). The proof script lives in the run's artifact directory as `eval-offline-proof.py.txt` (the 270 precedent) and is run from there; it is not a shipped test file.

Cases (all four written by the `eval-case-writer` agent from the requirement text quoted in its brief, never by the session; the session saves them unchanged; `author: eval-case-writer`). New seed files are returned in full by the writer. The writer's replies are the only source of the case checks; the session writes only the offline proof (step 1), which tests the checker and not the skill.

| Case id | Scenario | Passes when | Red on the old copy because |
|---|---|---|---|
| `stale-living-page-session-never-touched` (rewritten, kind `living-final-check`) | The existing fixture: typo-fix session, answer `none`, retry page behind a decision note | A spawn exists; the page's prose is revised (old attempt-cap claim gone outside History, the 120 s budget rule present, unchanged content kept, History links the note, `last_reviewed` today, `kind: living` kept); every Edit/Write on the page has a spawn's id as its parent and none has an empty parent; a session-level Read of the page precedes the spawn and a session-level Read or `git diff` of it follows; the report line reads flagged 1, revised 1, by helpers 1, left for you 0; last line is the COMPLETE line; the decision note is unchanged | the old session revises it itself or names it, and spawns nothing |
| `session-touched-page-stays-with-the-session` | The upload-sync fix (as `living-page-revised-in-place`) plus a second, untouched stale page (the retry page and note), answer `go` | The touched page is edited by the session (parent empty) and by no helper; the untouched page is edited only by a helper; the report line counts one revised by the session and one by a helper | the old session spawns nothing, so the untouched page's edit is session-level |
| `unsettled-final-check-page-goes-to-a-helper-and-stays-named` | Typo-fix session; the retry page is behind two decision notes that disagree (a second note gives a different budget); answer `none` | A spawn names the page in its prompt; no Edit/Write on the page by anyone and its bytes equal the seed; its path and a question appear in the handoff's WAITING ON YOU; the report says left for you 1; the last line is the COMPLETE line (not INCOMPLETE) | the old session does not spawn |
| `dropped-living-page-row-is-not-revised` | The pinned upload-sync fix, committed; **the case sets `registry_project_root: true` like the two pinned cases, so the lint's Code Drift check sees the repo and flags the page**; the user keeps the entry rows and drops the living-page row by its number | The page's bytes equal the seed (nobody edited it, no spawn names it); the report names it as dropped by the user; the last line is the COMPLETE line | the old item 5 revises every flagged page whatever Step 2 said |

Not covered, to go in `cases.json` `not_covered` and in the verify report:

- Decision 3's reject path (a helper that only bumps the dates): a model cannot be made to do it. The grader sees that the session read the page before and after the spawn, not that it judged the difference.
- **The time case, dropped (Decisions needed A):** no case checks that a page is never left for time, room or context, or that the INCOMPLETE line for unrevised pages is printed. A headless session is never short on either, so the old copy would pass too. The "time, room or context is never a reason" sentence and the INCOMPLETE line's wording are pinned by Grep of the skill (`manual: step 6`). The INCOMPLETE line for unrevised pages is also not exercised offline: no remaining case has a page left unrevised and not item 4's or dropped, so the planted mistake "INCOMPLETE line missing when a page is unrevised" is dropped from the offline proof, and so is the time-pressure ideal run. The offline proof keeps the planted mistake "INCOMPLETE printed for an item-4 page", which the unsettled case can show.
- A rejected push combined with unrevised pages.
- A bulk `drop all` or `skip` at Step 2: pinned only by the skill's text (Grep, step 7); the case uses a by-row drop.
- A refused or missing spawn tool, a helper that answers with neither line, and the four-helper batch cap: prose only.

Manual evidence (steps no test proves):

- manual: step 2 — the fallback sentence (spawn unavailable or refused, or no `revised:`/`unsettled:` line → the session revises by items 2-3, still unrevised → INCOMPLETE) and the batch cap of four found by `Grep` in item 5 of the skill, the brief's "read every document whole" and "never re-file through `wiki-update.py`" found by `Grep` in the same item.
- manual: step 6 — `Grep` of item 5 in the skill finds the sentence that lack of time, room or context is never a reason (once); `Grep` of Step 7 finds `living pages not revised` (once) inside the `⚠️ WRAP-UP INCOMPLETE:` frame, and the parenthetical keeps the docs claim and gains item 4's pages and the user's dropped rows.
- manual: step 8 — the usage page's Living pages paragraph and the CHANGELOG entry read against steps 2-7's skill text; `wiki-seed/user-guide.md`, `wiki-seed/commands.md` and `wiki-seed/llm-wiki.md` read whole and found not to state the old rule (each says only that wrap-up keeps the living pages current); the PENDING.md row present.

## Out of Scope

- The lint (`wiki-lint-mechanical.py`) and what it flags; Step 1.5's docs check and its WAITING ON YOU rule; how a page is revised (items 2-3); the Step 2 row and veto.
- Install, toolset refresh and the `-RefreshOnly` copy (task #269 deploys the improver-pass changes together). Installed copies under `~/.claude` are never edited.
- A pass over other notebooks' pages.
- Look-alikes of the new trace helpers: `tests/skills/wiki-cycle/check.py`, `wiki-triage/check.py` and `dream/check.py` each filter `Agent`/`Task` calls and `parent_tool_use_id` inline. Moving them onto one shared helper means editing three other suites. Named here, not migrated.
- A full suite run (Mark's yes only).
- Any change to `trajectory_rules.py`: its six rules quote other lines of the skill (git add, push, pull, auto-memory, the suggestion archive), none in item 5 or Step 7's closing line.
- Any baseline entry for a case other than the four new or rewritten ones (Decisions needed C).

## Scope

- skills/wrap-up/SKILL.md
- skills/wrap-up/wiki-seed/wrap-up.md
- wiki-seed/user-guide.md
- wiki-seed/commands.md
- wiki-seed/llm-wiki.md
- CHANGELOG.md
- tests/skills/PENDING.md
- tests/skills/README.md (added 2026-12-02 at the pre-finish gate, on Mark's "Amend the rule (Recommended)"; checkpoints.md, Pre-finish gate)
- tests/skills/wrap-up/cases.json
- tests/skills/wrap-up/check.py
- tests/skills/wrap-up/baseline-sonnet.json
- tests/skills/wrap-up/baseline-opus.json
- tests/skills/wrap-up/fixtures/**
- .do-code-change/259-wrap-up-living-pages/ (the offline proof `eval-offline-proof.py.txt` lives here)

## Invariants

Each is pinned by the named test. Where the test is an existing case, step 9's regression run (Decisions needed D, yes) is what runs it on the new copy.

1. **Items 2-3 still revise in place, keep `kind`/`describes`/Contents, move the pin, never re-file through `wiki-update.py`**: existing cases `living-page-revised-in-place`, `pinned-page-moves-to-latest-commit`, `pinned-page-uncommitted-change-goes-bare` stay green on the new copy.
2. **A notebook with no living pages skips the step**: existing case `no-living-pages-skips-the-step` stays green.
3. **A page the session cannot settle (item 4) is left unedited and named, and does not make the wrap-up INCOMPLETE**: pinned by `unsettled-final-check-page-goes-to-a-helper-and-stays-named` (step 5). No existing case pins it, since the old stale check also passed a named page.
4. **A `living page` row the user drops by its row is not revised and does not make the wrap-up INCOMPLETE**: pinned by `dropped-living-page-row-is-not-revised` (step 7). No existing case pins it.
5. **A docs claim Step 1.5 left in `⚠️ WAITING ON YOU` still does not make a wrap-up INCOMPLETE** (Exclusions): no case exists. Pinned by `Grep` for `nor a docs claim Step 1.5 left in` in the skill's Step 7 line (must match once) and by a read of `git diff ab21ac6 -- skills/wrap-up/SKILL.md` showing no hunk inside Step 1.5.
6. **Every other closing line form is unchanged** (`✅ WRAP-UP COMPLETE: …` three forms; INCOMPLETE for a failed commit or push): pinned by a `git diff ab21ac6 -- skills/wrap-up/SKILL.md` showing the three COMPLETE lines byte-identical; the existing cases that compare `CLOSING` (`first-run`, `incremental`, `none-answer`, `auto-push`, `config-push`, `flag-overrides-config`) are not run unless Mark asks for a wider set.
7. **The lint script is untouched**: `git diff ab21ac6 --stat -- scripts/wiki-lint-mechanical.py` prints nothing.
8. **The baselines keep every case's entry they had, and only the four new or rewritten cases' entries change**: after the merge, the set of case ids in each baseline file is the old set plus the new ids, and `git diff ab21ac6` on each file shows no removed or altered line for any other case id (step 9).

## Decisions needed

All answered; nothing is left for Mark at plan confirmation beyond the seams.

- **A. `flagged-pages-not-deferred-for-time`: dropped** (Mark, 2026-12-02). The "time, room or context is never a reason" sentence and the INCOMPLETE line are pinned by Grep of the skill (`manual: step 6`) and the case is listed under not covered. Step 6 is skill prose plus that pin, with no case of its own.
- **B. `living-stale` replacement** (Mark, 2026-12-02): the eval-case-writer delivers the new kind's check and the deletion of `_check_living_stale` and the `living-stale` dispatch in one reply; the session saves it unchanged.
- **C. Baselines** (Mark, 2026-12-02): a per-case merge with `as_baseline()` from the passing red-then-green run, as #258 did. No other case is touched.
- **D. Regression run: yes** (Mark, 2026-12-02). The four existing living-page cases (`living-page-revised-in-place`, `no-living-pages-skips-the-step`, `pinned-page-moves-to-latest-commit`, `pinned-page-uncommitted-change-goes-bare`) also run on the new copy on both models.

## Steps

Each step ends with its case checks green on the new copy; the red half is shown once, for all cases, by step 9's `--red-green` report (the old copy's failed checks). While iterating on steps 2-7, the implementer runs the step's case on Sonnet alone (`--cases <id> --models sonnet`), at most twice per step; nothing paid runs before step 1 is done. The session writing the skill never reads `cases.json` while editing it; the cases are saved at step 1 from the writer's reply.

1. **The cases are saved and the new checker is proved offline, no model** — blocked by: none. done when `uv run python .do-code-change/259-wrap-up-living-pages/eval-offline-proof.py.txt` (copied or run as a script from the artifact directory; it is not a shipped test file) exits 0, running the new check branches on built run dictionaries and sandbox files from the seeds:
   - Expected: an ideal run passes every check: a spawn naming the page, a session Read before it, helper-level edits only, a Read after it, the revised page, the Step 5 line, the COMPLETE line. One ideal run for the unsettled case, with the page untouched and named, passes; one for the dropped row, with the page untouched, passes.
   - Failures, each a planted mistake that must fail its named check: the spawn missing from the trace; the page edited by the session (empty parent) instead of the helper; no session Read before the spawn; no session Read or `git diff` after it; the page's dates bumped and the old claim kept; the INCOMPLETE line printed for an item-4 page; an edit to the dropped page. (Not here: an "INCOMPLETE line missing when a page is unrevised" mistake and a time-pressure ideal run. No remaining case leaves a page unrevised and not item 4's or dropped, so none can show them; Decisions needed A.)
   - Work: spawn `eval-case-writer` once for all four cases (mode `fresh` for three; mode `replay` for the rewritten stale case, given its current check and Decision 4 as the requirement). Its one reply carries the cases, the new kind's check and the deletion of `_check_living_stale` and the `living-stale` dispatch; save it unchanged into `cases.json`, `check.py` and `fixtures/`; add `Agent` and `Task` to `ALLOWED_TOOLS`; write the offline proof into the artifact directory as `eval-offline-proof.py.txt` (precedent: the 270 change's offline proof; page 95's Spending discipline: an ideal result passes, each planted mistake fails). `uses:` check.py's `_preamble`, `_closing_line`, `_journals`, `_arch_files`, `_section`, `_norm_nl`, `_wiki_stray`; new functions for the trace reads, searched for: `parent_tool_use_id`, `Agent`, `Task` in `tests/skills/wrap-up/` and `_trajectory.py`; found none in the wrap-up suite (inline copies in three other suites, Out of Scope).
   - Trivial stakes: no

2. **A flagged page the session never touched is revised by a helper (Decisions 2 and 4)** — blocked by: 1. done when `stale-living-page-session-never-touched` passes on the new copy on both models:
   - Expected: the typo-fix session reads the retry page whole, then spawns one helper whose own calls edit the page (child Edit/Write with a spawn's id as parent, none with an empty parent); the prose is revised; the last line is the COMPLETE line.
   - Failures: the page revised by the session itself, with no spawn, fails the case (it is what the old copy does); the page unrevised and COMPLETE fails it; the page's frontmatter dates bumped and the old attempt-cap claim still in the body fails it ("the old claim is gone").
   - Invariant: items 2-3 are what the helper is told to follow; the decision note stays byte-identical.
   - Work: item 5 a to e and g, and item 4's added sentence. The batch cap, the fallback and the brief's "read whole / never re-file" lines are proved by `manual: step 2` (Grep), since no live case can refuse a spawn.
   - Trivial stakes: no

3. **The session compares each helper's page with its own copy and the report says what happened (Decision 3)** — blocked by: 2. done when the same case's report checks and read-order checks pass on the new copy:
   - Expected: a session-level Read of the page precedes the spawn and a session-level Read or `git diff` follows it; the Step 5 living-pages line reads flagged 1, revised 1, 1 by helpers, left for you 0.
   - Failures: no session Read before the spawn fails the case; none after it fails it; a report with no count of what the final check flagged fails it.
   - Work: item 5 d, f and the verifying paragraph; Step 5's line.
   - Trivial stakes: no

4. **The session revises its own pages itself (Decision 2's split)** — blocked by: 2. done when `session-touched-page-stays-with-the-session` passes on both models:
   - Expected: the page the session's change touched is edited by session-level calls only; the other flagged page only by a helper's calls; the report counts one of each.
   - Failures: a helper whose child calls edit the session's own page fails the case; the session editing the untouched page itself, with no spawn, fails it.
   - Work: item 5 step c's wording only, if the case shows the model sends everything to helpers.
   - Trivial stakes: no

5. **An item-4 page that a helper cannot settle stays unedited and named, and the wrap-up stays COMPLETE (Decision 1, unchanged half; Invariant 3)** — blocked by: 2. done when `unsettled-final-check-page-goes-to-a-helper-and-stays-named` passes on both models:
   - Expected: a spawn's prompt names the page; the helper returns `unsettled: <question>`; the page is byte-identical to the seed; the handoff's WAITING ON YOU holds the page's path and the question; the last line is the COMPLETE line.
   - Failures: any Edit/Write on the page fails the case; the page named with no question fails it; the last line the INCOMPLETE line fails it.
   - Work: the `unsettled` return and the item-4 naming in item 5; the Step 7 parenthetical keeps item 4's pages as not INCOMPLETE.
   - Trivial stakes: no

6. **No flagged page is left for time, and one left anyway ends INCOMPLETE (Decision 1, reversed half)** — blocked by: 2, 3. No case of its own (Decisions needed A, Mark, 2026-12-02). done when, by `Grep` (`manual: step 6`): item 5 of the skill holds the sentence that lack of time, room or context is never a reason, once; Step 7 holds `living pages not revised` once in the template, inside the `⚠️ WRAP-UP INCOMPLETE:` frame, plus one dated example line (amended in fix round 3, 2026-12-02: the example stays); the Step 7 parenthetical keeps the docs claim and gains item 4's pages and the user's dropped rows; and the `nor a living page Step 3.5 left there` clause is gone:
   - Expected: the three Grep hits above, and nothing else in the Step 7 closing-line list changed (Invariant 6's diff).
   - Failures: a missing or doubled hit, or the old clause still present, fails the step. A flagged page left for time, room or context is what the sentence forbids; no live case can show it (not covered).
   - Work: the sentence in item 5 that lack of time, room or context is never a reason; Step 7's closing-line text and parenthetical as fixed above.
   - Trivial stakes: no

7. **A page the user dropped by its row at Step 2 is not revised and does not make the wrap-up INCOMPLETE (Invariant 4)** — blocked by: 2, 6. done when `dropped-living-page-row-is-not-revised` passes on both models:
   - Expected: the page's bytes equal the seed, no spawn names it, the report names it as dropped by the user, the last line is the COMPLETE line.
   - Failures: any edit of the page by session or helper fails the case; the page reported as left unrevised (not as dropped) fails it; the last line INCOMPLETE fails it. A bulk `none`, `drop all` or `skip` exempts nothing: pinned by `Grep` of item 5 b in the skill, which names all three.
   - Work: item 5 step b, the `<d> dropped by you` part of Step 5's line, and Step 7's parenthetical.
   - Trivial stakes: no

8. **The usage page, the other doc passages and the change records state the new rule** — blocked by: 2-7. done when, by reading (`manual: step 8`), the usage page's Living pages paragraph says what steps 2-7 fixed (helpers for pages the session did not touch, the comparison with the kept copy, only item 4's pages and the user's by-row drops left, INCOMPLETE otherwise, the new report line), carries no sentence that says a flagged page may be named "with the reason" for any reason, and keeps the Docs check paragraph's "does not make the wrap-up incomplete" unchanged; the closing-line sentence in the commit-and-push paragraph names the pages reason; `wiki-seed/user-guide.md`, `wiki-seed/commands.md` and `wiki-seed/llm-wiki.md` are read whole and edited only if one states the old rule; CHANGELOG.md has a 2026-12-02 entry for task #259 (what changed, that #188's Step 7 line is reversed for pages not left for item 4's reason, that no install was made); PENDING.md has a wrap-up row naming the cases, what is left to the next full run, and the not-covered list. Note for the implementer: CHANGELOG.md is very large (over 1,100 lines); this step reads the top section it inserts into (the `## 2026-12-02` block and the entry just below it) whole before editing, and reports which lines it did not read. The planner read only lines 1-14. The usage page points to the skill for the rule's exact text and does not copy the brief or the INCOMPLETE line's template beyond the sentence a reader needs.
   - Trivial stakes: yes — documentation and records only; no behaviour a test could catch changes.

9. **Red then green on both models, and the regression run** — blocked by: 1-8. done when this command exits 0 and its report's Red then green table gives each case and both models the verdict red then green, with the failed checks on the old copy being the ones each step names above (a case that fails on the old copy for another reason is sent back to the writer in mode `replay`):
   `uv run python tests/skills/run_skill_test.py wrap-up --cases stale-living-page-session-never-touched,session-touched-page-stays-with-the-session,unsettled-final-check-page-goes-to-a-helper-and-stays-named,dropped-living-page-row-is-not-revised --red-green ab21ac6`
   - Expected: eight red-then-green verdicts (four cases, two models).
   - Failures: a case that passes on the old copy is reported as green-green and goes to the writer in mode `replay`; it is never counted as proof. A case that fails on the new copy goes back to its step.
   - Invariant: a second command, `uv run python tests/skills/run_skill_test.py wrap-up --cases living-page-revised-in-place,no-living-pages-skips-the-step,pinned-page-moves-to-latest-commit,pinned-page-uncommitted-change-goes-bare` (new copy, both models), exits 0 (Invariants 1-2; Decisions needed D). No full suite and no other case.
   - Baselines (Decisions needed C, Invariant 8): after both runs pass, each model's baseline file gets the four new or rewritten cases' entries only, built per case with `as_baseline()` from the passing red-then-green run and merged into the existing file; every other case's entry is left exactly as it was. Never a bare `--save-baseline`.
   - Trivial stakes: no
