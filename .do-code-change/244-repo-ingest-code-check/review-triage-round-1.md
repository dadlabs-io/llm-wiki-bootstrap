# Review round 1 — triage (orchestrator, 2026-11-26)

Source: `review-report-round-1.md` (Standards 28, Spec 24, Change risk 6; needs-a-human 0).

## Fix round 9 — developer (scripts, docs, script tests)
Behaviour:
1. `wiki-promote.py:499` — a repo entry whose raw is missing promotes with a warning ("the raw was not trimmed (<path> not found)"); a non-repo raw stays silent. Test: delete the raw before `--auto --slug`.
2. `wiki-update.py:950` — a refused route whose `--raw-path` is a good `type: github-repo` raw says the route is refused and names the one that works (local `--source` + that `--raw-path`), not "a README alone".
3. `wiki-update.py:976` / `_source_identity.github_repo_url` — the one rule also catches `--source-url` forms `github.com./o/r` (trailing dot), `github.com/o/r` (no scheme), `git@github.com:o/r(.git)`. Tests for each on `--source-url`.
4. `is_github_repo_raw` — one helper in `_repo_raw.py` used by wiki-update, wiki-promote and the trim; a raw counts as a repo raw only with `type: github-repo` plus the fetcher's own marks (`commit:` and the `## Size summary` heading). Update the hand-made raw in `test_repo_url_stop.py:165` to carry them; add a case: `type:` line alone is refused.
5. `wiki-fetch-repo.py` `prose_files` / code selection — a path with a control character (newline, tab, CR) is left out and listed with the reason; `_repo_raw.split_sections` raises `AmbiguousRaw` when a `## File:`/`## Code:` heading exists that the header does not list. Tests for both.
6. `agents/wiki-ingester/AGENT.md` and its wiki-seed page — name `wiki-promote.py --unsure-yes` in the never list.
Docs and comments:
7. `framework-docs/wiki-authoring-best-practices.md` §3 — retitle; line 63 names the repo exception; line 65 lists the trim's exceptions (another entry cites it, ambiguous raw).
8. `wiki-update.py:57` import comment back on the `_raw_dedup` line; `wiki-fetch-repo.py` docstring Exit line; `_repo_raw.py` docstring signature; `size_summary` literals as named constants; `read_code` NUL branch without the synthetic UnicodeDecodeError; `test_fetch_repo_code.py:428` comment arithmetic.
9. `wiki-update.py:58` unused re-exports — point `test_global_toolset.py:284` and `test_standalone.py:289` at `_tier_rubric`, drop the names.
Test gaps:
10. `test_repo_raw.py`: staged citer under `_inbox/proposed/` leaves the raw whole; `sections()` without the decoy filter, README section asserted whole; a `&#x27;` raw doc kept by a plain quote (raw_key).
11. `test_unsure_hold.py`: `--review` answer R (rejected, yes_at null); checker-fix plus unsure (checker text wins).
12. `test_repo_trim_wiring.py:189,248`: assert the replaced text was present. `test_fetch_repo_code.py:105`: assert the json fence. `:127` exact compare. `:238` call `summary_of()`.
13. `test_wiki_update_fixture_repos.py:1312` docstring: the no-mapping clone run reaches the network; say so.
Plan and log drift (orchestrator edits plan.md, developer the log): Steps 1-2 tests live in `test_fetch_repo_code.py`; `test_fetch_repo.py` change recorded with its reason; keep rule's sentence-final `.`; `trim_repo_raw` signature; `.map`/`.lock` markers unreachable; implement-log test names.

## Back to eval-case-writer (replay 3)
- `wiki-cycle/check.py:3488` `REPO_FIXTURES` unused; `:3489` `DOUBT` vs `wiki-update/check.py:752` `_DOUBT` — one shared pattern.
- `wiki-update/check.py:174` sandbox rmtree with the chmod retry (as wiki-cycle's `_rmtree`); `:118` git stderr in the raised error.
- `_NEG` accepts "only"; "names the date it was looked at" accepts any date.
- New check: no Bash command runs or installs a fixture repo's files (Decision 6).
- Optional mixed case (one unsure and one looks-fake item together, Decision 7b order) and Decision 9 (no README): named as gaps unless cheap.
- Fixture names absent on GitHub: a recorded HEAD 404 per seed name in the log (one-off, unauthenticated).

## Disputed, checked against the record
- "(d) and fake prompts edited by the editing session" (Spec part 3): false. checkpoints.md records every check.py and cases.json change as an eval-case-writer replay saved unchanged (fix round 4 replay; replay 2); the dated comments are the writer's, briefed with the paid-run evidence. The lens did not read checkpoints.md.
- Old-copy reds from a 404 (Spec part 3): partly true. checkpoints.md records opus-old failing on the missing code section (the behaviour) but sonnet-old on the first case giving up after the 404. A red that rests only on the 404 does not prove the change, by the plan's own step-14 rule. Open: Mark's call (costs a paid red-green re-run).

## Declined (noted, not fixed)
- `fetch_repo` split into `render_raw`, `add_to_wiki` parameter object, shared git fixture / fake-qmd / promote helpers across test files, `test_quote_pieces` import block, `TESTS` tuple shape, `FILES_W` name: refactors beyond the change; recorded for a later tidy.
- Code quotes and the trim (Decision C, accepted trade-off); `/tree/` and raw README links fetched as pages (pinned invariant, intended).
- "Depth 2" reading: the code and tests agree on path components; plan wording amended in the drift edit.
