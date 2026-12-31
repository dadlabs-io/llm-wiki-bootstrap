# Implement log: #313

## Step 1

- Real search index config before any change: sha256 of `C:/Users/mark/.config/qmd/index.yml` =
  `53a00cc29879573dc0350e2f04e1b3c1e04751700e784d20170ba2ed86670233`
- Project freeze record before any edit: `check-freeze: exit 0` (951 entries).
- Done: the new-wiki suite names its own index `skilltest-new-wiki-<model>` and removes its four files in the
  reset before each case and in `teardown()`; `logging_qmd` moved to `tests/scripts/_fake_qmd.py`; the three Phase B
  tests set `WIKI_QMD_BIN` to it.
- Green: `test_new_wiki_search_index.py` 5/5, `test_promote_backlinks.py` 14/14, `test_local_folder.py` 23/23,
  `test_standalone.py` 40/40, `test_tooling_state_seam.py` 23/23; project freeze record PASS, 951 entries, nothing
  re-frozen. Five tests frozen in this change's `test-freeze.json`.
- Real `index.yml` hash after step 1: `53a00cc29879573dc0350e2f04e1b3c1e04751700e784d20170ba2ed86670233` (unchanged).
- Not run: `gating-python-changes` and the scaffolding `--check`. This project declares no ruff, pyright or pytest
  tables, and the gate's `uv sync --locked` would change the environment. No mutation pass (`"mutation": "on-demand"`,
  Mark 2026-11-20), and no pre-commit file, `CONSTRAINTS.md` or `step_gates`.
- For step 3: `logging_qmd` writes its output to stdout only, and the plan wants the stand-in's messages on stderr,
  so it needs a keyword option for that. Nothing in step 1 proves the three `WIKI_QMD_BIN` lines take effect (no
  code calls qmd there yet): confirm from a stand-in's log. Step 1's frozen tests hash the new test file's helpers
  (`check`, `results`, `ROOT`, `SUITE`, `PRELUDE`, `_drive`), so step 3 adds its own rather than editing those.

## Step 2 — the before-run (orchestrating session, 2026-12-30)
Command: `uv run python tests/skills/run_skill_test.py new-wiki`, exit 1. Run `20261230-165329`: 13 cases x 2 models, one session each, $21.27, 32 min of sessions (the plan's estimate was $6-10).
- `index-add-in-project`: FAIL on both models, on its one new check (no collection in the suite's index); every other check passed. The right red.
- `index-add-fails-user-told`: FAIL on both models, on its three new checks (no command, not said, no reason); every other check passed. The right red.
- The eleven older cases: sonnet 11/11; opus 10/11. `go-vault-stubs` failed on "no permission denials": the session piped a framework doc through `head`, and that call was refused. The product code is unchanged at this point, so it is not this change's doing.
- The real `~/.config/qmd/index.yml` has the same hash as before the run (`53a00cc2…`).
Mark was told "I'll ask before going over $20" for both runs together. This run alone passed that, so nothing more is run until Mark answers.

## Step 3, and step 4's `SKILL.md` wording (developer)
- Done: `_register_in_search` in `scripts/new-wiki.py`, called after the config write (B8.5); `search_index` in the
  summary; `fix` as the last `next_steps` line. `logging_qmd` gained `to_stderr`. `SKILL.md`: the B8.5 line, the
  summary field, the read-back paragraph, written without opening `cases.json` or `check.py`.
- Dry run: `search_index` is `{"registered": false, "reason": "dry run", "fix": null}`, as `git_hooks` says "dry run".
- Reds: nine of the ten new tests seen red before their code and frozen;
  `test_successful_run_output_matches_the_values_from_before_the_add` frozen green (`search_index` came with the
  dry-run slice), bite shown against the fixed-point script, where only its `search_index` check fails.
- Three red witnesses in `test-freeze.json` end in a `UnicodeEncodeError` from the test file's own `print` (cp1252).
  `test_qmd_exit_with_another_message_...` and `test_already_exists_for_another_folder_...` show the right `FAIL`
  line first. `test_failed_run_keeps_the_other_summary_fields` shows only a `PASS` before the crash, so its recorded
  exit 1 does not prove the red; a rerun before the green code showed its `next_steps` check failing. That rerun
  followed an unplanned edit: `sys.stdout.reconfigure` in the test file's main block.
- Green: `test_new_wiki_search_index.py` 60/60, `test_local_folder.py` 23/23, `test_standalone.py` 40/40,
  `test_tooling_state_seam.py` 23/23, `test_promote_backlinks.py` 14/14, `test_git_hooks_optin.py` 17/17; both
  `check-freeze.py` records exit 0.
- The stand-in logs show `collection add` calls from `test_local_folder.py`, `test_standalone.py` and
  `test_tooling_state_seam.py`, so their module-level `WIKI_QMD_BIN` lines take effect.
  `test_no_qmd_on_path_gives_the_install_command_as_reason` uses no stand-in: it takes qmd off PATH and does not
  start Phase B while one is still found.
- Open: the name review's two over-claims (`name-review.md`), not changed because that needs a re-freeze.
- Real `index.yml` hash after step 3: `53a00cc29879573dc0350e2f04e1b3c1e04751700e784d20170ba2ed86670233` (unchanged).
- No mutation pass (the brief). `.claude/do-code-change.json`, `mutation_decision.scope`, asks for a hand mutation
  pass on changed lines under `scripts/`: for the orchestrator to decide.

## Hand mutation pass (orchestrating session, 2026-12-30)
Rule: `.claude/do-code-change.json`, `mutation_decision.scope`. Script: `hand-mutation.py.txt` here; bugs planted in scratch copies of HEAD, never in the repo. Unmutated copy green; 31 of 33 killed, the canary included.
Survivors, both `scripts/new-wiki.py` lines 948-949: the 120 s limit removed, and `TimeoutExpired` not caught. Only a test that waits out the limit, or a new knob to shorten it, would kill them. Nobody has seen `qmd collection add` hang; not tested, on purpose.
The orchestrating session also ran `test_global_toolset.py` (91/91) and `test_seeded_local_files.py` (exit 0), which the builder had not.

## Pre-review clean-up (orchestrating session, 2026-12-30)
The first Pre-review run was red on ruff (18 findings, all in lines older than this change) and floor-guard (the `noqa: E402` on four import lines this change wrote or edited). Cleaned rather than excepted, as Mark chose on 2026-12-27 (change 298): unused imports and empty f-strings removed, `l` renamed `ln` (syntax trees equal but for the name), the four markers gone by moving the imports. 14 older frozen tests of `test_standalone.py` re-frozen with that reason: they share the renamed helpers, no assertion changed. Second run: every check green.

## Step 4 — the after-run and the re-run (orchestrating session, 2026-12-30)
- After-run `20261230-174509`, 13 cases x 2 models, $19.56: Sonnet 12/13, Opus 11/13. `index-add-fails-user-told` PASS on both. `index-add-in-project` FAIL on both, a test fault (checkpoints.md, "After-run" and "Test case fix"). `go-vault-stubs` FAIL on Opus, a refused `cat`; the before-run failed it on a refused `head`.
- Re-run on Mark's yes: `uv run python tests/skills/run_skill_test.py new-wiki --cases index-add-in-project`, exit 0. `20261230-192418`, $2.49, PASS on both models. The three runs together: $43.32.
- What the logs show. Both sessions' Phase B returned `search_index` `registered: true`, `reason: added`. Opus: that add made the entry the check read. Sonnet: it set `INDEX_PATH` and `QMD_CONFIG_DIR` to a folder of its own for Phase B, then ran `qmd collection add` by hand on the suite's index and deleted that folder, so the check read the by-hand entry. The Sonnet pass is therefore not proof by itself; its Phase B summary is.
- Weakness left in the case: it passes when a session adds the wiki by hand. Not changed: a change goes to `eval-case-writer` and needs another paid run.
- Baselines: both new cases merged by hand into both files (13 -> 15 cases), each from its passing run; no older entry changed.
- Real `index.yml` hash after the re-run: `53a00cc29879573dc0350e2f04e1b3c1e04751700e784d20170ba2ed86670233` (unchanged). No `skilltest-new-wiki` file under `~/.config/qmd` or `~/.cache/qmd`.
