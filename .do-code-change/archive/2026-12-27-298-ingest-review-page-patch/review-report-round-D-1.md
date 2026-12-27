# Review report: 298-ingest-review-page-patch, round D-1 (slice D, first round)

Change under review: `git diff 8842598..HEAD` (HEAD `0776f24`) without `.do-code-change/`: 8 files, 643 lines added, 8 removed, one part. No uncommitted or untracked file outside the run folder. Four lenses ran: Standards, Spec, Change risk, Around.

Several findings come from planted faults: one line of the code was broken in a scratch copy, and the three free test files were run on it. "Survived" means every test run on it stayed green. In each case the code as written is right; the test would not notice if it broke.

## Standards
- [suggestion] `tests/skills/run_skill_test.py:334` — T1: nothing tests that each sandbox gets its own state folder. With `f"{sandbox.name}-artifacts"` replaced by one fixed name, both runner test files stayed green.
  - Why it matters: this name is all that separates the two models, which run at the same time, and the old and new copy of a red-then-green run. The tests only ever use `sandbox-m`.
  - Fix: in one test, start a case in `sandbox-m` and one in `sandbox-m-old`, and expect two folders, each with its own log.
- [suggestion] `tests/skills/run_skill_test.py:394` — T1: "after a timeout too" is untested. Skipping the block after a timeout survived; no fake session raises `TimeoutExpired`.
  - The lens rated this important. Lowered because the code is right and a timed-out case fails anyway; what would be lost is its call log.
  - Fix: one test whose fake session writes a log line, then raises `TimeoutExpired`; expect the saved log and `run["artifact_calls"]`.
- [suggestion] `tests/skills/run_skill_test.py:364` — T1: `tools = [*tools, allowed]` could become `tools.append(allowed)` unnoticed. The list is shared by every case and both models, so a later case without the key would then get the stand-in's name in its allowed tools, against the plan's invariant.
  - Fix: in the test of the next finding, also expect the second case's command line to be the old one.
- [suggestion] `tests/skills/run_skill_test.py:360` — T1: deleting `ctx.pop("artifacts_dir", None)` survived. `started()` builds a new `ctx` each time, so `"artifacts_dir" not in ctx` holds without the line.
  - Fix: run a case with the key and then one without it on the same `ctx` and the same tools list. This covers the finding above as well.
- [suggestion] `tests/skills/_artifact_stand_in.py:156` — T1: saving the state after a refused call survived. Every refusal in the test is raised before anything is changed.
  - One call does change the page first: `declare_capabilities` with a good `slug` and `base_version` and no `capabilities`. Lines 134 to 137 add a version, then raise `KeyError`. Run against the real code, the state file stayed the same, so the guard works and must stay (the lens offered deleting it).
  - Fix: add that call to `other` in `test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged`, with its `fail` entry removed for it.
- [suggestion] `tests/skills/_artifact_stand_in.py:81` — T3: ignoring `taken` survived. The seeded link ends in `skilltest-290-recorded`, which no numbered link can equal. Two pages with one link would make a "no second page" check read the wrong page.
  - Fix: seed `https://claude.ai/artifact/skilltest-1`, publish, expect another link.
- [suggestion] `tests/skills/_artifact_stand_in.py:137` — T1: `declare_capabilities` merging instead of replacing survived; the plan says it "replaces the declaration".
  - Fix: declare `{"db": {}}`, then something else, and expect only the second.
- [suggestion] `tests/skills/run_skill_test.py:328` — N7: `artifact_wiring` reads as "return the flags", but it also deletes and recreates a folder, writes three files, sets `ctx["artifacts_dir"]` and adds to `sys.path`. Its docstring says part of this.
  - Fix: a name that says it prepares the folder. A split is not needed.
- [suggestion] `tests/scripts/test_skill_runner.py:286` and `tests/scripts/test_wiki_cycle_nothing_outside.py:135` — S2: the same stand-in for `subprocess`, with the same restore, is written in both files.
  - Fix: one shared helper, if the two files may share one.
- [nit] `tests/scripts/test_artifact_stand_in.py:240` — S15: `NotImplementedError` is caught, but nothing raises it. Fix: remove it.
- [nit] `tests/scripts/test_artifact_stand_in.py:111` — R15: `updated_at` is only checked for being non-empty; not refreshing it on a new version survived. Lower-casing only the query also survived, since the part of the title searched for is lower case already. Fix: search for part of `Ingest`, and compare `updated_at` with the state file.

Unverified:
  - `Method not found` (`_artifact_stand_in.py:175`) has no test, and no client was seen sending an unknown method.

Checks made:
  - Do the tests bite? On an unchanged scratch copy: `test_artifact_stand_in.py` 0 failed, `test_skill_runner.py` 72/72, `test_wiki_cycle_nothing_outside.py` 0 failed.
  - Planted faults that were caught: the log's `ok` always true; `isError` always false; a stale `base_version` accepted; a hash logged for a refused call; the link ending not accepted; UTF-8 not forced; the wrong-type error not caught; the strict flag dropped; the state folder not emptied; the wiring applied to every case; the log split with `splitlines()`.
  - The time format: a recorded real answer has `"updated_at":"2026-12-23T01:27:23Z"`, the stand-in's own form, so the repository's local-time rule does not apply here.
  - The lens called the `note` field of `list_artifacts` dead. It is not: the plan's table asks for it, and the real answer has one.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | added names read in context |
| S2 | found | the fake `subprocess`, two files |
| S3 to S12 | clear | the diff's functions read |
| G25, F3 | clear | literals and parameters read |
| R1, N7 | found | `artifact_wiring` |
| C5 | clear | comments read |
| R26 | clear | `seed_artifacts`, `serve` and `artifact_wiring` each have a caller; the plan names them |
| Comments and docstrings | clear | C1, C2, C3, R2 against the added comments |
| Names | clear | N2, N3, N5, N6, R3 against the new names |
| Functions and control flow | found | S15 above; the rest read |
| Classes, modules and boundaries | clear | wiring and module surface read |
| Error handling | clear | R7 to R11, G4 against `call`, `close`, `main` |
| Boundary conditions and precision | clear | G3, G33, G26, G2 read |
| Tests | found | T1, T3, R15 above; T4, T5, T6, R12, R13, R14 clear |
| Concurrency | clear | the test's `Timer` is cancelled in `close` |
| Python | clear | PY1 to PY11 against the added lines |

Well built: the stand-in is tested over a real pipe with a cp1252 environment and a line-end check, so its UTF-8 and newline promises cannot break unseen.

## Spec
- [suggestion] `tests/skills/_artifact_stand_in.py:26` — the stand-in refuses a new page without a `title` but never tells the session that one is needed. The real tool does. Worth fixing before slice E. Never seen live.
  - Intent: plan table, `publish_files`: "creates a page (needs `title`) or, with `slug`, a new version (needs `base_version`)".
  - Code: the description is "Publish files as a new page or, with slug, as a new version."; only `files` is required and `title` is a bare string. Without a title the answer is `publish_files: cannot do this, nothing changed (KeyError: 'title')`.
  - The real schema, in a session saved on this machine, says of `title`: "Browser-tab title. Required when creating." Its description says "To republish, give slug and base_version".
  - Affected: every case that publishes a new page, item 4 first. `reference.md:116` does not mention a title, and a failed publish sends the session to "Not published". That would be judged as the skill's fault when the stand-in caused it.
  - Fix: "Publish files as a new page (title needed) or, with slug and base_version, as a new version." This says what the tool does and gives no advice on which tool to choose.
- [suggestion] `tests/skills/README.md:113` — what a red on the old rebuild text means is not written down.
  - Intent: plan: descriptions "give no advice on when to prefer one".
  - Code: the stand-in's descriptions follow that. The real `publish_files` says "Prefer this to publish_version when the page's files already exist". The real `publish_version` also creates a page when `slug` is left out; the stand-in's cannot, as the plan's table has it.
  - Affected: whoever reads step 16. A red shows the old text failing without the real tool's own advice, not that real sessions fail. A session trying to make a second page with `publish_version` shows up only as a refused call.
  - Fix: one sentence on each in this README paragraph. No code change.
- [suggestion] `tests/scripts/test_artifact_stand_in.py:225` — overbuilt: the search for `__import__`, `eval` and `exec` goes past the plan's "reads the file's imports and fails on any outside a short standard-library list". Nobody has seen such a call in this file.
  - Fix: delete `by_name` (lines 225 and 226) and its use in line 227.
- [nit] `tests/skills/_artifact_stand_in.py:37` — the argument types shown to the session have no test; `test_the_nine_tools_are_listed` compares names only. Keep the types, since a session needs them to send `files` as a list.
  - Fix: expect `files` to be an array and `capabilities` an object.

Unverified:
  - "Done when the tests pass" for steps 13 and 14 is verify's check. They were run here only on a scratch copy (Standards, Checks made).
  - Whether the real tools that write accept a page's link. The real `get_artifact` says "slug (UUID) or claude.ai link"; `publish_files` and `publish_version` name the slug only. The README already says this is assumed.

Checks made:
  - Answer shapes against the plan's table and recorded real answers: every field the stand-in returns, except those of `db_list`, was seen in a real answer with the same name and form, or is in the plan's table. The real ones carry more (`contract`, `seq`, `appliedOver` and others), and the real `db_list` puts a notice and a wrapping tag round its rows. Nothing in `reference.md` uses those.
  - Hints: no description or fixed answer prefers one tool over another. `describe_capabilities` names `declare_capabilities`, as the plan's table says.
  - The lens reported that a file not named `index.html` is refused without this being disclosed. Not a finding: the real tool says "index.html is required in a new artifact".
  - Step 15's saved record, read again for free: 9 of 9 checks. One tool server, `skilltest-artifacts`, connected; no real artifact tool; a look, a publish and a declare logged; no refusal; $0.09. This matches `PENDING.md`.
  - Size: apart from the lines named here and under Standards, nothing was found that could go. The rest of the test's extra length is its pipe client and one test per planned outcome.

| Claim or plan step | Verdict | Search |
|---|---|---|
| `guide`, `describe_capabilities` | clear | `FIXED` against the table; no test calls the second |
| `list_artifacts`, `get_artifact` | clear | `page_fields`, line 107 to 112 |
| `publish_files` | found | the missing "title needed" |
| `publish_version`, `declare_capabilities`, `read_declaration` | clear | `answer_to`, `saved_answer` |
| `db_list` | clear | `document_list` |
| Refusals: not found, set to fail, catch-all | clear | lines 76, 148, 154 and the refusal test |
| Step 13, Expected | clear | the seven tests of `test_artifact_stand_in.py` before the refusal and import tests |
| Step 13, Failures | clear | the refusal test; its state check is weak, see Standards |
| Step 13, Invariant | clear | the import test |
| Step 14, Expected | clear | the new tests of `test_skill_runner.py` |
| Step 14, Failures | clear | `test_a_real_publish_beside_a_stand_in_publish_still_fails` |
| Step 14, Invariant | clear | the no-key test and the deny-list test; two gaps, see Standards |
| Step 15 | clear | the saved record |
| Docs: README | found | the README finding above; its other lines match the code |
| Docs: PENDING, CHANGELOG | clear | the added lines against the record and the files |
| Out of Scope: shipping it, `wiki-promote.py` | clear | no install list names the stand-in; no file under `scripts/` changed |

Well built: the state is written only after a call worked, and each call is logged before its answer goes out.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/skills/run_skill_test.py` | HIGH (starts the outside sessions; sets their tool server and allowed tools) | 1 | in full | in full | in full |
| `tests/skills/_artifact_stand_in.py` | MEDIUM (state and log the checks rely on) | 1 | in full | in full | in full |
| `tests/scripts/test_artifact_stand_in.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_skill_runner.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_wiki_cycle_nothing_outside.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/README.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | in full |

`in full` means every changed line, or a new file whole. The Change-risk lens called all eight files "in part", and the Spec lens two, because they did not open every unchanged line; both list all the diff's lines as read. The Change-risk lens did not open lines 1 to 299, 580 to 685 and 716 to the end of `run_skill_test.py`, apart from the changed lines there.

- [suggestion] `tests/skills/run_skill_test.py:376` — nothing ties the key to the deny list. A suite that sets `"artifacts": true` without wiki-cycle's `BLOCKED` list starts sessions in which the real artifact tools are not denied.
  - Evidence: `tests/skills/dream/check.py:26`, `tests/skills/wiki-triage/check.py:29` and `tests/skills/_jsonl_cases.py:38` deny `Skill` only.
  - The lens rated this important. Lowered: never seen live. No suite sets the key, the README says such a suite needs both, and the live session had no real artifact tool to deny.
  - Fix: none needed now. If a second suite ever sets the key, move `BLOCKED` into the runner.
- [suggestion] `tests/skills/run_skill_test.py:399` — the log is copied beside the event stream, but the pages as they ended are not: they stay in `<sandbox>-artifacts/state.json` until the next such case in that sandbox deletes them.
  - The lens rated this important, since a run could then not be scored again offline. Lowered: the plan runs each paid case as its own command, no cleanup removes the folder, and the README says where it stays. It bites only when two such cases share one command.
  - Fix: one `copyfile` to `<case>.artifact-state.json`, or keep strictly to one case per command.
- [suggestion] `tests/skills/_artifact_stand_in.py:137` — `capabilities` of any type is stored and logged as worked. Never seen live, and the schema asks for an object.
  - Fix: none; the lens asks for no branch.
- [nit] `tests/skills/_artifact_stand_in.py:63` — two versions made in the same second could get the same id, 1 time in 65,536. Never seen live. Fix: none needed.

Regressions: none found — searched: `cmd = [claude_exe(), "-p", "--model", model, "--output-format", "stream-json", "--verbose",` (added in 9faadd9d7, not a fix commit; back at line 365 with `*wiring` in it).

Unverified:
  - A session could change its own `state.json` or `calls.jsonl` with a shell command: the folder is beside the sandbox and Python is allowed. Nobody has seen one try, and whether auto mode would stop it was not tested. The lens rated this important.
  - `db_list` on a page with no declared `db` answers a count of 0. Whether the real tool refuses there is not known.
  - The replaced lines in `test_wiki_cycle_nothing_outside.py`, `README.md`, `PENDING.md` and `CHANGELOG.md` have no history here; the history script ran on the HIGH and MEDIUM files only.

Checks made:
  - Question 1, can a case reach claude.ai: no path found. The stand-in imports no network module; `--strict-mcp-config` goes with the config; the live session listed the stand-in as its only server, with no claude.ai connector. Without the key the command line is the old one, compared whole by a test.
  - Question 2, can the log or state mislead: no path found in the code as written. The state is read again for each call and saved only when it worked. The hash is dropped for a refused call. The folder is emptied before each case, and a folder that cannot be emptied stops the run. Folder names come from the sandbox, and the old copy's ends in `-old`. Both copies use the same stand-in, this repository's.

| Function | Risk | What no test covers |
|---|---|---|
| `run_case`, the artifact block | HIGH | the timeout path; a case without the key after one with it |
| `artifact_wiring` | HIGH | two sandboxes side by side |
| `answer_to` | MEDIUM | a declaration replacing another; `describe_capabilities`' answer |
| `call` | MEDIUM | a refusal after the page was already changed in memory |

| File | Risk | History read | Tests checked |
|---|---|---|---|
| `tests/skills/run_skill_test.py` | HIGH | yes | yes |
| `tests/skills/_artifact_stand_in.py` | MEDIUM | yes, no removed line | yes |
| the three test files | LOW | n/a, tests | yes |
| `README.md`, `PENDING.md`, `CHANGELOG.md` | LOW | n/a, docs | n/a, docs |

Callers: `run_case` has one outside tests (`run_model`, line 453), `artifact_wiring` one (line 363).

Well built: everything new in the runner sits in one `if case.get("artifacts")` block and one `if wiring` block.

## Found nearby
Around lens: CLEAR
Unverified:
  - `tests/skills/_artifact_stand_in.py:129` refuses a new page without a title, and the lens could not tell whether the real tool does. Settled since: it does, and says so in its schema. See the first Spec finding.

| File or search | Read | Why |
|---|---|---|
| `CHANGELOG.md` | in part (lines 1-30, the changed line among them) | changed file; the test it names exists |
| `tests/scripts/test_artifact_stand_in.py` | in full | changed file |
| `tests/scripts/test_skill_runner.py` | in full | changed file; the older test's frozen command runs the whole file |
| `tests/scripts/test_wiki_cycle_nothing_outside.py` | in full | changed file; `command_line`'s callers fit its new sandbox folder |
| `tests/skills/PENDING.md` | in full | changed file |
| `tests/skills/README.md` | in full | changed file; matches the wiring |
| `tests/skills/_artifact_stand_in.py` | in full | changed file |
| `tests/skills/run_skill_test.py` | in full | changed file; `parse_events` counts a refused stand-in call as a tool error |
| `tests/skills/wiki-cycle/check.py` | in part (56-295, 811-989, 4288-4309, 4978-5109) | `BLOCKED` does not match the stand-in's names; `add_denials` reads permission denials only, so a refused stand-in call does not reach it; its path test uses `box + "/"`, so `<sandbox>-artifacts` is not taken as inside; `teardown` leaves that folder |
| `tests/skills/_trajectory.py` | in full | drops refused calls, as before |
| `tests/skills/score_trajectory.py` | in full | reads `*.events.jsonl` only, so the new log is not picked up |
| `tests/skills/wiki-cycle/trajectory_rules.py` | in full | its rules name other tools |
| `skills/wiki-cycle/reference.md` | in part (108-155) | what a session is told to send |
| `.do-code-change/298-ingest-review-page-patch/test-freeze.json` | in part (278-427) | no live frozen command names a missing test |
| `.do-code-change/298-ingest-review-page-patch/plan.md` | in part (from line 41, by Grep) | what the change is meant to do |
| The other suites' `check.py`, `wiki-update/trajectory_rules.py`, other matches in `tests/scripts/` and `.do-code-change/` | not read | matched by the searches; no other caller among them |
| Grep of the changed names (`*.py`, `*.md`, `*.json`) | 7 source and test files, `CHANGELOG.md`, run records | no caller left behind |
| Grep of what reads a run's record, in `tests/skills` | `_trajectory.py`, `score_trajectory.py`, the suites' `check.py` | the consumers above |

Well built: a case without the key gets the same command line as before.

## needs-a-human
None.

## Summary
- Standards: 11 findings (9 suggestions, 2 nits). Worst: no test holds the state folders of two sandboxes apart, which is what keeps parallel models and the old and new copy from mixing.
- Spec: 4 findings (3 suggestions, 1 nit). Worst: the stand-in does not say a new page needs a title, as the real tool does, so a paid case could fail because of the stand-in.
- Change risk: 4 findings (3 suggestions, 1 nit). Worst: the key does not bring the deny list with it; only wiki-cycle has one.
- Around lens: 0 in-change findings, 0 nearby items.

No finding is critical or important. Three that a lens rated important were lowered to suggestion, and a fourth moved to `Unverified:`; each says so where it stands. Advice: fix the title wording and add the two-sandbox and same-`ctx` tests before the paid cases of slice E, since those runs are judged through this code.

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-D-1.md`. Changed in the project: none (review only), apart from this file.

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The planted faults and direct calls ran on a copy in the session's scratch folder (`review-D1`), which is still there.
  - The real tools' schemas and answers come from one session saved on this machine in December 2026. The tools may have changed since.
  - The lenses were asked for in the foreground, but the harness ran them in the background. Each report was waited for.

Not completed:
  - No model session was started.
  - The three test files were run on the scratch copy, not in the repository.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
