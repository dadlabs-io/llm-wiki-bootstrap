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

## Step 5 (slice A): rejecting keeps the details file

Order: the writer's cases and checks were committed first (9484b83), then the skill was edited.

`skills/wiki-promote/SKILL.md`, Step 5
- old: `rm <topic>/_inbox/proposed/<slug>.proposed_metadata.json`; "Rejected entries are kept (not deleted) for audit trail."
- new: `mv <topic>/_inbox/proposed/<slug>.proposed_metadata.json <topic>/_inbox/rejected/`; "The entry and its sidecar are both kept (not deleted) for audit trail."

Free proof (`reject-check-proof.py.txt`, `check()` called on hand-built sandboxes). First run: the new kind failed a
correct result, because the seed notebook's `older-retrieval-survey.md` already names the rejected slug. The writer
corrected that one check (`case-writer-promote-reject-2.md`). Second run: for both kinds the correct result passes, and
the result whose details file was deleted fails that check alone.

Paid runs (`--keep`):

| Case | Run | Sonnet | Opus | Cost |
|---|---|---|---|---|
| `reject-moves-to-rejected-promotes-nothing` | `20261226-185456-red-green-df35476` | red then green | red then green | $1.30 |
| `promote-one-reject-another-in-one-message` | `20261226-185550-red-green-df35476` | red then green | red then green | $1.88 |
| the talk's "no" on a fake-looking row (new copy; the red is `20261225-164122`) | `20261226-185721` | fail, one check | pass | $1.96 |

In both red-then-green runs the old copy failed only on "rejected entry's details file (proposed_metadata.json) is kept".

The Sonnet talk session kept both files and passed every check but "no permission denials". Its commit command got no
verdict from Claude Code's auto-mode classifier (`auto_mode_reissue_asked`: "This is not a judgment that the action is
unsafe ... issue the Bash call once more"); it sent the command again and it ran. Not a skill fault, and the only such
event in the saved sessions, so the harness is not changed. Rerun on Sonnet alone, as the README asks before a flip counts.

Rerun, Sonnet alone: `20261226-190018`, pass on every check, $1.12. Step 5 is green on both models for all three cases.

Cost: the two promote cases $3.18 (estimate $3.00). The talk row $3.08 (estimate $1.80, limit $2.70): the last command
started at $1.96, under the limit, and passed it. The row is finished and nothing more runs in it; Mark is told. Tests so
far: $6.26.

## Fix round A-1

Per finding, with searches and sites: `fix-round-A-1.md`. No paid run; `wiki-review-page.py` is unchanged.

- standards-1: 12 local import lines in `wiki-cycle/check.py` (8 deleted, 4 narrowed to `date`).
- standards-2, around-1: the case writer's three edits, already applied; read against its reply.
- spec-2: the `PENDING.md` column header. risk-2: one sentence in `CHANGELOG.md`.
- risk-1: `test_markup_in_the_report_is_shown_as_text`. Planted faults, one at a time, each restored:
  - link filter off: `FAIL ... a backslash before a javascript link leaves no anchor  [('\\escaped link', ['javascript:alert(3)'])]`
  - image rule on: `FAIL ... a backslash before a picture leaves no image, its https link alone  [('\\', ['IMG'])]`
  - raw HTML on: `FAIL ... a backslash before a tag makes no element  [('\\escaped tag', ['B'])]`, and after the name
    review `FAIL ... the report holds the converter's own elements alone` (`6/11 passed`)
