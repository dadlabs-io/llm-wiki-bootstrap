# Review report: 298-ingest-review-page-patch, slice B, round B-1

Change: `git diff 0249882 -- . ':!.do-code-change'`, six files, 339 changed lines, one part per axis, no untracked files. Spec: `plan.md` steps 6 to 10 and `requirements.md`.

## Standards
- [suggestion] `tests/skills/wiki-cycle/check.py:4848-4857` (`_check_review_data`) — R15 softened assertion, a judgement call: the "read whole" check became a text-membership test, so a line counts as read when any earlier output of the main session holds it, another file's output included.
  - Quote: `lost = [ln for ln in lines if ln not in printed]`, where `printed` joins every successful earlier output.
  - Fix: count a line as read only from the output of a call that named the entry file, or keep per-call line ranges.
  - Reviewer's note on reach: the two staged entries do share short lines (`---`, `status: proposed`, the dates). The long entry also carries 220 numbered field notes and a watermark line written by the fixture (`check.py:4752-4757`), so another entry's text cannot stand in for reading it. No saved session is known to pass wrongly this way.

Unverified:
  - The lens raised as `important` that the five checks were edited by the session that changes the skill, against `tests/skills/README.md`, "Who writes the cases". It also listed who wrote them as unverified, so the assembler moved it here. The records contradict it: `case-writer-slice-B.md` is the `eval-case-writer` reply, `implement-log.md:194-197` says its nine edits were applied and nothing else in `check.py` changed, and the requester chose "Yes, replace them" (`checkpoints.md:16`, `plan.md` Decision 2). The log also records one later edit by the session: a date taken out of the `add_denials` docstring.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every new identifier read in context |
| S2 Duplicated Code | clear | `spellings` and `full` read against each other |
| S3 Feature Envy | clear | new helpers read |
| S4 Data Clumps | clear | `(runner, suite)` in the test file is the shared harness shape |
| S5 Primitive Obsession | clear | `sandbox` path handled as the rest of `add_denials` does |
| S6 Repeated Switches | clear | edit-gate branch read against the earlier branches |
| S7 Shotgun Surgery | clear | `add_denials` callers: `check.py:4875` and the test adapter |
| S8 Divergent Change | clear | new code sits in modules of the same role |
| S9 Speculative Generality | clear | no interface or hook added |
| S10 Message Chains | clear | `run["outputs"]`, `ctx["sandbox"]` |
| S11 Middle Man | clear | `add_denials_of` adapts, not a pure forward |
| S12 Refused Bequest | clear | no subclass |
| G25 Magic numbers | clear | literals in added lines are test values |
| F3 Flag Argument | clear | no new mode parameter |
| R1 Answers and mutates | clear | `_rv_printed`, `spellings`, `full`, `_rv_data_write` write nothing |
| N7 Hidden Side Effect | clear | none beyond the test's print |
| C5 Commented-out Code | clear | added comments read |
| R26 New code nothing uses | clear | every new def has a call site |
| Comments and docstrings | clear | the `add_denials` docstring says four kinds and the body has four |
| Names | clear | new names read in context |
| Functions and control flow | clear | net shrink; no reference left to `_rv_flag`, `_rv_shell_ranges`, `_rv_lines_read`, `_RV_BUILD_CMD`, `rv_lines` |
| Error handling | clear | `main()`'s `except TypeError` reports a failure |
| Boundary conditions | clear | `end is None` fails loudly and names the commands |
| Tests | found | R15 above; no skip added |
| Python | clear | no cast, async or new import; `int \| None` is tested by its one caller |
| Documented conventions (`CLAUDE.md`, `tests/skills/README.md`) | clear | "Who writes the cases" settled under `Unverified:`; the refresh after a script change is not looked at (a process step, `tests/` is not shipped) |

Well built: the removed shell-parsing helpers have no remaining references, and the new edit-gate tests pin each spelling of each path by name.

## Spec
No findings.

Unverified:
  - Step 10: a short entry line (a bare `---`) printed earlier for another reason passes as read, so the code alone does not guarantee the plan's failure form "one whose loop never printed the file fails". Not shown on any saved session; the fixture's unique lines (see Standards) make a loop that prints nothing of the long entry fail by reading.
  - Step 6: whether the live hook message "edit NOT CHECKED" (`20261225-233813` Opus, event 238) reaches `permission_denials` at all. The check keys only on `dcc-edit-gate:`.
  - Step 8: the Sonnet session's `Filed:` lines (119 and 231) were not traced to their parent workers.
  - That the planted faults each fail only their own check is `implement-log.md`'s claim; this review did not rerun the plants or `resolver-proof.py.txt`.

Checks made:
  - Offline tests, run by the reviewer: `test_wiki_cycle_nothing_outside.py` printed `0 failed`; `test_skill_runner.py` printed `63/63 passed`.
  - Saved sessions rescored by the reviewer: page-data 40/40 on Opus and Sonnet, the GitHub case 41/41 on both, quick-staged Opus 43/43. This settles the lenses' open question whether both page-data sessions pass. `parallel-workers` and quick-staged Sonnet were not rescored.
  - In the GitHub Opus session, `no permission denials` and the plain-fetch check go from fail to pass. The denial set aside is a gate-refused Write to `sandbox-opus\tmp-steps.py`, inside the case's own sandbox.
  - Step 8, `Filed:` cut by a pipe: quick-staged sessions do pipe the filing call to `tail -30`. In the four older runs opened (`20260924-194212`, `20261005-203546`, `20261012-112722-effort-medium`, `20261017-153545`) both entries still show `Filed:`.

| Claim | Verdict | Search or lines |
|---|---|---|
| Step 6: gate-refused write set aside only inside the sandbox | clear | `check.py:961-963`; two callers, both updated |
| Step 6: another run's record, the sandbox `skill/` folder | clear | same branch, by reading |
| Step 6: `check()` passes `ctx["sandbox"]` | clear | `check.py:4875` |
| Step 7: fetcher proven before a listing is excused | clear | `check.py:3758-3773`; `20261225-233813` Opus event 97, Sonnet event 108 (the lens searched `Saved raw:` with the repo name in that run; see `## Found nearby` for older runs) |
| Step 7: fetch removed, or listing first, fails | clear | `fetched is not None`, `i > fetched` |
| Step 8: judged on the filing worker's model | clear | `check.py:5030-5059`; Opus `Filed:` lines 256 and 289 traced to a Sonnet and an Opus spawn |
| Step 8: Sonnet files while Opus idles fails | clear | `check.py:5056-5057` |
| Step 9: only real placeholders resolved | clear | `check.py:5116-5121`; `SANDBOX/notebooks/...` in parallel-workers Opus line 87 |
| Step 9: stray `notebooks: C:/elsewhere` | clear | a lower-case folder fails both alternatives |
| Step 10: each entry line printed before the first data write | clear | `_rv_data_write`, `_rv_printed` |
| Step 10: read after the write fails | clear | `[:end]` |
| Step 10: loop that never printed the file fails | n/a: listed under `Unverified:` | substring test |
| `run["outputs"]` needed, no other reader changed | clear | greps `parse_events(`, `error_texts`; read only by steps 7, 8 and 10 |
| README names `run["outputs"]` | clear | `tests/skills/README.md:194` |
| `scripts/wiki-promote.py` unchanged | clear | the diff has no `scripts/` path |

Well built: filing is attributed through the parent call's id, not through what the brief said.

## Change risk
No findings.

| File | Risk | Why | Part | Standards | Spec | Change risk | Around |
|---|---|---|---|---|---|---|---|
| `tests/skills/wiki-cycle/check.py` | HIGH | existing checks removed or replaced, the denial check among them | 1 | in full | in full (on the retry) | in full | in full |
| `tests/skills/run_skill_test.py` | MEDIUM | the shared run record gains a field | 1 | in full | in full | in full | in full |
| `tests/scripts/test_wiki_cycle_nothing_outside.py` | LOW | test | 1 | in full | in full | in full | in full |
| `tests/scripts/test_skill_runner.py` | LOW | test | 1 | in full | in full | in full | in full |
| `tests/skills/README.md` | LOW | docs | 1 | in full | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW | docs | 1 | in full (its one changed line) | in full | in full | in full |

Depth counts changed lines, as each lens reported it.

Regressions: none found — searched: the 140 removed lines the history output lists as searched. The FIX marks on `check.py` lines 931, 932, 3748, 4778, 4835 and 4955 were each read against their replacement: docstring text, a loop header kept as `enumerate`, lines of the deleted parser, and a call that gained an argument.

Unverified:
  - Whether a fix from `d6251cf` lived in the removed shell parser (lines 4778 and 4835). The history output says those lines were added by `587adac`, a feature commit, so the mark looks like a text match only.
  - The gate exemption also covers a refused write inside the sandbox's notebook, as the test pins (`notebooks/cycletest/fin.py`). The lens found no real refusal of such a path.
  - Data-write detection does not count Edit or MultiEdit on `review-page-data.txt`, and the lens lists `cp`, `mv`, `Copy-Item` and `Add-Content` as missed too. Saved sessions show only Write and a `cat >` heredoc, and an unrecognised write fails loudly.
  - A lower-case bare placeholder (`scratch/`) is no longer resolved; the forms seen are `SB/` and `SANDBOX/`.
  - `main()` in `test_wiki_cycle_nothing_outside.py`: a mistyped test name runs nothing and exits 0. Not seen happening.

| Function | Risk | What no unit test covers |
|---|---|---|
| `_check_repo_unsure` fetch and excuse (3758-3775) | HIGH | only saved-session streams exercise it |
| size rule (5024-5059) | HIGH | only saved-session streams exercise it |
| `_rv_data_write`, `_rv_printed`, data check (4792-4857) | HIGH | only saved-session streams exercise it |
| placeholder resolver (5112-5124) | MEDIUM | the throwaway `resolver-proof.py.txt` only |

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `check.py` | HIGH | every changed line; file opened in part | yes | partly |
| `run_skill_test.py` | MEDIUM | in full | yes | yes |
| `test_wiki_cycle_nothing_outside.py` | LOW | every changed line | n/a: not in the history run | n/a: it is the test |
| `test_skill_runner.py` | LOW | every changed line | n/a: not in the history run | yes |
| `README.md`, `PENDING.md` | LOW | every changed line | n/a: docs | n/a: docs |

Blast radius: `add_denials`, `_check_repo_unsure` and `_check_review_data` have one caller each in `check.py`; `parse_events` has two (`run_skill_test.py:364`, `score_trajectory.py:53`). All LOW.

Well built: `parse_events` keeps the uncut output of successful calls only, and its test covers a string, a list and an error.

Limits: the lens opened `check.py` at 160-205, 926-988, 3710-3775, 4744-4789, 4792-4884, 4955-5062, 5096-5131 and 5168-5197, not the whole 5,385 lines.

## Found nearby
Around lens: FINDINGS
- [important] `tests/skills/wiki-cycle/check.py:3760-3778` — the new fetcher proof needs the `Saved raw:` line, which `| tail` cuts from a successful fetch, so the check fails a session that did use the repo fetcher.
  - Case: two of the ten saved sessions of this case ran `wiki-fetch-repo.py ... 2>&1 | tail -40`: `20261129-161925` Opus (command at event 144, result at 149) and `20261126-222210` Sonnet (events 98 and 104). Both results have `is_error: false` and start in the tier rubric, because `scripts/wiki-fetch-repo.py:319` prints the rubric after `Saved raw:` (line 312). No `Saved raw:` line with the repo's name is in either file, so `fetched` stays None and the check reads "no repo fetcher run seen". The excuse for a later tree listing is lost with it.
  - Both sessions kept the rule: the old check recorded `"ok": true` with `"detail": "[]"` in both saved verdicts.
  - Fix: in `saved`, also accept the rubric's closing line `--- end of tier rubric ---` (`scripts/_tier_rubric.py:39`), printed only once the raw is saved. Keep the `wiki-fetch-repo.py` condition and require the repo's URL in that command, since the closing line names no repo. Pin the tailed output in a test.

| File or search | Read | Why |
|---|---|---|
| the six changed files | in full | changed |
| `requirements.md` | in full | spec |
| `scripts/wiki-update.py` | in part (1090-1408) | prints `Filed:` |
| `scripts/wiki-fetch-repo.py` | in part (316-341) | prints `Saved raw:` |
| `.do-code-change/archive/2026-12-26-290-ingest-review-page/verification-result.md` | in part (145-174) | source of the findings being fixed |
| `scripts/_tier_rubric.py` | not read by the lens (Grep hits only) | rubric printer; the assembler read it |
| `plan.md` | not read | requirements gave the intent |
| `score_trajectory.py`, `replay_wiki_update_gap_words.py` | not read | Grep hits |
| `check.py` of the 11 sibling suites | not read | Grep hits show no edit-gate exemption |
| other run records, `skills/wiki-cycle/SKILL.md` and `reference.md`, other fetchers | not read | Grep hits |
| Search: `add_denials`, `_rv_*`, `_RV_*`, `rv_lines` | search | code hits only in `check.py` and its test |
| Search: `parse_events`, `outputs`, `dcc-edit-gate`, `.results` | 6 files | no consumer breaks |
| Search: denial, size, listing and resolver rules in sibling suites | search | no sibling copy |
| Search: saved `wiki-fetch-repo.py` piped calls | 8 hits | 7 are fetcher runs piped to `tail` |
| Search: `Saved raw:` with the fixture repo | 8 files | absent from the two sessions above |
| Search: saved `--staged` calls piped | many (capped at 80) | `Filed:` kept in the two runs counted |

Well built: the `outputs` record is a small additive key that breaks no consumer found, and it has its own test.

## needs-a-human
None.

## Summary
Standards: 1 finding, a suggestion (the read-whole check became a text-membership test).
Spec: 0 findings.
Change risk: 0 findings.
Around: 1 in-change finding, important; 0 nearby items.

On the question asked: yes, one of the five checks can fail a session that kept its rule, on a form real sessions have shown. It is step 7, with a fetch piped to `tail -40`. No check was found that passes a session that broke its rule on a form seen. The Spec and Change-risk lenses marked step 7 clear from run `20261225-233813`, which has no piped fetch; the Around lens searched the older runs. It is worth fixing before the paid runs, since a correct session would score as a failure.

Every changed line of every file was read on every axis. The Spec lens first reported `check.py` as read in part, and its one retry read it in full.

1. Changed: none (review only)
2. Files touched: none (review only), apart from this report, `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-B-1.md`
3. Checks run on the project: none that changed it (review only)

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The Around finding rests on the event logs and the code. A rescore of `20261129-161925` Opus could not run, because that run's sandbox has been deleted.
  - The assembler moved one lens finding (who wrote the checks) from `important` to `Unverified:`, with the evidence there.
  - The lenses got the diff and the removed-line history as saved files to read, not pasted into their briefs.

Not completed:
  - `parallel-workers`, quick-staged Sonnet, the planted faults and `resolver-proof.py.txt` were not rerun.
  - The Change-risk lens did not open `check.py` whole, nor the fixtures of the other touched cases.

VERDICT: Standards FINDINGS · Spec CLEAR · Change risk CLEAR · needs-a-human 0
