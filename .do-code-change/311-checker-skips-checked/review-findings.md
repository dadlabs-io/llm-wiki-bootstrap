# Review report, round 2 (focused): the checker list leaves out entries already checked (task #311)

Change: the fix round, `git diff 700658f 8b6bb10` without `.do-code-change/`, plus project-notebooks commit `12b363f2`, plus the sibling sites of spec-1, spec-2, spec-3, standards-1 and around-1. Fixed point of the whole change: `65949f2`. One part per axis.

## Standards
No findings.

Checks made:
  - standards-1: the fix holds. The curly-quotes test is gone and an em-dash test stands in its place (`tests/scripts/test_cycle_scope.py:2195-2204`). No sibling was missed: a Grep for `curly_quotes` across the repository (working notes left out) and for `\u201c` / `\u201d` in the test file finds nothing this change added. The em dash is a seen case: 18 matching lines in 10 real sidecars under `project-notebooks/notebooks`.
  - Name `checker_leaves_out_a_passed_entry_whose_sidecar_holds_an_em_dash`: fits. The check asserts exit 0 and scope rows without the passed entry, on a sidecar whose title holds an em dash.
  - Name `checker_docstrings_name_recheck_beside_already_checked_entries`: fits. The checks assert `[--recheck]` on the usage line, and both "already checked" and `--recheck` in the `checker` paragraph and in `cmd_checker`'s docstring. "Beside" is asserted as both being present in the same text, not next to each other; the lens did not count that as a mismatch.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | both new test names and the locals `doc`, `usage`, `para`, `cmd` read in context |
| S2 Duplicated Code | clear | the new test replaces the old one in place; no second copy |
| S3 Feature Envy | n/a, no function reads another type's data | diff read |
| S4 Data Clumps | clear | diff read |
| S5 Primitive Obsession | clear | diff read |
| S6 Repeated Switches | n/a, no new branch | diff read |
| S7 Shotgun Surgery | clear | diff read |
| S8 Divergent Change | clear | diff read |
| S9 Speculative Generality | n/a, no interface added | diff read |
| S10 Message Chains | clear | diff read |
| S11 Middle Man | n/a, no forwarding function | diff read |
| S12 Refused Bequest | n/a, no subclass | diff read |
| G25 Magic numbers | clear | the added literals are expected values in a test |
| F3 Flag Argument | n/a, no function with a parameter added | diff read |
| R1 Answers and mutates | n/a, only test functions added | diff read |
| N7 Hidden Side Effect | n/a, only test functions added | diff read |
| C5 Commented-out Code | clear | diff read |
| R26 New code nothing uses | n/a, each new test function is called at once | lines 2195-2218 read |
| Comments and docstrings (C1, C2, C3, R2) | clear | the four changed wordings read against `cmd_checker` lines 216-217 |
| Names (N2, N3, N5, N6, R3) | clear | the two test names, judged above |
| Functions and control flow | n/a, no function body added beyond a test | lines 2195-2218 read |
| Tests (T1, T3-T6, R12-R15) | clear | each test asserts one outcome; exact `returncode` and `rows` equality; none skipped |
| Python: types (PY1-PY3) | n/a, none added | diff read |
| Python: exceptions and async (PY4-PY6) | n/a, no async code | diff read |
| Python: dependencies (PY7, PY8) | clear | `import ast` is standard library |
| Python: tests (PY9-PY11) | clear | assertions against known values; the repo's own `check()` form |
| Never-seen-live | clear | the em dash is in real sidecars; the docstring test adds no unseen branch |

Well built: the fix corrects the wording where the behaviour is, and the em-dash test uses a value real sidecars hold.

## Spec
- [nit] `scripts/wiki-cycle-scope.py:51` and `CHANGELOG.md:16` — the new `--recheck` exception says "reads none" and leaves what is not read to the reader.
  - Intent: requirements.md's decision that a sidecar that cannot be read "stops the command with an error naming the file"; the exception is about reading sidecars.
  - Implemented: "but not under --recheck, which reads none." and "(not under `--recheck`, which reads none)", where the notebook page (`30-the-research-cycle.md:83`) says "which reads no sidecar".
  - Affected: a reader could take "none" for entries or files.
  - Fix: write "reads no sidecar" in both places.

Unverified:
  - Whether `test_cycle_scope.py` passes (fix-round-1.md says 340/340, and 336/340 with four planted bugs): a review runs no test.
  - Whether a live session reads the summary line's "--recheck lists them" as meant: not traced, as `PENDING.md:28` also says.

Checks made:
  - spec-1 (blocking): the fix holds. The new test reads all three places: the usage line (script line 8), the `checker` paragraph and `cmd_checker`'s docstring (208-210). By reading, losing the text in any one fails its own check, and losing the whole paragraph stops the test file with an error. No sibling: the plan's bullet names only these three.
  - spec-2: the fix holds. `if not args.recheck and already_checked(nb, e):` (line 216) reads no sidecar under `--recheck`, and `staged()` lists only `*.md`. No sibling was missed: `INSTALL-INVENTORY.md:118`, `wiki-checker.md:20`, `cycle-step-return-format.md:63` and `:163`, `PENDING.md:28` and `wiki-cycle.md` do not state the unreadable-sidecar stop.
  - spec-3: the fix holds; the em dash is in real agentic-design sidecars.
  - around-1: the fix holds. `wiki-cycle.md:47` now names a lint fix beside a hand edit, which matches `skills/wiki-cycle/SKILL.md:158`. No sibling was missed: no other page that names `--recheck` gives hand edits as the only reason.
  - The spot-check wording changed on the same line is right: `DEFAULT_SAMPLE_EVERY = 1` (script line 122), `"sample_every": 1` in `wiki-checker-config.json`, and `wiki-checker.md:14` says every entry is checked now (2026-10-31).

| Claim | Verdict | Search |
|---|---|---|
| Step 1, bullet 1: `2 of 4`, 2 already checked, names `--recheck` | clear | script 241-243, test 2166-2169 |
| Step 1, bullet 2: `--recheck` lists all four, no "already checked" text | clear | test 2172-2181 |
| Step 1, bullet 3: unreadable sidecar, exit 1, file named, no scope file | clear | script 203-204, test 2184-2192 |
| Step 1, bullet 4: the help text says the same | clear | test 2206-2218; script 8, 48-51, 208-210 |
| Step 2: `wiki-cycle.md`, usage and skip sections | clear | lines 47 and 88 |
| Step 2: `CHANGELOG.md` | found | line 16, the nit above |
| Step 2: `wiki-checker.md`, `cycle-step-return-format.md`, `INSTALL-INVENTORY.md`, `PENDING.md` (unchanged by the fix, read as siblings) | clear | Grep `recheck`, `stops the command`, `cannot be read`; the lines read |
| Step 2: `30-the-research-cycle.md`, Step 2.6 | clear | lines 80-86 |
| Decision: an unreadable sidecar stops, the error names the file | clear | script 195-204 |
| Decision: no verdict or an uncorrected `fix` stays listed | clear | script 195-202 |
| Exclusion: no change to `checker-log`, `checker-corrected`, `wiki-promote.py`, any SKILL.md | clear | none in the diff |
| Exclusion: no hand-edit detection | clear | the diff adds none |
| Spot-check wording, "all of them since 2026-10-31" | clear | Grep `sample_every`, `DEFAULT_SAMPLE_EVERY` |

Well built: the help-text check parses the real docstrings with `ast`, and each of its three checks is tied to one place.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-cycle-scope.py` | LOW this round (docstring only) | 1 | in full | in full | — |
| `tests/scripts/test_cycle_scope.py` | LOW (tests) | 1 | in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | — |
| `30-the-research-cycle.md` (project-notebooks `12b363f2`) | LOW (docs) | 1 | in full | in full | — |

"In full" means every line the fix round changed was read. The lenses marked some files "in part" because they did not open the unchanged rest; each listed the changed lines as read.
Out of this round, reviewed in round 1 and not moved by the fix: `INSTALL-INVENTORY.md`, `agents/wiki-checker/wiki-seed/wiki-checker.md`, `framework-docs/cycle-step-return-format.md`, `tests/skills/PENDING.md` (read only as sibling sites).
No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 0 findings. Both new test names fit what their checks assert.
Spec: 1 finding (1 nit). Worst: "reads none" in two places where the notebook page says "reads no sidecar".
Change risk: not run, no HIGH file.
Around lens: not run (focused round).
All five addressed findings (spec-1, spec-2, spec-3, standards-1, around-1) are fixed, and no sibling site was missed.

needs-a-human: none.

Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/311-checker-skips-checked/review-report-round-2.md`

1-3. Changes made: none (review only), apart from this report file.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (The note against report files was in my session context; the task brief itself asked for this file.)
Both lenses ran on their default model, with no retry.

Not completed:
No test and no install was run, as asked.

VERDICT: Standards CLEAR · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
