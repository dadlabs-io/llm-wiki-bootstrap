# Verification result — 266-pdf-page-break-quotes

Fixed point 7a52a7d; branch main; small path. Verified 2026-12-03 by the architect instance (not the implementer's). Every command below was run fresh in this session, each alone; the script's last line is the exit code.

tests: PASS — four suites run fresh from the repo root, each `uv run python <file>`: `tests/scripts/test_quote_page_breaks.py` "56/56 passed"; `tests/scripts/test_quote_check.py` "40/40 passed"; `tests/scripts/test_quote_pieces.py` "11/11 passed"; `tests/scripts/test_fetch_pdf_columns.py` "4/4 passed" (ran, did not skip). No FAIL line in any. Each ran once. The plan has no `CONSTRAINTS.md` check to add.

diff-contains-fix: PASS — `git diff 7a52a7d --stat` lists all five files `plan.md` `## Scope` names: `scripts/_entry_checks.py` (38 lines changed), `tests/scripts/test_quote_page_breaks.py` (287 added), `framework-docs/wiki-frontmatter-best-practices.md` (4), `skills/wiki-update/wiki-seed/wiki-update.md` (2), `CHANGELOG.md` (8 added); the rest are `.do-code-change/266-pdf-page-break-quotes/` records. `git status --short` printed nothing: no untracked or uncommitted file, so the fix is in HEAD on main. The `git diff` of the four tracked non-test files was read: `drop_page_breaks` plus `_nearest_non_blank` added, `own_text = drop_page_breaks(own_text)` right after `split_transcriptions` in `check_quotes`, the clause in the docstring, the two docs and the CHANGELOG entry, `framework-version: 22` to `23`.

findings-addressed: PASS — `review-ledger.py query --diff-base 7a52a7d --cap 3 --ledger <dir>/review-ledger.json` (the workflow's written Pre-verify command; the checkpoints.md Pre-verify ruling explains why `--cap 3`, not `--cap 1`) printed `review-ledger: met - no open blocking item, every verdict current (1 closed, 2 non-blocking), 2 round(s)` and `review-ledger: exit 0 - met`. The one important finding (standards-1, PY9, the `read_raw_text` test discarding `check_entry_body`'s result) has verdict `addressed` in the ledger; its site re-read in `tests/scripts/test_quote_page_breaks.py:238-241`: `result = check_entry_body(...)` kept, `quote_warnings = [w for w in result["warnings"] if "quoted fragment" in w]` read after. The nit (standards-2) and the suggestion (standards-3) are `addressed`; they are not part of this layer.

frozen-tests-unmodified: PASS — `check-freeze.py .do-code-change/266-pdf-page-break-quotes/test-freeze.json` exit 0, last line `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason`; verdict line copied: "frozen-tests layer: PASS — 22 entries checked (+ 654 from earlier changes), all match or unfrozen with a reason (31 retired: deleted on purpose) (314 frozen green, each with its reason)". The project record `.do-code-change/test-freeze.json` was read beside the run's file (654 entries from earlier changes). Green-frozen entries of this change are listed with their reasons in the script's output (the guards of steps 1 to 4: each "green when written", bite proven by a planted mutant); the first 22 entries `[1]`-`[22]` are this change's. The full output (283 KB) is not pasted; it is saved at `C:/Users/mark/.claude/projects/C--github-com-llm-wiki-bootstrap/0b3ab46d-e621-4362-bbb9-864478878adc/tool-results/b3aem6sjz.txt` (session-local).

coverage: PASS — every done criterion has an `existing` test, confirmed by reading the test names in the fresh run of `test_quote_page_breaks.py` (and the lines Grep'd in `test_quote_check.py`); the two manual lines are marked manual in `plan.md` `## Testing Decisions` and their checks were run (below). No row is `proposed` or `none`; no policy shadow (the wiring is `check_quotes` itself, called by the tests; the gate, `--regate` and lint are pinned by the existing `gate:`, `regate:` and `lint:` checks of `test_quote_check.py`, which stay green).

| Step / Invariant | Rule, expected or failure | Pinning test | Status |
|---|---|---|---|
| 1 Expected | quote across the break, number before the heading: `[]` | `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading` | existing |
| 1 Failure | no heading: text returned unchanged | `drop_page_breaks_returns_a_text_with_no_heading_unchanged` | existing |
| 1 Failure | one word wrong across the break: still "worded differently" | `check_quotes_still_warns_for_a_wrong_word_across_a_page_break` | existing |
| 1 Failure | misquote through `check_entry_body` stays a warning | `check_entry_body_keeps_a_page_break_misquote_a_warning` | existing |
| 2 Expected | number after the heading: clean | `check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading` | existing |
| 2 Expected | number on both sides (213 / 13): clean | `check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides` | existing |
| 2 Expected | no number beside the heading: clean | `check_quotes_is_clean_for_a_quote_across_a_page_break_with_no_number_beside_the_heading` | existing |
| 2 Expected | 0, 1, 3 blank lines, after the heading | `drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines` | existing |
| 2 Expected | 0, 1, 3 blank lines, before the heading | `drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines` | existing |
| 2 Failure | heading first line: no crash, text intact | `drop_page_breaks_keeps_the_text_when_the_heading_is_the_first_line` | existing |
| 2 Failure | heading last line: no crash, text intact | `drop_page_breaks_keeps_the_text_when_the_heading_is_the_last_line` | existing |
| 2 Failure | CRLF raw: clean | `check_quotes_is_clean_for_a_quote_across_a_page_break_with_crlf_line_ends` | existing |
| 3 Expected | lone number not beside a heading stays in the key | `check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading` | existing |
| 3 Expected | `## Page 3 (draft)` kept | `check_quotes_still_warns_across_a_draft_page_heading` | existing |
| 3 Expected | `12a`, `- 12 -`, `iv`, `12 percent`, `3.5` kept | `check_quotes_still_warns_when_the_page_number_has_other_characters` | existing |
| 3 Failure | quote carrying the heading words still warns | `check_quotes_still_warns_for_a_quote_that_carries_the_heading_words` | existing |
| 3 Invariant | quote side unchanged | `test_quote_pieces.py` (11 checks) | existing |
| 4 Expected | transcription still ends at `## Page`; own text after it clean; slide quote keeps its one warning | `check_quotes_still_ends_a_transcription_at_a_page_heading`, `check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription` | existing |
| 4 Invariant | raw file bytes unchanged, `read_raw_text` keeps the heading | `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` | existing |
| 5 (manual) | live proof: before 1 warning, after 0, one word changed still warns | re-run below | manual, run |
| 6 (manual) | docs, CHANGELOG, `framework-version: 23` | `git diff` read above | manual, run |
| Inv: warn-only | a quote problem is a warning, never an error | `test_quote_check.py:99` `a quote problem is a warning, never an error` | existing |
| Inv: warning text | texts and labels unchanged | `gate: prints the quote warning`, `warning names the fragment`, the `kinds(...)` checks (`test_quote_check.py`) | existing |
| Inv: numbers in the raw | numbers stay in the key | `timestamps inside the raw are ignored`; ARTICLE fixture "13 points" (`test_quote_check.py:50, 62`) | existing |
| Inv: transcription split | next heading ends it | `image text: the next heading ends the transcription` (`test_quote_check.py:114`) | existing |
| Inv: existing suites green | four suites | tests layer above | existing |

Manual line step 5, re-run read-only by this verifier (the developer's scratch script, which reads the raw and `git show 7a52a7d:scripts/_entry_checks.py`, writes nothing; `uv run python <scratchpad>/live_proof.py`): output "before (7a52a7d) | correct sentence: 1 warning(s)", "before (7a52a7d) | one word changed: 1 warning(s)", "after (working tree) | correct sentence: 0 warning(s)", "after (working tree) | one word changed: 1 warning(s)", "raw sha256 unchanged: True". It matches the plan's Expected and Failure and the developer's evidence in `checkpoints.md`. Manual line step 6: the `git diff` above shows the clause in the docstring, both docs, one CHANGELOG entry (2026-12-03) and `framework-version: 23` (Decision 1 yes, Mark 2026-12-03).

bar-unmoved: PASS — `floor-guard.py --base 7a52a7d` exit 0; output "floor-guard: clean (335 added, 4 removed lines checked)", last line `floor-guard: exit 0 - clean: no move lowers the bar`.

in-scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/266-pdf-page-break-quotes` exit 0; "scope-guard: PASS - 5 touched file(s), all inside the declared scope (scripts/_entry_checks.py, tests/scripts/test_quote_page_breaks.py, framework-docs/wiki-frontmatter-best-practices.md, skills/wiki-update/wiki-seed/wiki-update.md, CHANGELOG.md)", last line `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`.

tests-bite: off — on demand by project setting (Mark, 2026-11-20); `prove_tests_bite.py --check --base 7a52a7d` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)" and "VERDICT: OFF". Beside it, not a verdict: the implement step's hand mutation pass on the changed lines (`implement-log.md`, "Hand mutation pass"): 27 mutants, 22 killed, 5 survived (M5, M8, M9, M26 recorded as equivalent; M24, a level-1 `# Transcribed from` section, ruled by the run under Mark's 2026-12-03 instruction as no handling, on the morning page).

Notes for the reader (not layer verdicts): (1) the form-feed item carried from review (`splitlines()` splits at U+000C, plan.md says "kept"; the fetcher writes `-nopgbrk`) is Unverified in review round 2 and goes to the morning page; no test covers it. (2) No fresh run was made at the fixed point, so nothing here claims how the suites stood before the change; the plan's red witnesses are recorded in the freeze file.

VERDICT: PASS
