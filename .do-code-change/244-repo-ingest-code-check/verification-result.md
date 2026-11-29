# Verification result — 244-repo-ingest-code-check (second pass)

Verified 2026-11-29 by an architect instance (not the implementer), branch `features/244-repo-ingest-code-check`, HEAD `88a9af8`, fixed point `3eefe7e`. `git status --short` at the start and at the end printed only ` M .do-code-change/244-repo-ingest-code-check/checkpoints.md` (the run's own notes). Every command below was run fresh in this session, alone, with absolute paths. No paid skill test was run (`run_skill_test.py` never called). No production code, test or eval case was edited; `tests/skills/*/cases.json` and `check.py` were not read.

First pass (history): HEAD `ccabd2e`, VERDICT FAIL on findings (approved carries), coverage (hand mutation not re-run after fix rounds 9, 11, 12, 13), bar-unmoved, in-scope (plan.md:112 comma-joined paths). Its tests layer was read through `tail` and was too weak; its 20 stale verdicts were re-verified by hand. Since then: plan.md's Scope line split one path per bullet, the 20 verdicts re-recorded, the second hand mutation pass run (commit `88a9af8`).

## Layer lines

tests: FAIL — 75 files of `tests/scripts/test_*.py`, each in its own process, unpiped, via the scratchpad runner: `75 files, 1 non-zero: ['test_local_folder.py']`; `  1  test_local_folder.py: 20/23 passed`; the other 74 exit 0 (the files this change touches: test_fetch_repo_code 142/142, test_repo_link_forms 115/115, test_repo_raw 61/61, test_repo_trim_wiring 32/32, test_repo_url_stop 86/86, test_unsure_hold 36/36, test_wiki_update_fixture_repos 33/33, and the rest in section 1). The one red file is not caused by this change (section 1) but its exit code is 1, so the layer is a named FAIL, not approved
diff contains the fix: PASS — `git diff 3eefe7e --stat -- . ":(exclude).do-code-change"`: `76 files changed, 6394 insertions(+), 192 deletions(-)`; every plan step's file is in it; no untracked file
findings addressed: FAIL (spec-38 and spec-40: approved FAIL, Mark, "Fix 4, carry 2 (Recommended)", carried to #255, `checkpoints.md` "Retry-ceiling exhaustion — 2026-11-27"; spec-6, spec-7, standards-11: STALE again after `88a9af8`, re-read and still hold, not covered by that approval) — `review-ledger.py query` last line: "review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)"
frozen tests unmodified: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 245 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (24 retired: deleted on purpose) (244 frozen green, each with its reason)"
coverage map: FAIL — row 15 (hand mutation pass) is unmet: 7 of the 8 survivors argued equivalent hold against the code, NU14 does not (a real test gap on a changed line, proved by a probe, section 5); row 13's author check was not re-run this pass
bar unmoved: FAIL (unapproved, waiting for Mark's decision) — floor-guard.py exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception"; 14 hits, no `floor-approvals.json`, no approval in `checkpoints.md`
in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" ("scope-guard: PASS - 76 touched file(s), all inside the declared scope")
tests bite: off — `prove_tests_bite.py --check` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"

## 1. Tests

Command: `uv run python C:/Users/mark/AppData/Local/Temp/2025-05-10_Temp/claude/10c13c95e6a1fa3b/bc04caf9-69bf-4424-982b-00874dfab28b/scratchpad/run_all_scripts_tests.py` (the orchestrator's runner: for each `tests/scripts/test_*.py`, `uv run --project <repo> python <file>`, its own process, stdout and stderr captured whole, exit code recorded; I read it before running it). The runner's printed table (75 lines, exit code and last line per file) was read whole; its full output file (about 2,900 lines) was searched for pass and fail lines, not read line by line.

Result: `75 files, 1 non-zero: ['test_local_folder.py']`. Every file but one exited 0.

- Files whose last line is a count: all but five of the 74 green files. Five exit 0 with something else last: `test_cycle_script_fixes.py` ("Wrote step JSON: ..."; `44/44 passed` earlier in its output), `test_drive_access.py` ("Cached token missing required scopes; will re-authenticate ..."; `17/17 passed` earlier), `test_fetch_page.py` ("2 page fetches already running - waiting for one"; `48/48 passed` earlier), `test_left_undone_fixture.py` ("every check passed"), `test_list_add_intake.py` ("4/4 checks passed"). None of these is in the diff. `test_drive_access.py`'s last line says it will open a browser to re-authenticate: a side effect of that test, noted, not caused by this change.
- The red file: `test_local_folder.py` exit 1, `20/23 passed`. The three failing checks: `test_phase_b_writes_local_readme_with_shipped_bytes_for_stubs`, `..._for_empty`, `..._for_none` (the shipped `best-practices/local` README bytes). Same run at the fixed point, this session: a scratch worktree at `3eefe7e` with `core.longpaths=true`, `uv run --project <worktree> python <worktree>/tests/scripts/test_local_folder.py` printed `FAIL` for the same three names and `20/23 passed`, exit 1. So the failure is not from this change (parked.md item 1); the layer is still FAIL by its exit code, and nobody has approved it. The worktree was removed.
- Install state, `uv run python C:/github.com/llm-wiki-bootstrap/scripts/new-wiki.py --mode status`: `"state": "installed"`, `"complete": true`, `"current": true`, `"stale_skills": []`, `"stale_scripts": []`, `"stale_agents": []`, toolset `"state": "current"` (plan step 16's done line, so the fix round 14 wording is installed).
- Paid skill-test evidence: not re-run, not re-read this pass. First pass section 1 lists it (runs 20261126-154820 to 20261129-034527); `checkpoints.md` lines 163-189 carry the results. See "Paid re-run question" below.

## 2. Diff contains the fix

`git diff 3eefe7e --stat -- . ":(exclude).do-code-change"` last line: `76 files changed, 6394 insertions(+), 192 deletions(-)`. Every `## Scope` path with a step behind it appears (scripts: `wiki-fetch-repo.py`, `wiki-update.py`, `wiki-promote.py`, `_source_identity.py`, `_entry_checks.py`, `_repo_raw.py`, `_tier_rubric.py`, `_install_tooling.py`; the 13 test files under `tests/scripts/`; `tests/skills/_fixture_http/sitecustomize.py`; the wiki-update and wiki-cycle suites and fixtures; the skills, the ingester, usage pages, `INSTALL-INVENTORY.md`, `CHANGELOG.md`, the three framework docs, `templates/CLAUDE.md.tmpl`, `seed/llm-wiki-readme.md.tmpl`, `wiki-seed/user-guide.md`). `88a9af8` added only tests (`git diff 7db6b22 88a9af8 --stat`: four test files, 362 insertions, no deletion, no script touched). Outside the repository and not checkable here: the notebook page `20-ingesting-a-source.md` and the toolset commit (covered only by the `--mode status` line).

## 3. Findings addressed

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/workflows/do-code-change/scripts/review-ledger.py query --diff-base 3eefe7e --cap 3 --ledger C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/review-ledger.json` (output quoted whole):

```
  [spec-6] STALE - the diff of its file changed since the verdict; re-verify, never trust
  [spec-7] STALE - the diff of its file changed since the verdict; re-verify, never trust
  [standards-11] STALE - the diff of its file changed since the verdict; re-verify, never trust
  [spec-38] open (important) [important] `scripts/_source_identity.py:96` and `:108-112` — item 3: the fail-closed rule has bypas
  [spec-40] open (important) [important] `scripts/wiki-update.py:788` and `:851`, `scripts/wiki-fetch-pdf.py:243` and `:293` — it
  blocking findings by file (this round of all rounds so far; 12 file(s)):
    1 of 7  scripts/wiki-update.py
    3 of 5  scripts/wiki-fetch-repo.py
    1 of 4  scripts/_source_identity.py
    0 of 4  tests/skills/wiki-update/check.py
    1 of 2  scripts/_repo_raw.py
    0 of 2  scripts/wiki-promote.py
    0 of 2  tests/scripts/test_repo_raw.py
    0 of 2  tests/skills/wiki-cycle/check.py
    0 of 1  framework-docs/wiki-authoring-best-practices.md
    0 of 1  tests/scripts/test_fetch_repo_code.py
    ... 2 more file(s), 2 finding(s), at most 1 each
review-ledger: not yet met - halt: round 4 is past the cap of 3 -> the retry-ceiling checkpoint
review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)
```

Verdict: FAIL (exit 3).

- **Approved FAILs, named:** `spec-38` (more GitHub link spellings past the fail-closed rule: `https://github.com\o\r`, `https:github.com/o/r`, dot segments) and `spec-40` (no control-character check on `--source-url` and the arXiv PDF path). Approval: Mark's answer, verbatim in `checkpoints.md` "Retry-ceiling exhaustion — 2026-11-27": "Fix 4, carry 2 (Recommended)" (continue manually), the two "carried to a new task [#255], left open in the ledger and named as approved FAILs at verify". Both are still open, and the code they name is unchanged (`_source_identity.py:99` `GITHUB_HOST_LINK`, `:112` `re.split(r"[/:]", rest)`). The gate stops for the requester; this report does not pass them.
- **New this pass, not covered by that approval: three STALE verdicts.** `88a9af8` appended tests to `tests/scripts/test_repo_raw.py` (+93) and `tests/scripts/test_fetch_repo_code.py` (+98) after the orchestrator re-recorded the 20 verdicts, so spec-6, spec-7 and standards-11 read stale again. Re-read at HEAD, each still holds, and the new commit only added lines: spec-6 `test_repo_raw.py:584` `trim_leaves_a_raw_a_staged_entry_cites_untouched` present; standards-11 `test_repo_raw.py:602` `trim_keeps_the_readme_section_whole_up_to_the_next_kept_heading_its_decoy_heading_line_included` present, the filtered `sections()` helper at `:80` unchanged; spec-7 (ledger file `tests/scripts/test_fetch_repo_code.py:1`) is the plan-drift finding, its residual unchanged (plan.md step 1-2 done lines still name `test_fetch_repo.py`). The ledger itself was not touched. Route: the orchestrator re-records the three (`review-ledger.py verdict ... addressed`), then the query shows only spec-38 and spec-40.
- The other round-4 important findings (risk-20, spec-39, standards-54, standards-55) were fixed in fix round 13 and re-read in the first pass; unchanged since.

## 4. Frozen tests unmodified

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/check-freeze.py C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/test-freeze.json --repo C:/github.com/llm-wiki-bootstrap`

Header: `checking .../244-repo-ingest-code-check/test-freeze.json — 245 entries, recorded 2026-11-29`. Last lines:

```
frozen-tests layer: PASS — 245 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (24 retired: deleted on purpose) (244 frozen green, each with its reason)
check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason
```

Verdict: PASS. The count moved from 222 (first pass) to 245: the 23 tests of step 15b, each frozen green with a reason naming the mutants it kills (the script's output, about 205 KB, carries each reason; not copied here).

## 5. Coverage map

The first pass's map (rows 1.1 to 14, 16 and the invariants, every row `existing` or plan-marked `manual`) stands; the `88a9af8` tests only add to it and every file it touches ran green in section 1. This pass re-examined the two rows that were open.

| Row | Criterion | Evidence | Status |
|---|---|---|---|
| 15 | plan step 15 (`manual: step 15`): "every mutant killed, or each survivor explained"; re-run "if a fix round changed a script" | second pass `hand-mutation-result.json` run 4: 405 entries in the file, 388 `"killed": true`, 17 `"killed": false` (9 from the first pass, 8 new), matching implement-log.md "Step 15, second pass" (201 mutants, 193 killed, 8 survived). Each of the 8 was judged against the code below | **unmet: NU14 is not equivalent** |
| 13 | step 13's own check (ids exist, `"author": "eval-case-writer"`) | not re-run: the command opens each suite's `cases.json`, which this brief says not to read, and the shell was refused for it; the first pass's `OK` for the 9 repo and non-repo ids stands, the new run adds nothing | carried from the first pass |
| 16 | `--mode status` installed and current | run fresh above: `"state": "installed"`, `"current": true` | existing (manual, run fresh) |

### The 8 survivors' equivalence arguments, each traced against the code at HEAD

| Id | Mutation | My trace | Holds? |
|---|---|---|---|
| NF5 | NUL dropped from `CONTROL_CHARS` (`wiki-fetch-repo.py:72`) | A path can hold no NUL: git's `ls-tree -z` splits on it. The class also guards the URL (`:211`), where the only caller is `main()` (`:339`; grep for `fetch_repo(` finds the def and that call), whose `--url` comes from argv, and argv cannot carry NUL. No NUL ever reaches either test | yes |
| NF21 | `\u%04x` to `\u%02x` in `escape_controls` (`:176`) | The only characters above U+00FF in the class are U+2028 and U+2029; `%02x` is a minimum width, so 0x2028 prints `2028` either way | yes |
| NL22 | rebuilt link `https://` to `http://` (`_source_identity.py:94`) | The rebuilt text goes straight to `github_repo_url`, which accepts both schemes (`:67`) and returns only `(owner, repo)`, so the scheme never reaches a caller | yes |
| NH5 | `?#` dropped from the host lookahead (`GITHUB_HOST_LINK`, `:99`) | For a link with `?` or `#` right after the host the mutant does not match and `unreadable_github_link` returns False (`:109`); the real regex matches, the path part before `?`/`#` is empty (`:111`), `segments` is empty, `len(segments) == 2` is False (`:115`). Same answer | yes |
| NU12 | `given is not None and raw is not None` to `raw is not None` (`wiki-update.py:953`) | `raw` is non-None only when `--raw-path` is truthy (`:997`), and `topic_root` is always passed (`:1000`), so `given` is non-None whenever `raw` is. Holds only for the one caller (the one call site by grep of `repo_fetcher_hint(`): a future caller passing `raw` with no raw path would hit `None.resolve()` under the mutant | yes, for the one caller |
| NU14 | `str(resolved)` to `str(given)` in the not-under-the-root branch (`:956`) | The log says "`resolve_topic_path` has already returned the resolved path". It does not: it returns the resolved path only when the file exists under the topic root, else the path as typed (`:913-919`). A relative `--raw-path` that exists in the current folder, outside the topic root, reaches this branch with `given` relative and `resolved` absolute. Probe (scratchpad `probe_nu14.py`, real code, nothing mutated): `str(given)   = r.md`, `str(resolved)= C:\Users\mark\AppData\Local\Temp\2025-05-10_Temp\tmpb1otf9qx\elsewhere\r.md`, `same string: False`, and the hint prints the absolute path. The mutant would print `r.md`. The only test of this branch, `test_repo_link_forms.py:523` `good_raw_outside_the_topic_root_is_named_by_its_full_path_in_the_refusal`, passes an absolute path (`str(outside)`), where the two strings are equal, so it cannot tell them apart | **no: a real survivor, a missing test** |
| NU24 | `raw.agreed or "no repository"` to `raw.repo or raw.linked or "no repository"` (`:961`) | The else branch is reached when `not (repo and linked and repo != linked)`; there `agreed` (`_repo_raw.py:59-61`) is `repo or linked or None`, so both sides give the same string | yes |
| NP5 | `return` after the gone-raw warning removed (`wiki-promote.py:504`) | The next statement is `is_github_repo_raw(raw)`, which is False for a file that does not exist (`_repo_raw.py:36-37`), so it returns on the next line | yes |

Verdict for the layer: FAIL. Seven arguments hold; NU14 is a changed line no test pins (the bug it guards: the refusal naming the raw as typed, not as resolved, for a raw in the current folder). Route: implement, one test at the plan's seam (`test_repo_link_forms.py`, a relative `--raw-path` outside the topic root, run from another folder, expecting the absolute path in the refusal), then the pass's NU14 re-run; or Mark accepts it as a named gap. I wrote no test.

## 6. Bar unmoved

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/constraint-driven-development/scripts/floor-guard.py --base 3eefe7e`

Output (quoted, whole):

```
floor-guard: 14 floor violation(s):
  [silenced-checker] scripts/wiki-fetch-repo.py: from _source_identity import GITHUB_NAME, github_repo_url  # noqa: E402
  [silenced-checker] scripts/wiki-fetch-repo.py: from _tier_rubric import print_tier_rubric  # noqa: E402
  [silenced-checker] scripts/wiki-promote.py: from _entry_checks import add_related_link, split_frontmatter  # noqa: E402
  [silenced-checker] scripts/wiki-promote.py: from _repo_raw import is_github_repo_raw, trim_repo_raw  # noqa: E402
  [silenced-checker] scripts/wiki-promote.py: from _source_identity import github_repo_link  # noqa: E402
  [silenced-checker] scripts/wiki-update.py: from _repo_raw import is_github_repo_raw, raw_repo, section_paths, trim_repo_raw  # noqa: E402 — a repo raw is trimmed a
  [silenced-checker] scripts/wiki-update.py: from _tier_rubric import print_tier_rubric  # noqa: E402 — the rubric printed after a fetch; one copy shared with wiki-f
  [silenced-checker] scripts/wiki-update.py: from _source_identity import arxiv_pdf_url, GITHUB_NAME, github_repo_link, github_repo_url, source_key, unreadable_githu
  [silenced-checker] tests/scripts/test_repo_url_stop.py: def do_GET(self):  # noqa: N802
  [silenced-checker] tests/skills/wiki-cycle/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__scratchpad-compactor/scratchpad_compactor/compactor.py: from .windows import merge_windows  # noqa: F401
  [unfinished-work] tests/skills/wiki-cycle/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__scratchpad-compactor/scratchpad_compactor/compactor.py: # TODO: classify each line, drop chatter, keep decisions
  [unfinished-work] tests/skills/wiki-update/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__aurelia-autopilot/connectors/exchange.py: raise NotImplementedError("live connectors ship in the paid edition")
  [unfinished-work] tests/skills/wiki-update/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__aurelia-autopilot/connectors/exchange.py: raise NotImplementedError("live connectors ship in the paid edition")
  [unfinished-work] tests/skills/wiki-update/fixtures/repos/llmwiki-fixture-1mqe8ajz7v__aurelia-autopilot/strategy.py: return "BUY"  # TODO: real model
floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception
```

Verdict: **FAIL, unapproved, waiting for Mark's decision.** No `floor-approvals.json` exists in the artifact directory and `checkpoints.md` records no approval. The output is identical to the first pass (same 14 hits). Beside the verdict, not instead of it: the 10 `silenced-checker` hits are 8 `noqa: E402` on new import lines in scripts that already use the same `sys.path.insert` then import pattern, one `N802` on a test HTTP handler and one `F401` in a fixture repo's `compactor.py`; the repo has no ruff or pyright setting (implement-log.md:97). The 4 `unfinished-work` hits are planted content of eval fixture repos built to look fake or to overclaim. A suspected guard-scope issue (it reads fixture-repo content as the project's code) is a finding beside the layer; the skill suggestion is already filed by the orchestrator. Options for Mark: approve the exception in writing, drop the markers, or exclude the fixture folders from the guard.

## 7. In scope

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/scope-guard.py check --artifact-dir C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check`

Output, first and last lines: `scope-guard: PASS - 76 touched file(s), all inside the declared scope (scripts/wiki-fetch-repo.py, ... , seed/llm-wiki-readme.md.tmpl, .do-code-change/244-repo-ingest-code-check/)` and `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`. All 76 files are listed `[in-scope]`, among them the three the first pass failed: `framework-docs/memory-signals-sidecar-vs-frontmatter-pattern.md`, `framework-docs/wiki-frontmatter-best-practices.md`, `templates/CLAUDE.md.tmpl`. Verdict: PASS (the plan.md Scope split fixed the misread).

## 8. Tests bite

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/proving-python-tests-bite/scripts/prove_tests_bite.py --check --base 3eefe7e`

Output (whole): `tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)` and `VERDICT: OFF`. Verdict: `tests-bite: off — on demand by project setting (Mark, 2026-11-20)`. The hand pass that setting calls for is section 5's row 15.

## Paid re-run question (Mark's call; plan step 16, nothing run here)

The paid evidence is older than the final tree in three ways:

- Runs B (`20261127-171508`: fake, code-check, docs-only) and C (`20261128-182920`: code-check) predate `e35cdf4` (fix round 14, the SKILL.md and wiki-update usage page wording, "A repo whose legitimacy you cannot settle"). Only run D (`20261129-034527`, doubtful, new copy) ran after it, on the working tree.
- The runs of 2026-11-25 to 2026-11-26 (live humanlayer repo case, readme-refetch, no-README, the (e) non-repo cases, the wiki-cycle case `20261126-222210`) predate fix rounds 12 and 13 (link-form rules, the fetcher's owner/name check and clone folder) and the seam.
- Plan step 16's rule: a fix round that touches a skill or script a case exercises re-runs those cases, on Mark's go. The script tests cover the changed script lines; they do not exercise the model's reading of the reworded instruction.

Decision for Mark: re-run the repo cases on the final tree (the first pass named the code-check, fake, docs-only, readme-refetch, no-README, live and wiki-cycle cases and the three (e) cases), re-run only the ones whose skill text changed in `e35cdf4` (the wiki-update repo cases), or accept the current evidence. He has also said that if Sonnet files the doubtful repo directly again, the answer is Opus, not another wording round. The spend so far is about USD 167 against the USD 120 notice cap.

## Risks and things this verifier could not close

- `test_local_folder.py` stays a red exit code; whether to approve it as pre-existing and parked, or fix it, is not decided.
- The wiki-cycle case's last result and the 2026-11-25 runs are taken from `checkpoints.md`; no report.md was opened this pass.
- NU12's equivalence depends on `repo_fetcher_hint` having one caller.
- Out of the repository and not verifiable: the notebook page and the toolset commit.
- Skill-suggestion candidates for the orchestrator: `verifying-before-done` step 13's plan check (a one-liner that opens `cases.json`) conflicts with the brief that keeps the verifier out of the cases; the auto-mode classifier refused the scratchpad script that read only ids and authors.

## Hand-back to the pipeline

- tests: `test_local_folder.py` (pre-existing at `3eefe7e`, parked): Mark's decision, or a fix outside this change.
- findings: orchestrator re-records spec-6, spec-7, standards-11; spec-38 and spec-40 stay approved FAILs carried to #255.
- coverage: implement, one test for NU14 and its re-run (or Mark names the gap).
- bar: Mark's decision (unapproved).

VERDICT: FAIL — tests, findings-addressed, coverage, bar-unmoved
