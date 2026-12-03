# 2026-12-02 259-wrap-up-living-pages — wrap-up revises every flagged living page itself, with helpers for pages the session did not touch, and a page left unrevised ends the wrap-up INCOMPLETE

## TL;DR
Task #259 changes `/wrap-up` Step 3.5 item 5 (the final living-page check) so that every page the lint flags is revised, never named in WAITING ON YOU for lack of time: the session revises the pages its own change touched, one fresh helper agent per other flagged page (batches of at most four) revises its page in place or returns `unsettled: <question>`, and the session compares each helper's page with the copy it kept before accepting it. Only item 4's pages (behaviour unclear, notes disagree) and a page the user dropped by its row stay unrevised without making the wrap-up INCOMPLETE; any other unrevised page makes the closing line `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️`, which reverses #188's Step 7 line. It came from investment-agent's 2026-11-27 wrap-up, which left five lint-flagged pages for "no time left" and printed COMPLETE. Verify passed on every layer except bar-unmoved (floor-guard cannot record Mark's choice to replace the `living-stale` case kind inside a JSON case file, a named FAIL Mark accepted), with tests-bite off by the project's setting. It ended as a pull request to main, left open for Mark's merge; nothing is installed (task #269).

## What changed
- 1. The cases are saved and the new checker is proved offline, no model
- 2. A flagged page the session never touched is revised by a helper (Decisions 2 and 4)
- 3. The session compares each helper's page with its own copy and the report says what happened (Decision 3)
- 4. The session revises its own pages itself (Decision 2's split)
- 5. An item-4 page that a helper cannot settle stays unedited and named, and the wrap-up stays COMPLETE (Decision 1, unchanged half; Invariant 3)
- 6. No flagged page is left for time, and one left anyway ends INCOMPLETE (Decision 1, reversed half)
- 7. A page the user dropped by its row at Step 2 is not revised and does not make the wrap-up INCOMPLETE (Invariant 4)
- 8. The usage page, the other doc passages and the change records state the new rule
- 9. Red then green on both models, and the regression run

Added at the pre-finish gate (Mark, 2026-12-02): the sandbox fixture commits of the wrap-up suite skip the commit hook; `tests/skills/README.md`'s "an existing kind is never changed" now allows a replacement the requester chooses at plan confirmation.

New tags: `wrap-up` (skills): the /wrap-up skill, its eval suite and its closing line.

## Why: decisions and exclusions
Decisions (requirements.md `## Decisions`, verbatim; all four accepted as recommended by Mark on 2026-12-02, `checkpoints.md`, Requirements confirmation):

1. **Reversal of #188's Step 7 line, for pages not left for item 4's reason.** (matters most)
   #188 recorded: "a living page left in WAITING ON YOU does not make the wrap-up INCOMPLETE". Recommendation: that holds only for item 4's pages (unclear behaviour, notes disagree) and pages the user dropped. Any other flagged page left unrevised makes the closing line `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️`. P2 and card #259 propose this; Mark's quoted acceptance does not mention the closing line, and it reverses a recorded decision, so it is asked.
   Alternative: keep #188's line as it is and only reword item 5 (a time-deferred page then still ends COMPLETE, which is what Mark asked about).

2. **When helpers revise pages.** (matters most)
   Mark's rule says "helpers if short on room", but a session cannot see how full its context is (memory, 2026-10-05). Recommendation: a fixed rule, not a guess. The session revises the pages its own change touched itself, since it has that context. Each page the final check flags that the session did not touch goes to one fresh helper agent, in parallel. The helper is briefed with the page path, what the lint named (the note or the code change) and items 2-4. It edits the page in place, or returns "unsettled: <question>" without editing.
   Alternative: the session revises every page itself and uses helpers only when it judges itself short on room (the judgment it cannot make reliably, and the one that failed on 2026-11-27).

3. **How a helper's revision is checked.**
   A lint re-run would clear a page whose frontmatter dates were bumped and whose prose was never touched (Facts, Staleness). Recommendation: the session reads each helper's diff of its page (`git diff` on the page) against what the lint named for it. It accepts the page when the diff changes the passages that note or code change makes untrue, and otherwise counts the page as not revised. The lint then runs once more, as a check on the bookkeeping only. The Step 5 line reports the result: `final check flagged <k>; <r> revised (<s> by helpers), <u> left for you (<question each>)`.
   Alternative: trust each helper's own report plus the lint re-run (cheaper, but a helper that bumped the dates without fixing the prose would pass).

4. **The existing stale case's check.**
   `_check_living_stale` passes today when the page is named in WAITING ON YOU for any reason. Its fixture's decision note makes the page settleable. Recommendation: update the check with the change, so only a revised page passes, plus the new closing-line rule. Mark's rule: tests that check the old behaviour change with it.
   Alternative: leave it and add only new cases (the old check would then still pass a time-deferred page).

Exclusions (requirements.md `## Exclusions`, verbatim):

- No change to `wiki-lint-mechanical.py` or to what it flags: the two sections stay as they are.
- No change to Step 1.5's docs check: a docs claim left in WAITING ON YOU still does not make the wrap-up INCOMPLETE.
- No change to how a page is revised (items 2-3: in place, pin moves, never through `wiki-update.py`), nor to the Step 2 row and its veto.
- No install and no toolset refresh: task #269 deploys the improver-pass changes together.
- No pass over other notebooks' pages now: they are caught by their own next wrap-up under the new rule.
- No change to do-code-change's finish step (agent-builder's) or to `/wiki-cycle`.

Rulings made at the plan confirmation (`checkpoints.md`, Mark's answers): A, the time-pressure case dropped and pinned by Grep of the skill ("Drop it, pin by text"); B, the old `living-stale` check replaced by the writer in one reply ("Writer replaces it", first answered "Keep old kind unused", corrected: "I meant 1 (B of 4)"); C, baselines merged per case with `as_baseline()`; D, the four existing living-page cases re-run on both models. At the pre-finish gate: fix the three FAILs before finishing ("why would we not fix these first?"), and amend the README rule ("Amend the rule (Recommended)").

## What the review found
Three review rounds and three fix rounds, then a pre-finish fix; the ledger ended `met` (no open blocking item; 13 closed, 31 non-blocking, 3 rounds). 44 findings. `addressed` was fixed; `wontfix` carries fp-check's line; `open` is a non-blocking suggestion or nit left unfixed.

Important:
- standards-1 (important): the existing case re-kinded from `living-stale` to `living-final-check` against the README's "an existing kind is never changed" — wontfix: `VERDICT: standards-1 FALSE POSITIVE — gate 4 (Proof) FAIL: Mark chose "Writer replaces it" at plan confirmation (checkpoints.md as committed in e481a83; AskUserQuestion option 1 plus his queued correction "I meant 1 (B of 4)"), eval-case-writer a43b55c90af1075d0 (the only writer before f344255) delivered the living-final-check kind and the exact deletion of _check_living_stale and its dispatch in one SubagentHandback, and rebuilding f344255's check.py from f344255^ plus that reply (plus the brief's Agent/Task line) equals the committed file (True), with all four cases and the seed verbatim, which meets the amended tests/skills/README.md rule`
- standards-2 (important): the helper brief pasted items 2-4 verbatim, which name things a helper lacks — addressed (brief written out in 5e)
- standards-3 (important): whether `final check flagged <k>` counts the session's own pages was unstated — addressed
- standards-4 (important): 5f gave no outcome for a rejected or unsettled helper page — addressed
- standards-5 (important): the CHANGELOG Migration line says nothing was installed, against the repo CLAUDE.md's standing refresh after a skill change — addressed (the line points at the deferral to #269)
- spec-1 (important): the pasted item 4 told a helper to edit the handoff while the brief told it to edit only its page — addressed
- spec-2 (important): Decision 3's `git diff` check was absent from the skill — addressed (compared with the kept copy; `git diff` where the page is tracked and clean)
- spec-3 (important): no step said how the handoff, written at Step 0.5, gets an item-4 page added — addressed
- standards-15 (important): the round-1 `check.py` and baseline edits were made by the session, not the writer — wontfix: `VERDICT: standards-15 FALSE POSITIVE — gate 4 (Proof) FAIL: check.py at 24e7c03 equals 24e7c03^ with eval-case-writer a3431731a3881b4fb's Block 1/Block 2 spliced in plus writer a1269d15b6345a08e's three NamedTuple edits (rebuilt == committed: True), and every changed baseline entry equals as_baseline() of runs 20261202-162137 / 163348 (8 of 8 match)`
- spec-10 (important): `plan.md` still said the brief pastes items 2-4 — addressed (plan rewritten, dated line)
- spec-11 (important): Decision 3's `git diff` narrowed to a kept-copy compare — addressed (Mark: "ok sounds good")
- spec-22 (important): 5f said no read-again is needed after `unsettled:` yet to restore the kept copy if the helper edited the page — addressed (read whole after any such return, restore the kept copy only if it differs)
- spec-23 (important): `<repo>` in 5d and 5f's `git` commands meant the code repo, not the notebook — addressed (`<notebook root>`)

Suggestions and nits:
- standards-6 (suggestion): the exemption rule stated four times in different words — addressed
- standards-7 (suggestion): `_check_staged_seeded` copies `_check_staged_entries` — addressed (merged)
- standards-8 (suggestion): `_revised_page_checks` repeats `_check_living`'s checks — open (declined by the writer)
- standards-9 (suggestion): the new-rule check `120|elapsed|budget` passes on any page holding the word — addressed
- standards-10 (nit): a check asserted `WRAP-UP INCOMPLETE` absent from the whole report — addressed (last line)
- standards-11 (nit): one 110-line function with four scenario branches — addressed
- standards-12 (nit): `NOTE2_NAME`/`NOTE2_SEED` names — addressed (`CONFLICT_NOTE_*`)
- standards-13 (nit): usage page and skill wrote the question placeholder differently — addressed
- standards-14 (nit): a dated change-history comment in code — addressed
- standards-16 (suggestion): `living: str | set[str] | None` union parameter — open (writer-owned)
- standards-17 (nit): `bad_fm`, `bad_src` abbreviations — open (writer-owned)
- standards-18 (nit): `missing` against `missing_sidecar` — open (writer-owned)
- spec-4 (suggestion): "Every page it flags is revised" contradicted items 4 and 5b — addressed
- spec-5 (suggestion): the pasted item 3 said to link the session's note, the brief names the lint's — addressed
- spec-6 (suggestion): whether `<n> revised` counts helper pages — addressed
- spec-7 (suggestion): a Read with `offset` counted as whole — addressed
- spec-8 (suggestion): the question check passed on any `?` near the WAITING line — addressed
- spec-9 (nit): usage page covered only helper-returned item-4 pages — addressed
- spec-12 (suggestion): "link the note the lint named" is unconditional; a Code Drift page has none — addressed
- spec-13 (suggestion): the brief's "keep `kind: living`, `describes:` and Contents" lacked "tags included" — addressed
- spec-14 (suggestion): 5f says to read the page again after every return, but the grader skips the read-after check for an `unsettled` helper — addressed (reopened as spec-22)
- spec-15 (suggestion): the Step 7 parenthetical did not name item 4's pages — addressed
- spec-16 (suggestion): the CHANGELOG did not mention `git diff` — addressed
- spec-17 (suggestion): `<x>` undefined in Step 5's counts — addressed
- spec-18 (suggestion): the report line must be one plain line (an Opus miss) — addressed
- spec-19 (suggestion): the PENDING row cited a run that predates the fix — addressed
- spec-20 (nit): a stray comma and a copied template in the usage page — addressed
- spec-21 (nit): a mid-module `NamedTuple` import — addressed
- spec-24 (suggestion): the usage page's closing-line sentence did not name the pages reason — addressed
- spec-25 (suggestion): the shortened usage paragraph dropped the bulk answers — addressed
- spec-26 (nit): `living pages not revised` twice on Step 7's line — addressed (example kept, plan step 6 amended)

## What was verified
Run fresh by the architect in verify mode, on `features/259-wrap-up-living-pages`, fixed point ab21ac6; the full text, with the coverage table and the re-check section, is `verification-result.md`. The first verify (HEAD 2d8bbd9) gave three named FAILs (tests, findings-addressed, bar-unmoved); Mark asked to fix them before finishing, and the re-check (HEAD 4c5545d) cleared the first two.

Per-layer lines after the re-check:
- tests: PASS — the sandbox fixture commits now skip hooks (the eval-case-writer's reply `eval-case-writer-reply-sandbox-hooks.md`, applied unchanged); run `20261202-180812` passes the regression four 8 of 8 on both models, `pinned-page-moves-to-latest-commit` included ($9.42). The offline proof run fresh exits 0, "FAILURES: none" (4 ideal runs pass; every planted mistake fails the check that names it). Red then green `20261202-151728-red-green-ab21ac6`: all four cases on both models "red then green: proves the change", 8 of 8. The unsettled case on the final wording: Sonnet PASS (`173504`), Opus FAIL once on the `?` window then PASS (`173806`).
- diff contains the fix: PASS — the diff lists, outside `.do-code-change/`, CHANGELOG.md, skills/wrap-up/SKILL.md, skills/wrap-up/wiki-seed/wrap-up.md, tests/skills/PENDING.md, tests/skills/README.md, the wrap-up suite's baseline-opus.json, baseline-sonnet.json, cases.json, check.py and fixtures/seeds/decision-retry-budget-sixty.md; git tree clean.
- findings-addressed: PASS — `review-ledger.py query --cap 3`: `met - no open blocking item, every verdict current (13 closed, 31 non-blocking), 3 round(s)`; standards-1 is FALSE POSITIVE under the amended README rule (`fp-check-standards-1.md`).
- frozen tests: PASS — `check-freeze.py` exit 0, "PASS: every frozen test matches, or changed with a reason" (654 entries; this change froze no Python test).
- coverage: PASS — every done criterion and Invariant is pinned by an existing test or a manual check the plan named; the two `manual:` rows are step 6 and step 8; the INCOMPLETE line for unrevised pages and the batch cap are pinned by Grep of the skill only (the plan's not-covered list).
- bar-unmoved: FAIL (named exception, approved) — `floor-guard.py --base ab21ac6` exit 1: `[assertion-removed] tests/skills/wrap-up/cases.json: {"id": "stale-living-page-session-never-touched", "kind": "living-stale", ...` / "floor-guard: exit 1 - FAIL: a move lowers the bar". It is the old `living-stale` case line replaced by the `living-final-check` one (Decision 4 and Mark's choice B), a stricter check. floor-guard's `approve-deletion` accepts only deleted files or Python test functions, so it cannot record a case inside a JSON case file; Mark accepted the FAIL as a named exception ("go", 2026-12-02), and a suggestion is filed for constraint-driven-development.
- in scope: PASS — `scope-guard.py check` exit 0, "PASS - 10 touched file(s), all inside the declared scope" (`tests/skills/README.md` was added to `## Scope` on Mark's answer).
- tests-bite: off — on demand by project setting (Mark, 2026-11-20), `VERDICT: OFF`; the change is skill prose, an eval checker and cases, and the offline proof is the checker's own bite test.

VERDICT after re-check: PASS except bar-unmoved (named exception, the guard cannot record the approval).

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-02-259-wrap-up-living-pages/`.

- [budget.json](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/doubt-log.md)
- [eval-case-writer-reply-fix-round-2.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/eval-case-writer-reply-fix-round-2.md)
- [eval-case-writer-reply-sandbox-hooks.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/eval-case-writer-reply-sandbox-hooks.md)
- [eval-offline-proof.py.txt](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/eval-offline-proof.py.txt)
- [fp-check-standards-1.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/fp-check-standards-1.md)
- [fp-check-standards-15.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/fp-check-standards-15.md)
- [implement-log.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/name-review.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/readonly-red-team.json)
- [requirements.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/requirements.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/review-report-round-3.md)
- [scope-baseline.json](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/scope-baseline.json)
- [verification-result.md](../../../raw/code-changes/2026-12-02-259-wrap-up-living-pages/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-12-02 270-task-card-parts](2026-12-02-270-task-card-parts-a-task-card-can-be-a-part-of-a-bigger-card-and-no.md) — the previous recorded change; it does not touch wrap-up, so this one revises no earlier record
- [Wrap-up ends with a final lint check on the living pages, and a revision moves the describes pin](../decisions/wrap-up-final-living-page-check-and-pin-moves-2026-10-22.md) — #188's decision; its line "a living page left in WAITING ON YOU does not make the wrap-up INCOMPLETE" is reversed here for pages not left for item 4's reason
- [Wrap-up revises the living pages a session's change touches, in place](../decisions/wrap-up-revises-living-pages-in-place-2026-10-19.md) — #172's decision and the Step 2 row veto, which stay
- [60 Session memory and wrap-up](../architecture/60-session-memory-and-wrap-up.md) and [95 Testing the skills](../architecture/95-testing-the-skills.md) — the living pages revised for this change
