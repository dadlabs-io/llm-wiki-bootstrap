## Plan review: Phase B of new-wiki adds the new wiki folder to the search index (second review, of the plan revised for decision 4)

Plan review: FINDINGS

The first review, of the plan before that revision, is this file at commit "plan review": seven plan errors, all applied.

### Findings
1. **Nothing pins the existing `next_steps` lines and summary fields** (ponytail + regular)
   - **Plan section:** Invariants, first bullet; step 3's last Invariant
   - **Code:** `scripts/new-wiki.py:1417-1463`; `tests/scripts/test_local_folder.py:150-159`
   - **Case:** the edit rewords or drops the "Search:" line; the failed and the successful run are both made by the new code, so they still match, and no other test reads `next_steps`.
   - **Fix class:** plan error — step 3's success check compares the summary's field names, the `next_steps` lines, and the registry entry and config keys and values (date stamps left out) with values typed out from today's code.
2. **No reason text is defined for a qmd that cannot be started** (regular; contract gap)
   - **Plan section:** Implementation Decisions, the catch-all; step 3, Failures
   - **Code:** `scripts/_wiki_config.py:489-491`
   - **Case:** `WIKI_QMD_BIN` names a missing file, as in the paid failed-add case; the bare exception text does not tell the user which program is missing.
   - **Fix class:** plan error — for an `OSError` or a timeout the reason names the program it tried to run and what happened; the missing-file check looks for the name.
3. **Parts kept only for choices already turned down** (ponytail)
   - **Plan section:** Implementation Decisions, first and last bullets
   - **Code:** `scripts/new-wiki.py:1404-1405`
   - **Case:** decisions 1 and 2 are confirmed, so `fix` never holds more than one command, while `git_hooks` beside it carries its `fix` as text.
   - **Fix class:** plan error — the "to flip it" bullet goes, and `fix` is one string, or none.
4. **The shared `fake_qmd_env` need not change** (ponytail)
   - **Plan section:** step 1, the `fake_qmd_env` bullet
   - **Code:** `tests/scripts/_fake_qmd.py:27-30`; `tests/scripts/test_standalone.py:84-87`, `:371-393`
   - **Case:** the clash exists only if the variable is set above that file's lint check; eight other test files use the helper.
   - **Fix class:** plan error — in `test_standalone.py` the line goes just above `rendered_claude_md`; the bullet goes.
5. **Clearing the suite's index leaves SQLite's side files** (raised as unverified by both)
   - **Plan section:** step 1, the reset and teardown; step 4, the clean-up by name
   - **Code:** `C:/Users/mark/.cache/qmd/skilltest-sonnet-20261012-164034.sqlite-wal` and `-shm`, left with no `.sqlite`
   - **Case:** the index name is reused by every run, so a leftover sits beside the next run's fresh index. No wrong result was shown; the stray files are real.
   - **Fix class:** plan error — clear `<index>.sqlite`, `-wal` and `-shm`, and the `.yml`.

### Disputed
none

### What holds up
Both reviewers confirmed the order (guards, red run, code, wording), that only the three listed tests reach the new call, the frozen-test claim, and why `--red-green` cannot be used here.

### Not checked
- The four `wiki:` pages under `## Docs`.
- Whether the failed-add session runs the printed command itself and succeeds: the after-run shows it.
- Mac and Linux: a first add there exits 0 under the name `wiki`, which the search helper does not match. Already in the requirements; nobody has reported it.
- The cost estimate and `eval-case-writer`'s own instructions.
