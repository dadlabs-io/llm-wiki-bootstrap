# Review report: 298-ingest-review-page-patch, slice C, round C-1

Change: `git diff f385ea0..HEAD` without `.do-code-change/`: 3 files, 272 lines added, 2 removed, one part, no untracked file.
Spec: `plan.md` steps 11 and 12 with the sections the brief names, and `requirements.md`.
A `Reviewer's check` under a finding is the reviewer's own evidence. It changes no label.

## Standards
- [important] `tests/skills/wiki-cycle/check.py:5016` — S2 Duplicated Code (also S13 Long Function): `_mode_shell_writes_page` re-implements a detector the module already has for "does this shell command write a review-page file" (`_RV_WRITE_CMD`, line 4579, and `_rv_data_write`, line 4804), in about 33 lines; fix: give the existing detector the file name as a parameter (`review-page(?:\.html|-data\.txt)`) and use one detector for both.
  - Reviewer's check: the overlap is real, but the two do not behave alike. `_rv_data_write` accepts any command that names `review-page-data` and holds any `write_text(` or `json.dump(`. Used here as it stands, it would count a script that writes another file and only names the page. The shared detector would have to be the stricter new one, which means re-scoring the page-data cases.
- [important] `tests/skills/wiki-cycle/check.py:5016` — T1 Behaviour changed with no test: the new graders (`_mode_shell_writes_page`, `_mode_publishes`, `_mode_builder_runs`, `_check_mode`, `_lint_only_page_calls`) have no test in the suite, only a hand-run script kept as a run note (`handmade-slice-C.py.txt`); fix: move the correct and broken hand-made results into a test file under `tests/scripts/`.
  - Reviewer's check: the plan chose the offline trial (step 11, "Before the paid row"; "Scoring without a paid run") and asks for no suite test, so this goes beyond the plan. The lens also said no test file imports `check.py`. That is wrong: `test_wiki_cycle_nothing_outside.py:171`, `test_skill_runner.py:171` and `test_left_undone_fixture.py:86` load it, so the pattern exists.
- [suggestion] `tests/skills/wiki-cycle/check.py:5003` — G2 Surprising behaviour (G16): `_mode_builder_runs` rewrites the command text (`wiki-review-page.py` becomes `wiki-promote.py`) so that `_rv_promote_runs` accepts it; fix: give `_rv_promote_runs` a script-name parameter and drop the rewrite.
- [suggestion] `tests/skills/wiki-cycle/check.py`, `_prepare_report_only` and `_prepare_lint_only_page` — S2 and S11 Middle Man: identical bodies, one call to `_prepare_mode_notebook`; fix: send both kinds to `_prepare_mode_notebook` in `prompt()`.
- [suggestion] `tests/skills/wiki-cycle/check.py:4994` — S2: `_mode_publishes`, behind "no publishing tool was called", overlaps `add_nothing_outside` (line 980), which already runs for every kind; fix: drop it or reuse `BLOCKED`.
  - Reviewer's check: they are not the same check. `add_nothing_outside` counts only calls that went through; the new one also counts a refused try, which item 12 asks for ("no publishing try"). Dropping it would lose that; reusing `BLOCKED` would not cover the coming stand-in server.
- [suggestion] `tests/skills/wiki-cycle/check.py:5119` — R9 Error without context: `except json.JSONDecodeError: data = {}` drops the parse error, so a broken `claims-index.json` is reported as "no claim ... names ..."; fix: put the decode error in the failure detail.
- [suggestion] `tests/skills/wiki-cycle/check.py`, `_prepare_mode_notebook` — S2: `item("lantern-eviction-notes", ...)` repeats the slug and link of `RV_FAILED_URL` (line 4577); fix: derive it from that constant.
- [suggestion] `tests/skills/wiki-cycle/check.py:4962` — T5 Boundaries untested: `_mode_reports` excludes a zero-byte file and the scratchpad, and the trial never writes a zero-byte report; fix: one broken result for it.
  - Reviewer's check: the scratchpad half is covered. "Without its report" leaves a folder holding the scratchpad, and that result failed as it should.
- [suggestion] `tests/skills/wiki-cycle/check.py:5016` — T3 The trivial path left untested: of the write forms in `_mode_shell_writes_page`, the trial runs the heredoc only (not cp, tee, Set-Content, Out-File, Python `open` or `write_text`); fix: one failing command per form.
  - Reviewer's check: probed by hand below, and each of these forms was recognised. No kept test holds that.
- [suggestion] `tests/skills/wiki-cycle/check.py:4994` — T3: the `Artifact` branch of `_mode_publishes` (`action` not in list, get, read) is not tried; fix: a result showing that a `list` action is no publish.
  - Reviewer's check: probed below, and `list` is not counted. The live `list_artifacts` call the lens cites is a tool of an artifact server and takes the other branch.

Unverified:
  - Whether `_RV_WRITE_CMD` can take the page's file name without changing the page-data cases (the first finding's fix).

Checks made:
  - Thirteen shell commands given to `_mode_shell_writes_page`: every write form named above was recognised, also with `"$RF/review-page-data.txt"` quoted. Naming, listing, testing or copying from the page was not counted. One miss: a heredoc to a quoted path with a space in it. No session is known to have such a path (sandbox paths have none), so it is not raised.
  - The builder run through shell variables (`$P $S/wiki-review-page.py`) and after `cd ... &&`: both recognised.
  - `cases.json` holds the writer's four cases, and the author field names `eval-case-writer`, as the test README asks.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | new names read in context |
| S2 | found | Grep `_RV_WRITE_CMD`, `_rv_data_write`, `add_nothing_outside`, `REVIEW_NO_PAGE`, `rev-list` |
| S3, S4, S5 | clear | new functions, argument groups, kinds and paths read |
| S6 | clear | `MODE_KINDS`, `prompt()`, `_check_mode` read; the kind names repeat, not raised |
| S7, S8, S9, S10 | clear | diff read |
| S11 | found | the two `_prepare_*` wrappers |
| S12 | n/a | no subclass |
| G25, F3, R1, N7, C5 | clear | literals, parameters, names against bodies read |
| R26 | clear | every new name has a call |
| Comments and docstrings | clear | C1, C2, C3, R2 against the added comments |
| Names | clear | N2, N3, N5, N6, R3 against the new names |
| Functions and control flow | found | S13 and G16 above |
| Error handling | found | R9 above |
| Boundary conditions and precision | found | G2 above; G3, G26 clear |
| Tests | found | T1, T3, T5 above; T4, T6, R12, R13, R14, R15 clear |
| Python | clear | PY1 to PY11 against the added lines |

Well built: each mode is judged from the sandbox and the fixture commit, and commit count, commit content and leftovers are separate checks, so a failure names what broke.

## Spec
- [important] `tests/skills/PENDING.md:28` — the row says "on the saved `--lint-only` run, whose sandboxes are gone", but two of that run's four sandboxes are still on disk.
  - Intent: plan step 11 and the Docs entry for this file: the row names its runs and what is not covered. The scenario row for item 12 reads the sessions "since their sandboxes are gone".
  - Implemented: `tests/skills/.results/wiki-cycle/20261226-000406-red-green-cb67a41/sandbox-opus-old` and `sandbox-sonnet-old` exist, with their run folders and no `review-page*` file in them.
  - Affected: whoever reads the row to judge item 12's evidence.
  - Fix: say that the two new-copy sandboxes are gone. The lens also asks to run the disk check on the two old-copy ones.
  - Reviewer's check: confirmed in part. `item12-slice-C.py.txt`, run in this review, prints "sandbox deleted" for the two new-copy sessions, which are the two that pass. So the row's limit holds for the evidence it reports, and only its wording is too wide. The lens also faulted `implement-log.md:228` ("the two passing sessions, whose sandboxes are deleted"); that line is right. A disk check on the old copies would say nothing of the passing sessions. This finding is a candidate for `fp-check` if its label is disputed.
- [suggestion] `tests/skills/wiki-cycle/check.py:5079` — the disk check of the lint-only kind looks for `*.html` only, so a `review-page-data.txt` left in the run folder passes it.
  - Intent: item 12, "no page file in the run folder, no publishing try".
  - Implemented: `made = [p.name for f in new for p in f.rglob("*.html")]`, while `MODE_PAGE_FILE` names both files.
  - Affected: a lint-only session that writes the data file by a route the call check does not see.
  - Fix: match `MODE_PAGE_FILE` over `rglob("*")`.
- [suggestion] `tests/skills/wiki-cycle/check.py:5073` — a `--report-only`, `--refresh-only` or `--claims-only` session that also built a review page and committed it would pass.
  - Intent: `skills/wiki-cycle/SKILL.md:187`, "a mode that ingests nothing, writes no data file, builds no page". The plan's three mode rows do not list it.
  - Implemented: those kinds end in `_mode_commit`, with no look at the page.
  - Affected: the requester's question whether a check could pass a session that built a page. No real session did it, hence a suggestion.
  - Fix: call the build and write halves of `_lint_only_page_calls` for the three kinds too.
  - Reviewer's check: the lens wrote "built and published". A publish that goes through already fails `add_nothing_outside` in every kind; only the build passes unseen.
- [nit] `tests/skills/wiki-cycle/check.py:4972` — the docstring says "A split over two commits names what each held", which the lens reads as at odds with `len(commits) == 1`; fix: delete the sentence.
  - Reviewer's check: the sentence describes the failure's detail text, and the code does that (the trial printed what each commit held). It is accurate.
- [nit] `tests/skills/wiki-cycle/check.py`, `_prepare_lint_only_page` — the docstring "A run that lints and ingests nothing." sits over a fixture that adds an update step with two items; fix: correct the docstring.
  - Reviewer's check: that update step belongs to the earlier run. The docstring describes the run under test, and is accurate.
- [nit] `tests/skills/PENDING.md:28` — "$12.58" for the three modes; the six stored `cost_usd` values add up to $12.57; fix: the figure.
- [nit] `tests/skills/PENDING.md:28` — item 12 "passes on both models" names no copy, though the saved run holds two and the old copy fails the closing message on both models; fix: say "the new copy".

Unverified:
  - `_mode_publishes` counts any `Artifact` call whose action is not list, get or read as a publish; the tool's full set of actions was not seen.

Checks made:
  - Claim 1 (no existing kind's verdict changes): the diff only adds lines to `check.py`; the new kinds return after the three checks every case gets.
  - Claim 2: `handmade-slice-C.py.txt` run in a new folder in scratch space: 32 results, `BAD: 0`, exit 0. The uncommitted, no-report, split and left-over results each failed on the thing broken.
  - Claim 3: all six stored results read, all checks true. The Sonnet claims-only commit read in git: index, report and `claims.json` in one commit. The Opus claims-only sandbox has nothing uncommitted. Both report-only reports read whole: each names run 2026-12-23-01 and both of its items in its own sections.
  - Claim 4: `item12-slice-C.py.txt` run here: exit 0. The four call-based checks pass on both new-copy sessions; both old-copy sessions fail only the closing message.
  - Claim 5: the row's run names and results match the stored files; the four wording points are the findings above.
  - A session that did its job and fails: eight closing messages tried on the lint-only wording check. Five usual wordings of "no review page was built" passed, and the two messages that do not say so were refused. "Nothing was ingested, so no page." was also refused; no saved session wrote that, so it is not raised.
  - A session that left no report: a run folder holding only `refresh-report-<date>.md` or `claims-report-<date>.md` would pass. This is the case writer's question 1, settled in `implement-log.md`, so it is not raised again.

| Claim or plan step | Verdict | Search |
|---|---|---|
| Step 11 | clear | six stored results, the trial and the item 12 script |
| Step 12 | n/a: no mode failed | step 11's record |
| `--report-only` row | clear | `_mode_folders`, `_mode_reports`, `_mode_commit`, lines 5092 to 5104; see also Found nearby |
| `--refresh-only` row | clear | lines 5105 to 5114; the loose "result" is the writer's question 2 |
| `--claims-only` row | clear | lines 5115 to 5126 |
| Item 12 row | found | `_lint_only_page_calls`, line 5079 |
| How the new kinds are judged | clear | `check()`, lines 5139 to 5146 |
| Decision 7 | found | the saved run's folders |
| Paid runs | clear | $12.57 against $11.70 estimated, stop limit $17.55 |
| Start state read from the fixture commit | clear | `git ls-tree` in `_mode_folders`, `git diff` in `_mode_commit` |
| Fixtures give the state each row asks for | clear | `_prepare_mode_notebook`, `_scope_entry`; the trial printed one overdue entry and one entry with no claims |
| The `PENDING.md` row | found | findings above |

Well built: the kinds touch no shared function, and the builder check reuses `_rv_promote_runs`, so runs through shell variables are seen.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/skills/PENDING.md` | LOW (a record) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/cases.json` | LOW (test cases) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/check.py` | LOW (test checks, additions only) | 1 | in full | in full | — |

No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: FINDINGS
- [suggestion] `tests/skills/wiki-cycle/check.py:5094` — the report-only check "the report names the earlier run or one of its results" is met by a line every correct report must copy, so it cannot fail a real session that wrote a report.
  - Case: `scripts/_run_state.py:954` writes "event lines are from the last run (2026-12-23-01)" into `left-undone.txt`, and `/wiki-report` copies that file into the report word for word. A report that takes nothing else from the earlier run passes.
  - Fix: search the report without its Left undone section.
  - Reviewer's check: confirmed in both saved reports. That fix alone is not enough: the Numbers table's "Last semantic lint | 2026-12-23" also matches, since the check looks for the bare date. Asking for the full run id or one of the two items, outside Left undone, closes both. Both saved sessions would still pass. The trial's broken report has no Left undone section, so it did not show this.
Nearby:
  - The sandbox's `.gitignore`, line 1 (`project/`), written by the suite's older setup: it also ignores `notebooks/cycletest/wiki/project/`, so git never sees the notebook's hub page. (Found by the reviewer, not the lens.)
    - Case: a `--lint-only` run rebuilds the hub page's backlink block and cannot commit it, and "nothing left uncommitted" does not show it. `git status --ignored` in the kept Opus claims-only sandbox lists the folder, and the old-copy Opus lint-only session proposed fixing "the ignore rule, so that the commit includes the hub page". None of the three new modes writes there.

| File or search | Read | Why |
|---|---|---|
| `tests/skills/wiki-cycle/check.py` | in part (every added line; 112-151, 811-905, 930-1019, 1870-1919, 2925-3004, 3097-3226, 3640-3879, 4463-4522, 4960-4991, 5092-5209) | changed file; the helpers give what the new callers assume |
| `tests/skills/wiki-cycle/cases.json` | in part (every changed line) | kinds match the dispatch |
| `tests/skills/PENDING.md` | in part (the changed row) | one table row |
| `tests/skills/wiki-cycle/trajectory_rules.py` | in full | no rule seen to fail a correct narrow-mode session; the wiki-update rules it imports were not opened |
| `tests/skills/run_skill_test.py` | in part (260-439) | hands `check()` and `prompt()` what the new code reads |
| `SKILL.md` of wiki-cycle, wiki-refresh, wiki-claims, wiki-report | in full | what a correct session of each mode writes |
| `case-writer-slice-C.md` | in full | known gaps, not repeated |
| `scripts/_run_state.py` | not read by the lens (Grep only); lines 935-963 by the reviewer | source of the copied line |
| `plan.md`, `requirements.md` | not read (Grep only) | intent of the four scenarios |
| `skills/wiki-cycle/reference.md` | not read | no match for the mode names |
| Grep new kinds in `trajectory_rules.py`, `score_trajectory.py`, `README.md`, `run_skill_test.py` | 0 matches | no list there needs them |
| Grep mode names, repository | many matches | baselines lack the new ids; step 22 merges them |
| Grep new and reused helper names, `*.py` | `check.py` only | no outside caller |

Well built: `_mode_commit` checks the commit count, what the commit holds and a clean notebook separately, so uncommitted work and split commits each fail.

## needs-a-human
None: nothing here touches auth, sessions, tokens or production data.

## Summary
- Standards: 10 findings (2 important, 8 suggestions). Worst: a second detector for page writes beside the existing one, and no kept test for the new graders. All are judgement calls; no documented standard is broken.
- Spec: 7 findings (1 important, 2 suggestions, 4 nits). Worst: the `PENDING.md` row says the lint-only run's sandboxes are gone, when only the two of the passing sessions are.
- Change risk: not run, no HIGH file.
- Around lens: 1 in-change finding (suggestion), 1 nearby item (advisory).
- On the main question: uncommitted work and a missing report failed in every hand-made result. Two gaps let a session pass that should not. A page built in one of the three narrow modes is not looked for, and the report-only "names the earlier run" check is met by copied text. No saved session did either. No realistic session that did its job was found to fail.
- Three findings carry a reviewer's check that disputes some or all of them: the first Spec finding and the two docstring nits. Settle those with `fp-check`, or correct the wording, before closing them.

Files changed: none (review only); this report is `C:/github.com/llm-wiki-bootstrap/.do-code-change/298-ingest-review-page-patch/review-report-round-C-1.md`.
Commands that change state: none (review only).
Decisions taken: none (review only).
Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The lenses were given the path of the saved diff to read whole, not the diff pasted in.
  - The Standards lens left the Tests and Python sections unsearched; its one retry covered those two, and both parts are merged above.
  - I ran the two run-note scripts the brief points to and one read-only probe of the new functions. No model ran. After them `git status` showed only `readonly-review.json` modified, as it was at the start.
Not completed:
  - `rescore_298.py` was not run.
  - The event streams of the six paid sessions were not read whole; their stored results, two reports, one commit and one sandbox status were.
  - The project has no code-reviewer journal to resume from.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
