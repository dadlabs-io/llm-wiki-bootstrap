# Docs reader

One fresh `doubt-reviewer`, given the built diff and the pages of `docs-flagged.md` (small pages whole, large ones as every line naming a subject of the change), plus `wiki-promote.md`, which the script did not flag. An earlier reader ran out of its tool calls with 38 pages unread; its one "no" (`PENDING.md`) quoted a line this change had removed.

This reader's first answer had one `no`: wiki:project/architecture/95-testing-the-skills.md | no | line 202, see the finding above. The page still gave 57 checks for `test_skill_runner.py`; it was corrected (notebook commit `6a8ccaa5`), and the same reader judged it again.

| page | yes or no | why |
|---|---|---|
| CHANGELOG.md | yes | 2026-12-26 entries record their own date; the #298 entry matches the diff |
| README.md | yes | no line names a changed subject (bundle: 0 of 237) |
| agents/wiki-ingester/wiki-seed/wiki-ingester.md | yes | no changed subject |
| skills/dream/wiki-seed/dream.md | yes | no changed subject |
| skills/improving-skills-from-suggestions/wiki-seed/improving-skills-from-suggestions.md | yes | no changed subject |
| skills/new-wiki/wiki-seed/new-wiki.md | yes | no changed subject |
| skills/task-list/wiki-seed/task-list.md | yes | no changed subject |
| skills/wiki-cycle/wiki-seed/wiki-cycle.md | yes | lines 39, 62 and 68 match reference.md (lint-only commit, second send, rebuild with publish_files) |
| skills/wiki-lint/wiki-seed/wiki-lint.md | yes | no changed subject |
| skills/wiki-search/wiki-seed/wiki-search.md | yes | no changed subject |
| skills/wiki-triage/wiki-seed/wiki-triage.md | yes | no changed subject |
| skills/wiki-update/wiki-seed/wiki-update.md | yes | no changed subject |
| skills/wrap-up/wiki-seed/wrap-up.md | yes | no changed subject |
| skills/writing-skill-suggestions/wiki-seed/writing-skill-suggestions.md | yes | no changed subject |
| tests/skills/PENDING.md | yes | rows describe runs that match the diff's cases; the reworded sentence on the four modes' checks matches the test file (a fresh reader, after the added test) |
| tests/skills/README.md | yes | stand-in section matches the stand-in code and runner |
| tests/skills/wiki-update/fixtures/repos/.../README.md | yes | fixture text, no changed subject |
| tests/skills/wrap-up/fixtures/seed-notebook/wiki/README.md | yes | fixture text, no changed subject |
| wiki-seed/commands.md | yes | no changed subject; /wiki-promote row says accept/reject only |
| wiki-seed/drive-setup.md | yes | no changed subject |
| wiki-seed/getting-started.md | yes | no changed subject |
| wiki-seed/install.md | yes | no changed subject |
| wiki-seed/llm-wiki.md | yes | no changed subject |
| wiki-seed/migrating-from-claude-to-cursor.md | yes | no changed subject |
| wiki-seed/skill-suggestions.md | yes | no changed subject |
| wiki-seed/user-guide.md | yes | line 77 says lint-only ends with its report and commit, matching the diff |
| wiki:project/architecture/00-system-overview.md | yes | review-page lines describe the built page, unchanged by the diff |
| wiki:project/architecture/10-install-and-setup.md | yes | review-page file lines unchanged by the diff |
| wiki:project/architecture/20-ingesting-a-source.md | yes | sidecar and reject lines not touched by the diff |
| wiki:project/architecture/30-the-research-cycle.md | yes | lines 70, 92, 176-178 match reference.md, the diff and PENDING |
| wiki:project/architecture/40-search-and-indexing.md | yes | no search change in the diff |
| wiki:project/architecture/50-quality-and-promotion.md | yes | lines 111-112 match the promote change (both kept) |
| wiki:project/architecture/60-session-memory-and-wrap-up.md | yes | lines 235, 256 unchanged by the diff |
| wiki:project/architecture/70-skill-suggestion-loop.md | yes | no changed subject |
| wiki:project/architecture/80-working-with-other-projects.md | yes | no changed subject |
| wiki:project/architecture/90-safety-guards-and-hooks.md | yes | lines 115, 208, 249 unchanged; claude.exe and -RefreshOnly lines still hold |
| wiki:project/architecture/95-testing-the-skills.md | yes | lines 202-204 now say `test_skill_runner.py` (78 checks since task #298, 2026-12-27), which matches the run printing 78/78 (second look, after the correction) |
| wiki:project/architecture/_INDEX.md | yes | no architecture page added or removed |
| wiki:project/architecture/discord-bot-to-bot-posts-dropped-session-messages-work-2026-09-12.md | yes | superseded, dated 2026-09-12 |
| wiki:project/architecture/flat-notebook-vault-install-layout-2026-09-01.md | yes | superseded, dated |
| wiki:project/architecture/inbox-folder-conventions-2026-09-01.md | yes | dated; no inbox change in the diff |
| wiki:project/architecture/persona-only-picks-the-sessions-folder-role-agents-write-their-own-2026-09-15.md | yes | dated, superseded |
| wiki:project/architecture/three-project-bots-share-two-claude-md-sections-one-source-each-2026-09-13.md | yes | dated, superseded |
| wiki:project/components/_INDEX.md | yes | lists two existing components; diff adds none |
| wiki:project/components/a-tasks-details-are-never-overwritten-by-accident-2026-10-12.md | yes | dated, superseded; task-list details rule unchanged |
| wiki:project/components/discovery-reads-trusted-sources-by-feed-2026-10-11.md | yes | dated, superseded; no feed change |
| wiki:project/components/global-tooling-status-and-taxonomy-for-helpers-2026-09-09.md | yes | dated, superseded |
| wiki:project/components/new-wiki-phase-docs-check-and-all-notebooks-2026-09-08.md | yes | dated, superseded |
| wiki:project/components/one-source-key-for-every-duplicate-check-2026-10-11.md | yes | dated, superseded |
| wiki:project/components/partial-raws-are-marked-and-never-filed-as-whole-2026-10-11.md | yes | dated, superseded |
| wiki:project/components/rank-usefulness-blind-judged-rank-test-2026-09-22.md | yes | dated, superseded |
| wiki:project/components/raw-splitter-and-split-reading-for-oversized-raws.md | yes | dated, superseded |
| wiki:project/components/read-guard-hook-2026-09-18.md | yes | dated, superseded; read-guard unchanged |
| wiki:project/components/skill-test-runner-ablation-runs-each-case-with-and-without-the-skill-2026-10-30.md | yes | dated 2026-10-30 record of "57 checks (17 new)" |
| wiki:project/components/tests-skills-per-skill-suite-layout-2026-09-17.md | yes | dated, superseded |
| wiki:project/components/the-gmail-step-in-wiki-cycle-every-newsletter-link-a-candidate-the-session-recom.md | yes | dated, superseded; no Gmail change |
| wiki:project/components/the-save-as-pdf-list-2026-10-11.md | yes | dated, superseded; no triage change |
| wiki:project/components/wiki-claims-corroborate-py-independent-source-scoring-2026-10-13.md | yes | dated, superseded |
| wiki:project/components/wiki-fetch-repo-whole-github-repo-as-one-raw-2026-10-12.md | yes | dated, superseded |
| wiki:project/components/wiki-link-gaps-py-link-gap-pass-2026-10-23.md | yes | dated; no link-gap change |
| wiki:project/components/wiki-qmd-query-full-search-helper-2026-09-13.md | yes | dated, superseded; the helper change is only a report-html matter |
| skills/wiki-promote/wiki-seed/wiki-promote.md | yes | reject line now says sidecar moves with the entry, matching the diff |

After verify's first round, one test was added to `test_wiki_cycle_narrow_modes.py` (`8f8cb22`..`a61fa97`; nothing else outside the run's notes but one phrase of `PENDING.md`). Only `PENDING.md` and `CHANGELOG.md` name that file. The reader above called `PENDING.md` a `no`, reading "The four checks" as a count of the file's tests; the phrase was reworded. It had no tool calls left to read the new wording, so a fresh `doubt-reviewer` judged both pages: `PENDING.md` yes, `CHANGELOG.md` yes. The other 60 rows stand on the reader's word: none of those pages names the file.

Content sha: a61fa97631e18a543678fa9933e5e62807d3c078
