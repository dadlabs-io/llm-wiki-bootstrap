# Review report, round 5: 280-review-page-templates (focused round)

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (resolves). Scope: the five files in `changed-round-5.txt`, diff `a2914c6..HEAD` (about 146 changed lines: CHANGELOG.md 2, `scripts/new-wiki.py` 35, `tests/scripts/test_seeded_local_files.py` 105, `wiki-seed/commands.md` 2, `wiki-seed/user-guide.md` 2), one part per axis, plus the sibling sites of the round-4 findings the fix addressed (spec-17, standards-21 to 26). No untracked files. Spec source: plan.md (step 7) and requirements.md, with the round-4 report and the last section of checkpoints.md (this round authorised, frozen tests may change for standards-22/23/24 provided no assertion is weakened). Deferred and not re-raised: standards-2, 4, 6, 7, 8, 11, 12; spec-9, spec-11. Two lenses ran (Standards, Spec), spawned with `run_in_background: false`; the harness ran them in the background and the review waited for both completion notifications. Lens model: the default tier, not raised. Files outside these five are out of the round.

Summary: Standards 4 findings (worst: suggestion; a sibling duplicate of the standards-21 print loop that the fix left in `_install_tooling.py`, a data clump in the test helper's `run`/`attr` pair, a doubled conditional, a nit). Spec 0 findings: spec-17 is closed in the code and a new test would fail without the fix. The two axes do not overlap. Siblings: standards-22, 24, 25, 26 closed; standards-23 partly open (the finding below); standards-21 closed in `new-wiki.py` and open at its sibling site. Frozen tests: I compared the old and new test text myself (see Checks made under Spec): no assertion weakened. Worth acting on the Standards findings if the round is to close the sibling sites. Nothing here approves the change. Both lenses read every changed line as a diff hunk (their tables say `in part` because they did not read whole files); the file table shows that.

## Standards

- [suggestion] S2 Duplicated Code, `scripts/_install_tooling.py:1520-1523` (the sibling site of standards-21, still open): `print_summary` repeats the edited-kept print loop that `_print_kept` now holds in `new-wiki.py`. Verbatim: `for rel in ts.get("kept") or []:` / `print(f"  edited, kept: {Path(rel).name}")` / `for line in edited_file_choices(ts.get("kept") or [], ts.get("problems") or []):` / `print(line)`. The same two loops live in two modules, so a wording change is made twice.
  Fix: one `print_kept(status)` in `_install_tooling.py` beside `edited_file_choices`, called by `print_summary` and `phase_docs`.
- [suggestion] S4 Data Clumps, `tests/scripts/test_seeded_local_files.py:803` (sibling of standards-23, partly open): `def _overwrite_local_with_a_failing(case: str, run=NW._overwrite_local, attr: str = "overwrite_local") -> dict:`. The pair `run` and `attr` travels together at lines 1002, 1063, 1071 and 1080 (`NW._save_shipped, "save_shipped"`), and nothing ties `attr` to `run`, so a mismatch would run one flag's function with the other's namespace attribute.
  Fix: drop `attr` and derive it from the callable, e.g. `setattr(args, run.__name__.lstrip("_"), "colours.md")`.
- [suggestion] S2 Duplicated Code, `scripts/new-wiki.py:799-800`: the same `had_copy` branch is written twice in one call: `"your copy is as it was" if had_copy else "nothing was written",` and `state_if_left="your copy is as it was" if had_copy else f"{name} was not replaced")`. Two conditionals on one fact can drift apart.
  Fix: compute the two strings once above the `try` and pass them.
- [nit] R8 Absence sentinel, `scripts/new-wiki.py:849`: `state_if_left: str = ""`, where `""` means "not given" and is tested with `state_if_left or state`.
  Fix: `state_if_left: str | None = None` and test `is not None`.

Unverified:
- `tests/scripts/test_seeded_local_files.py` (the line `patches =[mock.patch.object(...` with a continuation line no longer aligned): a missing space after `=` (E225 and E127 style), the same pattern round 4 listed for `failed =status.get`. A formatter or linter enforces it, so it is not counted. It is a new instance of what this round fixed in `new-wiki.py`.
- The Standards lens could not read the deleted helper's body, so its "same faults injected" claim is unverified in its own report; the orchestrator's comparison is under Checks made in the Spec section.
- No test was run; that the new tests pass is unconfirmed here.

Checks made:
- Sibling closures as the lens traced them: standards-22 (one `fake_open`/`fake_unlink` pair left in the tests), standards-24 (no `def _save_shipped` left in the tests), standards-25 (every new function named in the CHANGELOG `Code:` list), standards-26 (`<stem>.shipped<ext>` in `commands.md:74`, `user-guide.md:211`, `INSTALL-INVENTORY.md:210`, `CHANGELOG.md:16` and the `new-wiki.py:1608` help text; a repo grep for `<name>.shipped` and `.shipped.<` outside `.do-code-change` found nothing).
- The orchestrator read `_install_tooling.py:1515-1527` and confirmed the S2 sibling quoted in the first finding.

| Rule or section | Verdict | Search |
|---|---|---|
| 1 Mysterious Name | clear | every added name read in context |
| 2 Duplicated Code | found | `_print_kept` against `_install_tooling.py:1520`; `new-wiki.py:799-800` |
| 3 Feature Envy | clear | new functions read |
| 4 Data Clumps | found | `run`/`attr` at test lines 803, 1002-1080 |
| 5 Primitive Obsession | clear | `state`/`state_if_left` strings read |
| 6 Repeated Switches | clear | `had_copy` branch read |
| 7 Shotgun Surgery | clear | one concept in three files, all listed |
| 8 Divergent Change | clear | `_write_failed` is still one message job |
| 9 Speculative Generality | clear | no new hook or base class |
| 10 Message Chains | clear | none in added lines |
| 11 Middle Man | clear | `_print_kept` does real work |
| 12 Refused Bequest | n/a | no subclass in the diff |
| 13 Magic numbers | clear | new literals are error text |
| 14 Flag Argument | clear | `attr` is a data name, covered under rule 4 |
| 15 Answers and mutates | clear | the test helper returns a dict and mutates only its fixture |
| 16 Hidden Side Effect | clear | `_write_failed` announces its error print |
| 17 Commented-out Code | clear | none added |
| 18 New code nothing uses (R26) | clear | `_print_kept` called at `new-wiki.py:897`, `:917` |
| Comments (C1, C2, C3, R2) | clear | docstrings of `_write_failed`, `_print_kept` and the test helper read |
| Names (N2, N3, N5, N6) | clear | `NW`, `_print_kept` read |
| Names R3 | clear | the `_save_shipped_via_cli` rename removed the clash |
| Functions and control flow | clear | `_write_failed` and `_overwrite_local` read |
| Error handling (R7 to R11) | found (R8, nit) | `state_if_left` default |
| Tests (T1, T3, T5, T6, R12 to R15, T4) | clear | new test covers the new branch; the new test is in `TESTS`; no skips; R15 under Checks made in Spec |
| Python PY1-PY3, PY7, PY8, PY10, PY11 | clear | diff read |
| PY4-PY6 | n/a | no async code |
| PY9 | clear | `hits` asserts each fault fired |

Languages: Python section applied; Markdown has no section.

Well built: the stuck-temp cases now run through one shared helper and assert `hits`, so a pass cannot come from a fault that never fired, and the new test pins the message wording, not just the exit code.

## Spec

No findings. spec-17 is closed: with no local copy, a failed write with a leftover temp file no longer says "nothing was written", and the leftover is named.

Unverified:
- The Spec lens had no shell, so it read the old helper only through the diff; "no assertion weakened" is settled by the orchestrator's comparison under Checks made.
- `scripts/new-wiki.py:829` (`--save-shipped`) says "your copy is as it was" while a leftover `colours.shipped.md.tmp.*` is named. The claim is true (`save_shipped_copy` never touches the user's file), so it is not a finding; whether the line should also say the shipped copy was not written is a wording choice for a person.
- `test-freeze.json` entries carry `"frozen_at": "2026-12-21"`, a day after today's date (2026-12-20); this is a record-keeping oddity in a pipeline file, not code.
- That `atomic_write_bytes` names its temp files `<target>.tmp.*` (the `_temp_files` glob relies on it) was not re-read this round.
- No test was run.

Checks made:
- Frozen tests: I compared `a2914c6` and HEAD in the diff. The deleted `_a_temp_write_fails_and_its_temp_file_stays` had a `fake_open` that wrote `b"part"` to the temp file and raised `PermissionError(13, ...)` for the temp write of its named target, and a `fake_unlink` that refused every `.tmp.` file. The shared helper's `fake_open` does the same for the new `bak-stuck-tmp` and `shipped-stuck-tmp` cases (`TEMP_WRITE_FAILS`) and its `fake_unlink` refuses `.tmp.` files for every case in `STUCK_TEMP_CASES`. The two edited temp-left tests keep all three original assertions (exit 1 with one temp file of the right name; one line naming its path) and gain one (`hits[:1]`); the shipped-write tests only change how the helper is called; the CLI helper is a pure rename at 7 call sites. No assertion is weakened.
- Round-3 and round-4 behaviour kept: with a local copy the message still says "your copy is as it was" and the existing test `test_a_failed_write_says_the_users_copy_is_as_it_was_only_when_there_is_one` still holds (the folder case has no stuck removal, so the temp is removed and "nothing was written" is true).

| Plan item | Verdict | Search |
|---|---|---|
| (A) spec-17 fixed | clear | `_write_failed` callers `new-wiki.py:798`, `:829`, definition `:849`; the only "nothing was written" is the no-copy `state`, replaced by `state_if_left` when `left` is non-empty (`:853`); the new test asserts it is absent and the leftover named |
| (B) other failure cases | clear | exit 2 for `.bak` (`:787`) and `.shipped` (`:816`); no copy refused (`:820`); both flags (`main`); temp-write, replace, stuck-bak, stuck-tmp tests read |
| (C) frozen tests | clear | old and new helper compared (Checks made); `test-freeze.json` carries `fix-4` entries |
| (D) choices print | clear | `_print_kept` `:857-863` called at `:897` (--check) and `:917` (refresh); `edited_file_choices` returns nothing when `problems` is set; no stdin |
| (E) placeholder form | clear | one form in every doc and the help text (grep, outside `.do-code-change`) |
| (F) scope | clear | all five files are in plan `## Scope` |
| Sibling docs, failure wording | clear | grep of wiki-seed, INSTALL-INVENTORY.md, CHANGELOG.md: no failure-message claims |

Well built: the no-copy branch checks the folder for leftovers before it makes any "nothing was written" claim, and the new test pins that at the disk level.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/new-wiki.py` | MEDIUM (state; writes the user's file) | 1 | all changed lines read (diff hunks) | all changed lines read (diff hunks) | — |
| `tests/scripts/test_seeded_local_files.py` | LOW (tests) | 1 | all changed lines read (diff hunks) | all changed lines read (diff hunks) | — |
| `CHANGELOG.md` | LOW (docs) | 1 | line 16 read | line 16 read | — |
| `wiki-seed/commands.md` | LOW (docs) | 1 | line 74 read | line 74 read | — |
| `wiki-seed/user-guide.md` | LOW (docs) | 1 | line 211 read | line 211 read | — |

No high-risk file; the change-risk lens was not run. Files outside these five were reviewed in earlier rounds and are out of this focused round (`_install_tooling.py:1520` is raised only as the sibling site of standards-21).

needs-a-human: none; no finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-5.md

VERDICT: Standards FINDINGS · Spec CLEAR · Change risk NOT RUN · needs-a-human 0
