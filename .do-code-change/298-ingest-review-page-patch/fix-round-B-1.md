# Fix round B-1: hand-back

## around-2: the GitHub check accepts a fetch whose first lines were cut from the output
A widened pattern in the one existing search, no new branch.
The case writer's two edits (`case-writer-round-B-1.md`), applied by `apply-blocks.py.txt`; nothing else in `check.py`
changed. The proof is now the fetcher's command with this repo's `--url`, and either `Saved raw:` or the tier rubric's end
line in what it printed.
Search for the same pattern (a check that needs one printed line a pipe can cut): `run["outputs"]` is read in three
places of `check.py`. The size rule needs `Filed:`, which wiki-update.py prints near the end; the review found it kept in
the older piped runs it opened, and all eight saved sessions of slice B hold it. The page data's check needs every line on
purpose.
Variants:
- output whole, as eight real sessions have it: accepted
- output cut by `tail -40`, as two real sessions have it (`20261126-222210` Sonnet, `20261129-161925` Opus): accepted, where the check failed them before
- the fetch that found no notebook, neither line printed: refused
- the rubric's end line printed by wiki-update.py: refused
- fetch removed, listing first, readme fetched plainly: refused, as before
Docs: no documented behaviour changed

## Checks
- `fetcher-proof.py.txt` (the check's own lines over all ten saved sessions of the case, before and after): 10 `OK`, exit 0.
- `rescore.py.txt` on the GitHub sessions of `20261225-233813`: 41/41 on both models.
- Planted copies: `repo-tail-40` passes on both models (41/41); `repo-fetch-failed`, `repo-rubric-from-update`,
  `repo-no-fetch` (both models), `repo-listing-first` and `repo-readme-after` each fail this check only.
- `uv run ruff check tests/skills/wiki-cycle/check.py`: clean.

## Left open
The suggestion about the read-whole check (standards, round B-1) is parked in `parked.md`: no saved session shows it.
