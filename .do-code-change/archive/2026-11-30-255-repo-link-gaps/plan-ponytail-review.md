# Ponytail review of plan.md (at e9f58de/a4e12f7) — 255-repo-link-gaps

Mark suggested a Ponytail review (2026-11-30). Ponytail's `/ponytail-review` is not loaded in this session, so a general-purpose agent read `C:/github.com/ponytail/skills/ponytail/SKILL.md` and `skills/ponytail-review/SKILL.md` in full and applied the review to the plan. Read-only. Written by the orchestrator from the report.

## Must fix
1. **A mistyped local path under `C:\github.com\` gets the GitHub refusal.** The planned pattern `^(scheme:)?[/\\]*(user@)?(www.)?github.com` reads a drive letter `C:` as a scheme; `--source C:/github.com/.../sumary.md` (no such file) becomes "a link on github.com is written in a form this script cannot read" (exit 2) instead of "Source file not found" (exit 1). Fix: a scheme is at least two letters (`[a-z][a-z0-9+.-]+:`); test `link_problem("C:/github.com/x/y.md")` is `None`.

## Should fix
2. **Drive check guards a line that cannot occur.** Typed Drive links come from `URL_RE = https?://\S+` (`wiki-fetch-drive-folder.py:110`); `\S` excludes every `splitlines()` break, and the path writes no `source_url`, only a ticket the filing writer later refuses. Fix: drop step 4 (Mark's call; reverses his "all links go through the same check").
3. **Gmail `link`-kind check only guards a ticket.** `canonical_url` drops `\t\r\n`; the ticket is refused when filed. Keep the check for `email` kind (written to `raw/` by `_raw_for`, `q()` leaves U+2028 as is). Mark's call.
4. **The paid model case may never go red.** On the old copy `https:github.com/o/r` is not `is_url`, so exit 1 "Source file not found"; a model may retype it clean and hit the existing repo refusal. Fix: drop step 7, add a `tests/skills/PENDING.md` row. Mark's call.
5. **The test matrix re-tests the shared function through every writer** (~36 `wiki-update.py` subprocess runs, ~25 mutants). Fix: direct tests per branch; about 5 `wiki-update.py` subprocess tests (control char, odd GitHub with no link text, bad `--source`, one clean filed, the exemption); one bad and one clean per fetcher; step 9 cut to `link_problem`'s branches, the order and the exemption.

## Nice to have
6. Drive's loud line names the file id, not the title (Decision 2 says title). Moot if 2 is taken.

Verdict: fix 1 first; 2, 3, 4 to Mark; 5 to the planner. Lean: about -150 lines, ~30 fewer subprocess runs.
Not checked: several files read only in part (listed in the report); the "no frozen test files a newly refused link" claim taken on trust.
