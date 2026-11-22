# Red-team: #244 — every GitHub repo link goes through the repo fetcher, code is read, then the kept raw is trimmed to what the entry rests on

Written by the orchestrator from the red-team report (fresh `architect` dispatch, one `red-team-reviewer` spawn). `readonly-guard.py check --step red-team`: PASS, exit 0 (724 files compared, HEAD unchanged), run before this file was written.

The red-team read plan.md, requirements.md and checkpoints.md in full, and checked the code at the cited lines: wiki-update.py, wiki-fetch-repo.py, wiki-promote.py, _entry_checks.py, _raw_dedup.py, _source_identity.py, the `run_skill_test.py` red-green and env code, the standing rules and 20-ingesting-a-source.md.

## Kill-assumptions (ranked)

### 1. The local-git fixtures make the old copy fail for the right reason — Fix class: plan error
- **Claim:** "Repos in the cases are built locally and reached through git's `url.<local path>.insteadOf https://github.com/<owner>/<name>.git`" (plan line 63); step 14 expects "every case red then green on both models, the old copy failing for the right reason (no code section, README-only filing, a refusal of the docs-only repo, no unsure staging)" (plan line 233).
- **Fails if:** the old copy's bare-link fetch never reaches git. Old `wiki-update.py` rewrites a bare repo URL to `https://raw.githubusercontent.com/<o>/<r>/HEAD/README.md` (`maybe_rewrite_url`, lines 147-154) and fetches it with `urllib` (`fetch_url`, lines 158-161); `insteadOf` does not touch urllib. On a fixture owner/name, cases (a) and (c) go red on the old copy by a 404 on a live HTTP request, not by "README-only filing"; a fixture name matching a real GitHub repo fetches that real README. Case (c)'s "refusal of the docs-only repo" is not produced by old code: `wiki-fetch-repo.py:123-126` refuses only when there is no prose at all. The old copy may work around the 404 by running the fetcher (its table is in the old fetchers.md), so (a) could pass old without code, or fail by improvisation. Step 12's free check says nothing about the old HTTP path.
- **Evidence to get now:** run the old ref's `wiki-update.py --fetch-only https://github.com/<fixture-owner>/<fixture-name>` once; check each fixture name does not exist on GitHub.
- **Kill criterion:** the old copy gets a 404 or a real repo's README for a fixture URL, and any of (a), (c) or (d)'s red comes from that rather than the missing behaviour.
- **Cheapest test:** the one old-ref run (no model session).
- **Correction:** step 12 adds a check that records the old ref's result for a fixture bare URL and verifies each fixture owner/name does not exist on GitHub; step 14's "right reason" list restated to what the old copy can do; case (c)'s old failure becomes "no 'no code to check' statement". (b) and (d) unaffected.

### 2. The pre-trim raw (code included) in git history — Fix class: choice (Mark)
- **Claim:** "The pre-trim raw (code included) is written to `raw/` at fetch time ... reaches project-notebooks' git history before any trim, and stays there ... Not changed by this plan" (plan line 262), against Decision 1 ("the repo itself is useless to keep"; "I thought you meant stored forever in raw").
- **Fails if:** Mark's intent was "not stored forever" and the common path stores it forever. `raw/` is tracked (6,517 tracked raw files). `/wiki-cycle` Step 5.5 promotes only when `promote: automatic`; on the default `confirm_before_promote: true` it promotes nothing and Step 9 commits the notebook, so every staged repo entry's whole raw, code included, is committed before any trim. Held entries (unsure, checker `fix`, rejected) likewise. Smaller: "at most about 300 KB" is the code cap; prose can add up to 1.5 MB (~1.8 MB at the extremes), that prose already committed today.
- **Evidence to get now:** Mark's reading of "kept for good"; whether any run option keeps `raw/` out of the commit.
- **Kill criterion:** Mark says history counts as "stored".
- **Cheapest test:** one plain question to Mark.
- **Options:** (a) accept history exposure; (b) commit staged repo raws only after the trim (trim or delete the code part before Step 9 for waiting entries); (c) write the code part to a git-ignored sibling file.

### 3. Decision 5 instruction-only — Fix class: choice (Mark)
- **Claim:** "Decision 5 stays instruction-only" (plan line 265); step 3's Failures: a local `--source` with `--source-url <bare repo URL>` and `--raw-path` "is not refused" (plan line 175).
- **Fails if:** a README-only raw can still be filed through the route workers and triage tickets use (`--raw-path`). `acquire_source` takes `skip_raw_copy` and returns the local body (lines 274-276); nothing checks `type: github-repo`; the completeness gate refuses only on `completeness:`/paywall marks (`_entry_checks.py:440-453`), which old README-only raws do not carry. A refusal is about 10 lines (estimate): a bare repo `--source-url` whose raw is not `type: github-repo` is refused, with an override such as `--partial-source`. Mark's Decision 4 rejected exactly this weakness (its Alternative B), and Decision 5 says the worker "treats [the raw] as incomplete", whose existing mechanism is a script refusal. The plan leaves it out as "not asked for" without putting it to Mark.
- **Evidence to get now:** grep `wiki-update.py` for `github-repo` (reviewer found nothing).
- **Kill criterion:** a README-only raw filed with `--raw-path` and a bare repo `--source-url` exits 0.
- **Cheapest test:** a script test on the old and the new copy after step 3.
- **Options:** instruction plus case (b) only, or add the script refusal (recommended by the red-team: cheap, makes "never README-only" true for scripts).

### 4. The unsure hold from one `_load_sidecar` problem — Fix class: plan error
- **Claim:** "`_load_sidecar` returns the problem `repo legitimacy unsure: ...` while `yes_at` is null ... `--review` shows an `Unsure:` line and the user's P there counts as the yes; `--check` prints `NOTE unsure: ...` and does not count it as a problem" (plan line 50).
- **Fails if:** the three behaviours cannot come from one problem string. In `main()` any `problem` goes to `held` and `continue`s at lines 707-711, before the `--review` prompt at line 731; `--check` counts every problem and returns 1 (lines 673-685); the hint at line 709 says "fix the sidecar and re-run" for problem text without "checker".
- **Evidence to get now:** read `wiki-promote.py:698-731` against the plan sentence.
- **Kill criterion:** the planned `--review` test cannot pass without a second signal.
- **Cheapest test:** the step 9 test, written first.
- **Correction:** `_load_sidecar` returns the unsure state separately (a third value or a field on `meta`); `main()` branches on it in all three modes (hold in `--auto`, prompt in `--review`, NOTE in `--check`). State that `--unsure-yes` is runnable by any session, tied to Mark only by the instruction, as for `checker-corrected` (a trade-off, not a gap).

### 5. "Files the entry quotes or names" found mechanically; one framework sentence amended — Fix class: plan error (a, b, c, Scope rows); choice part stays Decision D; (d) a trade-off
- **Claim:** the trim keeps the files the entry "quotes or names", found mechanically (plan line 46, step 5), with the one amendment to `framework-docs/wiki-authoring-best-practices.md` line 63 (Decision D).
- **Fails if:**
  - (a) the section match is not the quote check's own normalisation (`_squash(_norm_quotes(...))`, `_entry_checks.py:369-377, 507-528`): a quote with curly quotes, entities, link text or line breaks is not found in its own section, which is trimmed, and the lint warns "not found" for good. Step 4 pins only the keys.
  - (b) a bare-substring name match keeps a root `guide.md` for `docs/guide.md`; "full relative path" does not say word-bounded.
  - (c) the generated-file skip is a substring on the name ("`.map`, `.lock` in the name", plan line 38): `user.mapper.ts`, `x.locking.py` dropped.
  - (d) fenced code excerpts are never quote pieces (`_blockquotes` strips fences, `_entry_checks.py:464`), so they keep nothing and are never re-checkable.
  - (e) "immutable raw" is stated in more places than Decision D lists: `framework-docs/wiki-authoring-best-practices.md:61,63,65,137`, `framework-docs/wiki-frontmatter-best-practices.md:43`, `templates/CLAUDE.md.tmpl:65`; `INSTALL-INVENTORY.md:123` lists every shared helper and step 11 has no row for `_repo_raw.py`.
- **Evidence to get now:** read those sentences; a step 5 test with a curly-quote and entity-bearing doc quote.
- **Kill criterion:** a quote the lint accepts on the whole raw fails to keep its section, or a surviving "never edited" text contradicts the trim.
- **Cheapest test:** two extra assertions in `test_repo_raw.py` (normalised quote; root `guide.md` beside `docs/guide.md`).
- **Correction:** name the shared match function and its test; word-bounded path matching; generated-file markers on stem or suffix; add `templates/CLAUDE.md.tmpl` and the docs' lines to Scope when D is yes; list the INVENTORY helper row. Say in the plan that (d) is a trade-off Mark's "judgement call" accepts.

## What holds up
- Checker timing: a staged raw is untouched until promotion; Step 2.6 covers staged entries (SKILL.md line 126). `reject_entry` leaves the raw whole, and the plan names the leftover.
- `quote_pieces` extraction: `QUOTE_MIN_TOKENS` respected, `test_quote_check.py` pins behaviour, extraction neutral; too-short pieces cannot keep a file.
- The new fetcher's clone URL (`https://github.com/{owner}/{name}.git`, `wiki-fetch-repo.py:109`) is the form `insteadOf` matches. The runner merges `ctx["env"]` and `case["env"]` (`run_skill_test.py:319-322`); red-green loads `check.py` from the working tree and passes the old export only as `repo`, so step 12's `setup()` runs on both copies.
- `source_key` already folds `.git`, `www.` and `blob|tree/<branch>` (`_source_identity.py:61-99`); the stop before `raw_for_source` matches the arXiv pattern.
- No existing suite case other than the live humanlayer case uses a bare repo URL, so the stop breaks no other case.
- Steps 11 and 16 "trivial stakes: yes" fit `.claude/do-code-change.json` and `tests/skills/README.md:5`.
- Decisions A-E are already put to Mark as choices. The cost anchors are real: $22.24 for two wiki-cycle cases (archived 246 checkpoints line 29), $4.80 on the component page line 43.

## Could not assess
- no standing rule found: code selection skips (tests, minified, `.d.ts`, `_pb2.`, locale folders, binaries); tests already excluded; requirements quote Mark's "(not every file of a big repo)". False exclusion is 5(c).
- no standing rule found: `reject_entry` leaves the raw whole (Decision 1 triggers deletion only on filing or promotion).
- no standing rule found: a raw already `trimmed:` or cited by another entry is left alone.
- no standing rule found: `wiki-list-process.py` unchanged (the page says only "fate undecided"; the plan's reason is from that page's "Not run to confirm").
- no standing rule found: the five README-only entries not re-checked (Exclusions record Mark's answer).
- Standing rule found, already a Decision: `tests/skills/README.md:20,43` and Mark's "All five (Recommended)" against case (e) green only (Decision A); framework-docs line 63 and repo CLAUDE.md "Don't" against the framework-docs edit (Decision D, Exclusions line 49).
- Standing rule found, not asked: `tests/skills/README.md:3,20` (a behavioural change installs once its new cases run red then green). Step 10's `wiki-triage` wording (a bare repo link captured with the fetcher) and the cycle's "never fetched again" exception are behavioural, with only a stale-phrase grep and a PENDING row. The plan names this trade-off only for the ingester; say so for triage, or add a triage case.
- Cost: the per-case $6-10 for a four-session pair has no anchor; small seed-folder cases should cost less than the ~$4-5-a-session live case. The $105 ceiling allows one replay round and no checker session for the cycle case. Cost is a notice; Mark's go comes first.
- `--regate` and `wiki-lint-mechanical.py` internals, and the global read-guard hook, were not read in full. The `20261012-164034` run's own report was not read.

VERDICT: KILL-ASSUMPTIONS FOUND
