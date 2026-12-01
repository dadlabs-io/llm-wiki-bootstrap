# Red-team round 7 — 255-repo-link-gaps (plan.md revised for round 6, 1858718)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Round 6's four fixes landed; fix 3 has a defect (item 1). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (all plan errors, no choices)

1. **Fix 3's characters are invisible.** plan.md:94 names `\x85`, U+2028, U+2029 as literal invisible characters, against the plan's own rule (plan.md:21). Fix: write them as escapes.
2. **"Before the first write" too weak for PDF, Drive, page.** PDF mkdir `wiki-fetch-pdf.py:240` and Drive mkdir `wiki-fetch-drive-folder.py:848` leave an empty `raw/` that "writes no raw" allows; the page slot (`wiki-fetch-page.py:400`) and `Fetching` line (`:404`) are not asserted. Fix: PDF and Drive tests assert `raw/` does not exist; the page test asserts no slot acquired or no `Fetching` line.
3. **The "exemption dropped" mutant is killed by no test.** `test_repo_link_forms.py:570-586` uses `github.com/example/demo`, which is clean anyway. Fix: step 1 adds an existing local file whose path the rule would refuse (e.g. a path with a space or a backslash).
4. **`https://github.com/o/r//` does not kill the empty-segment mutant.** It is refused today by the unreadable rule (`wiki-update.py:1004`). Fix: say only `/o/r/blob//main/x.md` kills it.
5. **The scheme rule's sentence is ambiguous.** It could be read as refusing `www.` or `user@` page links filed today. Fix: say "the slash run before any `user@` or `www.`"; add `https://www.github.com/o/r/blob/main/x.md` to the filed-as-written tests.

Also: plan.md:39's "no fetcher test with backslash URLs" overstates; `test_fetch_repo_code.py:661-662` has one, which runs only the unchanged repo fetcher.

## What holds up
- Round-6 fixes 1, 2 and 4 are correct against the code.
- `wiki-update.py` writes nothing before the check point; the `--source` exemption matches `acquire_source` (`:259-260`).
- Gmail and Drive skip paths, counts and exit codes as planned.
- Frozen repo-route and page tests keep their routes.

VERDICT: KILL-ASSUMPTIONS FOUND — five small plan errors (test strength and one sentence), no choices; the project was not changed.
