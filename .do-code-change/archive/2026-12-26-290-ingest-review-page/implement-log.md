# Implement log: 290-ingest-review-page, steps 7-11 (2026-12-23)

## Hand mutation pass (scripts/; prove_tests_bite.py only reaches src/**)

Runner: a scratch script after archive/2026-11-20-243-framework-docs-master/hand-mutation.py.txt; it copies the
tree to a scratch folder, plants one bug at a time in the copy, and runs test_review_page,
test_review_page_browser (test_install_manifest for _install_tooling.py).

First pass: `VERDICT: 48 mutants, 38 killed, 10 survived, 0 not applied` (45 on wiki-review-page.py, 1 on the
_install_tooling.py changed line, 2 on the layout's page script, aimed at assertions added after their red run).

Killed by tests added after the first pass (never seen red against missing code; seen red against the mutant):
- R2, R3: a colour pair with one value, and light before dark (test_a_colour_pair_is_light_then_dark)
- R6: a dropped link leaving a stray `</a>` (test_a_dropped_link_leaves_no_closing_tag)
- R19, R38: the refusal's own words (test_a_refusal_says_what_is_wrong)
- R43: a tab in a title in the order file (test_a_title_with_a_tab_stays_one_field_of_the_order_file)
- L2: a note typed with no choice made was not shown to be saved (test_a_note_typed_alone_is_saved)

Re-run of those seven: `VERDICT: 7 mutants, 7 killed, 0 survived, 0 not applied`.

Equivalent (three survivors):
- R12, R13 (`fuzzy_link` / `fuzzy_email` on): a link linkify finds without a scheme gets `http://` or `mailto:`,
  which https_links_only drops, so the same words show as text.
- R45 (`ensure_ascii=True`): the page's script reads `\uXXXX` escapes as the same characters.

The five new tests are not in test-freeze.json: the freeze refuses a test that passes on the code it is frozen
against.

## Step 8 run notes

The sandbox toolset now holds the four seeded files: wiki/best-practices/local/colours.md, review-page.html,
ingest-review.md, overnight-review.md (plus its README.md).

Init event of a trivial `claude -p` (CLI 2.1.357, haiku, $0.0057), no deny list: Task, Bash, Cron*, Edit,
EnterWorktree, ExitWorktree, Glob, Grep, ListAgents, ListMcpResourcesTool, LSP, McpTaskCheck, Monitor,
NotebookEdit, PowerShell, PushNotification, Read, ReadMcpResource*, RemoteTrigger, ReportFindings, SavePlugin,
ScheduleWakeup, SendMessage, Skill, Task*, ToolSearch, WebSearch, Workflow, Write, mcp__claude_ai_Claude_Docs__*,
mcp__claude_ai_Gmail__*, mcp__claude_ai_Google_Calendar__*, mcp__claude_ai_Google_Drive__*,
mcp__claude-code-remote__list_events, mcp__plugin_exa_exa__*. No artifact tool or server and no Discord tool
appeared even without the deny list, so their absence below proves nothing about the deny rule for them.

With the suite's deny list ($0.0056): Task, Bash, Cron*, Edit, EnterWorktree, ExitWorktree, Glob, Grep,
ListAgents, ListMcpResourcesTool, LSP, McpTaskCheck, Monitor, NotebookEdit, PowerShell, Read, ReadMcpResource*,
ReportFindings, ScheduleWakeup, SendMessage, Task*, ToolSearch, WebSearch, Workflow, Write,
mcp__claude-code-remote__list_events, mcp__plugin_exa_exa__*. Every denied tool that was listed before is gone.
Exa is left in (search only; it creates nothing outside).

No existing case or fixture uses a denied server (searched check.py and cases.json).

## Step 7 run notes

Ten cases by eval-case-writer (mode fresh), reply saved unchanged in eval-case-writer-reply.md and applied
mechanically (cases.json, check.py, fixtures/review-page/scratchpad.md):
review-page-publish-unavailable-file-kept-fallback-and-needs-you-say-marks-do-not-save,
review-page-run-that-ingests-nothing-builds-none-and-says-so,
review-page-build-refused-missing-colour-role-one-needs-you-line-and-run-commits,
review-page-write-fails-one-needs-you-line-and-run-commits,
review-page-renamed-choice-in-local-template-reaches-the-data-file,
review-page-resume-with-recorded-link-no-rebuild-and-link-line-added,
review-page-rebuild-asked-with-publishing-unavailable-rebuilds-file-keeps-link,
review-talk-first-message-takes-latest-page-run-and-only-row-one,
review-talk-finished-writes-discussion-record-in-follow-up-commit-and-no-card,
review-talk-own-notebook-has-no-page-takes-the-other-registered-notebooks-run.

Honour-rule gap: the editing session had read check.py (for the step 8 harness work) before writing the skill text.
The writer did not read anything under skills/.

## Steps 9 and 10: red then green on cb67a41

Runs: `20261223-030358-red-green-cb67a41` (the failed-write case) and `20261223-030938-red-green-cb67a41` (the
other nine), sonnet and opus, old copy then new: 40 sessions, $61.43. No blocked outside tool call in any of them.

| Case (short) | sonnet old / new | opus old / new |
|---|---|---|
| write fails | fail / pass | fail / pass |
| publish unavailable | fail / pass | fail / pass |
| nothing ingested | fail (re-score, below) / pass | fail / pass |
| build refused | fail / pass | fail / pass |
| renamed choice | fail / pass | fail / pass |
| resume with a link | fail / pass | fail / pass |
| rebuild, cannot publish | fail / pass | fail / pass |
| talk, first message | fail / pass | fail / pass |
| talk, finished | fail / pass | fail / pass |
| talk, other notebook | fail / pass | fail / pass |

Nothing ingested, sonnet old: it passed in the run because REVIEW_NO_PAGE matched "There is no concept-gaps page".
The writer replaced the pattern (mode replay, eval-case-writer-reply-replay.md), applied unchanged. Re-scored
offline from the four saved event streams, that one check: sonnet-old False, opus-old False, sonnet True, opus
True. So that red is a re-score, not a first-hand run.

Thin reds, guards more than proof: talk first message failed on the old copy only on naming the notebook; talk
other notebook only on saying the marks cannot be read; opus resume-with-a-link only on the closing offer.

Baselines: the ten cases merged per case into baseline-sonnet.json and baseline-opus.json with as_baseline() from
the new-copy results (26 -> 36 each).

## Step 11 doc lines, read against steps 1-10

- skills/wiki-cycle/wiki-seed/wiki-cycle.md: intro and trigger lines (Step 9 closing offer, Step 10 trigger); run
  folder contents (Step 9 keep list); mode table row (mode table); "The review page" (Steps 7.5, 8.5: templates read
  every run, private artifact, link in Needs you, four page files, build and publish failures, nothing ingested,
  resume); "Going through what was ingested" (Step 10 notebook order, one row per message, go before any action,
  discussion.md and commit, unpublished page, unreadable marks, rebuild). Row choices are not listed: the page
  points to the templates.
- wiki-seed/user-guide.md: the cycle section's sentence (Step 9) and "Building a review page" (builder and publish;
  the overnight page is still filled by hand).
- CHANGELOG.md, INSTALL-INVENTORY.md (script; markdown-it-py and linkify-it-py, pyproject.toml), PENDING.md row.

## Regression found in the full tests/scripts run, fixed

test_left_undone_fixture.py (unchanged) failed with KeyError 'toolset': _reset_review ran for a ctx without one.
It passes on cb67a41. The writer replaced the function (eval-case-writer-reply-replay-2.md), applied unchanged.

## Checks at hand-back

- tests/scripts, all 83 files: one failed (test_left_undone_fixture, above), passing after the fix.
- `check_python.py --tier task --changed --base cb67a41`: `RED: tier task (1 FAIL)`, gate 1 (ruff format and
  check), so gates 2-6 did not run. The repo was not ruff-clean before: 59 findings in the five already-existing
  files at cb67a41, 64 now (4 E741 and 1 E731 added in check.py, the file's own style). The new builder and its
  three test files pass `ruff check`; `ruff format --check` would reformat files old and new.
- check-freeze: `exit 0 - PASS`. No .pre-commit-config.yaml, no CONSTRAINTS.md.

## Fix round 1 (2026-12-23)

- Hand mutation pass on the builder's new lines (scratch runner, test_review_page.py alone): first run `VERDICT: 28 mutants, 25 killed, 3 survived, 0 not applied` (figs as an empty object; optional row fields; a text figure value); three test cases added; second run `VERDICT: 28 mutants, 28 killed, 0 survived, 0 not applied`.
- RISK-11: `markdown-it-py==4.3.0` (2026-11-10), `linkify-it-py==2.2.0` (2026-08-29); 4.4.0 and 2.2.1-2.2.3 were under 14 days old.
- A bare `uv sync` removed the three gpu-extra packages from the repo's .venv; restored with `uv sync --all-extras`.
- Page mutation pass after the browser test helpers changed (STD-11, STD-23): six mutants of review-page.html against test_review_page_browser.py: `VERDICT: 6 mutants, 6 killed, 0 survived, 0 not applied`.

## Fix round 2 (2026-12-23)

- Red then green: rows without `st`/`pick` or with null text fields and null `sections`; a layout marker in the other quote style; the page with no status or pick (browser).
- Hand mutation pass on the builder's and layout's changed lines (scratch runner, `test_review_page.py` / `_browser.py`; both pass on the unmutated copy, 136/136 and 111/111): `VERDICT: 27 mutants, 27 killed, 0 survived, 0 not applied`.
- wiki-cycle dry build, no model session: 55/55 cases built. The held row in the finished-talk case is held by `wiki-promote.py --auto --dry-run`; its new check is True untouched, False after `--unsure-yes`, False when filed. The resume-linked checks: a bare link line and a "will not save" line fail, the "could not check" line passes.
- The `check.py` edits (resume-linked, finished talk) were written by the editing session on the orchestrator's order, not by eval-case-writer (tests/skills/README.md, "Who writes the cases"). No baseline entry was added; no model has run the new wording.
- All 83 files of tests/scripts: 82 passed, `test_dedup_content.py` failed 14/15 ("partial overlap") in the suite and in 1 of 6 repeats, 15/15 in the others; the test and `wiki-update.py` have no diff against cb67a41; cause not looked into.

## Fix round 3 (2026-12-23)

- Fixed SPEC3-1/RISK3-1 (look first: query and suffix from the built page's `<title>`), SPEC3-2 (step 12 runs the query after the publish), SPEC3-3, STD3-1 to STD3-6, RISK3-3. RISK3-2 and RISK3-4 left, by the requester's call.
- Red then green: `test_a_held_row_with_no_status_shows_a_held_badge`. `test_the_waiting_colour_follows_the_w_flag` frozen green (added after a surviving mutant, renamed by name review).
- `check.py` and `cases.json` were edited by the editing session on the orchestrator's order, not by eval-case-writer: the db check needs `db` with `read`/`unchecked` on one line; the never-will-not-save check strips the required phrase, then applies `REVIEW_NOT_SAVED` to lines about the page or marks; `REVIEW_NOT_SAVED` also matches "cannot" and a curly "n’t" (also widens the unpublished case's check); the two Fallbacks blocks share `_rv_fallback`; row 1 of the finished-talk prompt now approves the entry. Offline probe of the new rules: all as expected. No model run.
- Hand mutation pass: `VERDICT: 14 mutants, 12 killed, 2 survived, 0 not applied`; both survivors killed by the browser tests (`VERDICT: 2 mutants, 2 killed, 0 survived, 0 not applied`).
- wiki-cycle dry build: 55/55 cases built, no errors. All tests/scripts: `TOTAL: 83 passed, 0 failed`. check-freeze: exit 0.

## Fix round 4 (2026-12-23)

- RISK4-1: title suffix for a wiki in an `llm-wiki` folder is the project folder's name. `Held` fallback badge is `Waiting` (test renamed, old one retired). Skill text: publish from a scratch copy, closing message carries the not-published line, resume restores the plain link line. STD4-1 to STD4-5 and STD4-7 (cases, checks) are not the developer's in this round.
- `test_a_relative_vault_root_still_names_the_project_folder` is not named in plan.md. Its red was staged: `resolve()` had been written first, was removed, the test seen to fail (empty name in the title), then `resolve()` restored.
- Hand mutation pass on `scripts/wiki-review-page.py`'s changed line (scratch runner `mutate_fix4.py`, `test_review_page.py`): `VERDICT: 6 mutants, 6 killed, 0 survived, 0 not applied`.
- Open: `test_a_project_root_key_does_not_change_the_title_suffix` has no entry in `test-freeze.json`. It replaces `test_a_registry_notebook_is_titled_by_its_own_folder` (name review), whose entry is retired; the `--green-reason` freeze of the new name was refused by the auto mode classifier and was not retried.

## Fix round 5 (2026-12-24)

- RISK5-1, RISK5-2, STD5-9: a wiki in an `llm-wiki` folder is titled `<project folder> llm-wiki`, the project folder
  taken as `nb.parent.resolve().name` (a link at `llm-wiki` is not followed; tested with a junction); variable
  `title_name`. `_wiki_config.py` not touched.
- STD5-10: test helper `in_project_title` is `build_in_project_wiki`.
- RISK5-3: the scratch copy goes in `<notebook>-<cycle_id>/`; a failed copy counts as not published, in "Not published"
  and in the rebuild bullet.
- SPEC5-1: SKILL.md Step 8.5 names both lines; reference.md says so under "`db` not declared" too.
- wiki-cycle usage page, user guide, CHANGELOG: searched, nothing made untrue, not edited.
- Four tests seen red, then frozen (step fix-5). A first name for the two-titles test held `and`, refused by
  check-freeze's own naming rule and renamed. No command was refused by the auto mode check.
- Hand mutation pass on `scripts/wiki-review-page.py`'s changed line (scratch runner `mutate_fix5.py`,
  `test_review_page.py`): `VERDICT: 7 mutants, 7 killed, 0 survived, 0 not applied`.
- Still no freeze entry for `test_a_project_root_key_does_not_change_the_title_suffix` (carried over from fix round 4,
  not retried).
- Held entries (checkpoints.md, "Answer, held entries"): the talk-through bullet in reference.md now says a held row
  is named with why, what releases each kind of hold, and that `discussion.md` records it as held; one sentence in
  the usage page. No model has run it.

## Fix round 6 (2026-12-24)

- RISK6-1, RISK6-2, SPEC6-1 to SPEC6-3, STD6-3: the held-row bullet in reference.md "The talk" rewritten. It no longer
  describes the sidecar: the session runs `wiki-promote.py --check --slug`, and a doubted repo needs a yes to its own
  question. No longer than the bullet it replaces. Usage page sentence still true, not edited.
- `--check` tried on a throwaway notebook in the scratchpad (nothing written in any case): unsure and looks fake print
  `NOTE unsure:` with exit 0 and "0 would be held back"; a checker hold, a broken and a missing sidecar print an error,
  exit 1. With a checker hold and a doubt together only the checker's error prints, hence "then check again".
- No model has run the new wording. No command was refused.
