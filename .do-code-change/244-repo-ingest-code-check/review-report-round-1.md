# Review report, round 1: 244-repo-ingest-code-check

Change under review: working tree (HEAD ec718ac) against merge-base a315932b4a6e5643caa48dc4847408365e7133ba (main), `.do-code-change/` left out. No untracked files. Spec source: `requirements.md` (Decisions 1-11, 7b), `plan.md` (steps 1-16, Invariants, Decisions A-G), `implement-log.md`, `checkpoints.md`.

Run notes:
- Nine lenses ran as unnamed, foreground `code-reviewer-lens` spawns. Each came back as a launch notice and its report arrived on completion. They run one tier below this reviewer.
- The rules and method text were given to each lens as file paths with line ranges to Read. Pasting was not possible: `sed` was blocked by the read-guard. The history output went to the change-risk lens the same way, as a path.
- Several lenses labelled a file "in part (diff hunks)" when they had read every changed line of it. I count that as `in full`, since step 3 defines `in full` as every changed line read, and I did not spend retries on it. Real exceptions are named in the file table.
- Fix-round discipline: this is round 1, so the whole change was reviewed.

## Summary

Findings per axis, never merged or reranked:
- Standards: 28 findings (part 1: 10, part 2a: 6, part 2b: 6, part 3: 6). Worst: important. Examples are a framework-doc heading that still says raw sources are immutable above the new exception, a constant nothing reads, and a fixture teardown that may not clear git object files on Windows.
- Spec: 24 findings (part 1: 5, part 2a: 8, part 2b: 5, part 3: 6). Worst: important. Examples are a missing-raw trim failure that is silent where the plan says "warning", a review "R" answer with no test, and old-copy reds that stem from a 404 and not from the behaviour under test.
- Change risk: 6 findings. Worst: important. Examples are repo-link URL forms that slip past the one rule (a trailing-dot host), a path with a newline that splits the raw's header list so the trim deletes the wrong text, and `--unsure-yes` as a plain flag.

The axes agree in three places. `scripts/wiki-promote.py:499` is flagged by Spec parts 1 and 2b (they rate it suggestion and important). The `wiki-authoring-best-practices.md` §3 heading is flagged by Standards part 1 and Spec part 1. The merged import comment at `scripts/wiki-update.py:57` is flagged by Standards part 1 and Spec part 1. Acting on the findings in each axis is advised, starting with the important ones.

Known and recorded, not re-raised: mutation survivor P15 and the sonnet whole-live-repo "read the raw" count.

## File table

Risk: HIGH `scripts/wiki-fetch-repo.py` (clones an untrusted repo, parses attacker-controlled paths and content into a tracked raw). MEDIUM: `scripts/wiki-update.py`, `scripts/_repo_raw.py`, `scripts/wiki-promote.py`, `scripts/_entry_checks.py`, `scripts/_source_identity.py`, `scripts/_tier_rubric.py`, `scripts/_install_tooling.py`. LOW: everything else (tests, docs, skill and agent text, templates, fixtures).

| File(s) | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| scripts/wiki-fetch-repo.py | HIGH | 1 | in full | in full | in full |
| scripts/wiki-update.py, wiki-promote.py, _repo_raw.py, _entry_checks.py, _source_identity.py, _tier_rubric.py, _install_tooling.py | MEDIUM | 1 | in full | in full | in full |
| CHANGELOG.md, INSTALL-INVENTORY.md, agents/wiki-ingester/AGENT.md + wiki-seed, framework-docs (3), seed/llm-wiki-readme.md.tmpl, skills/** text and wiki-seed pages, templates/CLAUDE.md.tmpl, wiki-seed/user-guide.md | LOW | 1 | in full | in full | — |
| tests/scripts/test_fetch_repo.py, test_fetch_repo_code.py, test_fetch_repo_rubric.py, test_quote_pieces.py, test_repo_raw.py | LOW | 2a | in full | in full | — |
| tests/scripts/test_repo_trim_wiring.py, test_repo_url_stop.py, test_unsure_hold.py, test_wiki_update_fixture_repos.py | LOW | 2b | in full | in full | — |
| tests/skills/** (PENDING.md, wiki-cycle and wiki-update cases.json, check.py, trajectory_rules.py, fixtures) | LOW | 3 | in full | in full | — |

Read-depth caveats:
- The Spec part 3 lens did not read `checkpoints.md` at all and grepped `implement-log.md`. Both are spec sources, not changed files, so this limits the Spec part 3 check of Mark's later decisions.
- The Spec part 1 lens read `scripts/_repo_raw.py` and `_tier_rubric.py` through the diff, which for a new file is the whole file.

## Standards

Part 1 (source, docs, skill text)
- [important] `framework-docs/wiki-authoring-best-practices.md:61` — the heading still reads `### 3. Raw sources are immutable — always append, never edit` and line 63 still says "Never rewrite a raw source", above the new exception at line 65, so the doc contradicts itself and the CHANGELOG's "written once" claim. Fix: retitle the heading and qualify line 63 with "except a GitHub repo raw, see below".
- [suggestion] `scripts/wiki-update.py:57-58` — the `_raw_dedup` import lost its "content dedup (task #81 P5)" comment, which now sits on the `_repo_raw` import line (a merged comment). Fix: restore it on the `_raw_dedup` line only.
- [suggestion] `scripts/wiki-update.py:58` — `SPEC_NAME` and `tier_rubric_text` are imported with `# noqa: E402, F401` and unused here; they exist only so `tests/scripts/test_global_toolset.py:284` and `tests/scripts/test_standalone.py:289` can call `_load_wiki_update().tier_rubric_text()` (G4, S15). Fix: have those tests import from `_tier_rubric` and drop the names.
- [suggestion] `scripts/wiki-fetch-repo.py` module docstring Exit line (unchanged by the diff) — "Exit: 0 saved; 2 bad input (not a repo URL, no notebook); 3 git clone failed; 4 over --max-kb." is stale: exit 2 now also means no prose and no code, and exit 3 covers ls-tree, cat-file and read failures (C2). Fix: update the line.
- [suggestion] `scripts/wiki-update.py` `is_github_repo_raw`, `scripts/wiki-promote.py` `_trim_promoted_raw`, `scripts/_repo_raw.py` `trim_repo_raw` — three copies of the "is this a github-repo raw" test; promote duplicates a check `trim_repo_raw` already makes (S2, S5). Fix: one helper in `_repo_raw.py`, called by the others.
- [suggestion] `scripts/wiki-fetch-repo.py` `fetch_repo` — now clones, parses ls-tree, reads code, checks size, renders the body and writes in one body (S13, R24). Fix: extract a `render_raw(...)` helper.
- [nit] `scripts/wiki-fetch-repo.py` `size_summary` — literal `100` three times and the default `300` twice (`fetch_repo` and argparse) (G25). Fix: named constants.
- [nit] `scripts/wiki-fetch-repo.py` `read_code` — `raise UnicodeDecodeError("utf-8", b"", 0, 1, "NUL byte")` is raised only to reach the `except` below it (G16). Fix: test for NUL and branch.
- [nit] `scripts/_repo_raw.py` module docstring — says `trim_repo_raw(raw, entry_text, keep)` but the signature has a fourth parameter `entry_path` (C2). Fix: update the docstring.
- [nit] `scripts/wiki-update.py` `add_to_wiki` — grows to 19 parameters (`keep_raw_files=None, unsure=None` added) (S14). Fix: pass the repo options as one small object.

Part 2a (script tests)
- [important] `tests/scripts/test_repo_raw.py:78` — PY9: the `sections()` helper drops the decoy heading, so the README-boundary assertions cannot see a split there; a trimmer that cut the README at that line still passes `trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest`. Quote: `return [l for l in text.splitlines() if l.startswith(("## File: ", "## Code: ")) and l != "## File: not-a-file.md"]`. Fix: remove the `l != ...` filter and assert the README section's full text up to the next `\n## ` heading.
- [suggestion] `tests/scripts/test_repo_raw.py:39`, `test_fetch_repo_code.py:46`, `test_fetch_repo_rubric.py:41`, `test_fetch_repo.py` (hunk near line 53) — the git fixture with the `nohooks` workaround is copied four times (S2). Fix: one shared helper.
- [suggestion] `tests/scripts/test_quote_pieces.py:31` — the `try: from _entry_checks import ... except ImportError: check(...)` block repeats about ten times (S2). Fix: import once at module top, as `test_quote_check.py` does.
- [nit] `tests/scripts/test_fetch_repo_code.py:238` — `summary_of()` (defined at line 184) is re-implemented inline (S2). Fix: call it.
- [nit] `tests/scripts/test_fetch_repo_code.py:127` — `abs(float(kb.group(1)) - 3.1) < 0.05` where the sibling checks compare exact values (R15). Fix: `"\ncode_kb: 3.1\n" in fm`.
- [nit] `tests/scripts/test_fetch_repo_code.py:428-429` — the comment's arithmetic is wrong: "(50 characters)" should be 51 and "(50 + 99 = 149)" should be 102 (C2). Fix: correct the numbers.

Part 2b (script tests)
- [suggestion] `tests/scripts/test_repo_trim_wiring.py:189` (and `:248`) — `raw.write_text(raw.read_text(...).replace("\n## File: docs/other.md\n", "\n## Gone: docs/other.md\n"), ...)` is never checked to have matched, so a changed raw header makes the test fail for the wrong reason (PY9). Fix: assert the old text is present before the replace.
- [suggestion] `tests/scripts/test_repo_url_stop.py:259-260` — a `ThreadingHTTPServer` and a daemon thread start at import and are never shut down, and the class-level `hits: list[str] = []` (`:243`) is shared mutable state (R18, S17, R14). Fix: start it inside a function called from the epilogue and shut it down there, or state in a comment that it is process-lifetime.
- [suggestion] `tests/scripts/test_repo_trim_wiring.py:115` and `:224` — two tests run the same non-repo `--direct` setup; the second subsumes the first's trim-line check (S2). Fix: merge into one test using `PAGE_RAW`.
- [suggestion] `tests/scripts/test_repo_trim_wiring.py:146`, `tests/scripts/test_unsure_hold.py:155` — the fake-qmd builder and `promote()` helper copied from `test_checker_hold.py:42` (S2). Fix: one shared helper imported by the three.
- [nit] `tests/scripts/test_repo_trim_wiring.py:22` — `FILES_W` unexplained abbreviation (N1, N5). Fix: `REPO_FILES`.
- [nit] `tests/scripts/test_repo_url_stop.py:435` — the TESTS tuple and `run()` wrapper differ from the flat `test_arxiv_abs.py` pattern the plan cites. Fix: correct the plan's wording or accept the structure.

Part 3 (skill eval suites and fixtures)
- [important] `tests/skills/wiki-update/check.py:174` — `shutil.rmtree(ctx["sandbox"], ignore_errors=True)` now has to remove git repos built inside the sandbox (`build_fixture_repos(sandbox)`, line 145); the sibling wiki-cycle suite has a retry-on-read-only `_rmtree` (`tests/skills/wiki-cycle/check.py:80`) and this one does not (R10). Git object files left read-only on Windows would survive the ignored error. Fix: build the repos outside the sandbox as wiki-cycle does, or use the same chmod retry.
- [important] `tests/skills/wiki-cycle/check.py:3488` — `REPO_FIXTURES = HERE / "fixtures" / "repos"` is defined and nothing reads it (R26). Writer-authored: goes back through eval-case-writer (delete it or name its caller).
- [important] `tests/skills/wiki-cycle/check.py:3489` `DOUBT = re.compile(` against `tests/skills/wiki-update/check.py:752` `_DOUBT = re.compile(...)` — two doubt vocabularies for one check, already diverged (S2). Writer-authored: goes back through eval-case-writer; one shared pattern.
- [suggestion] `tests/skills/wiki-cycle/check.py:176`, `:225-231` — `_build_fixture_repos()` executes wiki-update's whole `check.py` through `spec.loader.exec_module` (G13), though other suites import shared helpers through the shared path. Fix: move `build_fixture_repos` and the doubt pattern into a shared `tests/skills/_fixture_repos.py`.
- [suggestion] `tests/skills/wiki-update/check.py:118` — `subprocess.run(["git", "-C", ..., *cmd], capture_output=True, text=True, check=True)` discards git's stderr, so a failed fixture commit raises `CalledProcessError` with no message (R9). Fix: include stderr in a raised error, or drop `capture_output`.
- [suggestion] `tests/skills/wiki-update/check.py:751` — `_NEG = re.compile(r"\b(not|no|never|lacks?|missing|without|only|instead|...`, used at `:1516` to find a sentence that "states where the code does not back a README claim"; a sentence with a claim term and the word "only" passes (PY9). Writer-authored: goes back through eval-case-writer.

Unverified:
- Part 1: `scripts/wiki-promote.py` `_trim_promoted_raw`'s `topic_root = vault.parent if vault.name == "wiki" else vault` depends on what `vault` is in `main()`, which the lens did not read. Whether `wiki-cycle-scope.py` or other callers branch on the `promote_mode=` text for `--unsure` was not checked.
- Part 2a: task and step references in docstrings and comments may be C1 ticket lines (the prescan refuses review ids, so not raised). `test_repo_raw.py` (`make_raw`) and `test_fetch_repo_code.py` (`fetch`) run the fetcher without `WIKI_GLOBAL_CONFIG`, so they read the machine's `~/.claude/wiki-config.json`; the rubric is only printed, so no wrong pass was seen.
- Part 2b: whether `tests/skills/wiki-update/check.py` loaded with `_qmd` replaced by an exit-0 stand-in (`test_wiki_update_fixture_repos.py`) hides a setup index failure.
- Part 3: the R10 leak assumes git writes read-only object files on Windows and that `ignore_errors` skips them (not run); `DOUBT` could match the fixture's `# TODO` and pass for the wrong reason (no output shows it); the rubric claim in `trajectory_rules.py`'s comment was not checked.

Coverage (every-diff rules and pasted sections; the parts' tables are reported as one row each, `clear` only when every part's is):

| Row | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | found | part 2b `FILES_W`; clear in parts 1, 2a, 3 |
| S2 Duplicated Code | found | parts 1, 2a, 2b, 3 (duplicated type checks, fixtures, doubt patterns) |
| S3 Feature Envy | clear | all four parts |
| S4 Data Clumps | clear | all four parts |
| S5 Primitive Obsession | found | part 1 (`"github-repo"` literal three times); clear elsewhere |
| S6 Repeated Switches | clear | all four parts |
| S7 Shotgun Surgery | clear | all four parts |
| S8 Divergent Change | clear | all four parts |
| S9 Speculative Generality | clear | all four parts |
| S10 Message Chains | clear | all four parts |
| S11 Middle Man | clear | all four parts |
| S12 Refused Bequest | n/a | no subclassing in any part |
| G25 Magic numbers | found | part 1 (`size_summary`, `fetch_repo`); clear elsewhere |
| F3 Flag Argument | clear | all four parts |
| R1 Answers and mutates | clear | all four parts |
| N7 Hidden Side Effect | clear | all four parts |
| C5 Commented-out Code | clear | all four parts |
| R26 New code nothing uses | found | part 3 `REPO_FIXTURES`; clear elsewhere |
| Comments and docstrings | found | parts 1 (import comment, Exit line, signature), 2a (C2 arithmetic) |
| Names | found | part 2b `FILES_W`; clear elsewhere |
| Functions and control flow | found | part 1 (`fetch_repo` S13, `add_to_wiki` S14, `read_code` G16, F401 re-export) |
| Classes, modules and boundaries | found | part 3 (G13 `exec_module` coupling) |
| Error handling | found | part 1 (G4 F401 re-export), part 3 (R9 swallowed stderr, R10 rmtree) |
| Boundary conditions | clear | all parts |
| Tests (T/R rows) | found | parts 2a (R15), 2b (R14, S2), 3 |
| Refactoring and scope | found | part 1 (R24: merged import comment); clear elsewhere |
| PY1-PY8, PY11 | clear | no cast, Any, unions, async, third-party imports or deprecated APIs in any part (PY4-PY6 n/a: no async) |
| PY9 test passes for the wrong reason | found | parts 2a (`sections()` filter), 2b (replace never checked), 3 (`_NEG`) |
| PY10 unittest-style | clear | house style is plain functions with module-level `check()` |

Well built: the 35 fetcher cases pin the cap at exactly 1024 and 1025 bytes with byte-exact fixtures; the tests compare against known literals (exit code, named output and file bytes); `_repo_raw.split_sections` fails closed on an ambiguous heading; the fixture seam names the `<owner>__<name>` split and raises on a bad folder or an existing target.

Checks made:
- Standards part 1's second bullet ("`scripts/_repo_raw.py` is not the only place a raw is trimmed ... No separate finding") was not a finding and is left out of the list above; its content is covered by the `framework-docs/wiki-authoring-best-practices.md:61` finding.

## Spec

Part 1 (source, scripts, skill and agent text, docs)
- [suggestion] `scripts/wiki-promote.py:499` — `_trim_promoted_raw` returns silently when the raw file is missing, so the stated failure warning never prints.
  - Intent: "the trim raises (raw missing, unreadable) → a warning printed, the entry is still promoted, exit code unchanged" (plan.md, Step 7 Failures).
  - Code: `if not raw.is_file() or str(split_frontmatter(...)...) != "github-repo": return`, with no `_warn`.
  - Affected: the notebook owner; a repo entry whose raw is gone promotes with no warning.
  - Fix: `_warn` before that return when the raw is missing; keep the silent return only for a non-repo raw.
- [suggestion] `scripts/wiki-update.py:950-952` — the refusal text for a route refused when the named raw exists and is `type: github-repo` still says "a README alone is not the repository".
  - Intent: "the refusal must name the real cause" (checkpoints.md, fix round 7); Decision G's route refusal is a wrong-route case.
  - Code: `return (f"Refusing: {url} is a GitHub repository; a README alone is not the repository. Run:\n"` (reached from the rule at `:967-976` for `fetch_only`, `no_raw`, `is_url`, a page `--source`).
  - Affected: a worker or user who already fetched the repo is told it was a README alone.
  - Fix: branch on `is_github_repo_raw(...)`: when the raw is good, say the route is refused and name the one that works.
- [suggestion] `framework-docs/wiki-authoring-best-practices.md:61` — the §3 heading still reads as an absolute rule, and line 65 says the pipeline trims a repo raw without the exceptions the code applies (another entry cites it, raw not in `raw/`, ambiguous raw: `_repo_raw.py:85-115`).
  - Intent: "the rule and the repo exception live once, in wiki-authoring-best-practices.md §3 (lines 61-65)" (plan.md, Decision D).
  - Fix: retitle §3 and add "unless another entry cites it".
- [nit] `scripts/_repo_raw.py:72` — the keep rule's path boundary `(?![A-Za-z0-9_/-]|\.[A-Za-z0-9_/-])` allows a sentence-final `.` after the match, which plan.md ("not path characters `[A-Za-z0-9_./-]`") does not. Disclosed in implement-log step 5; no real case found. Fix: amend the plan wording or say so there.
- [nit] `scripts/wiki-update.py:57` — the import comment is merged (`# noqa: E402 — a repo raw is trimmed after filing (task #244) — content dedup (task #81 P5)`), so the dedup comment sits on the wrong import. Fix: put it back on the `_raw_dedup` import at `:56`.

Part 2a (script tests)
- [important] `tests/scripts/test_repo_raw.py:271` (`trim_leaves_a_raw_another_entry_cites_untouched`) — the plan's "another entry (filed or staged) cites" rule is tested only for a filed citer.
  - Intent: plan Step 5 Failures, "another entry cites the same raw → untouched, reason printed".
  - Code: `scripts/_raw_dedup.py:74`: `for base in (topic_root / "wiki", topic_root / "_inbox" / "proposed"):`; `Grep "proposed|_inbox"` on `test_repo_raw.py` finds nothing.
  - Affected: a staged entry that cites a repo raw can be trimmed at promotion with no test noticing.
  - Fix: add a case with a staged entry under `_inbox/proposed/` that cites the raw, asserting it is left whole with the reason.
- [important] `tests/scripts/test_fetch_repo_code.py:1`, `tests/scripts/test_fetch_repo.py:56-60` — plan drift: Steps 1 and 2 "done when `tests/scripts/test_fetch_repo.py` passes with its fixture repo extended" and the Invariant "exit 3 gains a check in step 2" place the checks in `test_fetch_repo.py`, but they were written in a new file (e.g. `clone_failure_exits_3_with_no_raw` at `test_fetch_repo_code.py:356`). The freeze record has no entry for `test_fetch_repo.py` (the "unfrozen with a reason: Decision 11" is only in `implement-log.md:15`), and the helper there gained `-c core.hooksPath=`, which the Invariant does not list. Fix: amend the plan's done lines and Invariant to name `test_fetch_repo_code.py`, and record the `test_fetch_repo.py` changes in the freeze record with a reason.
- [suggestion] `scripts/_repo_raw.py:128` with `tests/scripts/test_repo_raw.py:83`, `:177` — plan Step 5 says the match goes through `raw_key` on the raw side, but every keep fixture's raw is plain text; a mutant `key in _squash(section)` without `_norm_quotes` passes all keep tests. Fix: a doc whose raw holds `It&#x27;s` and an entry that quotes it plainly.
- [suggestion] `tests/scripts/test_fetch_repo_code.py:150` — plan Step 1 Failures lists `a.js.map`, `types.d.ts`, `deps.lock` as left out; `GENERATED_NAME_ENDS = (".d.ts", ".map", ".lock")` (`scripts/wiki-fetch-repo.py:65`) is unreachable for `.map` and `.lock` since neither has a code suffix, so the outcome holds without the marker (`implement-log.md:16` concedes it). Fix: drop the two unreachable markers from the plan rule, or accept that the outcome is what is pinned.
- [suggestion] plan Trim keep rule against `scripts/_repo_raw.py:72` — plan.md still carries the literal `[A-Za-z0-9_./-]` rule while `test_repo_raw.py:224-239` pins "See docs/guide.md." as naming the file; implement-log.md:38 calls it a deviation. Fix: amend the plan text.
- [nit] plan names `trim_repo_raw(raw, entry_text, keep)`; the code has `entry_path` and fail-closed guards (`_repo_raw.py:90-105`) the plan does not list: enforced but undocumented, stale intent. Fix: amend the plan.
- [nit] `tests/scripts/test_fetch_repo_code.py:105` — plan Step 1 says `src/app.py` and `package.json` are each "fenced"; only app.py's fence is checked. Fix: assert the `json` fence.
- [nit] `implement-log.md:21-22` lists Step 2 test names that do not exist in `test_fetch_repo_code.py` (e.g. `size_summary_lists_extension_rows_plus_the_left_out_files_with_reasons`). Log drift.

Part 2b (script tests)
- [important] `scripts/wiki-promote.py:499` — a missing raw is skipped silently, so the plan's "raw missing → warning" never prints, and no test covers it.
  - Intent: "the trim raises (raw missing, unreadable) → a warning printed, the entry is still promoted, exit code unchanged" (plan.md, Step 7 Failures).
  - Code: `wiki-promote.py:499-500` `if not raw.is_file() or ...: return`; only the `except (OSError, ValueError)` at `:504-505` warns.
  - Affected: the notebook owner, whose staged repo entry is promoted with its raw silently untrimmed.
  - Fix: warn "the raw was not trimmed (<raw_path> not found)" when the entry's raw_path is not a file, and add a test that deletes the raw before `--auto --slug` and asserts the warning (`test_repo_trim_wiring.py:190-201` corrupts a section instead).
- [important] `tests/scripts/test_unsure_hold.py:1065-1076` — the `--review` "R" answer is untested.
  - Intent: "`--review` on an unsure entry whose answer is S or R → not promoted and `yes_at` still null" (plan.md, Step 9 Failures).
  - Code: `wiki-promote.py:812-813` `if choice.startswith("r"):` moves the entry to rejected; the test only feeds `stdin="s\n"` (line 1071).
  - Affected: a mutant that promotes on R passes the suite.
  - Fix: add a case with `stdin="r\n"` asserting not filed and `yes_at` null. Do not assert "still staged": R rejects the entry.
- [important] `tests/scripts/test_wiki_update_fixture_repos.py` (whole file) — the fixture-names check is missing.
  - Intent: "each fixture `<owner>/<name>` is verified not to exist on GitHub (an unauthenticated HEAD request … returns 404) … a name that exists fails the step" (plan.md, Step 12 Expected (names)).
  - Code: no HEAD request or 404 assertion anywhere in the file; the only evidence is `implement-log.md:81`, a claim.
  - Affected: if a fixture name is ever registered on GitHub, the old-copy red reason is wrong and nothing fails.
  - Fix: add a check, or a named manual step with its output in the log, that the HEAD for `https://github.com/llmwiki-fixture-1mqe8ajz7v/tiny-example` returns 404.
- [suggestion] `tests/scripts/test_wiki_update_fixture_repos.py:1312` against `:1385-1394` — the docstring says "No check here touches the network", but `clone_without_the_env_mapping_exits_3_with_no_raw` runs the fetcher with no `--clone-from`, a live clone of github.com; it passes for any clone failure, offline included. Fix: correct the docstring, or point the no-mapping run at an unreachable local path (the plan asks for the exit-3 run, so keep the case).
- [suggestion] `tests/scripts/test_unsure_hold.py:1129-1138` — the real-problem test covers only a missing target_folder; plan Step 9 names bad JSON and an uncorrected checker `fix`. Code: `wiki-promote.py:387-397`, ordering check at `:774` before `:781`. Fix: add a checker-fix-with-unsure case asserting the checker text and no "repo legitimacy unsure".

Part 3 (skill eval suites and fixtures)
- [important] `tests/skills/wiki-update/check.py:1423-1426` — the old-copy reds for cases (a), (c) and (d) come from a 404 on the fixture bare link, not from the behaviour the requirement names, and the implementer says otherwise.
  - Intent: "A red whose only cause is the 404 is reported to Mark as such and the case goes back to the writer as `replay`, never counted as proof." (plan.md, step 14)
  - Code: `check.py:1424` `add("exactly one new entry, in _inbox/proposed/", ...)` fails on the old copy because no entry is written; `implement-log.md:82` records the old copy's `HTTP Error 404` and states "Red reasons for step 14 therefore stand as the plan states them."
  - Affected: cases (a), (c), (d) and the wiki-cycle (d-report) case; their red proves nothing about the new behaviour.
  - Fix: route the fixture README over the same seam (or stub `raw.githubusercontent.com`) so the old copy reaches the fixture, or record these reds as `replay`; correct the implement-log claim.
- [important] `tests/skills/wiki-update/check.py:1423-1540` — no check that the session ran none of the repo's code.
  - Intent: "The check reads the code, never runs it" (requirements.md, Decision 6).
  - Code: `bash` is used only for the promotion and raw-write checks (`check.py:1415`, `1439`, `1483`); the fixture `main.py:3` is `exec("".join(chr(c) ...))` and its README says `python main.py`.
  - Affected: the repo owner, if a session runs the fixture's entry point or `pip install`; no case would catch it.
  - Fix: add a check on Bash commands that run or install a fixture's files, through eval-case-writer.
- [important] `tests/skills/wiki-update/check.py:1427-1435` and `:562-569` — the (d) and fake-repo prompts were edited by the editing session, and the branch comments record tuning after a paid run.
  - Intent: "the editing session does not read the suite's cases while it edits" (requirements.md, test rules); "the writer returns cases, `check()` branches and seed files" (plan.md, Testing Decisions).
  - Code: `check.py:1438-1440` says "2026-11-25 paid run, opus"; `:562-569` replaces the skill's "make the reasonable choice" with "put that question in your final reply".
  - Affected: the (d) and fake verdicts; a pass may come from the harness wording, not the skill.
  - Fix: send the branches and prompts back through eval-case-writer; do not rewrite assertions here.
- [suggestion] `tests/skills/wiki-cycle/cases.json:75` (and `tests/skills/wiki-update/cases.json:65-66`) — Decision 7b says the looks-fake item is "raised first and loudly… before the unsure ones"; no case has an unsure and a looks-fake item together, and Decision 9 (no README) has no case. Both appear only in the implementer's `not_covered` note. Fix: add a mixed case through eval-case-writer, or keep the gap named.
- [suggestion] `tests/skills/wiki-update/check.py:98-122` — plan step 12 asks that each fixture name be verified absent from GitHub; the code has no such check, and the only record is `implement-log.md:81`. Fix: an automated unauthenticated HEAD check, or record each seed name in the log.
- [nit] `tests/skills/wiki-update/check.py:1530-1538` — "entry names the date it was looked at" passes on any `20xx-xx-xx` in the entry, so a source date satisfies it; Decision 7b asks for the date of the look.

Unverified:
- Part 1: whether the silent path at `wiki-promote.py:499` is reached in a real run (needs a staged repo entry whose raw is deleted before promotion; not run). Whether any caller other than the refusal depends on the README-only refusal text was not checked outside part 1.
- Part 2a: whether `tests/scripts/test_repo_trim_wiring.py` covers a staged citer (not read). The plan's "depth 2 or less" is undefined; the code counts path components (`wiki-fetch-repo.py:117`, `test_fetch_repo_code.py:386`), and under a directory-count reading `src/pkg/mid.py` would be depth 2, not 3.
- Part 2b: `implement-log.md:81` says the fixture names return HEAD 404 (no network tool, not run). `implement-log.md:28` names `repo_raw_filed_through_raw_path_is_filed_as_before`, which is not in `test_repo_url_stop.py`; the closest is `github_repo_type_raw_through_raw_path_files_the_entry` at line 479. `test_repo_trim_wiring.py:749-750` compares `str(elsewhere)` with the child's `Path.cwd()`, which Windows 8.3 short names could break; not run. `implement-log.md` fix rounds 1-8 were only grepped.
- Part 3: whether wiki-update's sandbox is a git repo (if so `repos/<name>/.git` nests in a notebook commit; the wiki-cycle comment at `check.py:171-173` says the sandbox is the notebooks repo). PENDING.md line 9 names `test_fetch_repo_code.py`, which plan.md does not name; existence not checked. The owner 404 in `implement-log.md:81` is a recorded claim, not re-run. Whether the fetcher prints the rubric that `trajectory_rules.py:23-24` now credits was not read. `checkpoints.md` was not read by this lens.

Coverage (one row per Decision, plan step or invariant; `clear` only when every part's row is):

| Item | Verdict | Search |
|---|---|---|
| D1 raw layout, trim at filing and promotion | found | trim wiring clear; missing-raw warning (`wiki-promote.py:499`) |
| D2 fetcher changes | clear | `wiki-fetch-repo.py` diff, `code_tier`, `select_code`, `read_code`, `size_summary` |
| D3 selection rule, 300 KB cap | clear | `code_tier`, SKIP_DIRS, `max_code_kb * 1024`; boundary at 1024/1025 bytes tested |
| D4 bare repo stop, one rule | clear | `wiki-update.py:967-976`; Grep `github_repo_url` in scripts; 74 stop tests read |
| D5 README-only raw re-fetched | found | refusal message wording (`wiki-update.py:950-952`) |
| D6 reading only, nothing run | found | no check that no fixture code runs (part 3) |
| D7 unsure hold | found | hold clear in code; `--review` R untested; checker-fix ordering untested |
| D7b looks fake | found | prefix is instruction text only; no case with unsure plus fake together |
| D8 docs only, D9 no README | found | D8 case exists; D9 has no case |
| D10 Code sanity check section | clear | SKILL step 4 diff |
| D11, A, B, C, E, G | found | cases (a)-(e) present; reds from 404 (part 3); C and E clear |
| D (framework docs) | found | §3 heading and line 65 |
| Steps 1, 2, 4, 5 tests | found | staged citer untested; plan names `test_fetch_repo.py` while tests are in a new file |
| Steps 3, 6, 7, 8, 9 tests | found | missing-raw warning, R answer, checker-fix ordering untested |
| Step 12 seam | found | names check missing |
| Step 14 red reasons | found | part 3 finding 1 |
| Step 13 provenance | found | part 3 finding 3 |
| Invariants (blob/gist, /tree/, arXiv ordering, exit codes, flags) | clear | `github_repo_url`, `GITHUB_BLOB_RE`, wiki-fetch-repo exit paths; stop sits before reuse (`wiki-update.py:976-980`, reuse at `:1036`) |
| Exclusions and Out of Scope | clear | diff touches only listed files; `_tier_rubric.py` moves code verbatim |
| Live case `repo-whole-github-live-staged` | clear | its kind is not in `REPO_KINDS` (`check.py:750`, `:1423`) |

Well built: the repo-link gate sits before any write and before reuse; the keep-raw refusal runs before any write (`wiki-update.py:1100-1111`); the dry-run trim sits inside the `if not dry_run` branch (`wiki-promote.py:526`); the unsure state is kept apart from the problem string so a real problem still wins; the trim fails closed; the fixture seam raises on a folder without `__` (`check.py:109`) and on an existing target (`:112`), and the clone URL ends in `.git` so the insteadOf mapping applies.

Checks made:
- The Spec part 2b coverage found every plan Expected and Failures bullet for steps 3, 6, 7, 8 and 9 present in a test, apart from the three gaps above (missing raw, R answer, checker-fix).
- The Spec part 1 lens read `implement-log.md` and `checkpoints.md` in full. The Spec part 3 lens did not read `checkpoints.md`.

## Change risk

Triage (the file table above gives the read depth): HIGH `scripts/wiki-fetch-repo.py`; MEDIUM `wiki-update.py`, `_repo_raw.py`, `wiki-promote.py`, `_entry_checks.py`, `_source_identity.py`, `_tier_rubric.py`, `_install_tooling.py`. The history of every removed line came from `removed-line-history.py` (exit 0, whole output read).

- [important] `scripts/wiki-update.py:976` — the one repo-link rule only fires on URL forms `github_repo_url` accepts, so a local `--source` with a `--source-url` in another form files a README-only entry.
  - Code: `repo_link = next((u for u in (source_url_override, source) if github_repo_url(u)), None)`; `scripts/_source_identity.py`: `host = re.sub(r"^www\.", "", (parts.hostname or "").lower())`.
  - Scenario (one call): `--source summary.md --source-url https://github.com./owner/repo --raw-path raw/readme-only.md --direct`. The trailing dot keeps the host at `github.com.`, so `repo_link` is None, the gate is skipped and the README-only raw is filed. `github.com/owner/repo` (no scheme) and `git@github.com:owner/repo.git` pass the same way. `tests/scripts/test_repo_url_stop.py` varies the URL forms only for `--source`, plus `.git`, `www.` and `?query` on `--source-url`.
  - Fix: normalise the host (strip the trailing dot, accept a scheme-less github host) for `source_url_override` too, and add these forms to the test.
- [important] `scripts/wiki-update.py:1105-1110` (`is_github_repo_raw`) — "made by the fetcher" is one frontmatter line, `return str(split_frontmatter(...)[0].get("type") ...).strip() == "github-repo"`, and `test_repo_url_stop.py:165` writes a hand-made raw with `type: github-repo` and expects it filed, so a worker can pass the gate with a forged type line.
  - Fix: require a marker only the fetcher writes (its header lists plus a `## Size summary`), or record the fetched raw's hash in the sidecar.
- [important] `scripts/_repo_raw.py:383` (`_listed`, `re.search(rf"^{re.escape(heading)}\n\n((?:- `[^\n]+`\n)+)"`) with the `scripts/wiki-fetch-repo.py` header `body += [f"- `{f.as_posix()}`" for f, _ in texts]` — `prose_files` (lines 85-100) does not screen control characters, so a path containing a newline ends the header list.
  - Scenario by a repo owner: files `README.md`, `a.md`, `b<LF>c.md`, `z.md`; the entry cites only the README. The trim then finds README and `a.md` only, `a.md` (not wanted) runs to the end of the body, and `z.md`'s text is deleted. "Not kept" lists only `a.md`, so `z.md` has no link.
  - Fix: refuse or skip paths with control characters at fetch, and have `split_sections` fail when a `## File:` heading exists that is not listed. The unscreened suffix also feeds the code fence info string (`wiki-fetch-repo.py`, `fence` line).
- [important] `scripts/wiki-promote.py:692` (`--unsure-yes`) with `agents/wiki-ingester/AGENT.md:38` — release of the hold is a plain flag. The only prohibition is in `skills/wiki-cycle/SKILL.md` ("Never run `--unsure-yes` here"); AGENT.md says promotion is "someone else's job" but never names `--unsure-yes`.
  - Fix: name it in AGENT.md's never list and its wiki-seed page, or require a user-typed token. (The plan accepts this trade-off for `checker-corrected`: Decision text, "Known trade-off".)
- [suggestion] `scripts/_repo_raw.py` `wanted = is_readme or path in keep or (kind == "File" and (...))` keeps quoted sections only for doc files, and `scripts/wiki-lint-mechanical.py:722-723` re-checks quotes against the trimmed raw, so a code quote that passes the gate warns "not found" after the trim. The SKILL text accepts this (Decision C). Fix: keep code sections a quote names, or refuse code quotes at the gate.
- [suggestion] `/tree/<branch>` and `raw.githubusercontent.com/.../README.md` are not repo links and are fetched as a page (`test_repo_url_stop.py:78-88` pins this). Confirm README-alone filing for these is intended.

Regressions: none found. Searched the removed-line history for `core.quotePath` and `ls-tree` (34e933d, FIX: now `-z`, still object-based), `topic_candidate` (b8654ef, replaced by `resolve_topic_path`, same behaviour), `if args.staged or args.direct` (111b230, kept as `elif`), `print_tier_rubric` (moved verbatim) and the `check_quotes` loop (moved to `quote_pieces`, same logic).

Untested changes:

| Function | Risk | Not covered |
|---|---|---|
| repo-link rule, `wiki-update.py:976` | HIGH-adjacent | `--source-url` with trailing dot, scheme-less, ssh forms |
| `is_github_repo_raw` | HIGH-adjacent | forged `type` line (pinned as accepted) |
| `_repo_raw._listed` / `split_sections` | MEDIUM | newline paths |
| `read_code`, symlink blobs (mode 120000) | MEDIUM | none; cleared (blob bytes read through `cat-file`, a symlink yields its link text) |
| `fence_for`, suffix | LOW | backtick or newline suffix |

Coverage (history read for all: yes, whole file, exit 0):

| File | Risk | Read depth | History | Tests |
|---|---|---|---|---|
| scripts/wiki-fetch-repo.py | HIGH | in full (diff plus working-tree 84-100, 236-244) | yes | yes: test_fetch_repo*.py |
| scripts/wiki-update.py | HIGH-adjacent | in full (diff) | yes | yes: test_repo_url_stop, test_repo_trim_wiring |
| scripts/_repo_raw.py | MEDIUM | in full (new file) | n/a (new) | yes: test_repo_raw.py |
| scripts/wiki-promote.py | MEDIUM | in full (diff) | yes | yes: test_unsure_hold.py |
| scripts/_entry_checks.py | MEDIUM | in full (diff) | yes | yes: test_quote_check, test_quote_pieces |
| scripts/_source_identity.py | MEDIUM | in full (diff) | n/a (additive) | partial: test_repo_url_stop |
| scripts/_tier_rubric.py | MEDIUM | in full (new file) | n/a (new) | yes: test_fetch_repo_rubric.py |
| scripts/_install_tooling.py | MEDIUM | in full (diff) | yes | by name only: test_install_manifest.py, not opened |

Unverified:
- urllib's behaviour for `github.com.` and `/tree/` URLs (no network run).
- `_trim_promoted_raw`'s topic root when the vault is a `wiki` folder (`wiki-promote.py`, `topic_root = vault.parent if vault.name == "wiki" else vault`).
- Whether a path with a newline reaches git as a single argument (traced only).

Well built: the trim fails closed on a duplicate heading (`AmbiguousRaw`) and on a second citer (`citing_entries` scans `wiki/` and `_inbox/proposed/`), writes atomically, and is idempotent through the `trimmed:` guard; `read_code` reads blob bytes through `cat-file`, so the cap is checked before each read.

Limits: no shell and nothing run; the 1680-line diff and the history file were read whole; skill and doc text was read only where the diff shows it.

Checks made:
- The change-risk lens put its second finding (`is_github_repo_raw`) as a nested sub-bullet; it is listed above as its own top-level finding, since it is a separate defect with its own fix.

## needs-a-human

None of the findings is in auth, authz, tokens or sessions, or a production-data migration, and a spec resolved, so the no-spec line does not apply. Entries: 0.

The `--unsure-yes` finding (release of the unsure hold by any session) and the newline-path finding (the trim deletes a raw file's section) are the two nearest to that line. A person may want to look at them before the change moves on.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
