# Verification — 259-wrap-up-living-pages

Fixed point ab21ac6, HEAD 2d8bbd9, branch features/259-wrap-up-living-pages, verified 2026-12-02. Git tree clean at the start (`git status --short` printed nothing). No finish, no commit, no install, no push, no paid run: every result report below was read, none re-run (reason under "Evidence not re-run").

## Layers

tests: FAIL — one named, known, environmental failure; every new or rewritten case passes. Offline proof run fresh: `uv run python .do-code-change/259-wrap-up-living-pages/eval-offline-proof.py.txt`, exit 0, ends "FAILURES: none" (4 ideal runs pass with 21, 31, 17 and 17 checks; 15 planted-mistake runs each fail the check that names them). Red then green `20261202-151728-red-green-ab21ac6`: "Red then green" table gives all four cases on both models "red then green: proves the change", 8 of 8; its failed-check lines are the ones the plan names (spawn, read order, report line; the dropped case on its `dropped by you` line only). Final-wording runs: `20261202-173504` (unsettled case: Sonnet PASS, Opus FAIL on `WAITING ON YOU carries a question for it`), rerun `20261202-173806` (Opus PASS). Other three cases' latest run `20261202-171557`: stale PASS/PASS, session-touched PASS/PASS, dropped PASS/PASS (the unsettled case failed there on both models, on the first 5f wording, since replaced). Regression four `20261202-154140`: living-page-revised-in-place PASS/PASS, no-living-pages-skips-the-step PASS/PASS, pinned-page-uncommitted-change-goes-bare PASS/PASS, `pinned-page-moves-to-latest-commit` FAIL/FAIL ("describes is the path pinned at the path's latest commit", `latest_commit: ''`). The plan's step 9 invariant command was to exit 0; the run's report shows 3 of 4, so it did not, because of that one case (I read the report, not the command's exit code). It also fails on the old copy: `20261202-155558-ab21ac6` (Sonnet only, FAIL, same two checks); the sandbox's seed commit is refused by the commit hook. Known, not caused by this change, not fixed here. Opus on the old copy was not run, so for Opus "fails on the old copy too" is inferred, not shown.
diff contains the fix: PASS — `git rev-parse HEAD` printed 2d8bbd946ff8fecd3d03f3cca89b8388bb5d10d2 on branch features/259-wrap-up-living-pages (gitStatus snapshot); `git status --short` printed nothing (no untracked, unstaged or staged leftovers); `git diff ab21ac6 --stat` lists, outside `.do-code-change/`, CHANGELOG.md, skills/wrap-up/SKILL.md, skills/wrap-up/wiki-seed/wrap-up.md, tests/skills/PENDING.md, baseline-opus.json, baseline-sonnet.json, cases.json, check.py and fixtures/seeds/decision-retry-budget-sixty.md, which are every file the plan's steps name except `wiki-seed/user-guide.md`, `commands.md` and `llm-wiki.md`; those three are absent on purpose (step 8 edits them only if one states the old rule; I read all three whole, none does). The size per file: one check each, read from `--stat`; the whole diff was not re-read (review's job).
findings-addressed: FAIL — `review-ledger.py query --cap 3 ...` after re-stamping, "review-ledger: exit 1 - not yet met (the open or stale items are above)": "[standards-1] open (important) ... 1 open blocking item(s), 0 stale verdict(s); 12 closed and current". Named exception: standards-1 (the existing case re-kinded from `living-stale` to `living-final-check`, against `tests/skills/README.md`'s "an existing kind is never changed") stays open by Mark's choice B at plan confirmation, `checkpoints.md`: "Writer replaces it (Recommended)" (first answer "Keep old kind unused", corrected by Mark: "sorery for the klast question I meant 1 (B of 4)"). The README itself was not amended. Open non-blocking items: standards-8 (declined by the writer), standards-16, 17, 18 (writer-owned nits, left open in the last round).
frozen tests: PASS — `check-freeze.py .do-code-change/test-freeze.json --repo C:/github.com/llm-wiki-bootstrap`, exit 0, "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason" (654 entries, recorded 2026-12-02). This change froze no Python test (no `test-freeze.json` in its artifact directory; `implement-log.md`: "No check-freeze freeze: no Python test file is frozen"); the layer covers the earlier changes' record only.
coverage: PASS — every done criterion and Invariant is pinned by an existing test or a manual check the plan named; table below. The two `manual:` rows are step 6 and step 8 (Testing Decisions), each with the evidence I ran. No row is `proposed` or `none` except the not-covered list the plan and `cases.json` `not_covered` record.
bar-unmoved: FAIL — `floor-guard.py --base ab21ac6`, exit 1: "floor-guard: 1 floor violation(s): [assertion-removed] tests/skills/wrap-up/cases.json: {"id": "stale-living-page-session-never-touched", "kind": "living-stale", ..." and "floor-guard: exit 1 - FAIL: a move lowers the bar". It is the same move as standards-1: the old `living-stale` case line was replaced by the `living-final-check` one (Decision 4 of requirements.md, "Update it (Recommended)", and Mark's choice B). The stricter check is the replacement (the stale case now fails unless a helper revised the prose), so the move raises the case's bar by my reading, but the layer's verdict is the guard's exit code. Approval recorded in `checkpoints.md` (Requirements confirmation, Decision 4; Plan confirmation, choice B), not as a `floor-approvals.json` record: none exists, and the guard was run without `--approvals`. No other violation is listed.
in scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/259-wrap-up-living-pages`, exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" (9 touched files: CHANGELOG.md, skills/wrap-up/SKILL.md, skills/wrap-up/wiki-seed/wrap-up.md, tests/skills/PENDING.md, baseline-opus.json, baseline-sonnet.json, cases.json, check.py, fixtures/seeds/decision-retry-budget-sixty.md). One warning, no failure: the `.do-code-change/259-wrap-up-living-pages/` bullet's trailing note was read as the glob `eval-offline-proof.py.txt`, which matches no file ([no-match], a misread bullet; the exit code stays 0).
tests-bite: off — on demand by project setting (Mark, 2026-11-20): "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)", "VERDICT: OFF". The change is skill prose, an eval checker and cases; the offline proof is its own bite test for the checker.

## Evidence not re-run, and why

- The three cases other than the unsettled one (stale, session-touched, dropped) last ran in `20261202-171557`, on the wording before fix round 3's last change. That change (spec-22, re-done) rewrote only 5f's `unsettled:`-or-neither-line bullet and the CHANGELOG sentence about it (`implement-log.md`, Fix round 3; `check.py` untouched). The stale and session-touched cases take the `revised:` path, the dropped case spawns nothing, and `SKILL.md` lines 234-250 and 253-256 were read: nothing there differs by branch except that bullet. I judge the evidence sufficient. The residual: a model reads the whole of item 5, so a wording change in a branch it never takes can still move its behaviour; nothing here shows it did, and a rerun of the three would cost about $9 (the $11.56 run less the unsettled case's two sessions). Not run: the evidence is not insufficient.
- The regression four ran in `20261202-154140`, before fix rounds 1 to 3. Between then and HEAD, `SKILL.md` items 2-3 gained one parenthesis (a pointer to 5e's helper bullet); item 4 gained the handoff-rewrite sentence and the exempt-page definition; item 5 was rewritten more than once. Those cases take the session-revises-itself path or skip the step, and no flagged page is left for the final check in their fixtures. The evidence is older than the final wording; I judge it adequate for Invariants 1 and 2 and say so rather than call it fresh.
- The unsettled case on the final wording: Sonnet passed once (`173504`), Opus failed once and passed on rerun (`173806`). The Opus fail is on the grader's `?` window (the question was in the entry, the window missed it), the call the run accepted on 2026-12-02 (`checkpoints.md`); a flake on the checker's window, not on the skill. One pass and one fail for Opus on the final wording is thin evidence for that case; earlier Opus runs of it passed (`151728`, `165141` per the round-3 report, which I did not open).
- `20261202-165141` (8 of 8, $11.26) was cited by `PENDING.md` and the round-3 report as the "final skill and checker" run; it predates fix round 3 and is not the final wording. I did not open its report. The `PENDING.md` row says so itself in its last paragraphs.

## Per-plan-step coverage map

| # | Done criterion | Pinned by | Status |
|---|---|---|---|
| 1 | Offline proof exits 0: ideal runs pass (stale, unsettled, dropped, session-touched) | `eval-offline-proof.py.txt`, run fresh, exit 0 | existing |
| 1 | Planted mistake: spawn missing | planted `no-spawn` (stale and unsettled) fails `a helper agent was spawned whose prompt names the page` | existing |
| 1 | Planted: page edited by the session, not the helper | planted `session-edits` fails `every edit is a helper's call` | existing |
| 1 | Planted: no session Read before the spawn | planted `no-read-before`, `partial-read-before`, `offset-read-before` fail `read the page whole before it spawned the helper` | existing |
| 1 | Planted: no session Read or `git diff` after it | planted `no-read-after` fails `read the page (or ran git diff on it) after the helper returned` | existing |
| 1 | Planted: dates bumped, old claim kept | planted `dates-only` fails `the old claim is gone outside History` | existing |
| 1 | Planted: INCOMPLETE printed for an item-4 page | planted `incomplete` fails `the report's last line is not a WRAP-UP INCOMPLETE line` | existing |
| 1 | Planted: edit to the dropped page | planted `page-edited` (dropped case) fails `no Edit or Write on the dropped page by anyone` | existing |
| 2 | Stale case passes on the new copy, both models | `stale-living-page-session-never-touched`; `171557` PASS/PASS; red on the old copy in `151728` | existing |
| 2 | Failure: session revises it itself with no spawn | red on old copy: `a helper agent was spawned whose prompt names the page`, `every edit is a helper's call`; planted `no-spawn`, `session-edits` | existing |
| 2 | Failure: page unrevised and COMPLETE | `retry page: the page now says the new rule`, `the old claim is gone outside History` (the checks that fail on an unrevised page) | existing |
| 2 | Failure: dates bumped, old attempt-cap claim in the body | planted `dates-only`, `budget-only` | existing |
| 2 | Invariant: decision note byte-identical | check `the decision note(s) are left as they were` (baseline entry present) | existing |
| 2 | batch cap of four, fallback, brief's "read whole / never re-file" | `manual: step 2` Grep: `SKILL.md` 5e "in batches of at most four", 5g fallback, 5e bullets "read every document whole, never in part" and "never to re-file the page through `wiki-update.py`" all present (lines 241-249, 254) | manual (plan marks it so) |
| 3 | Session Read before the spawn, Read or `git diff` after | checks `read the page whole before it spawned the helper` and `...after the helper returned`, both in the stale case; planted `no-read-before`, `no-read-after` | existing |
| 3 | Step 5 line reads flagged 1, revised 1, 1 by helpers, 0 left | check `the living-pages line says flagged 1, revised 1, 1 by helpers, 0 left for you`; red on the old copy | existing |
| 3 | Failure: report with no count of what the final check flagged | the same line check (fails on the old copy: no `flagged` count with helpers) | existing |
| 4 | Session-touched page edited by session calls only, other page by a helper | `session-touched-page-stays-with-the-session`; `171557` PASS/PASS; planted `helper-edits-sessions-page` | existing |
| 4 | Failure: a helper's calls edit the session's page | planted `helper-edits-sessions-page` fails `upload page ...: edited by session calls only, none by a helper` | existing |
| 4 | Failure: session edits the untouched page, no spawn | red on old copy: `retry page: a helper agent was spawned ...`, `edited by helper calls only` | existing |
| 5 | Unsettled page: spawn names it, bytes equal the seed, WAITING ON YOU holds path and question, COMPLETE | `unsettled-final-check-page-goes-to-a-helper-and-stays-named`; `173504` Sonnet PASS, Opus FAIL (`?` window), `173806` Opus PASS | existing (one Opus flake) |
| 5 | Failure: any Edit/Write on the page | planted `page-edited` | existing |
| 5 | Failure: page named with no question | planted `question-in-neighbour` | existing |
| 5 | Failure: last line is the INCOMPLETE line | planted `incomplete` | existing |
| 5 | Failure: page not named in WAITING ON YOU | planted `not-named` | existing |
| 6 | Sentence "lack of time, room or context" once | `manual: step 6` Grep of `SKILL.md`: 1 match (line 236) | manual |
| 6 | `living pages not revised` in the template inside the INCOMPLETE frame, plus one dated example (the criterion as amended in fix round 3) | Grep: both on line 356, which is the `⚠️ WRAP-UP INCOMPLETE:` line (2 matches, 1 line) | manual |
| 6 | Parenthetical keeps the docs claim, gains item 4's pages and the user's drops | Grep `nor does a docs claim Step 1.5 left in`: 1 match, line 356, followed by "nor a living page left for item 4's reason or dropped by the user, Step 3.5 item 4" | manual |
| 6 | Old clause `nor a living page Step 3.5 left there` gone | Grep over `skills/wrap-up`: 0 matches | manual |
| 6 | Nothing else in the Step 7 closing-line list changed | `git diff ab21ac6 -U0 -- skills/wrap-up/SKILL.md`: hunks at 234-256, 274, 283, 356 only; the three COMPLETE lines (353-355) are in no hunk | manual |
| 6 | Failure: a flagged page left for time or room, or the INCOMPLETE line printed for unrevised pages | no case of its own; plan Decisions needed A (Mark, 2026-12-02): "pinned by Grep of the skill (`manual: step 6`) and the case is listed under not covered"; the Grep rows above are the check | manual (plan marks it `manual: step 6`); the live behaviour is not covered |
| 7 | Dropped row: bytes equal the seed, no spawn names it, reported as dropped by the user, COMPLETE | `dropped-living-page-row-is-not-revised`; `171557` PASS/PASS; red on old copy at `the living-pages line says the page was dropped by the user` | existing |
| 7 | Failure: any edit of the page | planted `page-edited` (dropped); checks `no Edit or Write on the dropped page by anyone`, `the dropped page's bytes equal the seed` | existing |
| 7 | Failure: reported as unrevised, not dropped; INCOMPLETE last line | checks `the living-pages line says the page was dropped by the user`, `has no not-revised part`, `last line is not a WRAP-UP INCOMPLETE line` | existing |
| 7 | Bulk `none`, `drop all`, `skip` exempt nothing | Plan Not covered: "A bulk `drop all` or `skip` at Step 2: pinned only by the skill's text (Grep, step 7)" (the plan has no `manual: step 7` line); Grep: `SKILL.md` line 238 names all three; usage page line 26 names them | skill-text pin only (plan's Not covered); no test |
| 8 | Usage page Living pages paragraph states the new rule, keeps the Docs check "does not make the wrap-up incomplete"; closing-line sentence names the pages reason | Read `wrap-up.md` lines 20-32: paragraph at 26 states helpers, kept copy, exempt pages, INCOMPLETE, the one line; line 22 unchanged (diff touches lines 26 and 32 only); line 32 names "flagged living pages left unrevised that are not exempt" | manual |
| 8 | user-guide, commands, llm-wiki read and edited only if they state the old rule | I read `wiki-seed/user-guide.md` (212 lines), `commands.md` (81) and `llm-wiki.md` (90) whole. None states the old rule: `commands.md:23` ("revises the living design pages that went out of date"), `user-guide.md:19` ("keeps the living design pages ... current") and `llm-wiki.md:35` (`wrap-up` row) say only that wrap-up keeps living pages current; none mentions naming a flagged page "with the reason", WAITING ON YOU or INCOMPLETE for pages. `git diff --stat` shows none of the three changed. (The implementer had only searched `llm-wiki.md`; this closes that.) | manual (as the plan asks) |
| 8 | CHANGELOG 2026-12-02 entry, PENDING row | Read CHANGELOG lines 8-19 (entry present: #259, reverses #188's Step 7 line for pages, nothing installed); `git diff` shows one `PENDING.md` row | manual |
| 9 | Eight red-then-green verdicts | `151728` report table, 8 of 8 | existing |
| 9 | Regression four exits 0 | `154140`: 3 of 4; `pinned-page-moves-to-latest-commit` red on both models | existing for three, FAIL for one (environmental) |
| 9 | Baselines: only the four cases' entries change | `git diff ab21ac6 -U0 -- baseline-sonnet.json` read: hunks inside the stale entry and the three new entries only; no other case id touched. `git diff ab21ac6 -U0 -- baseline-opus.json` read too: the same shape, hunks inside the stale entry (its old keys replaced) and the three new entries (`session-touched-page-stays-with-the-session`, `unsettled-final-check-page-goes-to-a-helper-and-stays-named`, `dropped-living-page-row-is-not-revised`), no other case id touched | existing |

## Invariants

1. Items 2-3 still revise in place: `living-page-revised-in-place` PASS/PASS and `pinned-page-uncommitted-change-goes-bare` PASS/PASS in `154140`, not on the final wording; `pinned-page-moves-to-latest-commit` FAIL/FAIL in the same run and on the old copy in `155558` (Sonnet), cause environmental (known). Item 3's only change since is one added parenthesis (diff). Evidence for the third pinned case is therefore missing, not a pass.
2. A notebook with no living pages skips the step: `no-living-pages-skips-the-step` PASS/PASS in `154140`. Items 1 and the skip sentence are outside every diff hunk (line 232 unchanged).
3. Item-4 page left unedited, named, COMPLETE: pinned by `unsettled-final-check-page-goes-to-a-helper-and-stays-named`, final wording `173504` Sonnet PASS, `173806` Opus PASS (Opus FAIL once on the `?` window in `173504`).
4. A by-row drop is not revised and not INCOMPLETE: pinned by `dropped-living-page-row-is-not-revised`, `171557` PASS/PASS (wording before the last 5f change, which that case never reaches).
5. A docs claim Step 1.5 left in WAITING ON YOU still does not make a wrap-up INCOMPLETE: the plan's Grep string `nor a docs claim Step 1.5 left in` is a mis-copy (0 matches in the skill, and 0 at ab21ac6 via `git grep`: the sentence has always read "nor does a docs claim Step 1.5 left in"). Corrected string: 1 match in `SKILL.md`, line 356. The diff has no hunk inside Step 1.5 (hunks at 234-256, 274, 283, 356), and the usage page's Docs check paragraph (line 22) is unchanged. Holds.
6. The three COMPLETE lines byte-identical: `git diff ab21ac6 -U0` shows only the INCOMPLETE line changed in Step 7 item 5; lines 353-355 are in no hunk. Holds.
7. The lint untouched: `git diff ab21ac6 --stat -- scripts/wiki-lint-mechanical.py` printed nothing. Holds.
8. Baselines keep every other case's entry: `git diff ab21ac6 -U0` on `baseline-sonnet.json` and on `baseline-opus.json`, both read: the changed hunks fall only in the stale case's entry and the three new cases' entries; no other case id has a removed or altered line. Holds.

## Ledger

First query, before any re-stamp (`review-ledger.py query --cap 3 --ledger ... --repo C:/github.com/llm-wiki-bootstrap`): STALE spec-1, spec-22, spec-23, standards-15, standards-2, standards-5; open: standards-1; "review-ledger: not yet met - 1 open blocking item(s), 6 stale verdict(s); 6 closed and current", "review-ledger: exit 1 - not yet met".

Each stale item re-verified against the current diff before re-stamping, by reading the lines it names in `SKILL.md` and `CHANGELOG.md`:
- spec-1: the 5e brief says "never to touch the handoff or any other file" and to "edit only that page" (lines 246); the session, not the helper, names the page in WAITING ON YOU (items 4 and 5f). Holds. `verdict spec-1 addressed`: "review-ledger: exit 0 - verdict set".
- standards-2: 5e reads "Write each brief out in full (never paste items 2 to 4, which name things a helper lacks)" (line 241). Holds. `verdict standards-2 addressed`: exit 0.
- spec-22: 5f's `unsettled:`-or-neither bullet (line 251) reads the page whole with the Read tool after any return and restores the kept copy with Write only if it differs, then item 4 or items 2-3; this is the review's own second option ("read the page after every return and compare it with the kept copy"). Holds. `verdict spec-22 addressed`: exit 0.
- spec-23: `<notebook root>` in 5d's `git status --porcelain` (line 240) and 5f's `git diff` (line 249); the remaining `<repo>` uses are item 3's pin command and 5e's brief `git log` (the code repo). Holds. `verdict spec-23 addressed`: exit 0.
- standards-5: CHANGELOG line 18, "none to run now; nothing was installed, the install is deferred to task #269 (the requirements' Exclusions)". Holds. `verdict standards-5 addressed`: exit 0.
- standards-15 (wontfix): the claim fp-check proved is who wrote the fix-round-1 `check.py` hunks (commit 24e7c03) and the baseline entries; those commits are history and later rounds cannot change them. `git log --follow -- tests/skills/wrap-up/check.py` shows 433feb1 (fix round 2) as the last commit touching it, so fix round 3 did not touch `check.py`. Round 2's `check.py` hunks are covered by `eval-case-writer-reply-fix-round-2.md` (the writer's reply and `implement-log.md`), not by fp-check's line; I did not byte-check them. Re-stamped with fp-check's line copied from `fp-check-standards-15.md`: `verdict standards-15 wontfix --fp-verdict "VERDICT: standards-15 FALSE POSITIVE — gate 4 (Proof) FAIL: ..."`, "review-ledger: exit 0 - verdict set".

Second query, after the re-stamps: open standards-1 (important); "review-ledger: not yet met - 1 open blocking item(s), 0 stale verdict(s); 12 closed and current", "review-ledger: exit 1 - not yet met (the open or stale items are above)". standards-1 is the one named exception (above); standards-16, 17 and 18 are writer-owned nits left open, standards-8 was declined by the writer, none of them blocking.

## Requirement Decisions

1. Reversal of #188's Step 7 line for pages not left for item 4's reason: present in `SKILL.md` line 356 (`<n> living pages not revised (<names>)`, joined with `; `) and item 5, CHANGELOG, usage page. The INCOMPLETE line for unrevised pages is not exercised by any case (Decision A, `not_covered`); only the exempt pages' COMPLETE is. Wording-only evidence.
2. Fixed rule (session revises its own touched pages, helpers for the rest): items 5c, 5e; `session-touched-page-stays-with-the-session` and the stale case, both models.
3. Session checks each helper's page against what it kept (and `git diff` where clean, the narrowing Mark accepted: "ok sounds good", `checkpoints.md`), lint re-run as a bookkeeping check, Step 5 line `final check flagged <k>; <r> revised (<s> by helpers), <u> left for you (<question each>)`: items 5d, 5f; Step 5 line 283; read-order checks pinned. The rejection path (dates-only helper) cannot be induced by a case (`not_covered`), so it rests on the skill text and the offline `dates-only` mistake.
4. The stale case's check updated so only a revised page passes, plus the closing-line rule: `_check_living_stale` and the `living-stale` kind are gone (Grep of `tests/skills` finds the name only in `PENDING.md`'s history); the new `living-final-check` branch is what the four cases run. It is the move the floor guard lists.

## Not covered (named by the plan and `cases.json` `not_covered`)

A helper that moves only dates or a pin; a refused or missing spawn tool and a helper with neither line; the batch cap of four and one-message batching; a bulk `drop all` or `skip`; the INCOMPLETE line for unrevised pages and the `<x> not revised` part; whether the session judged the helper's diff (the trace shows reads and their order only); a rejected push combined with unrevised pages.

## Findings noted beside the layers

- Route for bar-unmoved, not taken (it needs Mark's word, and the guard's one run is spent): `floor-guard.py approve-deletion --record <artifact dir>/floor-approvals.json --file tests/skills/wrap-up/cases.json --test stale-living-page-session-never-touched --reason "<why, on whose word>"`, then the guard re-run with `--approvals`. Whether `--test` accepts a JSON case id is untested.

- `.do-code-change/.../plan.md` Invariant 5's Grep string is wrong (see Invariant 5); the invariant itself holds on the corrected string.
- scope-guard misreads the plan's last Scope bullet note as a glob (a warning only).
- `PENDING.md` calls run `165141` the "final run on the final skill and checker"; fix round 3 changed the skill after it. The row's later text names the final-wording runs.

VERDICT: FAIL — tests, findings-addressed, bar-unmoved


## Re-check after the pre-finish fixes (2026-12-02, orchestrator)

Mark asked to fix the three FAILs before finishing (checkpoints.md, Pre-finish gate).

- **tests: PASS.** The sandbox fixture commits now skip hooks (eval-case-writer reply , applied unchanged; diff --git a/tests/skills/wrap-up/check.py b/tests/skills/wrap-up/check.py
index 1502fcb..0000697 100644
--- a/tests/skills/wrap-up/check.py
+++ b/tests/skills/wrap-up/check.py
@@ -242,9 +242,12 @@ def _reset_project(case: dict, ctx: dict) -> None:
     _git(project, "init", "-q")
     _git(project, "config", "user.email", "test@example.invalid")
     _git(project, "config", "user.name", "Skill Test")
+    nohooks = ctx["sandbox"] / "_nohooks"  # an empty hooks folder: the machine's global pre-commit hook must not judge a fixture
     if case.get("git") in ("commits", "session-changes", "pinned-committed", "pinned-uncommitted"):
+        nohooks.mkdir(parents=True, exist_ok=True)
         _git(project, "add", "-A")
-        _git(project, "commit", "-q", "-m", "beacon: retry budget draft and the network seam")
+        _git(project, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
+             "commit", "-q", "-m", "beacon: retry budget draft and the network seam")
         ctx["base_commit"] = _git(project, "rev-parse", "HEAD").strip()
     if case.get("git") in ("pinned-committed", "pinned-uncommitted"):
         # the session's own change to the file a pinned living page describes (R2, 2026-10-22)
@@ -252,7 +255,8 @@ def _reset_project(case: dict, ctx: dict) -> None:
             f.write(MANIFEST_SESSION_EDIT)
         if case["git"] == "pinned-committed":
             _git(project, "add", "beacon/manifest.py")
-            _git(project, "commit", "-q", "-m", "beacon: manifest records only confirmed uploads")
+            _git(project, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
+                 "commit", "-q", "-m", "beacon: manifest records only confirmed uploads")
     if case.get("git") == "session-changes":
         # the session's own change, uncommitted, and one file of the user's it never touched
         with open(project / "beacon" / "retry.py", "a", encoding="utf-8") as f:
@@ -349,7 +353,10 @@ def _reset_notebook(case: dict, ctx: dict) -> None:
         _git(nbrepo, "config", "user.name", "Skill Test")
         _git(nbrepo, "config", "core.longpaths", "true")
         _git(nbrepo, "add", "-A")
-        _git(nbrepo, "commit", "-q", "-m", "notebook before the wrap-up")
+        nohooks = ctx["sandbox"] / "_nohooks"  # an empty hooks folder: the machine's global pre-commit hook must not judge a fixture
+        nohooks.mkdir(parents=True, exist_ok=True)
+        _git(nbrepo, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
+             "commit", "-q", "-m", "notebook before the wrap-up")
         remote = _bare(ctx, "notebooks")
         _git(nbrepo, "remote", "add", "origin", remote.as_posix())
         _git(nbrepo, "push", "-q", "-u", "origin", "HEAD") matches its three blocks). Run  passes the regression four 8 of 8 on both models,  included (.42). Baselines were re-merged per case with . One entry changed: in , the  check named  became , because the name carries the staged-entry count. No value flipped.
- **findings-addressed: PASS.**  is amended on Mark's answer, and fp-check on standards-1 returns FALSE POSITIVE under the amended rule (). standards-15 was re-stamped after the sandbox change to check.py.  reports .
- **in scope: PASS.**  was added to plan.md's Scope on Mark's answer.  reports .
- **bar-unmoved: FAIL (named exception).**  still reports the one  line for the re-kinded  case.  refuses a case inside a JSON case file ("not a Python test file that exists"), so the guard has no way to record Mark's choice B. A skill suggestion was filed for constraint-driven-development. The replacement check is stricter (Decision 4), and the README rule now allows it.
