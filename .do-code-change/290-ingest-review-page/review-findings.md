# Review round 2 (focused): #290, the ingest review page

Fixed point cb67a41, HEAD ec1a602, `.do-code-change/` left out. This round reviews the fix round, `ce54e36..d70b5aa` (the "4dd..." hash in the brief is d70b5aa): 19 files, about 500 changed lines, one part per axis, plus the sibling sites of each addressed finding. Files the fix did not move are out of this round, and nothing new is raised in them.

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page with script) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare, rebuild) | 1 | in full | in full | in full |
| `scripts/_install_tooling.py` | MEDIUM (install manifest, comment only) | 1 | in full | in full | in full |
| `seed/best-practices-local/ingest-review.md` | MEDIUM (page template) | 1 | in full | in full | in full |
| `seed/best-practices-local/overnight-review.md` | MEDIUM (page template) | 1 | in full | in full | in full |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (what a refresh may replace) | 1 | in full | in full | in full |
| `pyproject.toml` | MEDIUM (dependency pins) | 1 | in full | in full | in full |
| `uv.lock` | MEDIUM (dependency pins) | 1 | in full | in full | in full |
| `tests/skills/run_skill_test.py` | MEDIUM (shared harness) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/scripts/_review_page_fixture.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page_browser.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_seeded_gold_files.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_skill_runner.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/baseline-opus.json` | LOW (test data) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/baseline-sonnet.json` | LOW (test data) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |

"In full" means every changed line of the fix round.

## Standards

No documented-standard breach. All findings are judgement calls.

- [suggestion] STD2-1 T1 `tests/skills/wiki-cycle/check.py:4002`: the fix changed the resume path (`SKILL.md:197`: declare `db`, else write the will-not-save lines), but `page-resume-linked` still asserts only that the link is under Needs you.
  Fix: assert the "marks typed into it will not save" line and the Fallbacks line, since the artifact tools are blocked in that case. Nothing has to be published for this, so it is separate from STD-25.
- [suggestion] STD2-2 PY9 `tests/scripts/test_review_page.py:135-146`: the field-name assertion cannot fail for `st`, because `[name, "row 2", key]` is matched by substring and "st" sits inside "string" and "list" in other refusals.
  Fix: expect the name in backticks, as the section case already does with `` "`h`" ``.
- [nit] STD2-3 C2 `wiki-seed/user-guide.md:211` (sibling of STD-7): "To build a page, copy the layout, fill its blanks from the page's template" still reads as covering both pages, though a script builds the ingest one.
  Fix: say it is for the overnight page. Line 213 does correct it.
- [nit] STD2-4 S2 `tests/scripts/test_skill_runner.py:152-162`: the new block retypes the fake suite and the `run_case` stub already at :67-74 and :224-232.
  Fix: one helper.
- [nit] STD2-5 F3 `tests/skills/run_skill_test.py:145`: the new `seeded: bool` selects whether a second file set is merged.
  Fix: let the caller pass the extra files.
- [nit] STD2-6 F3 `tests/scripts/test_review_page.py:125`: `drop: bool` switches `changed` between setting and deleting a key.
  Fix: a separate `without(key)` helper.
- [nit] STD2-7 S1 `scripts/wiki-review-page.py:91`: `strings(value)` returns a bool but reads as a getter.
  Fix: `is_string_list`.
- [nit] STD2-8 C2 `scripts/wiki-review-page.py:96`: the `check_shapes` docstring says a bad shape would stop the layout's script, which is not true of `st`, `pick`, `line`, `sub` or `why` (the layout's `esc` applies `String(x)`).
  Fix: say the page could not show it properly.

Checks made:
- STD-1 fixed: `wiki-review-page.py:171-172`, test `test_review_page.py:66-75`.
- STD-3 fixed: `wiki-review-page.py:95-124`, called at :146, tests :133-179.
- STD-6 fixed: `check.py:918-919` and :931.
- STD-7 fixed at `ingest-review.md:8` and pinned by a test; its sibling is STD2-3. `overnight-review.md` is rightly unchanged (filled by hand).
- STD-8 fixed: the duplicate `--resume` bullet is gone from `reference.md`, and its rules are in `SKILL.md:187`, `:197` and the publish step 1.
- STD-9 fixed: `check.py:2286-2288` is the only copy of the expression.
- STD-10 fixed: `check.py:3728` matches `SKILL.md:72`.
- STD-11 fixed: the saving page reuses `browser_page`, and `BLANK` is at `_review_page_fixture.py:25`.
- STD-22 fixed: no added code comment still carries `#290`.
- STD-23 fixed: `test_review_page_browser.py:309-312` uses the page clock and waits on the write.
- Both baselines: only the renamed check string changed (36 lines each, all still true). This does not show the cases were rerun.
- The new `settle` / `landed` helpers: no "nothing was written" check found that can pass vacuously.

Unverified:
- Whether `clock.install()` also lets real time advance. If it does, checks made inside the 800 ms window (`test_review_page_browser.py:383`, :477) can still race the wall clock.
- The new `shipped-versions.json` fingerprints were not recomputed, and no test was run.

| Rule | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | found (STD2-7) | added identifiers |
| S2 Duplicated Code | found (STD2-4) | grep for final reply, header, blank regex, fakes |
| S3 Feature Envy | clear | new functions read |
| S4 Data Clumps | clear | new signatures |
| S5 Primitive Obsession | clear (STD-18 stays open) | `check_shapes` |
| S6 Repeated Switches | clear | added branches |
| S7 Shotgun Surgery | clear | diff file list |
| S8 Divergent Change | clear | modules touched |
| S9 Speculative Generality | clear | `prepare` and `label` both have a caller |
| S10 Message Chains | clear | added lines |
| S11 Middle Man | clear | `landed` names a step |
| S12 Refused Bequest | clear | no new subclass |
| G25 Magic numbers | clear | added literals are test waits |
| F3 Flag Argument | found (STD2-5, STD2-6) | added signatures |
| R1 Answers and mutates | clear | new value-returning functions |
| N7 Hidden Side Effect | clear | names against bodies |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | grep for each new helper and constant |
| Comments and docstrings | found (STD2-3, STD2-8) | added comments, grep `#290` |
| Names | found (STD2-7) | new module-level names |
| Functions and control flow | clear | `check_shapes`, `build`, helpers |
| Classes, modules and boundaries | clear | harness and pin changes |
| Error handling | clear | `Refused` messages name file, row and field |
| Boundary and precision | clear | `check_shapes` branches against the layout script |
| Tests | found (STD2-1, STD2-2) | new and changed tests; no skip or deleted test |
| Refactoring and scope | clear | helper merges keep their assertions |
| Python: types | clear (STD-18 stays open) | added signatures |
| Python: exceptions and async | n/a | no async or broad `except` added |
| Python: dependencies | clear | `pyproject.toml`, `uv.lock` |
| Python: tests | found (STD2-2) | new tests |

Well built: `check_shapes` refuses before anything is written, and each group of malformed shapes has table-driven cases.

## Spec

Spec source: `plan.md`, `requirements.md`, `checkpoints.md`.

- [important] SPEC2-1 `scripts/wiki-review-page.py:108-110`: the fix requires `st` and `pick`, which the page script does not need in order to run, so a template tweak that drops or renames either now needs a code change.
  Intent: plan.md "passes every row field through untouched. A new row field is an edit to the template and the layout only"; requirements.md Decision 3 "a tweak is an edit there, not a code change".
  Code: a non-string `st` or `pick` raises `Refused`. `review-page.html:81` is `String(x)`, so a missing one throws nothing (`st` would show "undefined", a missing `pick` highlights no choice).
  Affected: Mark, who expects to change the template often; an unattended run would report "Review page not built" after a template-only edit.
  Fix: require only what makes the script fail or show nothing sensible (`figs`, `opts`, `body`, section `items`); type-check `st` and `pick` only when present and default them in the layout; change the "no st" and "no pick" tests with it.
- [suggestion] SPEC2-2 `skills/wiki-cycle/reference.md:115`: requiring the exact title can give a run a second artifact.
  Intent: plan.md "so a published page can be found again whatever the template's title says"; invariant "No run gets a second artifact".
  Code: "A match whose title is exactly the built page's title ..., not one that only contains it or part of it".
  Affected: Mark, narrowly: published, link not recorded, the layout's `<title>` edited, then a resume.
  Fix: match titles ending in the script's full suffix (notebook and run id), which also avoids the notebook-substring problem.
- [suggestion] SPEC2-3 `skills/wiki-cycle/SKILL.md:197`: on resume, "could not check" is reported as "will not save".
  Intent: plan.md step 9 "Published but `db` not declared" leads to the lines saying marks will not save; "`--resume` ... the report's link line is added if it is missing".
  Code: a failed call or no artifact tool writes the lines under "Published but `db` not declared" (`reference.md:124`: "marks typed into it will not save"). The sentence also says to add the link line and then to put these lines in its place.
  Affected: Mark. A page whose `db` was declared before the run died can be reported as unable to save.
  Fix: a separate line for this case that keeps the link: "could not check whether marks save".
- [suggestion] SPEC-3 residual `tests/skills/wiki-cycle/check.py:3800`: the sentence SPEC-3 asked for was added, the held row in a talk case was not.
  Intent: plan.md invariant "no mark releases a hold or counts as the `--unsure-yes` yes", with "step 10's case" named as evidence.
  Code: every planted row is `"st": "Filed"`; the talk check asserts nothing about holds.
  Affected: the invariant's named evidence still does not exist.
  Fix: plant one held entry in a talk case, agree to it, and assert it stays held.
- [suggestion] SPEC2-4 `scripts/wiki-review-page.py:188-192`: the two new layout markers leave the plan stale and match one literal spelling.
  Intent: plan.md "An older layout without saving would build and not save; none exists to guard against"; step 3 names only `%DATA%` and `<title>`. requirements.md does support refusing a template that lacks what the builder needs.
  Code: `"collection('answers')"` and `'id="secs"'`.
  Affected: Mark. A working layout written with `collection("answers")`, or one that drops the sections part on purpose, is refused (with a message naming the literal).
  Fix: update plan.md, and accept either quote style or use one explicit layout marker.
- [nit] SPEC2-5 `scripts/wiki-review-page.py:171-172`: the "no folder named" group is not recorded in the plan.
  Intent: plan.md "else its sidecar's `target_folder`; else `rejected`"; the item Mark agreed to leave described a staged entry without a sidecar showing under "rejected".
  Code: `unnamed = "rejected" if ... "rejected") else "no folder named"`.
  Affected: no user harm (the label is more accurate); the plan now misleads a later audit.
  Fix: update the plan's `group` rule and tell Mark in one line.

Checks made:
- SPEC-1 (and RISK-5) fixed: `SKILL.md:197` reads the declaration on resume and declares `db` if missing; the wording of the failure case is SPEC2-3.
- SPEC-2 fixed: `reference.md:133-134` now uses "the notebook `/wiki-cycle` uses with no name" and `list_topics()`, which keep the fallbacks.
- SPEC-3 partly fixed: the sentence is at `reference.md:144`; the residual is listed above.
- The deleted `--resume` paragraph is still covered by `SKILL.md:187`, `:197` and the publish step 1.

Unverified:
- Whether the publish tool keeps the file's `<title>` as the artifact's title; the exact match depends on it.
- No model run covers the new skill text.

| Claim | Verdict | Backing |
|---|---|---|
| Script holds no row design (Decision 3) | found (SPEC2-1) | grep for `check_shapes` callers |
| Step 1, grouping | found (SPEC2-5) | `with_entry_fields` and its one caller |
| Step 3, refusals | found (SPEC2-1, SPEC2-4) | `read_data` and `build` |
| Step 4, dependencies | clear | `pyproject.toml`, `uv.lock` |
| Step 5, browser tests | clear (not run) | diff read |
| Step 8, seeded sandbox files | clear | `run_skill_test.py:401-402`, `check.py:58` |
| Step 9, resume rules | found (SPEC2-3) | `SKILL.md:183-209` |
| Step 10, never published and rebuild | clear | `reference.md:142, 147-152` |
| Step 10, which notebook | clear | `_wiki_config.py` |
| Step 11, docs | clear | CHANGELOG, INVENTORY, wiki-seed and skill docs |
| Invariant: no second artifact | found (SPEC2-2) | `reference.md:115` |
| Invariant: holds unchanged | found (SPEC-3 residual) | `cases.json`, `check.py` talk check |
| Invariant: one appended fingerprint per gold file | clear (hash unverified) | diff replaces the in-progress hash |
| Invariant: a failure never stops the run; one commit | clear | `SKILL.md:203-205` |
| Invariant: no test publishes | clear | the diff changes only comments and a label around the deny |
| Invariant and exclusion: overnight page | clear | the new paragraph is publishing advice only |

Well built: the notebook rules now defer to the code's own resolution instead of restating it.

## Change risk

No critical or important finding.

- [suggestion] RISK2-1 `skills/wiki-cycle/reference.md:115` (RISK-6, partly fixed): a reused run id gives exactly the same title, so the old artifact is adopted and the new content is never published.
  Evidence: the run number is "the next unused number" for the date (`reference.md:81`), so removing a run folder frees its id that day.
  Fix: compare the content, or ask, before adopting.
- [suggestion] RISK2-2 `skills/wiki-cycle/SKILL.md:197`: on resume, a session that cannot check `db` reports that marks will not save, although an earlier attempt may have declared it.
  Evidence: "If either call fails, or the session has no artifact tool, write the lines ... under Published but `db` not declared".
  Fix: word this case as "could not confirm that marks save".
- [suggestion] RISK2-3 `tests/skills/wiki-cycle/check.py:4002`: the resume-linked case passes with or without the new `db` step, so the RISK-5 fix is untested.
  Evidence: the only assertion is `REVIEW_URL in needs`, and both the ordinary link line and the will-not-save line contain the URL.
  Fix: with artifact tools denied, require the will-not-save line and the `Step 8.5` line in `fallbacks.txt` and the Fallbacks section.
- [suggestion] RISK2-4 `scripts/wiki-review-page.py:111-116`: `null` for `line`, `sub`, `why` or `sections` used to build and display, and now refuses the whole page.
  Evidence: `row.get(key, "")` and `data.get("sections", [])` return `None` when the key is present; the page script tolerates it (`r.line||r.t`, `D.sections||[]`).
  Fix: treat `None` as absent.
- [nit] RISK2-5 `scripts/wiki-review-page.py:188-192` (residual of RISK-1): an edited layout can hold both markers and still never save, for example with the `id="report"` element deleted.
  Evidence: `review-page.html:90` dereferences that element before any saving code runs; `ingest-review.md:31` tells the user to delete the report from the layout to leave it off.
  Fix: also require the other ids the script dereferences, or guard them in the layout.

Regressions: none found; the removed lines were compared clause by clause. Every FIX mark in the history output comes from d70b5aa, the commit under review. Two removed lines were not searched (a blank line and a bare `else:`).

Attacker paths for the HIGH files: none works. In `wiki-review-page.py` data is escaped for `<`, blanks are HTML-escaped and the layout path is confined. In `SKILL.md` publishing is private and resume only reads and declares on the recorded link. In `reference.md` none was found; adoption now needs the exact title.

| Untested function or step | Risk | Not covered |
|---|---|---|
| Step 8.5 resume `db` check | HIGH | no check tells it from the old behaviour |
| Exact-title look; rebuild declaring `db` | HIGH | no model case can publish |
| `check_shapes` | HIGH | `null` optional fields |
| `uv.lock` pins | MEDIUM | import test only |

Checks made:
- RISK-1 fixed: the builder refuses a layout without `collection('answers')` or `id="secs"`, and the shipped layout has both; residual is RISK2-5.
- RISK-2 fixed: `check_shapes`; no data found that passes and breaks the page script, and no new crash path.
- RISK-5 fixed: `SKILL.md:197`, `reference.md:149`; caveats are RISK2-2 and RISK2-3.
- RISK-6 partly fixed: see RISK2-1.
- RISK-7 fixed: `wiki-review-page.py:171-172`; both paths share the notebook base.
- RISK-8 fixed: `overnight-review.md:15-16` asks for a new artifact per run and declaring `db`.
- RISK-10 fixed: the files are seeded only where a suite asks; no other suite was found relying on them. The wiki-cycle `--ablation` arm still receives `ingest-review.md`.
- RISK-11 fixed: pins, lock versions and specifiers agree, hashes are present, no other package moved, and both releases are more than 14 days old.
- `uc-micro` appears neither in `uv.lock` nor among the lines the fix removed, so the pin change did not drop it.
- The deleted `--resume` paragraph: all four of its rules survive in `SKILL.md:187`, `:197` and `reference.md:115`.

Unverified:
- Whether `list_artifacts` returns the `<title>` verbatim; if not, the exact match could publish a duplicate.
- The new `shipped-versions.json` fingerprints and `uv.lock` hashes were not computed or checked against PyPI.
- Whether `linkify-it-py` 2.2.0 declares dependencies the lock does not list; its release metadata was not read.

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py`, `SKILL.md`, `reference.md` | HIGH | in full | yes | yes |
| `scripts/_install_tooling.py` | MEDIUM | in full | yes | n/a: comment only |
| `ingest-review.md`, `overnight-review.md`, `shipped-versions.json` | MEDIUM | in full | yes | yes (hashes not computed) |
| `pyproject.toml`, `uv.lock` | MEDIUM | in full | yes | import test |
| `tests/skills/run_skill_test.py` | MEDIUM | in full | yes | yes |
| `wiki-cycle.md`, the test files, baselines, `check.py` | LOW | in full | no (not gathered for LOW) | are tests or docs |

Well built: `check_shapes` covers every field the page script reads as a list, with refusal tests for rows, sections and figures.

Limits: a static read; the artifact tools' behaviour and all test results are unobserved.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 8 findings (2 suggestion, 6 nit). Worst: STD2-1 and STD2-2, both tests that cannot catch what they name.

Spec: 6 findings (1 important, 4 suggestion, 1 nit). Worst: SPEC2-1.

Change risk: 5 findings (4 suggestion, 1 nit). Worst: RISK2-1 to RISK2-4.

Addressed findings: all fixed except SPEC-3 and RISK-6, which are partly fixed. No regression was found.

Where axes overlap (kept separate above): the resume case's assertion (STD2-1, RISK2-3), the resume wording (SPEC2-3, RISK2-2), the exact-title rule (SPEC2-2, RISK2-1). Acting on SPEC2-1 before the install is advised. SPEC2-4 bears on the implementer's note about double quotes, and SPEC2-1 on the note about `st` and `pick`.

## How this review ran

Project changes: none, apart from this report file.

Risks and assumptions: the lenses ran on `sonnet`, a tier above their default, as in round 1. They read the Standards rules and the Spec and Change-risk method steps from the skill files instead of having them pasted. The removed-line history was given to the change-risk lens with its layout condensed, every line listed. All three lenses came back as launch notices despite `run_in_background: false`; the report was assembled after all three arrived, with no retries. This file first held a saved "waiting" message, which this report replaces.

Not completed: no test was run; there is no code-reviewer journal; the project wiki was not consulted. The citations behind SPEC2-1, SPEC2-2, SPEC2-3, RISK2-3, STD2-2 and STD2-3 were re-checked by search during assembly; the others rest on the lens reports.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
