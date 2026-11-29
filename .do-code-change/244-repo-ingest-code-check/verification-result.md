# Verification result — 244-repo-ingest-code-check

Verified 2026-11-29 by an architect instance (not the implementer), branch `features/244-repo-ingest-code-check`, HEAD `ccabd2e`, fixed point `3eefe7e`. `git status --short` printed nothing (clean tree, no untracked file). Every command below was run fresh in this session, alone, with absolute paths.

## Layer lines

tests: PASS (weaker check than the gate asks) — 23 script-test files each ended on `N/N passed` (list under "1. Tests"); each was run through `2>&1 | tail -n 3`, so only the last lines were read and no exit code was observed (a plain run of the whole `tests/scripts/` suite is owed); paid skill-test evidence cited from report.md files (read whole: 163309, 171508, 182920, 034527; result rows only: 154820, 193724, 220058, 220956; not opened: the 2026-11-25 runs and wiki-cycle 222210); no paid run made here
diff contains the fix: PASS — `git diff 3eefe7e --stat` (76 files, 6032 insertions) holds every file the plan's steps name; nothing untracked
findings addressed: FAIL (approved FAIL: Mark, "Fix 4, carry 2 (Recommended)", spec-38 and spec-40 carried to #255, see section 3) — `review-ledger.py query` exit 3, "review-ledger: exit 3 - halt: the retry-ceiling checkpoint"; 20 STALE verdicts re-verified by hand, all still hold
frozen tests unmodified: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 222 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (24 retired: deleted on purpose) (221 frozen green, each with its reason)"
coverage map: FAIL — every criterion maps to an `existing` test or a plan-marked `manual:` line (`proposed` 0, `none` 0) except row 15: plan step 15 says the hand mutation pass is re-run "if a fix round changed a script", and fix rounds 9, 11, 12 and 13 changed scripts without a full re-run; the manual criterion is unmet. Route: implement (a free hand pass on those rounds' lines)
bar unmoved: FAIL — floor-guard.py exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar"; no approval recorded
in scope: FAIL — scope-guard.py exit 1, "scope-guard: exit 1 - FAIL: a touched file is outside the declared scope"; no approval recorded
tests bite: off — `prove_tests_bite.py --check` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"

## 1. Tests

Commands (each `uv run python C:/github.com/llm-wiki-bootstrap/tests/scripts/<file>`, last line read; the plan's seams are these script tests; pytest is not installed):

| File | Last line |
|---|---|
| test_fetch_repo_code.py | 130/130 passed |
| test_fetch_repo.py | 27/27 passed |
| test_fetch_repo_rubric.py | 12/12 passed |
| test_repo_raw.py | 44/44 passed |
| test_repo_trim_wiring.py | 29/29 passed |
| test_repo_url_stop.py | 86/86 passed |
| test_repo_link_forms.py | 81/81 passed |
| test_unsure_hold.py | 36/36 passed |
| test_quote_pieces.py | 11/11 passed |
| test_quote_check.py | 40/40 passed |
| test_wiki_update_fixture_repos.py | 33/33 passed |
| test_arxiv_abs.py | 20/20 passed |
| test_source_identity.py | 30/30 passed |
| test_install_manifest.py | 21/21 passed |
| test_checker_hold.py | 12/12 passed |
| test_promote_setting.py | 14/14 passed |
| test_fetch_only_reuse.py | 11/11 passed |
| test_completeness.py | 26/26 passed |
| test_dedup_content.py | 15/15 passed |
| test_global_toolset.py | 91/91 passed |
| test_standalone.py | 40/40 passed |
| test_skill_runner.py | 57/57 passed |
| tests/hooks/test_agent_guard.py | 28/28 passed |

Each file ran once; none failed, none re-run. Caveat: the exit status of each run is `tail`'s, not the script's, and only three lines were read per file; the verdict is the weaker "last line says `N/N passed`". Count: 23 files in the table (not 27). Not run: `test_self_source_url.py` (named in implement-log.md:180) and the other files of `tests/scripts/` that import `source_key` or `check_quotes` (both changed). An unpiped run of the whole suite is owed. Not run here: `tests/scripts/test_local_folder.py` (20/23 at the fixed point too; parked.md item 1, outside the change). Plan step 13's own check, run through a scratchpad script because the one-liner has `;` in it: the 9 repo and non-repo case ids carry `"author": "eval-case-writer"` and exist, `OK`.

Install state (plan step 16's done line), `uv run python C:/github.com/llm-wiki-bootstrap/scripts/new-wiki.py --mode status`: `"state": "installed"`, `"complete": true`, `"current": true`, stale lists empty, toolset `"state": "current"`.

Paid skill-test evidence (not re-run; the runner `run_skill_test.py` was not called). Read whole this session: reports 20261127-163309, 20261127-171508, 20261128-182920, 20261129-034527. Result rows only (a grep for the case rows, not the whole file): 20261126-154820, 20261126-193724, 20261126-220058, 20261126-220956. Not opened: the 2026-11-25 runs and the wiki-cycle run 20261126-222210 (their figures come from checkpoints.md):

| Run | What | Result in its report.md |
|---|---|---|
| 20261127-163309-red-green-2044b6b (USD 4.25) | doubtful case, red then green | old copy FAIL on both models on behaviour; Opus new PASS; Sonnet new FAIL (7) — filed the repo straight to wiki/ with no `--unsure` (the wording bug fixed in fix round 14) |
| 20261127-171508-red-green-2044b6b (USD 13.80) | fake, code-check, docs-only | all three "red then green: proves the change" on both models; new copy 6/6 PASS. The code-check red there was incidental (off-topic fixture); superseded by the next run |
| 20261128-182920-red-green-2044b6b (USD 4.17) | code-check on an on-topic fixture | both models "red then green: proves the change"; old failed raw type, commit, size summary, `## Code sanity check`; new PASS on both |
| 20261129-034527 (USD 2.30, working tree after fix round 14) | doubtful case, new copy only | PASS on Sonnet (16 turns, $0.47) and Opus (20 turns, $1.83), 0 regressions |
| 20261126-193724 (USD 22.50) | six repo cases, new copy | PASS: live repo case both models (sonnet 28 turns, opus 39), readme-refetch, docs-only, doubtful both models; the code-check, and fake on Sonnet, failed on a check later replaced (replay 5); the code-check then passed in 20261126-220956 (both models) and the fake case in 20261127-171508 |
| 20261126-220058-red-green-2044b6b | no-README case, red then green | PASS both models (new copy) |
| 20261126-154820, 20261126-220956 | fake case (fix round 8); code-check | PASS both models |

The wiki-cycle case (`unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt`) ran red then green in the 2026-11-25 batch and passed on both models in 20261126-222210 (USD 5.74): taken from checkpoints.md, whose line this verifier did not re-check against a report.md (that results folder was not opened).

## 2. Diff contains the fix

`git diff 3eefe7e --stat -- . ":(exclude).do-code-change"`: every `## Scope` path with a step behind it is in the diff, each checked once:

- Step 1-2 `scripts/wiki-fetch-repo.py` (+212/-), step 3 `scripts/wiki-update.py`, `scripts/_source_identity.py`, steps 4 `scripts/_entry_checks.py`, step 5 new `scripts/_repo_raw.py` (+201), step 6-7 `scripts/wiki-update.py`, `scripts/wiki-promote.py`, steps 8-9 the same two, fix round 4 new `scripts/_tier_rubric.py`, `scripts/_install_tooling.py`.
- Tests: `tests/scripts/test_fetch_repo_code.py`, `test_fetch_repo_rubric.py`, `test_quote_pieces.py`, `test_repo_raw.py`, `test_repo_trim_wiring.py`, `test_repo_url_stop.py`, `test_repo_link_forms.py`, `test_unsure_hold.py`, `test_wiki_update_fixture_repos.py` (new) and the changed `test_fetch_repo.py`, `test_arxiv_abs.py`, `test_global_toolset.py`, `test_standalone.py`; `tests/skills/_fixture_http/sitecustomize.py`, `tests/skills/wiki-update/{check.py,cases.json,trajectory_rules.py}` plus fixtures, `tests/skills/wiki-cycle/{check.py,cases.json}` plus fixture, `tests/skills/PENDING.md`.
- Step 10: `agents/wiki-ingester/AGENT.md`, `skills/wiki-triage/{SKILL.md,at-volume.md}`, `skills/wiki-cycle/SKILL.md`, `skills/wiki-report/SKILL.md`, `skills/wiki-promote/SKILL.md`, `skills/wiki-update/{SKILL.md,fetchers.md}`.
- Step 11: usage pages (`skills/*/wiki-seed/*.md`, `agents/wiki-ingester/wiki-seed/wiki-ingester.md`), `INSTALL-INVENTORY.md`, `CHANGELOG.md`, the three framework docs, `templates/CLAUDE.md.tmpl`, `seed/llm-wiki-readme.md.tmpl`, `wiki-seed/user-guide.md`.

Not in the diff, and not checkable by this layer: the notebook page `wiki/project/architecture/20-ingesting-a-source.md` and the global toolset (plan says they live outside the repository). The toolset's state is covered by the `--mode status` line above.

## 3. Findings addressed

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/workflows/do-code-change/scripts/review-ledger.py query --diff-base 3eefe7e --cap 3 --ledger C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/review-ledger.json`

Output (tail, quoted):

```
  [spec-38] open (important) [important] `scripts/_source_identity.py:96` and `:108-112` — item 3: the fail-closed rule has bypas
  [spec-40] open (important) [important] `scripts/wiki-update.py:788` and `:851`, `scripts/wiki-fetch-pdf.py:243` and `:293` — it
  blocking findings by file (this round of all rounds so far; 12 file(s)):
    1 of 7  scripts/wiki-update.py
    3 of 5  scripts/wiki-fetch-repo.py
    1 of 4  scripts/_source_identity.py
    ...
review-ledger: not yet met - halt: round 4 is past the cap of 3 -> the retry-ceiling checkpoint
review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)
```

Verdict: FAIL (exit 3). Approved exception, named: `spec-38` (more GitHub link spellings past the fail-closed rule: `https://github.com\o\r`, `https:github.com/o/r`, dot segments) and `spec-40` (no control-character check on `--source-url` and the arXiv PDF path). Approval, quoted from `checkpoints.md` "Retry-ceiling exhaustion — 2026-11-27": Mark's answer, verbatim, "Fix 4, carry 2 (Recommended)" (continue manually); "Carried to a new task [#255], left open in the ledger and named as approved FAILs at verify: spec-38 ... and spec-40 ...". Both are still open in the ledger and still true of the code (read: `_source_identity.py:99` `GITHUB_HOST_LINK` and `:112` `re.split(r"[/:]", rest)` are unchanged since round 4; `wiki-update.py` writes a non-repo `--source-url` verbatim). The gate stops for the requester; this report does not pass it.

The four other round-4 important findings were fixed in fix round 13 and re-read in the code now: risk-20 and standards-54/spec-39 (`wiki-fetch-repo.py:221` `GITHUB_NAME.fullmatch(owner) and ... fullmatch(name)` before any clone, `:232` `dest = Path(td) / "repo"`), standards-55 (`_repo_raw.py:64` `def raw_repo(path) -> RawRepo | None`, read through `.agreed` at `wiki-update.py:957,999`). spec-19 and its set are `addressed` in the ledger and the run evidence is in section 1 (run A to D).

### Stale verdicts re-verified (20; ledger verdicts not touched)

All twenty were read against the code at HEAD `ccabd2e`. "Fixed" means the finding's own fix is still in the file.

| Id | Finding (round) | Still addressed? | Evidence now |
|---|---|---|---|
| risk-1 | `wiki-update.py:976` repo-link rule misses trailing-dot, scheme-less, ssh `--source-url` (r1) | yes | `wiki-update.py:994` reads `--source-url` through `github_repo_link`; `_source_identity.py:66` strips a trailing dot, `:77` `GITHUB_ADDRESS_PREFIX`, `:80` `GITHUB_SCP_PREFIX`; `test_repo_link_forms.py` 81/81 |
| risk-2 | `is_github_repo_raw` trusts one `type:` line (r1) | yes | `_repo_raw.py:31-45`: `type: github-repo` and a non-empty `commit:` and a `## Size summary` heading; used at `wiki-update.py:924`; `test_repo_url_stop.py` `raw_with_a_github_repo_type_line_but_not_the_fetchers_other_marks_is_refused_through_raw_path` (86/86) |
| risk-3 | newline in a path splits the header list; trim deletes the wrong text (r1) | yes | `wiki-fetch-repo.py:72` `CONTROL_CHARS`, `:257-261` such paths are left out and listed escaped (`UNSAFE_PATH`); `_repo_raw.py` raises `AmbiguousRaw` when the header count differs from the list; tests `paths_with_a_control_character_are_left_out_...` (`test_fetch_repo_code.py:566`), `trim_leaves_a_raw_untouched_when_its_header_lists_fewer_files_than_it_counts` (`test_repo_raw.py:653`) |
| risk-4 | `--unsure-yes` is a plain flag, AGENT.md never names it (r1) | yes | `agents/wiki-ingester/AGENT.md:39` names `wiki-promote.py --unsure-yes` among what the worker never does; wiki-cycle SKILL.md carries the "Never run" line; the script-level trade-off is the plan's accepted one |
| risk-7 | hint prints untrusted URL text into a command (r2) | yes | `wiki-update.py:939-945`: owner and name must fullmatch `GITHUB_NAME`, then `shown` is rebuilt as `https://github.com/{owner}/{name}`; `test_repo_link_forms.py` pins it |
| risk-8 | trailing-dot repo link not deduplicated (r2) | yes | `_source_identity.py:66` and `:144` drop one trailing dot in `github_repo_url` and `source_key`; `wiki-update.py:1003` stores the canonical link |
| risk-9 | `//`, port, `https:/`, `git://` forms bypass the gate (r2) | yes | `_source_identity.py:77` prefix pattern covers `//`, `git://`, `ssh://`, `git+`, `:port`; remaining forms are spec-38 (carried) |
| risk-14 | `git@github.com:1234/tool.git` read as a port (r3) | yes | `_source_identity.py:80,92` the scp prefix is tried first and its colon is the path separator; traced: `git@github.com:1234/tool.git` becomes `https://github.com/1234/tool.git`, owner 1234; test in `test_repo_link_forms.py` (81/81) |
| risk-15 | `"/".join(github_repo_link(...))` TypeError on `https://github.com:/o/r` (r3) | yes | `_source_identity.py:89-91` `github_repo_link` tries `github_repo_url` first; `wiki-update.py:994-996` only joins a link one of the two readers accepted |
| risk-16 | `CONTROL_CHARS` lacked U+0085, U+2028, U+2029 (r3) | yes | `wiki-fetch-repo.py:72` class `[\x00-\x1f\x7f-\x9f` + U+2028 + U+2029`]`, used at `:211` for the URL and `:257` for paths; test `url_holding_a_line_break_character_or_c1_control_exits_2_writing_no_raw` (`test_fetch_repo_code.py:623`) |
| spec-6 | staged-citer case of "another entry cites" untested (r1) | yes | `test_repo_raw.py:583` `trim_leaves_a_raw_a_staged_entry_cites_untouched` (44/44) |
| spec-7 | plan names `test_fetch_repo.py` while the new tests are in `test_fetch_repo_code.py` (r1) | yes, with a residual | `plan.md:59` Testing Decisions says "Amended at review round 1: steps 1 and 2's new tests live in a new file"; `implement-log.md:16` records the `test_fetch_repo.py` change. Residual: `plan.md:183,190` step 1-2 done lines and `:120` the Invariant still name `test_fetch_repo.py`, and `test-freeze.json` holds no `test_fetch_repo.py` entry (its checks are module-level, outside the freeze). Documentation drift, no behaviour |
| spec-15 | `--review` answer R untested (r1) | yes | `test_unsure_hold.py:453` `review_r_rejects_an_unsure_entry_recording_no_yes` (36/36) |
| spec-16 | fixture-name HEAD 404 check missing (r1) | yes, with a residual (agent-toolcache unchecked) | recorded check, not automated: `checkpoints.md:93` (HEAD 404 for the owner and all 8 seed repos, 2026-11-26T23:09Z), the plan's alternative the finding allowed; `toolout-trimmer` has its own at `:103`. Gap: `agent-toolcache` (the fixture that replaced quillstream-dedupe, `checkpoints.md:182`) has no 404 record in `checkpoints.md`; the finding's fix still holds for the checked names, but that one owner/name was not checked against GitHub. The owner is the same `llmwiki-fixture-1mqe8ajz7v` that 404s |
| spec-20 | old-copy reds rested on a 404 (r1) | yes | the seam exists and is wired: `tests/skills/_fixture_http/sitecustomize.py:26-47`, `check.py:148-149` sets `PYTHONPATH` and `LLMWIKI_FIXTURE_REPOS`; `test_wiki_update_fixture_repos.py` 33/33; runs A to C show old-copy reds on behaviour (section 1) |
| spec-21 | (d) and fake prompts edited by the editing session (r1) | yes (wontfix, fp-check) | `review-report-fp-check-round-1.md` exists and the ledger holds its line "VERDICT: spec-21 FALSE POSITIVE — gate 4 (Proof) FAIL: ..."; later edits to `check.py` and `trajectory_rules.py` (7d49d63, c462161, 893056a) are recorded as eval-case-writer output applied unchanged (`checkpoints.md:119,182,187`) |
| spec-32 | arXiv refusal printed the source as typed (r3) | yes | `wiki-update.py:1058-1062` prints `paper` rebuilt by `arxiv_pdf_url`; `test_arxiv_abs.py` 20/20 |
| standards-11 | `sections()` helper hid a README-boundary split (r1) | yes | `test_repo_raw.py:601` `trim_keeps_the_readme_section_whole_up_to_the_next_kept_heading_its_decoy_heading_line_included` asserts the unfiltered heading lines; the filtered helper at `:79` is labelled and no assertion depends on it for the boundary |
| standards-23 | `shutil.rmtree(ignore_errors=True)` of a sandbox holding git repos (r1) | yes | `tests/skills/wiki-update/check.py:36-49` `_rmtree` with the chmod retry, called at the teardown (`:201`); `:158` is a plain `shutil.rmtree(sandbox)` on a leftover sandbox in `setup()` (new sandbox, before repos exist) |
| standards-43 | arXiv refusal printed the caller's URL (r3) | yes | same lines as spec-32 (`wiki-update.py:1058-1062`) |

No stale item came back as not addressed.

## 4. Frozen tests unmodified

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/check-freeze.py C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check/test-freeze.json --repo C:/github.com/llm-wiki-bootstrap`

Header: `checking .../244-repo-ingest-code-check/test-freeze.json — 222 entries, recorded 2026-11-27`; the project record `.do-code-change/test-freeze.json` was read beside it (`project record ... — 250 entries frozen by earlier changes`, "[p...] ... [frozen by 242-dcc-test-tidy]" and 243 entries all ok).

Last lines (quoted):

```
frozen-tests layer: PASS — 222 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (24 retired: deleted on purpose) (221 frozen green, each with its reason)
check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason
```

Verdict: PASS. The 221 green-frozen entries each carry their reason in the script's output (about 190 KB, not copied here; examples: `test_repo_raw.py (trim_leaves_a_raw_a_staged_entry_cites_untouched)` "the behaviour pre-exists, bite proven by mutant ... killed"; `test_cycle_scope.py (unfinished_needs_a_flag)`). Entries whose hash moved are `unfrozen` with a reason on record (fix rounds 1, 2, 5, 6, 9, 11, 12 in `implement-log.md`).

## 5. Coverage map

Status `existing` = a named test asserts it now (names read in the files this session; the suites are green in section 1). `manual` = the plan's `## Testing Decisions` marks it manual and the check named was run or read.

| # | Plan criterion (Expected / Failure / Invariant) | Pinning test | Status |
|---|---|---|---|
| 1.1 | main code under `## Code:`, manifest first, then entry points, rest by size | `test_fetch_repo_code.py` `fetched_raw_lists_main_code_under_code_headings_in_selection_order`, `code_ties_in_tier_plus_size_come_in_case_insensitive_path_order`, `code_deeper_than_two_levels_comes_after_shallow_code_whatever_its_size` | existing |
| 1.2 | code fenced, whole to its last line; fence outgrows backtick runs | `fetched_code_is_fenced_with_its_extension_whole_to_its_last_line`, `code_fence_outgrows_the_longest_backtick_run_in_the_file` | existing |
| 1.3 | `files:` counts prose only, `code_files:`/`code_kb:` in header | `fetched_raw_header_counts_prose_files_code_files_plus_code_kb` | existing |
| 1.4 | `--max-code-kb` cap, whole files, a later smaller file still taken, `0` = no cap | `code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one`, `max_code_kb_zero_takes_every_candidate_whole_with_no_cap` | existing |
| 1.5 | Failure: minified, NUL, test files left out; look-alike names kept; `.d.ts`, `.map`, `.lock`, `_pb2` left out | `code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names`, `code_filter_leaves_out_generated_grpc_stubs` (the `.map`/`.lock` markers are unreachable and the outcome is what is pinned: implement-log.md:17, mutants F22/F23 equivalent) | existing |
| 1.6 | Failure: `--max-kb 0.1` still exits 4 | `test_fetch_repo.py` module-level check "over --max-kb" (27/27) | existing |
| 1.7 | Failure: a code file left out never fails the fetch | `code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short` (exit 0) | existing |
| 1.8 | Invariant: other checks of `test_fetch_repo.py` as written | `test_fetch_repo.py` 27/27 | existing |
| 2.1 | size summary per extension, taken or not; left-out list with reasons, 100 largest then a count | `size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files`, `left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out`, `left_out_list_stops_at_the_100_largest_then_counts_the_rest`, `left_out_list_of_exactly_100_files_has_no_further_count_line` | existing |
| 2.2 | docs-only repo: "No code files were found" | `docs_only_repo_saves_with_the_no_code_line` | existing |
| 2.3 | no README: line, every prose file plus the code | `repo_without_readme_saves_with_the_no_readme_line`, `repo_without_readme_still_saves_every_prose_file_plus_the_code` | existing |
| 2.4 | Failure: neither prose nor code: exit 2, no raw | `repo_with_neither_prose_nor_code_exits_2_with_no_raw` | existing |
| 2.5 | Failure: clone failure exit 3, no raw | `clone_failure_exits_3_with_no_raw` | existing |
| 2.6 | Failure: file at exactly the cap taken, one byte over listed | `code_file_at_exactly_the_cap_is_taken_whole`, `code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short` | existing |
| 3.1 | bare repo URL (`.git`, `www`, trailing `/`) → exit 2, fetcher command, nothing written | `test_repo_url_stop.py` `bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw` | existing |
| 3.2 | blob and gist still rewrite; `/tree/`, `/issues/`, `/orgs/` fetched as pages | `blob_gist_links_rewrite_to_their_raw_file`, `maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged`, `github_repo_url_gives_none_for_non_repo_links` | existing |
| 3.3 | Failure: an earlier README-only raw is not reused; stop sits before reuse | `earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal` | existing |
| 3.4 | Failure: plain `--source` bare URL refused, no entry | `plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw` | existing |
| 3.5 | Failure: README-only `--raw-path` raw refused; a `type: github-repo` raw files | `readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher`, `github_repo_type_raw_through_raw_path_files_the_entry`, `raw_with_a_github_repo_type_line_but_not_the_fetchers_other_marks_is_refused_through_raw_path` | existing |
| 3.6 | Decision G extended / fix round 6: one rule, every other route refused | `hand_written_summary_for_a_bare_repo_link_with_no_raw_path_exits_2_...`, `page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing`, `no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing`, `fetch_only_of_a_page_url_for_a_bare_repo_source_url_is_refused_before_any_fetch`, `refused_route_for_a_bare_repo_link_already_filed_exits_2_not_the_dedup_skip` | existing |
| 3.7 | Invariant: arXiv refusal ordering, fetch-only reuse | `test_arxiv_abs.py` 20/20, `test_fetch_only_reuse.py` 11/11 | existing |
| 3.8 | Migrate: `wiki-fetch-repo.py` uses the shared `github_repo_url`; `.git`-less, non-repo URL (exit 2), reserved name | `test_fetch_repo.py` checks, `test_source_identity.py` 30/30 | existing |
| 4.1 | `quote_pieces` / `raw_key` return the keys `check_quotes` searches (spans, `...` pieces, attribution, curly quote plus entity) | `test_quote_pieces.py` 11/11 | existing |
| 4.2 | Failures: no `>` lines → no pieces; short block skipped; `test_quote_check.py` unchanged | `test_quote_pieces.py`, `test_quote_check.py` 40/40 (file not in the diff) | existing |
| 5.1 | trim keeps README, named doc, marked files; links the rest; code quote keeps nothing | `test_repo_raw.py` `trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest`, `trim_drops_the_unnamed_docs_plus_the_quoted_code_file`, `trim_does_not_keep_a_code_file_the_entry_names_without_quoting` | existing |
| 5.2 | header, size summary, URL, commit byte-identical; `trimmed:` and `kept_files:`; space URL-quoted; README with a heading-like line not split | `trim_leaves_the_header_size_summary_url_plus_commit_byte_identical`, `trim_adds_trimmed_plus_kept_files_to_the_frontmatter`, `trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted`, `trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme` | existing |
| 5.3 | curly-quote plus entity quote keeps the doc; word-bounded path match | `trim_keeps_a_doc_section_that_a_curly_quoted_entity_quote_maps_to`, `trim_path_match_is_word_bounded_so_a_root_guide_is_linked_for_docs_guide` | existing |
| 5.4 | no-README and docs-only raws | `trim_of_a_repo_with_no_readme_keeps_the_quoted_doc_plus_the_no_readme_line`, `trim_of_a_docs_only_repo_keeps_named_docs_plus_the_no_code_line` | existing |
| 5.5 | Failures: non-repo raw untouched; second call untouched; another entry (filed and staged) cites; bad `keep` → ValueError | `trim_leaves_a_raw_without_github_repo_type_untouched_with_the_reason_printed`, `trim_twice_leaves_the_second_call_untouched`, `trim_leaves_a_raw_another_entry_cites_untouched`, `trim_leaves_a_raw_a_staged_entry_cites_untouched`, `trim_with_a_keep_path_that_is_no_section_raises_value_error_writing_nothing` | existing |
| 5.6 | Invariant: `_repo_raw.py` registered | `test_install_manifest.py` 21/21, `repo_raw_helper_ships_with_the_scripts` | existing |
| 6.1 | direct filing trims and prints `raw trimmed: kept N files, M linked`; staged leaves the raw byte-identical with `keep_raw_files` in the sidecar | `test_repo_trim_wiring.py` `direct_filing_of_a_repo_raw_leaves_it_trimmed_printing_the_count`, `staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar` | existing |
| 6.2 | Failures: `--keep-raw-file nope.py` / `../../x` refused before any write; non-repo raw no trim | `keep_raw_file_naming_no_section_is_refused_before_anything_is_written`, `direct_filing_of_a_non_repo_raw_prints_no_trim_line_leaving_the_raw_whole` | existing (the `../../x` path rides the same refusal: not a section) |
| 7.1 | promotion trims after the move, from the entry text and the sidecar marks | `promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files` | existing |
| 7.2 | Failures: trim raises → warning, entry still promoted; `--dry-run` no trim; rejected entry raw whole | `promotion_whose_trim_fails_still_promotes_naming_the_warning`, `dry_run_promotion_does_not_trim`, `rejected_entry_leaves_the_raw_whole`, `promotion_of_a_repo_entry_whose_raw_is_gone_still_promotes_warning_the_raw_was_not_trimmed` | existing |
| 7.3 | Invariants: `test_promote_setting.py`, `test_checker_hold.py` | 14/14, 12/12 | existing |
| 8.1 | `--unsure` stages whatever the notebook setting says, prints the line, sidecar holds reason and null `yes_at` | `test_unsure_hold.py` `unsure_stages_the_entry_on_a_notebook_that_files_directly`, `unsure_prints_that_the_entry_is_staged_held_for_the_users_yes`, `unsure_records_the_reason_plus_a_null_yes_in_the_sidecar` | existing |
| 8.2 | Failures: blank reason exit 2; with `--direct` / `--fetch-only` parser error; nothing filed | `unsure_with_a_blank_reason_exits_2_writing_nothing`, `unsure_with_direct_is_a_parser_error_writing_nothing`, `unsure_with_fetch_only_is_a_parser_error_writing_nothing` | existing |
| 9.1 | `--auto --slug` holds (exit 4, reason, `promote.json` row); `--unsure-yes` records only; then promotes; `--review` P promotes, `--check` notes | `auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed`, `auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command`, `unsure_yes_records_the_yes_moving_nothing`, `auto_promotes_an_unsure_entry_once_its_yes_is_recorded`, `review_p_promotes_an_unsure_entry_without_unsure_yes`, `check_notes_an_unsure_entry_without_counting_it_a_problem` | existing |
| 9.2 | Failures: `--unsure-yes` of an unstaged or non-unsure slug exit 2; batch holds only the unsure one; a real problem wins; `--review` S or R promotes nothing | `unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error`, `unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged`, `auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry`, `unsure_entry_with_a_real_problem_is_held_with_the_real_problem`, `auto_holds_an_unsure_entry_with_a_checker_fix_for_the_checker_not_for_the_doubt`, `review_s_leaves_an_unsure_entry_staged_with_yes_at_null`, `review_r_rejects_an_unsure_entry_recording_no_yes` | existing |
| 9.3 | Known trade-off: `--unsure-yes` is runnable by any session; the P-writes-`yes_at` write cannot be observed (the sidecar is deleted) | none by design; named in `plan.md` step 9 and implement-log.md:61,154 (P15) | accepted trade-off, not a gap (plan says "not tested, not closable by a script") |
| 9.4 | Invariant: an entry with no `unsure` promotes as before | `review_empty_line_still_promotes_an_ordinary_entry`, `test_promote_setting.py` | existing |
| 10 | stale-phrase greps for the worker, triage and cycle wording | plan marks `manual: step 10`; greps pasted in `implement-log.md:70-72` | manual (the model-side behaviour of the ingester and triage wording has no case, as `plan.md` Testing Decisions names) |
| 11 | docs read against the code; `--phase docs --check` | plan marks `manual: step 11`; `implement-log.md:75-77`; toolset docs `"state": "current"` now | manual |
| 12 | seed folders become local repos; HTTP seam; names absent from GitHub | `test_wiki_update_fixture_repos.py` 33/33 (mapping, seam served, not served without env, non-fixture owner); names: recorded 404 checks in `checkpoints.md:93,103` (none recorded for `agent-toolcache`) | existing (names: recorded, not automated; spec-16) |
| 13 | cases by eval-case-writer, saved unchanged | the plan's own check, run as a script: `OK` for the 9 ids | existing |
| 14 | red then green on both models, per case | paid runs in section 1; the (e) cases green-only by Decision A | existing (paid evidence; no case reads old-copy red for the wrong reason now: runs A to C) |
| 15 | hand mutation pass | plan marks `manual: step 15`; `hand-mutation-result.json`: 204 entries, 195 `"killed": true`, 9 `"killed": false`, each of the 9 explained in `implement-log.md:154` and `:178`; not re-run in full after fix rounds 9, 11, 12, 13 (see Risks) | manual, with the gap named |
| 16 | `--mode status` installed and current | run above: `"state": "installed"`, `"current": true`, toolset `current` | manual (run fresh here) |
| Inv. | blob/gist; `/tree/`; arXiv; completeness; dedup; quote check; promotion holds; staged raw byte-identical; install manifest; live case; worker guard | `test_repo_url_stop.py`, `test_arxiv_abs.py`, `test_completeness.py` 26/26, `test_dedup_content.py` 15/15, `test_fetch_only_reuse.py`, `test_quote_check.py`, `test_checker_hold.py`, `test_promote_setting.py`, `test_repo_trim_wiring.py:87`, `test_install_manifest.py`, run 20261126-193724 (live repo case PASS on both models), `tests/hooks/test_agent_guard.py` 28/28 | existing |
| Model | (a) code check, (b) README-only raw re-fetched, (c) docs-only, (d) doubtful, 7b fake, Decision 9 no README, cycle report line, (e) page / PDF / blob unchanged | case ids `repo-code-check-readme-overclaims-staged`, `repo-readme-only-raw-refetched-staged`, `repo-docs-only-no-code-staged`, `repo-doubtful-legitimacy-saved-staged-and-asked`, `repo-looks-fake-entry-saved-staged-and-raised-first`, `repo-no-readme-code-and-docs-staged`, wiki-cycle `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt`, `non-repo-web-page-live-staged`, `non-repo-pdf-live-staged`, `non-repo-github-blob-live-staged` (their cases and checks were not read, as instructed) | existing (paid runs, section 1; (e) last ran green in the 2026-11-25 batch, see Risks) |

`proposed`: none. `none`: none. Policy shadow check: the wiring of each helper is exercised end to end by a script test (`wiki-update.py` rule by `test_repo_url_stop.py` through the CLI; trim wiring by `test_repo_trim_wiring.py`; promote branches by `test_unsure_hold.py` through `wiki-promote.py`'s CLI), so no helper-tested-wiring-not row.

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

Verdict: FAIL. No `floor-approvals.json` exists in the artifact directory and no approval is recorded in `checkpoints.md`, so this is an unapproved FAIL. Beside it, not as the verdict: the 10 `silenced-checker` hits split as 8 `noqa: E402` on new import lines in scripts that already carry the same marker (at `3eefe7e`: `wiki-update.py` 6, `wiki-promote.py` 3, `wiki-fetch-repo.py` 2 `noqa: E402` lines, the `sys.path.insert` then import pattern), one `N802` in a test's HTTP handler, and one `F401` in a fixture repo's `compactor.py` (not a script import); this repo has no ruff or pyright setting (implement-log.md:97), so the markers silence nothing the project runs. The 4 `unfinished-work` hits are the planted content of fixture repos built to look fake or to overclaim (`aurelia-autopilot`, `scratchpad-compactor`), eval-case-writer fixtures, never run. `floor-guard.py approve-deletion` covers a deleted test only, so no tracked-exception route fits these hits; the requester decides: approve the exception in writing, drop the markers, or exclude the fixture folders from the guard (a possible guard scope issue: it reads fixture repo content as the project's code).

## 7. In scope

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/verifying-before-done/scripts/scope-guard.py check --artifact-dir C:/github.com/llm-wiki-bootstrap/.do-code-change/244-repo-ingest-code-check`

Output (quoted; the declared-glob list in the first line abbreviated here to its end, as printed it is the full list):

```
scope-guard: FAIL - 3 of 76 touched file(s) outside the declared scope (scripts/wiki-fetch-repo.py, ... , seed/llm-wiki-readme.md.tmpl, .do-code-change/244-repo-ingest-code-check/):
  [out-of-scope] framework-docs/memory-signals-sidecar-vs-frontmatter-pattern.md
  [out-of-scope] framework-docs/wiki-frontmatter-best-practices.md
  [out-of-scope] templates/CLAUDE.md.tmpl
scope-guard: exit 1 - FAIL: a touched file is outside the declared scope; route back to implement (the files are above)
```

Verdict: FAIL, no approval recorded. Suspected cause, written beside the verdict and not instead of it: `plan.md:112` declares all four Decision D files in one bullet, `- framework-docs/wiki-authoring-best-practices.md, framework-docs/wiki-frontmatter-best-practices.md, framework-docs/memory-signals-sidecar-vs-frontmatter-pattern.md, templates/CLAUDE.md.tmpl (Decision D: yes)`, with no backticks, so the guard reads only the leading path (the printed declared list shows `framework-docs/wiki-authoring-best-practices.md` alone). The three files are named in that bullet and in Mark's Decision D answer (`checkpoints.md:32`), so they are declared in intent. The remedy is a plan edit (one path per bullet, or backticks) and a re-run of this check; it is not made here.

## 8. Tests bite

Command: `uv run --project C:/Users/mark/.claude/wiki-scripts python C:/Users/mark/.claude/skills/proving-python-tests-bite/scripts/prove_tests_bite.py --check --base 3eefe7e`

Output (quoted, whole):

```
tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)
VERDICT: OFF
```

Verdict: `tests-bite: off — on demand by project setting (Mark, 2026-11-20)`. The setting's scope (read from `.claude/do-code-change.json`): a change that edits files under `scripts/` gets a hand mutation pass on its changed lines. That pass is `hand-mutation.py.txt` and `hand-mutation-result.json` (204 entries: 195 killed, 9 survived, the 9 explained, mostly equivalent mutants). Gap named in Risks.

## Risks and things this verifier could not close

- Hand mutation pass vs later fix rounds. The pass ran at step 15 and was extended in fix rounds 5 and 6. Fix rounds 9, 11, 12 and 13 changed lines in `wiki-fetch-repo.py`, `wiki-update.py`, `_source_identity.py`, `_repo_raw.py` and `wiki-promote.py` afterwards; those rounds record targeted mutants for their new tests (`implement-log.md:205,208,218,230`) but not a re-run of the full pass, which `plan.md` step 15 says to repeat "if a fix round changed a script". Layer 8 is off by the project's setting, so this is not a FAIL, but the project's own scope for the hand pass is not fully met for those lines.
- Paid evidence is stale for most cases. Run C (20261128-182920, code-check) came before fix round 14 (`e35cdf4`, the SKILL.md wording change); only the doubtful case (run D, 20261129-034527) ran on HEAD. Plan step 16's note says a round that touches a skill a case exercises makes that case's step-14 evidence stale, so the other wiki-update repo cases (code-check, fake, docs-only, readme-refetch, no-README, the live humanlayer case), the (e) non-repo cases (2026-11-25 batch) and the wiki-cycle case have not run on the final tree; fix rounds 12 and 13 (`wiki-update.py` link rules, fetcher alphabet check and clone folder) also post-date them. The script tests cover the changed script lines. Re-running them is a paid decision for Mark (plan step 16: "re-runs only those cases, on Mark's go"), handed to him in the hand-back.
- Skill-suggestion candidates for the orchestrator to file: floor-guard reads planted fixture-repo content (TODO, NotImplementedError) as the project's own unfinished work; scope-guard reads a comma-joined, unbackticked Scope bullet as one path.
- The wiki-cycle case's last result (20261126-222210) was taken from `checkpoints.md`; its report.md was not opened here.
- `test_local_folder.py` 3 failures are parked (pre-existing at the fixed point) and were not run.
- Eval cases and checks were not read, as instructed; the coverage rows for cases rest on the case ids, the plan's author check and the report.md results.
- Out-of-repo items not verifiable here: the notebook page `20-ingesting-a-source.md` (plan step 11) and the project-notebooks commit of toolset docs (checkpoints.md:123).

## Hand-back to the pipeline

- Findings layer: the two approved FAILs (spec-38, spec-40) stay open, carried to #255; the gate stops for the requester, not a route back to review. The 20 stale items hold; the orchestrator records them.
- Bar layer: FAIL, a decision for Mark (see section 6), or implement.
- Scope layer: FAIL, a plan edit (one path per bullet, `plan.md:112`) and a re-run of scope-guard; if the guard still fails after that, widen the scope out loud.

VERDICT: FAIL — findings-addressed (approved), coverage, bar-unmoved, in-scope
