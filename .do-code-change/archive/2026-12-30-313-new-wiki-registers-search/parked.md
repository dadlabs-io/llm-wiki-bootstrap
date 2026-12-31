# Parked: outside this change

From review round 1, for the task list (each one line; read by the reviewer, not run):
- `scripts/new-wiki.py:202` `_upsert_registry`: a `linked-notebooks.json` that does not parse is taken as empty and written back, so every other notebook's entry is lost with no warning. The same shape at `:1292` and `:1337` for `~/.claude/wiki-config.json`.
- `scripts/new-wiki.py:1424`: in the default global mode the Drive sign-in looks for its script in the project's own `.claude/wiki-scripts`, which Phase B does not fill, so it reports the script missing and the sign-in never starts.
- `scripts/new-wiki.py:1232`, `:1237`, `:1278`: a re-run with `--force` overwrites a hand-edited `HOME.md`, `README.md`, `_MAP.md` and the `local/` README.
- `install-wiki.ps1:324`, `install-wiki.sh:287`: the closing line says to read `llm-wiki/README.md`, which does not exist for a vault notebook.
- The command `qmd collection add` is written out in three scripts (`new-wiki.py`, `wiki-lint-mechanical.py`, `wiki-qmd-query.py`): one shared `qmd_add_command` beside `qmd_command` in `_wiki_config.py` (standards-2; those files are outside this change's scope).
- Mac and Linux, read in qmd's source, not run: every collection is named `wiki`, so a second wiki's add fails and a search of the notebook does not match. Nobody has reported it.
- `tests/skills/new-wiki/check.py`, `index-add-in-project`: the check passes when the session adds the wiki by hand, as Sonnet did in `20261230-192418`; reading `search_index` from Phase B's own output would close it (for `eval-case-writer`, and one paid run).
