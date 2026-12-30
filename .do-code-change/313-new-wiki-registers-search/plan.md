# Plan: new-wiki adds a new notebook to the search index (task #313)

Classification: vertical slice: the tests' guards, one function with its call, then the wording. Size: small.

## Problem Statement
`/new-wiki` creates a notebook but never adds it to the search index, so `/wiki-search` finds nothing in it until someone runs `qmd collection add` by hand. Seen live 2026-12-28 on the assistant project.

## Solution
Once Phase B has written the config and the registry, it runs `qmd collection add` on the new wiki folder. If that cannot be done, the scaffold still finishes with exit 0, says why, and puts the commands to run by hand in `next_steps`.

## Implementation Decisions
- One new function in the scaffold script: `_register_in_search(wiki, scripts_dir, dry_run) -> dict`, giving `{"registered": bool, "reason": str, "fix": [commands]}`. The JSON summary carries it as `search_index`, as `git_hooks` is carried.
- It is called right after B8 and before the Drive sign-in, which can wait on the user.
- The command is `[*qmd_command(os.environ.get("WIKI_QMD_INDEX")), "collection", "add", <resolved wiki folder>]`. Its output is captured, so the summary stays the only JSON on stdout. Time limit: 120 s, one constant.
- Exit 0 is registered. So is a non-zero exit whose output says "already exists" (requirements decision 3).
- Everything else is one catch-all: no qmd, another non-zero exit, an `OSError`, a timeout. It warns with the reason (for an exit, the first 200 characters of what qmd printed) and gives two commands in `fix`, in the order to run them:
  1. `qmd collection add "<wiki folder>"`
  2. `uv run --project <scripts folder> python <scripts folder>/wiki-qmd-query.py --reindex`, built by the installer module's `run_command`. The scripts folder is the one the new project's config records.
- `next_steps` gains the `fix` lines at its end, and only when there are any.
- `--dry-run` prints `WOULD run: qmd collection add <wiki folder>`, starts no process and gives no `fix`.
- Decision 1 (add only): to flip it, the function also runs the second command after a successful add. Decision 2 (every wiki): to flip it, the call goes under the registry-mode condition.

## Testing Decisions
- Seam: `new-wiki.py --phase B` run as a command under a temporary home, vault and target, with a stand-in qmd that logs its arguments; read from the exit code, the JSON summary, the files on disk and the log.
- Seam (timeout only): `_register_in_search` called directly with `subprocess.run` replaced by one that raises `TimeoutExpired`.
- Seam (step 1): the new-wiki suite's `setup()` and `teardown()`, called in a subprocess with a temporary home and temp folder, because the file reads the home folder at import.
- The stand-in is a `.cmd` on Windows and a shell script elsewhere. It is `test_promote_backlinks.py`'s, moved into the shared helper with a settable output and exit code.
- manual: step 2 — the hash of `~/.config/qmd/index.yml` is the same before step 1 and after step 2's test runs
- manual: step 3 — each changed text read against step 2's tests, and the install status

## Out of Scope
- A re-index, existing notebooks, removing a collection, the global toolset, a new question or flag, installing qmd.
- `wiki-qmd-query.py`, `wiki-lint-mechanical.py`, `wiki-promote.py`, `_wiki_config.py`.
- The four other inline copies of the stand-in (`test_checker_hold.py`, `test_frontmatter_hold.py`, `test_repo_trim_wiring.py`, `test_unsure_hold.py`): three of those files hold frozen tests, and none runs Phase B.
- A paid run of the new-wiki suite.

## Scope
- scripts/new-wiki.py
- tests/scripts/_fake_qmd.py
- tests/scripts/test_new_wiki_search_index.py
- tests/scripts/test_promote_backlinks.py
- tests/scripts/test_local_folder.py
- tests/scripts/test_standalone.py
- tests/scripts/test_tooling_state_seam.py
- tests/skills/new-wiki/check.py
- skills/new-wiki/SKILL.md
- skills/new-wiki/wiki-seed/new-wiki.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- V2_ROADMAP.md
- tests/skills/PENDING.md

## Docs
- skills/new-wiki/wiki-seed/new-wiki.md: a new wiki is added to the search index; without qmd the scaffold still finishes and lists the commands
- INSTALL-INVENTORY.md: the new-wiki skill's and script's rows, and qmd's row among the dependencies (what uses it)
- CHANGELOG.md: the change, and the tests' guards
- V2_ROADMAP.md: the 2026-09-08 bullet on this idea is removed, both halves being done
- tests/skills/PENDING.md: a new-wiki row: the script tests are the proof, no model run; the suite now has its own index
- wiki:project/architecture/00-system-overview.md: the sentence that no code runs `qmd collection add`; the list of what stays manual
- wiki:project/architecture/40-search-and-indexing.md: both places that say the add is by hand or only printed
- wiki:project/architecture/10-install-and-setup.md: Phase B's list of steps and the summary's fields
- wiki:project/architecture/95-testing-the-skills.md: the number of script tests, the number of suites with their own index (two places), and what it says of the new-wiki suite

## Invariants
- Phase B's exit code, its existing summary fields, the order and text of the existing `next_steps` lines, and the registry and config content stay as they are: pinned by step 2's failure and success checks, and by `tests/scripts/test_local_folder.py`.
- No test or model session writes to the real search index: pinned by step 1's check on the suite, and by the stand-in in every script test that runs Phase B past B8.
- The promotion's re-index is still seen by its test: pinned by `tests/scripts/test_promote_backlinks.py`.

## Decisions needed
none

## Steps
1. No test can reach the real index, before any code could — done when `uv run python tests/scripts/test_new_wiki_search_index.py` passes with the checks below; `test_promote_backlinks.py`, `test_local_folder.py`, `test_standalone.py` and `test_tooling_state_seam.py` pass with no check changed; and `check-freeze.py` on the project's freeze record exits 0 with nothing re-frozen.
   - Expected: the new-wiki suite's `setup()` puts `WIKI_QMD_INDEX` in the session's environment, named `skilltest-new-wiki-<model>`. The name has no run stamp, so the next `setup()` can clear what a failed run left (red today: no such variable)
   - Expected: `setup()` and `teardown()` each remove that index's `.sqlite` and `.yml`, planted by the test under the temporary home
   - Expected: the shared stand-in logs the arguments it was called with, and gives the output and exit code it was told to
   - Invariant: an index file with another name beside them is left alone
   - Before anything else, the hash of `~/.config/qmd/index.yml` is recorded, for step 2's manual check
   - The three Phase B tests set `WIKI_QMD_BIN` by a module-level `os.environ` line, with the stand-in in a temp folder of its own. `Scaffold.run` and `rendered_claude_md` are not edited: frozen tests load them, and both already copy `os.environ`
   - `fake_qmd_env` also drops `WIKI_QMD_BIN`, which would otherwise win over its PATH stand-in and turn `test_standalone.py`'s lint check red
   - uses: fake_qmd, in the promote-backlinks test, moved to the shared helper as `logging_qmd`; the index clean-up pattern, in the wiki-search suite's `setup()` and `teardown()`
   Trivial stakes: no
2. Phase B adds the new wiki to the search index, and never fails over it — done when `uv run python tests/scripts/test_new_wiki_search_index.py` passes with checks for:
   - Expected: a vault notebook → the log holds one call, `collection add <resolved wiki folder>`, and no `update` or `embed`; `search_index.registered` is true and `next_steps` has no search command
   - Expected: an in-project wiki → the same, with its own folder
   - Expected: with `WIKI_QMD_INDEX` set, the call carries `--index <name>`
   - Expected: qmd exits 1 with "already exists" → registered, no `fix`
   - Expected: `--dry-run` prints the `WOULD run` line and the log stays empty
   - Failures: qmd exits 1 with another message; no qmd on PATH; `WIKI_QMD_BIN` naming a file that does not exist → each exits 0 with the config and the registry entry written, a warning with the reason, `registered` false, and the two commands as the last lines of `next_steps`
   - Failures: a timeout → `registered` false, with a reason and the same two commands
   - Expected: the two commands from a failed run's `next_steps`, run in printed order with the stand-in as qmd → the log shows `collection add`, `update`, `embed`. The test puts the stand-in on PATH as `qmd` for the first, and this repo's `scripts/` in place of the not-installed global folder in the second. It sets `WIKI_SEARCH_MODE=full` and a temporary `WIKI_QMD_SLOT_DIR`, so it never waits for this machine's GPU slots
   - The stand-in prints its "already exists" and failure messages on stderr, where qmd prints them
   - Invariant: apart from `search_index` and the added lines, the failed run's summary has the same fields and the same `next_steps` as the successful run's
   - The no-qmd test takes only the folders holding a `qmd` off PATH, since Phase B still needs git
   - uses: qmd_command, in the shared wiki config module; run_command, in the installer module. New function `_register_in_search`, searched for: `collection add`, `qmd`, "register" in `scripts/`; found only the lint and the search helper printing the command, none running it
   Trivial stakes: no
3. `/new-wiki`'s text and the docs say what the scaffold now does — done when the skill's three places below and each `## Docs` entry are read against step 2's tests; after `.\install-wiki.ps1 -RefreshOnly`, `uv run python scripts/new-wiki.py --mode status` says installed and current; and the refreshed `notebooks/global-toolset` is committed in project-notebooks, by path.
   - The skill's Phase B list gains the step, its list of summary fields gains `search_index`, and its read-back step says to tell the user the reason and the commands when `registered` is false
   Trivial stakes: yes — wording only; no behaviour changes
