# Red-team round 12 — 255-repo-link-gaps (plan.md at a4e12f7)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule; test-setup details that fail loudly on the first run listed as implementer notes, not kill-assumptions. Round 11's two fixes landed. Written by the orchestrator from the report, 2026-11-30.

Read-only guard: FAIL, caused by the orchestrator, not the red-team. While it ran, the orchestrator committed three files of its own in the run folder (1527748 the Ponytail review `plan-ponytail-review.md`, 61bcef3 and fd2f31f the Ponytail answers in `checkpoints.md`); `plan.md` and the project code were not changed, so the review stands for the plan it read. Shown to Mark.

## Kill-assumptions
None survive. Three reviewer attacks dropped as noise under the scope rule: a dirty link matching an existing entry still prints the dedup skip (stated in step 1, nothing written, as today); Gmail `archive` ignores `deferred` today too; a Drive typed link already known is reported `known` and never checked (writes nothing, as today).

## Notes for the implementer
- PDF: the check goes before `raw/` is created (`wiki-fetch-pdf.py:239-240`). YouTube: before `wiki-fetch-youtube.py:262`.
- Page: `main(["--url", ...])` needs `--topic` (`wiki-fetch-page.py:443`).
- Gmail: `q()` does not escape U+0085, U+2028, U+2029 (`wiki-fetch-gmail.py:738`); the check is what protects `source_url`.
- Regex: escape the dots (`github\.com\.?`, `(www\.)?`); the plan text has them unescaped.

## Could not assess
- No standing rule found: the `file://` white-space exemption, the existing-local-file `--source` exemption, PDF check on URL sources only (all decided by Mark or in the plan's Risks); `only` out of `_NEG` (from #244 standards-28).
- Steps 6, 7, 9 need runs.

VERDICT: NONE FOUND
