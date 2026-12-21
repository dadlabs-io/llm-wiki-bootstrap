# Review report, round 1: 280-review-page-templates

Fixed point 858a93736c7c40068b7d54236c097f270b4a1b1c (merge-base equals it; resolves). Change: working tree against it, `.do-code-change/` left out; no untracked files; 17 commits. About 1,250 changed lines (tests 968, source and docs about 280), so one part per axis. Spec source: plan.md and requirements.md, with doubt-log.md passed to the Spec lens. Both lenses were spawned with `run_in_background: false`; the harness ran them in the background anyway, and the review waited for both completion notifications. Review model for the lenses: the default tier (not raised).

Summary: Standards 11 findings (worst: suggestion; one rule-by-rule cluster on duplicated rendering and uncaught I/O in `--overwrite-local`). Spec 11 findings (worst: important, two: a stale "never added" row in INSTALL-INVENTORY.md:140, and `--overwrite-local` missing from commands.md, which plan step 6 names). The axes agree on one point: `_overwrite_local` has no I/O error handling. Both axes' findings are worth acting on; the Spec important items first. Nothing here approves the change. The notebook decision page that plan step 6 names was not read by anyone (outside the repo).

## Standards

- [suggestion] R10 `scripts/new-wiki.py:792-796` (`_overwrite_local`): the `.bak` copy and then the gold write have no `try`; an OSError (an editor holding the file open, common on Windows) is a traceback, and a failure after the `.bak` copy leaves `.bak` behind so the retry refuses at `if bak.exists():` (line 786). Fix: wrap both copies, return 2 through `_err`, remove `bak` if the gold write fails after it was made; `seed_toolset` routes its writes through `_guarded`.
- [suggestion] S2 `scripts/_install_tooling.py:232` vs `:242`: the "equal ignoring CRLF" rule is decided two ways in `toolset_status` (`dst.read_bytes().replace(b"\r\n", b"\n") != ...` and `mine == _text_fingerprint(src)`). Fix: one helper used at both.
- [suggestion] S2 `scripts/new-wiki.py:829,846` and `scripts/_install_tooling.py:1344,1462`: the "edited, kept" and PROBLEM lines are rendered in four places, and the PROBLEM label differs (`PROBLEM  {problem}` at new-wiki.py:831, `PROBLEM: {problem}` at _install_tooling.py:1346,1464). Fix: one formatter used by all four.
- [suggestion] PY2 `scripts/new-wiki.py:829` reads `status["kept"]` while `scripts/_install_tooling.py:1343` reads `(ts or {}).get("kept") or []`; `toolset_status` is `-> dict`. Fix: a TypedDict for the status shape, one access style.
- [suggestion] C2 three docstrings beside changed code no longer describe it: `_install_tooling.py:223-224` (toolset_status omits seed/kept/problems), `:293-294` (`failed` is "every file operation that raised OSError" but `:318-319` appends a non-OSError entry), `new-wiki.py:803-804` (phase_docs docstring omits the four seeded files). Fix: update each.
- [suggestion] R3 `_install_tooling.py:244-245`: replacing an older shipped copy goes into the `seed` bucket, which the summary (`:1460`) prints as "seeded". Fix: a separate bucket or a name covering create and replace.
- [suggestion] PY3 `_install_tooling.py:194`: `def _shipped_versions(pkg: Path) -> tuple:` returns `(versions, problem)` and callers branch on `problem`. Fix: annotate `tuple[dict[str, list[str]], str | None]`.
- [suggestion] S2 `new-wiki.py:784` rebuilds `TOOLSET_LOCAL_DIR` (`toolset_location()[0] / "wiki" / "best-practices" / "local" / name`), and the four names are typed out again in the help text at `new-wiki.py:1525`. Fix: take `dst` from the `toolset_seeded_files` key and build the help text from `SEEDED_FILE_NAMES`.
- [nit] R9 `_install_tooling.py:204`: `f"{where}: is not valid JSON"` drops the parser's position; `scripts/wiki-promote.py:378` includes it. Fix: append `({e})`.
- [nit] C1 `_install_tooling.py:154`: `# … and then respects (task #280)`, a task number in a comment (the prescan does not cover task numbers). Fix: drop it if the repo does not want that habit.
- [nit] S2 and R14 in tests: `tests/scripts/test_seeded_gold_files.py:224-233` repeats the temp toolset setup of `test_seeded_local_files.py:42-51`, and both set `os.environ["WIKI_GLOBAL_CONFIG"]` (`test_seeded_local_files.py:50`, `test_seeded_gold_files.py:232`) without restoring it. Fix: import `_toolset_in`; restore the variable in a `finally`.

Unverified:
- `tests/scripts/test_global_toolset.py`'s three edited assertions were read from the pasted diff only, not in the file (the diff is the whole change to that file).
- R26 caller searches covered `scripts/` and the new tests only.

Checks made:
- The lens's R26 row lists each new function and constant with a caller (`_install_tooling.py:181,235,236,308`, `new-wiki.py:779,817`).

| Rule or section | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every added identifier read in its function |
| S2 Duplicated Code | found | Grep for `replace(b"\r\n"`, `edited, kept`, `PROBLEM`, the local path; setup in both test files |
| S3 Feature Envy | clear | read `_shipped_versions`, `toolset_seeded_files`, `_overwrite_local` |
| S4 Data Clumps | clear | every `failed.append` and `{path, reason}` read |
| S5 Primitive Obsession | clear | fingerprint validated in one place |
| S6 Repeated Switches | clear | new branches in toolset_status and seed_toolset read |
| S7 Shotgun Surgery | clear | one concept per module |
| S8 Divergent Change | clear | `_overwrite_local` is the CLI branch |
| S9 Speculative Generality | clear | no new interface or base class |
| S10 Message Chains | clear | every `ts[...]` and `.get` read |
| S11 Middle Man | clear | each new function read |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers | clear | 64 is the sha256 hex width in `_FINGERPRINT` |
| F3 Flag Argument | clear | no flag switch |
| R1 Answers and mutates | clear | toolset_status (222-260) does no write |
| N7 Hidden Side Effect | clear | seed_toolset's name announces writes |
| C5 Commented-out Code | clear | every added comment read |
| R26 New code nothing uses | clear | Grep of `scripts/` for each new name |
| Comments and docstrings (C1, C2, C3, R2) | found | C1 `:154`; C2 three docstrings; C3, R2 clear |
| Names (N2, N3, N5, N6, R3) | found | R3 `:244-245`; others clear |
| Functions and control flow | clear | S13, G34, G19, G28, G29, R4, G31, G16, S14, S15 read on the new bodies |
| Classes, modules and boundaries | clear | S16, G8, G7, G17, G18, G13, S17, S18 (n/a), R5, R6, G35, G1 |
| Error handling | found | R9 `:204`, R10 `new-wiki.py:792-796`; R7, R8, R11, G4 clear |
| Boundary conditions | clear | G3 (empty name refused, test read), G33, G26, G2 |
| Tests | found | R14 env var; T1, T3, T4, T5, T6 (n/a), R12, R13, R15 clear |
| Python | found | PY2, PY3; PY1, PY4-PY6 (n/a), PY7-PY9, PY11 clear; PY10 not flagged (script-style tests by repo rule) |

Languages: Python section applied; Markdown, HTML and JSON have no section, so they were reviewed on the language-agnostic rules alone.

Read depth (Standards lens): `_install_tooling.py` and `new-wiki.py` in part (every changed hunk, plus the surrounding code named above); both new test files in full; `test_global_toolset.py` the pasted diff only; the Markdown, HTML and JSON files in full through the diff bundle.

Well built: the seeded-file rule is a pure read in `toolset_status`, the broken-list path fails closed (a differing copy is kept), each new name has a caller, and the tests check exact bytes and a snapshot of the whole tree.

## Spec

- [important] `INSTALL-INVENTORY.md:140`: the template row still says a refresh never adds a file to the toolset's `local/`, which the change now does.
  - Intent: requirements.md Fact 22, "Each needs a line for the new files"; plan.md step 6, "Docs say what the install now puts in `local/`".
  - Implemented: line 140 reads "Every other file in a `local/` folder is the user's and is never added, changed or removed by a refresh" (confirmed by my own Grep of the file); `seed_toolset` adds the four files (`scripts/_install_tooling.py:308-312`).
  - Affected: readers of the inventory; the claim is false for the toolset's `local/`.
  - Fix: append "(the toolset's `local/` also gets the four review-page files, created when missing; see section G)".
- [important] `wiki-seed/commands.md`: plan step 6's done criterion is unmet, `--overwrite-local` is not documented there.
  - Intent: plan.md step 6, "`--overwrite-local` in `commands.md`".
  - Implemented: my Grep of commands.md for `overwrite-local|--phase docs` returns no match; the flag appears only in `install.md:112,114` and `user-guide.md:209,211`.
  - Affected: a user looking in the command reference will not find the flag (the implementer reported choosing install.md instead of the plan's file).
  - Fix: add the flag beside the docs refresh in commands.md, or amend the plan's step 6 with the reason.
- [suggestion] `scripts/new-wiki.py:834-838`: `--check` with a broken list ends on "is current".
  - Intent: plan.md:45-46, "`--check` exits 1 while it is non-empty".
  - Implemented: with state `current` and `problems` non-empty, the last line is `_warn(... is {state} -- nothing written (--check); run the same command without --check to refresh it)`; a refresh also exits 1 for the list (`_install_tooling.py:318-319`), so that advice does not fix it.
  - Affected: the operator reads "is current" beside a PROBLEM line.
  - Fix: when `problems` is non-empty say "has a problem (see above)" and drop the refresh advice.
- [suggestion] `scripts/_install_tooling.py:300-301` and `new-wiki.py:840-858`: `--phase docs --dry-run` is silent about a broken list and exits 0.
  - Intent: plan.md:44-45, "reported loudly: `toolset_status` gains a `problems` list naming it (printed by `--check`, `--mode status` and the summary"; the plan names a real refresh for `failed`, not a dry run, so this is a judgement.
  - Implemented: `seed_toolset` returns at `if dry_run: return status` (line 301) before problems reach `failed` (lines 318-319); the non-check path of `phase_docs` prints no PROBLEM line.
  - Affected: a dry run shows nothing wrong with the package.
  - Fix: print `status["problems"]` in the non-check path of `phase_docs`, dry run included.
- [suggestion] `scripts/new-wiki.py:794-796`: `_overwrite_local` does not catch I/O errors (agrees with Standards R10).
  - Intent: plan.md:151-153 names no I/O failure for step 4; the invariant at plan.md:109-110 covers a refresh only, so this is a plan gap the implementer reported.
  - Implemented: `shutil.copyfile(dst, bak)` and `shutil.copyfile(seeded[name], dst)` are unguarded; an OSError is a traceback and can leave a partial `.bak` or a truncated edited file.
  - Affected: the next run refuses on the existing `.bak`.
  - Fix: catch OSError, print `FAILED <path>: <reason>`, exit 1; write the gold to a temp file and replace.
- [suggestion] `scripts/_install_tooling.py:200-203`: a deeply nested `shipped-versions.json` raises out of `toolset_status` instead of being reported as a problem.
  - Intent: CHANGELOG.md:16 and INSTALL-INVENTORY.md:76 both say "deep nesting ... reads as a broken list (reported in `problems`, nothing overwritten)"; plan.md:43-44 "reported loudly".
  - Implemented: `_shipped_versions` catches only `OSError` and `ValueError`; `json.loads` on deep nesting raises `RecursionError`, not a `ValueError` (reasoned from Python's json behaviour, not run). The doubt log (cycle 1, claim 3) called this "noise" and the docs then asserted the opposite.
  - Affected: a refresh or `--check` crashes instead of naming the list; hand-made input only.
  - Fix: catch `RecursionError` with `ValueError`, or drop the deep-nesting claim from both docs.
- [suggestion] `seed/best-practices-local/README.md:23-25`: the new section says the install creates four files "here", but this README is also copied into every project wiki.
  - Intent: requirements.md Exclusions, no copy of these files in a project wiki's own `local/`.
  - Implemented: "The install also creates four files here when they are missing" under a heading "(the global toolset only)"; `new-wiki.py:1000` copies the README into new wikis.
  - Affected: project-wiki readers are told files will appear there; the heading partly mitigates.
  - Fix: word it "In the global toolset's copy of this folder, the install also creates ...".
- [suggestion] stale lines the plan's step 6 did not list: `INSTALL-INVENTORY.md:74` ("lists what a refresh would add, replace or remove") and `:191` ("with the files to add, replace and remove") omit `seed`, `kept`, `problems`; `wiki-seed/install.md:145` ("Close or move the file it names") is wrong when the failed file is the package's `shipped-versions.json`. Fix: add them to those sentences; for install.md:145 add "or a broken `shipped-versions.json` in your bootstrap clone (the FAILED line names it)".
- [nit] `scripts/_install_tooling.py:1286`: `not_checked` counts only `toolset_files(pkg)`, not the seeded gold as plan.md:38-39 says; practically a no-op because `toolset_files` always includes the README and framework docs, so it is never zero for a real package.
- [nit] `scripts/new-wiki.py:790`: the `--dry-run` line says "would save ... as <file>.bak" even when no local copy exists; the real run was fixed for that case, the dry run was not.
- [nit] `scripts/_wiki_config.py:524` (outside the diff): the comment "only its README.md is the install's, every other file is the user's" is false for the four seeded files. Fix: update the comment.

Unverified:
- The notebook decision page `global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md` (plan step 6): outside the repo, not read by the lens or by me.
- The fingerprints in `shipped-versions.json` equal the current gold files: not recomputed; `tests/scripts/test_seeded_gold_files.py` checks it when run, and no test was run in this review.
- Whether `--mode status` should report a broken list: `global_tooling_status`'s state ignores `problems` (`_install_tooling.py:1288-1300`); plan.md is silent and requirements.md:21 ("`--mode status` still says `current` for a toolset with nothing to add, replace or remove") supports `current`. A decision for Mark, not counted as a finding.
- `--overwrite-local` writes into a toolset that is not registered without registering it: the plan is silent.
- The role-to-line pairing of the "Both themes" colour values against v1's template.html was not checked one by one.

Checks made:
- A Grep of INSTALL-INVENTORY.md for "never added, changed or removed" returns line 140, so the stale row exists.
- A Grep of wiki-seed/commands.md for `overwrite-local|--phase docs` returns nothing.
- The implementer's known gap (5), `not_checked`: confirmed a no-op by the lens, as above (a nit).
- Known gaps (1), (2), (3), (4), (6) are each judged above: (1), (2), (4), (6) are findings; (3) is a question for a person.

| Plan step or requirement | Verdict | Search |
|---|---|---|
| Step 1: four files seeded, status current, dry run lists seed, OSError isolated | found in code | `_install_tooling.py:289-321`; tests not run |
| Step 2: kept, problems, broken list | found | `:200-260`, `:318-319`; dry-run gap is a finding |
| Step 3: untouched copy follows newer gold | found | `:247-250`, `:255-258` |
| Step 4: `--overwrite-local` and its refusals | found | `new-wiki.py:775-797`, `:1529-1531`; I/O failure is a finding |
| Step 5: gold files | clear | Grep of review-page.html for `rgb(`, `hsl(`, hex, `transparent`, `currentColor` finds only `transparent`; 18 roles used, all in colours.md; `layout: review-page.html` in both templates; the list holds exactly the four names |
| Step 6: docs | found | commands.md and INSTALL-INVENTORY.md:140 are findings; the rest of the named lines are done |
| Requirements Exclusions | clear | no skill, framework-docs or Phase B change in the diff; `new-wiki.py:1000` unchanged |
| Decisions 1 (B) and 2 (kept wording) | found | `_install_tooling.py:200-260`, `format_tooling_status` `:1343-1345` |
| Invariants (README replaced; user file untouched; dry run writes nothing; OSError isolated) | found | `toolset_files` `:173`; `seed_toolset` `:300-317` |
| Doubt log items 1-6 | found | each confirmed against the code as above |
| Stale-claim Grep across wiki-seed, skills, seed, framework-docs, README.md | found | INSTALL-INVENTORY.md:140 (finding), `_wiki_config.py:524` (nit); `user-guide.md:205`, README.md:215-216, new-wiki skill pages clear |

Read depth (Spec lens): plan, requirements, doubt log, both new test files, INSTALL-INVENTORY.md, user-guide.md, install.md, _FRAMEWORK_MANAGED.md, global-toolset-README.md, best-practices-local/README.md and the four gold files in full; `_install_tooling.py` and `new-wiki.py` in part (every changed hunk plus the lines named); CHANGELOG.md the new entry only (the rest is dated history, Grep-checked); commands.md Grep only.

Well built: the seeded-file rule is one classification in `toolset_status`, the broken-list path keeps every differing copy and names the list, and the layout is v1's template with each colour swapped for a placeholder.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_install_tooling.py` | MEDIUM (state, install logic; writes only inside the user's toolset) | 1 | in part (changed hunks plus context) | in part (changed hunks plus context) | — |
| `scripts/new-wiki.py` | MEDIUM (new CLI flag `--overwrite-local`, state) | 1 | in part (changed hunks plus context) | in part (changed hunks plus context) | — |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (data the refresh decides on) | 1 | in full | in full | — |
| `seed/best-practices-local/colours.md`, `review-page.html`, `ingest-review.md`, `overnight-review.md` | LOW (shipped templates) | 1 | in full | in full | — |
| `seed/best-practices-local/README.md`, `seed/global-toolset-README.md`, `seed/how-to/_FRAMEWORK_MANAGED.md` | LOW (docs) | 1 | in full | in full | — |
| `CHANGELOG.md`, `INSTALL-INVENTORY.md`, `wiki-seed/install.md`, `wiki-seed/user-guide.md` | LOW (docs) | 1 | in full | in full (CHANGELOG: new entry) | — |
| `tests/scripts/test_global_toolset.py` | LOW (tests) | 1 | pasted diff only | pasted diff (not read in the file) | — |
| `tests/scripts/test_seeded_local_files.py`, `test_seeded_gold_files.py` | LOW (tests) | 1 | in full | in full | — |

No high-risk file; the change-risk lens was not run. The triage found no auth, crypto, payment, external call, data migration or removed validation; no file was HIGH. `_install_tooling.py` and `new-wiki.py` are not read "in full" by either lens as whole files; each lens read every changed hunk of both plus the surrounding functions named in the briefs, which is every changed line.

needs-a-human: none from the change-risk lens (it did not run). No finding touches auth, sessions, tokens or a production-data migration. A spec exists, so no no-spec line.

Report file: C:\github.com\llm-wiki-bootstrap\.do-code-change\280-review-page-templates\review-report-round-1.md

Assumptions: the lenses ran in the default tier below this agent's; the unreadable-from-here notebook decision page and all test runs are outside this review.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
