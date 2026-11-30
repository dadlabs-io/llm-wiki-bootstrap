# Red-team round 6 — 255-repo-link-gaps (plan.md rewritten lean, 3d257fa)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule (report only wrong claims, tests that cannot fail, refusals that do not stop the write, broken frozen tests, silent wrong filing). The architect re-read findings 1, 2 and 4 in the code. Read-only guard PASS (794 files, HEAD unchanged). The orchestrator ran the `\s` check for finding 3: Python's `\s` matches U+0085, U+2028 and U+2029 (True, True, True). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (all plan errors, no choices)

1. **`https://github.com/o/r/` is not filed with exit 0.** It is a bare repo link (`_source_identity.py:55`, `/?$`), so the repo gate (`wiki-update.py:994-1001`) returns 2 first; frozen `test_repo_url_stop.py:66-68` pins it. Fix: test the one-trailing-slash allowance by a direct `link_problem` call; use a non-repo page link such as `https://github.com/o/r/issues/` for the filed exit-0 case.
2. **The Drive "check before download" cannot fail.** The step-4 outcomes are the same whether the check sits before or after `download_drive_file` (`wiki-fetch-drive-folder.py:849`). Fix: the fake service records download calls; step 4 asserts none for a bad-link item.
3. **The `\x85`, U+2028 and U+2029 mutants on `CONTROL_CHARS` are equivalent.** The white-space test refuses them with the same sentence. Fix: test `CONTROL_CHARS` membership directly in `test_link_problem.py`, or list them as expected survivors.
4. **YouTube check placement.** A check placed just before `download_transcript` (`wiki-fetch-youtube.py:265`) still leaves an empty `raw/` (`:257-263`). Fix: the step-3 YouTube test asserts no `raw/` is created.

## Noted (not kill-assumptions)
- The bare host `https://github.com/` is a page today; under a literal empty-segment rule it would be refused. Name it in Changed outcomes, or treat an empty remainder as clean.
- The Solution says "every link writer"; `wiki-transcribe.py:151-157` is in Out of Scope, so the wording should say so.

## What holds up
- Nothing in `wiki-update.py` is written before the check point (lines 978-1063 are reads or early returns); dedup skip before the check is stated.
- Gmail: check before `_raw_for` (`:777`), `failed += 1` (786), `partial` (794), exit 1 (797); `q()` does not escape U+2028/U+0085.
- Drive error branch, PDF and page check points match the plan.
- Frozen GitHub-link tests stay green; the line-break repo and arXiv tests kill the "check before the gate" mutant.
- `_NEG` widening flips no existing test; `check.py` loads safely.

VERDICT: KILL-ASSUMPTIONS FOUND — four small plan errors, no choices; the project was not changed.
