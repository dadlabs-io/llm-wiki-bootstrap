# Red-team round 9 — 255-repo-link-gaps (plan.md at 20136f4)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Round 8's two fixes and the `file://` white-space exception landed correctly; real `file://` values the code writes (`wiki-fetch-pdf.py:243`, `wiki-update.py:265`) are not newly refused; every check point sits before its writer's first write; no frozen test breaks. One reviewer attack (YouTube placement) rejected as noise. Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (plan errors, no choices)

1. **Drive "skip turned into abort" mutant survives** if the clean item comes first in the pair (`wiki-fetch-drive-folder.py:894-925`). Fix: bad item first, clean item after; assert the clean item is queued.
2. **`https://github.com//` contradicts itself** (plan.md:19: trailing `//` odd, but an empty remainder clean). Filed as a page today. Fix: say it is odd (requirements Decision 4: "trailing `//` included") and add a test row.
3. **Two slash-run branches untested**: no scheme with a leading `/` (`/github.com/o/r/...`) and three slashes (`https:///github.com/o/r/...`). Fix: add both odd rows to step 1 and both mutants to step 9.

## Not assessed
- Steps 6, 7, 9 (need runs); how the Drive test handles the `wiki-list-add.py` call for the clean item (plan says the fake is copied from `test_drive_files.py`).

VERDICT: KILL-ASSUMPTIONS FOUND — three small plan errors, no choices; the project was not changed.
