# Plan: new-wiki adds a new notebook to the search index (task #313)

Classification: vertical slice: the tests' guards, the new session cases, one function with its call, then the wording. Size: small.

## Problem Statement
`/new-wiki` creates a notebook but never adds it to the search index, so `/wiki-search` finds nothing in it until someone runs `qmd collection add` by hand. Seen live 2026-12-28 on the assistant project.

## Solution
Once Phase B has written the config and the registry, it runs `qmd collection add` on the new wiki folder. If that cannot be done, the scaffold still finishes with exit 0, says why, and puts the command to run by hand in `next_steps`.

## Implementation Decisions
- One new function in the scaffold script: `_register_in_search(wiki, dry_run) -> dict`, giving `{"registered": bool, "reason": str, "fix": str | None}`. The JSON summary carries it as `search_index`, as `git_hooks` is carried.
- It is called right after B8 and before the Drive sign-in, which can wait on the user.
- The command is `[*qmd_command(os.environ.get("WIKI_QMD_INDEX")), "collection", "add", <resolved wiki folder>]`. Its output is captured (UTF-8, errors replaced), so the summary stays the only JSON on stdout. Time limit: 120 s, one constant.
- Exit 0 is registered. So is a non-zero exit whose output says "already exists" and names this wiki folder (requirements decision 3).
- Everything else is one catch-all: no qmd, another non-zero exit, an `OSError`, a timeout. It warns with the reason (for an exit, the first 200 characters of stderr, or of stdout when stderr is empty; for no qmd, the search helper's own words, which name the install command; for an `OSError` or a timeout, the program it tried to run and what happened) and gives one command in `fix`: `qmd collection add "<wiki folder>"`, with `--index <name>` when the call had it.
- `next_steps` gains `fix` as its last line, and only when there is one.
- `--dry-run` prints `WOULD run: qmd collection add <wiki folder>`, starts no process and gives no `fix`.

## Testing Decisions
- Seam: `new-wiki.py --phase B` run as a command under a temporary home, vault and target, with a stand-in qmd that logs its arguments; read from the exit code, the JSON summary, the files on disk and the log.
- The time limit has no test: nobody has seen the add hang, and a timeout ends in the same catch-all as the missing program, which is tested.
- Seam (step 1): the new-wiki suite's `setup()`, `prompt()` and `teardown()`, called in a subprocess with a temporary home and temp folder, because the file reads the home folder at import.
- The stand-in is a `.cmd` on Windows and a shell script elsewhere. It is `test_promote_backlinks.py`'s, moved into the shared helper with a settable output and exit code.
- Seam (steps 2 and 4): the new-wiki suite's paid sessions, on Sonnet and Opus. The new cases' red is the before-run and their green is the after-run. `--red-green` cannot show it: every session runs the live clone's `new-wiki.py`, the old copy's sessions included (PENDING.md, 2026-11-19), so an old copy tried after step 3 would already do the add.
- Each run covers the 11 existing cases not tagged `complex`, plus the two new ones: 26 sessions. `go-notes-only` and `existing-folder-asks-force` (`complex`) are left out.
- Expected cost: $6 to $10 a run, $12 to $20 for both, worked out from the sessions saved since 2026-10-14. The orchestrating session asks the requester before any run that would take the total past $20.
- Existing checks read for this change: none should turn red. Two to watch: "no permission denials", should a session try to run the by-hand command itself; and `go-inproject-auto`, whose scaffold the auto-mode classifier refused on both models on 2026-10-14. A refusal already in the before-run is not a regression.
- manual: step 2 — the before-run's report
- manual: step 3 — the hash of `~/.config/qmd/index.yml` is the same before step 1 and after step 3's test runs
- manual: step 4 — the after-run's report, the same hash again after it, each changed text read against step 3's tests, and the install status

## Out of Scope
- A re-index, existing notebooks, removing a collection, the global toolset, a new question or flag, installing qmd.
- `wiki-qmd-query.py`, `wiki-lint-mechanical.py`, `wiki-promote.py`, `_wiki_config.py`.
- The four other inline copies of the stand-in (`test_checker_hold.py`, `test_frontmatter_hold.py`, `test_repo_trim_wiring.py`, `test_unsure_hold.py`): three of those files hold frozen tests, and none runs Phase B.
- The two `complex` new-wiki cases, and making `--red-green` run the old copy's scripts.

## Scope
- scripts/new-wiki.py
- tests/scripts/_fake_qmd.py
- tests/scripts/test_new_wiki_search_index.py
- tests/scripts/test_promote_backlinks.py
- tests/scripts/test_local_folder.py
- tests/scripts/test_standalone.py
- tests/scripts/test_tooling_state_seam.py
- tests/skills/new-wiki/check.py
- tests/skills/new-wiki/cases.json
- tests/skills/new-wiki/baseline-sonnet.json
- tests/skills/new-wiki/baseline-opus.json
- skills/new-wiki/SKILL.md
- skills/new-wiki/wiki-seed/new-wiki.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- V2_ROADMAP.md
- tests/skills/PENDING.md

## Docs
- skills/new-wiki/wiki-seed/new-wiki.md: a new wiki is added to the search index; without qmd the scaffold still finishes and gives the command
- INSTALL-INVENTORY.md: the new-wiki skill's and script's rows, and qmd's row among the dependencies (what uses it)
- CHANGELOG.md: the change, the tests' guards, and the two new session cases
- V2_ROADMAP.md: the 2026-09-08 bullet on this idea is removed, both halves being done
- tests/skills/PENDING.md: a new-wiki row: the two new cases, both runs with their stamps, results and cost, why the before-run is the red half, what was not run; the suite now has its own index
- wiki:project/architecture/00-system-overview.md: the sentence that no code runs `qmd collection add`; the list of what stays manual
- wiki:project/architecture/40-search-and-indexing.md: both places that say the add is by hand or only printed
- wiki:project/architecture/10-install-and-setup.md: Phase B's list of steps and the summary's fields
- wiki:project/architecture/95-testing-the-skills.md: the number of script tests, the number of suites with their own index (two places), and what it says of the new-wiki suite

## Invariants
- Phase B's exit code, its existing summary fields, the order and text of the existing `next_steps` lines, and the registry and config content stay as they are: pinned by step 3's success check against typed-out values, and its failure check against the successful run.
- No test or model session writes to the real search index: pinned by step 1's check on the suite, the index hash after step 4's run, and the stand-in in every script test that runs Phase B past B8.
- The promotion's re-index is still seen by its test: pinned by `tests/scripts/test_promote_backlinks.py`.

## Decisions needed
none

## Steps
1. No test can reach the real index, before any code could — done when `uv run python tests/scripts/test_new_wiki_search_index.py` passes with the checks below; `test_promote_backlinks.py`, `test_local_folder.py`, `test_standalone.py` and `test_tooling_state_seam.py` pass with no check changed; and `check-freeze.py` on the project's freeze record exits 0 with nothing re-frozen.
   - Expected: the new-wiki suite's `setup()` puts `WIKI_QMD_INDEX` in the session's environment, named `skilltest-new-wiki-<model>`. The name has no run stamp, so the next run can clear what a failed one left (red today: no such variable)
   - Expected: the reset before each case (in `prompt()`) and `teardown()` each remove that index's `.sqlite`, `.sqlite-wal`, `.sqlite-shm` and `.yml`, planted by the test under the temporary home. Each case needs it: they all scaffold the same folder, so an earlier case's collection would hide a failed add
   - Expected: the shared stand-in logs the arguments it was called with, and gives the output and exit code it was told to
   - Invariant: an index file with another name beside them is left alone
   - Before anything else, the hash of `~/.config/qmd/index.yml` is recorded, for steps 3 and 4's manual checks
   - The three Phase B tests set `WIKI_QMD_BIN` by a module-level `os.environ` line, with the stand-in in a temp folder of its own. `Scaffold.run` and `rendered_claude_md` are not edited: frozen tests load them, and both already copy `os.environ`. In `test_standalone.py` the line goes just above `rendered_claude_md`, below the lint check, whose own stand-in it would otherwise override
   - uses: fake_qmd, in the promote-backlinks test, moved to the shared helper as `logging_qmd`; the index clean-up pattern, in the wiki-search suite's `setup()` and `teardown()`
   Trivial stakes: no
2. Two new session cases exist, and both fail before the change — done when the before-run's report shows both new cases failing on both models, each on its own new check and not on a refused call, with every other case's result recorded in `implement-log.md`. The orchestrating session does this step, not the developer; step 1 is committed and step 3 is not started.
   - It spawns `eval-case-writer` (mode `fresh`) and saves what comes back unchanged in `cases.json` and `check.py`. The brief holds what the README asks for, with these two requirements and scenarios, and never this plan or a diff:
     - the add fails: the scaffold still finishes, and the reply tells the user that the wiki is not in the search index, why, and the command to run. The case's `env` sets `WIKI_QMD_BIN` to a program that does not exist, so no qmd starts
     - the add works: the new wiki folder is a collection in the suite's own index, the one `ctx["env"]["WIKI_QMD_INDEX"]` names; the check reads that index only
   - The new cases use new kinds. No existing kind or case is changed
   - Before-run: `uv run python tests/skills/run_skill_test.py new-wiki`. It exits 1, as the new cases must fail
   - A new case that passes here, or fails for another reason, goes back to the writer (`replay`), and only that case runs again: `--cases <id>`
   - uses: the suite runner and the `eval-case-writer` agent, both as they are; no new function
   Trivial stakes: no
3. Phase B adds the new wiki to the search index, and never fails over it — done when `uv run python tests/scripts/test_new_wiki_search_index.py` passes with checks for:
   - Expected: a vault notebook → the log holds one call, `collection add <resolved wiki folder>`, and no `update` or `embed`; `search_index.registered` is true and `next_steps` has no search command
   - Expected: an in-project wiki → the same, with its own folder
   - Expected: with `WIKI_QMD_INDEX` set, the call carries `--index <name>`
   - Expected: qmd exits 1 with "already exists", naming this wiki folder → registered, no `fix`; naming another folder → not registered, with the reason and the command
   - Expected: `--dry-run` prints the `WOULD run` line and the log stays empty
   - Failures: qmd exits 1 with another message; no qmd on PATH; `WIKI_QMD_BIN` naming a file that does not exist → each exits 0 with the config and the registry entry written, a warning with the reason, `registered` false, and the command as the last line of `next_steps`; for no qmd, the reason names the install command; for the missing file, the reason names that file
   - Expected: the command from a failed run's `next_steps`, with `WIKI_QMD_INDEX` set, carries the same `--index <name>` and folder as the logged call
   - The stand-in prints its "already exists" and failure messages on stderr, where qmd prints them
   - Invariant: the successful run's summary field names (plus `search_index`), its `next_steps` lines, and its registry entry and config keys and values equal values typed out in the test from the code before this step; date stamps are left out
   - Invariant: apart from `search_index` and the added line, the failed run's summary has the same fields and the same `next_steps` as the successful run's
   - The no-qmd test takes only the folders holding a `qmd` off PATH, since Phase B still needs git
   - uses: qmd_command, in the shared wiki config module. New function `_register_in_search`, searched for: `collection add`, `qmd`, "register" in `scripts/`; found only the lint and the search helper printing the command, none running it
   Trivial stakes: no
4. `/new-wiki`'s text and the docs say what the scaffold now does — done when the after-run's report shows both new cases passing on both models and no check failing that passed in the before-run; the hash of `~/.config/qmd/index.yml` is the one step 1 recorded; the skill's three places below and each `## Docs` entry are read against step 3's tests; after `.\install-wiki.ps1 -RefreshOnly`, `uv run python scripts/new-wiki.py --mode status` says installed and current; and the refreshed `notebooks/global-toolset` is committed in project-notebooks, by path.
   - The skill's Phase B list gains the step, its list of summary fields gains `search_index`, and its read-back step says to tell the user the reason and the command when `registered` is false. Whoever edits the skill does not read the new cases first
   - After-run, by the orchestrating session, on the finished skill and before the install: `uv run python tests/skills/run_skill_test.py new-wiki`
   - A check that passed before and fails now is run once more by itself (`--cases <id>`) before it counts
   - The two new cases' results are merged into both baseline files by hand. `--save-baseline` is not used: it replaces the whole file and would drop the `complex` cases
   - If a run ends with a failure, the suite skips its teardown: the index files it left are then removed by name
   Trivial stakes: no
