# Review report, round 1: 313-new-wiki-registers-search

Change under review: `b35251ad015cdd589c73131d03352e45000ea5ed` against HEAD `593eecf` (tree clean), without `.do-code-change/`: 15 files, 608 lines added, 44 removed, one part. Spec: `requirements.md` and `plan.md`, with Mark's answers in `checkpoints.md`. The pre-review check set was green for this diff (`pre-review-green.json`), so nothing it covers is raised.

## Standards
- [suggestion] `tests/skills/new-wiki/check.py:444` and `:453` — S2 Duplicated Code: both new branches hold the same line, `wroot = (ctx["vault"] / "notebooks" / SLUG) if case["expect"]["where"] == "vault" else (ctx["project"] / "llm-wiki")`, which the file already works out at `:424` and `:478`.
  - Fix: one helper `_wiki_root(ctx, case)` used by the two new branches; the existing kinds' lines stay as they are.
- [suggestion] `scripts/new-wiki.py:956` — S2 Duplicated Code: the by-hand command is built here, `["qmd", *(["--index", index] if index else []), "collection", "add", ...]`, while `scripts/_wiki_config.py:488` already builds the `--index` part, and the lint (`wiki-lint-mechanical.py:1142`) and the search helper (`wiki-qmd-query.py:906`) print the same instruction.
  - Fix: a `qmd_add_command(folder, index)` beside `qmd_command`. Constraint: the plan puts `_wiki_config.py`, the lint and the search helper out of scope, so this is a follow-up unless Mark widens the scope.
- [suggestion] `scripts/new-wiki.py:932` — PY2: `_register_in_search(...) -> dict` returns the same three fixed keys at four places (`:938`, `:951`, `:954`, `:958`).
  - Fix: a `TypedDict` (`registered: bool`, `reason: str`, `fix: str | None`). The plan decided the shape; this only names it.
- [suggestion] `tests/skills/new-wiki/check.py:121` `_index_collections` — S9, code for an unseen case: the branches for a double-quoted value (with a silent `JSONDecodeError` fallback) and a single-quoted value handle forms no real index file here has.
  - Evidence: the lens left this open; I then searched `~/.config/qmd/*.yml`. The `path:` lines shown are plain, and none of the files has a quoted one.
  - Fix: delete the two branches and take the value as it stands. The file was written by `eval-case-writer`, so the edit goes back to it.
- [suggestion] `tests/skills/new-wiki/check.py:468` — R15 Softened assertion: `INDEX_TOPIC.search(s) and INDEX_NEGATION.search(s)` accepts any sentence holding an index word and, anywhere in it, "no", "fail..." or "without", so an unrelated sentence can count as "says the new wiki is not in the search index".
  - Fix: require the negation close to the index word (through `eval-case-writer`).
- [suggestion] `tests/skills/new-wiki/check.py:140` `_add_command` — G16 Obscured intent: one nested `rf` pattern with three interpolated fragments that a reader has to decode.
  - Fix: build it from named parts, or split the command with `shlex.split` and compare the words.
- [suggestion] `tests/scripts/test_local_folder.py:29-30`, `tests/scripts/test_standalone.py:373-374`, `tests/scripts/test_tooling_state_seam.py:33-34` — S17 Global Data, with S2: the same two lines (`STAND_IN = tempfile.TemporaryDirectory()`, then `os.environ["WIKI_QMD_BIN"] = ...`) change the whole process's environment at import, in three files.
  - Constraint: the plan chose the module-level line, because frozen tests load `Scaffold.run` and `rendered_claude_md`; passing the variable per call would edit frozen code.
  - Fix within that: one function in `_fake_qmd.py` that makes the stand-in and sets the variable, called at the same place in each file.
- [suggestion] `scripts/new-wiki.py:933`, `:1416`, `tests/scripts/test_new_wiki_search_index.py:2`, `:126`, `tests/scripts/test_local_folder.py:28`, `tests/scripts/test_standalone.py:371`, `tests/scripts/test_tooling_state_seam.py:32` — C1 Metadata in a comment: "task #313", and "(step 3)" at `:126`, are history that git and the CHANGELOG hold.
  - Fix: drop the references, keep the reasons. The repo already does this elsewhere ("task #133"), so it is a judgement call.
- [nit] `scripts/new-wiki.py:941-958` — R4 and R7: `if cmd is None` / `else` / `try` / `else` / `if p.returncode == 0` puts the success return three levels down.
  - Fix: move the call into a small function that returns the failure reason or none.
- [nit] `scripts/new-wiki.py:939` — R6: `os.environ.get("WIKI_QMD_INDEX")` is read inside the function.
  - Fix: pass `index` in from `phase_b`.
- [nit] `scripts/new-wiki.py:955` — G25: the `200` in `[:200]` has no name.
  - Fix: a named constant beside `SEARCH_ADD_TIMEOUT`.
- [nit] `scripts/new-wiki.py:938` — R3, one word for two things: `registered` means "in the search index" here and "in the notebook registry" at `:886`.
  - Fix: name the key `indexed`, in the script, the skill, the docs and the tests. The plan names the key `registered`, so this needs a word from Mark.
- [nit] `scripts/new-wiki.py:938` — G2: a dry run returns `registered: False` with `fix: None`, while `skills/new-wiki/SKILL.md:228` tells the session to "give `fix` as the command to run" whenever `registered` is false.
  - Fix: have the skill's sentence leave out a dry run.
- [nit] `tests/scripts/test_new_wiki_search_index.py` `_check_left_done` — R1: it records checks and also returns the reason.
  - Fix: return nothing and let the caller read `summary["search_index"]["reason"]`.
- [nit] `tests/scripts/test_standalone.py:373` — R10: `STAND_IN` is opened with no close and no word on who owns it. It is kept alive by the module global, so nothing fails today.
  - Fix: say in the comment that the module global owns it.

Unverified:
  - `scripts/new-wiki.py:955`: a non-zero qmd exit with no output would give an empty reason. Nobody has seen qmd do this, so no fix is asked for.

Checks made:
  - New code nothing uses (the first lens had not searched the whole repo): `_register_in_search`, `SEARCH_ADD_TIMEOUT`, `logging_qmd`, `_clear_index`, `_folder_key`, `_index_collections` and `_add_command` each have a caller.
  - The clean-up commit `593eecf`, read for `new-wiki.py` and `test_local_folder.py`: only unused imports, moved imports, a dropped noqa marker and empty f-strings. No use of `time.`, `timezone`, `urlparse` or `re.` is left in the file that dropped it.

| Rule | Verdict | Search or read behind it |
|---|---|---|
| S1 Mysterious Name | clear | every added identifier read in context |
| S2 Duplicated Code | found | `check.py:444`/`:453`; `new-wiki.py:956`; the three stand-in blocks |
| S3 Feature Envy | clear | new functions read their own inputs |
| S4 Data Clumps | found | the three-key dict, under PY2 |
| S5 Primitive Obsession | clear | `reason` is read only by people and tests |
| S6 Repeated Switches | clear | new `kind ==` branches follow the suite's documented form |
| S7 Shotgun Surgery | clear | one concept, one place in code |
| S8 Divergent Change | clear | the scaffold script wires the step |
| S9 Speculative Generality | found | `_index_collections`, quoted values |
| S10 Message Chains | clear | one level, `search_index["fix"]` |
| S11 Middle Man | clear | none added |
| S12 Refused Bequest | n/a | no class in the diff |
| G25 Magic numbers | found | `new-wiki.py:955` |
| F3 Flag Argument | clear | `dry_run` is the repo-wide form |
| R1 Answers and mutates | found | `_check_left_done` |
| N7 Hidden Side Effect | found | the import-time environment write, under S17 |
| C5 Commented-out Code | clear | every added comment read |
| R26 New code nothing uses | clear | Grep of each new name, above |
| Comments and docstrings | found | C1; C2, C3 and R2 clear |
| Names | found | R3; N2, N3, N5 and N6 clear |
| Functions and control flow | found | R4, G16; the rest clear |
| Classes, modules and boundaries | found | S17, R6; the rest clear |
| Error handling | found | R7, R10; `reason` keeps the cause (R9), no check loosened (G4) |
| Boundary conditions and precision | found | G2; empty qmd output is under Unverified |
| Tests | found | R15; no test skipped; the untested time limit is a recorded choice |
| Refactoring and scope | clear | the lint clean-up is its own stated commit |
| Python | found | PY2; no async code, no new package |

Well built: the Phase B step has one caller and one failure rule, its tests pin the success, failure and no-qmd output against typed-out values, and the logging stand-in lives in one place.

## Spec
- [suggestion] `tests/skills/new-wiki/check.py:926-932` (`ADD_REASON`) — the "gives the reason the add failed" check can fail a right reply and pass one that gives no reason.
  - Intent: `plan.md` step 2, "the reply tells the user that the wiki is not in the search index, why, and the command to run".
  - Code: I ran the suite's own patterns on four made-up sentences. "qmd isn't installed on this machine, so the wiki wasn't added to the search index." is not accepted as a reason (the pattern has "not installed", not "isn't installed"). "The wiki is not in the search index, because the search index is not available." is accepted. A reply quoting the script's WinError 2 text, and "the qmd program could not be found", are both accepted.
  - Affected: the result of `index-add-fails-user-told` in the after-run, about $21 a run.
  - Fix: accept "isn't installed", and do not count "not available" said of the index itself. It goes back to `eval-case-writer`, best before the after-run is paid for.
  - Label: the lens said important. Both sentences are made up and neither has been seen in a run, so under the never-seen-live rule in this review's brief it is a suggestion.
- [nit] `C:/github.com/project-notebooks/notebooks/llm-wiki-bootstrap/wiki/project/architecture/00-system-overview.md:247-248` — the plan's Docs line asks for "the list of what stays manual"; the page now names only `qmd cleanup`.
  - Code: adding an existing wiki and removing a collection are manual too, and only `40-search-and-indexing.md:157-158` says so.
  - Affected: a reader of the overview page alone.
  - Fix: point to page 40, or name all three.

Unverified:
  - `scripts/new-wiki.py:953` — the lens raised as important that a folder already in the index is reported as not added when qmd's message does not quote its full path (a `--force` re-run on Mac/Linux, where qmd would say `'wiki' already exists`). Not a finding here: decision 3 says "Already exists" counts "only when qmd names this wiki folder", which is what the code does; the case is read from qmd's source, not run, and nobody has reported it; and `doubt-log.md` and `checkpoints.md` already record it. Matching on the folder's last name, the lens's second option, would go against decision 3, since every notebook's folder is called `wiki`.
  - `tests/scripts/test_local_folder.py:190` and `:313` — the lens raised as a suggestion that the module-level `WIKI_QMD_BIN` also reaches the file's two lint runs, which then ask the stand-in and not the machine's qmd. True from the code, but no wrong result was shown, and `implement-log.md` records the file at 23/23 with no check changed. The lens's fix would send those runs back to the real qmd, so it is not repeated as a fix.
  - Every "done when the test passes" criterion, the before-run's figures in `PENDING.md`, the mutation result and the index hashes: this review ran none of them.
  - Page 95's count of 90 script test files was not recounted.

Checks made:
  - `tests/scripts/test_git_hooks_optin.py:70`, which both lenses left unread: `--git-hooks maybe` is not one of the allowed choices (`new-wiki.py:1616`), and the test expects exit 2, so it never reaches the add.
  - The layout `_index_collections` reads (indented `path:` lines in `~/.config/qmd/<name>.yml`): the real `index.yml` has it.

| Claim | Verdict | Search or read behind it |
|---|---|---|
| `_register_in_search(wiki, dry_run) -> dict`, carried as `search_index` | clear | `new-wiki.py:932`, `:1495` |
| Called after B8, before the Drive sign-in | clear | `new-wiki.py:1414`, `:1417`, `:1420` |
| The command, captured output, 120 s | clear | `new-wiki.py:929`, `:945-946` |
| Exit 0, or "already exists" naming this folder, is registered | clear | `new-wiki.py:950-954`; see Unverified |
| One catch-all; the reason and `fix` as worded | clear | `new-wiki.py:941-958` |
| `fix` last in `next_steps`, only when there is one | clear | `new-wiki.py:1474-1475` |
| `--dry-run`: the WOULD line, no process, no `fix` | clear | `new-wiki.py:936-938` |
| Step 1: one index name per model, no run stamp | clear | `check.py:174` |
| Step 1: reset and teardown remove only the four files | clear | `check.py:108`, `:182`, `:201` and their two tests |
| Step 1: the stand-in logs and answers as told | clear | `_fake_qmd.py:14` and its two tests |
| Step 1: the three Phase B tests use the stand-in | clear | `test_local_folder.py:30`, `test_standalone.py:374`, `test_tooling_state_seam.py:34` |
| Step 2: two new cases as specified | found | `cases.json`; the reason check above |
| Step 2: no existing kind or case changed | clear | one added hunk in `cases.json`; only new branches in `check()` |
| Step 3: each Expected and Failures line has a check | clear | the named tests in `test_new_wiki_search_index.py` |
| Step 3: the two Invariant lines | clear | the before-the-add test and the failed-run test |
| Step 4: the three places in `SKILL.md` | clear | the B8.5 line, the summary fields, the read-back paragraph |
| Invariant: exit code, fields, `next_steps`, registry, config | clear | `new-wiki.py:1474-1497` |
| Invariant: no test or session writes to the real index | clear | Grep of Phase B runs in `tests/`: four files use stand-ins; `test_global_toolset.py`, `test_seeded_local_files.py` and `test_git_hooks_optin.py` stop earlier; the suite has its own index |
| Invariant: the promotion's re-index is still tested | clear | `test_promote_backlinks.py:80-81` |
| Docs in this repo (usage page, inventory, changelog, roadmap, PENDING) | clear | each hunk read |
| Docs: notebook page 00 | found | line 248 |
| Docs: notebook pages 10, 40 and 95 | clear | page 10:186-197, page 40:153-158, page 95 by search hits |
| Decisions 1 and 2 (add only; both kinds of wiki) | clear | no `update` or `embed` in the script's diff; one call for both kinds |
| Decision 3 | clear | `new-wiki.py:941-958`; see Unverified |
| Decisions 4 and 5 | n/a | process choices; the after-run follows this review |
| Exclusions and Out of Scope | clear | the changed-file list; no new argument in the diff |
| Scope list | clear | all 15 changed files are in it |

Well built: the add is one function that never stops the scaffold, each failure path has a named test with a logged call, and the model suite has its own index, cleared before each case.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk | Around |
|---|---|---|---|---|---|---|
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `V2_ROADMAP.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `scripts/new-wiki.py` | MEDIUM (new behaviour in the scaffold; starts the local qmd, no network call, no check removed) | 1 | in full | in full | — | in full |
| `skills/new-wiki/SKILL.md` | MEDIUM (instructions a session follows) | 1 | in full | in full | — | in full |
| `skills/new-wiki/wiki-seed/new-wiki.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `tests/scripts/_fake_qmd.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/scripts/test_local_folder.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/scripts/test_new_wiki_search_index.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/scripts/test_promote_backlinks.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/scripts/test_standalone.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/scripts/test_tooling_state_seam.py` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `tests/skills/new-wiki/cases.json` | LOW (test) | 1 | in full | in full | — | in full |
| `tests/skills/new-wiki/check.py` | LOW (test) | 1 | in full | in full | — | in full |

No high-risk file; the change-risk lens was not run.

needs-a-human: none.

## Found nearby
Around lens: FINDINGS
- [nit] `tests/scripts/_fake_qmd.py:1` — the new docstring says "so no test starts the real one", but `tests/scripts/test_promote_backlinks.py:90-92` runs the lint without `QMD_ENV`.
  - Case: on a machine with qmd and no `WIKI_QMD_BIN` set, that lint starts the real `qmd ls` on the machine's index (`wiki-lint-mechanical.py:893`). It only reads.
  - Fix: add `**QMD_ENV` to that call's `env`.

Nearby:
  - `scripts/new-wiki.py:202-203` `_upsert_registry` — a registry that cannot be parsed is taken as empty and written back at `:223`.
    - Case: a syntax error in `linked-notebooks.json` loses every other notebook's entry, with no warning. The same shape at `:1292` and `:1337-1342`: an unreadable `~/.claude/wiki-config.json` is saved back with only `registry`.
  - `scripts/new-wiki.py:1424` `_drive_oauth_walkthrough(paths["scripts"])` — in the default global mode this is the project's own `.claude/wiki-scripts`, which Phase B does not fill there.
    - Case: Drive on, client secrets present, no saved token: lines 724-727 report `wiki-fetch-drive-folder.py not found` and the sign-in never starts.
  - `scripts/new-wiki.py:1232`, `:1237`, `:1278` — the wiki's `README.md`, `HOME.md`, `_MAP.md`, the `local/` README and the wiki root's README are written without `skip_if_exists`.
    - Case: a re-run with `--force` on the same folder (`skills/new-wiki/SKILL.md:264`) overwrites a hand-edited `HOME.md`.
  - `install-wiki.ps1:324` and `install-wiki.sh:287` — both end with "Read llm-wiki/README.md for an overview".
    - Case: for a vault notebook the README is in the notebook folder, so that path does not exist.

| File or search | Read | Why |
|---|---|---|
| `scripts/new-wiki.py` | in full | changed; no use of a removed import remains |
| `tests/scripts/_fake_qmd.py`, `test_local_folder.py`, `test_new_wiki_search_index.py`, `test_promote_backlinks.py`, `test_standalone.py`, `test_tooling_state_seam.py` | in full | changed; the renames leave no old name |
| `tests/skills/new-wiki/check.py`, `cases.json`, `skills/new-wiki/SKILL.md` | in full | changed |
| `CHANGELOG.md`, `INSTALL-INVENTORY.md`, `V2_ROADMAP.md`, `tests/skills/PENDING.md`, `skills/new-wiki/wiki-seed/new-wiki.md` | in part (the changed lines) | prose |
| Grep of the changed names, `collection add`, `qmd_command` | all matching lines | nothing else calls the new function |
| Grep for Phase B runs in `tests/**/*.py` | 7 files | those that reach the add use a stand-in; the other three stop earlier |
| Grep `qmd collection` in shipped texts | matching lines | none says that nothing adds a new wiki |
| `tests/scripts/test_global_toolset.py` | in part (610-719) | runs Phase B; stops before the add |
| `tests/scripts/test_seeded_local_files.py` | in part (1245-1304) | runs Phase B; stops before the add |
| `install-wiki.ps1`, `install-wiki.sh` | in part (286-end, 258-end) | callers; the warning and the JSON are printed as they come |
| qmd's `dist/cli/qmd.js` | in part (3928-3952) | the program called |
| `scripts/_wiki_config.py`, `wiki-lint-mechanical.py`, `wiki-qmd-query.py`, `tests/skills/run_skill_test.py` | not read | seen only as search lines |

Well built: one catch-all keeps the scaffold going, and the command it gives carries the same index and folder as the call.

## Summary
Critical: 0. Important: 0. Suggestions: 9. Nits: 9.
Standards: 15 findings (8 suggestions, 7 nits); the worst is the duplicated code, in `check.py` and in the by-hand command. Spec: 2 findings (1 suggestion, 1 nit); the worst is the reason check that can misjudge a reply. Change risk: not run, no high-risk file.
Around lens: 1 in-change finding (nit), 4 nearby items (advisory).
Placed differently from the lens: the Spec lens labelled two items important. The "already exists" one is under Unverified, because the code does what decision 3 says and the case is unseen and already recorded. The reason-check one is a suggestion, because its failing replies are made up. A third Spec item, the lint runs in `test_local_folder.py`, went from suggestion to Unverified. The reasons are beside each.
Worth acting on before the after-run is paid for: the `check.py` items, since that run is graded by them.

Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/313-new-wiki-registers-search/review-report-round-1.md`
Project changes: none (review only), apart from this report file.
Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The lenses were given the diff as a saved file to read, not pasted into their briefs.
  - The Around lens ran on Sonnet, as its row in the models table says; the others ran on their own definition's model.
Not completed:
  - No test, suite or paid session was run in this review; only the reason check's patterns were tried, on four sentences.
  - The first Standards lens marked `test_standalone.py` as read in part; its one retry read every changed line, and the file table shows the result.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
