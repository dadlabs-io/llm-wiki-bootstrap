# Requirements — 259-wrap-up-living-pages

Task #259: wrap-up revises every flagged living page itself and never defers one for time.

## Facts

- user confirmed (Mark, 2026-12-01, accepting improver pass `2026-12-01-mixed` P2; `wiki/project/skill-suggestions/2026-12-01-mixed-skill-suggestions.md:37`): "wrap-up revises every flagged living page itself, helpers if short on room; only unsettled pages go to him". The card adds Mark's question: "why can't it review them instead of telling me".
- wiki `raw/skill-suggestions/2026-12-01-mixed/proposals.md` P2: the evidence. investment-agent's oge-raw wrap-up (2026-11-27) left five living pages that its lint flagged for code drift, saying "no time left". It named them under WAITING ON YOU and printed COMPLETE, and Mark asked whether it had left them wrong. P2 itself scoped the change to pages flagged for code the session changed; Mark's acceptance widened it to every flagged page.
- found in `skills/wrap-up/SKILL.md:236` (Step 3.5 item 5): each flagged page "is revised now by items 2-3 ... or, per item 4, named in `⚠️ WAITING ON YOU` with the reason ... A wrap-up never ends with a flagged living page that is neither revised nor named." Naming a page satisfies the rule today, for any reason.
- found in `skills/wrap-up/SKILL.md:235` (item 4): only "a page you cannot settle (the code's behaviour now is unclear, or two notes disagree)" is left unedited and named.
- found in `skills/wrap-up/SKILL.md:336` (Step 7, closing line): "⚠️ WRAP-UP INCOMPLETE ... nor a living page Step 3.5 left there". A living page in WAITING ON YOU never makes a wrap-up INCOMPLETE today.
- wiki `project/decisions/wrap-up-final-living-page-check-and-pin-moves-2026-10-22.md` (#188, Mark's ask): it added the final check (item 5) and made "a living page left in WAITING ON YOU does not make the wrap-up INCOMPLETE (like a docs claim from Step 1.5)". This change reverses that line for pages not left for item 4's reason (Decision 1).
- wiki `project/decisions/wrap-up-revises-living-pages-in-place-2026-10-19.md` (#172): each revision of a page the session's change touched is a `living page` row in Step 2's table, so the user can drop it. This stays.
- follows from Mark's 2026-12-01 rule: every page the final check flags is covered, not only the pages the session's own change touched. A page an earlier session left behind is revised too.
- follows from Mark's 2026-12-01 rule: the only pages left for Mark are item 4's (the code's behaviour now is unclear, or two notes disagree). Each is named in WAITING ON YOU with its path and the question, and it does not make the wrap-up INCOMPLETE.
- follows from Mark's 2026-12-01 rule ("revises every flagged living page itself"): lack of time or room is never a reason to leave a page unrevised. What the closing line says about such a page reverses #188 and is Decision 1.
- follows from #172's veto (user confirmed 2026-10-19): only a `living page` row the user drops by its row at Step 2 is not revised. The report names it as dropped by them. A `none` at Step 2 exempts nothing the final check flags: item 5 runs whatever Step 2's answer was (#188), and the `stale-living-page-session-never-touched` case answers `none` and expects the page dealt with.
- found in `tests/skills/run_skill_test.py:331-334`: suite sessions run with `--permission-mode auto`, so a tool missing from a suite's allowlist goes to the safety classifier, not a refusal. The wiki-cycle suite's sessions already spawn agents, whose calls the runner records with `parent_tool_use_id` (task #91). A helper's edits land in the sandbox notebook, which `check.py` reads. Wrap-up's `ALLOWED_TOOLS` (`check.py:45`) does not list `Agent` today.
- found in `wiki/project/architecture/50-quality-and-promotion.md` (Staleness): "Design Pages Behind Their Notes" clears once the page's `last_reviewed` is on or after the note's date, and Code Drift clears once the pin moves (or a bare path's `last_reviewed` is today). A lint re-run therefore proves the bookkeeping moved, not that the prose was corrected.
- found in `tests/skills/wrap-up/cases.json:516-520`: five living-page cases exist (`living-page-revised-in-place`, `no-living-pages-skips-the-step`, `stale-living-page-session-never-touched`, `pinned-page-moves-to-latest-commit`, `pinned-page-uncommitted-change-goes-bare`).
- found in `tests/skills/wrap-up/check.py:977-1046` (`_check_living_stale`): the stale case passes when the flagged page is "revised in place, or named in WAITING ON YOU with its path and a reason", for any reason. Its closing line is checked as COMPLETE (`_closing_line`).
- found in `skills/wrap-up/wiki-seed/wrap-up.md:26` (the usage page's Living pages paragraph) and `:22` (WAITING ON YOU "does not make the wrap-up incomplete", for docs claims): both describe today's rule. `wiki-seed/user-guide.md` and `CHANGELOG.md` also mention living pages; the docs step reads each.
- follows from Mark's test rule (2026-10-17, CLAUDE.md "tests/skills"): the new behaviour gets new wrap-up cases run red on the old copy and green on the new, on Sonnet and Opus. No full suite without Mark's yes. Route on the card: "paid, ~10-20 dollars".
- found in `.claude/do-code-change.json` (via run-budget start): cost is a notice, never a stop (Mark, 2026-11-19).
- No script reads or enforces Step 3.5: the rule is skill prose plus eval cases. The lint (`wiki-lint-mechanical.py`) only reports the flagged pages.
- earlier change records: no `.do-code-change/archive/*/requirements.md` touches Step 3.5 (the two that mention living pages, 240-backlink-block-check and 246-240-follow-ups, concern the lint and the cycle).

## Exclusions

- No change to `wiki-lint-mechanical.py` or to what it flags: the two sections stay as they are.
- No change to Step 1.5's docs check: a docs claim left in WAITING ON YOU still does not make the wrap-up INCOMPLETE.
- No change to how a page is revised (items 2-3: in place, pin moves, never through `wiki-update.py`), nor to the Step 2 row and its veto.
- No install and no toolset refresh: task #269 deploys the improver-pass changes together.
- No pass over other notebooks' pages now: they are caught by their own next wrap-up under the new rule.
- No change to do-code-change's finish step (agent-builder's) or to `/wiki-cycle`.

## Decisions

All four were accepted as recommended by Mark on 2026-12-02 (`checkpoints.md`, Requirements confirmation).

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
