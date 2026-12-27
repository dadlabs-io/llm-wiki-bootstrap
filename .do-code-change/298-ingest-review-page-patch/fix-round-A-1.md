# Fix round A-1: hand-back

## standards-1: local imports the module top already covers are gone from wiki-cycle's check.py
Refactor, no new branch.
Search: `^\s+(import |from [\w.]+ import )` over `tests/skills/wiki-cycle/check.py` and
`tests/skills/wiki-promote/check.py` (none indented in the second), read against the two files' top import blocks.
Sites (12 lines; line numbers from before the fix):
- deleted: 1227 (`datetime, timedelta`), 1478 and 1479 (`http.server`, `threading`), 1848 (`datetime`), 1867 and 1930
  (`timedelta`), 2100 and 3490 (`datetime, timedelta`)
- narrowed to `from datetime import date`, not named by the review: 2267, 4016, 4566, 4597
Imports the top block does not have (`time`, `posixpath` and others) stay local.
Docs: no documented behaviour changed

## standards-2: one helper compares a staged entry but for its status line
Refactor, no new branch.
The case writer's edits 1 and 2 (`case-writer-round-A-1.md`), applied before this round; the diff matches its text:
`same_but_status` in `tests/skills/wiki-promote/check.py`, used by `still_staged` and `rejected`.
Docs: no documented behaviour changed

## around-1: row B's check no longer repeats the next check
One-line correction, no new branch.
The case writer's edit 3, applied before this round; the diff matches its text. The check was renamed: a search for
`both in _inbox/rejected/, neither in` over the repository found the old name in the two case-writer replies, and no
baseline.
Docs: no documented behaviour changed

## spec-2: the PENDING column header fits rows that say what ran
One-line correction, no new branch.
"Why it was not run" is now "Runs, and what is not covered". A search for the old header found no other live use
(review records and archived runs quote it). An archived ruling (246-240, spec-16) kept result pointers out of the
old column; under the new header they belong there.
Docs: `tests/skills/PENDING.md`

## risk-1: the hostile report holds backslash-escaped link, picture and tag
Test only, no new branch.
Search: `HOSTILE_REPORT` over the repository: one test file, one test. In
`test_markup_in_the_report_is_shown_as_text`: three new paragraphs; a check for each; the third https link added to the
expected anchors; the string made raw. One further check, after the name review: every element in the report is one of
the converter's own. `scripts/wiki-review-page.py` is unchanged; the new assertions passed on it, and each planted
fault (link filter off, image rule on, raw HTML on) failed its check (quoted in `implement-log.md`).
Re-frozen twice with `--unfrozen-reason` and `--green-reason`.
Docs: no documented behaviour changed

## risk-2: the CHANGELOG names the line-end case
One-line correction, no new branch.
Confirmed by a render first: `report_html` on a line ending in a backslash gave `'<p>one\\\ntwo</p>\n'`, no `<br />`.
No test was added for it.
Docs: `CHANGELOG.md`

## Checks
- `uv run ruff check` on the three changed Python files: `All checks passed!`, exit 0.
- `uv run python tests/scripts/test_review_page.py`: `150/150 passed`, exit 0.
- `uv run python tests/scripts/test_review_page_browser.py`: `123/123 passed`, exit 0.
- `uv run python tests/scripts/test_skill_runner.py`: `60/60 passed`, exit 0.
- `uv run python tests/scripts/test_wiki_cycle_nothing_outside.py`: `0 failed`, exit 0.
- `uv run python tests/scripts/test_left_undone_fixture.py`: `every check passed`, exit 0.
- `reject-check-proof.py.txt` (wiki-promote's `check()`, free): four `OK` lines, no `BAD`.
- `check-freeze.py .do-code-change/298-ingest-review-page-patch/test-freeze.json`:
  `check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason`.
- No `.pre-commit-config.yaml` at the root; `.claude/do-code-change.json` holds no `step_gates`.
- Five lines of `check.py` lost a space in the import edits; restored afterwards. Ruff and the nothing-outside test were
  run again after that; `test_left_undone_fixture.py`, the runner test and the page tests ran before it.
