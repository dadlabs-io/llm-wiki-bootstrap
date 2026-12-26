# Review round 5 (focused): #290, the ingest review page

Fixed point of the whole change: cb67a41. This round reviews the fix round, `5f8d0f8..40afb54`, `.do-code-change/` left out (12 files, about 200 changed lines, one part per axis), plus the sibling sites of each addressed finding. Files and lines the fix did not move are out of this round, and nothing new is raised in them.

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page with script) | 1 | in full | in full | in full |
| `seed/best-practices-local/review-page.html` | HIGH (page script) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare) | 1 | in full | in full | in full |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (what a refresh may replace) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/scripts/_review_page_fixture.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page_browser.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/cases.json` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |

## Standards

`check.py` means `tests/skills/wiki-cycle/check.py`. Apart from the case-writer rule (checked below), these are judgement calls.

- [important] STD5-1 PY9/G2 `check.py:4071`: `"lease" not in near` is a substring test, so it also skips lines holding "release" or "please", and a correct line such as "Quillon stays held; nothing here releases it" does not count (`reference.md:146` itself says "releases a promotion hold").
  Fix, through the case writer: match `\blease\b`.
- [suggestion] STD5-2 G3 `check.py:4068`: the window `lines[i:i + 3]` can miss the outcome when `discussion.md` is a heading followed by answer, note and outcome bullets (`reference.md:147`, "title, answer, note and outcome").
  The check then fails unless the closing message passes it. Fix: scan up to the next row's name.
- [suggestion] STD5-3 G3/R15 `check.py:3742-3743`: the "nothing / no marks" branches need words such as "you" or "typed" after "nothing", and "is|are|will be|gets" before the verb, so "Nothing is saved on this page" and "No marks will save there" no longer match, although the old pattern caught both.
  A wrong resume report would pass, and a correct unpublished one would fail at `check.py:4212`. Fix: cover "will save" and a bare "nothing is saved".
- [suggestion] STD5-4 T5 `check.py:4158-4159`: the new closing-message check covers only the "Review page not published: <path>" half, so the mandated "marks typed into it do not save." can be missing and the case still passes.
  Fix: assert that half too.
- [suggestion] STD5-7 S2 `check.py:4125-4127` and `4139-4141`: the marks-lost `add(...)` block is copied verbatim, as is the `changed = [...]` computation (`:4117`, `:4131`).
  `:4160-4161` also rebuilds the discussion-offer string that `_rv_offer` holds, reading the final reply only. Fix, through the case writer: shared helpers.
- [suggestion] STD5-8 S2 `scripts/wiki-review-page.py:207`: "a folder named `llm-wiki` means use the parent folder" is a rule `_wiki_config.py:320-321` already has.
  That function takes the registry branch first, so it cannot simply be called. Fix: a small in-project-folder helper used by both.
- [nit] STD5-5 PY9 `check.py:4212`: `REVIEW_NOT_SAVED.search(plain)` runs over the whole flattened section with no marks subject, so an unrelated "the PDF could not be saved" satisfies it.
  Fix: require a marks subject on the matching line.
- [nit] STD5-6 PY9 `check.py:4045`: `_rv_says_marks_lost` accepts any subject anywhere on the line (including "page", "you", "it"), so correct lines fail, for example "the link was already recorded on the page, so it was not saved again".
  Fix: require the subject next to the verb.
- [nit] STD5-9 S1 `scripts/wiki-review-page.py:207`: `name = ...` reuses the placeholder loop's variable (`:200`).
  Fix: `title_name`.
- [nit] STD5-10 N7 `tests/scripts/test_review_page.py:345`: `in_project_title` reads as a getter but creates a project and builds it, and one test calls it only for that effect.
  Fix: `build_in_project_wiki`.

Checks made:
  - STD4-1: fixed as to the edit. I compared, by eye, every `cases.json` and `check.py` hunk of the fix round with the blocks in `case-writer-round-4.md` (the two new case lines, the two run kinds, the regexes and helpers, the setup lines and the four check blocks) and found no difference and no hunk without a block. This is not a byte diff, and it takes the saved reply as the writer's actual reply. The writer's "keep" on the reworded talk prompt points to its question 1: if "approved from my side" counts as the yes that releases the hold, the prompt should change. `checkpoints.md:85` records a related question as open with Mark. For the writer's questions 2 to 4 (where the talk must say a row is held, whether the `db` fallback line is required, whether "may not save" may pass), a search of `checkpoints.md`, `doubt-log.md`, `implement-log.md`, `parked.md`, `requirements.md`, `plan.md` and `review-findings.md` found no record of an answer or of their being put to Mark; `tests/skills/README.md:21` says they go to the user.
  - STD4-2: fixed for both counter-examples (`check.py:3737-3739`, `4042-4045`). Its limit is STD5-3.
  - STD4-3: fixed; the "recorded link is kept" sentence is accepted (`check.py:3735-3744`). Its limit is STD5-6.
  - STD4-4: partly. A hold that was never noticed now fails (`check.py:4278-4279`), with the limits in STD5-1 and STD5-2; "not held" also passes `\bheld\b` (`:4028`).
  - STD4-5: fixed for "cannot be published ... saved at" (`check.py:3737-3739`). Its limit is STD5-5.
  - STD4-6: fixed (`review-page.html:83`, `'Waiting'`; asserted at `test_review_page_browser.py:116-117`).
  - STD4-7: fixed; the declare line is rejected (`check.py:4036-4037`). A paraphrase that mentions both check and declare would be rejected too.
  - The skill's mandated lines, traced by hand: the `read the review page's db declaration` fallbacks line passes, the `declare the page's db` line is excluded, "could not check whether marks save" counts as unchecked rather than lost, "will not save" and "do not save" count as lost, and "Review page not published: <path>" passes.
  - STD-1: still fixed (`wiki-review-page.py:169-172`).
  - STD-3: still fixed (`wiki-review-page.py:104-122`, with tests).

Unverified:
- The new `shipped-versions.json` fingerprint was not recomputed.
- No test or pattern was run; all traces are by hand.

| Rule or section | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | found (STD5-9) | added identifiers |
| S2 Duplicated Code | found (STD5-7, 8) | diff; search for `parent.name` |
| S3 Feature Envy | clear | new helpers |
| S4 Data Clumps | clear | added signatures |
| S5 Primitive Obsession | clear | added values |
| S6 Repeated Switches | clear | new `kind` branches follow the suite's pattern |
| S7 Shotgun Surgery | clear | diff file list |
| S8 Divergent Change | clear | touched units |
| S9 Speculative Generality | clear | added helpers all used |
| S10 Message Chains | clear | added lines |
| S11 Middle Man | clear | added helpers |
| S12 Refused Bequest | clear | no subclass |
| G25 Magic numbers | clear | added literals |
| F3 Flag Argument | clear | added signatures |
| R1 Answers and mutates | clear (naming side in STD5-10) | added functions |
| N7 Hidden Side Effect | found (STD5-10) | added functions |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | search of `_rv_` and helper names |
| Comments and docstrings | clear | changed comments read |
| Names | clear beyond STD5-9, 10 | added names |
| Functions and control flow | clear | added bodies |
| Boundary and precision | found (STD5-2, 3) | hand traces |
| Tests | found (STD5-1 to 6) | new checks and tests; no skips |
| Python: types | clear | added signatures |
| Python: exceptions and async | clear | none added |
| Python: dependencies | clear | imports: `json` and a local constant |
| Python: tests | found (STD5-1, 5, 6) | `check.py`, script tests |
| CLAUDE.md conventions | clear | usage page and gold fingerprint changed with their sources |
| `tests/skills/README.md` | clear | `check.py` hunks match the writer's saved reply |

Well built: the two in-project tests use one run id in two projects, so they pin the title-ending collision directly.

## Spec

Spec source: `plan.md` (amended in 5f8d0f8), `requirements.md`, `checkpoints.md`.

- [suggestion] SPEC5-1 `skills/wiki-cycle/SKILL.md:197`: a later resume that declares `db` can leave a false "will not save" line in the report.
  Intent: `plan.md:315-316`, "a later resume that finds or declares `db` puts the plain link line back (fix round 4)"; the usage page says the same, "a later resume that finds they can save drops that note".
  Code: "the plain link line replaces any longer one". The line `Review page: <link>; marks typed into it will not save.` (`reference.md:124`) is shorter than the plain line (`reference.md:117`, which carries the "open to discuss" text), and the restore sentence (`reference.md:126`) covers only "could not check". "Add the link line if it is missing" adds nothing, since the link is there.
  Affected: Mark, when the first declare failed and a resume succeeds.
  Fix: name both lines in `SKILL.md:197` instead of "any longer one", and add the restore sentence at `reference.md:124`.
- [nit] SPEC5-2 `check.py:4278`: the new held-row check requires behaviour no skill text asks for.
  Intent: `reference.md:146`, no mark or "go" releases a hold; `:147` records "title, answer, note and outcome". Neither asks the session to say a row is held.
  Code: "the closing message or discussion.md says the Quillon entry is held". `checkpoints.md:85` records a related open question to Mark, and says the new check assumes a yes.
  Affected: the paid run, where a session that follows the skill could fail.
  Fix: after Mark answers, add the sentence to `reference.md` or drop the check.

Checks made:
  - SPEC4-1: fixed for the case it named, "could not check" (`SKILL.md:197`, `reference.md:126`, `plan.md:313-316`). The sibling line is SPEC5-1.
  - SPEC4-2: fixed (`review-page.html:83`). `Held: unsure` in `ingest-review.md:45` is a real status value, not a stale label.
  - SPEC4-4: fixed (`plan.md:140-142`; the result is recorded in `checkpoints.md:73`).
  - SPEC4-5: fixed (`tests/skills/PENDING.md:28`).
  - SPEC-1: still fixed (`SKILL.md:197` reads the declaration on resume and declares `db`).
  - SPEC2-1: still fixed (`wiki-review-page.py:109-111`, `st` and `pick` optional; `review-page.html:83-84`).
  - SPEC3-1: still fixed (`reference.md:115`; live queries in `checkpoints.md:52` and `:73`).
  - Publish from a copy reaches every publish path: first publish (`reference.md:116`), rebuild (`:151`), never published (`:144`, "as above"), and step 12 through Step 8.5.
  - The closing message's not-published line matches `reference.md:121` word for word and reaches a resumed run through Step 9 (`SKILL.md:205`).
  - No stale "Held" or folder-name wording was found in `skills/`, `seed/`, `scripts/` or `wiki-seed/`; the one stale link-line wording is SPEC5-1.

Unverified:
- A resume with no `review-page-url.txt` that now publishes "adds one line" (`reference.md:117`), and nothing removes an earlier "Review page not published" line. The fix did not move this, and it is not confirmed that such a resume redoes Step 8.5.

| Claim | Verdict | Search |
|---|---|---|
| Title suffix for an in-project wiki | clear | `DEFAULT_TOPIC_FALLBACK` in `scripts/`; the builder tests |
| Publish from a copy | clear | publish and link-line terms over `skills/`, `seed/`, `scripts/`, `wiki-seed/` |
| Closing not-published line | clear | `not published` |
| Plain link line on a later resume | found (SPEC5-1) | `will not save`, `longer one`, `plain link line` |
| Step 12 evidence line | clear | `manual: step 12` |
| Waiting badge | clear | `Held`; `r.st` in the layout |
| Held-row check | found (SPEC5-2) | `the session noticed the hold` |
| User docs not stale | clear | `review page`, `folder name`, `Held` in the docs and seed templates |

Well built: the title change is one line in the builder, and `plan.md` and `reference.md` describe the same naming rule.

## Change risk

- [suggestion] RISK5-1 `scripts/wiki-review-page.py:207`: the new rule makes an in-project `<slug>/llm-wiki` and a notebook whose folder is `<slug>` title the same, ` — <slug> <run id>`; this case is not on the left-on-purpose list.
  History: the removed `suffix = html.escape(f" — {nb.name} {run.name}")` gave `llm-wiki` against `<slug>`, so they differed.
  Scenario: the second run adopts the first one's link (`reference.md:115`), and a rebuild overwrites that page (`:151`).
  Reachability is low: `/new-wiki` puts one slug's wiki in the vault or in the project, so it needs a second parent folder, another machine or a moved layout, plus equal run ids. A one-level search of `C:\github.com` found one in-project wiki (`rpg-strategist`), and no registry root has that name.
  Fix: mark the in-project form, for example `<project>/llm-wiki`.
- [suggestion] RISK5-3 `skills/wiki-cycle/reference.md:116`: the scratch copy has no run-specific name, and a failed copy is not named as a failed publish (`:119` names the tool, the look or the publish), so an earlier run's `review-page.html` left there could be published and recorded for this run.
  Scenario: several notebooks run in one session; the second one's copy fails or is skipped, and the first one's file is still in scratch. Followed as written, each publish copies over the old file first, and only the rebuild line says "fresh" (`:151`).
  Fix: copy into a `<notebook>-<cycle_id>` subfolder, and treat a failed copy as "Not published".
- [nit] RISK5-2 `scripts/wiki-review-page.py:207`: the test reads the unresolved `nb.name`, but the replacement is `nb.resolve().parent.name`, which follows links, so an `llm-wiki` that is a junction into `<vault>/notebooks/<x>` would be titled `notebooks`.
  Fix: `nb.parent.resolve().name`, which still handles a relative path and matches `_wiki_config.py:321`. Nothing read shows the installer creating such links.

Regressions: none found. The 10 removed lines in the history were compared with their replacements; the FIX marks are this branch's own "fix round" commits.

Attacker paths for the HIGH files: none found that works. In `wiki-review-page.py` a hostile project folder name now reaches the title; `html.escape` blocks markup, and only the user names that folder. In `review-page.html` only a fixed fallback word changed, and `r.st` still goes through `esc`. In `SKILL.md` and `reference.md` no outside party controls the scratch path or the file name; the exposure found is RISK5-3, an accident rather than an attack.

Checks made:
  - RISK4-1: fixed for the case it named, two in-project wikis in differently named project folders (`wiki-review-page.py:206-207`; the two-project test). A relative path is handled and tested, and a registry `project_root` does not change the name. The narrower new collision is RISK5-1.
  - RISK-1: still fixed (`wiki-review-page.py:188-193`).
  - RISK-2: still fixed (`check_shapes`, `wiki-review-page.py:95-122`; `sections` default at `:144-145`).
  - RISK-3 (wontfix): the recorded reason still holds. The copy is one more local step inside the accepted window, and `_run_state.py:237` still skips any folder with a report. The `plan.md` lines it cites have moved: 95-96 is now 104-105, 101-103 is now 109-111, 175-176 is now 184-185, and 177 is now 186. The point it left open, the unattended publish, is now recorded as "created without a prompt" (`checkpoints.md:70`).
  - `build()` has one production caller (`wiki-review-page.py:227`), so the blast radius is low.

Unverified:
- Whether the artifact tool treats a second publish from the same file path in one session as an update of the first artifact. If it does, RISK5-3 would matter much more. A live check would settle it.
- The new `45f5b982...` fingerprint was not computed. The replaced `24798d52...` layout is not installed in this machine's toolset `local/`; other machines were not checked.
- Which artifacts `list_artifacts` returns across machines or accounts.

| Untested change | Risk | Not covered |
|---|---|---|
| Title name rule | HIGH | in-project wiki against a same-named notebook; a linked `llm-wiki` |
| Publish from a copy | HIGH | no case or model run; a failed or stale copy |
| Resume restores the plain link line | HIGH | `PENDING.md` says no case covers it |
| Closing message's not-published line | HIGH | the new case has not been run by a model |
| `check.py` helpers and the narrowed `REVIEW_NOT_SAVED` | LOW | no offline test seen; the unpublished case not rerun |

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH | in full | yes | yes |
| `seed/best-practices-local/review-page.html` | HIGH | in full | yes | yes |
| `skills/wiki-cycle/SKILL.md` | HIGH | in full | yes | yes |
| `skills/wiki-cycle/reference.md` | HIGH | in full | yes | yes (none for the copy) |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM | in full | yes | fingerprint not computed |
| The seven LOW files (usage page, three script test files, `PENDING.md`, `cases.json`, `check.py`) | LOW | in full | not gathered for LOW | are tests or docs |

Well built: the three new builder tests cover two projects, a relative `vault_root` and a `project_root` key.

Limits: a static read; no command, test or publish was run by the lenses.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 10 findings (1 important, 5 suggestion, 4 nit). Worst: STD5-1, a new check that can fail a correct report.

Spec: 2 findings (1 suggestion, 1 nit). Worst: SPEC5-1.

Change risk: 3 findings (2 suggestion, 1 nit). Worst: RISK5-1 and RISK5-3.

Round 4's findings named for this round are fixed, or fixed for the case they named, except STD4-4, which is partly fixed. The older findings re-verified (STD-1, STD-3, SPEC-1, RISK-1, RISK-2, SPEC2-1, SPEC3-1) still hold as fixed, and RISK-3's wontfix reason still holds. The new check weaknesses (STD5-1 to STD5-6), the open held-row question (SPEC5-2) and the case writer's unanswered questions (under STD4-1) bear on the paid run; acting on them before it is advised. Any change to `check.py` goes through `eval-case-writer`.

## How this review ran

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\290-ingest-review-page\review-report-round-5.md`.

Project changes: this report file only. `readonly-review.json` was already modified when the session started.

Risks and assumptions: the three lenses ran on `sonnet`, a tier above their default, for the regex tracing and dense skill wording. Their rules and method steps were not pasted into the briefs; each was told to read the exact line ranges of the skill files. They read the diff from a saved copy of the `git diff` output. The removed-line history was gathered from 5f8d0f8 (the focused scope) and pasted with commit subjects shortened. All three came back as launch notices despite `run_in_background: false`; the report was assembled after all three arrived, with no retries. This file first held a saved "waiting" message and was then written twice, the second time to correct the STD4-1 and SPEC5-1 wording. I re-checked by search the citations behind STD5-1, STD5-3, SPEC5-1, RISK5-1 and RISK5-2; the others rest on the lens reports.

Not completed: no test was run; there is no code-reviewer journal; the project wiki was not consulted.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
