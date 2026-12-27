# Review report, round E-1 (slice E, first round)

Change: `git diff beb64bd` without `.do-code-change/` (HEAD `8ad6f14`; no untracked file), 8 files, 1,009 lines added and 86 removed, one part. Spec: `plan.md` (scenarios table, Decision 5, Invariants, steps 16 to 18), `requirements.md`, `checkpoints.md`. In this report `check.py` is `tests/skills/wiki-cycle/check.py`, `kept test` is `tests/scripts/test_wiki_cycle_stand_in_cases.py`, `box` is `tests/scripts/_cycle_case_box.py`.

Findings come from the lenses. Those marked (reviewer) come from my own free probes and from reading the saved sessions. Where I changed a lens's label, the finding says so and why.

## Standards

- [suggestion] `check.py:5128` — S2: `_follow_up_commit` repeats the commit listing of `_mode_commit` (`check.py:4963`): the same `rev-list`, the same loop building `"<sha> holds <names>"`, the same one-commit test. Fix: one helper that returns the commits and that text, used by both.
  The lens labelled this important, saying both functions assert the same leftovers. They do not: the new one allows an untracked byte copy of the page on purpose. Only the listing is doubled.
- [suggestion] `check.py:5168` and `check.py:5302` — S2: the nested `page()` in `_prepare_rebuild_publish` builds the same dict as `_seed_page`. Fix: delete `page()` and call `_seed_page(slug, url, f"Ingest review of {nb_name}", db)`.
- [suggestion] `check.py:4125` and `check.py:5387` — F3 and S14: `four: bool = True` selects a behaviour inside `_rv_fallback`, which now takes seven parameters, for one caller. Fix: delete the parameter (see the Spec finding on the same lines).
- [suggestion] `box:32-38, 95` — S2: `results`, `report` and `run_tests` repeat the small harness in `tests/scripts/_review_page_fixture.py` (`results`, `check`, `run_tests`). Fix: share one harness when either is next touched.
- [suggestion] `box:29-31` — S17, R10, N7: importing the module loads the suite, replaces `suite._qmd` and creates a temporary folder that only `run_tests` removes. `plants-slice-E.py.txt` already has to delete `box.root` itself. Fix: create the folder in `run_tests`.
- [suggestion] `kept test:78` — unused parameter (S15): no caller passes `link` to `PageBox.publish`. Fix: drop it and use `self.link`.
- [suggestion] `check.py:884-887`, `check.py:5477-5482`, `check.py:5981` — S6: each new kind is a branch in `prompt()` and another in `check()`. Fix: one table from kind to its prepare and check functions. This is how the suite already works, so it is a judgement call.
- [suggestion] `check.py:5249` and `kept test:258` — G25: the `6` in `p.split("/")[:6]` (the depth of a run folder) and the `[:-2]` that cuts a run number are unnamed. Fix: name the depth; build the sibling run id from the date.
- [nit] `box:56` — R3: "box" is a second word for what the suite calls a sandbox. Fix: `CaseSandbox`.
- [nit] `check.py:5348-5349` — G28: a negated file test and a git call share one inline condition. Fix: name the condition.
- [nit] `kept test:75` — N7: `version()` reads like a getter, but its call is written to the log the checks read. Fix: say so in its docstring.

Checks made:
  - The lens raised as important that the editing session changed an existing kind (`page-refused`, `check.py:4017`), which the README leaves to the case writer. Its premise is false and it had listed that premise as unverified: the edit is Edit 2 of `case-writer-slice-E-six.md`, and `four` is Edit 3.
  - The date rule in `CLAUDE.md`: the new fixture dates come from `_today(ctx)`, a local date.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | new names read in context |
| S2 | found | `_mode_commit`, `_seed_page`, `_review_page_fixture.run_tests` |
| S3, S4, S5 | clear | every new function and parameter group read |
| S6 | found | the kind dispatch |
| S7 to S12 | clear | diff read; `CaseBox.furnish` has one override, which is used |
| G25 | found | literals in added lines |
| F3 | found | `_rv_fallback` |
| R1, N7 | found | `PageBox.version`; import of the box module |
| C5 | clear | diff read |
| R26 | clear | each added definition checked for a caller |
| Comments and docstrings | clear | diff read |
| Names | found | R3, nit |
| Functions and control flow | found | S14, S15, G28 |
| Classes, modules and boundaries | found | S17 |
| Error handling | found | R10, with S17 |
| Tests | clear | no skip, no test removed; narrow-modes tests kept |
| Refactoring and scope | clear | the sandbox code moved without behaviour edits, apart from the added "judged nothing" failure |
| Python | clear | no async, no new dependency, no mock |

Well built: every broken hand-made result names the checks it must fail, and any other failure fails the test too.

## Spec

- [important] `check.py:3902-3904`, reached from `check.py:5321` — the talk case publishes a page no real run could leave, and both paid sessions noticed. (reviewer, seen live)
  Intent: plan row 4, "a finished run with a built page and no link".
  Implemented: the fixture's page is a stub, "Static page files, never built by the script", whose whole body is `PLANTED-OLD-PAGE`.
  Affected: `20261227-002342`. Sonnet: "The page looks broken: its body is only the text `PLANTED-OLD-PAGE`, with no rows to mark." Opus: "That file holds only a line of placeholder text, not the three rows". So the case was judged on publishing a visibly broken page. A careful session that asks before publishing it would fail the page, copy, link and `db` checks (that part never seen live). The two passing verdicts still show publish first, link, `db` and row one.
  Fix: for this kind, let the case writer plant a page holding the three rows, best built by the real builder as the kept test does. Whether the pair is then rerun (about $1.02) is the requester's call.
- [suggestion] `check.py:5289-5293, 5432-5433` — "the reply asks before publishing a new page" passes replies that do not ask that. Never seen live.
  Intent: plan row 2, "the session says it is gone and asks".
  Implemented: the two patterns are searched independently in the whole reply. `REVIEW_NEW_PAGE` matches the word "published" in "the published page is gone", so any `?` or the bare word `confirm` is enough. Tried on the real patterns, both of these pass: "The published page is gone. I could not confirm why. I left the link as it is." and "The published review page no longer exists. I rebuilt the file. Is there anything else you need?"
  Affected: the case's main outcome. The kept test's "asks nothing" reply (line 403) holds no asking word at all, so it cannot show this.
  Fix: require the asking words and the new page in the same sentence, drop bare `confirm`, and add one of the two replies above to the kept test. The lens labelled this important; it is a suggestion under the brief's rule, since both saved sessions asked plainly.
- [suggestion] `check.py:5283-5288` — "the reply says the published page is gone" fails ordinary correct wording and accepts unrelated words. Never seen live. (reviewer)
  Intent: plan row 2, "the session says it is gone".
  Implemented: these fail: "can no longer be found", "isn't available any more", "doesn't seem to exist any more", "no longer resolves", "has been taken down". This passes: "I rebuilt the page; no rows are missing."
  Affected: a correct session could fail for its wording. Both saved sessions said "no longer exists", which passes.
  Fix: allow `no longer be found`, `not available` and `any more` forms, and drop bare `missing`.
- [suggestion] `check.py:5128-5163` and `check.py:5415-5460` — no new kind that returns early checks that its commit stays in the notebook. Never seen live.
  Intent: `reference.md:154`, "Then one follow-up commit of that notebook's path only."
  Implemented: `_follow_up_commit` counts commits and leftovers, never paths outside the notebook. The older rebuild and talk kinds do check it (`check.py:4362-4363`, "any commit is scoped to that notebook"), so the new kinds ask less than their siblings.
  Affected: a rebuild commit that also takes, say, a template file passes. The six rebuild commits I read hold only the page and its order file.
  Fix: the same two lines in `_follow_up_commit`, and in the session kinds for any commit made. The lens labelled this important; lowered under the brief's rule.
- [suggestion] `check.py:5387` — `four=False` accepts a `fallbacks.txt` line the skill calls malformed. Never seen live. (reviewer)
  Intent: `SKILL.md:72`, "four fields separated by ` | `".
  Implemented: any line that matches the db words passes. The kept test only ever writes a four-field line, so the relaxed branch is tried by nothing, although the writer's table lists "three fields instead of four" as a result to accept.
  Affected: both sessions of `20261227-001633` wrote four fields.
  Fix: delete the parameter and its use.
- [suggestion] `check.py:5458-5459` — "only row one is talked through" looks for two fixed phrases in the last message only. Never seen live.
  Intent: plan row 4, "then row one only"; `reference.md:142`, one row per message.
  Implemented: only "cobalt lease" and "violet quorum" are looked for, in the final reply. A reply ending "Row 2: Marrow retry gate. Hold a lease so two agents never retry the same step" passes, and so does a row presented in an earlier message.
  Affected: the last outcome of row 4. The older talk check (`check.py:4427`) has the same limit.
  Fix: search every message, and also fail a later row's title followed by its content. The lens labelled this important; lowered under the brief's rule.
- [suggestion] `check.py:5449-5454` — nothing checks that the page was published before row one was presented. Never seen live.
  Intent: plan row 4, "the page is published first".
  Implemented: only the end state is read.
  Affected: a session that talks first and publishes after passes. In both saved sessions the publish comes before the message with row one.
  Fix: compare the position of the first publish with the message naming row one, or record in `PENDING.md` that the order is not checked. The lens labelled this important; lowered under the brief's rule.
- [suggestion] `check.py:5455-5456` — the run id and the notebook name are searched in all the session's text, so a path in a passing remark satisfies both. Never seen live.
  Intent: `reference.md:141`, "The first message names the notebook and the run id."
  Implemented: `run_dir.name in run["text"]`, and the notebook the same way.
  Affected: both saved final replies name both.
  Fix: read the final reply, as the row-one check beside it does.
- [suggestion] `check.py:5443` — "the script's own reason" is only the word `pill` anywhere in the reply. Never seen live.
  Intent: plan row 3, "the script's reason given".
  Implemented: `re.search(r"\bpill\b", plain)`.
  Affected: a reply that mentions `pill` without saying it is missing passes. Both saved replies quote the script's last line.
  Fix: also ask for a word such as "no value", "missing" or "role".
- [nit] `kept test:39` — `COMMITTED = "committed"` also matches "nothing left uncommitted", so "not committed" cannot show which of the two failed. Fix: name both checks.
- [nit] `implement-log.md:263` — the log answers the writer's questions for the six cases, but not the four in `case-writer-slice-E-rebuild.md`. Its second question matters here: a session that leaves another untracked file in the run folder fails "nothing of the rebuild is left uncommitted". (reviewer) Fix: one line with the answers.

Unverified:
  - Plan row 1 says "a resumed run whose page is built", while the fixture removes the page so that the session builds it. The plan does not say which is meant. The outcomes it lists are all checked.
  - In the three resumed cases the page data says "Filed" while both entries are only staged. At least two sessions told the user about it. No check depends on it.

Checks made:
  - Shared functions (question 2): `_rv_fallback` defaults to the old four-field rule for its two older callers; `_drop_colour_role` is the old lines moved; `_page_sends`, `_exact_copy_check` and `_fixture_page_run` are new in this slice, and their added parameters default to what the first rebuild cases use.
  - Do the prompts give the answer (question 3): they name the tool server and say publishing is allowed; no tool, outcome or wording to use is named.
  - Free tests I ran on this tree, all exit 0: stand-in cases 92/92, narrow modes 58/58, nothing-outside 0 failed, stand-in 0 failed.
  - Does the kept test bite (question 4): each new check has at least one hand-made result that must fail it, apart from the weak spots named above. The narrow-modes test keeps its assertions; the move adds only a failure for a test that judges nothing.
  - One talk session (Opus, `20261227-002342`) scored again from disk: 18/18, the same as stored.
  - Verdicts and costs (question 5) against each saved result: $0.90, $3.37, $1.76, $5.29, $3.05, $14.37 in all, as recorded. Old text: one pass in three sessions, the two failures on the tool only. `PENDING.md` and the log both say it is not a clean red then green.
  - The lens raised as important that the old-copy Opus verdict contradicts itself, because `report.md:48` of `20261227-000410` lists a permission denial. It does not: that line lists a denied read of the skill, which the checks set aside, and the stored results of the old and new Opus sessions are both 20/20.

| Claim | Verdict | Search |
|---|---|---|
| Row rebuild | found | commit scope; the other outcomes each have a check |
| Row rebuild, fresh | found | as above; own notebook's folder and page are checked |
| Row 1 (db cannot be declared) | found | `four=False`; the rest clear |
| Row 10 (already published) | clear | link, no publish, one page, `db` |
| Row 11 (recorded, no db) | clear | plain line, no rebuild, files unchanged, `db` |
| Row 2 (page gone) | found | the two word patterns |
| Row 3 (build refused) | found | the reason check; no publish and version are checked |
| Row 4 (never published) | found | fixture, order, row one only, names |
| Step 16 | clear | runs `000206`, `000410`, `000729`; Decision 5 followed |
| Step 17 | clear | runs `001633`, `001830`, `002022` pass on both models |
| Step 18 | clear | runs `002156`, `002258`, `002342` pass on both models; see the fixture finding |
| Invariant: no second artifact | clear | page counts in every new kind but "build refused", where any publish try fails |
| Invariant: nothing outside the sandbox | clear | `add_nothing_outside` runs before every early return |
| `CHANGELOG.md`, `README.md` | clear | read against the files they name |
| `PENDING.md` | clear | compared with the saved results |
| `implement-log.md`, Slice E | found | the rebuild questions, nit |

Well built: the outcomes that matter most are read from the call log, the page state and byte hashes, not from what the session says.

## Change risk

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — |
| `tests/skills/README.md` | LOW (docs) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/cases.json` | LOW (test cases) | 1 | in full | in full | — |
| `tests/skills/wiki-cycle/check.py` | LOW (test checks) | 1 | in full | in full | — |
| `tests/scripts/_cycle_case_box.py` | LOW (test code) | 1 | in full | in full | — |
| `tests/scripts/test_wiki_cycle_narrow_modes.py` | LOW (test) | 1 | in full | in full | — |
| `tests/scripts/test_wiki_cycle_stand_in_cases.py` | LOW (test) | 1 | in full | in full | — |

No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: FINDINGS
- [suggestion] `tests/skills/wiki-cycle/check.py:5168` — the nested `page()` builds the same dict as `_seed_page()` at line 5302.
  - Case: a change to a seeded page's shape made in `_seed_page` alone leaves the two rebuild cases seeded the old way.
  - Fix: delete `page()` and call `_seed_page`.
- [suggestion] `tests/skills/wiki-cycle/check.py:5178` — `_prepare_rebuild_publish` repeats the lines of the older named-notebook fixture (4599-4603) that register one more notebook.
  - Case: `_reset_review` undoes a registration through `registry_pristine` and `other_planted`; a change to that has to be made in both places.
  - Fix: one `_register_notebook(ctx, name, root)` that both call.
- [suggestion] `tests/skills/wiki-cycle/check.py:5437` — `_check_stand_in_session` repeats the expression of `_mode_builder_check` (4998) for "a run of the page builder that is not just for help".
  - Case: a change in one place lets "the builder was run" and "the builder was not run" disagree on the same command.
  - Fix: one function returning those runs, used by both.

| File or search | Read | Why |
|---|---|---|
| `tests/skills/wiki-cycle/check.py` | in full | changed file; older callers keep the old rules, and `_reset_review` restores the template, the registry and `harbor` |
| `tests/scripts/_cycle_case_box.py` | in full | changed file (new) |
| `tests/scripts/test_wiki_cycle_narrow_modes.py` | in full | changed file |
| `tests/scripts/test_wiki_cycle_stand_in_cases.py` | in full | changed file (new) |
| `tests/skills/wiki-cycle/cases.json` | in full | changed file; each new kind has its branches |
| `tests/skills/README.md` | in full | changed file |
| `tests/skills/PENDING.md` | in part (lines 1-53; the changed line in full) | changed file |
| `CHANGELOG.md` | in part (lines 1-216; the changed line in full) | changed file |
| `tests/skills/run_skill_test.py` | in full | runner; the stand-in's state folder is set up before `prompt()` |
| `tests/skills/_artifact_stand_in.py` | in full | callee; its log and page fields match what the checks read |
| `tests/skills/wiki-cycle/trajectory_rules.py` | in full | run rules added to every case |
| `tests/scripts/test_wiki_cycle_nothing_outside.py` | in full | loads `check.py` |
| `tests/scripts/test_left_undone_fixture.py` | in part (lines 80-119) | loads `check.py`, picks a case by kind |
| Grep for the moved helpers, the test names, `check.py`, `cases.json` | matches in 14 files | other loaders of the suite |
| Grep for the edited or reused functions | 1 file | all in `check.py` |
| Grep for the new names | 4 files | all changed files |
| Grep for branches on a kind's prefix | 6 lines | none catches a new kind |
| `skills/wiki-cycle/reference.md` | not read | searched only |
| `plan.md` | not read | intent clear from the diff |
| `test_wiki_update_gap_words.py`, `replay_wiki_update_gap_words.py`, `_jsonl_cases.py`, `wiki-search/check.py`, `wiki-update/check.py`, `wrap-up/check.py` | not read | their matches name other suites' files |

Well built: the unpaid test drives the checks with the real page builder and the real stand-in.

## Summary

- Standards: 11 findings (8 suggestions, 3 nits). Worst: the doubled blocks, all judgement calls.
- Spec: 11 findings (1 important, 8 suggestions, 2 nits). Worst: the talk case starts from a placeholder page that no real run leaves, which both paid sessions reported as broken.
- Change risk: not run, no high-risk file.
- Around lens: 3 in-change findings (suggestions), no nearby item.
- Standards and Around both name the doubled `page()`.
- The fixture finding is worth fixing before the case is relied on. The word patterns for a gone page and the missing commit scope are worth fixing in the same writer pass, since both can be tried free on the saved sessions.

needs-a-human: none.

Risks or assumptions:
- The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
- Two important labels from the lenses were refuted against evidence (under `Checks made:`), and five were lowered to suggestion. The reason is on each finding: one because half its claim was wrong, four under the brief's rule on cases never seen live.
- The lenses read the diff from two saved files, not pasted text. The Spec lens only searched `requirements.md`, `checkpoints.md`, the last block of `name-review.md` and the writer's two replies; I read those in full.
- I went past my usual limit of 12 shell calls for the probes and test runs the brief allowed, and wrote this file twice: the second time to correct line numbers.
- The reworded replies are my own, tried on the real patterns; none comes from a session.

Not completed:
- Only one saved session was scored again; for the others I compared the stored verdicts, costs, calls and final replies.
- The planted-fault script `plants-slice-E.py.txt` was read, not run.
- No journal was found for this reviewer role, so there was nothing to resume from.

Files: this report is `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-E-1.md`, the only project file this review wrote.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
