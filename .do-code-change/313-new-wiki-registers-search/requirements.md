# Requirements: new-wiki adds a new notebook to the search index (#313)

## Facts

### The request and what the project already recorded
- user confirmed (task card #313, accepted by Mark 2026-12-29 from improver pass 2026-12-29-mixed P4): "With qmd installed, run qmd collection add on the new wiki folder, then re-index; when qmd is missing or fails, put the commands in next_steps, and never fail the scaffold over it. Failing test first with the fake qmd. new-wiki's eval set before and after; re-install."
- wiki `project/skill-suggestions/2026-12-29-mixed-skill-suggestions.md`: seen live 2026-12-28 on the assistant project, a vault notebook on a machine with qmd: "/new-wiki created and registered the vault notebook but never made its wiki a qmd collection, so /wiki-search would have found nothing; only the lint run at the first wrap-up showed it".
- found in `V2_ROADMAP.md:115`: the same idea was noted 2026-09-08 ("also worth having `new-wiki.py` do it at scaffold time when qmd is present"); the bullet's other half (this repo's own notebook) was done 2026-09-08.
- wiki `project/architecture/40-search-and-indexing.md:284` and `00-system-overview.md:248`: "No code runs `qmd collection add` for a new notebook, `/new-wiki` included; the command is only printed." These become wrong with this change.
- wiki `project/decisions/global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md`: the global toolset has no qmd collection, "search stays project-only".

### How the code works today
- found in `scripts/new-wiki.py` (`phase_b`): nothing in the file mentions qmd. The last markdown written under the wiki folder comes before B8 (config and registry); B9 (Drive), B10 (git hooks) and B11 (summary) write none.
- found in `scripts/new-wiki.py` (B10): the pattern for an optional extra that fails: warn, name the fix, leave the scaffold as it is, carry the result in the JSON summary, exit 0.
- found in `scripts/new-wiki.py`: every write has a `WOULD ...` line under `--dry-run`, which writes nothing.
- found in `scripts/_wiki_config.py:480`: `qmd_command(index)` is the one shared launcher (`$WIKI_QMD_BIN` overrides it, None means no qmd); the helper and the lint pass it `$WIKI_QMD_INDEX`.
- found in `scripts/wiki-qmd-query.py` (`collection_for`) and `scripts/wiki-lint-mechanical.py` (`qmd_index_coverage`): both match a collection by the wiki folder's resolved path, which on Windows is also the name qmd gives a collection added without `--name`.
- found in qmd's source (`dist/cli/qmd.js:1561`), not run: without `--name` the name is the folder path's basename. On Windows that comes out as the whole path; on Mac/Linux it is `wiki` for every notebook, so a second notebook there would get "already exists" for another folder, and the search helper would match neither. Nobody has reported it.
- found in `scripts/wiki-lint-mechanical.py:222`: the lint reports any unregistered wiki folder, vault notebook or in-project wiki alike.
- found in `scripts/wiki-qmd-query.py:275` (`reindex`): `--reindex` runs `qmd update` on every collection on the machine, then on a full machine `qmd embed` while holding every GPU slot (timeout 3600 s).
- found in `scripts/wiki-promote.py:336`: every promotion already runs `--reindex`, best effort.

### What qmd does (tried 2026-12-30 on a throwaway index, since deleted)
- found in a trial of `qmd collection add <folder>`: it indexes the folder's files itself (exit 0, "Indexed: 1 new"), leaving only the embeddings pending.
- found in the same trial: with no embeddings, keyword search found the page, and so did one full search through `wiki-qmd-query.py` (exit 0, 7.4 s). One page, one query whose words are in the page; a search by meaning alone was not tried.
- found in the same trial: adding a folder a second time exits 1 with "already exists". A `--force` re-run of the scaffold on the same folder reaches this.

### Callers and tests
- found by searching `tests/`: three tests run Phase B through B8 with the machine's real qmd on PATH (under a temporary home folder, so its default index would be a temporary one): `tests/scripts/test_local_folder.py:64`, `test_standalone.py:388`, `test_tooling_state_seam.py:77`. The other Phase B calls (`test_global_toolset.py:654`, `:677`, `test_seeded_local_files.py:1284`, `test_git_hooks_optin.py:70`) stop before it.
- found in `tests/skills/new-wiki/check.py` (`setup`): the model test sessions run a real Phase B and set only `PYTHONIOENCODING`, under the real home folder, so these would write to the real index.
- found in `tests/scripts/test_promote_backlinks.py:48`: a stand-in qmd that logs its arguments exists there; `_fake_qmd.py`'s stand-in answers one fixed listing and logs nothing.
- follows from the go-ahead given to Mark for this task ("a test that creates a notebook must never touch your real search index"): no test and no model test session may write to the real index.

### Unchanged
- existing convention: Phase B's exit code, its existing summary fields and `next_steps` lines, and the registry and config content stay as they are.

## Exclusions
- No re-registering of existing notebooks, and no removal of a collection when a notebook is deleted or moved.
- The global toolset stays out of the index.
- No change to `wiki-qmd-query.py`, `wiki-lint-mechanical.py` or `wiki-promote.py`.
- No new interview question or flag in `/new-wiki`.
- No qmd install.

## Decisions
All five confirmed by Mark 2026-12-30 (checkpoints.md).
- decision 1 (re-index): the scaffold runs `qmd collection add` only, and no re-index. This departs from the card's "then re-index". Why: the add already indexes the new pages and search finds them; a re-index would refresh every notebook on the machine and wait for the GPU, to embed a few starter pages; the first promotion re-indexes anyway. Alternative: run `wiki-qmd-query.py --reindex` after the add, as the card says.
- decision 2 (which wikis): every wiki Phase B creates is added, in-project ones included. Why: the lint reports both kinds and the missing step is the same; one path in the code. The only case seen live is a vault notebook. Alternative: vault notebooks only.
- decision 3 (anything that goes wrong): one catch-all. qmd missing, failing or not answering in time: the scaffold still finishes with exit 0, the reason is shown, and the exact command to run by hand is in `next_steps`. "Already exists" counts as done only when qmd names this wiki folder; for any other folder it is a failure like the rest. Alternative: fail the scaffold, which the card rules out.
- decision 4 (paid model runs): run new-wiki's paid test sessions before and after the change, as the card says (Mark, 2026-12-30, "b", over the recommendation to skip them; he was told about $10-20 for the two runs). One new case is added in which the add fails, so the sessions show whether the session passes on the reason and the command: red before, green after. The "before" run comes after the suite has its own search index and before `/new-wiki` changes. Alternative: skip them and note that line as unproven.
- decision 5 (size): small. Checked against the six criteria: the open choices are the four above, answered at the one confirmation; nothing outside `new-wiki.py` uses what changes; no schema change; building and testing it writes no live data (in use, it adds one collection to the search index, which is the request); no file in the HIGH list (the only process started is the local qmd); no existing refusal changes. Alternative: the full path, with a separate requirements confirmation and a red-team.
