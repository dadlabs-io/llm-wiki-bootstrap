# Review report, round 4: 280-review-page-templates (focused round)

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (resolves; it is also the merge-base with HEAD). Scope: the eight files in `changed-round-4.txt`, diff `4502624..HEAD` (about 705 changed lines: CHANGELOG.md 2, INSTALL-INVENTORY.md 2, `_install_tooling.py` 55, `new-wiki.py` 110, `test_seeded_local_files.py` 531, three wiki-seed pages 7), one part per axis, plus the sibling sites of the round-3 findings that step 7 closes (standards-18, 19, 20, spec-15, 16). No untracked files. Spec source: plan.md (whole, step 7 new) and requirements.md (Decision 3 kept), with doubt-log.md and plan-red-team-3.md. Prescan passed, so ids, round numbers, dates and width were not raised. Deferred and not re-raised: standards-2, 4, 6, 7, 8, 11, 12; spec-9, spec-11. Two lenses ran (Standards, Spec), both spawned with `run_in_background: false`; the harness ran them in the background and the review waited for both completion notifications. Lens model: the default tier, not raised. Files outside these eight (unmoved since round 3) are out of the round and nothing new is raised in them.

Summary: Standards 6 findings (worst: suggestion; two duplicate-code sites, a flag-argument and a naming nit in the tests, two doc nits). Spec 1 finding (important). The one important finding: a failed write with no local copy of the file still says "nothing was written" in the same line that names a leftover temp file, which is the round-3 defect pattern at a sibling site (`_write_failed`); no test covers it. Round-3 closures, as the Spec lens traced them: standards-18 and standards-19 are closed at their sites; spec-15 is closed for the two branches it named, and the no-copy-plus-leftover combination is still untested; spec-16's exit codes match the plan and its message claim is open for the no-copy case. Worth acting on the Spec finding with a test. The two axes do not overlap on any finding. Nothing here approves the change. Every file was read in full as a diff by both lenses (see the file table); `_install_tooling.py`, `new-wiki.py` and the test file were read beyond their hunks only in part, which is outside this round's scope.

## Standards

- [suggestion] S2 Duplicated Code, `scripts/new-wiki.py:888` and `:911`: the loop `for line in edited_file_choices(status["kept"], status["problems"]): print(line)` appears twice in `phase_docs`, beside the two matching `edited, kept` loops (`:886`, `:909`). The `--check` branch returns at `:903`, so nothing prints twice; the defect is the copy.
  Fix: a helper `_print_kept(status)` that prints the kept lines, the choices and the problems, called from both branches.
- [suggestion] S2 Duplicated Code, `tests/scripts/test_seeded_local_files.py`: `_a_temp_write_fails_and_its_temp_file_stays` re-declares `fake_open` and `fake_unlink`, which `_overwrite_local_with_a_failing` already defines (`def fake_open(path, mode="r", *a, **k):` appears in both).
  Fix: one fault-injection helper with a parameter for the stuck-removal case.
- [nit] F3 Flag Argument, `tests/scripts/test_seeded_local_files.py`: `_overwrite_local_with_a_failing(case, flag="overwrite_local")` and `_a_temp_write_fails_and_its_temp_file_stays(flag, failing_name)` pick behaviour from a string (`run = nw._overwrite_local if flag == "overwrite_local" else nw._save_shipped`).
  Fix: pass the callable (`run=nw._save_shipped`) and the namespace attribute name as separate arguments.
- [nit] R3 Two words for one concept, `tests/scripts/test_seeded_local_files.py`: the module defines `def _save_shipped(pkg, *extra)` (a subprocess helper) while the same file calls the production `nw._save_shipped`.
  Fix: rename the helper `_save_shipped_via_cli`.
- [suggestion] Doc, `CHANGELOG.md` (the #280 entry's `Code:` list): it names `toolset_seeded_files`, `_text_fingerprint`, `_shipped_versions` and `_overwrite_local`, and omits this round's new code: `overwrite_seeded_file`, `save_shipped_copy`, `edited_file_choices`, `shipped_copy_name` (`_install_tooling.py`) and `_save_shipped`, `_seeded_target`, `_temp_files`, `_write_failed` (`new-wiki.py`).
  Fix: append them to that list.
- [nit] Doc, placeholder form: `CHANGELOG.md` writes `<stem>.shipped<ext>`; `wiki-seed/commands.md`, `wiki-seed/user-guide.md` and the `--save-shipped` help text write `<name>.shipped.<ext>`.
  Fix: use one form everywhere.

Unverified:
- CLAUDE.md's standing SOP (`-RefreshOnly`, then `--mode status`) after a script change: the CHANGELOG says "not installed", so it is a post-merge step; not a diff defect and not counted.
- That a Claude session "asks you which, one file at a time" (user-guide.md and install.md): the skill that does it is not in the diff, so the Standards lens did not verify it.
- `scripts/new-wiki.py` in `phase_docs`: the added line reads `failed =status.get("failed") or []` (a missing space after `=`, in place of `failed = status.get(...)`). The orchestrator saw it in the diff; a formatter or linter (E225) enforces it, so it is out of the lens's scope and not counted as a finding.
- No test was run; that the new tests pass is unconfirmed here.

Checks made:
- Round-3 siblings (standards-18/19/20): the lens read `_write_failed`, `_temp_files` and `overwrite_seeded_file`: `_write_failed` names every stray file that still exists, the swallowed `bak.unlink` is named by the caller through `[bak]` in the stray list, the swallowed temp removal in `_atomic_io.atomic_write_bytes` is named through `_temp_files`, and tests `stuck-bak`, `stuck-tmp` and the temp-left tests cover those branches, with a `hits` list proving each fault fired (PY9 clear). The "nothing was written" wording is a Spec finding below, not Standards.

| Rule or section | Verdict | Search |
|---|---|---|
| 1 Mysterious Name | clear | every added identifier read in context |
| 2 Duplicated Code | found | the two `edited_file_choices` print sites; the two test fakes |
| 3 Feature Envy | clear | `_overwrite_local` reads only its own args |
| 4 Data Clumps | clear | `_seeded_target` returns one pair, used by both callers |
| 5 Primitive Obsession | clear | name checks live in `_seeded_target` only |
| 6 Repeated Switches | clear | flag dispatch is in `main` only |
| 7 Shotgun Surgery | clear | the choice text is in one function |
| 8 Divergent Change | clear | helpers stay in their modules |
| 9 Speculative Generality | clear | no new interface |
| 10 Message Chains | clear | none in added lines |
| 11 Middle Man | clear | `_seeded_target` does a lookup |
| 12 Refused Bequest | clear | no subclassing |
| 13 Magic numbers | clear | literals are test fixtures |
| 14 Flag Argument | found | the test helpers' `flag` parameters |
| 15 Answers and mutates | clear | `edited_file_choices`, `_temp_files` are pure |
| 16 Hidden Side Effect | clear | `_write_failed` announces its error print |
| 17 Commented-out Code | clear | none added |
| 18 New code nothing uses (R26) | clear | each new function has a caller (`shipped_copy_name`, `edited_file_choices`, `overwrite_seeded_file`, `save_shipped_copy`, `_seeded_target`, `_temp_files`, `_write_failed`, `_save_shipped`) |
| Comments (C1, C2, C3, R2) | clear | the added comments read in full; the `_overwrite_local` docstring matches its body |
| Names (N2, N3, N5, N6) | clear | new names read |
| Names R3 | found | `_save_shipped` reused in the test module |
| Functions and control flow (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | clear | `_overwrite_local`, `_save_shipped` one path each; nesting two levels; `shutil` still used (lines 324, 412) |
| Classes, modules, boundaries (S16, G8, G17, G18, G13, S17, R5, R6, G35) | clear | `_seeded_target` uses the existing `toolset_location()` seam |
| Error handling (R7, R8, R9, G4, R10, R11) | clear | the `except OSError: pass` in `overwrite_seeded_file` has a stated reason and the caller names the file; the old put-back path is deleted in the same change |
| Tests (T1, T3, T5, T6, R12, R13, R14, R15, T4) | clear | each new branch has a test; boundaries (empty name, `../x`, missing copy, existing shipped copy) covered; no skips |
| Python PY1-PY8, PY10, PY11 | clear | none in added lines; script-style tests are the repo's convention |
| PY9 | clear | each fault asserted through `hits` |

Languages: Python section applied; Markdown has no section.

Well built: the copy-then-restore path is gone, and the fault-injection tests assert that the fault fired (`hits`), so a pass cannot come from a fault that never ran.

## Spec

- [important] `scripts/new-wiki.py:167-168` (the call in `_overwrite_local`) and `:217-221` (`_write_failed`): with no local copy, a failed write still says "nothing was written" even when a leftover is named in the same message.
  Intent: plan.md step 7, Failures: "no 'nothing was written' claim unless the folder was checked for a leftover temp". The message must not state a state the disk does not have.
  Implemented: the call passes `"your copy is as it was" if had_copy else "nothing was written"` as `state`, and `_write_failed` prints `{state}` unconditionally, then appends `; left behind, move or delete it yourself: ...` when `left` is non-empty. A partial `colours.md.tmp.*` can be named in the same line as "nothing was written". No test covers it: the folder test has no leftover, and the leftover tests all have a local copy.
  Affected: a user with no local copy is told nothing was written while a partial temp file sits in `local/`; this is the round-3 defect pattern (spec-15 / spec-16 sibling).
  Fix: when `left` is non-empty, drop the "nothing was written" wording, say the file was not replaced, and name the leftover; add a test: no local copy, the temp write writes part then fails, and the temp removal is refused.

Unverified:
- `scripts/new-wiki.py:1000` (Phase B, before the install): `print(format_tooling_status(tooling))` can print `edited, kept` with no choices. It runs before any refresh and is not a refresh caller, so it is not raised; settle by checking whether the kept lines it prints reach a user who gets no later choices.
- The printed command `new-wiki.py --phase docs --overwrite-local <file>` carries no `--bootstrap-source`. `_derive_bootstrap_source` (`new-wiki.py:336-359`) falls back to the config, the script's checkout, or the cwd. The plan names the command exactly, so it is plan-conformant; whether it runs as printed from a project folder is not verified.
- plan step 7 says the 11 frozen tests have `frozen_at_step` "fix-3"; in `test-freeze.json` only 3 entries carry that literal (the retired put-back tests), and the other 8 are recorded at step 7 with "fix-3" only inside `unfreezes`. All 11 names match the plan; this is a nit against the plan's selector, not the code.
- `<name>.shipped.<ext>` (help text, commands.md, user-guide.md) against `<stem>.shipped<ext>` (plan, CHANGELOG): a notation difference only (the same as the Standards doc nit).
- No test was run; that the new tests pass is unconfirmed.

Checks made:
- The 11 frozen tests, each accounted for in `test-freeze.json` and the diff; none deleted or weakened, byte-equal checks added. Re-pointed in place: `test_a_failed_bak_copy_exits_1`, `..._message_names_the_file_with_the_os_error`, `test_a_failed_bak_copy_leaves_no_bak_with_the_users_file_intact`, `test_a_failed_gold_write_exits_1`, `..._message_names_the_file_with_the_os_error`. Renamed and re-pointed: `test_a_failed_gold_write_puts_the_users_copy_back_leaving_no_bak` to `..._leaves_the_users_file_untouched_with_no_bak`; `test_a_failed_local_folder_exits_1` and its message test to `test_a_failed_temp_write_with_no_local_folder_*`. Replaced: `test_a_failed_put_back_exits_1` to `test_a_failed_replace_exits_1`; `test_a_failed_put_back_message_names_the_file_with_the_bak_path` to `test_a_failed_replace_message_names_the_file_with_the_os_error`; `test_a_failed_put_back_keeps_the_bak_with_the_users_bytes` to `test_a_bak_that_cannot_be_removed_is_named_holding_the_users_bytes`.
- Docs against code (install.md, commands.md, user-guide.md, INSTALL-INVENTORY.md, CHANGELOG.md, help text): the refusals, "cannot be given together", the `.bak` and `.shipped` refusals, the "a Claude session asks one file at a time" sentence and the `wiki-upgrade.py` caller (`:68`) all match the code.
- Round-3 closures: standards-18 (truncated file) closed at its site, since the no-copy gold write is now atomic; standards-19 closed (`overwrite_seeded_file` still swallows the `.bak` unlink, and the caller names the leftover, pinned by `test_a_bak_that_cannot_be_removed_is_named_holding_the_users_bytes`); spec-15 closed for its two named branches; spec-16 exit codes match, message claim open (the finding above).

| Plan item | Verdict | Search |
|---|---|---|
| (a) choices text, `problems` gate, no stdin | clear | Grep `input\(\|isatty\|sys\.stdin` in the three scripts: no hit |
| (b) `print_summary` and `phase_docs` with and without `--check`; every refresh caller | clear for the four callers; line 1000 under Unverified | Grep `print_summary\|_print_tooling_summary\|edited, kept`; Read new-wiki.py 990-1021; callers `--phase docs`, `phase_tooling` (:511), Phase B (:1021), `wiki-upgrade.py:68` |
| (b) commands runnable as printed | unverified | `_derive_bootstrap_source` read; see Unverified |
| (c) `--save-shipped` rules | clear | `_save_shipped` and `main()` read |
| (d) shared write helpers, `.bak` first, old code deleted | clear | diff of `overwrite_seeded_file`, `_overwrite_local` |
| (e) temp write fails | found | `_write_failed` read (the finding) |
| (e) `os.replace` fails, `.bak` removed | clear | `overwrite_seeded_file` read |
| (e) leftover temp or `.bak` named | found for no-copy; clear with a copy | `_temp_files` glob |
| (e) `.bak` exists, exit 2 | clear | `_overwrite_local` read |
| (e) `.shipped` exists, exit 2 | clear | `_save_shipped` read |
| (e) no local copy: `--save-shipped` exit 2, `--overwrite-local` writes with no `.bak` | clear | `saved = dst.is_file()` |
| (e) both flags, exit 2 | clear | `main()` read |
| (f) the 11 frozen tests | clear | Grep of test names; test-freeze.json |
| (g) invariants | clear except the finding's wording | Grep stdin; `--check`/`--dry-run` branches read |
| (h) docs | clear | five doc hunks and help text read |
| (i) round-3 findings | see Checks made | review-report-round-3.md read |
| (j) scope | clear | all eight files are in plan `## Scope` |

Well built: the `_atomic_io` write is shared by both flags, the `.bak` is removed on a gold-write failure, the `.bak` and `.shipped` refusals run before any write, and the choices come from one function that prints nothing when `problems` is non-empty.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_install_tooling.py` | MEDIUM (install logic; writes inside the user's toolset) | 1 | in full (diff hunks) | in full (diff hunks) | — |
| `scripts/new-wiki.py` | MEDIUM (state; writes the user's file) | 1 | in full (diff) | in full (diff) | — |
| `tests/scripts/test_seeded_local_files.py` | LOW (tests) | 1 | in full (diff) | in full (diff) | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full (diff) | in full (diff) | — |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full (diff) | in full (diff) | — |
| `wiki-seed/commands.md` | LOW (docs) | 1 | in full (diff) | in full (diff) | — |
| `wiki-seed/install.md` | LOW (docs) | 1 | in full (diff) | in full (diff) | — |
| `wiki-seed/user-guide.md` | LOW (docs) | 1 | in full (diff) | in full (diff) | — |

No high-risk file; the change-risk lens was not run. Files outside these eight were reviewed in earlier rounds and are out of this focused round.

needs-a-human: none; no finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-4.md

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
