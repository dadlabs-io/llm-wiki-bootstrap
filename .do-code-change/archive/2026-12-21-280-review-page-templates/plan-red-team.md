## Red-team: #280, seed four user-owned review-page files into the toolset's local/ with a hash record

Reviewer: one fresh `red-team-reviewer` (Sonnet), in the foreground (it came back as a launch notice and was waited
for). The brief carried the requirements quoted and the plan's path to read in full, not the plan quoted.
`readonly-guard.py check --step red-team`: PASS.

### Kill-assumptions (ranked)
- **Claim:** "`new-wiki.py --phase docs --overwrite-local <name>` takes the gold over an edited copy"
  **Fails if:** the flag rides on `phase_docs`, which calls `seed_toolset` (`scripts/new-wiki.py:808`) and so also adds,
  replaces and removes every other toolset file at HEAD. One template taken then installs held docs too (memory
  "refresh installs all of HEAD", 2026-10-13).
  **Evidence to get now:** `scripts/new-wiki.py:775-823`
  **Kill criterion:** any file other than the named one changes on an `--overwrite-local` run
  **Cheapest test:** step 4's subprocess test asserts that only `<name>` and `<name>.bak` change
  **Fix class:** plan error. `--overwrite-local` acts on the named file alone and returns before `seed_toolset`. It is
  refused with `--check`, and refused outside `--phase docs`. Applied.
- **Claim:** "The install summary and `--mode status` show `newer template available: <file>; yours kept`"
  **Fails if:** `format_tooling_status` prints the toolset only when its state is not `current`
  (`scripts/_install_tooling.py:1278`), and `print_summary` prints only add/replace/remove counts (`:1393-1394`). A
  kept-only toolset then prints nothing, and Decision 3's channel (the session asks after the installer reports) does
  not exist.
  **Evidence to get now:** `_install_tooling.py:1270-1295`, `:1361-1414`
  **Kill criterion:** a kept file produces no line in either output
  **Cheapest test:** step 3 runs both printers on a kept-only toolset and greps the line
  **Fix class:** plan error. Both printers are named in the plan: `kept` prints whatever the state, and `print_summary`
  prints `seed` and `kept`. Applied.
- **Claim:** "`kept` (edited and the gold differs: a notice)"
  **Fails if:** every edited file differs from the gold, so read literally `kept` lists every edited file on every
  refresh, even when our gold never changed (step 2 says it is empty then).
  **Evidence to get now:** `plan.md` Implementation Decisions vs step 2
  **Kill criterion:** an edited file with an unchanged gold shows a "newer template" line
  **Cheapest test:** step 2's assertion that `kept` is empty
  **Fix class:** plan error. `kept` = the file differs from its recorded hash AND the gold differs from that recorded
  hash (the gold moved on since we wrote it). Applied. Left open: a present file with no record that differs from the
  gold. The install cannot tell whether our gold is newer, so that case is a **choice** (below).
- **Claim:** "The hash record is `wiki-toolset-seeded.json` beside the machine config … tests never touch the real record"
  **Fails if:** `test_refresh_prunes.py:112-120` and `test_not_checked.py:184` call `toolset_status(pkg, root)` with no
  `$WIKI_GLOBAL_CONFIG`, so they read the machine's record. And `seed_toolset(config_path=…)` takes the toolset from one
  config while the record comes from `global_config_path()`. The record is keyed by the path inside the toolset only, so
  two toolsets would share entries.
  **Evidence to get now:** `_install_tooling.py:240`, `_wiki_config.py:457-460`
  **Kill criterion:** a test's result depends on the developer's own record
  **Cheapest test:** run the touched tests with a planted record at the real path pointing at wrong hashes
  **Fix class:** plan error. The record sits beside the config `toolset_location(config_path)` used, and is keyed by the
  file's absolute path. `toolset_status` reads it through an optional `record` argument (default: beside the global
  config), and the tests pass a temporary one. An empty package's seeded list is filtered with `is_file()` (as `:186`
  does), and `global_tooling_status`'s `not_checked` counts the seeded gold too (`:1224`). Applied.
- **Claim:** "No hex, `rgb(`, `hsl(` or named colour is left. Every placeholder names a role in `colours.md`."
  **Fails if:** v1 has `background:transparent` (`template.html:35`), which is not a role. It also has alpha forms
  (`rgb(26 31 54/.14)` and four more on line 7), `%SEARCH%` (line 5), and `0%`/`1%` in its CSS (lines 25, 38, 56),
  which a broad `%…%` test pairs wrongly.
  **Evidence to get now:** `template.html:5,7,25,35,38,56`
  **Kill criterion:** the test fails on the correct template, or passes a leftover colour
  **Cheapest test:** run the test on v1 as it is (must fail on the colours) and on the gold (must pass)
  **Fix class:** plan error. `transparent` and `currentColor` are allowed. Each alpha form is its own role, with v1's
  value. The placeholder check matches `%C:[a-z0-9-]+%` only. The `.md` frontmatter test is
  `_entry_checks.check_frontmatter_loadable` (the toolset's `local/` is outside lint and search). Applied.

Also applied (plan errors, smaller): step 6 adds the toolset decision page
`global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md` ("every shipped file is replaced") to the pages it
revises (memory "decision pages reflect the code").

### What holds up
- A separate seeded list keeps `replace` and `stale` for every other file (`_install_tooling.py:186-205`). The tests that
  count `add` and `state` hold (`test_global_toolset.py:508,729,738`).
- `local/README.md` stays in `toolset_files()`, so #243's "replaced when it differs, counts toward stale" is kept.
- The CRLF normalising matches `toolset_status:192`, and `_guarded` is the established OSError path (`:223-231`).
- A refresh that fails on one seeded file leaves status `stale`. That is right: the file was not written.
- #243 Decision 7 is narrowed by Mark's later decision, and CLAUDE.md forbids none of it.

### Could not assess
- no standing rule found: "`kept` never makes the state stale" (CLAUDE.md's SOP "must say installed and current" does
  not bear against it).
- no standing rule found: "a present file with no record that differs from the gold is kept, never overwritten".
- no standing rule found: where machine records such as the hash record live.
- The v1 template's script (lines 62+) was grepped for colours, not read.
- Whether `test_install_manifest.py` and its neighbours call the toolset functions in a way the record read affects:
  the build's full test run settles it.
- Whether `.bak` files in the toolset's `local/` reach lint or search. The toolset is outside both
  (`10-install-and-setup.md`, per #243).
- The skill-test sandbox (`run_skill_test.py:151`) will not hold the four files. It matters only to #290's cases and
  is noted there.

### Choice for the requester
- **A present seeded file with no record that differs from our gold** (a cloned notebook on a new machine, a lost
  record, or the user's own file that happens to share a name). It is kept either way. Should it also get the
  "newer template available" line?
  - **A, recommended:** no line; it is quietly protected. Rare, and the install cannot tell whether ours is newer.
  - **B:** the line on every refresh until the user overwrites it. Noisy, and for a same-named file of the user's own,
    wrong.

VERDICT: KILL-ASSUMPTIONS FOUND
