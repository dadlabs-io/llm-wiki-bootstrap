# Red-team round 13 — 255-repo-link-gaps (plan.md at 6fae790, revised for the Ponytail review)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions
1. **The "`file://` exemption widened to every scheme" mutant has no killing test** (plan error, b). No listed test pins an http(s) link with a plain space as refused. Fix: a direct `link_problem("https://example.com/a b")` test (control-character sentence) and one `wiki-update.py --source-url "https://example.com/a b"` subprocess test (exit 2, nothing written).

## Dropped as noise
- Dedup runs before the check (stated in step 1; nothing written).
- Step 1's "only form that kills the empty-segment mutant" over-claims; other rows kill it too. Coverage not weakened.

## What holds up
- The two-letter scheme rule: all 13 odd forms in step 1 flagged; every clean link stays clean, `C:/github.com/..` and `C:\github.com\..` included (reviewer hand trace).
- Every call site is before its writer's first write or fetch; no frozen test breaks; step 2 keeps the repo fetcher's sentence; `_NEG` uses `\b`; no dangling cross-references from the dropped Drive step and Gmail link-kind check.

## Notes for the implementer
- Gmail `q()` leaves DEL and U+0080-U+009F raw too; `CONTROL_CHARS` covers them.
- Escape the regex dots.

## Could not assess
- Whether `resolve_vault_topic` (page) or YouTube `main()` writes before the check; whether `step["deferred"]` exists on a fresh Gmail step file (fails loudly if not).

VERDICT: KILL-ASSUMPTIONS FOUND — one missing test row; the project was not changed.
