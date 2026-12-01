# Red-team round 5 — 255-repo-link-gaps (plan.md revised for round 4, bc2c773)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, briefed with Mark's scope rule (a loud failure on an exotic form is not a kill-assumption; report wrong claims, tests that cannot fail, broken refusals, and silent wrong filing). The architect re-checked each attack against the code. Read-only guard PASS (793 files, HEAD unchanged). Round 4's five items were applied as answered. Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (ranked)

### R5-1 — Page/arXiv links and URL `--source` are checked stripped but written as typed (Fix class: plan error)
- **Claim:** "Each writer writes the stripped value it checked" (plan.md:52); step 9: a link with only a trailing `\n` or U+2028 is filed and `source_url:` holds it with no trailing break.
- **Fails if:** the link is a page or arXiv link: `control_char_problem` strips before testing, so it passes; `final_source_url = source_url_override or source_url` (`wiki-update.py:1107`) is unstripped and written at 788 (frontmatter), 851 (footer), 1272 (sidecar); `acquire_source` writes `source_url: {source}` as typed (`:253`, returns it at 256). The gate rebinds only a repo link (`:1003`). Filed silently with a keyless extra frontmatter line.
- **Fix:** rebind `source_url_override` and a URL `source` to the stripped values right after the control check, before `acquire_source`, `final_source_url` and dedup; step-9 assertions on the raw header and footer; mutant "rebind dropped".

### R5-2 — Drive raw writes `source_url:` as typed (Fix class: plan error)
- **Fails if:** a Drive item link ends in U+2028/`\n`: the check strips and passes; the raw writes `source_url: {item['url']}` as typed (`wiki-fetch-drive-folder.py:852`); only the ticket gets the stripped value; no test reads the raw's `source_url:`. Low likelihood (links are built from the file id). The PDF, page and YouTube writers' own `source_url:` lines were not read and may share it.
- **Fix:** `save_file_raw` writes the stripped link; step 15 asserts the whole frontmatter line list; the same for the PDF, page and YouTube writers.

### R5-3 — The `--source` repo refusal is not unconditional as written (Fix class: plan error)
- **Claim:** a repo link read from `gate_source` is refused outright whatever `--raw-path`; "the refusal condition keeps its other clauses" (plan.md:51); step 4 expects exit 2 beside a same-repo raw.
- **Fails if:** the implementer keeps the OR-condition (`wiki-update.py:998-1001`): `is_url` is false for `HTTPS://github.com/o/r`, `https:github.com/o/r`, `github.com/o/r`; with `--source-url` too, the first match picks the override and the same-repo raw clears the rest; the gate passes, `acquire_source` finds no file, exit 1 not 2. The sentence contradicts itself.
- **Fix:** state the refusal is unconditional for a link read from `--source`; the other clauses apply only to `--source-url`; mutant "unconditional refusal made conditional".

### R5-4 — The `GITHUB_NAME` half of the clean test has no killing test (Fix class: plan error)
- **Fails if:** no step-7 form is a tidy-able link with an illegal owner or name; `https://github.com/ex;ple/demo/.` is a three-segment page today and must stay as typed; with the half dropped it tidies to a repo link and is refused at the name rule. The mutant survives.
- **Fix:** add `https://github.com/ex;ple/demo/.` to step 7 (returned as typed, outcome pinned) and to step 19's killer note.

### R5-5 — Gmail ticket tests: notebook seam and the non-http email branch (Fix class: plan error)
- **Fails if:** (a) `cmd_queue` passes no `--vault` to `wiki-list-add.py` (`wiki-fetch-gmail.py:774-781`), so the ticket lands in the registry's or cwd's notebook unless the test sets one; (b) an `email` candidate whose url is not http(s) passes `str(nb / raw)` as `--source` (`:778`), so "the stripped link as `--source` for every kind" is false there.
- **Fix:** state the test's registry or cwd seam; say the `--source` rule covers the http(s) branch and the `email` raw-path branch.

## What holds up
- No frozen test passes a repo-shaped non-file `--source` with a raw and expects filing; `test_repo_url_stop.py:377` is already refused by `is_url`.
- Drive: the exception path, `failed += 1`, the `file not queued:` line (`:912-925`); ticket keys match `wiki-list-add.py:253-268`, which rewrites neither title nor source.
- Gmail: `q()` is `json.dumps(..., ensure_ascii=False)` (`:738`); failure gives `partial` (794) and exit 1 (797).
- `source_key` strips (`_source_identity.py:135`), so dedup does not depend on the trailing break.
- The kept `_NEG` test design; the step-18 command (`run_skill_test.py:607, 616`).
- Test names in Invariants carry no `and` segment.

## Could not assess
- Whether the PDF, page and YouTube writers write `source_url:` as typed (R5-2's fix covers them if so).
- A document-kind Drive item with U+2028 in its suffix (`original: {keep.name}`, `:870-873`): the same known gap as Risks (a).
- Whether NTFS or Python accepts U+2028 in a file name here; whether `check-freeze.py`'s `and`-segment rule matches the plan's wording.
- Exotic forms skipped under the scope rule: host-case variants of the backslash forms; malformed Drive or Gmail names outside the named cases.
- No standing rule found for the strip-before-check, kept-stripped design.

VERDICT: KILL-ASSUMPTIONS FOUND — one reviewer run, five plan errors, no choices; the project was not changed.
