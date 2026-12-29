# Review report, round 1: the checker list leaves out entries already checked (task #311)

Change: working tree against `65949f2` (merge-base `65949f20cf6c059c27651fffc351e0c2689c732a`), `.do-code-change/` left out; 8 files, 184 added and 78 removed lines, one part per axis.

## Standards
- [suggestion] `tests/scripts/test_cycle_scope.py:2195` — Never-seen-live: a test for a case nobody has seen happen, `def checker_leaves_out_a_passed_entry_whose_sidecar_holds_curly_quotes():` (sidecar line 2198: `{"title": "\u201cquoted\u201d", "checker": {"verdict": "pass"}}`). The brief and the diff give no evidence of a real sidecar with curly quotes, and the verdict branch is already covered by `checker_leaves_out_entries_already_checked`. Fix: delete lines 2195-2204.

Checks made:
  - The style cleanup, by a word-level `git diff` of the test file: in the older code only `l` became `ln`, and `s5a =`, `l2 =`, `l3 =` were dropped with their calls kept. No other token of an older assertion changed. The lens found the same by Grep.
  - Evidence on the curly-quotes finding, for whoever decides it: a Grep of every remaining sidecar in the notebooks finds no curly quotes, but many with other non-ASCII text (em dashes). `implement-log.md` records mutant M5, "sidecar read as ascii", as killed; this is the only new test whose sidecar holds non-ASCII text. So the lens's "nothing is lost" does not hold for the file's encoding: deleting the test would leave the UTF-8 read unpinned. An em dash in its place would be a case that has been seen.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | `already_checked`, `done`, `left`, `ln`, `checked_nb`, `checker_run` read in context |
| S2 Duplicated Code | clear | Grep `_sidecar`, `"verdict"`, `"corrected"` in scripts: `wiki-promote.py:394` holds an uncorrected fix, the inverse rule for another purpose |
| S3 Feature Envy | clear | `already_checked` reads only its own sidecar |
| S4 Data Clumps | clear | verdict and corrected read together only inside `already_checked` |
| S5 Primitive Obsession | clear | verdict is a string used locally, per existing style |
| S6 Repeated Switches | clear | same Grep as S2: no second branch on the verdict added |
| S7 Shotgun Surgery | clear | one module plus docs |
| S8 Divergent Change | clear | no responsibility added |
| S9 Speculative Generality | clear | no interface or hook added |
| S10 Message Chains | clear | `.get("checker") or {}` is one level |
| S11 Middle Man | n/a | no forwarding function |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers | clear | added literals are 0, 1, 15, keys and expected strings |
| F3 Flag Argument | clear | `--recheck` is the requested command-line option |
| R1 Answers and mutates | clear | `already_checked` only reads |
| N7 Hidden Side Effect | clear | `already_checked` writes nothing |
| C5 Commented-out Code | clear | diff read |
| R26 New code nothing uses | clear | `already_checked` called in `cmd_checker`; `--recheck` wired in `main` |
| Comments and docstrings (C1, C2, C3, R2) | clear | docstrings and usage text updated with the code; the comment at line 203 gives a rationale; no TODO |
| Names (N2, N3, N5, N6, R3) | clear | names read in context; "already checked" used consistently |
| Functions and control flow | clear | `cmd_checker` grows by a few lines; one guard; `left`, `done`, `skipped` all used |
| Classes, modules and boundaries | clear | no module state, vendor type or construction added |
| Error handling (R7-R11, G4) | clear | guard first; `SystemExit` names the file and keeps the cause; the new stop is asked for |
| Boundary conditions (G2, G3, G26, G33) | clear | a missing `checker` key is handled by `or {}` |
| Tests (T1-T6, R12-R15) | clear | each new branch has a test; no assertion loosened, no test skipped |
| Refactoring and scope (R21-R25) | clear | the cleanup is the rename and the three dropped names, recorded in `checkpoints.md` |
| Python (PY1-PY11) | clear | no `cast`, `Any`, async or deprecated API; tests use the repo's `check()` form |
| Never-seen-live | found | the curly-quotes test |
| `CLAUDE.md` usage-page rule | clear | the command names the installed path, as other usage pages do (Grep) |
| Framework-contract version | clear | Grep `framework-version` in scripts: no constant to keep in step; the doc went to 11 |

Well built: the cleanup is exactly the rename and three dropped names, every new skip path has a test, and the changelog, contract version, inventory row and both usage pages change together.

## Spec
- [important] `tests/scripts/test_cycle_scope.py` (the new checks, 2128-2205) — no check covers the script's help text, which plan step 1 lists among its new checks.
  - Intent: plan step 1 is "done when `python tests/scripts/test_cycle_scope.py` passes with new checks for:", its fourth bullet "The script's own help text says the same: the usage line, the `checker` paragraph and `cmd_checker`'s docstring".
  - Implemented: the text itself is updated in all three places (`scripts/wiki-cycle-scope.py:8`, `:48-51`, `:208-210`), but nothing in the test file reads `--help` or a docstring.
  - Affected: step 1's done criterion; the help text can drift with no failing check.
  - Fix: add a check that the script's help or docstring holds `--recheck` and "already checked", or have the plan's bullet reworded to a manual check.
- [suggestion] `scripts/wiki-cycle-scope.py:50`, `CHANGELOG.md:16` and `30-the-research-cycle.md:83` (notebook) — the unreadable-sidecar rule is stated with no exception for `--recheck`.
  - Intent: "A sidecar that cannot be read stops the command (exit 1)" (the docstring; the other two say the same).
  - Implemented: `scripts/wiki-cycle-scope.py:216`, `if not args.recheck and already_checked(nb, e):`, so under `--recheck` no sidecar is read and the command does not stop. The doubt log settled that behaviour; the wording is what is raised here.
  - Affected: someone who runs `--recheck` with a corrupt sidecar expects a stop that does not come.
  - Fix: add "(not with `--recheck`, which reads no sidecar)" in the three places.
- [suggestion] `tests/scripts/test_cycle_scope.py:2195` — the curly-quotes test guards an input that no fact in the requirements shows.
  - Intent: requirements.md's facts and decisions cite no such case.
  - Implemented: `checker_leaves_out_a_passed_entry_whose_sidecar_holds_curly_quotes`. `wiki-update.py:1309` writes sidecars with `ensure_ascii=False`, so smart quotes are plausible input, though none is shown.
  - Affected: nobody at run time; one extra test to keep.
  - Fix: delete it, or keep it as the requester's choice.

Unverified:
  - `test_cycle_scope.py` and `test_checker_hold.py` were not run: a review runs no test, so "done when the test passes" is not confirmed here.
  - Step 2's "installed and current" (`install-wiki.ps1 -RefreshOnly`, then `--mode status`): not run yet; installing comes after verification.
  - How a live session reads the summary line's "--recheck lists them": not traced, and `PENDING.md` says so too.
  - `~/.claude/wiki-scripts` in the new command: consistent with other pages, not checked against the installer.

Checks made:
  - Two rows the lens left open, read by me. `wiki-promote.py:394` holds `verdict == "fix"` with no `corrected`, the opposite question on a sidecar already loaded, as the plan says. `tests/scripts/test_checker_hold.py:93-104` checks that an uncorrected `fix` is held, as the invariant says.
  - Staging again: `wiki-update.py:1279-1309` builds the sidecar from scratch with no `checker` key.
  - The fourth-bullet finding: `implement-log.md` says "Help text has no test; read with `checker --help` and in the diff", which confirms there is no such check. A Grep of the test file for `--help` and `__doc__` finds nothing.

| Claim | Verdict | Search |
|---|---|---|
| Step 1, bullet 1: `2 of 4 staged entries`, 2 already checked, names `--recheck` | clear | `cmd_checker` 207-246; the test asserts the exact summary line and scope rows |
| Step 1, bullet 2: `--recheck` lists all four, no "already checked" text | clear | `checker_recheck_lists_checked_entries`: exact summary, four rows |
| Step 1, bullet 3: invalid sidecar, exit 1, file named, no scope file | clear | `checker_stops_on_an_unreadable_sidecar`; `already_checked` 195-204; `write_scope` comes after the loop |
| Step 1, bullet 4: help text says the same | found | Grep of the test file for help or docstring checks: none |
| Step 1: `_sidecar` and `staged` used; one sidecar read per entry | clear | `cmd_checker` 215-218 |
| Invariant: entries with no verdict follow the same rules | clear | lines 219-236 unchanged |
| Invariant: uncorrected `fix` still held | clear | `wiki-promote.py` not in the diff; hold and its test read (Checks made) |
| Decision: skip only `pass`, or `fix` corrected | clear | `already_checked` line 202 |
| Decision: an unreadable sidecar stops the command | found | lines 200-204; the `--recheck` wording |
| Fact: staging again writes a sidecar with no `checker` field | clear | Grep `proposed_metadata` in scripts: `wiki-update.py:1270` is where staging writes it |
| Fact: reads what `checker-log` and `checker-corrected` write | clear | lines 269, 294 against 201-202 |
| Exclusions: semantic scope, `checker-log`, `checker-corrected`, `wiki-promote.py`, SKILL.md, hand-edit detection | clear | diff hunks and file list |
| Docs: `wiki-cycle.md` | clear | both changed lines read against the code |
| Docs: `wiki-checker.md` | clear | both changed lines read against the code |
| Docs: `cycle-step-return-format.md`, version 10 to 11 | clear | diff hunks |
| Docs: `INSTALL-INVENTORY.md` | clear | diff line |
| Docs: `CHANGELOG.md` | found | unreadable-sidecar wording |
| Docs: `PENDING.md` | clear | the row says no model run |
| Docs: `30-the-research-cycle.md` | found | unreadable-sidecar wording; its other new sentences are clear |
| Step 2: installed and current | n/a | not run yet, see Unverified |

Well built: the helper is a few lines, reads the same fields the two writers write, and the tests pin the exact summary text and scope rows.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-cycle-scope.py` | MEDIUM (business logic: which entries get checked; no validation removed, the promote hold untouched) | 1 | in full | in full | — |
| `tests/scripts/test_cycle_scope.py` | LOW (tests) | 1 | in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — |
| `agents/wiki-checker/wiki-seed/wiki-checker.md` | LOW (docs) | 1 | in full | in full | — |
| `framework-docs/cycle-step-return-format.md` | LOW (contract doc) | 1 | in full | in full | — |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | — |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — |

The notebook page `30-the-research-cycle.md` (project-notebooks commit `cb8a2665`) is LOW and was read in full on the Spec axis only.

No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: FINDINGS
- [suggestion] `scripts/wiki-cycle-scope.py:216` — a `pass` now outlives edits the cycle itself makes later to the staged entry. Non-blocking: no recorded instance was seen.
  - Case: Step 2.6 logs `pass`; Step 4 lints staged entries too (`skills/wiki-cycle/SKILL.md:153`) and Step 5 applies approved fixes. With `confirm_before_promote: true` the entry stays staged, so the next cycle leaves it out and the edited text is never compared with its raw. `requirements.md` excludes only an entry "edited by hand".
  - Fix: at `skills/wiki-cycle/wiki-seed/wiki-cycle.md:47`, widen "after editing a staged entry by hand, say" to cover Step 5's lint fixes.

Nearby:
  - `scripts/wiki-cycle-scope.py:176` `min_minutes()` and `:186` `checker_setting()` — a config read or value error returns the default, with no message from `checker`.
    - Case: a `wiki-checker-config.json` with `"sample_every": "x"` runs as 1. Not seen in evidence.
  - `scripts/wiki-cycle-scope.py:423` `_session_cost()` — `except (OSError, ValueError): continue` skips an unreadable session file.
    - Case: the current session's file is unreadable and an older one for the same folder exists, so the older total is used with no error. Not seen in evidence.
  - `skills/wiki-cycle/wiki-seed/wiki-cycle.md:47` — still says "the 1-in-10 spot check of the rest", older wording on a line this change edited.
    - Case: `DEFAULT_SAMPLE_EVERY = 1`, and `wiki-checker.md` says "every entry is checked now", so a reader expects fewer checks than run.

| File or search | Read | Why |
|---|---|---|
| `scripts/wiki-cycle-scope.py` | in full | changed; `already_checked` and the promote hold agree on `pass`, `fix` and `corrected` for the values the script writes |
| `tests/scripts/test_cycle_scope.py` | in full | changed; older checker cases cover entries with no sidecar |
| `wiki-cycle.md`, `wiki-checker.md`, `cycle-step-return-format.md` | in full | changed |
| `CHANGELOG.md`, `INSTALL-INVENTORY.md`, `tests/skills/PENDING.md` | in part (changed lines, from the diff) | changed |
| Grep `already_checked`, `cmd_checker`, `checker-scope`, `recheck`, `wiki-cycle-scope` | 147 output lines | changed names; in what was opened, only tests read `checker-scope.txt` |
| Grep `proposed_metadata`, `checker`, `corrected` in `scripts`, `skills`, `agents` | 22 files | who writes or reads the sidecar and verdict |
| Grep `def unique_path` in `scripts` | 8 files | a re-ingest gets a new name and its own sidecar, so the old verdict does not carry over |
| `scripts/wiki-promote.py` | in part (360-429) | promote hold |
| `scripts/wiki-update.py` | in part (738-848, 1060-1229, 1264-1313) | staging writes a new sidecar with no `checker` field |
| `scripts/_cycle_common.py` | in part (28-123) | `staged`, `write_scope` |
| `scripts/_run_state.py` | in part (475-489) | staged-entry line, unaffected |
| `skills/wiki-cycle/SKILL.md`, `reference.md` | in full | Steps 2.6 and 4-5.5, resume; no step found that counts from `checker-scope.txt` |
| `tests/scripts/test_checker_hold.py` | in full | promote hold test |
| `requirements.md`, `plan.md` | in full | intent only |
| `tests/skills/wiki-cycle/check.py` | not read | Grep hits only |
| `test_synthesis_scope.py`, `test_promote_setting.py`, `test_left_undone_fixture.py`, `test_git_hooks.py`, `trajectory_rules.py` | not read | other subcommands or unrelated matches |
| `wiki-review-page.py`, `_install_tooling.py`, `wiki-triage.py` | not read | matched lines only |
| `agents/wiki-ingester/AGENT.md`, `evals/wiki-ingester.jsonl`, the two agent config JSONs | not read | matched lines only |
| `skills/` `wiki-promote`, `wiki-update`, `wrap-up`, `wiki-report`, `wiki-claims`, `wiki-triage`, `writing-skill-suggestions`, `improving-skills-from-suggestions`, `dream/dreamer-brief.md`; `wiki-seed/migrating-from-claude-to-cursor.md` | not read | matched lines only |

Well built: the skip is one small function that fails loudly on an unreadable sidecar, and left-out entries stay in the "of M" total.

## Summary
Standards: 1 finding (1 suggestion). Worst: the curly-quotes test for a case not shown to happen.
Spec: 3 findings (1 important, 2 suggestions). Worst, and the one blocking finding of the round: no check covers the script's help text, which plan step 1 lists among its new checks.
Change risk: not run, no HIGH file.
Around lens: 1 in-change finding (suggestion), 3 nearby items (advisory).
Standards and Spec both raise the curly-quotes test. The important Spec finding needs an answer before this change moves on: a check, or a plan bullet that says manual.

needs-a-human: none.

Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/311-checker-skips-checked/review-report-round-1.md`

1-3. Changes made: none (review only), apart from this report file.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (The note against report files was in my session context; the task brief itself asked for this file.)
Every lens ran on its default model. The Around lens ran on `sonnet`, from the models table's row. No lens needed a retry.

Not completed:
No test was run, including `test_cycle_scope.py`. The install and `--mode status` have not happened yet. The files marked `not read` in the Around table were seen only as Grep matches.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
