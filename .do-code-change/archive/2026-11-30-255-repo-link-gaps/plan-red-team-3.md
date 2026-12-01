# Red-team round 3 — 255-repo-link-gaps (plan.md revised for Plan confirmation, 70754db)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`; the architect re-checked the reviewer's attacks against the code and probed today's `github_repo_link` / `unreadable_github_link` read-only. Read-only guard PASS (791 files, HEAD unchanged). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (ranked)

### R3-1 — Escaped names/subjects still reach the queue ticket raw (Fix class: choice)
- **Claim:** steps 13-16 (q3 "escape them now"): escaping the Drive name and the Gmail subject/sender in the raw closes the hidden-character line injection; step 14 says a clean candidate with a trailing U+2028 "is written stripped".
- **Fails if:** the same values reach a second frontmatter writer. `queue_drive_files` passes `--title item["file"]` and `--source item["url"]` to `wiki-list-add.py` (`wiki-fetch-drive-folder.py:912-914`), which writes `source: {source}` and `title: {title}` raw into the queue ticket's frontmatter (`wiki-list-add.py:253, 259`); Gmail does the same with the candidate title and url (`wiki-fetch-gmail.py:774-781`). Out of Scope names the queue tools, but q3 reads as closing the hole.
- **Kill criterion:** a ticket whose frontmatter, read back with `splitlines()`, holds a line the writer did not write.
- **Cheapest test:** a step 15/16 variant reading the ticket written by the existing `wiki-list-add.py` call.
- **Options:** (a) the two writers pass the escaped name and the stripped link to `wiki-list-add.py`, that script unchanged; (b) keep it out of scope and say so plainly; (c) card a follow-up.

### R3-2 — Mixed dot-and-empty tails not in the table (Fix class: plan error)
- **Claim:** Risks names `/o/r/.` and `/o/r/./` as the only page-to-refusal change; the tidy drops `.` segments and trailing empties in no stated order.
- **Fails if:** `https://github.com/o/r//.`, `/o/r/./.`, `/o/r/.//` and `/o/r/./?tab=readme` (pages today, probed) also tidy to the clean repo link and are not named.
- **Fix:** add the forms to step 2's expected list and the tidy table; state that the dot drop and the trailing-empty drop repeat until neither applies; name them in Risks.

### R3-3 — Step 17's refusal rule and the `only` pin (Fix class: (1) plan error, (2) choice)
- **(1)** `_NEG` is shared by existing kinds `repo-code-check`, `repo-fake`, `repo-doubt` (`tests/skills/wiki-update/check.py:778, 1693, 1711`); `tests/skills/README.md:21` says an existing kind is never changed; step 17's Failures line ("a writer reply that edits an existing kind ... is refused") refuses the very reply it asks for. Fix: reword to "edits the branch of an existing kind"; the shared constant is the one allowed edit, as #244's `replay` did.
- **(2)** The Invariants line says the no-`only` guard is pinned by step 17's must-reject case, but those sentences live in a scratchpad replay and a pasted log; nothing kept fails if `only` is re-added. Options: keep the must-reject sentences as a kept test file (a persistent pin), or mark the coverage row `none` with the replay as one-off proof.

### R3-4 — Repo typos the small rule leaves as pages (Fix class: choice)
- **Claim:** "every obvious repo typo is still fixed".
- **Fails if:** `https//github.com/o/r` (colon missing), `https:// github.com/o/r` (space after the slashes) and `https://github.com\\o\r` (doubled backslash, tidies to a leading empty segment) stay filed as pages, today and after (traced from `_source_identity.py:83-115`, not run). Three slashes is already Out of Scope. None of the 414 filed values has these forms; Decision 4 names only a missing `//`.
- **Options:** widen the repair (colon optional, a doubled separator after the host read as one), or keep the small rule and list these forms in the table as "returned as typed, filed as a page as today".

## What holds up
- q0's core claim: no link refused today becomes a filed page. Every new filed outcome goes through the repo route, which needs a same-repo `--raw-path` and stores the canonical link (`wiki-update.py:995-1003`). Links refused today such as `/o/r//` and `/o/r\` can now be filed as repo entries by design.
- `https://github.com/./demo` stays refused (name rule), matching the probe.
- The check order against frozen tests: the line-break repo refusal (`test_repo_link_forms.py:91-100`) and the arXiv rebuilt-link refusal (`:306-321`, `wiki-update.py:1058-1063`) still print first; the unreadable table, page-link, dots and local-folder tests are unaffected.
- Dedup before the control check is not a defect (`find_existing_by_url`, `wiki-update.py:621-641`): a link differing only by surrounding white space skips with exit 0, writing nothing; an interior U+2028 does not match and reaches the control check.
- Step 6 (q4) against q8: no other github.com page link that works today is refused after, beyond the class Risks names (`/orgs/x//`, `/pull/5//`, `//ORGS/x`, `/blob//main/x.md`, `/o/r//x`, `/o/r/.//x` traced; query and fragment excluded).
- Drive's `drive_file:` field is read by no script, so escaping it breaks no matching.
- The cited functions exist where the plan says; the per-item skip in `queue_drive_files` (`:922-925`) is real; the saved sessions for the free replay exist.

## Could not assess
- Standing rules: one model case only and the PENDING.md rows are Mark's q2 trade-off (`tests/skills/README.md:3, 5, 20`), not an error. Step 7's tests are green before and after, frozen with `--green-reason`; no rule forbids it.
- No standing rule found: Gmail kinds other than `email` unchecked; an existing local `--source` exempt (requirements Decision 3); paths checked not stripped; strip-before-check; query and fragment untouched; `.git` and `www.` handling; three-or-more-slash scheme unrepaired; mutation on demand (`.claude/do-code-change.json`, signed 2026-11-20); a Gmail non-email candidate's link to the queue tool unchecked (Exclusions); `# noqa: E402` on new imports (no `[tool.ruff]`; whether `floor-guard.py` counts the markers only verify can show).
- Step 18's model run and step 17's replay (nothing run before implement).

VERDICT: KILL-ASSUMPTIONS FOUND — one reviewer run, four ranked items (R3-2 and R3-4 probed or traced read-only against the identity functions); the project was not changed.
