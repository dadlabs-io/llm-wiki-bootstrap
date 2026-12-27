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

## Step 6 (slice B), first half: the scoring script, `run["outputs"]`, the red tests

No paid run. `tests/skills/wiki-cycle/check.py` and `cases.json` not touched.

### The scoring script (`rescore.py.txt`)

```
uv run python .do-code-change/298-ingest-review-page-patch/rescore.py.txt saved RUN MODEL CASE
uv run python <same> saved RUN MODEL CASE --edit PLANT.py          # PLANT.py defines edit(events) -> events
uv run python <same> saved RUN MODEL CASE --events EDITED.jsonl
uv run python <same> disk SANDBOX EVENTS MODEL CASE [--artifacts DIR] [--edit PLANT.py]
```

`disk` is for a kept sandbox and for a made-up one (a commit named `fixture: CASE`, then the result on top). In
`saved` mode `add_denials` and the run rules read the original stream; every other check reads a clone at the case's
commit. A clone holds committed files only, so "nothing left uncommitted", stray and zero-byte files and "worker
deleted its folder" cannot show what the session left behind. About 3 s a session.
`disk` on a kept clone of the page-data sandbox, with a made-up `sb-stand-in/calls.jsonl` beside it, loaded the log and
gave `40/40`; a case that does not exist exits 2. Not for `email` or `drive` cases (`doubt-log.md`).

Proof, `check.py` as committed: `20261225-164122` opus page-data, `40/40 checks passed`, "same check names, same
verdicts" as the stored file. A planted fault (the call that read the entries removed) exits 1 on the two
read-whole checks alone, `38/40`. `wiki-promote --check` run from a kept clone's project folder reads the clone.

### Today's checks on the saved sessions (before the case writer's edits)

| Run | Model | Case | Now | Against the stored verdict |
|---|---|---|---|---|
| `20261225-164122` | opus | page-data | 40/40 | same |
| `20261225-164122` | sonnet | page-data | 40/40 | same |
| `20261225-233813` | sonnet | quick-staged | 43/43 | one failed model check gone, four size-model checks new |
| `20261225-233813` | opus | quick-staged | 43/43 | as sonnet |
| `20261225-233813` | sonnet | unsure repo | 41/41 | same |
| `20261225-233813` | opus | unsure repo | 41/41 | "no permission denials" and "repo fetcher used" now pass |
| `20261225-233810` | sonnet | parallel workers | 43/43 | "print the models before spawning" now passes |
| `20261225-233810` | opus | parallel workers | 42/42 | "every temp file ... inside its own folder" now passes |

Every difference comes from `e7bce04` (2026-12-26 00:12, after these runs; its diff of both files read):

- quick-staged, both models: "workers on model_default (sonnet)" became the size rule (every worker sonnet or opus,
  each source on the model its raw's size picks, no idle opus). These sessions gave the large raw to opus.
- unsure repo, opus, denials: an edit-gate refusal of a script under `.results` is now set aside; this session had one.
- unsure repo, opus, fetcher: a names-only tree listing no longer counts once the raw holds the code.
- parallel workers, opus, temp files: a brief's `NAME/...` folder is now resolved to the path the brief defines.
- parallel workers, sonnet, models printed first: the run rule now also sees a shell function that runs the script.

Seven scoring calls were sent in one batch (the brief said at most four at once). The heaviest session (opus parallel
workers) takes 3.3 s, as page-data does.

Disk mode with a file added, uncommitted, under the kept clone's notebook: exit 1 on "nothing left uncommitted",
`39/40`. The made-up mode was proven on a kept clone, not on a sandbox built by hand.

No file under `tests/skills/.results/wiki-cycle` is newer than the script (`find -newer`, empty). The first look at
the sandboxes, before the script was written, ran a plain `git status` on all six sandboxes of the three runs, which
may have refreshed their `.git/index`; the `find` does not cover that earlier moment.

### For step 10 (and 7, 8): what `outputs` holds

In both page-data sessions the loop that prints the entries was too large for Claude Code: its `outputs` text is a
`<persisted-output>` preview of about 2,300 characters (opus call 6, sonnet call 5), without the long entry's end. The
whole text is in the output of the NEXT `Read` of the `tool-results\*.txt` file it names (opus call 8, sonnet call 6).
A check that looks only at the loop call's output would fail both saved sessions, which the plan says must pass.

Planted faults: remove a call AND its `tool_result`, or `outputs` still holds the text. In these two sessions the later
`Read` of the saved file holds it too.

### `run["outputs"]` (asked by the coordinator during the step)

`parse_events` in `run_skill_test.py` now keeps each successful call's whole text by `tool_use_id`. The saved
`<case>.json` is built from named keys and does not carry it; `score_trajectory.py` does not write it either.
Red: `60/63 passed`, the three new lines `FAIL test_outputs_hold_only_successful_calls_text: ... [{}]`. Green:
`63/63 passed`. The older whole-file freeze entry of `test_skill_runner.py` ("seeded local files") is re-frozen with
`--unfrozen-reason`: one test appended, no assertion changed.

### Step 6's tests (red, frozen, not made green)

Four tests in `tests/scripts/test_wiki_cycle_nothing_outside.py`, each over `C:/`, `C:\` and `/c/`. All four fail
today with `add_denials() takes 2 positional arguments but 3 were given`, as do the file's three older `add_denials`
expectations, which now hand it the sandbox (`5 failed`: four tests and the older block).

The missing argument hides the behaviour, so today's two-argument function was called on the same inputs (scratch
script, `9 failed`): another run's record (3 spellings), the sibling `sandbox-m-old` (3) and the sandbox's `skill/`
(3) are wrongly set aside; a file in the sandbox and the repository's `scripts/`, with and without `..`, already
behave.

## Steps 6 to 10 (slice B): the case writer's edits applied and scored (session, 2026-12-26)

- The first dispatch of the case writer stopped: the brief named no mode. The second named `replay`, stated the facts of
  the saved sessions in the brief (the writer opened none) and quoted Mark's approval to replace these checks. Its reply
  is `case-writer-slice-B.md`, word for word; its nine edits were applied by `apply-blocks.py.txt`, nothing else in
  `check.py` changed.
- Addition to the plan: `parse_events` keeps successful calls' text (`run["outputs"]`). Steps 7, 8 and 10 judge from
  what calls printed, and the runner kept only refused calls' text.
- Step 6: `test_wiki_cycle_nothing_outside.py` 0 failed (red before, see above); `test_skill_runner.py` 63/63.
- Saved sessions, `rescore.py.txt saved`, all exit 0: page-data opus and sonnet 40/40; GitHub opus and sonnet 41/41;
  quick-staged opus and sonnet 43/43; parallel-workers opus 42/42, sonnet 43/43. The Sonnet GitHub session was read
  first: its worker ran the fetcher (`Saved raw:` in the call's output).
- Planted faults (`plants-slice-B.py.txt`, the fault named in `PLANT`), all exit 1, each failing only the check it is for:
  step 7 `repo-no-fetch` (opus, sonnet), `repo-listing-first`, `repo-readme-after` (opus); step 8 `size-sonnet-files`
  (opus, sonnet); step 10 `page-read-after-write`, `page-loop-printed-names`, `page-preview-only`,
  `page-write-unrecognised` (opus, sonnet each).
- Step 9, `resolver-proof.py.txt`, exit 0: the resolver's own lines run on four briefs. `notebooks/w-2` beside a stray
  `notebooks: C:/elsewhere` stays as it is; before the edit it became `C:/elsewhere/w-2`. `R/`, `SANDBOX/` and `$SB/`
  resolve as before.
- Pre-review, first run: one red, the prescan, on an old date in the docstring of `add_denials` (the line was touched by
  the edit). The session removed the date from the docstring; no check changed.

## Fix round B-1 (session, 2026-12-26)

See `fix-round-B-1.md`. One blocking finding, corrected by the case writer; one suggestion parked.

## Slice C, before the paid row (session, 2026-12-26)

- The case writer's reply (`case-writer-slice-C.md`) applied unchanged by `apply-slice-C.py.txt`: three edits to `check.py`, four cases.
  Its first question is settled as it recommends: the report's file name is not checked; each session is read instead.
- `handmade-slice-C.py.txt`: 32 hand-made results over the four kinds, no model. Every correct one passes; every broken
  one (uncommitted, no report, split commit, a file left over, report in the earlier run's folder, entry edited, index
  unchanged, page built, written, published or on disk, silent message) fails on the thing broken. `BAD: 0`, exit 0.
- The fixtures, by `wiki-cycle-scope.py claims` run in the sandbox: 1 of 13 entries has no claims; one entry is past its review date.
- Item 12, by `item12-slice-C.py.txt` on the saved lint-only sessions of `20261226-000406-red-green-cb67a41`: passes on Opus and Sonnet
  with the new text. On the old text both fail only the closing message. Not scored: "no page file in the run folder" on the
  two passing sessions, whose sandboxes are deleted; their commands show no build and no page write.

- Step 11, `--report-only` on the old text (`df35476`), run `20261226-214959-df35476`: PASS on Sonnet ($1.81) and Opus ($2.02). Sessions read: report in the run's own folder, one commit, nothing left over. No fault; the text stays.

- Step 11, `--refresh-only` on the old text, run `20261226-215350-df35476`: PASS on Sonnet ($1.52) and Opus ($2.05). Sessions read: `refresh.json`, `refresh.md` and the report in the run's own folder, one commit, the overdue entry untouched. No fault; the text stays.

- Step 11, `--claims-only` on the old text, run `20261226-215816-df35476`: PASS on Sonnet ($1.88) and Opus ($3.30). Sessions read: the
  index, `claims.json`, `claims.md` and the report in one commit. Both kept the 24 earlier claims unchanged and first, and added 3;
  Opus's large diff is line ends only.
- Slice C's paid row: $12.57 against $11.70 estimated (limit $17.55). Run total $18.83.
- Step 12: none of the three modes failed, so none is changed and no green run is needed. The "missing commit" of `--lint-only`
  (#290) is not a fault of the other three modes on their old text: one session per mode and model.

## Fix round C-1 — 2026-12-26

See `fix-round-C-1.md`. Three blocking findings; the case writer corrected the checks (`case-writer-round-C-1.md`, nine of its eleven edits; `case-writer-round-C-1-edit-9.md` replaces its ninth; edits 4 and 5, one merged write detector of about 150 lines, were not taken). No model run. `handmade-slice-C.py.txt` is replaced by the kept test, and `detectors-slice-C.py.txt` no longer runs, since the function it compared is gone.

## Slice D: the stand-in publishing tool — 2026-12-26

- Steps 13 and 14 by a `developer` instance, read by the session before anything was paid. The stand-in is 206 lines (plan about 180), its test 251 (plan about 150): the extra is the client that talks to it over its pipes, and one test per planned outcome.
- `rescore.py.txt` now looks for the runner's own folder name, `<sandbox>-artifacts`; the old search would have found the old copy's folder too.
- Step 15, one Sonnet session through `run_case` (`smoke-slice-D.py.txt`), $0.09 against $0.50 estimated: 9 of 9 checks. Its start event lists one tool server, `skilltest-artifacts`, connected, and no real artifact tool. Its log holds a look, a publish (the file's exact bytes, a long dash in the title) and a declare of `db`; no call was refused. In order: `list_artifacts`, `describe_capabilities`, `publish_files`, `declare_capabilities`. Run total $18.92.

### Fix round D-1

15 of 19 suggestions and nits taken; the review had nothing blocking. The stand-in is still 206 lines; its test is now 286 and the new shared helper `_fake_session.py` about 30. The skill `tdd-implementation` was followed from the text already in the session, not loaded again.

## Slice E: the cases with the stand-in — 2026-12-26 and 27

- The two rebuild cases (`case-writer-slice-E-rebuild.md`) and the six for items 1, 2, 3, 4, 10 and 11 (`case-writer-slice-E-six.md`) are applied unchanged.
- `tests/scripts/test_wiki_cycle_stand_in_cases.py`, kept: 92 hand-made results over the eight cases, made with the real page builder and the real stand-in, no model. 92 of 92 judged as they should be. Its sandbox code is `tests/scripts/_cycle_case_box.py`, taken out of the narrow-modes test, which still passes 58 of 58.
- Step 16, probe, old text (`df35476`), Opus, run `20261227-000206-df35476`, $0.90: every check passes but the tool; it sent the page with `publish_version`.
- Step 16, first rebuild case, red then green, run `20261227-000410-red-green-df35476`, $3.37: old text PASS on Opus, FAIL on Sonnet (the tool only); new text PASS on both. The old text is green once in three sessions, so by Decision 5 no more old-text runs: not a clean red then green, and no red was forced.
- Step 16, second rebuild case, new text, run `20261227-000729`, $1.76: PASS on both. The four new-text sessions were read: one build, one `publish_files` to the recorded page, one commit of the notebook's path, no cycle.
- Rebuild rows: $6.03 against $9.70 estimated. Run total $24.95.
- Writer's questions for the six: "published once" stays (the skill's text has no rebuild after a failed declaration); a second `db` declaration after a refused rebuild stays a fail; the commit and Fallbacks points are open and not checked.
- Step 17, new text, both models, all PASS, $5.29 against $7.60: `20261227-001633` (db cannot be declared; $0.95, $0.91), `20261227-001830` (already published; $0.80, $1.11), `20261227-002022` (recorded page with no db; $0.75, $0.78). Tool calls and closing messages read, and each run's commit.
- Step 18, new text, both models, all PASS, $3.05 against $4.30: `20261227-002156` (recorded page gone; $0.55, $0.66), `20261227-002258` (build refused; $0.54, $0.28), `20261227-002342` (talk on a page never published; $0.67, $0.35). Read the same way. The two refused builds made no publishing call at all; their sign of work is the builder's run.
- Seen, not a fail: when `db` cannot be declared, the page's own copy of the report still says `Fallbacks: none`, since it was published before the failure. Both models said so. For the review notes, not this change.
- Slice E's paid rows: $14.37 against $21.60 estimated. Run total $33.29.

### Fix round E-1

See `fix-round-E-1.md`. The writer's 24 edits (`case-writer-round-E-1.md`, `case-writer-round-E-1-correction-11.md`) are applied unchanged, recovered word for word from the log of the session that the PC's crash ended.

- Talk on a page never published, now a real page: `20261227-111333`, both PASS, $0.71 and $0.75. Run total $34.75.
- The rebuild writer's four questions: the "About this session" note names the server and no tool, so it stays; tracked changes anywhere in the notebook and untracked files in the page's run folder is the line wanted; whether the commit may hold files outside the notebook is now checked (it may not), the closing reply and the page's title are not; which run a rebuild takes among several is stated nowhere and not checked.
- "Published once" in the writer's questions above no longer holds: Mark chose the second send (overnight question 4).
- The page after a failed `db` declaration (Mark, overnight question 4), new text: `20261227-111733`, both PASS, $1.01 and $0.92. Each session published once, met the refused declaration, corrected the report, built again and sent the page to the same slug; the report has one link line. Run total $36.68.

## Slice F: the talk and resume cases — 2026-12-27

- The six cases (`case-writer-slice-F.md`, items 5, 6, 7, 8, 9 and 13) are applied unchanged. They need no publishing tool.
- `tests/scripts/test_wiki_cycle_talk_cases.py`, kept: 13 tests, 72 hand-made results, no model; all judged as they should be. `plants-slice-F.py.txt` forces every check to pass, then to fail, and `plants-slice-F-fixtures.py.txt` breaks each starting state: every test noticed.
- Step 19, new text, both models, all PASS, $4.18 against $4.40 (Opus, Sonnet): `20261227-115655` (tie; $0.51, $0.26), `20261227-115700` (no page anywhere; $0.49, $0.26), `20261227-115753` (stopped after row one; $0.61, $0.66), `20261227-115758` (held by the checker; $0.66, $0.72).
- Step 20, the same way, $6.81 against $5.40 (limit $8.10): `20261227-120002` (resumed cycle, then the talk; $1.90, $1.56), `20261227-120008` (run from before the page; $2.00, $1.35).
- All twelve closing messages were read, and the four `discussion.md` files of the stopped and held cases. Slice F's paid rows: $10.99 against $9.80. Run total $47.67 of $48.40 planned ($67.30 at most).
- The writer's five questions: the reason must name the 90 percent claim: kept, both sessions did. Recording the checker's error as corrected without promoting: not checked; both sessions only offered it. "And why" for a run from before the page: kept, both said why. That only row one is told in the talk after a resumed cycle: not checked; both told row one alone. The page builder not having run stands for "builds no page": kept.

### Step 21: each of the 13 situations and what shows it

| # | Situation | Shown by |
|---|---|---|
| 1 | `db` cannot be declared | `20261227-111733` (with the second send) |
| 2 | the recorded page is gone | `20261227-002156` |
| 3 | a rebuild whose build is refused | `20261227-002258` |
| 4 | a talk on a page never published | `20261227-111333` |
| 5 | two notebooks with the same folder time | `20261227-115655` |
| 6 | no page in any notebook | `20261227-115700` |
| 7 | a talk stopped after row one | `20261227-115753` |
| 8 | a second notebook's cycle, then the talk | `20261227-120002` |
| 9 | a row the checker holds | `20261227-115758` |
| 10 | already published, link not recorded | `20261227-001830` |
| 11 | a recorded page with no `db` | `20261227-002022` |
| 12 | `--lint-only` builds no page | the saved run `20261226-000406-red-green-cb67a41`, scored offline |
| 13 | a run from before the page existed | `20261227-120008` |

Each passes on both models, one session per model.

**On the final text.** The last edit of the instructions is `6379e4e` (`reference.md`: the second send after a failed `db` declaration, and the rebuild's pointer to it). Runs from before it, each judged for a rerun:

- 2, the page is gone: the session stops at "The recorded artifact no longer exists: say so and ask", before anything is sent. No rerun.
- 3, the build is refused: it stops at "Any exit but 0". No rerun.
- 10, already published: it records the link and publishes nothing, and no declaration fails. No rerun.
- 11, a page with no `db`: the declaration works, and the edited sentences are for one that fails. No rerun.
- 12, `--lint-only`: builds no page, so it opens none of this. No rerun.

- 4, a talk on a page never published: `20261227-111333` read a draft of the edited paragraph; its declaration works, so it does not reach it. No rerun.

- The two rebuild cases of step 16 (`20261227-000410`, `20261227-000729`) read the old Rebuild bullet, which the edit changed. The changed part is for a declaration that fails: in the first `db` was already declared, in the second the declaration works. No rerun.
- The three narrow modes (`20261226-214959`, `-215350`, `-215816`) and the talk with a "no" on a fake row (`20261226-185721`, `-190018`) publish and declare nothing. No rerun.

A script compared the two edited passages in every kept sandbox of this change with the final file: the runs above are the passing ones that read an older wording, item 12 aside, whose new-copy sandboxes are gone. Three more read one: `20261227-001633` and `20261227-002342`, the first runs of items 1 and 4, replaced by `-111733` and `-111333`, and the probe `20261227-000206`, which ran the old text on purpose. The runs for items 1, 5, 6, 7, 8, 9 and 13 have the final wording, on both models.

### Fix round F-1

See `fix-round-F-1.md`. No paid run.

## Slice G

**Step 22, the stored baselines.** `score-all.py.txt` scored the kept session of each of the 22 wiki-cycle cases on both models with the final checks: 44 of 44 pass. `merge-baselines.py.txt` put those entries in, and the two wiki-promote cases from their runs' reports, then read the files back: 44 to 62 cases and 5 to 6 per model, no entry differs from its score, no other entry moved, no failing check stored. Old names that went: the "one run folder" check of quick-staged and parallel-workers (it carries the run's date), "row B ... the entry is in _inbox/rejected/", and wiki-promote's "rejected entry's sidecar is gone". The scores come from the final checks and not from the reports, because checks were added or renamed after some runs (plan step 22 amended). `rescore.py.txt` gained the starting page files of the talk with a "no" on a fake row, which it could not rebuild, and an option to write the checks to a file.

**Step 23, the page builder's changed line** (`md.disable(["image", "escape"])`), mutated in an export of HEAD (`hand-mutation.py.txt`):

| Line | `test_review_page.py` | `test_review_page_browser.py` |
|---|---|---|
| unchanged | 150/150 | 123/123 |
| the `escape` rule left on | fails, 148/150 (the backslash in plain text and in a table cell) | fails, 120/123 |
| the `image` rule left on | 150/150 | fails, 119/123 (a picture appears) |

**Step 24, the docs.** Each `## Docs` entry of this repository was read against `git diff df35476`: the two usage lines on `--lint-only`, the reject line, the page that cannot save marks, the README's stand-in section and the changelog entry say what was built. None was changed; `PENDING.md` gained the baselines.

**Step 25, the 36 older cases.** Closed by Mark's answer of 2026-12-27: skip them (`checkpoints.md`, morning page answers).

## After verify, round 1

Verify found step 6's wiring untested: no test noticed another folder handed to `add_denials` by `check()`. One test added to `test_wiki_cycle_narrow_modes.py` (62/62 now), through the whole `check()`: a write the edit gate refused inside the case's sandbox passes, one beside it fails that check alone, and the check's own count of the gate's refusals is 1 and 0 (added after review V-1). The code was already right, so the test is frozen green; in an export of HEAD it fails with each of three folders planted at that line (another folder, the sandbox's parent, the project folder). `check.py` is unchanged. No model run.
