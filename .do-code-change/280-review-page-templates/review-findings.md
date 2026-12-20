# Review report, round 2: 280-review-page-templates (focused round)

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (resolves). Change: working tree against it, `.do-code-change/` left out, no untracked files, 20 commits. The round reviews the fix round only: the diff from 6333b96 (round 1's code, identical to 2129695) to the working tree, about 180 changed lines, plus the sibling sites of each addressed finding, so one part per axis. The nine files `review-ledger.py changed` listed were the starting scope. Spec source: plan.md and requirements.md, with doubt-log.md. Prescan exit 0, so ids, round numbers, Q numbers, dates and width were not raised. Left open by instruction and not re-raised: standards-1, 2, 4, 6, 7, 8, 11; spec-5, 9, 11. Two lenses ran (Standards, Spec), both spawned with `run_in_background: false`; the harness ran them in the background and the review waited for both completion notifications. Lens model: the default tier, not raised.

Summary: Standards 6 findings (worst: suggestion). Spec 3 findings (worst: suggestion). Of the 12 addressed findings: standards-9, spec-1, 6, 7, 10 are fixed; spec-4 is fixed; spec-3 is fixed for `--check` only; standards-3, standards-5, spec-2, spec-8 are only partly fixed (the findings below name what is left); standards-10 is fixed at the named line, with two new change-history comments added by the fix round. The two axes agree on one point: the problem and "edited, kept" lines are still rendered in four places each (Standards) and a PROBLEM line can still be followed by an all-clear on a dry run (Spec). Both axes' findings are worth acting on. Nothing here approves the change. Files not read in full by a lens: see the file table.

## Standards

- [suggestion] S2 (standards-3 partly fixed) `scripts/new-wiki.py:832,853` and `scripts/_install_tooling.py:1348,1466` each render `edited, kept: {Path(rel).name}`, and the PROBLEM line is rendered at `new-wiki.py:834,855` and `_install_tooling.py:1350,1468`: the label now matches (`PROBLEM:`), but no formatter was added, and the fix added one more copy (`new-wiki.py:855`). Fix: one helper (for example `_status_notes(ts) -> list[str]`) called from all four places.
- [suggestion] C2 (standards-5 partly fixed) `scripts/_install_tooling.py:223-224`: the edited `toolset_status` docstring still says the remove list is "pages of this pack's skills or agents that no longer ship", but the body (`:251`, `:255-257`) also removes the pack's top-level pages and the old framework docs. Fix: name all three kinds.
- [suggestion] C2 (standards-5 sibling) `scripts/new-wiki.py:1531`: the `--check` help says "Exit 1 when anything would change", but `--check` now also exits 1 with nothing to change when the list is broken (`new-wiki.py:840-843`). Fix: add "or the shipped-versions.json list has a problem".
- [nit] C2 (standards-5 sibling) `scripts/new-wiki.py:806`, phase_docs docstring: "created when missing, never replaced once edited" omits that an untouched older shipped copy is replaced (`_install_tooling.py:246-247`). Fix: "created when missing, or replaced while still an older shipped version; an edited one is kept".
- [nit] C1 (standards-10 sibling) `tests/scripts/test_seeded_local_files.py:740`: `# Written after this round's hand mutation pass: it pins F12 (...)` is a change-history comment the fix round added (the prescan does not match it). Fix: keep only the rationale, "Pins the destination in the dry-run line."
- [nit] C1 (standards-10 sibling) `tests/scripts/test_seeded_gold_files.py:2`: the fix replaced "task #280, step 5" with "(step 5 of the review-page templates change)", still a plan-step reference. Fix: drop the parenthetical.

Unverified:
- `tests/scripts/test_seeded_local_files.py` TESTS tuple: the diff shows `...from_the_gold,test_status_lists_...` with the space after the first comma lost; the lens skipped it as a formatter's job and I did not confirm the repo has a formatter. Not counted.
- `tests/scripts/test_seeded_local_files.py:571` ("Written after the hand mutation pass of step 5's dispatch") is the same habit in a line the fix round did not touch; not raised.
- No test was run in this review.

Checks made:
- standards-9: `_install_tooling.py:204` now reads `is not valid JSON ({e})`; fixed.
- standards-10: Grep of the changed files for `#280`, `task #`, `step \d`, `review-page templates` finds no hit at `_install_tooling.py:154` or in `test_global_toolset.py`; fixed at those sites.

| Rule or section | Verdict | Search |
|---|---|---|
| S2 Duplicated Code | found | Grep `edited, kept` and `PROBLEM` across `*.py` |
| S1, S3-S12, G25, F3, R1, N7, C5 | clear | new names, loops and bodies read in context |
| R26 New code nothing uses | clear | Grep for `SEEDED_FILE_NAMES`, `toolset_seeded_files`, `_text_fingerprint` |
| Comments and docstrings (C1, C2, C3, R2) | found | C1 and C2 findings above; C3, R2 clear |
| Functions and control flow | clear | `seed_toolset`, `phase_docs`, `_overwrite_local` bodies read |
| Error handling | clear | the new `except (ValueError, RecursionError) as e` read; R9 satisfied |
| Tests (T1, T3-T6, R12-R15) | clear | the seven new tests read against the three fixes |
| Python (PY1-3, PY7-9, PY11; PY10 not flagged: script-style tests by repo rule) | clear | the diff's Python read |

Languages: Python section applied; Markdown has no section.

Read depth (Standards lens): `scripts/_install_tooling.py` in part (150-330, 1330-1479, every changed line); `scripts/new-wiki.py` in part (775-870, 1520-1539, every changed line); `test_seeded_local_files.py` in part (1-30, 630-770); `test_seeded_gold_files.py` in part (1-12); `test_global_toolset.py` not read (comment-only change, Grep); INSTALL-INVENTORY.md, README.md (seed), commands.md, install.md not read by this lens (Markdown prose, the lens did not open their hunks; no retry was spawned for them).

Well built: `_shipped_versions` returns a named problem with the parser's error instead of crashing, and `toolset_status` stays read-only with a test per broken-list label.

## Spec

- [suggestion] `scripts/new-wiki.py:854-866`: with a broken list, `--phase docs --dry-run` prints the PROBLEM line and then ends on a green `_ok(summary)` (spec-3's sibling).
  - Intent: plan.md:44-46, "reported loudly ... `--check` exits 1 while it is non-empty"; round 1's spec-3 was the operator reading "is current" beside a PROBLEM line.
  - Implemented: line 855 prints `PROBLEM: ...`; `failed` is empty on a dry run because `seed_toolset` returns at `_install_tooling.py:304-305` first; line 866 `_ok(summary)`, return 0.
  - Affected: a dry-run reader sees a problem line followed by a success line.
  - Fix: when `status["problems"]` is non-empty, close with `_warn(... has a problem (see above))` and keep exit 0 (the new test expects 0).
- [suggestion] `scripts/_install_tooling.py:1345-1346` (spec-8 sibling): the `--mode status` toolset line counts only add, replace and remove.
  - Intent: INSTALL-INVENTORY.md:192 (revised by the fix) says status reports "the files to add, replace, remove and seed".
  - Implemented: `({len(ts['add'])} to add, {len(ts['replace'])} to replace, {len(ts['remove'])} to remove)`; a toolset stale only through seeded files reads "stale ... (0 to add, 0 to replace, 0 to remove)".
  - Affected: `--mode status` readers.
  - Fix: add `{len(ts.get('seed') or [])} to seed`.
- [suggestion] `wiki-seed/commands.md:69` (spec-2 partly fixed): the flag appears only as a clause inside the "See also" link bullet for `install`.
  - Intent: plan.md:172-173, "`--overwrite-local` in `commands.md`".
  - Implemented: the clause reads "installing the framework on a fresh machine, and `new-wiki.py --phase docs --overwrite-local <file>`, which takes the shipped copy ...". commands.md lists slash commands and has no `--phase docs` entry.
  - Affected: a reader of the command reference finds the flag only inside a link description.
  - Fix: a short usage line or row beside the docs refresh, or amend plan step 6 with the reason it sits on install.md.

Unverified:
- Test outcomes of the seven new tests, and that `json.loads` on 100000-deep input raises `RecursionError` (Python's behaviour, not run).
- `CHANGELOG.md:16` was not read this round (the deep-nesting claim there is true only if the catch holds); "restore that file from git" in `install.md:145` assumes the clone is a git checkout.
- Seen in my own read of the diff, not backed by a lens, so not counted: a real `--phase docs` refresh with a broken list prints the problem twice, as `PROBLEM: <text>` (`new-wiki.py:855`) and as `FAILED <path>: <text>` (`_install_tooling.py:322-323` puts the problem in `failed`); `print_summary` (`:1467-1472`) did so already.

Checks made:
- spec-1: INSTALL-INVENTORY.md:140 now ends "(the toolset's `local/` also gets the four review-page files, created when missing; see section G)"; section G exists at :178. Fixed.
- spec-3: `new-wiki.py:840-843` returns 1 with "has a problem (see above)" and no refresh advice. Fixed for `--check`.
- spec-4: `new-wiki.py:854-855` prints the PROBLEM line in the non-check path, dry run included; exit 0 kept. Fixed.
- spec-6: `_install_tooling.py:203` catches `(ValueError, RecursionError)`; no other `json.loads` site reads the shipped list. Fixed.
- spec-7: README.md:25 reads "In the global toolset's copy of this folder"; the sibling pages (`global-toolset-README.md:42`, `_FRAMEWORK_MANAGED.md:36`, `user-guide.md:144,166`) are copied only into the toolset. Fixed.
- spec-8: INSTALL-INVENTORY.md:74 and :192 and install.md:145 are revised; the code line above is the one site left.
- spec-10: `new-wiki.py:789-792` words the dry run by `had_copy`; no `.bak` is named when no copy exists. Fixed.

| Claim | Verdict | Search |
|---|---|---|
| spec-1 | clear (fixed) | INSTALL-INVENTORY.md:134-141, Grep `## G.` |
| spec-2 | found (partly) | commands.md read in full, Grep `overwrite-local` |
| spec-3 | found (sibling) | new-wiki.py:825-866 read |
| spec-4 | clear (fixed) | new-wiki.py:847-855, `_install_tooling.py:304-305` |
| spec-6 | clear (fixed) | `_install_tooling.py:194-208`, Grep `RecursionError\|json\.loads` in scripts/ |
| spec-7 | clear (fixed), siblings clear | README read in full; Grep `colours\.md\|review-page\|four (review\|files)` in seed/, wiki-seed/, skills/, CHANGELOG.md |
| spec-8 | found (partly) | Grep `to add\|to replace\|added, replaced\|replace or remove\|add, replace` repo-wide; `_install_tooling.py:1336-1363, 1440-1475` read |
| spec-10 | clear (fixed) | new-wiki.py:775-800 |

Read depth (Spec lens): `new-wiki.py` in part (775-870); `_install_tooling.py` in part (177-336, 1280-1363, 1440-1475); INSTALL-INVENTORY.md in part (60-85, 134-141, 184-195); install.md in part (100-150); commands.md and seed README in full; `test_seeded_local_files.py` in part (1-60, 640-754); CHANGELOG.md not read (Grep only); the two other test files not read (comment-only).

Well built: the broken-list path now fails the same way in `--check` and a refresh, and each new `PROBLEM:` line comes from one code path per function.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_install_tooling.py` | MEDIUM (state, install logic; writes only inside the user's toolset) | 1 | in part (changed ranges) | in part (changed ranges) | — |
| `scripts/new-wiki.py` | MEDIUM (CLI flag `--overwrite-local`, state) | 1 | in part (changed ranges) | in part (changed ranges) | — |
| `tests/scripts/test_seeded_local_files.py` | LOW (tests) | 1 | in part | in part | — |
| `tests/scripts/test_seeded_gold_files.py`, `test_global_toolset.py` | LOW (tests, comment-only) | 1 | in part / not read | not read | — |
| `seed/best-practices-local/README.md` | LOW (docs) | 1 | not read | in full | — |
| `INSTALL-INVENTORY.md`, `wiki-seed/install.md` | LOW (docs) | 1 | not read | in part | — |
| `wiki-seed/commands.md` | LOW (docs) | 1 | not read | in full | — |

No high-risk file; the change-risk lens was not run. Files the round 1 reviewed and the fix left alone (the four gold files, `shipped-versions.json`, CHANGELOG.md, user-guide.md, the two seed docs) are out of this round and nothing new is raised in them. Files not read in full by a lens, named: the Markdown hunks above by the Standards lens (no retry spawned), `test_seeded_local_files.py` (the new tests read, the rest not), and the two comment-only test files.

needs-a-human: none; no finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-2.md

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
