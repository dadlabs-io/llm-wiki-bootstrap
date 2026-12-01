# Review report, round 3 (focused): 255-repo-link-gaps

Fixed point a02efca (merge-base a02efca, no untracked files, 9 commits since). Spec source: `plan.md` and `requirements.md` in this folder, read as amended at the end of `checkpoints.md`. No CODING_STANDARDS or CONTRIBUTING file exists. The prescan exited 0, so the Standards lens skipped review ids, round numbers and dates in Python comments, and width.

Focused round: the round-2 fix hunks (ab120f5 against 225aff4) in the five moved files, plus sibling sites of each addressed finding (Grep: `expanduser().exists()` occurs only at `scripts/wiki-update.py:977`). Addressed and checked: standards-15, standards-17, spec-4, spec-5, spec-6. Left open on purpose and not re-raised: standards-3, -7, -8, -11, -12, -13, -14, -16, -18, -19. `acquire_source`'s own unhandled `resolve()` is pre-existing and out of this change. Mark's rule applied: no new odd link forms raised. Files the earlier rounds reviewed and the fix left alone are out of the round (`scripts/_source_identity.py`, the five other writers, `CHANGELOG.md`, `check.py`, `test_wiki_update_gap_words.py`, `replay_wiki_update_gap_words.py`, `PENDING.md`); the lenses read some of them as context only and raised nothing there.

Both lenses were spawned with `run_in_background: false`; the harness ran them in the background anyway, and each report arrived as a completion notification before this report was assembled. No test was run (a review runs none).

Size: the five moved files hold well under 3,000 changed lines (one part per axis).

## File table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-update.py` | MEDIUM (refusal gate; handler added, no validation removed) | 1 | in part (966-983, the changed `link_refusal`; call at 1072 by Grep) | in part (250-270, 965-1113) | not run |
| `skills/wiki-update/fetchers.md` | LOW | 1 | in part (20-23) | in full | not run |
| `skills/wiki-update/wiki-seed/wiki-update.md` | LOW | 1 | in part (61-64) | in full | not run |
| `tests/scripts/test_fetcher_link_checks.py` | LOW | 1 | in part (124-145, 170-294) | in full | not run |
| `tests/scripts/test_link_problem.py` | LOW | 1 | in part (300-360, imports, TESTS tuple) | in full | not run |
| other 10 changed files | see round 2 | n/a | out of round | out of round | not run |

Files not read in full by an axis: Standards read the hunks of all five (the fix hunks are what the round covers); Spec read `wiki-update.py` in part. No file is `not read`.

## Standards

- [nit] `tests/scripts/test_link_problem.py:325` (C2): the test name says only "null character", but the body (line 336) now also covers `~/x.md`, `~nosuchuser/x.md` and a path with a NUL.
  - Quote: `def link_refusal_of_a_source_holding_a_null_character_gets_the_sentence_instead_of_raising():`, with line 336 `for odd_name in ("https://x.org/a?b<c>|d*", "~/x.md", "~nosuchuser/x.md", "C:/no/such/" + chr(0) + "file"):`.
  - Fix: rename it to say sources that must not raise, and use that name at lines 327 and 378.
- [suggestion] `tests/scripts/test_link_problem.py:342` (R15, T5): the four odd names assert only `raised is None`, never the returned value. `~/x.md` and `~nosuchuser/x.md` should return None and the NUL name the `--source` sentence.
  - Fix: after the no-raise check, assert `wu.link_refusal(odd_name, None)` equals the expected value for each name.
- [nit] `tests/scripts/test_fetcher_link_checks.py:68`, `:131`, `:176` and `:252` (S2): the same control-character set is written out in four lists; the round-2 hunk added two more copies (line 252: `for c in ("\u2028", "\u0085", "\u2029", "\n"):`).
  - Fix: one module-level tuple of the control characters reused by the four lists.

Unverified:
- Whether `~/x.md` and `~nosuchuser/x.md` raise on this Windows Python with the four home variables removed, which is what makes the test red without the fix; the lens reasoned from CPython 3.12 `pathlib` and could not run it.
- Whether `check()` in `test_link_problem.py` records or aborts on failure (not read; does not change the findings).

Checks made:
- standards-15: fixed. `scripts/wiki-update.py:976-979` is `try:` / `is_local_file = Path(source).expanduser().exists()` / `except (OSError, ValueError, RuntimeError):` / `is_local_file = False`; the handler names three types (not bare), and the inline comment at `:978` matches the behaviour, so G4 and R8 are clear.
- standards-17: fixed. `test_link_problem.py:336` builds `"C:/no/such/" + chr(0) + "file"`.
- The test sets aside `USERPROFILE`, `HOME`, `HOMEDRIVE`, `HOMEPATH` at `:333-334` and restores them in `finally` at `:343-344` (R14 clear).
- Sibling sites: `expanduser().exists()` appears only at `wiki-update.py:977`; `wiki-update.py:259` (`resolve()`) is the pre-existing out-of-scope site; `wiki-fetch-gmail.py:436` uses `is_file()` and is not part of this change.
- Docs match code: `wiki-fetch-repo.py:208` is `if CONTROL_CHARS.search(url.strip()):`; the `file://` white-space exemption matches `_source_identity.py:140`.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | `check_one`, `odd_name`, `is_local_file`, `c` read in context |
| S2 Duplicated Code | found (nit) | control-character set, `test_fetcher_link_checks.py` 68, 131, 176, 252 |
| S3 Feature Envy | clear | `link_refusal` and tests read in context |
| S4 Data Clumps | clear | new tuples read |
| S5 Primitive Obsession | clear | none added |
| S6 Repeated Switches | clear | no new branch on a type |
| S7 Shotgun Surgery | clear | one function and two test files |
| S8 Divergent Change | clear | none |
| S9 Speculative Generality | clear | none added |
| S10 Message Chains | clear | none |
| S11 Middle Man | clear | `link_refusal` does real work |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers | clear | no new literal needing a name |
| F3 Flag Argument | clear | none |
| R1 Answers and mutates | clear | `link_refusal` is pure |
| N7 Hidden Side Effect | clear | test env restored in `finally` |
| C5 Commented-out code | clear | none |
| R26 New code nothing uses | clear | `check_one` called at `test_fetcher_link_checks.py:254` |
| Comments and docstrings (C1-C3, R2) | found (C2 nit) | test name at `test_link_problem.py:325`; Grep TODO none |
| Functions (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | clear | `link_refusal` is 10 lines, depth two |
| Error handling (R7-R11, G4) | clear | narrow except, reason stated at `:978` |
| Tests (T1, T3, T5, T6, R12-R15, T4) | found (R15, T5, R12) | `test_link_problem.py:336-342` |
| Python (PY1-PY11) | clear | no cast, Any, async; PY9: real `link_refusal` is called |
| Names, Classes and modules, Boundaries, Concurrency, Refactoring | n/a | the diff meets no Paste-when |

Well built: the `link_refusal` fix is narrow, has a stated reason, and the test environment is restored in `finally`.

## Spec

- [suggestion] `tests/scripts/test_link_problem.py:269`: the repo-fetcher writer test omits U+2029 (spec-4 not fully met for this writer).
  - Intent: requirements.md:76 "one control-character test per writer (U+0085, U+2028, U+2029 and a line break)".
  - Implemented: `for c in ("\u2028", "\n", "\x85"):` (read by me at `:269`); U+2029 is pinned only by the shared class test.
  - Affected: nobody at runtime (the repo fetcher uses the shared `CONTROL_CHARS`); the per-writer done criterion is unmet.
  - Fix: add `"\u2029"` to that tuple.
- [nit] `scripts/wiki-update.py:978`: `except (OSError, ValueError, RuntimeError):` is wider than the plan.
  - Intent: plan.md:26 "False on `OSError` or `ValueError`".
  - Implemented: RuntimeError is also caught, which `Path.expanduser` raises for `~` with no home; the new test depends on it.
  - Affected: none; the plan text is stale.
  - Fix: amend plan.md:26 to name RuntimeError and why.
- [nit] `skills/wiki-update/fetchers.md:22` and `skills/wiki-update/wiki-seed/wiki-update.md:63` ("strips surrounding white space first"): `wiki-fetch-repo.py:208` `if CONTROL_CHARS.search(url.strip()):`.
  - Intent: plan.md decision that the repo fetcher "strips first".
  - Implemented: `str.strip()` also removes U+0085, U+2028, U+2029 and U+001C-U+001F, which `CONTROL_CHARS` holds, so a URL ending in U+2028 passes this fetcher's check and is refused later by `link_problem` (`_source_identity.py:140`); the written value is `url.strip()` (`wiki-fetch-repo.py:289`), so frontmatter stays clean.
  - Affected: no entry is harmed; the doc understates what the repo fetcher accepts.
  - Fix: say "strips surrounding white space (Python's strip, which also takes the line separators and C1 controls at the ends)".
- [nit] `skills/wiki-update/fetchers.md:22`: "any other form it cannot read as a repository gets its own 'not a GitHub repository URL' message" is not the only second message.
  - Intent: the doc's account of the repo fetcher's refusals (spec-6 addressed this clause).
  - Implemented: `wiki-fetch-repo.py:217-219` prints "the owner or name is outside what GitHub allows" for a URL `github_repo_url` reads but whose owner fails `GITHUB_NAME` (`https://github.com/../x`, `_source_identity.py:72`). This is an existing form, not a new one.
  - Affected: a reader of the fetcher docs.
  - Fix: name both messages, or narrow "cannot read" to the URL-shape failure.
- [nit] `tests/scripts/test_link_problem.py:336-342`: the `~` forms assert only "does not raise", not the value (expected None). On POSIX `~/x.md` expands through `pwd` and never reaches the except branch; only `~nosuchuser/x.md` does.
  - Intent: plan.md:26 (the existing-file test returns False on error, so the link rule decides).
  - Fix: assert `wu.link_refusal(odd, None) is None` for the `~` forms (the same fix as the Standards R15 finding).

Unverified:
- Whether the new try/except test passes on the Windows machine and whether `Path("~/x.md").expanduser()` raises RuntimeError with the four home variables removed: reasoned from CPython 3.12 sources, not run. Settled by running `test_link_problem.py`.
- The dedup test (`test_link_problem.py:241-251`): that `find_existing_by_url` matches `https://example.com/known\n` to the stored link. Not read.
- The Gmail, PDF, page and YouTube writer bodies were read by grep lines only (not part of the fix hunks).

Checks made:
- spec-4: fixed for four of five writers. The PDF list (`test_fetcher_link_checks.py:68-69`), page (`:131-132`), YouTube (`:176-178`), the Gmail loop (`:252`, four characters, helper `check_one`) and `wiki-update --source-url` (`test_link_problem.py:169`) each hold U+2028, U+0085, U+2029 and a line break; the repo-fetcher writer test is the gap in the first finding.
- spec-5: the code is fixed (`wiki-update.py:976-979`, one caller at `:1072`); the test at `test_link_problem.py:325-344` reaches the except branch on Windows by the lens's reasoning (unverified, above).
- spec-6: fixed in substance: "strips first, then refuses a control character inside the URL" matches `wiki-fetch-repo.py:208-215`; the residuals are the third and fourth findings.
- Invariant, refusal after dedup and before any fetch: clear (`wiki-update.py:1047-1092`).
- Invariant, a local `--source` file is filed, not refused: clear (`wiki-update.py:977-980`; `test_link_problem.py:229-238`).
- Invariant, a `file://` link may hold white space: clear (`_source_identity.py:140`; test `:73-74`).
- Amendment: no call of `unreadable_github_link` outside `_source_identity.py` (Grep in `scripts/wiki-*.py`).

| Claim | Verdict | Search |
|---|---|---|
| spec-4 PDF, page, YouTube, Gmail, `--source-url` lists hold all four | clear | Read `test_fetcher_link_checks.py:68-69, 131-132, 176-178, 249-270` |
| spec-4 repo-fetcher writer test | found (U+2029 missing) | Read `test_link_problem.py:266-277` |
| spec-5 exists() handler, False on error | clear (plan text stale, nit) | Grep `link_refusal`; Read `wiki-update.py:976-979` |
| spec-5 test reaches the except branch | clear on Windows, unverified | Read `test_link_problem.py:325-344` |
| spec-6 repo-fetcher sentence true against code | found (two nits) | Read `wiki-fetch-repo.py:207-220` |
| Invariants: dedup order, local file filed, `file://` spaces | clear | Reads above |
| Amendment: early call gone | clear | Grep `unreadable_github_link` |

Well built: one shared `link_problem` with one call per writer, the refusal placed after dedup and before any fetch, and the `~` test exercises the new except clause on Windows.

## Change risk

| File | Risk | Why |
|---|---|---|
| `scripts/wiki-update.py` | MEDIUM | a handler added around a stat call; no check removed, no auth, session, crypto, payment, external call or migration |
| the four docs and test files | LOW | docs and tests |

No high-risk file; the change-risk lens was not run.

## needs-a-human

None. A spec resolved, and no finding is in auth, authz, token or session handling, or a data migration.

## Summary

Standards: 3 findings (1 suggestion, 2 nits); worst is the test at `test_link_problem.py:342` asserting only that nothing raises, not the value. Spec: 5 findings (1 suggestion, 4 nits); worst is the repo-fetcher writer test missing U+2029 against Decision 10. Of the five addressed findings, standards-15, standards-17, spec-5 and spec-6 (in substance) were found fixed, and spec-4 is fixed for every writer but the repo fetcher. The two axes agree on the `~` forms asserting only "does not raise" (`test_link_problem.py:336-342`). Change risk: not run. Acting on the findings in each axis is worth doing; none is rolled up.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
