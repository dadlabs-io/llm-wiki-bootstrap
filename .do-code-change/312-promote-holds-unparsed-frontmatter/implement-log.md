# Implement log: 312-promote-holds-unparsed-frontmatter

## Steps
- Step 1: red 8/20 (before any script edit), green 20/20; 23/23 after three checks added from the mutation pass (re-frozen with its reason).
- Step 2: wording in `skills/wiki-promote`, `skills/wiki-cycle`, `skills/wiki-update` SKILL.md and `agents/wiki-ingester/AGENT.md`. The committed docs were read against what was built (the changed passages; CHANGELOG.md whole): no mismatch found.
- Not done, by instruction: `install-wiki.ps1 -RefreshOnly`, the `--mode status` check, the toolset commit.

## Existing tests (before the three checks were added; the script is unchanged since)
checker_hold 12/12, unsure_hold 36/36, promote_backlinks 14/14, folder_readme 11/11, repo_trim_wiring 32/32, related_section 9/9, cycle_script_fixes 44/44.

## Hand mutation pass on scripts/wiki-promote.py (scripts/ and tests/scripts/ copied to the session scratchpad; the repo was not mutated)
Each mutant ran against test_frontmatter_hold, test_checker_hold, test_unsure_hold, in that order, stopping at the first failure.

First pass (20 checks): M10 and M16 survived; M15 was killed only because its planted held line was fake. M19 survived; M20 was not read before the second pass replaced it.

Second pass, final test (23 checks; baselines 23/23, 12/12, 36/36). Every kill is by test_frontmatter_hold.

| id | mutant | result |
|---|---|---|
| M0 | canary, unchanged line: exit 4 -> 0 | killed |
| M1 | severity filter inverted | killed |
| M2 | severity filter removed | killed |
| M3 | never a problem | killed |
| M4 | always a problem | killed |
| M5 | join `; ` -> `, ` | killed |
| M6 | code dropped | killed |
| M7 | detail dropped | killed |
| M8 | reason wording | killed |
| M9 | --check does not ask | killed |
| M10 | --check: frontmatter wins over sidecar | killed |
| M11 | promote loop does not ask | killed |
| M12 | frontmatter hint says "fix the sidecar" | killed |
| M13 | promote loop: frontmatter wins over sidecar | killed |
| M14 | held row not recorded | killed |
| M15 | hold applied ahead of --reject-all | killed |
| M16 | hold moved after the unsure hold | killed |
| M17 | --check help clause removed | killed |
| M18 | docstring: new paragraph removed | killed |
| M19 | docstring: --check mode clause removed | SURVIVED |
| M20 | docstring: exit 4 line back to the sidecar wording | SURVIVED |

M19 and M20 change docstring prose only, no behaviour. The plan's "docstring names the new reason" is pinned by M18's paragraph. No check was added for them.
The unchanged `fix = "" if "checker" in problem` line (re-placed by the edit, not changed) and the import got no mutant.

## Fix round 1
- Pins on the three callers' refusal texts appended to test_frontmatter_hold: 28/28 on the old code. Then the checks on `frontmatter_errors` against a stub: 28/31 (the three new ones, NotImplementedError), green 31/31.
- GPU fallback: test_search_mode 82/83 (NameError), green 83/83.
- Hand mutation pass on copies (scripts/, tests/scripts/, skills/, agents/ and the environment files copied to a temp folder; the repo was not mutated). Baselines test_frontmatter_hold 31/31, test_search_mode 83/83. All killed:

| id | mutant | killed by |
|---|---|---|
| M0 | canary: an ERROR code renamed in the check | frontmatter_hold |
| M1 | severity filter removed | frontmatter_hold |
| M2 | severity filter inverted | frontmatter_hold |
| M3 | code dropped | frontmatter_hold |
| M4 | detail dropped | frontmatter_hold |
| M5 | `frontmatter_errors` always empty | frontmatter_hold |
| M6 | wiki-promote does not call it | frontmatter_hold |
| M7 | wiki-update filing does not call it | frontmatter_hold |
| M8 | wiki-update re-gate does not call it | frontmatter_hold |
| M9 | installer does not call it | frontmatter_hold |
| M10 | installer's loader asks for a wrong name | frontmatter_hold |
| M11 | GPU fallback reads `e` again | search_mode |
| M12 | GPU fallback drops the error text | search_mode |
| M13 | GPU fallback reports a GPU | search_mode |

On the first pass M2 and M5 were killed only by an IndexError in the new check; the check now compares the whole list (re-frozen with its reason) and both fail by name.

## Tests, fix round 1 (each `uv run python tests/scripts/<name>.py`, all exit 0)
The eight wiki-promote tests: frontmatter_hold 31/31, checker_hold 12/12, unsure_hold 36/36, promote_backlinks 14/14, folder_readme 11/11, repo_trim_wiring 32/32, related_section 9/9, cycle_script_fixes 44/44.
The others: quote_check 40/40, refresh_prunes 11/11, search_mode 83/83, global_toolset 91/91, arxiv_abs 20/20, completeness 26/26, cycle_scope 340/340, dedup_content 15/15, fetch_only_reuse 11/11, fetch_pdf_columns 4/4, fetch_repo_rubric 12/12, fetcher_link_checks 71/71, frontmatter_parser 21/21, git_hooks_optin 17/17, html_markdown 13/13, install_incomplete 25/25, install_manifest 23/23, link_problem 209/209, living_body_checks 10/10, local_folder 23/23, not_checked 23/23, promote_setting 14/14, quote_page_breaks 56/56, quote_pieces 11/11, repo_link_forms 116/116, repo_raw 61/61, repo_url_stop 86/86, seeded_gold_files 51/51, seeded_local_files 324/324, self_source_url 4/4, source_identity 30/30, tooling_env 20/20, tooling_state_seam 23/23, transcribe 29/29, standalone 40/40, wiki_upgrade 5/5, wiki_update_fixture_repos 33/33, fetch_repo 27/27, fetch_repo_code 142/142, lint_spec_values 11/11, link_gaps 21/21, claims_corroborate 28/28, backlink_blocks 106/106, hub_tag 12/12, renamed_terms 18/18, stale_pending 15/15, utf8_output 16/16, wiki_cycle_talk_cases 72/72, wiki_cycle_stand_in_cases 127/127, wiki_cycle_nothing_outside "0 failed", wiki_cycle_narrow_modes 62/62, skill_runner 78/78, review_page 150/150, task_cards 346/346, left_undone_fixture "every check passed", qmd_launcher 5/5, fetch_page 48/48, design_drift 15/15, gmail_fetch 43/43, synthesis_scope 9/9, fetch_youtube_429 8/8, feeds 51/51, list_add_intake "4/4 checks passed", gmail_api_errors 16/16, dequeue_intake 10/10, wiki_triage 67/67, attach_pdfs 56/56, unknown_notebook 12/12, trajectory 9/9.
No failure, so nothing was compared at b6211d2.

## Pre-review fix (no logic change, mutation pass not rerun)
Date removed from the test's docstring (re-frozen with its reason); the four `# noqa: E402` markers in the first import block, the unused `timezone` and `default_vault` imports and one placeholder-less f-string removed from scripts/wiki-promote.py.

## Fix round 2 (verify row 17)
- The installer section of test_frontmatter_hold also breaks one shipped agent's AGENT.md (`TRAVEL_AGENTS[0]`): 33/33 on the unchanged code, so it was frozen green.
- One hand mutant on a copy in the session scratchpad (baseline 33/33):

| id | mutant | result |
|---|---|---|
| R2-M1 | agent's call `if not _frontmatter_ok(f"agent {agent}", agent_md):` replaced by `if not True:` | killed: 30/33, the list check and both agent checks FAIL; the skill's refusal-line check passes |
