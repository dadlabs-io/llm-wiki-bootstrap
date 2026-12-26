# Implement log: 298-ingest-review-page-patch

## Step 1 (slice A): the report keeps its backslashes

Test `test_a_windows_path_in_the_report_keeps_its_backslash` (`tests/scripts/test_review_page.py`), at the seam "the
report converter's output, in the page builder's existing script test".

Red, with `escape` on (`uv run python tests/scripts/test_review_page.py test_a_windows_path_in_the_report_keeps_its_backslash`):
`FAIL ... plain text keeps it`, `FAIL ... a table cell keeps it`, `3/5 passed`.
Change: `report_html` in `scripts/wiki-review-page.py` disables `escape` beside `image`; docstring extended.
Green: `test_review_page.py` `150/150 passed`; `test_review_page_browser.py` `119/119 passed`.

## Step 2 (slice A): the two usage lines, read against the mode text

Nothing changed here; both lines were written by the docs step.

Mode text (`skills/wiki-cycle/SKILL.md`, line 48; in the step table 8 is Report, 9 commit):
> `--lint-only` runs 0, 3, 8 and 9 (`--semantic` adds 4), so it also rebuilds the backlink blocks, folder indexes and map before it lints

`skills/wiki-cycle/wiki-seed/wiki-cycle.md`
- old (df35476): "... then runs the mechanical lint (`--semantic` adds the semantic pass). The rebuild always runs ..."
- new (e41e7bf): "... then runs the mechanical lint (`--semantic` adds the semantic pass), and ends with its report and its one commit. The rebuild always runs ..."

`wiki-seed/user-guide.md`
- old: "| `--lint-only [--semantic]` | The mechanical lint (plus the semantic pass). |"
- new: "| `--lint-only [--semantic]` | The mechanical lint (plus the semantic pass), then its report and its commit. |"

Both name the report and the commit.

## Step 3 (slice A): the #290 row of `tests/skills/PENDING.md`

Nothing changed here; the row was rewritten by the docs step.
- old third column (df35476) opened: "only the new cases run (Mark); the older cases, whose runs now also write and build a page when they ingest, wait for a full run on Mark's word. ..."
- new third column opens: "**Ran, both models:** the 17 review-page and review-talk cases, and nine of the 45 older cases. **Still waiting:** the other 36 older cases, on Mark's word ..."

Every run the row names has a folder under `tests/skills/.results/wiki-cycle/` (folder names listed only):
`20261223-030358-red-green-cb67a41`, `20261223-030938-red-green-cb67a41`, `20261224-125942-red-green-5f8d0f8`,
`20261224-144020`, `20261224-144120`, `20261224-152945`, `20261225-164122`, `20261225-233810`, `20261225-233813`,
`20261225-233816`, `20261226-000406-red-green-cb67a41`.

## Step 4 (slice A): the instructions name `publish_files`

All three edits are in `skills/wiki-cycle/reference.md`. `SKILL.md` names no publishing tool (Step 8.5 sends the
session to "Publishing the review page"), so it is unchanged.

1. Tool list, "Publishing the review page"
   - old: (`guide`, `list_artifacts`, `publish`, `declare_capabilities`, `read_declaration`, `publish_version`, `db_list`)
   - new: (`guide`, `list_artifacts`, `publish_files`, `declare_capabilities`, `read_declaration`, `db_list`)
2. Numbered item "Publish"
   - old: (the publish tool may refuse the run folder) and publish that copy as a private artifact.
   - new: (`publish_files` may refuse the run folder) and publish that copy with `publish_files` as a private artifact.
3. "Rebuild", a recorded link
   - old: `read_declaration`, then `publish_version` with `base_version` on that artifact, from a fresh scratch copy
   - new: `read_declaration`, then `publish_files` with that artifact's `slug` and `base_version`, from a fresh scratch copy

Search of `skills/wiki-cycle/` afterwards for `publish_version`, `` `publish` `` and "publish tool" (across line breaks,
any case): no match. `scripts/`, `skills/`, `wiki-seed/`, `seed/`, `templates/`, `framework-docs/` and `agents/`
searched for `publish_version` and "publish tool": no match.
