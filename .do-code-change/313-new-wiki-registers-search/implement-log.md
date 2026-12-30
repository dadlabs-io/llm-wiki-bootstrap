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
