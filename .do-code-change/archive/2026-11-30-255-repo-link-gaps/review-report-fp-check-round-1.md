# fp-check, round 1: standards-1

## Step 0 - claim restated
Finding: `unreadable_github_link` (`scripts/_source_identity.py:102`, regex `GITHUB_HOST_LINK` :99) and the new `link_problem` (:131, regex `GITHUB_ANY_LINK` :128) are two overlapping rules for one GitHub-link decision. `wiki-update.py:1004` and `:1069` run both on the same value. Proposed fix: one rule, one regex. Defect class: duplicated decision (maintainability/standards), no runtime fault claimed. The finding only holds if one rule could replace the other with no pinned outcome changing.

## Step 1 - path traced
- `wiki-update.py:994-1008`: after the repo gate, an `elif` runs `unreadable_github_link` on `--source-url` (and `--source` when it is a URL). A hit prints `UNREADABLE_LINK` and returns 2. This runs before dedup (:1040-1048).
- `wiki-update.py:1040-1048`: dedup, which can return 0 with "Skip (dedup)".
- `wiki-update.py:1057-1062`: arXiv refusal.
- `wiki-update.py:1065-1071`: `link_problem` on `--source-url` and `--source` (the latter skipped when it is an existing local file). A hit returns 2.
- plan.md:26 puts `link_problem` after the repo gate and the arXiv refusal, so a repo or arXiv link holding a line break keeps its rebuilt-command refusal. plan.md:76-79 and :95 pin the unreadable refusal (text and exit 2) and the frozen tests at plan.md:40-42. plan.md:42 says `unreadable_github_link` "is not changed".
- The two functions test different things. `unreadable_github_link` counts the path's segments split on `/` and `:`, and answers "two segments `github_repo_link` cannot read". `link_problem` checks spelling (backslash, slash run, scheme case, empty/`.`/`..` segment) plus control characters and white space anywhere.

## Step 2/4 - trigger and run (executed with `uv run python -B`, no files written)
Each row is `unreadable_github_link`, `bool(link_problem)`, `github_repo_link`:

| link | unreadable | link_problem | repo link |
|---|---|---|---|
| `https://github.com/o:r` | True | False | None |
| `https://github.com/o/r//x` | False | True | None |
| `https://github.com/o r` | False | True | None |
| `https://github.com//o/r` | True | True | None |
| `HTTPS://github.com/o/r` | False | True | ('o','r') |
| `https://github.com/o/./r` | False | True | None |
| `https://github.com/o/r`, `/o/r/` | False | False | ('o','r') |
| `https://github.com/a/b/blob/x` | False | False | None |

- Neither rule is a subset of the other. `o:r` is caught only by unreadable; `o/r//x`, a space, the upper-case scheme and `./` are caught only by `link_problem`.
- Replacing `unreadable_github_link` with `link_problem` makes `https://github.com/o:r` clean. The refusal pinned by `github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text` (plan.md:40) would then not fire.
- Replacing `link_problem` with `unreadable_github_link` lets `HTTPS://github.com/o/r//x`-style spellings and control characters through, and it would not run after dedup and the arXiv refusal as plan.md:26 requires.
- A merged rule would have to keep both position and the split before/after dedup (the pinned order), so it would not remove the two call sites, only fold two predicates into one with a flag. That is a design alternative, not a defect.

## Step 3 - impact
No behavioural defect is claimed or found. At most a readability concern: two regexes with similar prefixes. They answer different questions, run at different pinned places, and one is a frozen pre-existing function (#244) that requirements/plan say stays as is.

## Step 5 - devil's advocate
1. Pattern looks duplicated, but I ran both: outcomes differ in both directions. 2/3. The trigger divergence is shown by the run above, not assumed. 4. Not a defense-in-depth issue. 5. Not pattern-matching: results are executed. 6. I am not dismissing a defect on difficulty; the finding's own premise (one could replace the other) is what fails. 7. Code and plan.md lines re-read in this run (`_source_identity.py`, `wiki-update.py`, plan.md 14-43 via Read); no mitigation invented.

## Step 6 - gates
1 Process: pass. 2 Reachability: n/a (no defect path claimed). 3 Real impact: no impact shown beyond style. 4 Proof: FAIL, the sketch/run shows the rules are non-nested and non-substitutable, so the "overlap such that one replaces the other" claim is not demonstrated and is contradicted. 5 Bounds: n/a. 6 Environment: n/a.

Note for the ledger: this refutes the claim as stated (replaceable without changing a pinned outcome). A reduced regex-sharing refactor (a common host prefix) is a separate design choice and is not what the finding asks.

VERDICT: standards-1 FALSE POSITIVE — gate 4 (Proof) FAIL: run of both functions shows neither subsumes the other (`https://github.com/o:r` unreadable=True/link_problem=False; `https://github.com/o/r//x` unreadable=False/link_problem=True), so replacing one with the other changes pinned outcomes (plan.md:40, :76-79) and the after-dedup placement (plan.md:26)
