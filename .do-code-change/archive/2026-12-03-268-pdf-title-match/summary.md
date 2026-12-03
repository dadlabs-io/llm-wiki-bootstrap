# 2026-12-03 268-pdf-title-match — attach-pdfs reads a PDF's first page when its name matches nothing, and says why a file missed

## TL;DR
`wiki-triage.py attach-pdfs` now reads page 1 of a PDF the name pass left unmatched (a Chrome-saved `Medium.pdf` has no usable words in its name) and matches its opening text against the waiting tickets by the same shared-word rule; a page-1 line that recurs on pages 2 to 30 (Medium's tag list) is dropped so tags cannot lift a wrong ticket. An unmatched PDF's line now says whether its text was read, how many waiting tickets it was compared with and the closest one. The run started on the small path and moved to full on a second fix round; it ended with every verify layer PASS (tests-bite off by the project's on-demand setting) and the branch kept: the change stays on main, not installed (task #269 deploys).

## What changed
- A PDF whose name gives no words is attached by its page-1 title
- The tag lines cannot lift a wrong ticket
- The fallback stays inside the ruled rule
- A PDF that still misses says why
- The usage page and the changelog say it

New tags: `wiki-triage` (skills), added to the folder README's table.

## Why: decisions and exclusions
### Decisions
None open. The text compared is settled above (Mark: page 1's opening text, title after the furniture). One risk the plan's tests must cover: page 1's tag lines (Claude Code, AI, Programming, ...) can add words to a wrong ticket's count, the 2026-10-06 "agent" false-match risk; the 3-word and ambiguity rules are the guard, so a test needs a tag-only overlap with a second ticket. How much of page 1 is "opening text" is the plan's call within Mark's ruling (the title must be inside it for both real pages).

### Exclusions
- The Drive route (`wiki-fetch-drive-folder.py:903`) does not get the fallback. It passes a bare name, the raw is already made when it matches, and both incidents were intake folders. Its behaviour, including a call with a path that is not a file, stays exactly as today. (Reason: the card names attach-pdfs; Mark's recorded rule to keep scope tight.)
- No change to `waiting_tickets()`, `cmd_save_list`, `set_raw_path`, the 3-word threshold, the `STOP` list, or the X-handle rule. "medium" stays a stop word.
- No fix for the 2026-11-26 case (four Chrome-title names unmatched), whose cause is unknown, beyond the why line; no normalising of ticket titles (the wrappers the suggestion `...attach-pdfs-left.md` names) and no `--ticket <name> --pdf <file>` pairing option. That suggestion was accepted as task #268 with the same card but its Fix text is wider than the card; the card's change is the one built.
- No raw is written for a PDF that stays unmatched, and no ticket is touched for an ambiguous one.
- No OCR on the fallback read; a page with no extractable text is listed as unreadable.
- No change to any `SKILL.md` (wiki-triage, wiki-cycle, wiki-report): their wording stays true, and a SKILL.md change would need a paid eval run the card rules out. Only the usage page text may change.
- No new installed file (the install lists and `INSTALL-INVENTORY.md` are unchanged unless the plan adds a module).

## What the review found
Three rounds, 35 findings; one blocking (standards-1), closed; 34 non-blocking, 18 addressed and 16 left open (each marked below).

- standards-1 (important): a catch-all `except` in `opening_text` hid the cause of a failed read — addressed (the type name is kept; a broken install still raises)
- standards-2 (suggestion): one name rebound between two text readers, with an E731 lambda — addressed
- standards-3 (suggestion): an unreadable PDF's closest ticket is counted on its file name — open (plan decided it; the line still helps)
- standards-4 (suggestion): the `why` record is a fixed-shape dict read by string keys — addressed (a NamedTuple)
- standards-5 (suggestion): unused `read=` parameter on `match_by_text` — addressed
- standards-6 (suggestion): docstring says "writes nothing" but loading the fetcher reconfigures stdout — addressed
- standards-7 (suggestion): the PDF xref/trailer writer is in both `tiny_pdf` and `lines_pdf` — open (`tiny_pdf`'s callers are outside Scope; plan.md Out of Scope)
- standards-8 (suggestion): object-number arithmetic repeated in three places in `_samples.py` — addressed
- standards-9 (suggestion): process-history comment in a test pointing at a run file — addressed
- standards-10 (suggestion): inline pluralisation twice in `wiki-triage.py` — addressed
- standards-11 (suggestion): CHANGELOG case count wrong — addressed
- standards-12 (nit): `_samples.py` docstring says only "a one-page PDF" — addressed
- standards-13 (nit): two near-duplicate tag-overlap tests — open
- standards-14 (nit): the document-frequency count written in both `match` and `match_by_text` — addressed
- standards-15 (nit): a parameter rebound in `_assign` — addressed
- standards-16 (nit): CHANGELOG heading broke the entries' form — addressed
- standards-17 (nit): `LATER_PAGES = 30` boundary had no case — addressed
- spec-1 (suggestion): the plan's "any failure returns None" against a broken install that raises — addressed (plan Reader line rewritten)
- spec-2 (suggestion): CHANGELOG said 13 cases, the file has 17 — addressed
- spec-3 (nit): the usage page said "a later page", the code checks pages 2 to 30 — addressed
- standards-18 (suggestion): the error-type test accepts any pypdf error class name — open
- standards-19 (suggestion): the error-type test repeats the unreadable-PDF setup — open
- standards-20 (nit): a test-block comment describes the block by the coverage pass that produced it — open
- standards-21 (nit): the `Why` result class named by the question it answers — open
- standards-22 (nit): local `read` is a status string beside the boolean `w.read` — open
- standards-23 (nit): `seen` and `shared` are both ints in the `Why` constructor call — open
- spec-4 (suggestion): plan.md's Reader bullet gave the old return type — open in the ledger though plan.md was corrected (`.do-code-change/` is outside the ledger's diff)
- spec-5 (suggestion): the error-type test does not pin the name the run produces — open
- spec-6 (nit): CHANGELOG and usage page put the error type on every "could not be read" line — addressed
- spec-7 (nit): CHANGELOG "19 cases" mixed units with "18 earlier checks" — addressed
- standards-24 (nit): docs say "when the file itself failed to open", the code says "could not be read" — open (ruled a docs-only commit after the finish)
- standards-25 (nit): the `except` comment says only "file" though the `try` also wraps the fetcher calls — open
- standards-26 (nit): the `lines_pdf` import line has no E402 marker — open (floor-guard refuses a new silenced checker; no linter runs)
- spec-8 (suggestion): the docs' "itself failed to open" is narrower than the code — open (docs-only commit after the finish)
- spec-9 (suggestion): plan.md says a damaged file gets a type name, a file whose pages fail to extract gets none — open

Spec Unverified, recorded in checkpoints.md and not changed: the closest ticket may name one a name-matched PDF already took, and name-ambiguous candidates are not reserved; requirements hold literally.

## What was verified
tests: PASS — `uv run python tests/scripts/test_attach_pdfs.py` exit 0, last line "56/56 passed"; the other `_samples.py` caller `uv run python tests/scripts/test_drive_files.py` exit 0, last line "21/21 passed". `tests/skills/wiki-cycle/check.py` not run: a module for the `run_skill_test.py` model runner with no entry point of its own, so it cannot run without a model session.
diff-contains-fix: PASS — `git diff 08120a2 --stat -- . ':!.do-code-change'` lists all six files the plan's Scope names (CHANGELOG.md 6, scripts/_pdf_match.py 124, scripts/wiki-triage.py 19, skills/wiki-triage/wiki-seed/wiki-triage.md 2, tests/scripts/_samples.py 36, tests/scripts/test_attach_pdfs.py 394), "6 files changed, 559 insertions(+), 22 deletions(-)"; `git status --short` is empty, so none is untracked; committed on main.
findings-addressed: PASS — `review-ledger.py query --diff-base 08120a2 --cap 3` exit 0, "review-ledger: met - no open blocking item, every verdict current (1 closed, 34 non-blocking), 3 round(s)" then "review-ledger: exit 0 - met". The one blocking item, standards-1 (important, per-file catch-all in `_pdf_match.py`), re-read once at `scripts/_pdf_match.py:141-158`: the pypdf import and `_fetcher()` sit before the `try`, and the `except` returns `Opening(None, type(exc).__name__)`, so the cause is kept as the finding asked. Round 3's findings (standards-24 and the two docs-wording items, spec-8, spec-9) are nit/suggestion, not part of this layer; the orchestrator ruled them fixed after the finish (checkpoints.md).
frozen-tests: PASS — `check-freeze.py .do-code-change/268-pdf-title-match/test-freeze.json` exit 0, "frozen-tests layer: PASS — 22 entries checked (+ 676 from earlier changes), all match or unfrozen with a reason (34 retired: deleted on purpose) (324 frozen green, each with its reason)" and "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason". No FAIL, MISMATCH or NOTE line in the output (searched). This change's entries: [3], [4], [6] retired (renames after name review); [9], [18], [19], [20], [22] unfrozen with a reason on record; frozen green with their reasons: [5] test_a_text_tie_between_two_tickets_is_listed_ambiguous, [10] test_a_ticket_taken_by_name_leaves_a_text_match_unmatched, [11] test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket, [12] test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words, [13] test_the_better_of_two_text_matches_takes_the_pdf, [14] test_a_ticket_takes_one_pdf_when_two_texts_match_it, [15] test_the_opening_lines_stop_at_forty, [16] test_a_medium_pdf_attaches_without_pdftotext, [17] test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf, [21] test_the_later_pages_stop_at_thirty.
coverage: PASS — every plan criterion maps to an `existing` test, confirmed by reading the test names against this run's 56 PASS lines; step 5's two criteria are `manual` per `## Testing Decisions`.
bar-unmoved: PASS — `floor-guard.py --base 08120a2` exit 0, "floor-guard: clean (559 added, 22 removed lines checked)" and "floor-guard: exit 0 - clean: no move lowers the bar". Beside it: `Grep noqa` over `scripts/_pdf_match.py` finds none; `tests/scripts/test_attach_pdfs.py:31-32` now read `from _samples import tiny_pdf  # noqa: E402` (the original line, unchanged) and `from _samples import lines_pdf` on its own line, which is why the guard no longer sees a new suppression. Both of the first verify's violations (two new `noqa` markers, FAIL at HEAD d03fac5) are gone.
in-scope: PASS — `scope-guard.py check --artifact-dir .do-code-change/268-pdf-title-match` exit 0, "scope-guard: PASS - 6 touched file(s), all inside the declared scope" then "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"; no `[no-match]` warning.
tests-bite: off — on demand by project setting (Mark, 2026-11-20): `prove_tests_bite.py --check --base 08120a2` exit 4, "VERDICT: OFF". Beside it, implement-log.md records a hand mutation pass on the changed `scripts/` lines (run 2: 11 mutants, 7 killed, 4 equivalent survivors M6, M14, M16, M22 with reasons), the implementer's record, read and not re-run.

VERDICT: PASS (re-verify at HEAD e079715 after fix round 2; the first verify at HEAD d03fac5 was FAIL on bar-unmoved)

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-03-268-pdf-title-match/`.

- [budget.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/doubt-log.md)
- [implement-log.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/name-review.md)
- [plan.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/plan.md)
- [readonly-review.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/review-report-round-3.md)
- [run.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-12-03-268-pdf-title-match/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-03-268-pdf-title-match/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- revises: none (no earlier change record touches the matcher)
- [saved PDFs attach to their waiting intake ticket, matched by title (2026-10-06)](../decisions/saved-pdfs-attach-to-their-waiting-intake-ticket-matched-by-title-2026-10-06.md), the decision this change extends: the fallback uses the same rule and brings no rejected one back
- [20 — ingesting a source](../architecture/20-ingesting-a-source.md), the living page this change revised
