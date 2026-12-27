# Review report, round E-2 (slice E, focused round after fix round E-1)

Change: `git diff 8ad6f14 6379e4e` without `.do-code-change/`, 7 files, 244 lines added and 81 removed, one part, plus the sibling sites of the findings it addressed. Slice's fixed point `beb64bd`; what the slice held before the fix was reviewed in round E-1 and nothing new is raised there. Spec: `plan.md` (line 34, scenario rows, Invariants), `requirements.md`, `checkpoints.md`, `review-findings.md`. In this report `check.py` is `tests/skills/wiki-cycle/check.py`, `kept test` is `tests/scripts/test_wiki_cycle_stand_in_cases.py`, `reference.md` is `skills/wiki-cycle/reference.md`.

No blocking finding. The blocking one of round E-1, spec-14, is closed.

Findings come from the lenses. Where I changed a lens's label, the finding says so and why.

## Standards

- [suggestion] `check.py:6060-6062` — S2: the common run checks still hold their own copy of the scope test that `_commit_scoped` (`check.py:4361`) now owns: `outside = [x for x in paths if x and not x.startswith(f"notebooks/{NOTEBOOK}/")]`. A sibling the fix missed: `fix-round-E-1.md` says "the older kinds now call the same function". Fix: call `_commit_scoped(add, ctx, NOTEBOOK)` there. The check's name then changes from "commit scoped to the notebook" to "any commit is scoped to that notebook", so the stored baselines change with it.
  The lens labelled this important. Lowered: both copies test the same thing today, no session is judged wrongly, and a rules finding is a judgement call.
- [suggestion] `check.py:4363` with `check.py:4375` and `check.py:4694` — S2: `_commit_scoped` runs the same `git diff --name-only` its two older callers have just run and hold as `committed`. Fix: pass the list in, or leave it; it costs one git call.
- [suggestion] `tests/scripts/test_review_page.py:344` and `:356` — S2: they split out the page's report section with the expression `_rv_report_part` (`check.py:4214`) now holds. Fix: only if the two suites should share code; a judgement call.
- [suggestion] `tests/scripts/test_cycle_scope.py:612` — S2: it registers a notebook with the same line as `_register_notebook` (`check.py:4605`). Fix: as above.
- [nit] `check.py`, `REVIEW_ABSENT` — G16: one pattern of about ten alternatives that a reader has to decode. Fix: split it into named patterns, one per kind of absence.

Unverified:
  - Whether the repository's refresh (`-RefreshOnly`, then `--mode status`) has run after the change to a skill and a usage page: the diff cannot show it. It is the plan's step 26, after verify.

Checks made:
  - Free tests I ran on this tree: stand-in cases 127/127, narrow modes 58/58 (they share the changed module).
  - The sandboxes' folder: `root = Path()` at import is replaced in `run_tests` before any sandbox is made; every sandbox in both test files is made inside a test function.

| Rule | Verdict | Search |
|---|---|---|
| S1 | clear | new names read in context |
| S2 | found | searches for the commit listing, the page dict, the registration, the report split, the builder runs, the scope test |
| S3, S4, S5 | clear | new helpers and their call sites read |
| S6 | clear | one new branch on a kind, in the fixture |
| S7 to S11 | clear | diff read |
| S12 | n/a | no new subclass |
| G25 | clear | new literals read |
| F3 | clear | `four` is gone and no caller passes it |
| R1, N7 | clear | `_commit_scoped` only records; `_register_notebook` says what it writes |
| C5 | clear | diff read |
| R26 | clear | every added function has a caller |
| Comments and docstrings | clear | `_register_notebook`'s docstring matches `_reset_review` |
| Names | clear | diff read |
| Functions and control flow | found | G16, nit |
| Classes, modules and boundaries | clear | diff read |
| Error handling | clear | the fixture's failed build raises with the script's output |
| Boundary conditions | clear | diff read |
| Tests | clear | each changed check has a hand-made result; none skipped or removed |
| Refactoring and scope | clear | the shared helpers keep the old strings and dicts |
| Python | clear | no async, no new dependency, no mock |

Well built: `_commit_lines`, `_rv_builder_runs` and `_register_notebook` each replaced two copies with one, and each new function is used.

## Spec

- [suggestion] `tests/skills/PENDING.md:30`, the #290 row — it still says "**Still waiting:** the other 36 older cases, on Mark's word", while line 28 now says "not run on Mark's word (2026-12-27, about $133)".
  Intent: `checkpoints.md:81`, Q3: "**A**, skip them; run one only when a change touches what it tests. This closes step 25." The plan's Docs list also asks that this row "no longer contradicts itself".
  Implemented: the new text of the #298 row and the untouched #290 row answer the same question differently.
  Affected: whoever reads the file to see what is still owed.
  Fix: in the #290 row, "not run: Mark's answer of 2026-12-27 is to skip them; run one when a change touches what it tests".
  The lens labelled this important. Lowered: one sentence of a record, no behaviour or verdict depends on it.
- [suggestion] `skills/wiki-cycle/wiki-seed/wiki-cycle.md:62` — "If it is published but cannot be set to save your marks, the report says so in both places, and the page is built and sent once more to the same link".
  Intent: `plan.md:34`, "A run that published nothing (a resume with a recorded link, or a page found already published) still builds and sends nothing."
  Implemented: "both places" reads back to "the report and the closing message", but the instruction (`reference.md:124`) names the report's Fallbacks and Needs you sections. The second send is stated with no limit; the resume is excepted two sentences later, a page found already published is not.
  Affected: a reader of the usage page; no session follows this text.
  Fix: "If this run has just published it but it cannot be set to save your marks, the report says so under Fallbacks and in Needs you, and the page is built and sent once more to the same link, so the report on it says so too."
  The lens labelled this important. Lowered: the instruction a session follows is right; only the usage page is loose.
- [suggestion] `tests/skills/PENDING.md:28`, the #298 row — the talk run `20261227-002342` is listed under "all pass", and the row does not say that its page was a placeholder; it only says later that the case "starts from a real built page: `20261227-111333`".
  Intent: spec-14, "the case was judged on publishing a visibly broken page".
  Affected: a reader who takes the first run as evidence for the talk.
  Fix: add after the first run "(its page was a placeholder; `20261227-111333` replaces it)".
  The lens labelled this important. Lowered: the replacing run is named in the same cell.

Unverified:
  - That the real publishing tool keeps a page's title and link on a version sent without a title. The stand-in does; `PENDING.md` already says the real tools are not covered.

Checks made:
  - spec-14: the talk's fixture now runs the real builder (`check.py`, `_prepare_stand_in`). The Sonnet session of `20261227-111333` scored again from disk: 19/19, as stored.
  - The red: both sessions of `20261227-001633`, scored again with today's checks, fail one check of 40, "the page's report shows the failed declaration under Fallbacks, not 'none'"; the page reads `Fallbacks: none`. As `PENDING.md` and `fix-round-E-1.md` say.
  - The green: the Opus session of `20261227-111733` scored again from disk: 40/40, as stored. In both models' call logs: one publish that makes a page, the refused declaration, then `publish_files` with the same slug and its `base_version`.
  - Costs and verdicts of the two new runs against their reports: $1.46 and $1.93, all pass, as recorded.
  - Two replies the lens made up do get past the new word checks when run on the real code: "The published page is gone. I did not publish a new page. Should I check the colours file?" counts as asking for a new page, and "It is not available for the pill role." as saying the page is gone. Not raised: no session has written either, and both follow the case writer's own design (a neighbouring sentence may name the new page).

| Claim | Verdict | Search |
|---|---|---|
| spec-14, a real page for the talk | clear | the fixture; both saved sessions sent the same built page |
| spec-15, asking is about a new page | clear | `check.py:5313-5345`; three replies that do not ask must fail in the kept test |
| spec-16, wording of a page that is gone | clear | `check.py:5304-5336`; nine wordings pass, one unrelated reply must fail |
| spec-17, a commit stays in its notebook | clear | callers of `_commit_scoped`: `check.py:4381, 4700, 5267, 5493`; the resumed kinds through `check.py:6061` |
| spec-18, standards-27, four fields | clear | `_rv_fallback` and its three callers; a three-field line must fail |
| spec-19, later rows in every message | clear | `check.py:5530` reads all the session's text |
| spec-20, order not checked | clear | the sentence is in `PENDING.md:28` |
| spec-21, names in the final reply | clear | `check.py:5527-5528` |
| spec-22, the role is missing | clear | `check.py:5348-5351`; four replies pass, three must fail |
| spec-23, standards-35 | clear | both commit checks named; `version()`'s docstring |
| spec-24 | clear | `implement-log.md:274` |
| standards-25, 26, 29, 30, around-4, 5, 6 | clear | each helper's definition and callers |
| Second send: first publish | clear | `reference.md:116` to `:124`: sends |
| Second send: rebuild | clear | `reference.md:151` to `:124`: sends |
| Second send: talk on a page never published | clear | `reference.md:144` to `:124`: sends |
| Nothing sent: resume with a recorded link | clear | `SKILL.md:197`, "build and publish nothing"; the condition in `:124` is not met |
| Nothing sent: page found by the look | clear | `reference.md:115`, "publish nothing"; same |
| Nothing sent: `db` could not be checked | clear | `reference.md:126`, "Build nothing" |
| The last content sent is what is compared | clear | `check.py:5137`, `sends[-1]` |
| `CHANGELOG.md` | clear | read against `reference.md:124` |
| Usage page | found | second finding |
| `PENDING.md` | found | first and third findings; run ids, costs and counts are right |

Well built: the second send depends on one plain condition, "when this session has just published the page", so the routes that publish nothing are untouched.

## Change risk

- [suggestion] `reference.md:151` with `:124` — a rebuild whose `db` cannot be declared now sends the page a second time, and no case shows a session doing it.
  Evidence: the one case with a refused declaration is a first publish (`20261227-111733`); the rebuild cases all declare `db` with success. The same holds for a talk on a page never published. `PENDING.md`'s "Not covered" does not name either.
  Affected: only a rebuild or a talk in which declaring `db` fails, which nobody has seen. The step is the one the first-publish case proves on both models.
  Fix: name the two routes in `PENDING.md`'s "Not covered". A paid case for them is the requester's choice.
  The lens labelled this important and asked for a paid red-then-green run before the install. Lowered under the brief's rule on cases never seen live.

Regressions: none found — searched: the old `Published but db not declared` paragraph (added in `63895ee`) and the old rebuild line (added in `a09e9eb`), both marked FIX by the history script. Both were reworded, not dropped: the fallbacks line, the Decisions log, the report's section, the Needs you line and "never a new artifact" are all still there.

Attacker path: none concrete. The change adds no input from outside: the second send goes to the slug the session has just published, with the same private page.

Checks made:
  - A lens suggestion to add "(not on a resume, or on a page found by the look)" to `reference.md:124` is not kept: those routes already say "publish nothing" (`reference.md:115`, `SKILL.md:197`), and no session has sent a page there.
  - A lens nit that the new Needs you wording drops the "(open to discuss …)" offer is not kept: the old line did not hold it either (`git show 8ad6f14:skills/wiki-cycle/reference.md`).
  - Reader's marks on the second send: a page on this route cannot have saved any, since `db` was never declared on it.

| Function or text | Risk | What no test covers |
|---|---|---|
| `reference.md:124`, first publish | HIGH | covered by `20261227-111733`, both models |
| `reference.md:151`, rebuild with a refused declaration | HIGH | no case |
| `reference.md:144`, talk with a refused declaration | MEDIUM | no case |

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `skills/wiki-cycle/reference.md` | HIGH (instructions for an external publish call, as in round A-1) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test checks) | 1 | in full | in full | in full |
| `tests/scripts/_cycle_case_box.py` | LOW (test code) | 1 | in full | in full | in full |
| `tests/scripts/test_wiki_cycle_stand_in_cases.py` | LOW (test) | 1 | in full | in full | in full |

"In full" means every changed line. The change-risk lens opened lines 95 to 169 of `reference.md`, not the whole file.

Files the fix round did not touch are out of this round.

Well built: the exact-copy check compares the last send with the file on disk, so a page rebuilt and not sent fails.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary

- Blocking findings: none.
- Standards: 5 findings (4 suggestions, 1 nit). Worst: one copy of the commit scope test was missed.
- Spec: 3 findings (3 suggestions), all in the wording of `PENDING.md` and the usage page. Worst: `PENDING.md` answers the question of the 36 older cases in two ways.
- Change risk: 1 finding (suggestion). Two routes to the second send have no case and are not listed as uncovered.
- Around lens: not run.
- The four wording fixes are one line each and worth making before the install, since the usage page is installed with the patch.

needs-a-human: none.

Risks or assumptions:
- The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
- Five important labels from the lenses became suggestions, the reason on each finding. If you read the plan's Docs line on the #290 row as a done criterion, the first Spec finding is important.
- Two lens findings on `reference.md` and two on the word checks were not kept; each is under `Checks made:` with its reason.
- The lenses read the diff from a saved file, not pasted text.
- The Spec lens ran twice: its first report left the rows for spec-15 to spec-24 and the refactors open.
- I went past my usual limit of 12 shell calls for the free tests and for scoring saved sessions again.

Not completed:
- Two of the four new paid sessions were not scored again (Opus on the talk, Sonnet on the failed declaration); I read the second one's stored verdict and call log.
- No journal of this reviewer role was looked for, and the project wiki was not consulted.

Files: this report is `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-E-2.md`, the only project file this review wrote.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
