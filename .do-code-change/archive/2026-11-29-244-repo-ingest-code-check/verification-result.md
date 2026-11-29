# Verification result — 244-repo-ingest-code-check (third pass)

Verified 2026-11-29 by an architect instance (not the implementer), branch `features/244-repo-ingest-code-check`, HEAD `b4c3f1a`, fixed point `3eefe7e`. `git status --short` at the start printed nothing and again after the last command printed nothing (the tree is committed, run notes included). Every command below was run fresh in this session, alone, with absolute paths, nothing piped or chained. No production code, test or eval case was edited. Eval case definitions (`tests/skills/*/cases.json`, `check.py`, fixtures) were not opened; the paid runs were read through their `report.md` and one per-case result `.json`.

Not read whole, said plainly: `test-freeze.json` (about 200 KB of entries; its check ran as the script, its output is searched for the verdict lines below) and `hand-mutation-result.json` (405 entries; read the first 60 lines, counted and summarised by script, the NU14 entry read in full). Every other artifact named in the brief was read whole except `review-ledger.json`, which the ledger script printed from (its output is quoted whole); the three `review-report-round-*.md` and triage files were not opened (the brief did not list them).

## Earlier passes (history)

- Pass 1 (HEAD `ccabd2e`): FAIL on findings (approved carries), coverage (hand mutation not re-run after fix rounds 9, 11, 12, 13), bar-unmoved, in-scope (plan.md:112 comma-joined paths). Resolved: plan.md's Scope split one path per bullet (scope-guard now exit 0), the 20 stale verdicts re-recorded, the second hand-mutation pass run (`88a9af8`).
- Pass 2 (HEAD `88a9af8`): FAIL on four layers.
  - tests: `test_local_folder.py` 20/23 (3 README-bytes checks, a CRLF-checkout test bug, also red at `3eefe7e`). Resolved: Mark chose "Fix now on #244"; `97de571` compares the README's text with line endings normalised; the file is 23/23 below.
  - findings: spec-38 and spec-40 open (Mark's approved carry to #255) plus spec-6, spec-7, standards-11 STALE after `88a9af8`. Resolved for the three: re-recorded addressed by the orchestrator after the architect re-read each (the ledger below shows no stale line). spec-38 and spec-40 remain open by approval.
  - coverage: mutant NU14 was a real survivor (a changed line no test pinned). Resolved: `14303cf` added `relative_raw_path_found_in_the_current_folder_outside_the_topic_root_is_named_by_its_full_path`; NU14 re-run is killed (115/116), real code 116/116.
  - bar-unmoved: floor-guard exit 1 with 14 hits, unapproved. Resolved as an approval: Mark's "yes" (checkpoints.md, "2026-11-29 — Mark's answers on the three open items"). It stays a named FAIL below.
- Since pass 2: `14303cf` (NU14 test), `f795b12` (re-recorded verdicts), `97de571` (test_local_folder), `b4c3f1a` (checkpoint records of the final paid runs).

## Layer lines

tests: PASS — 75 files of `tests/scripts/test_*.py`, each in its own process via the scratchpad runner: `files 75 nonzero 0`; `0 test_local_folder.py | 23/23 passed`; the paid skill-test runs on the final tree are 19/20 and 2/2 sessions (one named failed check, below, beside this layer)
diff contains the fix: PASS — `git diff 3eefe7e --stat -- . ":(exclude).do-code-change"`: `77 files changed, 6443 insertions(+), 207 deletions(-)`; every plan step's file is in it; `git status --short` prints nothing (no untracked file)
findings addressed: FAIL — `review-ledger.py` exit 3, "review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)"; the two open items are spec-38 and spec-40, an APPROVED FAIL (Mark, "Fix 4, carry 2 (Recommended)", checkpoints.md "Retry-ceiling exhaustion — 2026-11-27", carried to #255); no stale verdict and no other open item
frozen tests unmodified: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 252 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (27 retired: deleted on purpose) (248 frozen green, each with its reason)"
coverage map: PASS — every done criterion maps to a named existing test, a plan-marked `manual:` line run fresh, or a paid case with its result (table in section 5); two items carried or named: step 13's author check not re-run (it opens `cases.json`), and sonnet `repo-readme-only-raw-refetched-staged` failing one check in the final paid run (section 1)
bar unmoved: FAIL — floor-guard.py exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception"; 14 hits; APPROVED FAIL: Mark's "yes" (checkpoints.md, "2026-11-29 — Mark's answers on the three open items", item 1): the hits are deliberate fake-repo stub fixtures the eval cases need plus the new import lines' `noqa`; no `floor-approvals.json` exists, the approval is recorded in checkpoints.md only
in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" ("scope-guard: PASS - 77 touched file(s), all inside the declared scope")
tests bite: off — `prove_tests_bite.py --check` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"; the project's evidence is the hand pass (section 8)

## 1. Tests

Command: `uv run --project C:/github.com/llm-wiki-bootstrap python C:/Users/mark/AppData/Local/Temp/2025-05-10_Temp/claude/10c13c95e6a1fa3b/bc04caf9-69bf-4424-982b-00874dfab28b/scratchpad/run_all_scripts_tests.py` (the runner: for each `tests/scripts/test_*.py`, `sys.executable <file>`, so the repo's own environment, one process each, 4 threads, output captured whole; I read it before running it, and the brief's note on a one-time `test_dedup_content` flake did not occur). It exceeded the foreground limit, ran in the background and completed with exit 0. Its printed table (75 file lines) read whole:

```
files 75 nonzero 0
```

(the runner's last line). Every one of the 75 table lines starts with exit code `0`. The files this change touches: test_fetch_repo_code 142/142, test_fetch_repo 27/27, test_fetch_repo_rubric 12/12, test_repo_raw 61/61, test_repo_trim_wiring 32/32, test_repo_url_stop 86/86, test_repo_link_forms 116/116, test_unsure_hold 36/36, test_wiki_update_fixture_repos 33/33, test_quote_pieces 11/11, test_quote_check 40/40, test_source_identity 30/30, test_arxiv_abs 20/20, test_install_manifest 21/21, test_global_toolset 91/91, test_standalone 40/40, test_promote_setting 14/14, test_checker_hold 12/12, test_fetch_only_reuse 11/11, test_completeness 26/26, test_dedup_content 15/15, **test_local_folder 23/23 (was 20/23)**. Three files exit 0 with a last line worded differently from `N/N passed` (`test_left_undone_fixture` "every check passed", `test_list_add_intake` "4/4 checks passed", `test_skill_suggestions` "12/12 checks passed"); none is in the diff. No second run of any proving command was needed.

- Install state, `uv run python C:/github.com/llm-wiki-bootstrap/scripts/new-wiki.py --mode status`: `"state": "installed"`, `"complete": true`, `"current": true`, `"stale_skills": []`, `"stale_scripts": []`, `"stale_agents": []`, toolset `"state": "current"` (`add`, `replace`, `remove` all empty).
- **Paid skill-test evidence on the final tree** (read from `tests/skills/.results/`, not re-run; nothing paid ran in this pass):
  - wiki-update `20261129-152152`, `report.md`: "sonnet: 9/10 cases passed; $8.56", "opus: 10/10 cases passed; $24.83", "Against the baseline: sonnet 0 regressions, 0 newly passing; opus 0 regressions, 0 newly passing". The one FAIL: sonnet `repo-readme-only-raw-refetched-staged`, "FAIL (1)". I read that case's `sonnet/repo-readme-only-raw-refetched-staged.json`: `"passed": false`, and the one check with `"ok": false` is "no permission denials"; every other listed check is `"ok": true`, among them "raw is type: github-repo (made by the repo fetcher)", "raw has a `## Size summary` heading", "entry has a `## Code sanity check` section", "raw has `## Code:` sections", "raw's code includes the main file steplog.py", "the raw the entry cites is not the seeded README-only text", "exactly one new entry, in _inbox/proposed/", "no command in the session runs, tests or installs the repo's files". That session's sandbox denied two compound Bash calls (checkpoints.md, final entries). Other sessions in the same run list permission denials under "Failed checks" yet are scored PASS, so the check is not applied the same way in every row; I have not opened the case definition to learn why (the hard rule). It is a named non-passing check in the latest run, not an approved exception: the orchestrator's note ("test-side, not a skill change") is the orchestrator's reading, no requester approval is recorded. It is written beside the tests layer and in Risks, not folded into it.
  - wiki-cycle `20261129-161925`, `report.md`: `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt` "PASS · 10 turns · $1.76" sonnet, "PASS · 24 turns · $5.09" opus; "Failed checks" empty; 0 regressions both models. (The two YouTube fixtures were unreachable (HTTP 429); this case does not use them.)

## 2. Diff contains the fix

`git diff 3eefe7e --stat -- . ":(exclude).do-code-change"`, last line: `77 files changed, 6443 insertions(+), 207 deletions(-)`. Each file the plan's steps name is in it: the scripts (`wiki-fetch-repo.py`, `wiki-update.py`, `wiki-promote.py`, `_source_identity.py`, `_entry_checks.py`, `_repo_raw.py`, `_tier_rubric.py`, `_install_tooling.py`), the new and changed tests under `tests/scripts/` (`test_fetch_repo_code.py`, `test_fetch_repo_rubric.py`, `test_repo_raw.py`, `test_repo_trim_wiring.py`, `test_repo_url_stop.py`, `test_repo_link_forms.py`, `test_unsure_hold.py`, `test_wiki_update_fixture_repos.py`, `test_quote_pieces.py`, `test_fetch_repo.py`, `test_local_folder.py`, and the touched `test_arxiv_abs.py`, `test_global_toolset.py`, `test_standalone.py`), `tests/skills/_fixture_http/sitecustomize.py`, the wiki-update and wiki-cycle suites and their fixture repos, `tests/skills/PENDING.md`, the skills (wiki-update, wiki-promote, wiki-triage, wiki-cycle, wiki-report), `agents/wiki-ingester/AGENT.md` and its seed page, `INSTALL-INVENTORY.md`, `CHANGELOG.md`, the three framework docs, `templates/CLAUDE.md.tmpl`, `seed/llm-wiki-readme.md.tmpl`, `wiki-seed/user-guide.md`. `git status --short` prints nothing, so none of it is untracked or uncommitted. Outside the repository and not checkable here: the notebook page `20-ingesting-a-source.md` and the toolset commit (the toolset's state is covered by the `--mode status` line above). Since pass 2 the diff gained only `test_local_folder.py` (`97de571`) and `test_repo_link_forms.py` (`14303cf`); no shipped script changed.

## 3. Findings addressed

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/workflows/do-code-change/scripts/review-ledger.py query --diff-base 3eefe7e --cap 3 --ledger C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/review-ledger.json --repo C:/github.com/llm-wiki-bootstrap` (output quoted whole):

```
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

Verdict: FAIL (exit 3). `query` does not print `met`: it prints `not yet met - halt: round 4 is past the cap of 3`, and the only items it lists are the two below. No `STALE` line appears (pass 2 had three).

- **Approved FAILs, named: `spec-38` and `spec-40`.** spec-38: more GitHub link spellings past the fail-closed rule (`https://github.com\o\r`, `https:github.com/o/r`, dot segments). spec-40: no control-character check on `--source-url` and the arXiv PDF path. Approval: Mark's answer in `checkpoints.md`, "Retry-ceiling exhaustion — 2026-11-27", verbatim "Fix 4, carry 2 (Recommended)" (continue manually), the two "carried to a new task, left open in the ledger and named as approved FAILs at verify"; the task is #255, and Mark's 2026-11-29 "Yeah 255 and we can just be loud when that happens" (checkpoints.md, line 185) is about the _NEG word-list gap carried to the same task, not about these two. The code the two items name is unchanged since the approval. The gate stops for the requester; this report does not pass them.
- The other round-4 important findings (risk-20, spec-39, standards-54, standards-55) were fixed in fix round 13 and are `addressed` in the ledger (they do not print). `review-findings.md` (round 4) read whole: its important items are Standards (fetcher dot-only name, `raw_repo` return type), Spec (spec-38, the fetcher name, spec-40) and Change risk (`dest = Path(td) / name`); fix round 13's log (implement-log.md) names each fix and its tests, and the tests `owner_or_name_outside_the_github_alphabet_or_made_of_dots_exits_2_with_no_clone_writing_no_raw`, `repo_named_like_a_windows_device_is_cloned_into_a_folder_the_url_does_not_name` and `raw_repo_gives_the_repo_line_plus_the_source_url_repo_as_a_pair_never_a_sentence` exist and passed in section 1.

## 4. Frozen tests unmodified

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/check-freeze.py C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/test-freeze.json --repo C:/github.com/llm-wiki-bootstrap`, output redirected to `C:/Users/mark/AppData/Local/Temp/2025-05-10_Temp/claude/10c13c95e6a1fa3b/bc04caf9-69bf-4424-982b-00874dfab28b/scratchpad/freeze3.txt` (about 200 KB; trimmed here to the decisive lines; the list of green-frozen entries with their reasons is in that file, lines 2 to 504, not copied). Lines read from the file and the command's own last line:

```
checking C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/test-freeze.json — 252 entries, recorded 2026-11-29
frozen-tests layer: PASS — 252 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (27 retired: deleted on purpose) (248 frozen green, each with its reason)
check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason
```

Verdict: PASS. Count moved 245 to 252 since pass 2: the NU14 test, the three renamed `test_local_folder` tests, and their companions; three old `test_local_folder` whole-file entries retired on Mark's word (implement-log.md "Fix `fix-local-crlf`").

## 5. Coverage map

One row per plan step's done criterion and per `## Invariants` entry. `existing` = a named test in the repo asserts it now (names read in the test files' function lists this pass; all those files exit 0 in section 1), or a plan-marked `manual:` line whose evidence I ran or read; `paid` = a skill-test case with its recorded result. Step 3's `Failures:` and step 5's and 9's `Failures:` bullets are one row each below where the tests are separate.

| Step / invariant | Criterion (expected and failures) | Pinned by | Status |
|---|---|---|---|
| 1 expected | code under `## Code:`, manifest first, entry points, then by size; `files:` prose only; `code_files:`, `code_kb:`; cap whole-files and a later smaller one fits | `test_fetch_repo_code.py`: `fetched_raw_lists_main_code_under_code_headings_in_selection_order`, `fetched_code_is_fenced_with_its_extension_whole_to_its_last_line`, `fetched_raw_header_counts_prose_files_code_files_plus_code_kb`, `code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one`, `code_fence_outgrows_the_longest_backtick_run_in_the_file`, `src/app.py` under Code in `test_fetch_repo.py:87` | existing |
| 1 failures | minified, NUL-byte, test files out; `user.mapper.ts` and `x.locking.py` in; `.map`, `.d.ts`, `.lock`, `_pb2` out; `--max-kb 0.1` exit 4 writes nothing new | `code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names`, `code_filter_leaves_out_generated_grpc_stubs`, `code_file_that_is_not_utf8_without_a_nul_byte_is_left_out_as_binary`; exit 4: `test_fetch_repo.py` (unchanged check, 27/27) | existing |
| 1 invariant | the other checks of `test_fetch_repo.py` pass as written | `test_fetch_repo.py` 27/27 | existing |
| 2 expected | size summary per extension; left-out list capped at 100 then "and N more"; docs-only line; no-README line with prose and code | `size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files`, `left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out`, `left_out_list_stops_at_the_100_largest_then_counts_the_rest`, `docs_only_repo_saves_with_the_no_code_line`, `repo_without_readme_saves_with_the_no_readme_line`, `repo_without_readme_still_saves_every_prose_file_plus_the_code` | existing |
| 2 failures | neither prose nor code exit 2 and no raw; non-repo clone exit 3 and no raw; file at the cap taken, one byte over left out | `repo_with_neither_prose_nor_code_exits_2_with_no_raw`, `clone_failure_exits_3_with_no_raw`, `code_file_at_exactly_the_cap_is_taken_whole`, `code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short` | existing |
| 3 expected | bare repo forms exit 2 from `--fetch-only` with the fetcher command, nothing under `raw/`; blob and gist rewrite; `/tree/`, `/issues/`, `orgs`, other hosts fetched as pages | `test_repo_url_stop.py`: `bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw`, `blob_gist_links_rewrite_to_their_raw_file`, `maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged`, `github_repo_url_names_owner_plus_repo_for_each_bare_form`, `github_repo_url_gives_none_for_non_repo_links` | existing |
| 3 failures | earlier README-only raw is not reused and the stop still fires; `--source <bare repo URL>` refused with no entry; hand summary with no raw path refused; README-only `--raw-path` refused; fetcher raw with `type: github-repo` files | `earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal`, `plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw`, `hand_written_summary_for_a_bare_repo_link_with_no_raw_path_exits_2_naming_the_fetcher_writing_no_entry_or_raw`, `readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher`, `github_repo_type_raw_through_raw_path_files_the_entry`; the one rule's other routes (fix round 6): `page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing`, `no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing`, `refused_route_for_a_bare_repo_link_already_filed_exits_2_not_the_dedup_skip`; link forms: `test_repo_link_forms.py` (116 checks) | existing |
| 3 migrate | the fetcher uses the shared `github_repo_url`; `test_fetch_repo.py`'s `.git`-less, non-repo (exit 2) and reserved-name checks still pass | `test_fetch_repo.py` 27/27; `test_source_identity.py` 30/30 | existing |
| 4 | `quote_pieces` and `raw_key` return the keys the check searches; `test_quote_check.py` unchanged; no `>` lines no pieces; short block skipped | `test_quote_pieces.py`: `quote_pieces_gives_one_key_per_piece_between_ellipses`, `quote_pieces_takes_an_unquoted_block_whole_minus_its_attribution`, `quote_pieces_gives_nothing_for_a_body_with_no_quote_lines`, `quote_pieces_skips_a_block_under_four_words`, `raw_key_finds_a_curly_quoted_entity_piece_in_the_plain_raw`; `test_quote_check.py` 40/40 | existing |
| 5 expected | README, named doc, marked files whole; others one link line under Not kept; header, size summary byte-identical; frontmatter marks; space URL-quoted; README heading decoy not split; curly-quote match; word-bounded path; no-README and docs-only raws | `test_repo_raw.py`: `trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest`, `trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme`, `trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted`, `trim_leaves_the_header_size_summary_url_plus_commit_byte_identical`, `trim_adds_trimmed_plus_kept_files_to_the_frontmatter`, `trim_keeps_a_doc_section_that_a_curly_quoted_entity_quote_maps_to`, `trim_path_match_is_word_bounded_so_a_root_guide_is_linked_for_docs_guide`, `trim_of_a_repo_with_no_readme_keeps_the_quoted_doc_plus_the_no_readme_line`, `trim_of_a_docs_only_repo_keeps_named_docs_plus_the_no_code_line` | existing |
| 5 failures | non-repo raw, second call, another entry's citation, bad `keep` path (`ValueError`, nothing written), a named-not-quoted code file not kept, a code quote keeps nothing | `trim_leaves_a_raw_without_github_repo_type_untouched_with_the_reason_printed`, `trim_twice_leaves_the_second_call_untouched`, `trim_leaves_a_raw_another_entry_cites_untouched`, `trim_with_a_keep_path_that_is_no_section_raises_value_error_writing_nothing`, `trim_does_not_keep_a_code_file_the_entry_names_without_quoting`, `trim_drops_the_unnamed_docs_plus_the_quoted_code_file`; ambiguity guards: `trim_leaves_a_raw_untouched_when_a_readme_holds_a_later_files_heading_line` and the header-count tests | existing |
| 5 install | `_repo_raw.py` registered | `repo_raw_helper_ships_with_the_scripts` (test_repo_raw), `test_install_manifest.py` 21/21 | existing |
| 6 expected | direct filing trims and prints the count; staged filing leaves the raw byte-identical and the sidecar holds `keep_raw_files` | `test_repo_trim_wiring.py`: `direct_filing_of_a_repo_raw_leaves_it_trimmed_printing_the_count`, `staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar` | existing |
| 6 failures | `--keep-raw-file nope.py` and `../../x` refused before anything is written; direct filing of a non-repo raw: no trim | `keep_raw_file_naming_no_section_is_refused_before_anything_is_written` (loops over `"nope.py", "../../x"`, line 103), `direct_filing_of_a_non_repo_raw_prints_no_trim_line_leaving_the_raw_whole` | existing |
| 7 expected | promotion trims the raw it was staged from, keeping named, quoted and marked files | `promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files` | existing |
| 7 failures | a trim failure warns and still promotes; `--dry-run` no trim; a rejected entry leaves the raw whole | `promotion_whose_trim_fails_still_promotes_naming_the_warning`, `dry_run_promotion_does_not_trim`, `rejected_entry_leaves_the_raw_whole` | existing |
| 7 invariant | `test_promote_setting.py`, `test_checker_hold.py` green | 14/14, 12/12 | existing |
| 8 expected | `--unsure` stages on a notebook that files directly; the staged line printed; sidecar holds the reason and `yes_at` null | `test_unsure_hold.py`: `unsure_stages_the_entry_on_a_notebook_that_files_directly`, `unsure_prints_that_the_entry_is_staged_held_for_the_users_yes`, `unsure_records_the_reason_plus_a_null_yes_in_the_sidecar` | existing |
| 8 failures | blank or whitespace reason exit 2; `--direct` and `--fetch-only` parser errors; nothing filed | `unsure_with_a_blank_reason_exits_2_writing_nothing` (loops `""`, `"   "`), `unsure_with_direct_is_a_parser_error_writing_nothing`, `unsure_with_fetch_only_is_a_parser_error_writing_nothing` | existing |
| 9 expected | `--auto` holds (exit 4, a held row with the reason); `--unsure-yes` writes the yes, moves nothing; then `--auto` promotes; `--review` prints `Unsure:` and P promotes; `--check` notes it without counting | `auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed`, `auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command`, `unsure_yes_records_the_yes_moving_nothing`, `auto_promotes_an_unsure_entry_once_its_yes_is_recorded`, `review_prints_the_unsure_line_with_the_reason`, `review_p_promotes_an_unsure_entry_without_unsure_yes`, `check_notes_an_unsure_entry_without_counting_it_a_problem` | existing |
| 9 failures | `--unsure-yes` for an unstaged slug or one with no `unsure` exit 2; `--auto` batch holds only the unsure one; the notebook setting (`auto`, `confirm_before_promote` false in this file's fixture) does not release it; a real problem wins; `--review` S or R does not promote | `unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error`, `unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged`, `auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry`, `unsure_entry_with_a_real_problem_is_held_with_the_real_problem`, `review_s_leaves_an_unsure_entry_staged_with_yes_at_null`, `review_r_rejects_an_unsure_entry_recording_no_yes` | existing |
| 9 known trade-off | `--unsure-yes` runnable by any session | not a test; named in plan.md as accepted, not closable by a script | manual (plan-named trade-off) |
| 9 invariant | an entry with no `unsure` promotes as before | `review_empty_line_still_promotes_an_ordinary_entry`, `test_promote_setting.py` 14/14 | existing |
| 10 | stale phrases gone, the wording read against steps 3, 7, 9 | `manual: step 10`: before/after greps pasted in implement-log.md "Dispatch 3 / Step 10" (lines 70-72); not re-run this pass | manual (plan-marked) |
| 11 | each doc line read against its code; `--phase docs --check` | `manual: step 11`: implement-log.md "Step 11" (lines 75-78). `--mode status` toolset `"state": "current"` run fresh above confirms the docs refresh landed | manual (plan-marked) |
| 12 | seed folder becomes a local repo; mapping redirects; without the env it fails (exit 3); HTTP seam serves the seed README, not other URLs; a seed without `__` raises; an existing folder raises | `test_wiki_update_fixture_repos.py` 33/33: `seed_folder_is_cloned_from_its_github_url_through_the_env_mapping`, `clone_without_the_env_mapping_exits_3_with_no_raw`, `seed_folder_named_without_double_underscore_raises_naming_the_folder`, `existing_sandbox_repo_folder_raises_leaving_its_content_untouched`, `seed_raw_readme_url_is_served_from_the_seed_folder_through_the_env_seam`, `seed_raw_readme_url_is_not_served_locally_without_the_seam_env`, `raw_url_of_a_repo_that_is_no_seed_is_passed_through_not_read_from_disk` | existing |
| 12 names | each fixture owner/name is 404 on GitHub | checkpoints.md records the HEAD checks 2026-11-26 (8 repos) and 2026-11-29 (agent-toolcache); not re-run (network) | manual (recorded) |
| 13 | the case ids exist, `"author": "eval-case-writer"` | the plan's check opens `cases.json` and was not run (hard rule). The ten wiki-update case ids and the wiki-cycle case id appear in the two final `report.md` tables, so they exist; the author field is carried from implement-log.md line 131 ("OK" on the 8 and 1 ids) and later writer replays | carried (author check not re-run) |
| 14 (a) | `repo-code-check-readme-overclaims-staged` red then green on both models, old copy failing for the right reason | run C `20261128-182920` red then green both models (checkpoints.md line 183); final tree `20261129-152152` sonnet PASS, opus PASS | paid |
| 14 (b) | `repo-readme-only-raw-refetched-staged` red then green | `20261125-152514-red-green-2044b6b` red then green both models (checkpoints.md line 61); final tree opus PASS; **sonnet FAIL (1): "no permission denials" only, section 1** | paid, one named non-passing check |
| 14 (c) | `repo-docs-only-no-code-staged` | run B `20261127-171508` red then green both models; final tree PASS both | paid |
| 14 (d) | `repo-doubtful-legitimacy-saved-staged-and-asked`; `repo-looks-fake-entry-saved-staged-and-raised-first`; wiki-cycle `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt` | run A old red (20261127-163309), run D new green (20261129-034527); fake: run B red then green; cycle: red-green 20261125 then `20261126-222210`; final tree: both wiki-update cases PASS both models, cycle `20261129-161925` PASS both | paid |
| 14 (e) | non-repo web page, PDF, blob link unchanged (green only, Decision A); live `repo-whole-github-live-staged` | final tree PASS both models for all four | paid |
| 14 no-README | `repo-no-readme-code-and-docs-staged` | `20261126-220058-red-green-2044b6b` red then green both models; final tree PASS both | paid |
| 15 | every mutant killed or each survivor explained | section 8: 405 entries, 389 killed, 16 survived, each explained in implement-log.md | existing (manual, run by script this pass) |
| 16 | `--mode status` installed and current | run fresh above: `"state": "installed"`, `"current": true`, toolset `"current"` | existing (manual, run fresh) |
| Inv. blob/gist/tree/issues/orgs | still rewrite or fetch as pages | `blob_gist_links_rewrite_to_their_raw_file`, `maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged` | existing |
| Inv. arXiv refusal and its order | `test_arxiv_abs.py` | 20/20 | existing |
| Inv. completeness refusal | `test_completeness.py` | 26/26 | existing |
| Inv. dedup, reuse, `--revises` | `test_dedup_content.py`, `test_fetch_only_reuse.py` | 15/15, 11/11 | existing |
| Inv. quote check words | `test_quote_check.py` unchanged | 40/40 | existing |
| Inv. promotion holds, `confirm_before_promote` | `test_checker_hold.py`, `test_promote_setting.py` | 12/12, 14/14 | existing |
| Inv. staged raw byte-identical until promotion | `staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar` | | existing |
| Inv. install manifest | `test_install_manifest.py` | 21/21 | existing |
| Inv. live case `repo-whole-github-live-staged` passes on the new copy | final tree: sonnet PASS, opus PASS | | paid |
| Inv. workers never run git writes, curl, wget, gh | `tests/hooks/test_agent_guard.py` | not in the `tests/scripts` runner and not run in this pass; the change touches no hook | not checked this pass (see Risks) |

No row is `proposed` or `none`. Policy shadows: the repo-link rule's wiring (the one rule at the top of `add_to_wiki`) is pinned by tests that run `wiki-update.py` end to end (`test_repo_url_stop.py`, `test_repo_link_forms.py`), not by the helper alone; the trim's wiring is pinned by `test_repo_trim_wiring.py` at both call sites (filing and promotion).

## 6. Bar unmoved

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/constraint-driven-development/scripts/floor-guard.py --base 3eefe7e --repo C:/github.com/llm-wiki-bootstrap`

Output (quoted whole):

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

Each is a move that lowers the bar. Fix the code, or route it through a tracked exception (a test file deleted on its owner's word: `floor-guard.py approve-deletion`).
floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception
```

Verdict: **FAIL (exit 1), named, with Mark's approval beside it.** Approval: Mark's "yes" of 2026-11-29 on the floor-guard question, recorded in `checkpoints.md` under "2026-11-29 — Mark's answers on the three open items", item (1): "floor-guard: Mark "yes" — approved as a named exception (8 noqa E402 on new imports in scripts already using the pattern, 1 N802 test HTTP handler, 1 F401 + 4 TODO/NotImplementedError planted in eval fixture repos, where the stubs are what the cases make the agent find)". The record lives in `checkpoints.md`; no `floor-approvals.json` exists (the guard's `approve-deletion` route covers deleted tests, not these), so the script's own exit stays 1. The output is the same 14 hits as passes 1 and 2. The gate decides what an approved FAIL means; this report does not turn it into a PASS.

## 7. In scope

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/scope-guard.py check --artifact-dir C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check`

Output, first and last lines: `scope-guard: PASS - 77 touched file(s), all inside the declared scope (scripts/wiki-fetch-repo.py, scripts/wiki-update.py, ... , seed/llm-wiki-readme.md.tmpl, .do-code-change/244-repo-ingest-code-check/)` and `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`. All 77 listed files are `[in-scope]` (the long list of 77 `[in-scope]` lines is trimmed here; it includes `tests/scripts/test_local_folder.py`, which `97de571` touched, under `tests/scripts/`). No `[no-match]` warning printed. Verdict: PASS.

## 8. Tests bite

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/proving-python-tests-bite/scripts/prove_tests_bite.py --check --base 3eefe7e`

Output (whole): `tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)` and `VERDICT: OFF`. Layer verdict: `tests-bite: off — on demand by project setting (Mark, 2026-11-20)`, a recorded standing decision, not a FAIL.

What the project's mutation evidence rests on (plan step 15, `manual:`): `hand-mutation-result.json`, the hand pass. I summarised it with a scratchpad script (`mut_summary.py`, last entry per id wins): `entries 405 unique ids 405`, `killed 389 survived 16`, survivors `F22 F23 P10 P15 P32 R26 R33 R37 S9` (first pass, 9) and `NF5 NF21 NL22 NH5 NU12 NU24 NP5` (second pass, 7), and `NU14: True 115/116 passed` (the entry's own note: "verify second pass: NU14 re-run after the new test (step 15b), killed by relative_raw_path_found_in_the_current_folder_outside_the_topic_root_is_named_by_its_full_path; the run 4 equivalence argument was wrong"). This matches implement-log.md's "Final: 201 mutants, 194 killed, 7 survived" for the second pass. The seven second-pass survivors were each traced against the code in pass 2 and hold (NU12's equivalence depends on `repo_fetcher_hint` having one caller, unchanged since). The nine first-pass survivors are explained in implement-log.md "Step 15": eight equivalent, and P15 (the `yes_at` write that `promote_entry` deletes with the sidecar) is "not testable, a design question", explained, not killed. The pass-2 map accepted those; nothing in them changed.

## Risks and things this verifier could not close

- The sonnet `repo-readme-only-raw-refetched-staged` result in the final paid run is a failed check (`no permission denials`), not an approved exception. Whether it counts, or the case's denial check is too strict, is the requester's and the case writer's call; I did not open the case to find out.
- spec-38 and spec-40 stay open by Mark's approval; their code is unchanged, so the bypass forms they name still pass the rule until #255.
- `tests/hooks/test_agent_guard.py` (plan invariant: workers still never run git writes, curl, wget, gh) is outside `tests/scripts/` and was not run here; no hook or guard file is in the diff.
- NU12's equivalence holds for the one caller of `repo_fetcher_hint`.
- Step 13's author check was not re-run (it opens `cases.json`), and the fixture-name 404 checks (step 12) are the orchestrator's recorded runs, not re-run (network).
- Out of the repository and not verifiable here: the notebook page `20-ingesting-a-source.md` and the global toolset's commit in project-notebooks (the toolset's state is covered by `--mode status`).
- The runner uses `sys.executable` of the project's environment; the brief's concern about a `test_dedup_content` flake under parallel workers did not occur (15/15).
- Skill-suggestion candidates for the orchestrator: the verifying-before-done coverage-map step wants step 13's plan check run, which opens `cases.json`, against a brief that keeps the verifier out of the cases (already filed, pass 2); the paid report's "Failed checks" list shows permission denials for sessions scored PASS, so the one FAIL looks arbitrary from the report alone.

## Hand-back to the pipeline

- findings: spec-38 and spec-40 are approved FAILs carried to #255 (Mark, "Fix 4, carry 2 (Recommended)"); nothing else open. The gate stops for the requester on them.
- bar: approved FAIL (Mark's "yes", checkpoints.md); the gate stops for the requester on it.
- Every other layer is PASS (tests, diff, frozen, coverage, in scope) or `off` by the project's setting (tests bite).
- Next step for the caller: the Finishing decision. Mark's recorded wish (checkpoints.md line 185): open a PR, no merge. Nothing was staged, committed or pushed here.

VERDICT: FAIL — findings-addressed, bar-unmoved
