# Docs reader: do the 23 flagged pages hold against the built change?

One fresh `doubt-reviewer` (the second; the first saw only fragments, see checkpoints.md), given the built diff, `new-wiki.py` lines 926-1515 and every passage of the pages that names new-wiki, Phase B, scaffolding, the search index or the changed test files. It judged those passages, not the rest of each page. Written down by the session from its report.

| Page | yes or no | Why |
|---|---|---|
| CHANGELOG.md | yes | :14-19 |
| INSTALL-INVENTORY.md | yes | :28 and :87 |
| README.md | yes | :111-115, no claim on the index |
| V2_ROADMAP.md | yes | no passage touches the change |
| seed/best-practices-local/README.md | yes | :26-31, nothing on the index |
| skills/new-wiki/wiki-seed/new-wiki.md | yes | :161 |
| tests/skills/PENDING.md | yes | :28 |
| tools/git-hooks/README.md | yes | :26-29, unchanged |
| wiki-seed/commands.md | yes | :19, a summary |
| wiki-seed/install.md | yes | :48 and :58-63, summaries |
| wiki:project/architecture/00-system-overview.md | yes | :247-248 |
| wiki:project/architecture/10-install-and-setup.md | yes | :186-197, the step, its order and the summary fields |
| wiki:project/architecture/30-the-research-cycle.md | yes | :182-188 |
| wiki:project/architecture/40-search-and-indexing.md | yes | :57, :153-158 and :266 (corrected after the first reader) |
| wiki:project/architecture/50-quality-and-promotion.md | yes | :161, unchanged |
| wiki:project/architecture/60-session-memory-and-wrap-up.md | yes | :170-174, unchanged |
| wiki:project/architecture/90-safety-guards-and-hooks.md | yes | :186-190, unchanged |
| wiki:project/architecture/95-testing-the-skills.md | yes | :84-85, :197, :232-237 and :336-337 |
| wiki:project/architecture/flat-notebook-vault-install-layout-2026-09-01.md | yes | a superseded history page |
| wiki:project/architecture/inbox-folder-conventions-2026-09-01.md | yes | nothing on the change |
| wiki:project/components/global-tooling-status-and-taxonomy-for-helpers-2026-09-09.md | yes | a superseded history page |
| wiki:project/components/new-wiki-phase-docs-check-and-all-notebooks-2026-09-08.md | yes | a superseded history page |
| wiki:project/components/read-guard-hook-2026-09-18.md | yes | names `new-wiki.py` in links only |

What the reader could not settle from its files, settled by the session on 2026-12-31:
- "No test reaches the real search index": the two other files that call `phase_b()`, `test_global_toolset.py` (:654, :677) and `test_seeded_local_files.py` (:1284), stop it before the project is made (a failed toolset write, a target folder that is not empty, a refused skill), so they never come to the add.
- Real qmd, run with both its folders in a scratch folder: a second add prints `Collection '<full path>' already exists.` and exits 1, the text the code looks for; `qmd search` finds a word of the page right after the add; both of its files land in the scratch folder. The real `index.yml` hash is unchanged.
- 265 cases is the count with the two new ones.

Its remark on `_clear_index()`: it clears files under the home folder, where the index is no longer kept. Harmless; `_reset()` empties the sandbox.

content sha: eca5c9e5a9a673e2de845a64d1d916323ca70e1b
