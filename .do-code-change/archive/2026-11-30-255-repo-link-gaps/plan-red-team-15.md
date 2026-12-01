# Red-team round 15 — 255-repo-link-gaps (plan.md at 60c8d74)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only guard PASS. The architect ran `probe-link-rule.py` (`mismatches: none | rows: 50`) and checked it matches plan.md:17-19. Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions
None.

## Reconciled (not kill-assumptions)
- `wiki-transcribe.py:157` unchecked: Out of Scope.
- A plain space at a link's end is now refused: Mark's "any white space", disclosed.
- Check after dedup: a skip with exit 0, nothing written.
- requirements.md Decisions 1, 2, 6 still named the Drive check and the paid case: stale after "ok drop both"; corrected by the orchestrator in the same commit as this report.

## Notes for the implementer
- The `OSError`/`ValueError` catch around `Path(...).exists()` is new, not copied from `acquire_source` (`wiki-update.py:259-260`).
- The page test must create the topic folder, or `run` returns 2 with a different message (`wiki-fetch-page.py:393-395`).
- Check Windows `Path.exists()` on URL-shaped `--source` strings in the first run.

## What holds up
- All odd forms flagged, clean rows clean (probe run and hand trace); every call site before its first write; refusals stop the write; Gmail skip counts `failed`; frozen tests run through earlier gates; the step-2 constant reproduces the repo fetcher's sentence; every step-7 mutant has a named killer.

VERDICT: NONE FOUND
