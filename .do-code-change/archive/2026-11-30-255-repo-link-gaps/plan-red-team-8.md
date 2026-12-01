# Red-team round 8 — 255-repo-link-gaps (plan.md revised for round 7, 9cc5b08)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only guard PASS (796 files, HEAD unchanged). Round 7's fixes landed except the Drive part of fix 2. The orchestrator scanned plan.md for control characters and line separators: none. Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (plan errors, no choices)

1. **Drive "no `raw/` folder" cannot hold in a paired run.** The clean item's `save_file_raw` creates `raw/` (`wiki-fetch-drive-folder.py:848`). Fix: in the paired run assert no raw file and no download for the bad item; assert no `raw/` only in a run of the bad item alone.
2. **The "all leading slashes after the host dropped" mutant survives.** No step-1 row has `//` right after the host through `link_problem`; `https://github.com//o/r/blob/main/x.md` is a filed page today (`_source_identity.py:111-115`). Fix: add it as a direct `link_problem` odd row, add the mutant to step 9, and name it in Changed outcomes.

## Noted
- `skills/wiki-update/SKILL.md:72` passes `--source-url <original url>`; for a local PDF that is the `file://<abs path>` the PDF fetcher wrote, so a local PDF whose path holds a space would now be refused at `wiki-update.py`, though the PDF fetcher accepts it. Loud, not silent.

## What holds up
- Every step-1 clean and odd row matches the rule by hand; check points sit before every first write (wiki-update, PDF :240, page :400, YouTube :263, Gmail :777); the repo fetcher message stays byte-identical; no frozen test breaks; the `--source` exemption matches `acquire_source`.

VERDICT: KILL-ASSUMPTIONS FOUND — two small plan errors, no choices; the project was not changed.
