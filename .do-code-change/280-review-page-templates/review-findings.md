# Review report, round 6: 280-review-page-templates (focused round)

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (resolves). Scope: the six files in `changed-round-6.txt`, diff `d93301a..HEAD` (working tree equals HEAD; about 330 changed lines: `scripts/_install_tooling.py` 84, `scripts/new-wiki.py` 43, `scripts/_wiki_config.py` 3, `tests/scripts/test_seeded_local_files.py` 172, `tests/scripts/test_seeded_gold_files.py` 20, new `tests/scripts/_seeded_toolset.py` 39), one part per axis, plus the sibling sites of the items the fix rounds addressed (standards-27 to 30 from round 5, which `review-findings.md` holds as four bullets; deferred standards-2, 4, 6, 7, 8, 11, 12; spec-9, spec-11). No untracked files. Spec source: plan.md (step 7, Scope) and requirements.md. Two lenses ran (Standards, Spec), both spawned with `run_in_background: false`; the harness ran them in the background and the review waited for both completion notifications. Lens model: the default tier, not raised. The docs (`wiki-seed/*`, `CHANGELOG.md`, `INSTALL-INVENTORY.md`) were not moved by the fix, so they were read only as sibling sites of the deliberate `seed` to `replace` change.

Summary: Standards 9 findings (worst: important; a docstring that now contradicts the `replace` path, a duplicated test setup helper, a dynamic import used to dodge E402). Spec 3 findings (worst: important; `toolset_status` and `global_tooling_status` now disagree on a package holding only seeded gold). The axes do not overlap. Deliberate change (replaced older copy goes to `replace`, reported "replaced"): no reader of the buckets broke, and no doc still calls an older copy "seeded". Frozen tests: old and new text compared, no assertion weakened. Worth acting on the findings of both axes. Nothing here approves the change. Both lenses read every changed hunk of the diff; their tables say `in part` because they did not read every file whole, which the file table shows.

## Standards

- [important] C2 Obsolete comment, `scripts/_install_tooling.py:181`: the docstring of `toolset_seeded_files` says "Created when missing, never replaced like the files of toolset_files()." The fix now replaces an older shipped copy (`replace.append(...)` at `:335`, copied at `:396`), so the sentence is false.
  Fix: "Created when missing; a copy that is still an older shipped version is replaced (see `toolset_status`)."
- [important] G4 Overridden safety, `scripts/_install_tooling.py:143`: `atomic_write_bytes = importlib.import_module("_atomic_io").atomic_write_bytes  # not an import statement: no E402`, while the next import (`:144`) still carries `# noqa: E402`. The dynamic import dodges the lint rule instead of using the file's own scoped suppression, mixes two styles in one file, and the type checker loses the function's type (it carries the atomic-write guarantee in `overwrite_seeded_file` and `save_shipped_copy`). The same pattern is in `tests/scripts/test_seeded_gold_files.py` (`ec`, `it`, `_seeded_toolset`), `tests/scripts/test_seeded_local_files.py` (`_atomic_io`, `it`) and `tests/scripts/_seeded_toolset.py` (`wc`).
  Fix: `from _atomic_io import atomic_write_bytes  # noqa: E402` as the neighbouring imports do, with the reason in a comment; the same in the tests.
- [important] S2 Duplicated Code, sibling of standards-11, `tests/scripts/test_global_toolset.py:54`: `def _toolset_in(tmp: Path) -> Path:` has the body of the helper the diff moved into `_seeded_toolset.py`, and the same file still sets `os.environ["WIKI_GLOBAL_CONFIG"] = str(cfg)` at `:62` and `:704` with no restore (`tests/scripts/test_search_mode.py:49` does too).
  Fix: import `toolset_in` and `config_restored` from `_seeded_toolset` and drop the local copy; wrap the module-level setups the same way. (`test_global_toolset.py` is outside this round's moved files; it is raised only as the sibling site of standards-11.)
- [suggestion] PY2 / S5, sibling of standards-4 (one access style), `scripts/_install_tooling.py:1430` and `:1545`: `len(ts.get('seed') or [])` beside `ts['add']`, `ts['replace']`, `ts['remove']` on the same TypedDict, so two access styles remain. `ToolsetRefresh.failed: list[dict]` (`:307`) is a bare dict with fixed keys (`path`, `reason`, set in `_guarded`).
  Fix: one access style (`ts["seed"]`, guarding the `or {}` callers once); a `FailedOp` TypedDict for `failed`. (The tests' `_summary_with` passes partial dicts without `seed`, which is why `.get` was kept; the fix there is to give that builder the key.)
- [suggestion] F3 / G15 Flag Argument, `scripts/_install_tooling.py:202`: `def edited_file_notes(toolset: dict, choices: bool = True) -> list:`; the boolean selects output inside the function, and `format_tooling_status` passes `choices=False`.
  Fix: keep `edited_file_notes(toolset)` for the three print sites; give the status view the kept and problem lines from a shared helper.
- [suggestion] S2 Duplicated Code, `tests/scripts/test_seeded_local_files.py` (`_install_summary_with_an_edited_file`): its returned dict repeats the literal `{"scripts_copied": 0, "helpers_copied": 0, "skills_installed": 0, "scripts_dest": "s", ...}` of `_summary_with` (`:577`).
  Fix: one summary builder that takes `toolset=`.
- [suggestion] PY9 A test that passes for the wrong reason, `tests/scripts/test_seeded_local_files.py` (`test_the_install_never_reads_stdin`, second check): `with mock.patch.object(sys, "stdin", _StdinThatMayNotBeRead()): text = _summary_with(seed=[], kept=[KEPT_REL])`. `_summary_with` calls only `it.print_summary`, which does not read stdin, so this check cannot fail; the claim rests on the subprocess check.
  Fix: drop the mock here, or name the check for what it shows.
- [nit] G28 Condition not encapsulated, `scripts/new-wiki.py:857`: the condition `state_if_left if left and state_if_left is not None else state` sits inside the f-string.
  Fix: `shown = ...` on its own line.
- [nit] G16 Obscured intent, `tests/scripts/test_seeded_local_files.py:876`: `setattr(args, run.__name__.lstrip("_"), "colours.md")` derives the flag attribute by string handling of a function name, so a rename silently changes which flag the test sets.
  Fix: an explicit mapping `{NW._overwrite_local: "overwrite_local", NW._save_shipped: "save_shipped"}`.

Unverified:
- `tests/scripts/test_local_folder.py:98` (`raw.replace(b"\r\n", b"\n")`) and `tests/scripts/test_global_toolset.py:766` may be siblings of standards-2 (one "equal ignoring line endings" rule); found by grep only, not confirmed as comparisons of the same kind.
- Whether the project's type checker reports the untyped result of the dynamic import: its configuration was not read.
- The new `test_seeded_gold_alone_keeps_toolset_docs_out_of_not_checked` calls `global_tooling_status` with no `toolset_in`, so `toolset_location()` reads the machine's own config (read only; its assertion does not depend on it). Whether that breaks isolation anywhere else was not run.
- No test was run; that the new and edited tests pass is unconfirmed here.

Checks made:
- `str | None` in `_write_failed`'s signature: `.python-version` says 3.13, so the annotation evaluates; no problem.
- Deliberate change: the `replace` bucket is used by `toolset_status` (`:335`), `seed_toolset` (`:396`), `format_tooling_status`, `print_summary` ("changed"), `phase_docs` (`replaced:` and the closing count) and `--check`; no "seeded" label is printed for a replaced copy (Standards lens, and my own grep for `seeded:`, `to seed` and `N seeded` outside `.do-code-change`: only the missing-file labels remain).
- Round-5 items: standards-27 closed (`edited_file_notes` is the one place for `edited, kept:` and `PROBLEM:`; grep of `scripts/` finds no second copy; `_print_kept` is gone), standards-28 closed (`attr` removed; derived attribute, see G16 nit above), standards-29 closed (`state` / `state_if_left` computed once), standards-30 closed (`state_if_left: str | None = None`, tested with `is not None`). Deferred standards-2 (`_same_text` at both sites), 6, 7, 8, 11 (inside the moved files), 12 closed; standards-4 half open (the access-style finding above).

| Rule or section | Verdict | Search |
|---|---|---|
| 1 Mysterious Name | clear | every identifier the diff adds read in context |
| 2 Duplicated Code | found | test_global_toolset.py:54; summary dict literals |
| 3 Feature Envy | clear | `edited_file_notes` formats its input, a formatter by design |
| 4 Data Clumps | clear | `run`/`attr` clump removed; no pair left in the test helpers |
| 5 Primitive Obsession | found | `ts.get` / `ts[...]` mix; bare `failed` dict |
| 6 Repeated Switches | clear | grep "seed" over scripts: one bucket switch |
| 7 Shotgun Surgery | clear | replace-bucket edits checked at the six print/copy sites, all consistent |
| 8 Divergent Change | clear | no new responsibility in a module |
| 9 Speculative Generality | clear | no interface or hook added |
| 10 Message Chains | clear | none in added lines |
| 11 Middle Man | clear | `edited_file_notes` adds logic |
| 12 Refused Bequest | clear | no subclass beyond the TypedDict pair |
| 13 Magic numbers | clear | added literals are paths and test expectations |
| 14 Flag Argument | found | `choices` flag |
| 15 Answers and mutates | clear | `_same_text`, `edited_file_notes` are pure |
| 16 Hidden Side Effect | clear | names match effects |
| 17 Commented-out Code | clear | none added |
| 18 New code nothing uses (R26) | clear | each new function has a caller or is in `TESTS` |
| Comments (C1, C2, C3, R2) | found (C2) | `toolset_seeded_files` docstring |
| Names (N2, N3, N5, N6, R3) | clear | diff read; `replace`/`replaced`/`seeded` match the buckets |
| Functions and control flow | found (G28, G16) | `_write_failed`, test helper |
| Classes, modules and boundaries | clear | the helper module holds one concern |
| Error handling (R7 to R11, G4) | found (G4) | dynamic import |
| Tests (T1, T3, T5, T6, R12 to R15, T4) | found (R14 sibling, PY9) | see findings; R15 under Checks made in Spec |
| Refactoring and scope (R21 to R25) | found (R24) | duplicate test helper left beside the new one |
| Python PY1-PY3, PY7, PY8, PY10, PY11 | found (PY2) | PY10 does not apply (check scripts) |
| PY4-PY6 | n/a | no async code |
| PY9 | found | stdin mock check |

Languages: Python section applied; Markdown has no section.

Well built: one shared `edited_file_notes` feeds `print_summary`, `phase_docs` (both paths) and `format_tooling_status`, so the printed text cannot drift between them; every new test is in `TESTS`, and each test run restores `WIKI_GLOBAL_CONFIG`.

## Spec

- [important] `scripts/_install_tooling.py:346-348` and `:1370-1387`: a package whose only seeded gold is present (no README, wiki-seed or framework docs) now reads "installed" where it read "not-checked" before this round.
  Intent: plan.md, Implementation Decisions: "so an empty package still reads `not-checked`; `global_tooling_status`'s `not_checked` counts the seeded gold"; task #133, nothing to compare against never reads as installed.
  Implemented: `toolset_status` sets `state = "not-checked"` when `if not files:`, where `files` is `toolset_files(pkg)` only (`:317`, `:347-348`). The fix at `:1373` adds `len(toolset_seeded_files(pkg))` to the "toolset docs" count, so `not_checked` loses "toolset docs"; `global_tooling_status` tests only `if not_checked:` (`:1378`) and never `toolset["state"] == "not-checked"`, so the state falls through to "installed" (`:1386-1387`).
  Affected: `--mode status` (`new-wiki.py:539-543`) and the Phase B guard (`new-wiki.py:997`, `complete` at `:1411`). The new test asserts only `not_checked`, so it cannot catch this. Reach: a broken checkout only; real packages always carry the docs. spec-9 is therefore half closed.
  Fix: in `toolset_status` use `if not files and not seeded:`, or have `global_tooling_status` treat `toolset["state"] == "not-checked"` as not checked; add an assertion on `toolset["state"]` to the test.
- [suggestion] `CHANGELOG.md:16`: the `Code:` list names `_print_kept` in `new-wiki.py`, which this fix deleted (grep of `scripts/` finds none), and omits `edited_file_notes`, `_same_text`, `ToolsetStatus`, `ToolsetRefresh` and `SEEDED_FILE_NAMES`. This is the sibling site of standards-25.
  Intent: the entry lists the code it adds. Implemented: the list names a removed function. Affected: a reader of the changelog. Fix: correct the list.
- [suggestion] Stale intent, not a defect: plan.md, Implementation Decisions, "Per seeded file": "matches an older shipped fingerprint -> `seed` (replaced by the gold)", and "A non-empty `seed` makes the state `stale`". The code now puts it in `replace` (`_install_tooling.py:334-335`), deliberately (this round's brief). Fix: update the plan line.

Unverified:
- Finding 1's runtime result: settle by running `global_tooling_status` against a package holding only the four gold files. Nothing was run.
- Whether `_ok` writes to stderr, which `test_a_replaced_older_copy_is_reported_as_replaced_not_seeded` relies on (`"1 replaced" in refreshed.stderr`); not checked.
- `INSTALL-INVENTORY.md:76` says the seeded files are "created when missing and not replaced like the docs: `toolset_seeded_files()` and the `seed` / `kept` / `problems` branches of `toolset_status()` hold the rule". The older-copy replacement now sits in the `replace` branch, so the pointer is partly out of date. I read this line by grep only and the lens did not raise it, so it is not counted; it is a wording choice for a person (the claim "not replaced like the docs" is still true in the edited-copy case).

Checks made:
- Docs against the deliberate change: `wiki-seed/install.md` (the `--overwrite-local` and `--save-shipped` paragraph), `commands.md:73-74`, `user-guide.md:205,211` ("A refresh replaces a copy only while it is a version the framework shipped"), `CHANGELOG.md:16` ("replaces a copy that matches an older shipped version"), `INSTALL-INVENTORY.md:74,192` ("add, replace, remove or seed") and `seed/best-practices-local/README.md:25-29` all describe an older copy as replaced; none calls it seeded.
- Readers of the buckets (the lens's greps of `scripts/` and `tests/`): `toolset_status` callers `seed_toolset:388`, `global_tooling_status:1365`, `new-wiki.py:888`; `seed_toolset` callers `_install_tooling.py:944`, `new-wiki.py:906`; `print_summary` callers `new-wiki.py:511`, `:1019`, `wiki-upgrade.py:68`; `phase_docs` `--check` and refresh including the closing count (counts "seeded" for missing files only, which is correct); `format_tooling_status`; `phase_tooling`; Phase B install-if-missing; `--mode status`. Staleness: `state` is `stale` when `add or replace or remove or seed`, so a replaced older copy still makes the toolset stale. `wiki-upgrade.py` reads only `failed`. None broke.
- `seed_toolset` copies `add + replace + seed` from one merged map `{**toolset_files(pkg), **toolset_seeded_files(pkg)}`; a seeded `rel` in `replace` finds its source (`Path` keys equal).
- Frozen tests, old text against new text from the diff (I compared them myself; the lenses were asked the same R15 question and agree): `test_an_untouched_copy_follows_a_newer_gold` changed from `before["seed"] == [PAGE_REL] and state == "stale"` to `before["replace"] == [PAGE_REL] and before["seed"] == [] and state == "stale"`, and its closing check from "current, with nothing to seed" to "current with nothing to replace or seed": the intended bucket move, with two added conditions, so strengthened. `test_a_fresh_toolset_is_seeded_cleanly_from_the_shipped_gold`: only the setup moved into `_seeded_toolset.toolset_in`; assertions unchanged. `_overwrite_local_with_a_failing` and its four callers: the `attr` argument was dropped and `run.__name__.lstrip("_")` gives `overwrite_local` / `save_shipped`, the same names; assertions unchanged. Both `_run` functions now restore `WIKI_GLOBAL_CONFIG` (added isolation). Removed `os`/`wc` imports: neither is used any more in the gold test, and `wc` is unused in the local test (greps). `test_global_toolset.py` is not in the diff. No assertion is weakened.
- spec-11 closed: `_wiki_config.py` comment now says the install seeds the files `toolset_seeded_files` names, never overwriting an edited one. Plan Scope allows that one comment.

| Plan item or reader | Verdict | Search |
|---|---|---|
| Step 1: a new toolset gets the four files | clear | `seed` bucket `:327-331`, copy loop `:396-399` |
| Step 2: an edited file is kept, never written | clear | `kept` `:336-337`; no write path for `kept` |
| Step 3: untouched older copy follows the gold | found (stale intent) | `:334-335` against plan.md |
| Step 6: docs say what `local/` holds | clear | grep of `seed/` and `wiki-seed/` |
| Step 7: three choices printed, none while `problems` is set | clear | `edited_file_choices:216`, `edited_file_notes`, `print_summary:1546`, `phase_docs:892,911` |
| `--overwrite-local` / `--save-shipped` refusals with `--check` | clear | `new-wiki.py:1604-1609` |
| spec-9 `not_checked` counts the seeded gold | found | `:1370-1373`, `:346-348` |
| spec-11 comment | clear | `_wiki_config.py:523-524` |
| Readers of `seed`/`replace`/`kept`/`problems`/`remove` | clear | greps of `scripts/` and `tests/` for `toolset_status`, `seed_toolset`, `["seed"]`, `["replace"]`, `print_summary`, `format_tooling_status` |
| `--mode status` path | clear | `new-wiki.py:523-543` |
| Docs against code (`_print_kept`, `--save-shipped`) | found (CHANGELOG) | `CHANGELOG.md:16`, grep of `scripts/` |
| Scope | clear | six changed files; `_wiki_config.py` is the one comment the plan now allows |

Well built: the older-copy move to `replace` is applied at every reader (status, summary, `--check`, refresh, closing count) from one set of buckets, and the new test pins the wording at the summary, the `--phase docs` output and the disk.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_install_tooling.py` | MEDIUM (state, writes the user's toolset) | 1 | in part (every changed hunk) | in part (150-430, 782-804, 930-960, 1305-1555) | — |
| `scripts/new-wiki.py` | MEDIUM (state, writes the user's file) | 1 | in part (every changed hunk) | in part (474-545, 770-930, 975-1030, 1589-1620) | — |
| `scripts/_wiki_config.py` | LOW (a comment) | 1 | in part (the hunk) | in part (the hunk) | — |
| `tests/scripts/test_seeded_local_files.py` | LOW (tests) | 1 | in part (every changed hunk) | in part (196-240 plus the diff) | — |
| `tests/scripts/test_seeded_gold_files.py` | LOW (tests) | 1 | in part (every changed hunk) | in part (grep and the diff) | — |
| `tests/scripts/_seeded_toolset.py` | LOW (tests, new) | 1 | in full | in full | — |

No high-risk file; the change-risk lens was not run. Every changed line of each file was read as a diff hunk; no file was read whole except the new one. Files the earlier rounds reviewed and the fix left alone are out of this focused round (`test_global_toolset.py:54` and `test_search_mode.py:49` are raised only as sibling sites of standards-11).

needs-a-human: none; no finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-6.md

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
