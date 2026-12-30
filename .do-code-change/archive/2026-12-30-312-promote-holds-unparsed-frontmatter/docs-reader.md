# Docs reader: 312-promote-holds-unparsed-frontmatter — 2026-12-30

Contract given: every statement a page makes about the behaviour this change altered is true of the code as built. Readers saw the built diff, the pages and the code, never the implementer's reasoning.
A first `doubt-reviewer` ran out of its 15-call budget and left 18 of 29 pages unsettled (no `no`). Five fresh ones then took a share each; the rows below are theirs. The 26 ordinary pages were read whole; the three marked * are very large and were read as every passage naming a changed script or "frontmatter".

| Page | Meets the contract | Note |
|---|---|---|
| CHANGELOG.md * | yes | the 2026-12-30 #312 entry matches the code |
| INSTALL-INVENTORY.md * | yes | the promote row and the helpers row match |
| README.md | yes | no statement on the altered behaviour |
| agents/wiki-ingester/wiki-seed/wiki-ingester.md | yes | reworded after the first reading, read again whole: names frontmatter that does not parse beside a broken sidecar |
| skills/wiki-list/wiki-seed/wiki-list.md | yes | none |
| skills/wiki-promote/wiki-seed/wiki-promote.md | yes | "When it skips itself" matches |
| skills/wiki-report/wiki-seed/wiki-report.md | yes | none |
| skills/wiki-update/wiki-seed/wiki-update.md | yes | the filing refusal is unchanged |
| tests/skills/PENDING.md * | yes | the four #312 rows match |
| tests/skills/README.md | yes | none |
| wiki-seed/user-guide.md | yes | the listed refusals are unchanged |
| wiki:project/architecture/00-system-overview.md | yes | reworded, read again whole: the callers now include the promote script |
| wiki:project/architecture/10-install-and-setup.md | yes | the installer's refusal is unchanged |
| wiki:project/architecture/20-ingesting-a-source.md | yes | reworded, read again whole: the examples now name frontmatter, and the script's order matches |
| wiki:project/architecture/30-the-research-cycle.md | yes | Step 2.5 matches |
| wiki:project/architecture/40-search-and-indexing.md | yes | none |
| wiki:project/architecture/50-quality-and-promotion.md | yes | matches; that the lint calls the check directly was confirmed by search (`wiki-lint-mechanical.py:211`, `:775`) |
| wiki:project/architecture/60-session-memory-and-wrap-up.md | yes | its hold sentence is about sidecars, still true |
| wiki:project/architecture/70-skill-suggestion-loop.md | yes | none |
| wiki:project/architecture/80-working-with-other-projects.md | yes | none |
| wiki:project/architecture/90-safety-guards-and-hooks.md | yes | none |
| wiki:project/architecture/95-testing-the-skills.md | yes | corrected to 89 tests, read again whole; the tree holds 89 |
| wiki:project/architecture/_INDEX.md | yes | none |
| wiki:project/architecture/inbox-folder-conventions-2026-09-01.md | yes | a superseded record |
| wiki:project/components/global-tooling-status-and-taxonomy-for-helpers-2026-09-09.md | yes | the install gate sentence still holds |
| wiki:project/components/new-wiki-phase-docs-check-and-all-notebooks-2026-09-08.md | yes | none |
| wiki:project/components/one-source-key-for-every-duplicate-check-2026-10-11.md | yes | none |
| wiki:project/components/partial-raws-are-marked-and-never-filed-as-whole-2026-10-11.md | yes | none |
| wiki:project/components/wiki-fetch-repo-whole-github-repo-as-one-raw-2026-10-12.md | yes | none |

Second reading, after fix round 2 (one fresh `doubt-reviewer`, the four reworded pages, whole; diff at f721921): four `yes`. The other 25 rows were read at 6cf0a7e; between the two commits only the ingest agent's usage page and `test_frontmatter_hold.py` changed, and no script, so nothing those 25 pages describe moved.

f72192187c311a4a5a21651fb38089d9166d68c2
