# Verification result: 268-pdf-title-match (re-verify after fix round 2)

Fixed point 08120a2. Verified at HEAD e079715, working tree clean (`git status --short` printed nothing). Verifier: architect instance, not the implementer. The previous run (HEAD d03fac5) failed bar-unmoved on two `# noqa` markers; this run re-runs every layer fresh, one command per call. No model or paid run was started.

## Layer lines

tests: PASS — `uv run python tests/scripts/test_attach_pdfs.py` exit 0, last line "56/56 passed"; the other `_samples.py` caller `uv run python tests/scripts/test_drive_files.py` exit 0, last line "21/21 passed". `tests/skills/wiki-cycle/check.py` not run: a module for the `run_skill_test.py` model runner with no entry point of its own, so it cannot run without a model session.
diff-contains-fix: PASS — `git diff 08120a2 --stat -- . ':!.do-code-change'` lists all six files the plan's Scope names (CHANGELOG.md 6, scripts/_pdf_match.py 124, scripts/wiki-triage.py 19, skills/wiki-triage/wiki-seed/wiki-triage.md 2, tests/scripts/_samples.py 36, tests/scripts/test_attach_pdfs.py 394), "6 files changed, 559 insertions(+), 22 deletions(-)"; `git status --short` is empty, so none is untracked; committed on main.
findings-addressed: PASS — `review-ledger.py query --diff-base 08120a2 --cap 3` exit 0, "review-ledger: met - no open blocking item, every verdict current (1 closed, 34 non-blocking), 3 round(s)" then "review-ledger: exit 0 - met". The one blocking item, standards-1 (important, per-file catch-all in `_pdf_match.py`), re-read once at `scripts/_pdf_match.py:141-158`: the pypdf import and `_fetcher()` sit before the `try`, and the `except` returns `Opening(None, type(exc).__name__)`, so the cause is kept as the finding asked. Round 3's findings (standards-24 and the two docs-wording items, spec-8, spec-9) are nit/suggestion, not part of this layer; the orchestrator ruled them fixed after the finish (checkpoints.md).
frozen-tests: PASS — `check-freeze.py .do-code-change/268-pdf-title-match/test-freeze.json` exit 0, "frozen-tests layer: PASS — 22 entries checked (+ 676 from earlier changes), all match or unfrozen with a reason (34 retired: deleted on purpose) (324 frozen green, each with its reason)" and "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason". No FAIL, MISMATCH or NOTE line in the output (searched). This change's entries: [3], [4], [6] retired (renames after name review); [9], [18], [19], [20], [22] unfrozen with a reason on record; frozen green with their reasons: [5] test_a_text_tie_between_two_tickets_is_listed_ambiguous, [10] test_a_ticket_taken_by_name_leaves_a_text_match_unmatched, [11] test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket, [12] test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words, [13] test_the_better_of_two_text_matches_takes_the_pdf, [14] test_a_ticket_takes_one_pdf_when_two_texts_match_it, [15] test_the_opening_lines_stop_at_forty, [16] test_a_medium_pdf_attaches_without_pdftotext, [17] test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf, [21] test_the_later_pages_stop_at_thirty.
coverage: PASS — every plan criterion maps to an `existing` test, confirmed by reading the test names against this run's 56 PASS lines (table below); step 5's two criteria are `manual` per `## Testing Decisions`.
bar-unmoved: PASS — `floor-guard.py --base 08120a2` exit 0, "floor-guard: clean (559 added, 22 removed lines checked)" and "floor-guard: exit 0 - clean: no move lowers the bar". Beside it: `Grep noqa` over `scripts/_pdf_match.py` finds none; `tests/scripts/test_attach_pdfs.py:31-32` now read `from _samples import tiny_pdf  # noqa: E402` (the original line, unchanged) and `from _samples import lines_pdf` on its own line, which is why the guard no longer sees a new suppression. Both of last run's violations are gone.
in-scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/268-pdf-title-match` exit 0, "scope-guard: PASS - 6 touched file(s), all inside the declared scope (scripts/_pdf_match.py, scripts/wiki-triage.py, tests/scripts/test_attach_pdfs.py, tests/scripts/_samples.py, skills/wiki-triage/wiki-seed/wiki-triage.md, CHANGELOG.md)" then "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"; no `[no-match]` warning.
tests-bite: off — on demand by project setting (Mark, 2026-11-20): `prove_tests_bite.py --check --base 08120a2` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)" then "VERDICT: OFF". Beside it, as the project's scope clause asks: implement-log.md records a hand mutation pass on the changed `scripts/` lines (run 2: 11 mutants, 7 killed, 4 equivalent survivors M6, M14, M16, M22 with reasons), the implementer's record, read and not re-run here. Fix round 2 changed one comment line in `_pdf_match.py` and docs wording only, so that record still covers the code.

## Coverage map

| Plan row | Rule / behaviour | Test that pins it | Status |
|---|---|---|---|
| Step 1 Expected | `Medium.pdf` attaches by page-1 title: output line, summary `attached: 1`, `raw_path` set, source URL kept, raw holds the title, PDF leaves bucket | `test_medium_pdf_attaches_by_its_page_one_title` (4 checks) | existing |
| Step 1 Expected | same for the split-title fixture | `test_split_title_medium_pdf_attaches_by_its_page_one_title` (4 checks) | existing |
| Step 1 Expected | `--dry-run`: `would attach:`, no raw, no `raw_path`, PDF stays | `test_dry_run_reports_the_text_match_without_writing` (3 checks, byte-for-byte notebook compare) | existing |
| Step 1 Invariant | route-1 and matcher-alone checks stay green unedited | the 18 earlier checks, all PASS in this run; the diff stat shows no deletion in `test_attach_pdfs.py` (394 insertions, no minus) | existing |
| Step 2 Expected | right ticket takes the PDF, wrong ticket sharing four tag words gets no `raw_path` | `test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf` | existing |
| Step 2 Failures | only the wrong ticket waiting: unmatched, PDF stays, no raw, no `raw_path` (first fixture) | `test_tag_only_overlap_leaves_the_pdf_unmatched` | existing |
| Step 2 Failures | same for the second fixture's tags | `test_tag_only_overlap_leaves_the_split_title_pdf_unmatched` | existing |
| Step 2 Invariant | 3-word floor and stop list unchanged | existing "one shared word that is not a whole URL segment matches nothing" | existing |
| Step 3 Expected | a ticket the name pass took is not offered; name-matched PDF attached, `Medium.pdf` unmatched | `test_a_ticket_taken_by_name_leaves_a_text_match_unmatched` | existing |
| Step 3 Failures (a) | name-ambiguous PDF stays ambiguous though its text names one ticket; neither ticket touched | `test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket` | existing |
| Step 3 Failures (b) | text tie between two tickets is ambiguous; neither touched | `test_a_text_tie_between_two_tickets_is_listed_ambiguous` | existing |
| Step 3 Failures (c) | in (a), (b) and the unmatched case, `raw/` holds no new file and the PDF stays | the second check of each of the three tests above | existing |
| Step 4 Expected | unrelated readable PDF, 4 waiting tickets: line starts `unmatched: <file>: no waiting ticket shares its title`, has `PDF text read`, `compared with 4 waiting tickets`, `closest: <path> shares 1 word`; summary keeps its form | `test_unmatched_line_reports_the_tickets_compared_with_the_closest` (3 checks) | existing |
| Step 4 Expected | the wrong-ticket-only case names the closest with its count | `test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words` | existing |
| Step 4 Failures | garbage bytes named `Medium.pdf`: unmatched, `PDF text could not be read`, exit 0, nothing written, file stays | `test_an_unreadable_pdf_is_listed_with_that_reason` (2 checks) | existing |
| Step 4 Failures | the error's type name follows the reason for a damaged file | `test_an_unreadable_pdf_line_names_the_error_type` | existing |
| Step 4 Failures | no waiting tickets: `compared with 0 waiting tickets`, `no closest ticket` | `test_no_waiting_tickets_reads_no_closest_ticket` | existing |
| Step 4 Invariant | existing "unmatched" and file-name checks stay green | existing check "an unrelated PDF is listed as unmatched and left where it is" | existing |
| Step 5 Expected | usage page paragraph and CHANGELOG row read against step 4's line | none; `## Testing Decisions` marks it `manual: step 5` | manual |
| Step 5 | nothing installed; deployment held for task #269 | none; `manual: step 5` in Testing Decisions | manual |
| Invariant: `match()` signature and result unchanged, Drive caller | matcher-alone checks and the five "Drive:" checks, unedited | `pm.match([...])` checks and "Drive:" checks in `test_attach_pdfs.py`; `test_drive_files.py` 21/21 | existing |
| Invariant: unmatched and ambiguous are listed, never guessed | | "two equally good tickets: ... ambiguous" and "an unrelated PDF is listed as unmatched" | existing |
| Invariant: one shared common word matches nothing | | "one shared word that is not a whole URL segment matches nothing" | existing |
| Invariant: a ticket with its raw is never a candidate | | "a ticket that already has its raw is never a candidate" | existing |
| Invariant: attached PDF leaves bucket with its copy; second run attaches nothing twice | | "an attached PDF leaves the bucket (its copy is kept beside the raw)", "a second run attaches nothing twice" | existing |
| Invariant: reading writes nothing | | step 3 Failures (c) tests and the dry-run byte compare | existing |

Manual note for step 5: the check named by Testing Decisions is a read of the usage-page paragraph and the CHANGELOG row against step 4's printed line. Round 3 read both (spec-6 and spec-7 confirmed fixed; the remaining "failed to open" wording is a non-blocking suggestion, ruled to a docs-only commit after the finish).

## Notes beside the layers

- Both of the previous run's bar-unmoved violations are cleared in the committed tree (fix round 2, commit 4ecad61): no `noqa` in `_pdf_match.py`, the `tiny_pdf` import line restored unchanged. A reader should know the fix round was the second, so the small path moved to full (checkpoints.md, "Size: full — second fix round"); rounds spent count toward the ceiling of 3 and the ledger shows 3 rounds, with no open blocking item.
- Open, non-blocking (ledger): 34 items, among them round 3's docs-wording nits and `plan.md` spec-4 (verdict left `open` only because `.do-code-change/` is outside the ledger's diff). None is a layer.

VERDICT: PASS
