# implement-log.md — 268-pdf-title-match

Fixed point 08120a2 (HEAD at the baseline: 8ea14de, the run's plan commit). `scope-guard.py baseline` ran before the first red: `scope-guard: exit 0 - baseline captured: start the first red`. Every test command below is `uv run python tests/scripts/test_attach_pdfs.py` (the file is a script of `check(...)` calls, not pytest); the new cases are named functions called at module level so `check-freeze.py` can freeze each by name, and each check label starts with its function's name so the red command's output names it.

Baseline, before any edit: `18/18 passed`.

## Harness (before step 1's red, not production code)
`lines_pdf(pages)` in `tests/scripts/_samples.py`. Proved by a one-off in the scratchpad against both extractors before the red: pdftotext joined consecutive lines of one size into one line, so the font size changes from line to line (`8 + (n * 5) % 7`), and the pages then read back one line each by pdftotext and pypdf, with the tags verbatim on the last page; later respaced to 15 points (50 lines fit) and re-proved with a 41-line page.

## Step 1: a PDF whose name gives no words is attached by its page-1 title
Three tests written together (the three Expected bullets all go through one behaviour): `test_medium_pdf_attaches_by_its_page_one_title`, `test_split_title_medium_pdf_attaches_by_its_page_one_title`, `test_dry_run_reports_the_text_match_without_writing`. A first freeze of the third was refused (`and` in its name); renamed, then frozen.
- Red: `19/27 passed`; every new failure read `unmatched: Medium.pdf: no waiting ticket shares its title ... attached: 0, ambiguous: 0, unmatched: 1`. Each frozen with `--red-command` (exit 1 recorded).
- Green: `27/27 passed` after `_rank`, `_assign`, `match` (extracted), `_fetcher`, `opening_text`, `match_by_text` in `scripts/_pdf_match.py` and the call in `cmd_attach_pdfs`. The 18 earlier checks unedited.
- Searched before the new functions: `opening_text|match_by_text|def _rank|def _assign|first_page|page_one|extract_page` over `scripts/`: only the fetcher's `extract_page_*` (reused). new function, searched for: opening_text, match_by_text, _rank, _assign, first_page, page_one, extract_page, found none (the extractors are reused, not rewritten).

## Step 2: the tag lines cannot lift a wrong ticket
`test_tag_only_overlap_leaves_the_pdf_unmatched`, `test_tag_only_overlap_leaves_the_split_title_pdf_unmatched` (Failures), `test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf` (Expected).
- Red: `29/33 passed`; both Failures tests: `attached: Medium.pdf -> intake/llm-wiki/wrong.md`. Frozen with red witnesses. The Expected test passed on first run (ranking and the 3-word floor from step 1), frozen with `--green-reason`; the reason was corrected later (see the mutation pass: it has no bite of its own).
- Green: `33/33 passed` after the recurring-line drop (`LATER_PAGES = 30`) in `opening_text`.

## Step 3: the fallback stays inside the ruled rule
`test_a_ticket_taken_by_name_leaves_a_text_match_unmatched`, `test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket`, `test_a_text_tie_between_two_tickets_is_listed_ambiguous` (the first two under other names until name review).
- No red possible: `39/39 passed` on first run, because the `taken` seed of `_assign`, passing only the name pass's `unmatched` list, and the tie rule were written in step 1 as the plan's interface. Frozen with `--green-reason` each, bite shown by the mutation pass (M24, M27, M3). Not made red by withholding planned reuse. No production code in this step.

## Step 4: a PDF that still misses says why
`test_unmatched_line_reports_the_tickets_compared_with_the_closest` (first frozen name had `and`, refused, renamed), `test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words`, `test_an_unreadable_pdf_is_listed_with_that_reason`, `test_no_waiting_tickets_reads_no_closest_ticket`.
- Red: `41/46 passed`; the line read `unmatched: Medium.pdf: no waiting ticket shares its title` with no parenthesis. Frozen with red witnesses.
- Green: `46/46 passed` after `why` and `_closest` in `match_by_text` and the new `unmatched:` line in `cmd_attach_pdfs`.

## Step 5: docs (Trivial stakes: yes, no test)
`skills/wiki-triage/wiki-seed/wiki-triage.md` ("PDFs you saved" paragraph) and a `CHANGELOG.md` row dated 2026-12-03, "Changed (saved PDFs) (task #268)", Migration: none to run now, task #269 deploys. No `SKILL.md` edit, nothing installed.

## Doubt cycles and name review
`doubt-log.md` (two decisions, three spawns) and `name-review.md`.

## Hand mutation pass (the project's `mutation_decision.scope`: a change under `scripts/` gets one by hand, on its changed lines)
`.claude/do-code-change.json` says `"mutation": "on-demand"` (Mark, 2026-11-20): `prove_tests_bite.py` does not run on this repo (scripts/, standalone tests). The scope clause asks for a hand pass; it ran after step 4's green, in a scratch copy of `scripts/` and `tests/scripts/` (script: scratchpad `hand_mutation.py`, patterned on `archive/2026-11-20-243-framework-docs-master/hand-mutation.py.txt`; the repo was never mutated, `git status` unchanged by it). A mutant is killed when the suite exits non-zero or its last line is not `N/N passed`.
- Run 1 (46 checks): 31 mutants, baseline `46/46`. Canary M0 (not a changed line) survived, which showed the ranking order was unpinned.
- Survivors of run 1 and what was done: M0, M1 (ranking order), M5 (`taken.add`), M11, M12 (the 40-line cut), M15 (the pypdf fallback), M29 (`shares 1 word` is a prefix of `shares 1 words`) got killing tests or a tightened assertion (`test_the_better_of_two_text_matches_takes_the_pdf`, `test_a_ticket_takes_one_pdf_when_two_texts_match_it`, `test_the_opening_lines_stop_at_forty`, `test_a_medium_pdf_attaches_without_pdftotext`; step 4 test one re-frozen with a reason). M6, M14, M16, M22 equivalent (below).
- Run 2 (53 checks, the seven killers plus the four equivalents): baseline `53/53 passed`; `total 11, killed 7, survived 4`: M0, M1, M5, M11, M12, M15, M29 killed (`52/53 passed`); M6, M14, M16, M22 survived.
- Equivalent survivors, reasons: M6 (`taken` not copied in `_assign`): the only caller that passes a set builds it per call, so mutating it changes nothing anyone reads; M14 (`has_command("pdftotext")` forced false): pdftotext and pypdf return the same lines for every fixture, the choice between them is unobservable in output (the run-to-run difference only shows on a PDF where they disagree, which no fixture has); M16 (`or None` dropped): `""` and `None` are both falsy in `match_by_text`, the only caller; M22 (`if text else []` dropped): an unreadable PDF then ranks its name words, and `Medium.pdf` has none (a stop word), so the result is the same on every fixture; a PDF whose name matched is never passed to the fallback.
- Totals: run 1, 32 mutants, `killed 21, survived 11` (M0 M1 M5 M6 M11 M12 M14 M15 M16 M22 M29; the script's own final line did not print because the result file was read directly); run 2 as above. The result files are in the session scratchpad, not the repo.

## Fix round 1
Read first: `checkpoints.md` "Review round 1 and fix-round rulings" (binding), `review-findings.md`, `plan.md`. Baseline before any edit: `53/53 passed`. Left open per the ruling, untouched: standards-3 (the closest of an unreadable PDF counts its name words), standards-7 (`tiny_pdf`'s shared writer, outside Scope), standards-13 (the two near-duplicate tag-only tests). Spec Unverified (closest may name a taken ticket; name-ambiguous candidates not reserved): no change.

Behaviour changes, each red first:
- standards-1 + spec-1 (the cause kept, a broken install still raises): `test_an_unreadable_pdf_line_names_the_error_type`. Red: `53/54 passed`, the line read `(PDF text could not be read; compared with 4 waiting tickets; no closest ticket)` with no type name; frozen with the red witness (step `fix-1`). Green: `opening_text` now returns `Opening(text, error)`, the type name of the per-file exception; `Why` carries it; the triage line prints `PDF text could not be read (<TypeName>)`. The import of pypdf and `_fetcher()` stay outside the `try`, so a broken install raises. The first assertion guessed `PdfReadError`; the run showed `PdfStreamError` (name varies with the pypdf version), so the assertion takes any `pypdf.errors` class name; re-frozen with `--unfrozen-reason`. A readable PDF with no text left has no error and reads `PDF text could not be read` with no parentheses.
- standards-17 (page 31): `test_the_later_pages_stop_at_thirty` (page 30 recurrence drops the line, page 31 keeps it). No red possible, the boundary code exists; frozen with `--green-reason`; bite shown in a scratch copy of `scripts/` and `tests/scripts/`: `LATER_PAGES = 31` -> `54/56 passed` (page-31 case fails), `LATER_PAGES = 29` -> `54/56 passed` (page-30 case fails; the other failure in both runs is the error-type test, still red in the copy).

Edits with no behaviour change, and the pattern search for each:
- standards-2 (one name rebound between two readers, `noqa: E731`): two named readers `by_pdftotext`, `by_pypdf` in `opening_text`, one conditional picks. Search `lambda n:|noqa: E731` over the four change files: no site left; `scripts/wiki-triage.py:257` has a `noqa: E731` lambda that the change never touched (outside the change, not fixed).
- standards-4 (fixed-shape dict): `Why(NamedTuple)` with `read, seen, closest, shared, error`; triage reads attributes. Search `\['seen'\]|\['read'\]|\["seen"\]|\.get\("read"` over `scripts/*.py` and `tests/scripts/*.py`: no site left.
- standards-5 (unused `read=`): parameter dropped. Search `read=` over `scripts/*.py` and `tests/scripts/*.py`: no site (plan.md's signature line updated).
- standards-6: `opening_text`'s docstring names the stdout reconfigure that loading the fetcher does.
- standards-8: `first_page = 4` named once in `lines_pdf`; the Kids list, the page's Contents number and the stream lookup derive from it. Search `4 \+ 2|5 \+ 2|\(i - 5\)` over the four change files: no site left.
- standards-9: the process-history comment and the `# Step N:` labels removed from `test_attach_pdfs.py`, their explanatory text kept. Search `\bStep [0-9]` over `_pdf_match.py`, `wiki-triage.py`, `_samples.py`, `test_attach_pdfs.py`: no site left.
- standards-10: `plural(n, word)` in `wiki-triage.py`, used for `word(s)` and `waiting ticket(s)`. Search `'s' \* ` over `scripts/*.py` and `tests/scripts/*.py`: only the helper itself.
- standards-11 + spec-2: CHANGELOG says 19 cases (`grep ^def test_` count of `test_attach_pdfs.py`: 19, with this round's two).
- standards-12: `_samples.py` module docstring lists the multi-page PDF.
- standards-14: `_doc_freq(tickets)` used by `match` and `match_by_text`. Search `Counter\(w for` over the four change files: only the helper.
- standards-15: `_assign`'s local `claimed` instead of rebinding the parameter `taken`. Search for another rebound parameter in the change's new functions: none read.
- standards-16: CHANGELOG heading in the form `### <Title> (task #N)`.
- spec-3: usage page says pages 2 to 30; it also says the error's type is named when a file cannot be read.
- plan.md: Reader line, signature block and the line bullet updated in place (`read=` gone, `Why`, the error type, a broken install raises).
Design note: `Opening` and `Why` are two small `NamedTuple` types; `Why` is the ruling's standards-4, `Opening` is how the type name travels out of `opening_text`.

## Final run
`uv run python tests/scripts/test_attach_pdfs.py` -> `53/53 passed` (before fix round 1; after it: `56/56 passed`). `check-freeze.py` on this change's record (`--no-project`): `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason` (20 entries, 3 retired renames, 9 frozen green each with its reason).
No `.pre-commit-config.yaml` in the repo; no `step_gates` entry in `.claude/do-code-change.json`; no `CONSTRAINTS.md`. The python pack's `gating-python-changes` and `scaffolding-python-projects --check` were not run: `pyproject.toml` here is the scripts' dependency manifest only (no ruff, pyright or pytest tables, `package = false`), tests are standalone scripts, and `--check` writes `.artifacts/python-baseline.json` into the repo. `pypdf` (imported by `opening_text`) is already a declared dependency.
