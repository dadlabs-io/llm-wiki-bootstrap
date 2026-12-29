# Docs reader: do the flagged pages hold against the built change?

One fresh `doubt-reviewer`, given every passage of the 15 pages that names the checker or the two scripts, the built diff and the script; all 174 passages read. Written down by the session from its report. Two earlier readers answered `no` on three pages (four passages, all corrected since).

| page | holds | deciding passage |
|---|---|---|
| CHANGELOG.md | yes | :14-16, the 2026-12-29 entry |
| INSTALL-INVENTORY.md | yes | :58 and :118 |
| agents/wiki-checker/wiki-seed/wiki-checker.md | yes | :14 and :20 |
| framework-docs/cycle-step-return-format.md | yes | :63 and :163, version 11 |
| skills/wiki-cycle/wiki-seed/wiki-cycle.md | yes | :47 and :88 |
| skills/wiki-promote/wiki-seed/wiki-promote.md | yes | :31, the promote hold, unchanged |
| tests/skills/PENDING.md | yes | :28 |
| wiki-seed/migrating-from-claude-to-cursor.md | yes | names the checker only as an agent |
| wiki:project/architecture/00-system-overview.md | yes | :124 and :234 |
| wiki:project/architecture/20-ingesting-a-source.md | yes | :401, no claim on what is listed |
| wiki:project/architecture/30-the-research-cycle.md | yes | :22 and :83 |
| wiki:project/architecture/50-quality-and-promotion.md | yes | :270, dated; each entry is still read when first staged |
| wiki:project/architecture/60-session-memory-and-wrap-up.md | yes | :264, the cost line only |
| wiki:project/architecture/90-safety-guards-and-hooks.md | yes | :200, the header line, unchanged |
| wiki:project/architecture/95-testing-the-skills.md | yes | test history only |

The reader could not settle three points from its brief. The session read the code for them: `wiki-update.py` builds the sidecar from scratch with no `checker` key (lines 1269-1309), `_sidecar` returns None when there is no file, and `write_scope` always writes its header line.

dab20ae3398ed09e64a1285c375362af9639bd51
