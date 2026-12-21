# 2026-12-21 280-review-page-templates — the toolset's local/ gets the review-page template and colours page, kept once edited

## TL;DR
The global toolset's `wiki/best-practices/local/` folder now gets four seeded files (`colours.md`, `review-page.html`, `ingest-review.md`, `overnight-review.md`): a refresh creates a missing one, replaces an unedited one when the shipped copy moves, and never touches an edited one, which it names as `edited, kept: <file>` and for which it prints three choices (`--overwrite-local <file>`, `--save-shipped <file>`, or nothing). Edits are told from untouched copies by a list of the fingerprint of every version ever shipped (`shipped-versions.json`), so nothing is recorded on the user's machine and the install never prompts. It ended as a kept branch: `features/280-review-page-templates` is not merged, not pushed and not installed (Mark: prepared, not rolled out); verify 3 failed only on the retry-ceiling round count (59 of 59 review items addressed, none open), which Mark approved.

## What changed
- A new toolset gets the four files
- A file you edited is kept
- A newer gold copy: untouched files follow it
- `--overwrite-local <name>` takes the gold over an edited copy
- The four gold files and their fingerprints
- Docs say what the install now puts in `local/`
- An edited file gets three choices, printed (added after the retry-ceiling answer; replaces step 4's write with a temp file and one `os.replace`, and adds `--save-shipped`)

New tags: none (`code-change`, `tooling`, `global-toolset` and `framework-docs` are existing rows).

## Why: decisions and exclusions
### Decisions

Most important first; 1 and 2 change what gets built the most.

1. **How the install knows a seeded file was edited.** **Answered B, Mark's own design (2026-12-19 20:45Z, after the red-team; replaces the earlier A):** the repo ships a list of the fingerprint (sha256, line endings normalised) of every version of each seeded file we have ever shipped. On refresh: missing → create; equals the gold → nothing; matches an older shipped version → untouched, replaced by the gold; matches none → edited, kept and never overwritten. No record on the machine. Every gold change appends its fingerprint, pinned by a test. Earlier recommendation (A, superseded): when the install writes one of these files it records the file's sha256 in a small record (`~/.claude/wiki-toolset-seeded.json`, beside the machine config; not the install manifest, which only the full install writes, while `--phase docs` seeds too). On a later refresh: file missing → create it; file matches the recorded hash (untouched) and our gold copy changed → update it quietly; file differs from the recorded hash (edited) → leave it. Alternative: no record at all, so a file is created once and never updated again; a newer gold copy is only reported. Its risk: every user keeps the first version forever unless they ask, and the "newer version" line shows on every refresh once they edit.
2. **An edited file when our gold copy is newer.** **Wording changed by Decision 1's B:** the install cannot tell which version an edited file started from, so the notice is `edited, kept: <file>` on every refresh while the file differs from every shipped version, whether or not our gold has moved. Everything else as answered (A). Recommendation as first answered: keep the user's file (default NO), name it in the install summary and in `--mode status` as a notice (`newer template available: <file>; yours kept`), with status still `current`. Taking the new one is an explicit `--overwrite-local <file>` on the refresh, which first saves the user's copy as `<file>.bak`. Alternative: no flag; the user copies the gold from the repo by hand.
3. **Who asks the question.** Recommendation: the installer never stops to ask. It reports, and a Claude session that ran it asks the user one file at a time, default No. Alternative: `install-wiki.ps1` asks with a Yes/No prompt (default No) when run by hand in a terminal; its risk: a second code path, and the CLAUDE.md note that the PowerShell prompt fallback "bypasses your role as the conversational layer".
4. **Which files ship.** Answered (A, refined by Mark 2026-12-19 20:04Z: "the second template just includes it for now so it's built for 2, but we only have 1 for now"): four files, `colours.md`, `review-page.html`, and one template per page (`ingest-review.md`, `overnight-review.md`), each naming `layout: review-page.html`. The original recommendation, three:
   - `colours.md`: the colours by role, light and dark;
   - `review-page.html`: the one shared layout, with named colour placeholders;
   - `review-pages.md`: what each page fills in (the ingest review and the overnight page: title, columns, answer options, the extra sections) and how to build a page (copy the template, fill the colours and the text).

   Alternative: two complete HTML templates, one per page. Its risk: two near-copies of the same CSS and script that must change together.

### Exclusions

- #290's work: `/wiki-cycle` building its ingest review from the template, and storing and reading back the answers (the artifact `db` capability). The template's answer controls stay as v1 has them (nothing saved).
- No skill change. The overnight page is built by hand from the template until a skill does it.
- No per-project colours (decision: "left until a project asks for them"), and no copy of these files in a project wiki's own `local/` folder (new-wiki Phase B is unchanged).
- No change to the v1 layout or wording (Mark: "keep them as they are for now"); the one-line overview per ingest row stays a later tweak.
- No change to the framework docs, the six framework-contract docs, or how their local files are read.
- Not merged, not installed (`-RefreshOnly` is not run).

## What the review found
Six review rounds, 59 findings (10 important, 34 suggestion, 15 nit); every one `addressed`, none `wontfix`, none open. Rounds 3 to 6 each reached the retry ceiling (see the verification below).

- standards-1 (suggestion): `_overwrite_local`'s `.bak` copy and gold write had no `try`, so a locked file was a traceback and a failure left `.bak` behind. addressed
- standards-2 (suggestion): "equal ignoring CRLF" was decided two ways in `toolset_status`. addressed
- standards-3 (suggestion): the `edited, kept` and PROBLEM lines were rendered in four places. addressed
- standards-4 (suggestion): `status["kept"]` and `.get("kept")` were two access styles for one field. addressed
- standards-5 (suggestion): three docstrings beside changed code no longer described it. addressed
- standards-6 (suggestion): replacing an older shipped copy was printed as "seeded". addressed
- standards-7 (suggestion): `_shipped_versions` returned an unannotated tuple. addressed
- standards-8 (suggestion): `TOOLSET_LOCAL_DIR` was rebuilt in `new-wiki.py` and the four names typed out again. addressed
- standards-9 (nit): the "not valid JSON" problem dropped the parser's position. addressed
- standards-10 (nit): a task number in a comment. addressed
- standards-11 (nit): the temp toolset setup repeated across two test files. addressed
- spec-1 (important): `INSTALL-INVENTORY.md:140` still said a refresh never adds a file to the toolset's `local/`. addressed
- spec-2 (important): `--overwrite-local` was not documented in `wiki-seed/commands.md`. addressed
- spec-3 (suggestion): `--check` with a broken list ended on "is current". addressed
- spec-4 (suggestion): `--phase docs --dry-run` was silent about a broken list and exited 0. addressed
- spec-5 (suggestion): `_overwrite_local` did not catch I/O errors (agrees with standards-1). addressed
- spec-6 (suggestion): a deeply nested `shipped-versions.json` raised out of `toolset_status` instead of being reported as a problem. addressed
- spec-7 (suggestion): the `local/` README's new section said "here" although the README is also copied into every project wiki. addressed
- spec-8 (suggestion): stale lines the plan's step 6 did not list (`INSTALL-INVENTORY.md:74`, `:191`). addressed
- spec-9 (nit): `not_checked` counted only `toolset_files(pkg)`, not the seeded gold. addressed
- spec-10 (nit): the `--dry-run` line said "would save ... as <file>.bak" even with no local copy. addressed
- spec-11 (nit): the comment at `scripts/_wiki_config.py:524` was false for the four seeded files. addressed
- standards-12 (suggestion): the `edited, kept: <name>` line still rendered in two places each. addressed
- standards-13 (suggestion): the `toolset_status` docstring still said the remove list holds only pages of this pack's skills or agents that no longer ship, though the body also removes top-level pages and old framework docs. addressed
- standards-14 (suggestion): the `--check` help said "Exit 1 when anything would change" but it also exits 1 on a broken list. addressed
- standards-15 (nit): the `phase_docs` docstring omitted that an untouched older shipped copy is replaced. addressed
- standards-16 (nit): a change-history comment in `test_seeded_local_files.py`. addressed
- standards-17 (nit): a step reference left in the `test_seeded_gold_files.py` docstring. addressed
- spec-12 (suggestion): `--phase docs --dry-run` with a broken list printed the PROBLEM line and then a green summary. addressed
- spec-13 (suggestion): the `--mode status` toolset line counted only add, replace and remove. addressed
- spec-14 (suggestion): `commands.md` named the flag only as a clause inside the "See also" bullet. addressed
- standards-18 (important): with no prior copy, a failed gold write could leave a truncated file yet say "nothing was written". addressed
- standards-19 (important): a failed `.bak` cleanup was swallowed and the leftover blocked the retry. addressed
- standards-20 (suggestion): neither of those two branches was tested. addressed
- spec-15 (important): after a failed gold write with no prior copy, "nothing was written" was untrue (same site as standards-18). addressed
- spec-16 (suggestion): a failed `.bak` copy whose cleanup also failed swallowed the error and left the partial `.bak`. addressed
- standards-21 (suggestion): the loop printing the three choices was duplicated in `phase_docs`. addressed
- standards-22 (suggestion): the test fault-injection helpers re-declared `fake_open` and `fake_unlink`. addressed
- standards-23 (nit): a flag-argument string selecting the failing case in a test helper. addressed
- standards-24 (nit): `_save_shipped` named both a subprocess helper and the function it called. addressed
- standards-25 (suggestion): the CHANGELOG `Code:` list omitted the new functions. addressed
- standards-26 (nit): the placeholder form `<stem>.shipped<ext>` was written two ways across the docs. addressed
- spec-17 (important): with no local copy, a failed write still said "nothing was written" beside a named leftover; untested. addressed
- standards-27 (suggestion): `print_summary` repeated the edited-kept print loop. addressed
- standards-28 (suggestion): the test helper's `run`/`attr` pair was a data clump. addressed
- standards-29 (suggestion): one `had_copy` branch written twice in one call. addressed
- standards-30 (nit): `""` used as the "not given" sentinel. addressed
- standards-31 (important): the `toolset_seeded_files` docstring said "never replaced" though an older shipped copy is. addressed
- standards-32 (important): `atomic_write_bytes` bound through `importlib.import_module` with a comment, hiding it from the type checker (the lint-marker clash with floor-guard). addressed in fix round 8 by function-local typed imports
- standards-33 (important): `_toolset_in` in `test_global_toolset.py` duplicated the helper the new tests use. addressed
- standards-34 (suggestion): `ts.get('seed')` beside `ts['add']` was two access styles. addressed
- standards-35 (suggestion): `edited_file_notes(toolset, choices=True)` took a boolean that selected its output. addressed
- standards-36 (suggestion): `_install_summary_with_an_edited_file` repeated a literal summary dict. addressed
- standards-37 (suggestion): the second check of `test_the_install_never_reads_stdin` could pass for the wrong reason. addressed
- standards-38 (nit): a compound condition inside an f-string at `new-wiki.py:857`. addressed
- standards-39 (nit): a flag attribute derived by string handling in a test. addressed
- spec-18 (important): a package holding only the seeded gold read "installed" instead of `not-checked`. addressed
- spec-19 (suggestion): the CHANGELOG `Code:` list named `_print_kept`, which the fix had deleted, and omitted `edited_file_notes`. addressed
- spec-20 (suggestion): plan.md still said an older shipped copy goes to `seed`, not `replace`. addressed

## What was verified
Verify 3 (fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c, HEAD 7c8b3e7), `VERDICT: FAIL — findings-addressed`, the one FAIL a named exception Mark approved (checkpoints.md, Pre-finish gate). Per-layer lines from `verification-result.md`:

tests: PASS - fresh, each through `uv run python`: test_seeded_local_files.py "324/324 passed"; test_seeded_gold_files.py "38/38 passed"; test_global_toolset.py "91/91 passed"; test_wiki_upgrade.py "5/5 passed"; test_install_incomplete.py "25/25 passed"; test_utf8_output.py "16/16 passed"; test_not_checked.py "23/23 passed"; test_refresh_prunes.py "11/11 passed"; test_search_mode.py "82/82 passed"; test_cycle_scope.py "330/330 passed" and test_repo_raw.py "61/61 passed" (both load `_install_tooling.py` through `spec_from_file_location`, so they exercise the function-local `from _atomic_io import ...`). Full suite (`run_all.py`, once): "files 81, non-zero 0: []"; test_dedup_content.py "15/15 passed" (no flake this run, so no re-run). The named files ran while the full suite ran in the background; the suite's own lines agree (324/324, 38/38, 91/91).

diff-contains-fix: PASS - `git diff 858a937 --stat -- . ':!.do-code-change'`: 21 files, 2514 insertions, 68 deletions: CHANGELOG.md, INSTALL-INVENTORY.md, scripts/{_install_tooling.py, _wiki_config.py, new-wiki.py}, seed/best-practices-local/{README.md, colours.md, ingest-review.md, overnight-review.md, review-page.html, shipped-versions.json}, seed/global-toolset-README.md, seed/how-to/_FRAMEWORK_MANAGED.md, tests/scripts/{_seeded_toolset.py, test_global_toolset.py, test_search_mode.py, test_seeded_gold_files.py, test_seeded_local_files.py}, wiki-seed/{commands,install,user-guide}.md. `git status --short` empty. `scripts/wiki-upgrade.py` is in Scope, not in the diff: it reaches `print_summary` and is driven by `test_wiki_upgrade_prints_the_choices_for_an_edited_file`. Read at HEAD: `overwrite_seeded_file` / `save_shipped_copy` (`_install_tooling.py:244-274`, each with a function-local `from _atomic_io import atomic_write_bytes`; no module-level dynamic import left, `grep atomic_write_bytes` shows only these), `edited_file_choices` / `edited_file_notes` (`:217-241`), the `unchecked` line (`:1401`), `_write_failed` / `_temp_files` (`new-wiki.py:848-857`), `--save-shipped` in `seed/best-practices-local/README.md:30` and `wiki-seed/commands.md:74`.

findings-addressed: FAIL (named exception, approval recorded beside it) - `review-ledger.py query --diff-base 858a937 --cap 3`: last lines "review-ledger: not yet met - halt: round 6 is past the cap of 3 -> the retry-ceiling checkpoint" / "review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)". The query no longer prints any `open` item. Its remaining output is seven STALE lines (spec-15, spec-17, spec-18, spec-2, standards-18, standards-19, standards-31: the file moved since the verdict) and the per-file list. The ledger (59 items) holds 59 `addressed` and 0 `open`; the only reason the layer is not `met` is the halt on the round count, which Mark approved ("another round" at round 6, "can we resolve the lint-marker clash" after verify 2, "yes sounds good! please close it and remove it from the task list" at the Pre-finish gate). Rounds 7 and 8 went to verify without a further review round; their `addressed` verdicts rest on site re-reads and green runs, not a review lens.

frozen-tests: PASS - `check-freeze.py .do-code-change/280-review-page-templates/test-freeze.json` (114 entries, recorded 2026-12-21): "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason". `check-freeze.py .do-code-change/test-freeze.json` (698 entries): "frozen-tests layer: PASS — 698 entries checked, all match or unfrozen with a reason (34 retired: deleted on purpose) (324 frozen green, each with its reason)" / "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason".

coverage: PASS - every plan done criterion is pinned by an `existing` test, or `manual` as plan.md `## Testing Decisions` marks it (the two docs steps). Fix round 8 changed no behaviour: only import placement, the test patch target (`_atomic_io.atomic_write_bytes`) and one README sentence.

bar-unmoved: PASS - `floor-guard.py --base 858a93736c7c40068b7d54236c097f270b4a1b1c`: "floor-guard: clean (2514 added, 68 removed lines checked)" / "floor-guard: exit 0 - clean: no move lowers the bar".

in-scope: PASS - `scope-guard.py check`: "scope-guard: exit 0 - PASS: every touched file is inside the declared scope".

tests-bite: off - `prove_tests_bite.py --check --base 858a937`: "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)" / "VERDICT: OFF". A standing setting, not a FAIL.

Not installed: `-RefreshOnly`, `--mode tooling` and `--phase docs` were not run against the real toolset; the branch is not merged and nothing was pushed.

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-21-280-review-page-templates/`.

- [budget.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/budget.json)
- [changed-round-2.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/changed-round-2.txt)
- [changed-round-3.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/changed-round-3.txt)
- [changed-round-4.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/changed-round-4.txt)
- [changed-round-5.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/changed-round-5.txt)
- [changed-round-6.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/changed-round-6.txt)
- [checkpoints.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/doubt-log.md)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-12-21-280-review-page-templates/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/name-review.md)
- [parked.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/parked.md)
- [plan-red-team-2.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/plan-red-team-2.md)
- [plan-red-team-3.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/plan-red-team-3.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/plan-red-team.md)
- [plan-review.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/plan-review.md)
- [plan.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/plan.md)
- [readonly-plan-review.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/readonly-plan-review.json)
- [readonly-red-team-2.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/readonly-red-team-2.json)
- [readonly-red-team-3.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/readonly-red-team-3.json)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-3.md)
- [review-report-round-4.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-4.md)
- [review-report-round-5.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-5.md)
- [review-report-round-6.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/review-report-round-6.md)
- [run.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-21-280-review-page-templates/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-21-280-review-page-templates/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-11-20 243-framework-docs-master](2026-11-20-243-framework-docs-master-framework-docs-move-to-wiki-best-practices.md) (not revised; this change narrows its Decision 7, "every other file in `local/` is the user's", for the four seeded files only)
- [HTML review pages and user-owned colours and templates, 2026-12-16](../decisions/html-review-pages-and-user-owned-colours-and-templates-2026-12-16.md) (the decision this change implements)
- [Global toolset: one notebook for every tooling doc, 2026-10-05](../decisions/global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md) (revised at this finish)
