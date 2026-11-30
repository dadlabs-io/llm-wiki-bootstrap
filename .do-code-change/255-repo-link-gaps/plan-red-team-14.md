# Red-team round 14 — 255-repo-link-gaps (plan.md at 80d49a4)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Round 13's fix landed. Round 13's "could not assess" settled by reading the code: the page fetcher's `run` and `resolve_vault_topic` write nothing before the planned check (first write `wiki-fetch-page.py:421-423`); YouTube `main()` only resolves the topic; a fresh Gmail step file carries `deferred` (`wiki-fetch-gmail.py:693`). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions
1. **The `user@` part of the GitHub pattern can run into a query or fragment** (plan error, e). `https://example.com?ref=a@github.com//x` (or `#`) reads as a GitHub link with an empty segment and is refused; today it is filed as a page (`_source_identity.py:67-71, 111-115`). Fix: `([^/\\@\s?#]*@)?`; a step-1 clean row for that link. `mailto:x@github.com` is also newly refused: one Changed-outcomes line.

## Notes for the implementer
- The direct `CONTROL_CHARS` test loops over every code point the class must hold (C0, DEL, C1, U+2028, U+2029), as escapes.
- A repo link with a trailing line break filed from a same-repo fetcher raw is canonicalised by the gate first (`wiki-update.py:994-1003`); one clause in the Solution.
- The existing-file `--source` test uses an absolute path (or one under the subprocess cwd).
- Page test: `main(["--topic","t","--vault",<dir>,"--url",...])` (`wiki-fetch-page.py:445`).
- Escape regex dots; write U+2028, U+2029, U+0085 as escapes.
- Offline Gmail `gmail:<id>` ids come from `.eml` stems; a stem with a space would be skipped loudly (tests unaffected).

## What holds up
- Clean GitHub forms stay clean (blob, tree, pull, issues, compare, query, fragment, `:443`, `www.`, `github.com.`, one trailing `/`, bare host, `git@github.com:o/r.git`); drive-letter paths are not GitHub links.
- No write before any call site; frozen tests kill the order mutants; `_NEG` `\b` boundaries hold; the repo fetcher sentence is reproducible.

VERDICT: KILL-ASSUMPTIONS FOUND — one regex character class, one Changed-outcomes line; the project was not changed.
