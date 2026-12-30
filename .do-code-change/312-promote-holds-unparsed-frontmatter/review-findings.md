# Review round 3 (focused): 312-promote-holds-unparsed-frontmatter

Change: the working tree against ad2a6312d2b326050a092d7fab269a11a534b58a, `.do-code-change/` left out. Reviewed: the two files moved since round 2 (259 changed lines: 258 added, 1 removed; one part per axis) and the sibling site of verify row 17, the installer's skill refusal beside its agent refusal. Spec source: `plan.md`, `requirements.md` and `checkpoints.md` in the run's folder.

## Standards
- [suggestion] `tests/scripts/test_frontmatter_hold.py:224-231` — S2 Duplicated Code, a judgement call: the skill and agent refusal-line checks are one block with only the label changed, and the entry check at `:227-228` repeats the agent half of the full-list equality already asserted at `:221-223`. Fix: loop over `(("skill", broken), ("agent", broken_agent))` for the refusal-line check, and delete `:227-228`.
  - The repeat, quoted: `(f"agent {broken_agent}", errors) in summary["frontmatter_failed"]`, after `summary["frontmatter_failed"] == [(f"skill {broken}", errors), (f"agent {broken_agent}", errors)]`.
  - The lens adds that Mark's 2026-12-21 note asks for S2 duplicates to be fixed now, not deferred.
- [nit] `tests/scripts/test_frontmatter_hold.py:203` and `:234` — N5 Length out of step with scope, a judgement call: `import _install_tooling as it` and `import _entry_checks as ec` are two-letter names at module scope. Fix: `as installer` and `as entry_checks`.
  - Reviewer's note: this fix round did not add either import; the file is in scope because the round moved it.

Unverified:
  - Whether the refresh that CLAUDE.md asks for after a usage-page change (`-RefreshOnly`, then `--mode status`, then the toolset commit) has run. The brief says the install is a later finish step, meant to be undone now.

Checks made:
  - The lens's PY9 row said the asserted refusal runs before the two stand-ins are used. The environment build and the browser install are called first (`scripts/_install_tooling.py:872`, `:874`), the refusals after (`:903`, `:929`). The row's verdict holds for another reason: neither stand-in's value reaches the refusal. The row below is corrected.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | added identifiers read in context; `it` and `ec` are under N5 |
| S2 Duplicated Code | found | `:224-231`, the finding above |
| S3 Feature Envy | clear | file read |
| S4 Data Clumps | clear | `unquoted` and `errors` are built once each |
| S5 Primitive Obsession | clear | no domain concept validated in two places |
| S6 Repeated Switches | clear | no branch on a type or mode |
| S7 Shotgun Surgery | clear | one test file and one usage-page sentence |
| S8 Divergent Change | clear | one standalone check script |
| S9 Speculative Generality | clear | no interface or hook added |
| S10 Message Chains | clear | accesses are one level deep |
| S11 Middle Man | clear | `promote` and `update` run subprocesses |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers and enums | clear | timeouts are keyword-named; exit codes are expected values |
| F3 Flag Argument | clear | no boolean parameter added |
| R1 Answers and mutates | clear | `staged`, `in_wiki` and `listed` only read |
| N7 Hidden Side Effect | clear | `stage` and `promote` say what they do |
| C5 Commented-out Code | clear | comments read, `:200`, `:203`, `:234` among them |
| R26 New code nothing uses | clear | `broken_agent` and `listed` are used in the file |
| Comments and docstrings (C1, C2, C3, R2) | clear | the `:200` comment matches the new setup; no TODO |
| Names (N2, N3, N5, N6, R3) | found | N5, the nit above; the others clear |
| Functions and control flow | clear | a flat script of checks; every import and name used |
| Error handling | clear | `listed()` turns an exception into a failed check and keeps its text |
| Tests (T1, T3-T6, R12-R15) | clear | exact list equality at `:222`; both refusal calls covered; no skip |
| Python: types | clear | no `cast` or `Any` |
| Python: exceptions and async | n/a | no async code |
| Python: dependencies and versions | clear | standard library and the repository's own modules |
| Python: tests | clear | PY9: the stand-ins at `:214-215` do not feed the asserted refusal; PY10: the repository's script convention |
| Documented conventions (CLAUDE.md) | clear | no paths into the repository in the usage-page hunk; no CODING_STANDARDS.md or CONTRIBUTING.md (Glob); the refresh is under Unverified |

Well built: the check runs the real `install_tooling` on a copied package and pins the refusal text for both the skill and the agent.

## Spec
No findings.

Unverified:
  - Whether `test_frontmatter_hold.py` passes (the done criterion of plan steps 1 and 3): not run by this review. `fix-round-2.md` and `checkpoints.md` report 33/33.
  - The assertions of the GPU-check test (`tests/scripts/test_search_mode.py:420-424`): the lens found the test but did not check them. The file is out of this round.

Checks made:
  - Verify row 17: the agent refusal has its own check. The code is `scripts/_install_tooling.py:929`; the test breaks an agent at `:211-213` and reads its entry and its line at `:221-231`.
  - Verify row 13: the plan now marks the search manual (`plan.md:22`), and the lens ran it: one hit, `scripts/_entry_checks.py:219`. The "none" in `verification-result.md` predates that plan line.

| Claim | Verdict | Search |
|---|---|---|
| Step 1: `--check` exits 1 and names the entry with `frontmatter-yaml-parse` | clear in code | `wiki-promote.py:753-768`; test `:95-102` |
| Step 1: `--auto` exits 4; the held line ends "correct the entry's frontmatter and re-run" | clear in code | `wiki-promote.py:790-798` |
| Step 1: `--review` holds without asking | clear in code | `wiki-promote.py:790-798`, before the prompt at `:809` |
| Step 1: good, WARNING-only and corrected entries are promoted | clear in code | `_frontmatter_problem`, `wiki-promote.py:403-407` |
| Step 1: an invalid sidecar keeps "fix the sidecar" | clear | `wiki-promote.py:790-794` |
| Step 1: help text and docstring name the reason | clear | `wiki-promote.py:686`, `:32-33` |
| Held before the unsure question; `--reject-all` still rejects | clear | `wiki-promote.py:784`, `:793`, `:801` |
| Step 1: one parse per entry | clear | `wiki-promote.py:755-757`, `:790-793` |
| Step 2 and Docs: the ingest agent's usage page names what `--check` catches | clear | `wiki-ingester.md:59-61` against `AGENT.md:264-270` and the `--check` branch |
| Step 3: an ERROR gives `<code>: <detail>`, a WARNING nothing, clean text an empty list | clear in code | `_entry_checks.py:217-219`; test `:242-249` |
| Step 3: the expression stands in `scripts/` once (verify row 13) | clear | Grep `sev == "ERROR"` over `scripts/`: `_entry_checks.py:219` only |
| Step 3: the callers use the shared function | clear | Grep `frontmatter_errors` over `scripts/`: `wiki-promote.py:406`, `wiki-update.py:829` and `:1387`, `_install_tooling.py:616` |
| Out of scope: the lint keeps its own loop | clear | Grep `check_frontmatter_loadable\(`: `wiki-lint-mechanical.py:211`, `:775` |
| Step 3 Failures: skill and agent refused with the same text | clear in code | `_install_tooling.py:885-931`, calls at `:903` and `:929`; test `:221-231` |
| Verify row 17: a test that the installer refuses a broken agent | clear | test `:211-213`, `:221-231` |
| Testing Decisions: installer seam, dry, one broken skill and one broken agent, temporary home | clear | test `:200-231` |
| Testing Decisions: `_load_gpu_check` seam | clear (the test exists) | Grep over `tests/scripts/`: `test_search_mode.py:420-424`; assertions under Unverified |
| Docs: `00-system-overview.md`, who calls the shared rule module | clear | page `:78` against the callers above |
| Docs: `20-ingesting-a-source.md`, the problems that win over an unsure mark | clear | page `:325` against `wiki-promote.py:793`, `:801` |
| Docs: `95-testing-the-skills.md`, the number of script tests | clear | page `:197` says 89; Glob `tests/scripts/test_*.py`: 89 |
| Docs: pages 30 and 50, the decision page, the other usage pages | not looked at | not moved by this fix; earlier rounds covered them |
| Exclusion: `wiki-update.py` and the installer change no behaviour | not looked at | those diffs did not move; round 2 covered them |
| Install, status, toolset commit | n/a | a later finish step |

Well built: the agent refusal now has its own test, which reads the exact refusal line, and the frontmatter hold comes before the unsure hold, as the plan says.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/scripts/test_frontmatter_hold.py` | LOW (test) | 1 | in full | in full | — |
| `agents/wiki-ingester/wiki-seed/wiki-ingester.md` | LOW (docs) | 1 | in full | in full | — |

Out of this round, since the fix left them alone: the change's other 14 files.

No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 2 findings (1 suggestion, 1 nit). Worst: the new agent checks repeat the skill's block and part of the list check.
Spec: 0 findings.
Change risk: not run, no HIGH file.
Around lens: not run in a focused round, so 0 in-change findings and 0 nearby items.

Verify rows 17 and 13 are both answered in the files read. standards-2, standards-4, standards-5 and spec-2 were left open on purpose and are not raised again.

needs-a-human: none.

1. Files changed: none (review only), apart from this report: `C:\github.com\llm-wiki-bootstrap\.do-code-change\312-promote-holds-unparsed-frontmatter\review-report-round-3.md`
2. Commands that changed state: none (review only)
3. Commits: none (review only)

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (The note was in my standing context; the brief itself asked for this file.)
  - The lenses were given the fix round's diff in their briefs and read the rest of the test file, which is new, from disk.
  - The lenses were launched in the foreground but the harness ran them in the background; the report was assembled after both had reported.

Not completed:
  - No test was run: a review runs none.
  - The two Spec rows marked "not looked at" were not re-read this round.
  - There is no code-reviewer journal in the project's notebook, so there was none to resume from.

VERDICT: Standards FINDINGS · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
