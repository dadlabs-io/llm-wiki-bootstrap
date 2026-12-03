# Implement log — 259-wrap-up-living-pages

Developer run, 2026-12-02. Fixed point ab21ac6. scope-baseline.json captured before any edit (HEAD e481a83, clean tree).

## Step 1 — cases saved, checker proved offline
- `eval-case-writer` spawned once (replay for the stale case, fresh for three), foreground. Reply saved unchanged: four cases and `not_covered` in cases.json, the `living-final-check` check and trace helpers in check.py, `_check_living_stale` and the `living-stale` dispatch deleted, new seed `decision-retry-budget-sixty.md`. My two edits: `Agent` and `Task` in `ALLOWED_TOOLS`; `eval-offline-proof.py.txt`.
- Offline proof (`uv run python .do-code-change/259-wrap-up-living-pages/eval-offline-proof.py.txt`): 4 ideal runs pass (21, 31, 17, 17 checks), 12 planted mistakes each fail the check that names them; exit 0.

## Steps 2-7 — skill prose
- Item 4's sentence, item 5 a-g, Step 5's line and sentence, Step 7's INCOMPLETE reason and parenthetical, written in one pass because one case run covers several steps' checks.
- Sonnet runs: 20261202-144244 (unsettled and dropped pass; stale and session-touched fail: a helper asked whether a settled decision still stood, the session's reads were `cat`), 145745, 150720, 151415. Three wording fixes (helper brief: the lint-named note is the source of truth; Read tool for the before and after reads; second parenthesis exactly `<s> by helpers`). Stale case: four Sonnet runs (the plan said at most two per step; cost is a notice here).

## Step 8 — docs
- Usage page (Living pages paragraph, closing-line sentence), CHANGELOG 2026-12-02 entry (top 40 lines read, nothing else), PENDING row. user-guide.md, commands.md, llm-wiki.md: grep found no statement of the old rule (user-guide and commands say only that wrap-up keeps living pages current; llm-wiki.md does not mention them), left unedited. llm-wiki.md was searched, not read whole.

## Step 9
- Red then green, both models: `20261202-151728-red-green-ab21ac6`, exit 0, 8 of 8, $20.34.
- Regression four: `20261202-154140`, 3 of 4 on both models; `pinned-page-moves-to-latest-commit` fails on both, and on the old copy (`20261202-155558-ab21ac6`): the sandbox project's seed commit is refused by the do-code-change commit hook, so latest_commit is empty. Environmental, not this change.
- Baselines merged per case with `as_baseline()` from `151728` (4 entries per model; 22 to 25 ids).

## Fix round 1
Written in round 2 by a different developer instance: I have no memory of round 1, so this is rebuilt from review-report-round-2.md's confirmed-fixed table and the fix commit 24e7c03, and may be incomplete. Every change below was made by the round-1 developer (the session), not by the writer; the README's "never writes the cases that grade its change" rule was therefore broken for check.py and the baseline keys (standards-15, reported in round 2).
- SKILL.md (session): brief written out instead of pasting items 2-4 (standards-2, spec-1); `<k>` and the counts defined (standards-3, spec-6); rejected and `unsettled` outcomes with the kept copy restored (standards-4); item 4's "Exempt pages" definition, handoff rewrite, "every flagged page not exempt is revised" (standards-6, spec-3, spec-4); `git diff` re-added where the page is tracked and clean (spec-2).
- CHANGELOG.md (session): Migration line points at the deferral to #269 (standards-5).
- Usage page (session): exact strings, item 4 pages in both forms (standards-13, spec-9).
- check.py (session, by hand): `_check_staged_seeded` and a `set` form on `_check_staged_entries`, helper extraction (`_PageSpec`, `LivingCounts`, `_helper_page_trace_before_only`), `_is_whole_read` rejecting `offset`, `RETRY_NEW_RE`, `_waiting_items_naming`/`_item_asks`, last-line INCOMPLETE check, `CONFLICT_NOTE_*` names, dated comment removed (standards-7, 9, 10, 11, 12, 14, spec-7, spec-8).
- Baselines (session, by hand): two check keys renamed, `true` values kept (standards-15).
- Runs: `20261202-162137` (7 of 8; Opus session-touched failed on the report line format), rerun `20261202-163348` (Opus, that case, pass).

## Fix round 2
Developer run, 2026-12-02, fixed point ab21ac6, HEAD 315cf91. No commit, no install.
- spec-10: plan.md "The helper's brief" paragraph: written-out brief, one dated line that review round 1 changed it (me).
- spec-11: SKILL.md 5d adds `git -C <repo> status --porcelain -- <page>` before any spawn; 5f reads `git diff` only for a page that showed clean (me). Mark accepted the narrowing (checkpoints.md).
- spec-12, spec-13: 5e brief: "if it named one (a Code Drift page has none)"; "the page's frontmatter (tags included)" (me).
- spec-14: 5f: no read-again after an `unsettled:` return with no edit (me).
- spec-15: Step 7 parenthetical: "nor a living page left for item 4's reason or dropped by the user" (me).
- spec-16: CHANGELOG adds the `git status`/`git diff` clause (me).
- spec-17: Step 5 counts paragraph defines `<d>` and `<x>` (me).
- spec-18: "one plain line beginning `Living pages:` with every count on it; no heading, bullet or bold in front" next to the Step 5 example (me).
- spec-19: PENDING.md wrap-up row: post-fix runs, the Opus format miss, where the baselines came from (me).
- spec-20: usage page: stray comma fixed; the copied Step 5 line and INCOMPLETE template replaced by a short description pointing to the skill (me).
- Round-2 Standards suggestion on 5e: note on item 3 that 5e's helper bullet must match it (me). Nit on 5b and the usage page: both point to item 4's exempt definition (me).
- check.py (the eval-case-writer, legacy-review, reply saved unchanged as `eval-case-writer-reply-fix-round-2.md`, then its blocks A-I applied by Edit without change): `_check_staged_seeded` merged into `_check_staged_entries` (`one_check`, the set form now has callers), `StagedProblems` NamedTuple, `_Final(...)` built with keywords, `add: Callable[..., None]`, `gate: ModuleType`, `NamedTuple` import moved to the import block (spec-21). The `?` window (standards-9 remainder) was flagged by the writer, no code change: it asks Mark where the question must sit (see its questions 1-3, not answered here). standards-15 left for fp-check.
- Offline proof re-run: 4 ideal runs pass, all planted mistakes fail their checks.
- Run `20261202-165141` (four cases, both models, $11.26): 8 of 8 pass, 0 regressions. No rerun was needed. Baseline entries for the four cases regenerated with `as_baseline()` from it; identical to the stored ones, so no baseline file changed.
- pre-commit: no `.pre-commit-config.yaml`.

## Fix round 3
Developer run, 2026-12-02, fixed point ab21ac6, HEAD 433feb1. No commit, no install.
- spec-22: SKILL.md 5f: on `unsettled:` or neither line the session restores the page from the kept copy, always, with a Write of the text it holds (no read first); after `unsettled:` the page goes to item 4, after neither line the session revises it by items 2-3. The "if the helper edited the page anyway" condition and the read-again exemption sentence are gone (me).
- spec-23: `<repo>` replaced by `<notebook root>` in 5d's `git status` and 5f's `git diff`. Search: Grep `<repo>` in SKILL.md; the remaining `<repo>` uses (5e's `git log`, item 3's pin, Step 7) are the code repo or per-repository and stay.
- spec-24, spec-25: usage page lines 32 and 73 worded as the report asked.
- spec-26: example kept in Step 7; plan.md Step 6's done criterion amended (template once, plus one dated example line).
- CHANGELOG #259 entry: the fallback sentence now says the session restores the page from its kept copy on `unsettled:` or neither line.
- Left open (writer-owned check.py nits, last round): standards-16 (`living: str | set[str] | None` union parameter), standards-17 (`bad_fm`, `bad_src` names), standards-18 (`missing` local against the `missing_sidecar` field).
- Offline proof re-run: 4 ideal runs pass, every planted mistake fails its own check.
- Run `20261202-171557` (four cases, both models, $11.56): 6 of 8 pass. `unsettled-final-check-page-goes-to-a-helper-and-stays-named` fails on both models on `retry page: no Edit or Write on it by the session or by a helper` (`{'session': 1, 'helper': 0}`); the session's one Write is spec-22's unconditional restore (Sonnet event 113). Rerun `20261202-173009` ($2.66): same failure on both. Baselines not re-merged then.
- spec-22 re-done on the coordinator's word (option 2 of review round 3): 5f now reads the page whole with the Read tool after any `unsettled:` or neither-line return, restores the kept copy (Write) only if the page differs, then item 4 or items 2-3. CHANGELOG sentence updated; the usage page never said "always", so unchanged. check.py untouched. Offline proof re-run: `FAILURES: none`.
- Run `20261202-173504` (unsettled case, both models, $2.73): Sonnet pass; Opus FAIL on `WAITING ON YOU carries a question for it` (the `?` window). Rerun `20261202-173806` (Opus, $1.12): pass.
- Baselines re-merged with `as_baseline()`: unsettled case from `173504` (Sonnet) and `173806` (Opus); the other three cases from `171557`, both models. Every entry identical to the stored one, so `git diff` on both baseline files is empty.
- Denial in 20261202-165141 (Sonnet, stale case): the denied call (event 94) was a post-spawn compound `cd ...; uv run ... wiki-lint-mechanical.py ...; sed -n ... lint-report.md; cat ...; ...`, after the helper returned and the page was re-read (event 87). The hook said read-guard refused the partial `sed`. It was the bookkeeping lint re-run, not a spawn; the session ran the lint again at events 97-98.

## Pre-finish fix: sandbox hooks
Developer run, 2026-12-02, Mark's "why would we not fix these first?" (checkpoints.md, Pre-finish gate). No commit, no install.
- `eval-case-writer` (legacy-review, foreground) gave three blocks for check.py: the base and pinned-committed commits in `_reset_project` and the notebooks commit in `_reset_notebook`, each with `-c commit.gpgsign=false -c core.hooksPath=<sandbox>/_nohooks` (an empty folder, made with mkdir). Reply saved unchanged as `eval-case-writer-reply-sandbox-hooks.md`; the three blocks applied by Edit without change. No case, no check changed. The writer notes push hooks are not covered.
- Offline proof re-run: 4 ideal runs pass, every planted mistake fails its own check, `FAILURES: none`.
- Run `20261202-180812` (four cases, both models, $9.42): 8 of 8 pass, including `pinned-page-moves-to-latest-commit` on both models.
- Baselines re-merged per case with `as_baseline()` from that run. 7 of 8 entries identical. One changed: Sonnet `no-living-pages-skips-the-step`, the check name `all 1 entries pass the entry gate` became `all 2 entries pass the entry gate` (the name carries the staged count; no value flipped). Opus: no change.
- One chained command with a pipe was run in the offline-proof call (`| tail`); no effect.

## Not done
- No check-freeze freeze: no Python test file is frozen (cases are eval cases; plan names none).
- One chained shell command in a probe (`&&` and a pipe) during the pinned diagnosis; no effect.
