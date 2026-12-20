# Review report, round 3: 280-review-page-templates (focused round)

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (resolves). Scope: the six files in `changed-round-3.txt`, diff `d52fec2..HEAD` (about 215 changed lines, one part per axis), plus the sibling sites of the findings fix rounds 2 and 3 addressed. No untracked files. Spec source: plan.md and requirements.md, with doubt-log.md. Prescan passed, so ids, round numbers, dates and width were not raised. Deferred by the requester and not re-raised: standards-2, 4, 6, 7, 8, 11, 12; spec-9, spec-11. Two lenses ran (Standards, Spec), both spawned with `run_in_background: false`; the harness ran them in the background and the review waited for both completion notifications. Lens model: the default tier, not raised. Files outside this round's six (and unmoved since round 2) are out of scope and nothing new is raised in them.

Summary: Standards 3 findings (worst: important). Spec 2 findings (worst: important). The two axes agree on the same two sites in `_overwrite_local` (`scripts/new-wiki.py`): the no-prior-copy gold-write failure says "nothing was written" while a truncated file can remain, and the swallowed `bak.unlink` error leaves a partial `.bak` behind a message that says "nothing was changed". Both are worth acting on, with a test each. Of the addressed findings: standards-13, 14, 15, 16, 17 and spec-13, 14 are fixed at the sites named; spec-12 is fixed (dry run now closes on a warning, exit 0); standards-1 / spec-5 are fixed for the paths the new tests cover, with the two gaps below. Nothing here approves the change. Not read in full by a lens: see the file table.

## Standards

- [important] G4 / R9 `scripts/new-wiki.py:816`: with no prior copy of the file, a gold write that fails after `copyfile` has opened `dst` can leave a truncated file, yet the message says "nothing was written" (`("your copy is as it was" if had_copy else "nothing was written")`). A later refresh then sees a differing file that matches no shipped version and names it `edited, kept`, and `--overwrite-local` would save it as the user's copy. Fix: on the no-copy branch, `dst.unlink(missing_ok=True)` in its own try, say "nothing was written" only when that succeeds, otherwise name the partial path.
  - Lens note: that `shutil.copyfile` leaves a partial destination after a mid-write failure is CPython's behaviour as the lens recalled it; not run here (see Unverified).
- [important] G4 `scripts/new-wiki.py:799-803`: `except OSError: pass` around `bak.unlink(missing_ok=True)`, then a message ending "nothing was changed". When the unlink fails, a half-written `colours.md.bak` stays, the failure is never reported, and the next run refuses on "already exists". Fix: bind the error, and when the unlink fails name the leftover `bak.as_posix()` and the error in the message.
- [suggestion] T1 `tests/scripts/test_seeded_local_files.py` (new tests, about lines 908-949): neither branch above is tested, so both findings would pass the suite unchanged. `_stale_toolset_with_an_edit` always starts with a user copy, so no gold-write test runs with no prior copy. Fix: one test where `bak.unlink` also fails, one gold-write failure with no prior copy that checks the message and the on-disk state.

Unverified:
- That `shutil.copyfile` leaves a partial destination when the write fails after the open (the first finding depends on it; not run this review).
- No test was run in this review; that the 11 new tests pass is not confirmed here.

Checks made:
- PY9, R13, R15 on the 11 tests: the lens found the assertions are on bytes on disk and the printed line, over known fixture contents, so no false pass beyond the gaps named above.
- standards-13 (toolset_status docstring), 14 (`--check` help), 15 (phase_docs docstring), 16 and 17 (the two change-history comments): the lens read each site against its code and raised nothing; fixed.

| Rule or section | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | new names (`bak`, `e2`, `fake_*`) read in context |
| S2 Duplicated Code | clear | Grep `except OSError` in scripts/: sites pre-existing; the deferred standards-12 is not re-raised |
| S3-S12, F3, R1, N7, C5 | clear | new code read in full; `_overwrite_local` is a command with a documented contract |
| G25 Magic numbers | clear | exit codes 1 and 2 are in the docstring |
| S13, G34, S14, G19, G28, G29, R4, G31, G16, S15 | clear | nested try blocks read, depth two; the `problems` branch is reachable by a dry run |
| R26 New code nothing uses | clear | `_new_wiki_module`, `_overwrite_local_with_a_failing`, `OS_ERROR_TEXT` are called by the new tests |
| C1, C2, C3, R2 | clear | `_overwrite_local` docstring and the `phase_docs` comment read against the code |
| R7, R8, R10, R11 | clear | `_overwrite_local` read in full; exit-code change is for I/O failure only |
| G4, R9 | found | the first two findings |
| T1 | found | the third finding |
| T3, T5, T6, R12, R13, R14, R15, T4 | clear | each new test asserts one outcome; no skips |
| PY1-PY8, PY10, PY11 | clear | no `cast`/`Any`; standard library only; script-style tests by repo rule |
| PY9 | clear | patch targets and assertions read |

Languages: Python section applied; Markdown has no section.

Well built: the restore path keeps the user's bytes on disk for the gold-write failure, and the test checks those bytes, so it would fail if the put-back were removed.

## Spec

- [important] `scripts/new-wiki.py:816`: after a failed gold write with no prior copy, "nothing was written" is untrue when a truncated `dst` remains (same site as the first Standards finding).
  - Intent: plan.md step 4, "the gold is written ... no other file in the toolset changes", and the `_overwrite_local` docstring (`new-wiki.py:776-779`), which promises the function "loses nothing" and that errors are named truthfully.
  - Implemented: `shutil.copyfile(seeded[name], dst)` (`:807`) can create or truncate `dst` before it raises; the `except` (`:808-817`) restores only when `had_copy`; otherwise it prints "nothing was written" and never removes the partial `dst`.
  - Affected: a user whose install created the file is told nothing was written; `toolset_status` (`_install_tooling.py:244-250`) then reports the truncated file as `kept`, and nothing repairs it on later refreshes.
  - Fix: when `had_copy` is false, `dst.unlink(missing_ok=True)` (ignoring its OSError) and say the partial file was removed; add a test with no prior copy and a failing gold write.
- [suggestion] `scripts/new-wiki.py:799-802`: when the `.bak` copy fails and its cleanup also fails, the error is swallowed and the partial `.bak` stays.
  - Intent: the docstring (`:779`) says "a half-made .bak is removed".
  - Implemented: `try: bak.unlink(missing_ok=True)` / `except OSError: pass`; the message at `:803` ("nothing was changed") does not name the leftover.
  - Affected: the user's copy is intact, but the next run refuses with "already exists ... an earlier saved copy" (`:787-789`) about a truncated `.bak`, which is a false reason. No test covers this branch.
  - Fix: name the leftover path and the unlink error in the same line.

Unverified:
- A dry run with a broken list exits 0 (`new-wiki.py:886-888`) while `--check` and a real refresh exit 1; plan.md:44-46 gives no dry-run exit code, so it is not raised as a finding. The requester chose it (round 2 spec-12 fix: "keep exit 0"); noted for confirmation only.
- The tests were not run (the lens has no shell); that the 11 new tests pass is unconfirmed.
- `tests/scripts/test_seeded_gold_files.py` (docstring change only) was not read by this lens.

Checks made:
- spec-12 (dry run with a broken list): `phase_docs` 822-890 read in full; `--check` ends on "has a problem (see above)" exit 1, a real refresh puts the list in `failed` and exits 1, a dry run ends on a warning and exit 0; coherent.
- spec-13: Grep `to replace` repo-wide finds only `_install_tooling.py:1347` and the docstring; the line now counts "to seed"; `print_summary` already prints `seeded`.
- spec-14: `wiki-seed/commands.md:73` now carries the flag under "Review-page files", as plan step 6 asks.
- Docs for `--overwrite-local` (install.md 112-114, user-guide.md:211, seed README:29, INSTALL-INVENTORY.md:210, CHANGELOG.md:16): read by this report's orchestrator with Grep; none states an exit code or "nothing is lost" beyond the new install.md sentence, which is true for the paths the tests cover and not for the two findings above.
- Plan invariant "an OSError on one file is recorded in `failed`" for a refresh: `seed_toolset` 292-326 and `_guarded` 281-289 read; unchanged.

| Claim | Verdict | Search |
|---|---|---|
| (a) spec-12 dry run, real refresh, `--check` end coherently | clear | `phase_docs` read in full; dry-run exit 0 flagged unverified above |
| (b) spec-13 "to seed" in the status line | clear | Grep `to replace` repo-wide |
| (c) spec-14 commands.md section | clear | commands.md:73 read |
| (d) `--overwrite-local` I/O paths, docs, tests | found | two findings above; `_overwrite_local` 775-819 and tests 730-919 read, Grep `overwrite-local\|\.bak` |
| (e) docstrings and `--check` help match the code | clear | `toolset_status` 222-227, `phase_docs` 822-834, help 1552-1559 read |
| Plan invariant, OSError into `failed` | clear | `seed_toolset`, `_guarded` read |

Well built: `_shipped_versions` fails safe: a broken list keeps every differing copy, and a real refresh reports it through `failed` and exits 1, which the docs match.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/new-wiki.py` | MEDIUM (state; writes the user's file, `--overwrite-local`) | 1 | in part (`_overwrite_local` 775-819 and `phase_docs` 822-890 in full) | in part (740-939, 1550-1561) | — |
| `scripts/_install_tooling.py` | MEDIUM (install logic; writes only inside the user's toolset) | 1 | in part (221-265) | in part (176-330, hits at 1347-1351, 1466-1473) | — |
| `tests/scripts/test_seeded_local_files.py` | LOW (tests) | 1 | in part (730-949) | in part (730-919) | — |
| `tests/scripts/test_seeded_gold_files.py` | LOW (docstring only) | 1 | not read | not read | — |
| `wiki-seed/commands.md` | LOW (docs) | 1 | not read | in part (line 73) | — |
| `wiki-seed/install.md` | LOW (docs) | 1 | not read | in part (100-120) | — |

No high-risk file; the change-risk lens was not run. Files not read in full by a lens: the three Markdown or docstring-only hunks above by the Standards lens (no retry spawned; the hunks are one sentence, one section and one docstring line, all shown in the diff pasted to the lens), `test_seeded_gold_files.py` by both, and the unchanged parts of the larger files, which are out of this focused round.

needs-a-human: none; no finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-3.md

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
