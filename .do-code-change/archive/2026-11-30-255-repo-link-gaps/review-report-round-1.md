# Review report, round 1: 255-repo-link-gaps

Fixed point a02efca, working tree at 5a0c741. Spec source: `plan.md` and `requirements.md` in this folder. No repo CODING_STANDARDS or CONTRIBUTING file exists. The prescan was exit 0, so the Standards lens skipped review ids, round numbers, dates in Python comments and line width. Both lenses ran in the foreground (each reported as a later completion notification).

Size: 14 changed files, about 1,160 changed lines, so one part per axis.

## File table

Read depth "in part" for an existing file means every changed hunk was read plus the surrounding code; each lens states that it read the changed lines.

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_source_identity.py` | MEDIUM (new shared link rule) | 1 | in full | in full | not run |
| `scripts/wiki-update.py` | MEDIUM (new refusal gate) | 1 | in part (changed hunks 59, 994-1008, 1040-1044, 1055-1071) | in part (980-1114, changed lines) | not run |
| `scripts/wiki-fetch-pdf.py` | MEDIUM | 1 | in part (49, 233-237) | in part (225-254) | not run |
| `scripts/wiki-fetch-page.py` | MEDIUM | 1 | in part (47, 391-394) | in part (changed lines 47, 392-394) | not run |
| `scripts/wiki-fetch-youtube.py` | MEDIUM | 1 | in part (46, 257-262) | in part (changed lines 46, 259-261) | not run |
| `scripts/wiki-fetch-gmail.py` | MEDIUM | 1 | in part (80, 766-787) | in part (740-804) | not run |
| `scripts/wiki-fetch-repo.py` | MEDIUM (constants moved) | 1 | in full | in part (changed lines by grep and 200-217) | not run |
| `skills/wiki-update/fetchers.md` | LOW | 1 | in part (20-23) | in part (20-59) | not run |
| `skills/wiki-update/wiki-seed/wiki-update.md` | LOW | 1 | in part (61-64) | in part (44-65) | not run |
| `CHANGELOG.md` | LOW | 1 | in full | in part (1-20) | not run |
| `tests/skills/PENDING.md` | LOW | 1 | in part (27-28) | in part (0-30) | not run |
| `tests/skills/wiki-update/check.py` | LOW (test) | 1 | in part (760-811) | in part (768-812) | not run |
| `tests/scripts/test_link_problem.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/test_fetcher_link_checks.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/test_wiki_update_gap_words.py` | LOW | 1 | in full | in full | not run |
| `tests/scripts/replay_wiki_update_gap_words.py` | LOW | 1 | in full | in full | not run |

## Standards

- [important] `scripts/_source_identity.py:99` and `:128`, with `scripts/wiki-update.py:1004` and `:1069`: one GitHub-link decision now has two overlapping rules.
  - Quote, line 99: `GITHUB_HOST_LINK = re.compile(r"^(?P<scheme>(?:[a-z][a-z0-9+.-]*:)?//)?(?:[^/@\s]*@)?(?:www\.)?github\.com\.?(?=$|[/:?#])", re.I)`. Quote, line 128: `GITHUB_ANY_LINK = re.compile(r"^(?P<scheme>[a-z][a-z0-9+.-]+:)?(?P<slashes>[/\\]*)(?:[^/\\@\s?#]*@)?(?:www\.)?github\.com\.?(?=$|[/\\:?#])", re.I)`. Both feed `UNREADABLE_LINK`.
  - Defect (S2, S5, R3): `add_to_wiki` runs `unreadable_github_link` (line 1004) and `link_problem` (line 1069) on the same question, with dedup between them (lines 1040-1044). The naming also splits ("unreadable" versus "problem").
  - Fix: keep one GitHub-host rule and one regex. If the early check must stay before dedup, make `link_problem` the only rule and call it at line 1004.
- [suggestion] `scripts/_source_identity.py:145` and `scripts/wiki-update.py:1069`: dense compound conditions with no named intermediate (G19, G28).
  - Quote, line 145: `if "\\" in link or (scheme and (slashes != "//" or scheme != scheme.lower())) or (not scheme and slashes not in ("", "//")):`. Quote, line 1069: `if problem := link_problem(source_url_override, "--source-url") or (None if source_is_file else link_problem(source, "--source")):`.
  - Fix: name each clause (for example `upper_scheme`, `bad_slashes`), and name `source_problem` before the `or`.
- [suggestion] `scripts/wiki-fetch-repo.py:208`: `if CONTROL_CHARS.search(url.strip()):` re-implements the first test of `link_problem` on a stripped copy, although the `link_problem` docstring says "nothing is stripped" (S2).
  - Fix: call `link_problem(url, "--url")`. That changes the pinned repo-fetcher message, so the old-literal test in `test_link_problem.py` must change with it.
- [suggestion] `tests/scripts/test_wiki_update_gap_words.py:115-129`: `test_neg_accepts_overstates` and `test_neg_accepts_overstated` check the same four `OVERSTAT_FORMS` sentences (S2). Line 116 is an obscured one-liner (G16): `(neg_hit(s) or [None]) and getattr(neg_hit(s), "group", lambda i: None)(0)`.
  - Fix: keep one loop test, and write `m = neg_hit(s)` then `m and m.group(0)`.
  - Note: this file is the eval-case-writer's text saved unchanged; a change goes back through that writer.
- [suggestion] `tests/scripts/test_wiki_update_gap_words.py:96`: `lowers = re.search(r'sec_l\s*=\s*\(sec or ""\)\.lower\(\)', src) is not None` (R13). The test pins check.py's source text, not its behaviour.
  - Fix: test the lowercasing by behaviour, or drop the source-text check.
- [nit] `tests/skills/wiki-update/check.py:790-792`: "`absent`, `unlike` and `overstat\w*` moved into _NEG (task #255 Decision 5)" narrates change history (C1).
  - Fix: state the rule only: which words `_GAP_WORDS` holds, and why `only` stays out of `_NEG`.
- [nit] `tests/skills/wiki-update/check.py:778` and `:787`: `overstat\w*` is in `_NEG`, and `overstat` is in `_DOUBT` (S2).
  - Fix: keep the term in one pattern.
- [nit] `tests/scripts/test_link_problem.py:32-35` and `tests/scripts/test_fetcher_link_checks.py:31-35` copy `CONTROL_SENTENCE` and `UNREADABLE_SENTENCE` (S2).
  - Fix: one shared test helper.
- [nit] `scripts/wiki-update.py:1065-1068`: `except (OSError, ValueError): source_is_file = False` has no test (T3). No test passes an unreadable `--source`.
  - Fix: one test, or drop the try if `exists()` cannot raise here.
- [nit] `scripts/wiki-update.py:1063-1071`: a seven-line refusal block grows `add_to_wiki` inline (S13). The file already extracts `repo_fetcher_hint` for a similar block.
  - Fix: extract a named `_link_refusal(source, source_url_override)` helper.
- [nit] `tests/scripts/test_fetcher_link_checks.py:77`: `pdf.download_pdf = lambda url, temp_dir, calls=calls: calls.append(url)` replaces module-level names of the module under test (PY9). The same applies to `page.acquire_fetch_slot`, `page.render` and `youtube.download_transcript`, all restored in `finally`. The lens judged the stub to be the network boundary and would keep it.
  - Fix: none required; named for the record.
- [nit] `CHANGELOG.md:15-16`, `skills/wiki-update/fetchers.md:22` and `skills/wiki-update/wiki-seed/wiki-update.md:63`: the same refusal rule is written out three times (S2, docs).
  - Fix: the usage page and fetchers.md, and a shorter CHANGELOG entry.

Unverified:
- `tests/scripts/replay_wiki_update_gap_words.py` has no caller in the repository (Grep finds only its own docstring). Its docstring calls it a one-off replay. Whether it stays is a question for a person: delete it, or give it a caller (R26 / the no-dead-code rule). The plan names it as a test-side file of step 5, so the plan may cover it.
- Whether `unreadable_github_link` can be removed depends on the dedup order at `wiki-update.py:1040-1044`, which the lens did not trace further.

Checks made:
- The old `wiki-fetch-repo.py` `CONTROL_CHARS` class ended in the literal U+2028 U+2029 (`git grep -P` on a02efca matched), so the new escaped class holds the same members.
- Files read "in part" by the Standards lens are existing files; its read windows cover the changed hunks shown in the diff. I did not re-run those files.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every added identifier read in context |
| S2 Duplicated Code | found | `_source_identity.py:99/128`, check.py `overstat`, test helpers |
| S3 Feature Envy | clear | `link_problem` reads only its argument |
| S4 Data Clumps | clear | added call sites read |
| S5 Primitive Obsession | found | the GitHub-link rule in two places (see the first finding) |
| S6 Repeated Switches | clear | no new type or mode branch |
| S7 Shotgun Surgery | clear | Grep `link_problem`: six callers, one definition |
| S8 Divergent Change | clear | `_source_identity` keeps link identity only |
| S9 Speculative Generality | clear | no single-implementation interface added |
| S10 Message Chains | clear | added lines read |
| S11 Middle Man | clear | no forwarding wrapper |
| S12 Refused Bequest | clear | no subclass |
| G25 Magic numbers | clear | code points named in `CONTROL_CHARS` |
| F3 Flag Argument | clear | `label` is data, not a mode flag |
| R1 Answers and mutates | clear | `link_problem` is pure |
| N7/G20 Hidden side effect | clear | no writes in new functions |
| C5 Commented-out code | clear | none in added lines |
| R26 New code nothing uses | clear, one question | Grep: `link_problem`, `CONTROL_CHARS`, `CONTROL_CHAR_PROBLEM`, `UNREADABLE_LINK`, `GITHUB_ANY_LINK` all used; replay file in Unverified |
| C1 Metadata in comment | found | `check.py:790-792` |
| C2 Obsolete comment | clear | comments beside changed lines read |
| C3 Redundant comment | clear | `_source_identity.py:118-127` give rationale |
| R2 TODO with no next step | clear | no TODO in added lines |
| N2, N3, N5, N6 | clear | names read |
| R3 Two words, one concept | found | "unreadable" versus "problem" |
| S13/G30 Long Function | found | nit above |
| G34 Mixed levels | clear | `link_problem` is one level |
| S14 Long Parameter List | clear | two parameters, one defaulted |
| G19 Missing variable | found | `_source_identity.py:145` |
| G28 Condition not encapsulated | found | `wiki-update.py:1069` |
| G29 Negative conditional | clear | none |
| R4 Deep nesting | clear | max depth two |
| G31 Temporal coupling | clear | none |
| G16 Obscured intent | found | `test_wiki_update_gap_words.py:116` |
| S15 Dead Code | clear | every new import used |
| S16, G8, G17, G18, G13, S17, R5, R6, G35 | clear | module is cohesive; constants and pure functions only |
| R7 Happy path buried | clear | guard clauses at the top of each caller |
| R8 Absence sentinel | clear | `-> str \| None` declared |
| R9 Error without context | clear | sentences name the label |
| G4 Overridden safety | clear | narrow except assigns a default (see T3) |
| R10 Cleanup | clear | no resources |
| R11 Error semantics changed | clear | dedup-before-refusal order pinned by a test |
| G3 Boundary | clear | empty, None, non-string tested |
| G33, G26 | clear | none |
| G2 Surprising behaviour | clear | non-string gives None, documented |
| T1 Behaviour, no test | clear | each caller has a test in the two new files |
| T3 Trivial path untested | found | `wiki-update.py:1065-1068` |
| T5 Boundaries untested | clear | empty, None, every break character |
| T6 Neighbours | clear | first, middle, last positions tested |
| R12 Several concepts in one test | clear | one outcome per check |
| R13 Coupled to implementation | found | `test_wiki_update_gap_words.py:96` |
| R14 Not isolated | clear | tempdirs, dead proxy |
| R15 Softened assertion | clear | none |
| T4 Skipped test | clear | Grep: no skip in new tests |
| R21 Behaviour in refactor | clear | repo-fetcher move keeps the old message, pinned |
| R22 Big-bang rewrite | clear | new code only |
| R23 Failing test deleted | clear | none deleted |
| R24 Touched code worse | clear | none |
| R25 Cleanup past task | clear | none |
| PY1-PY8 | clear | no cast/Any, no async, stdlib only |
| PY9 Test passes wrong way | found (nit) | `test_fetcher_link_checks.py:77` |
| PY10 unittest or fixtures | clear | sibling `test_repo_link_forms.py` uses the same plain-function runner |
| PY11 Coverage as proof | clear | CHANGELOG cites mutations, not a percentage |

Well built: `link_problem` is one pure function that tests the link as given and returns one sentence or None. Six callers use it, and the new test files pin each sentence and each caller's exit path.

## Spec

- [nit] `skills/wiki-update/fetchers.md:22` says `wiki-fetch-repo.py` refuses "any white space" and "an upper-case scheme" with "one plain sentence, printed by the script". The repo fetcher checks only control characters.
  - **Intent:** plan.md:52 puts "`wiki-fetch-repo.py`'s own link reading" out of scope. requirements.md:55: "`wiki-fetch-repo.py` is not changed for link reading (it already fails closed on an odd spelling)."
  - **Implemented:** `scripts/wiki-fetch-repo.py:208-209` (`if CONTROL_CHARS.search(url.strip()):` then `print(f"ERROR: the URL {CONTROL_CHAR_PROBLEM}"`). A plain space falls to `scripts/wiki-fetch-repo.py:213`: `"ERROR: not a GitHub repository URL: {url} (expected ...)"`, a different sentence that prints the link text. `scripts/_source_identity.py:67` accepts `HTTPS://github.com/o/r`, and `scripts/wiki-fetch-repo.py:289` (`f"source_url: {url.strip()}"`) writes it as typed.
  - **Affected:** a reader of the fetcher docs; the doc overstates the repo fetcher's refusals. The mismatch is in the docs; the plan excludes the fetcher's link reading, so it is not a code defect against plan.md.
  - **Fix:** reword the repo-fetcher clause in `fetchers.md:22` and `skills/wiki-update/wiki-seed/wiki-update.md:63`: a control character gets the control-character sentence; any other form it cannot read gets its own "not a GitHub repository URL" message. Refusing upper-case for this writer too would be a scope decision (requirements Decision 4), not a doc fix.
- [nit] `CHANGELOG.md:16` "Newly refused:" omits two forms the plan lists as changed outcomes.
  - **Intent:** plan.md:128: "`https://github.com/o/r//x`, `/orgs/x//`, `/o/r/./`, `https://github.com//o/r/blob/main/x.md` and `https://github.com//` were pages (filed), now refused".
  - **Implemented:** `CHANGELOG.md:16` lists `https://github.com/o/r//x`, `/orgs/x//`, `https://github.com//o/r/blob/main/x.md`, `mailto:x@github.com` and any link with a plain space; `/o/r/./` and `https://github.com//` are absent. The code does refuse them (`scripts/_source_identity.py:152`).
  - **Affected:** readers of the changelog's migration note. Nothing breaks.
  - **Fix:** add `/o/r/./` and `https://github.com//` to that list.
- [nit] Per-writer control-character tests cover fewer code points than requirements Decision 10 asks for.
  - **Intent:** requirements.md:76: "one control-character test per writer (U+0085, U+2028, U+2029 and a line break)".
  - **Implemented:** `tests/scripts/test_fetcher_link_checks.py:68` (`BAD_LINKS`) uses U+2028, a space and `\n` only, and the PDF, page, YouTube and Gmail tests reuse it. `tests/scripts/test_link_problem.py:37` (`BREAKS`) covers U+0085 and U+2029, but only at the `link_problem` level.
  - **Affected:** no behaviour is untested, since all writers call the same function; the gap is against Decision 10's literal wording.
  - **Fix:** add a U+0085 and a U+2029 link (as escapes) to `BAD_LINKS`, and a `wiki-update` `--source-url` case with U+0085, so each writer test covers all four.

Unverified:
- The hand-mutation kill verdicts (`hand-mutation-result.json`, `-followup.json`) are the producer's claim; the lens did not run `hand-mutation.py`.
- The free replay output (`step5-replay-output.txt`), the eval-case-writer provenance of the `_NEG` change, and the green-reason text in `test-freeze.json` were not read. Frozen-tests-unedited is for `check-freeze.py` at verify.
- The notebook page `project/architecture/20-ingesting-a-source.md` is outside the repo and was not read.
- `wiki-update.py` `main()` (line 1406 onward) was not read, so "nothing written before the check" is verified only inside `add_to_wiki` (lines 972-1069, no write call).

Checks made:
- `UNREADABLE_LINK` against the old sentence: the diff's removed `wiki-update.py` print and the new constant carry the same text ("a link on github.com is written in a form this script cannot read as a repository link or a page. Give the repository's own https://github.com/<owner>/<name> link, or the page's own https link."), only the `Refusing: ` prefix stays in the caller. Byte identical.
- The `_GAP_WORDS` entries the lens could not place (`aren't`, `wasn't`, `weren't`, `hasn't`, `haven't`, `fail(s|ed) to`) sit on a line the diff leaves unchanged, so they predate this change.
- The repo fetcher's control-character sentence: the removed inline text and `CONTROL_CHAR_PROBLEM` read the same in the diff.

| Plan step / invariant / decision | Verdict | Search or reading behind it |
|---|---|---|
| Step 1 `link_problem` rules and filing-script refusal | clear | `_source_identity.py:120-154` read in full, matched item by item; `wiki-update.py:1063-1071`; `test_link_problem.py` |
| Step 2 repo fetcher migration | clear | Grep `CONTROL_CHARS`, `CONTROL_CHAR_PROBLEM` in `scripts/`: import at `wiki-fetch-repo.py:38`, uses at 173, 208-209, 253-254; no local class |
| Step 3 PDF, page, YouTube | clear | `wiki-fetch-pdf.py:235-237` before the mkdir; `wiki-fetch-page.py:392-394` first statement of `run`; `wiki-fetch-youtube.py:259-261` before the transcript call |
| Step 4 Gmail | clear | `wiki-fetch-gmail.py:775-780` before `_raw_for` and `wiki-list-add`; `failed += 1`; status `partial`, exit 1 |
| Step 5 `_NEG` words | clear | `check.py:778`, `:790-795`; 17 tests read; replay output unverified |
| Step 6 docs and rows | found (2 nits) | `fetchers.md:22`, `wiki-update.md:63`, `CHANGELOG.md:16`; the `PENDING.md:27` row present; INSTALL-INVENTORY row lists helper names, no edit needed |
| Step 7 hand mutation | not looked at | result files exist; kill claims unverified |
| Invariant: repo routes and refusals unchanged | clear | `wiki-update.py:994-1004` unchanged; frozen names in `test_repo_link_forms.py` |
| Invariant: unreadable and name refusals keep text and exit 2 | clear | constant at `_source_identity.py:124-125`; `wiki-update.py:1007-1008` |
| Invariant: clean link written as given | clear | `_source_identity.py:137-154` |
| Invariant: local `--source` file filed | clear | `wiki-update.py:1065-1069` and its test |
| Invariant: repo fetcher exit codes and message | clear | `wiki-fetch-repo.py:209`; the old-literal test |
| Invariant: `only` out of `_NEG` | clear | `check.py:778`; `:793-795` keeps it in `_GAP_WORDS` |
| Invariant: frozen tests unedited | not looked at | left to `check-freeze.py` at verify |
| Out of scope: tidying links | clear | `link_problem` returns a string only |
| Out of scope: queue tools, Drive, transcribe, Gmail link kind | clear | diff file list; Grep `link_problem` shows only the five writers; `wiki-fetch-gmail.py:775` email kind only |
| Out of scope: clean repo routing, repo fetcher link reading | clear | `wiki-fetch-repo.py` touched at imports, control check and message only; see the first nit |
| Out of scope: paid run, full suite | clear | no model case in the diff; PENDING row |
| Scope list | clear | every changed file is in plan.md Scope |
| Decisions 1, 2, 3, 5, 6, 7, 8 | clear | writers call the check before the first fetch or write; `wiki-update.py:1066-1069`; `check.py:778`; no new sentence in writers |
| Decision 4 odd GitHub spelling refused | clear for the listed writers | `_source_identity.py:141-154`; repo-fetcher route is the first nit |
| Decision 10 test layout | found (nit) | `test_fetcher_link_checks.py:68` |

Well built: one shared `link_problem` with its branches in plan order, no rewriting, and each writer checks before its first fetch or write. The tests map one-to-one to the plan's steps.

## Change risk

| File | Risk | Why |
|---|---|---|
| all 16 files | no file HIGH | the writers' edits add a refusal check before their existing external calls; no validation is removed (the repo fetcher's control-character class moved to the shared module with the same members); no auth, session, crypto, payment or migration code |

No high-risk file; the change-risk lens was not run.

## needs-a-human

None. A spec resolved, and no finding is in auth, authz, token or session handling, or a data migration. One question for a person sits under Standards Unverified: whether `replay_wiki_update_gap_words.py` stays.

## Summary

Standards: 11 findings (1 important, 4 suggestions, 6 nits); worst is the two overlapping GitHub-link rules in `_source_identity.py` and `wiki-update.py`. Spec: 3 findings (all nits); worst is `fetchers.md:22` overstating what the repo fetcher refuses. Change risk: not run. The two axes do not overlap on a finding. Both axes' findings are worth reading before the change moves on; none is rolled up.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
