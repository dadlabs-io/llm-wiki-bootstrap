# Verification, second run: 312-promote-holds-unparsed-frontmatter — 2026-12-30

Fixed point ad2a6312d2b326050a092d7fab269a11a534b58a, HEAD 5411a8a, branch main, working tree clean before this file was written.
Since the first run (6955c79) no script changed: `git diff --stat 6955c79 HEAD`, `.do-code-change/` left out, lists only `agents/wiki-ingester/wiki-seed/wiki-ingester.md` and `tests/scripts/test_frontmatter_hold.py`.

## Layers

tests: PASS — 76 test files run in this session, each as `uv run python tests/scripts/<name>.py`, all exit 0 with no failed check; test_frontmatter_hold 33/33, test_search_mode 83/83, test_refresh_prunes 11/11 (list below)
diff-contains-fix: PASS — `git diff ad2a631 --stat` lists all 16 files of plan.md's `## Scope`, all committed at HEAD; `git status --short` printed nothing
findings-addressed: PASS — review-ledger.py query --cap 3 exit 0, "review-ledger: met - no open blocking item, every verdict current (0 closed, 10 non-blocking), 3 round(s)"
frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 2 entries checked (+ 949 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (446 frozen green, each with its reason)"
coverage: PASS — 21 rows below: 19 `existing`, 2 `manual` (rows 10 and 13, both marked manual in `## Testing Decisions`, both checks done), none `proposed` or `none`
bar-unmoved: PASS — floor-guard.py exit 0, "floor-guard: clean (356 added, 52 removed lines checked)"
in-scope: PASS — scope-guard.py check exit 0, "scope-guard: PASS - 15 touched file(s), all inside the declared scope"
tests-bite: off — on demand by project setting (Mark, 2026-11-20); prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"
docs: PASS — compare exit 0, "scope-guard: PASS - 16 file(s) changed or created since ad2a6312d2b3, every one named by the plan, and every literal path it names changed"; names exit 0, "docs-check: PASS - no doc names a removed or renamed name; 29 pages flagged for the reader in docs-flagged.md"; reader: 29 rows, no `no`, and its sha f72192187c311a4a5a21651fb38089d9166d68c2 equals `git log -1 --format=%H -- . ':!.do-code-change'`, run last before this file was written

## Coverage map

Tests are in `tests/scripts/`; "hold" is test_frontmatter_hold.py. `existing` means the assertion was read and the test run in this session.

| # | Step | Rule, with its negative case | Test that pins it | Status |
|---|---|---|---|---|
| 1 | 1 | Of two staged entries, `--auto` promotes the good one | hold: "--auto: the good entry is promoted" | existing |
| 2 | 1 | An entry with only a WARNING is promoted | hold: "--auto: an entry with only a WARNING is promoted" | existing |
| 3 | 1 | `--check` exits 1 and names the badly titled entry with `frontmatter-yaml-parse` | hold: "... is named with frontmatter-yaml-parse" and "two of the four would be held back"; "--check: exit 1" alone would also be met by the bad-sidecar entry in the batch | existing |
| 4 | 1 | `--auto` exits 4; the held line says to correct the entry's frontmatter, never "fix the sidecar" | hold: "--auto: exit 4" and the two held-line checks; exit 4 on this entry alone: "--review: exit 4" | existing |
| 5 | 1 | The held entry and its sidecar stay staged, and nothing of it is in the wiki | hold: "still staged", "nothing of the held entry is in the wiki" | existing |
| 6 | 1 | `--review` holds it without asking about it | hold: "--review: the entry is held, not asked about" | existing |
| 7 | 1 | Once corrected, `--check` exits 0 and `--auto` promotes it | hold: the two "corrected title" checks | existing |
| 8 | 1 | A sidecar that is not valid JSON is still held, and its line still says "fix the sidecar" | hold: the two "invalid sidecar" checks | existing |
| 9 | 1 | The help text and the docstring name the new reason | hold: "--help names the frontmatter", "the docstring names the new reason" | existing |
| 10 | 2 | The held-entries section, the three other texts, the Don't line, the exit-0 sentences and each `## Docs` entry agree with step 1's tests | manual (Testing Decisions): the diff of the shipped texts and notebook commits 1f22b72, 0e60c09 and c3c4f15 read against step 1's assertions; no contradiction found | manual, done |
| 11 | 3 | `frontmatter_errors`: an ERROR gives `<code>: <detail>` | hold: "frontmatter_errors: an ERROR gives '<code>: <detail>'" (whole list, `==`) | existing |
| 12 | 3 | `frontmatter_errors`: a WARNING gives nothing, clean text gives an empty list | hold: the other two "frontmatter_errors" checks | existing |
| 13 | 3 | The error-list expression stands in `scripts/` once | manual (Testing Decisions): `grep -rnE "for .* in check_frontmatter_loadable\(\|== .ERROR." scripts --include=*.py`. One hit builds the error list, `_entry_checks.py:219`; the other two, `wiki-lint-mechanical.py:211` and `:775`, are the lint's own loops, which do not filter on ERROR and are out of the plan's scope | manual, done |
| 14 | 3 | Filing: an entry wiki-update refuses is still refused with the same text | hold: "filing: unparseable frontmatter is refused with today's text", "nothing of the refused entry is written" | existing |
| 15 | 3 | Re-gate: the error is still listed with the same text | hold: "re-gate: the frontmatter error is listed with today's text" | existing |
| 16 | 3 | Installer: a broken **skill** is still refused with the same text | hold: "the broken skill and agent are refused with today's errors" (whole list, `==`), "the refusal line is today's" | existing |
| 17 | 3 | Installer: a broken **agent** is still refused with the same text | hold: the same whole-list check, "the broken agent has its own refusal entry", "the agent's refusal line is today's"; the code is the agents' own call, `_install_tooling.py:929` | existing |
| 18 | 3 | The installer's GPU-check fallback reports no GPU and why | test_search_mode: test_gpu_check_that_cannot_be_imported_reports_no_gpu | existing |
| 19 | Invariant | A bad sidecar is still held with its present hint | hold: "invalid sidecar" checks and "an entry with both faults shows the sidecar's" | existing |
| 20 | Invariant | An uncorrected checker `fix` is still held with its present hint | test_checker_hold: "--auto: exit 4 (held)", "the held line says how to release it (checker-corrected)" | existing |
| 21 | Invariant | An unsure repo entry is still held until the user's yes | test_unsure_hold: "auto_exits_4_holding_an_unsure_entry...", "auto_promotes_an_unsure_entry_once_its_yes_is_recorded" | existing |

finish: step 2 — checked by the finish (`install-wiki.ps1 -RefreshOnly`, `new-wiki.py --mode status` saying installed and current, and the commit of `notebooks/global-toolset` in project-notebooks)

## Evidence and disclosures

- **Row 13's manual mark came after the first run failed on it.** The orchestrator added the `manual:` line to `## Testing Decisions` (checkpoints.md, "Verify, first run"); the record does not show it was put to Mark. The search itself was run in this session.
- **Same refusal texts (rows 14 to 17).** The tests assert the literal text. The diff shows the `<code>: <detail>` expression moved into `frontmatter_errors` unchanged, and the installer's refusal line, shared by skills and agents, untouched. No test was run at the fixed point in this session.
- **Findings.** No critical or important finding in any of the three rounds, so none was there to re-read. Open, all suggestion or nit: standards-2, standards-4, standards-5, standards-6, standards-7, spec-2. standards-6 is duplicated code in the new installer checks of test_frontmatter_hold.py; checkpoints.md records it left open and does not say Mark was told.
- **Frozen green in this run's file, both entries.** test_frontmatter_hold: "the installer already refuses a broken agent, so it cannot fail first; bite shown on a copy: the agent's _frontmatter_ok call replaced by 'if not True:' gives 30/33 (the list check and both agent checks FAIL), unmutated copy 33/33" (the developer's mutant, not re-run here). test_gpu_check_that_cannot_be_imported_reports_no_gpu: "a stricter form of a check already seen red; its bite shown by the GPU mutants in implement-log.md". The other 444 belong to earlier changes.
- **In-scope lists 15 files, compare 16.** The one more is `skills/wiki-promote/wiki-seed/wiki-promote.md`, last changed in the docs commit 75eb06d, which is the baseline's own HEAD.
- **Docs.** Notebook commit 0e60c09 has no slug in its subject, so compare cannot see it; both pages it touches are in `## Docs`. docs-reader.md's rows are the readers' claims: three very large pages were read there in part, and 25 rows were read at 6cf0a7e; `git diff --stat 6cf0a7e f721921` lists only the ingest agent's usage page and test_frontmatter_hold.py.

## Tests run

The hold, the promote path and the changed tests: frontmatter_hold 33/33, checker_hold 12/12, unsure_hold 36/36, promote_backlinks 14/14, folder_readme 11/11, repo_trim_wiring 32/32, related_section 9/9, cycle_script_fixes 44/44, refresh_prunes 11/11, search_mode 83/83.

Name one of the four scripts, or new-wiki.py: global_toolset 91/91, install_incomplete 25/25, install_manifest 23/23, arxiv_abs 20/20, completeness 26/26, cycle_scope 340/340, dedup_content 15/15, fetcher_link_checks 71/71, fetch_only_reuse 11/11, fetch_pdf_columns 4/4, fetch_repo_rubric 12/12, frontmatter_parser 21/21, git_hooks_optin 17/17, html_markdown 13/13, link_problem 209/209, living_body_checks 10/10, local_folder 23/23, not_checked 23/23, promote_setting 14/14, quote_check 40/40, quote_page_breaks 56/56, quote_pieces 11/11, repo_link_forms 116/116, repo_raw 61/61, repo_url_stop 86/86, seeded_gold_files 51/51, seeded_local_files 324/324, self_source_url 4/4, source_identity 30/30, standalone 40/40, tooling_env 20/20, tooling_state_seam 23/23, transcribe 29/29, wiki_cycle_nothing_outside "0 failed", wiki_update_fixture_repos 33/33, wiki_update_gap_words "every check passed", wiki_upgrade 5/5.

Reach them through another script, or neighbours (the first run's grouping): attach_pdfs 56/56, backlink_blocks 106/106, claims_corroborate 28/28, design_drift 15/15, fetch_repo 27/27, fetch_repo_code 142/142, hub_tag 12/12, left_undone_fixture "every check passed", link_gaps 21/21, lint_spec_values 11/11, list_add_intake 4/4, qmd_launcher 5/5, renamed_terms 18/18, review_page 150/150, review_page_browser 131/131, skill_runner 78/78, stale_pending 15/15, synthesis_scope 9/9, task_cards 346/346, utf8_output 16/16, wiki_cycle_narrow_modes 62/62, wiki_cycle_stand_in_cases 127/127, wiki_cycle_talk_cases 72/72, wiki_triage 67/67, fetch_page 48/48, gmail_fetch 43/43, dequeue_intake 10/10, feeds 51/51, unknown_notebook 12/12.

left_undone_fixture marks some of its checks `NEEDS-PAID-SESSION`: those did not run.

Not run: artifact_stand_in, drive_access, drive_files, fetch_tweet, fetch_youtube_429, git_hooks, git_hooks_dcc, git_hooks_harness, gmail_api_errors, raw_parts, session_start_no_wrapup, skill_suggestions, trajectory (a search of the 13 found none naming the four scripts or new-wiki.py), and replay_wiki_update_gap_words.py, which is a replay and not a test.

VERDICT: PASS
