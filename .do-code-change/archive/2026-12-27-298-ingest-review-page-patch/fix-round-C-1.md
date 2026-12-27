# Fix round C-1: hand-back

## standards-4: the second detector of page writes is deleted
A deletion, no new branch.
`_mode_shell_writes_page` and `_mode_builder_runs` are gone. All four kinds now ask that the page builder was not run
(`_rv_promote_runs`, which takes the script's name) and that no page file is in this run's folder (`_mode_page_disk`).
`_rv_data_write` and `_RV_WRITE_CMD`, the page-data case's detector, are unchanged.
Search for the same pattern (a command read for a write of the page): `MODE_PAGE_FILE`, `_RV_WRITE_CMD`, `_rv_data_write`,
`write_text` in `check.py`; one detector is left.
Variants:
- `review-page.html` in the run folder — test_a_page_in_any_narrow_mode_fails
- `review-page-data.txt` in the run folder — test_a_page_in_any_narrow_mode_fails
- the builder run — test_a_page_in_any_narrow_mode_fails
- the builder's help, or a command that only names it: accepted — test_a_page_in_any_narrow_mode_fails
- no run folder at all — test_a_lint_only_session_must_say_no_page_was_built
- a page file written by hand and removed again — no test: not caught, and no saved session did it
Plan: step 11 amended in place
Docs: tests/skills/PENDING.md, the #298 wiki-cycle row

## standards-5: the hand-made results are a test of the suite
New file `tests/scripts/test_wiki_cycle_narrow_modes.py`, a test only, no new branch. It adds a file, inside `## Scope`.
58 results over the four kinds; each broken one must fail the checks named beside it and no other. Before the fix 13 of its
56 results failed, each on a gap this round closes. It takes about two minutes.
Plan: step 11 amended in place
Docs: tests/skills/PENDING.md names it

## spec-3: the row says which sandboxes are gone
One-line correction, no new branch.
"the two new-copy sandboxes"; the cost is $12.57; item 12 passes on the new copy. `implement-log.md` has the same cost.
Docs: tests/skills/PENDING.md, the #298 wiki-cycle row

## Suggestions taken in the same edit
The two one-line setup functions, the hard-coded slug, the lost parse error, the zero-byte report and the `list` action
(standards), the page check for the three modes and both file names (spec), and the copied line that met "names the earlier
run" (around).

## Suggestions not taken
`_mode_publishes` stays beside `add_nothing_outside`: it also counts a refused try. The two docstrings the reviewer found
accurate: one stays, the other went with its function.

## Checks
- `test_wiki_cycle_narrow_modes.py`: 58/58.
- `rescore.py.txt` on the six paid sessions, from their kept sandboxes: every check passes, the two new ones included.
- `item12-slice-C.py.txt`: both new-copy sessions pass; both old-copy sessions fail the closing message only.
- `uv run ruff check` on both files: clean.
