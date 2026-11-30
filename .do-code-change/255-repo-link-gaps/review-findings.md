# Review report, round 2 (focused): 255-repo-link-gaps

Fixed point a02efca, working tree at 61fee97 (merge-base a02efca, no untracked files). Spec source: `plan.md` and `requirements.md` in this folder, read as amended by the plan amendment at the end of `checkpoints.md` (standards-1: `link_problem` carries the #244 unreadable-pair test as its last rule, the early call in `wiki-update.py` is gone, a link matching an existing entry gets the dedup skip before the refusal). No repo CODING_STANDARDS or CONTRIBUTING file exists. The prescan exited 0, so the Standards lens skipped review ids, round numbers and dates in Python comments, and width.

Focused round: the moved files of fix round 1 plus the sibling sites of each addressed finding (every caller of `link_problem`: `wiki-update.py`, `wiki-fetch-pdf.py`, `wiki-fetch-page.py`, `wiki-fetch-youtube.py`, `wiki-fetch-gmail.py`). Left open on purpose and not re-raised: standards-3, -7, -8, -11, -12. Mark's rule applied: no new odd link forms raised. Files the earlier round reviewed and the fix left alone (`tests/scripts/replay_wiki_update_gap_words.py`, `tests/skills/PENDING.md`) are out of this round; `scripts/wiki-fetch-repo.py` was not moved by the fix round and was read as diff only.

The lenses were spawned with `run_in_background: false`; the harness ran them in the background anyway, and each report arrived as a completion notification before this report was assembled. They ran in the foreground in intent, as asked. A narrow Spec retry ran for the three fetchers the first Spec lens had read by grep only (PDF, page, YouTube), as the retry rule asks.

Size: 1,172 changed lines over 16 files, one part per axis.

## File table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_source_identity.py` | MEDIUM (shared link rule) | 1 | in part (90-170, every changed line) | in part (88-172) | not run |
| `scripts/wiki-update.py` | MEDIUM (refusal gate, order moved) | 1 | in part (960-1075) | in part (203-224, 259-261, 629-631, 968-1082) | not run |
| `scripts/wiki-fetch-pdf.py` | MEDIUM | 1 | in full | in full (retry) | not run |
| `scripts/wiki-fetch-page.py` | MEDIUM | 1 | in full | in full (retry) | not run |
| `scripts/wiki-fetch-youtube.py` | MEDIUM | 1 | in full | in full (retry) | not run |
| `scripts/wiki-fetch-gmail.py` | MEDIUM | 1 | in full | in part (766-781) | not run |
| `scripts/wiki-fetch-repo.py` | MEDIUM (not moved this round) | 1 | not read (diff only) | in part (200-222) | not run |
| `skills/wiki-update/fetchers.md` | LOW | 1 | diff only | in part (18-25) | not run |
| `skills/wiki-update/wiki-seed/wiki-update.md` | LOW | 1 | diff only | in part (61-64) | not run |
| `CHANGELOG.md` | LOW | 1 | diff only | in part (14-16) | not run |
| `tests/skills/wiki-update/check.py` | LOW (test) | 1 | in part (diff hunks) | in part (772-796) | not run |
| `tests/scripts/test_link_problem.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/test_fetcher_link_checks.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/test_wiki_update_gap_words.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/replay_wiki_update_gap_words.py`, `tests/skills/PENDING.md` | LOW | n/a | out of round (not moved) | out of round | not run |

Files not read in full by an axis: `wiki-update.py`, `_source_identity.py` (changed lines and their context were read; the files are existing, so "in part" is the changed hunks), `wiki-fetch-repo.py` by Standards (not moved this round), `check.py` (diff hunks).

## Standards

- [suggestion] `scripts/_source_identity.py:99` and `:128` (S2): two patterns for one github.com host grammar. Line 99: `(?:www\.)?github\.com\.?(?=$|[/:?#])`. Line 128: `(?:www\.)?github\.com\.?(?=$|[/\\:?#])`. They differ only in the backslash; `unreadable_github_link` reads one and `link_problem` the other.
  - Sibling site of standards-1: the early call is gone, but the host rule is still written twice in one module.
  - Fix: one shared host pattern with the backslash and lookahead in it.
- [suggestion] `scripts/wiki-update.py:972` and `:1068`, `scripts/_source_identity.py:122` and `:124` (R3): `def link_refusal(source, source_url_override)` returns a reason sentence, not a refusal; the caller names it `problem` (`if problem := link_refusal(...)`), the same word `link_problem` returns. The constants also split: `CONTROL_CHAR_PROBLEM` against `UNREADABLE_LINK`.
  - Fix: rename `link_refusal` to a name that says it returns a problem, and `UNREADABLE_LINK` to `UNREADABLE_LINK_PROBLEM`.
- [suggestion] `scripts/wiki-update.py:976` (R9, T5): `source_problem = None if Path(source).expanduser().exists() else link_problem(source, "--source")` has no handler. The lens cites the repo's CPython 3.12.12 `Lib/pathlib.py:1402-1406`, which raises `RuntimeError("Could not determine home directory.")` for an unresolvable `~user` prefix, so `--source "~nosuchuser/x.md"` raises out of `link_refusal`; `exists()` (`pathlib.py:859-868`) does catch the NUL `ValueError`.
  - Sibling site of standards-9: removing the try/except covered NUL but not this raise path.
  - Fix: catch `RuntimeError` around `expanduser()` and add a `~nosuchuser/x.md` case to the loop at `tests/scripts/test_link_problem.py:333`.
- [nit] `scripts/wiki-fetch-pdf.py:235` and `:246` (S2): `source.startswith(("http://", "https://"))` is repeated by `is_url = source.startswith(("http://", "https://"))`.
  - Fix: compute `is_url` before the guard.
- [nit] `tests/scripts/test_link_problem.py:333` (G16, PY9): `"C:/no/such/" + chr(0x3a) + "file"` builds a `:`, not a NUL, in a loop beside a NUL test.
  - Fix: write `"\x00"` or `chr(0)`, or name the case.
- [nit] `tests/scripts/test_wiki_update_gap_words.py:42` (S1): `ALL = (S_ABSENT, ...)` is a module-scope tuple with a vague name.
  - Fix: `ALL_SENTENCES`.
- [nit] `tests/scripts/test_fetcher_link_checks.py:69` (G25, G2): `("https://github.com//o/r/x.pdf", None)`, where `None` selects the GitHub sentence at `:86`.
  - Fix: store the expected sentence in each row.

Unverified:
- Whether `--source "~nosuchuser/x"` already raised on the old path: `acquire_source` and the rest of `add_to_wiki` after `wiki-update.py:1075` were not read by this lens. (The Spec lens read `acquire_source` at `wiki-update.py:259-260`: `src_path = Path(source).expanduser().resolve()`, outside a handler too.)
- Link-kind candidates skip `link_problem` at the Gmail queue step (`wiki-fetch-gmail.py:786-788`); whether `wiki-list-add.py` refuses them was not read (the plan says the ticket is refused when it is filed).
- An existing local path with a control character is exempt (`wiki-update.py:976`) and is written as `source_url: file://...` (`wiki-fetch-pdf.py:247`): a design question for a person, not a standards finding.
- `_gap_detail` in `check.py` was not checked; `find_existing_by_url` and trailing line-break normalisation were not read.

Checks made:
- Callers of `link_problem` (Grep in `scripts/`): `wiki-update.py:975-976`, `wiki-fetch-pdf.py:235`, `wiki-fetch-page.py:392`, `wiki-fetch-youtube.py:259`, `wiki-fetch-gmail.py:775`; `unreadable_github_link` has one caller, `_source_identity.py:145`, so it is not dead.
- standards-1: fixed as to the call (no early call; the pair rule is `link_problem`'s last line); the duplicate host pattern and vocabulary split remain as the first two findings.
- standards-2: fixed (`_github_link_spelled_oddly` with named clauses at `_source_identity.py:151-156`; `link_refusal` extracted).
- standards-4 and -5: fixed (one overstat loop at `test_wiki_update_gap_words.py:110-117`; the source-text check is gone).
- standards-6: fixed (the `check.py` comment states a rule, no history).
- standards-9: fixed as specified (try/except removed, NUL test added); residual raise path is the third finding.
- standards-10: fixed (`link_refusal` at `wiki-update.py:972-977`, called at `:1068-1070`).
- Sibling call sites: message prefixes differ by script (`Refusing:`, `ERROR:`, `error:`), each in its own script's style, labels match each flag, each check runs before the topic check. Consistent.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | found (nit) | `ALL` |
| S2 Duplicated Code | found | host patterns; `is_url` |
| S3 Feature Envy | clear | new functions read their own argument |
| S4 Data Clumps | clear | `(url, label)` appears once |
| S5 Primitive Obsession | clear | link validated only in `link_problem` |
| S6 Repeated Switches | clear | http(s) branches read in context |
| S7 Shotgun Surgery | clear | one concept, one function |
| S8 Divergent Change | clear | no new responsibility |
| S9 Speculative Generality | clear | no one-implementation interface |
| S10 Message Chains | clear | none |
| S11 Middle Man | clear | none |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers | found (nit, test data) | `test_fetcher_link_checks.py:69` |
| F3 Flag Argument | clear | none added |
| R1 Answers and mutates | clear | both functions only return |
| N7 Hidden Side Effect | clear | no write in new functions |
| C5 Commented-out code | clear | diff comments read |
| R26 New code nothing uses | clear | Grep: every new name has a caller |
| Comments and docstrings (C1-C3, R2) | clear | added comments read |
| Names (N2, N3, N5, N6, R3) | found (R3) | new names against `link_problem` |
| Functions (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | found (G16 nit) | test loop at `:333` |
| Classes and modules (S16-S18, G8, G7, G17, G18, G13, R5, R6, G35, G1) | clear | no new globals |
| Error handling (R7-R11, G4) | found (R9) | `wiki-update.py:976` |
| Boundaries (G3, G33, G26, G2) | clear | empty, non-string, None handled |
| Tests (T1, T3, T4-T6, R12-R15) | found (nit) | three test files in full |
| Refactoring (R21-R25) | clear | the stated extraction |
| Python (PY1-PY11) | found (PY9 nit) | `:333`; PY10 clear |

Well built: the refusal decision lives in one function with named clauses and returns None for a clean link, and the tests pin each sentence and the write-nothing behaviour at every caller.

## Spec

- [nit] `tests/scripts/test_fetcher_link_checks.py:131`, `:175-176`, `:249`: spec-3 is only partly fixed.
  - Intent: requirements.md:76 "one control-character test per writer (U+0085, U+2028, U+2029 and a line break)".
  - Implemented: the page test (`:131`) and the YouTube test (`:175-176`) cover U+2028, U+0085, U+2029 and a space, with no line break; the Gmail test (`:249`) uses only a link holding a line break (`"https://example.org/zzbad\ntitle: x"` as the lens read it). The PDF list (`:68-69`) is complete; `test_link_problem.py:169` covers all four for `--source-url`.
  - Affected: no code path is unchecked (every writer calls `link_problem`); Decision 10's literal layout is unmet for page, YouTube and Gmail.
  - Fix: add `"\n"` to the page and YouTube lists; give the Gmail test U+0085, U+2029 and U+2028 as well (one candidate each, or a loop).
- [suggestion] `scripts/wiki-update.py:976`: `link_refusal` calls `exists()` outside any handler.
  - Intent: plan.md:26 "the `Path(text).expanduser().exists()` test `acquire_source` makes, False on `OSError` or `ValueError`".
  - Implemented: `source_problem = None if Path(source).expanduser().exists() else link_problem(source, "--source")` has no handler; `acquire_source` does `src_path = Path(source).expanduser().resolve()` then `if not src_path.exists():` (`wiki-update.py:259-260`), also without one. The new test covers NUL and an invalid name (`test_link_problem.py:325-339`), not `OSError`.
  - Affected: a `--source` whose stat raises would fail with a traceback at `:976`; the plan's "False on OSError" is not implemented. (The Standards lens cites `RuntimeError` from `expanduser()` for `~user`; whether `OSError` re-raises from `exists()` on Windows is unverified.)
  - Fix: `try: exists = Path(source).expanduser().exists()` with `except (OSError, ValueError, RuntimeError): exists = False`, plus a test; or correct plan.md:26 to the `resolve()` form.
- [nit] `skills/wiki-update/fetchers.md:22` and `skills/wiki-update/wiki-seed/wiki-update.md:63`: spec-1 is fixed in substance, but "`wiki-fetch-repo.py` refuses a control character with the control-character sentence" still overstates.
  - Intent: plan.md Decisions: the repo fetcher "strips first; its tests pin that".
  - Implemented: `scripts/wiki-fetch-repo.py:208` `if CONTROL_CHARS.search(url.strip()):` strips first, so a leading or trailing control character is not refused.
  - Affected: a reader who expects a trailing line break to be refused.
  - Fix: say "a control character inside the URL (surrounding white space is stripped first)" in both docs.

Unverified:
- A Spec retry lens (the three fetchers, read in full) raised one item labelled `important`: `scripts/wiki-fetch-pdf.py:235` and `:246` test the scheme case-sensitively (`source.startswith(("http://", "https://"))`), so `HTTPS://github.com/o/r/blob/main/x.md` skips the check, `raw/` is created (`:244`) and the run exits 1 with "PDF not found" (`:260-263`) instead of exiting 2. It is an upper-case-scheme link form in a writer, so under Mark's rule (flag bad input, do not chase every odd form) it is not counted as a finding here. It is a sibling of the `is_url` duplicate in the Standards section. Whether the plan meant "only when it is a URL" to include mixed case is not stated.
- Whether CPython `Path.exists()` re-raises an `OSError` such as access denied on Windows (the second finding depends on it): settled by running it on a path under a denied folder.
- `test_link_problem.py:247` expects a repeat with a trailing `\n` to hit the dedup skip; that depends on `find_existing_by_url` and `normalize_source_url` (`wiki-update.py:629`), not read. Tests were not run.
- The Spec retry lens did not read `wiki-update.py:975-976` or the Gmail placement (the first Spec lens did).

Checks made:
- spec-1: fixed in substance (the repo-fetcher clause matches `wiki-fetch-repo.py:208-215`); the strip-first overstatement is the third finding.
- spec-2: fixed (`CHANGELOG.md:16` now lists `/o/r/./` and `https://github.com//`).
- spec-3: not fixed fully (first finding).
- standards-1 amendment: confirmed. `wiki-update.py` no longer imports or calls `unreadable_github_link` (Grep: only `_source_identity.py:102` and `:145`); `link_problem`'s last line is `return UNREADABLE_LINK if unreadable_github_link(link) else None`; dedup (`wiki-update.py:1043-1051`) runs before `link_refusal` (`:1068`); `UNREADABLE_LINK` is byte-identical to the old sentence (`test_link_problem.py:116-117`); no link text is printed on that path.
- The new outcomes in the developer's note ("a non-URL `--source` is now checked by the pair rule"; "`github.com/o:r` refused by the PDF, page, YouTube and Gmail writers too"): plan Decision 3 and "Changed outcomes" cover a no-file `--source` that reads like a link, and the amendment puts the pair rule in `link_problem`, so it reaches every caller. The note overstates for the PDF writer: its check runs only for `http(s)` sources (`wiki-fetch-pdf.py:235`), so a scheme-less `github.com/o:r` passes it, as the plan says (URL sources only). Not a finding.
- Placement, label, exit code and prefix of the five callers match plan.md "Where each writer calls it" (retry lens: pdf `:235`, page `:392-394` with `_err` printing `error: `, YouTube `:259-261`, each before any directory, slot or fetch; Gmail `:775-780` with `failed += 1`).
- `_NEG` (`check.py:778`) adds `absent|unlike|overstat\w*`; `_GAP_WORDS` (`:793-795`) drops them and keeps `only`: matches Decision 5.

| Plan step / invariant / decision | Verdict | Search or reading |
|---|---|---|
| Step 1 `link_problem` rules, order (amended) | clear | `_source_identity.py:131-162`; pair rule last at `:145` |
| Step 1 filing-script refusal after dedup, before fetch | clear | `wiki-update.py:1043-1070` |
| Step 1 existing-file test "False on OSError or ValueError" | found (suggestion) | `wiki-update.py:976`, `:259-260` |
| Step 2 repo fetcher migration | found (nit, doc) | `wiki-fetch-repo.py:208-215` |
| Step 3 PDF, page, YouTube placement | clear | retry lens read all three in full; Grep `link_problem` |
| Step 4 Gmail | clear | `wiki-fetch-gmail.py:770-780` |
| Step 5 `_NEG` words | clear | `check.py:778`, `:793-795` |
| Step 6 docs | found (nit) | `fetchers.md:22`, `wiki-update.md:63`, `CHANGELOG.md:16` |
| Decision 10 test layout | found (nit) | `test_fetcher_link_checks.py:68,131,175,249`; `test_link_problem.py:169` |
| Invariant: unreadable sentence byte-identical, exit 2, no link text | clear | `test_link_problem.py:116-122`, `:179-192` |
| Invariant: local `--source` file filed | clear | `wiki-update.py:976`; `test_link_problem.py:229-238` |
| Invariant: `only` out of `_NEG` | clear | `check.py:778` |
| Out of scope: tidying, repo routing | clear | `link_problem` returns str or None only |

Well built: `link_problem` is one pure function with the amended rule order, and `add_to_wiki` checks after dedup and the arXiv refusal, as the amendment requires.

## Change risk

| File | Risk | Why |
|---|---|---|
| all 16 files (14 in the round) | no file HIGH | the writers add a refusal check before their external calls; the early `unreadable_github_link` branch moved into `link_problem` as its last rule, so no validation is removed (a link matching an existing entry now gets the dedup skip before the refusal, by the owner's amendment); no auth, session, crypto, payment or migration code |

No high-risk file; the change-risk lens was not run.

## needs-a-human

None. A spec resolved, and no finding is in auth, authz, token or session handling, or a data migration. Questions for a person sit under Unverified: an existing local path holding a control character is exempt from the check and written as `source_url: file://...` (Standards); whether the PDF fetcher's scheme test should be case-insensitive (Spec).

## Summary

Standards: 7 findings (3 suggestions, 4 nits); worst is the host pattern written twice in `_source_identity.py` (a leftover of standards-1), then the unhandled `expanduser()` raise path. Spec: 3 findings (1 suggestion, 2 nits); worst is `link_refusal` calling `exists()` with no handler where the plan says "False on OSError or ValueError". Of the addressed round-1 findings, the checks found standards-1, -2, -4, -5, -6, -10, spec-1 (in substance) and spec-2 fixed; standards-9 fixed as specified with a residual raise path; spec-3 not fully fixed. The two axes agree on the `exists()`/`expanduser()` error path at `wiki-update.py:976`. Change risk: not run. Acting on the findings in the two axes is worth doing before the change moves on; none is rolled up.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
