# Review round 6 (focused): #290, the ingest review page

Fixed point of the whole change: cb67a41. This round reviews the fix round, `92a5a59..7b081ce`, `.do-code-change/` left out (7 files, about 180 changed lines, one part per axis), plus the sibling sites of each addressed finding. Files and lines the fix did not move are out of this round, and nothing new is raised in them.

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare, release of a hold) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |

## Standards

`check.py` means `tests/skills/wiki-cycle/check.py`. All of these are judgement calls.

- [suggestion] STD6-1 R15 `check.py:4053`: the narrowed subject list no longer matches the singular "mark", and does not match "typing".
  `subject = r"\b(?:marks|marked|you mark|notes?|answers?|choices?|typed?|anything|nothing|they)\b"`.
  By hand trace, "No mark is saved there" and "Your mark will not be saved" match `REVIEW_NOT_SAVED` but have no subject, though the old `marks?` caught both, so the two linked-resume no-loss checks would pass them. The case writer's "Not covered" says a sentence mentioning "typing" counts, and `typed?` does not match it.
  Fix, through the case writer: `marks?`, and add `typing`.
- [suggestion] STD6-3 G26 `skills/wiki-cycle/reference.md:146`: the new text says the sidecar holds the checker's findings, and it does not.
  "from the entry's sidecar (`unsure`: ...; `checker`: its findings)". `scripts/wiki-cycle-scope.py:249` writes only `verdict`, `report`, `corrected` and `logged_at`.
  Fix: "`checker`: the findings in the report its `report` key names".
- [nit] STD6-4 S2 `check.py:4055` and `:4078`: the sentence-split rule is written twice, as `r"[.;](?:\s+|$)"` and `r"(?<=[.;])\s+"`.
  Fix: one helper.
- [nit] STD6-5 S2 `tests/scripts/test_review_page.py:388` and `:412`: the new tests repeat `re.findall(r"<title>(.*)</title>", page(...))`, which also stands at `:361`, `:380` and `:423`.
  Fix: a `titles(s)` helper.

Checks made:
  - STD5-1: fixed. No `"lease"` test remains in `_rv_quillon_blocks`.
  - STD5-2: fixed. The window is `lines[i:i + 6]` (`check.py:4078`).
  - STD5-3: fixed, by hand trace. "Nothing is saved on this page" matches the `nothing` branch and has the subject `nothing`; "No marks will save there" matches as `no marks`, `will`, `save`, with the subject `marks`.
  - STD5-4: fixed. `_rv_not_published_line` requires `marks typed into it do not save` after the path.
  - STD5-5: fixed for the case it named; "the PDF could not be saved" has no subject. The remaining limit: `they` still counts as a subject, so "Two PDFs failed, so they were not saved" matches. `they` was in the old list and is on the writer's stated list.
  - STD5-6: fixed for the case it named; `page`, `you` and `it` are gone and matching is per sentence. The same `they` limit applies.
  - STD5-7: fixed. `_rv_unchanged` and `_rv_no_loss_claim` each serve two branches, and the unpublished resume calls `_rv_offer(add, run, final)`. The check's name, "the closing message offers", still differs from its default search of every message (`check.py:4004`); name and default both predate this fix.
  - STD5-9: fixed (`title_name`).
  - STD5-10: fixed (`build_in_project_wiki`; no `in_project_title` remains in a `.py` file).
  - STD-1: still fixed (`wiki-review-page.py:171-172`).
  - STD-3: still refused (`wiki-review-page.py:104-108` and `:121-122`, with refusal tests; not run).
  - The change from `splitlines()` to `_rv_items` hides no claim: `_rv_items` yields every non-blank line, closing prose included, and joins only indented non-bullet lines to the line before. The narrower subjects are the writer's stated trade-off, apart from STD6-1.
  - Callers of the changed helpers are consistent; `_rv_says_held` has no remaining references.
  - Point 2 is under Spec.

| Rule or section | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | clear | added identifiers |
| S2 Duplicated Code | found (STD6-4, 5) | diff, search |
| S3 Feature Envy | clear | new functions |
| S4 Data Clumps | clear | new signatures |
| S5 Primitive Obsession | clear | diff |
| S6 Repeated Switches | clear | `kind` branches |
| S7 Shotgun Surgery | clear | 7 files; the text edits follow one behaviour |
| S8 Divergent Change | clear | diff |
| S9 Speculative Generality | clear | the `said` parameter has a caller |
| S10 Message Chains | clear | diff |
| S11 Middle Man | clear | new helpers each hold logic |
| S12 Refused Bequest | n/a | no subclass added |
| G25 Magic numbers | clear | the 6-line window is explained in its docstring |
| F3 Flag Argument | clear | new signatures |
| R1 Answers and mutates | clear | new functions |
| N7 Hidden Side Effect | clear | new functions; the check name noted under STD5-7 predates the fix |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | search |
| Comments and docstrings | clear | new comments against code; usage page |
| Names | clear | diff |
| Functions and control flow | clear | new and changed functions |
| Classes, modules and boundaries | clear | diff |
| Boundary and precision | found (STD6-3) | hand traces; sidecar writer read |
| Tests | found (STD6-1) | changed parts of both test files |
| Refactoring and scope | clear | extracted helpers against removed blocks |
| Python | clear | diff; `_winapi` is standard library |

Well built: the linked-`llm-wiki` test would fail if the builder followed the link, so it pins what the new comment describes.

## Spec

Spec source: `plan.md` (amended in 6a070ed), `requirements.md`, and `checkpoints.md` from "Fix round 5: scope", including Mark's answer on held entries (`checkpoints.md:99-100`).

- [suggestion] SPEC6-1 `skills/wiki-cycle/reference.md:146`: the held-row text says a checker hold's findings are in the sidecar, and they are not.
  Intent: "say it is held and why, from the entry's sidecar (… `checker`: its findings)"; Mark: "Yes you can hold them but let me know".
  Code: `scripts/wiki-cycle-scope.py:249` writes only `verdict`, `report`, `corrected` and `logged_at`; `wiki-promote.py:394-395` reads `verdict`, `corrected` and `report`. The findings are in the report file.
  Affected: Mark, asking why a row is held, could be told only "verdict: fix".
  Fix: the replacement under SPEC6-3.
- [suggestion] SPEC6-2 `skills/wiki-cycle/reference.md:146`: the text names only two kinds of hold and leaves out part of the release.
  Intent: "a held row stays held ... the session says it is held and why" (`checkpoints.md:100`).
  Code: `wiki-promote.py:374-389` also holds for a missing, invalid or non-object sidecar, a malformed `unsure`, and no `target_folder`; some of these leave no readable sidecar to quote. "Released only by the user's yes" leaves out that `--unsure-yes` records the yes and promotes nothing (`wiki-promote.py:410`). The step where a "no" moves a fake-looking repo to `_inbox/rejected/` is in `SKILL.md:205` and `skills/wiki-promote/SKILL.md:123`, not here.
  Affected: Mark, in a later talk. The sidecar cases should be rare, since the run fixes them (`SKILL.md:125`).
  Fix: the replacement under SPEC6-3.
- [nit] SPEC6-3 `skills/wiki-cycle/reference.md:146`: the first sentence does not separate a "go" from the yes that the third sentence allows.
  Intent: "only a yes after that releases it" (`checkpoints.md:100`).
  Code: "No mark and no "go" in this talk releases a promotion hold or counts as the `--unsure-yes` yes" stands beside "released only by the user's yes after hearing the doubt".
  Affected: Mark, if he hears the doubt, approves, and is refused. That failure is safe: the entry stays held.
  Fix, replacing the whole bullet (it covers SPEC6-1, SPEC6-2 and RISK6-1): "No mark, and no "go" or approval given before the doubt was stated, releases a hold or counts as the `--unsure-yes` yes. When a held row comes up, say it is held and why: a repo doubt from the sidecar's `unsure.reason` (`looks fake` included); a checker hold from the report its `checker.report` names; any other hold from what `wiki-promote.py --topic <notebook> --check --slug <slug>` prints. After stating a repo doubt, ask `Promote anyway? (yes / no)`: only that yes releases it, by the steps under **Unsure repos** in SKILL.md Step 9. A checker hold is released by correcting the entry and recording it (Step 2.6), any other by fixing the sidecar as `/wiki-promote` says, never by a yes. An entry with two holds needs both released. `discussion.md` records a row still held as held, with why."
  This wording does not cover RISK6-2. Its condition has to go in as well: an entry is held by `unsure` without `yes_at`, or by `checker.verdict` `fix` and not `corrected`.

Checks made:
  - Point 2, `check.py` against `case-writer-round-5.md` (checked by the reviewer, not a lens): the file's diff in the range is the 11 edits and no other change. Each hunk matches a "New text" block (edits 4 and 5 share a hunk). This was a comparison by eye, not a byte diff, and it takes the saved reply as the writer's actual reply.
  - Point 3, follows Mark's answer: yes. A held row stays held through a mark or an early approval, is named with why, and only a later yes releases a repo doubt.
  - Point 3, agrees with how holds are released: partly. "A checker hold is released by correcting the entry (Step 2.6), not by a yes" agrees with `skills/wiki-promote/SKILL.md:122`, and the unsure release agrees as far as it goes. It gives the wrong place for checker findings (SPEC6-1) and leaves out other holds and part of the release (SPEC6-2).
  - Point 3, contradicts itself: not strictly. A "yes" to a stated doubt is not a "go", and `SKILL.md:205` asks `(yes / no)`. The bullet never draws that line (SPEC6-3; the risk in the other direction is RISK6-1).
  - The usage page's sentence (`wiki-cycle.md:66`) agrees.
  - SPEC5-1: fixed. `SKILL.md:197` replaces a "will not save" or "could not check" line, and `reference.md:124` and `:126` agree.
  - SPEC5-2: fixed. `reference.md:146` now asks for the hold and the reason, in `discussion.md` too. The fixture's reason, "who wrote it is unclear", is what the check looks for.
  - SPEC-1: still holds (`SKILL.md:197`).
  - SPEC2-1: still holds (`wiki-review-page.py:109-111`).
  - SPEC3-1: still holds. `reference.md:115` queries the suffix taken from the built title, and the leading ` — ` keeps the in-project and registry forms apart.
  - The title rule and the scratch copy match `plan.md`.

| Claim | Verdict | Search |
|---|---|---|
| Plain link line replaces either longer line | clear | `will not save`, `could not check` |
| Held row: held, why, release | found (SPEC6-1 to 3) | `unsure-yes`, `looks fake`; `wiki-promote.py`, `checker-log`, wiki-promote `SKILL.md` |
| Usage page agrees | clear | `wiki-cycle.md:44-85` |
| Resume declares `db` | clear | `SKILL.md:197` |
| Row fields optional | clear | the builder, whole |
| Look-first matches the new title | clear | `review-page-url`; `reference.md:115` |
| In-project title; link not followed | clear | `def topic_root`, `def _abs_against` |
| Copy folder per run; failed copy not published | clear | `reference.md:116`, `:152` |
| Checks ask only for what the skill text says | clear | the `_rv_*` helpers, `REVIEW_HELD`, `REVIEW_WHY`; `SKILL.md:205` |

Well built: the title change, its two new tests and the look-first sentence in `reference.md` agree with each other.

## Change risk

- [important] RISK6-1 `skills/wiki-cycle/reference.md:146`: the talk names the release condition but not the question that counts as the yes, so a "yes" to a row's incorporate proposal can be taken as releasing an unsure or fake-looking repo.
  "An unsure or fake-looking repo is released only by the user's yes after hearing the doubt, never by an earlier approval". The same talk discusses, for each row, what to incorporate (`reference.md:142`). The instruction text is the only guard (`scripts/wiki-promote.py:411`). Step 9 of the cycle asks a separate `Promote anyway? (yes / no)` (`SKILL.md:205`); the talk bullet does not.
  Scenario: the session names a held row and its doubt and proposes what to take from it; the user answers "yes" to the proposal; the session runs `--unsure-yes`.
  Fix: require that question on its own in the talk, and say no other yes releases the hold (the wording under SPEC6-3 does both).
- [suggestion] RISK6-2 `skills/wiki-cycle/reference.md:146`: the held-row source is inaccurate and states no condition for "held".
  The sidecar's `checker` holds only `verdict`, `report`, `corrected` and `logged_at` (`wiki-cycle-scope.py:249`). Either key can be present on an entry that is not held: `yes_at` recorded, `corrected` true, or a verdict other than `fix` (`wiki-promote.py:385-398`).
  Fix: say held means `unsure` without `yes_at`, or `checker.verdict` `fix` and not `corrected`, with the findings in `checker.report`.

Regressions: none found. The 10 removed lines in the history were compared with their replacements. Their FIX marks are this branch's own fix-round commits, and no fix is lost: the builder's three lines keep the project-folder title and relative-path handling; "any longer one" in `SKILL.md` is narrowed to the two longer lines `reference.md` defines; the other `reference.md` lines are extended, and the hold sentence is kept word for word and then qualified (RISK6-1).

Attacker paths for the HIGH files: none that an outside party can drive was found. The exposure found is RISK6-1, a misread answer in the talk. In `wiki-review-page.py` only local folder names reach the changed line, and they are HTML-escaped.

Checks made:
  - RISK5-1: fixed. The builder gives ` — <slug> llm-wiki <run>` in a project and ` — <slug> <run>` for a registry folder, and neither ends with the other's suffix. The only new collision is a registry folder literally named `<project> llm-wiki`, which is contrived. No other parser of the suffix was found (the search was cut at 80 matches, `.do-code-change` and `archive` left out).
  - RISK5-2: fixed. `nb.name` is read unresolved and `nb.parent.resolve().name` follows no link at `llm-wiki`; a relative path resolves through its parent; at a drive root the project name is empty, as before. By reading, the junction test would fail on the old code.
  - RISK5-3: fixed in the text, for the first publish (`reference.md:116`, `:119`), the rebuild (`:151-152`) and a page never published (`:144`). No case or model run covers it.
  - RISK-1: still holds (`wiki-review-page.py:188-193`, with tests).
  - RISK-2: still holds (`check_shapes`, with tests).
  - `build()` has one caller, so the blast radius is low.

Unverified:
- Whether an in-project page was published under the round-4 title with its link unrecorded, which the new look-first would miss. `CHANGELOG.md` says the feature is not merged and not installed, so it is unlikely.
- A link at the project folder itself is still followed by `parent.resolve()`; whether any real layout does that was not tested.

| Untested change | Risk | Not covered |
|---|---|---|
| Release after hearing the doubt, in the talk (`reference.md:146`) | HIGH | a yes given inside the talk; the case only checks an approval given in advance |
| A checker-held row in the talk | HIGH | no check of a checker hold |
| Scratch subfolder and failed copy | HIGH | `PENDING.md` says no case can publish |

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH | in full | yes | yes |
| `skills/wiki-cycle/SKILL.md` | HIGH | in full (changed line) | yes | gaps above |
| `skills/wiki-cycle/reference.md` | HIGH | in full (changed section) | yes | gaps above |
| The four LOW files | LOW | diff hunks and related lines | none listed | are tests or docs |

Well built: the title fix is small, and its two new tests aim at the two failure modes directly.

Limits: a static read; nothing was run, and `check.py` got no risk analysis hunk by hunk.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 4 findings (2 suggestion, 2 nit). Worst: STD6-1, a check that lets some loss claims pass.

Spec: 3 findings (2 suggestion, 1 nit). Worst: SPEC6-1.

Change risk: 2 findings (1 important, 1 suggestion). Worst: RISK6-1.

The round 5 findings named for this round are fixed, or fixed for the case they named (STD5-5 and STD5-6, with the `they` limit noted under Standards). The `check.py` edits match the case writer's blocks by eye. The older findings (STD-1, STD-3, RISK-1, RISK-2, SPEC2-1, SPEC-1, SPEC3-1) still hold. All three axes have findings on the held-row bullet at `reference.md:146` (STD6-3, SPEC6-1 to 3, RISK6-1 and 2). Acting on RISK6-1 and the checker-findings location before the paid run is advised. Any change to `check.py` goes through `eval-case-writer`.

## How this review ran

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\290-ingest-review-page\review-report-round-6.md`.

Project changes: this report file only. `readonly-review.json` was already modified when the session started.

Risks and assumptions: the three lenses ran on `sonnet`, a tier above their default, for the regex tracing and dense skill wording. They read the diff from a saved copy of the `git diff` output. The removed-line history was gathered from 92a5a59 (the focused scope) over the three HIGH files. All three lenses came back as launch notices despite `run_in_background: false`; a waiting message was saved to this file meanwhile and is replaced by this report. No lens was retried. I did not re-run the lenses' hand traces; STD6-1's old and new subject patterns and the sidecar writer behind STD6-3 and SPEC6-1 I read myself. I narrowed STD6-1 and moved two of the Standards lens's items (the `they` subject and a check name) into `Checks made:`, because both predate this fix.

Not completed: no test was run; there is no code-reviewer journal; the project wiki was not consulted.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
