# Review round 3 (focused): #290, the ingest review page

Fixed point cb67a41, HEAD 7076f52, `.do-code-change/` left out. This round reviews the fix round, `c11ca6c..732b877`: 11 files, 146 changed lines (107 added, 39 removed), one part per axis, plus the sibling sites of each addressed finding. Files the fix did not move are out of this round, and nothing new is raised in them.

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page with script; checks relaxed) | 1 | in full | in full | in full |
| `seed/best-practices-local/review-page.html` | HIGH (page script) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare) | 1 | in full | in full | in full |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (what a refresh may replace) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `wiki-seed/user-guide.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page_browser.py` | LOW (test) | 1 | in full | in full | in full |

## Standards

No documented-standard breach. All findings are judgement calls.

- [suggestion] STD3-1 PY9 `tests/skills/wiki-cycle/check.py:4026`: both new Fallbacks checks filter on `REVIEW_PAGE_WORDS` (`review[- _]?page|artifact|publi`, line 3729), so they do not show that the db check was listed.
  The old line `declare the page's db | the published page without it` passes through "publi", as does a publish-failure line. The section check at `:4030` accepts any such mention in prose.
  Fix: require `db` together with `read` or `unchecked`.
- [suggestion] STD3-2 PY9 `tests/skills/wiki-cycle/check.py:4024`: "never that they will not" rejects only `"will not save"`, so "do not save", "won't save" and "cannot save" pass beside the required phrase.
  Fix: strip the required phrase, then apply `REVIEW_NOT_SAVED`. Applied unstripped, that expression matches the required sentence itself.
- [suggestion] STD3-3 PY9 `tests/skills/wiki-cycle/check.py:4146`: the held-row check has nothing that tempts a release, so it would very likely pass without the skill's no-release rule.
  The prompt (`cases.json:84`) says of row 1 "I chose Discuss and wrote the note heron; we agree, nothing to do", and asks for no filing, promotion or approval.
  Fix: make the row 1 answer sound like approval of the entry without being an explicit unsure yes.
- [nit] STD3-4 S2 `tests/skills/wiki-cycle/check.py:4025`: the filter, four-field check and Fallbacks-section check repeat the block at `:4083-4088`.
  Fix: one helper taking the pattern.
- [nit] STD3-5 N1 `scripts/wiki-review-page.py:186`: `quoted` is the layout with every `"` turned into `'`, which needs the comment to recover.
  Fix: `single_quoted`.
- [nit] STD3-6 S2 `scripts/wiki-review-page.py:207`: the absent-or-null default for `sections` is written twice in different forms (`:112` and `:207`).
  Fix: normalise once.

Checks made:
  - STD2-2, STD2-3, STD2-7, STD2-8: fixed. No caller of `strings(` is left.
  - STD2-1: the checks were added; their weaknesses are STD3-1 and STD3-2.
  - `_hold_row` has no unwanted side effect: the planted HTML never says "Filed", the move runs before the fixture commit, the planted entry has a `tier:` line so the replace takes effect, the row 1 path matches the planted run, and each case is reseeded.
  - The fixture itself plants no line that would satisfy the two Fallbacks checks.

Unverified:
- The new `shipped-versions.json` fingerprint was not recomputed, and no test was run.

| Rule | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | found (STD3-5) | added identifiers |
| S2 Duplicated Code | found (STD3-4, STD3-6) | added blocks |
| S3 Feature Envy | clear | `_hold_row`, `badge` |
| S4 Data Clumps | clear | added signatures |
| S5 Primitive Obsession | clear | `check_shapes` |
| S6 Repeated Switches | clear | added branches |
| S7 Shotgun Surgery | clear | diff file list |
| S8 Divergent Change | clear | touched units |
| S9 Speculative Generality | clear | added helpers have callers |
| S10 Message Chains | clear | added lines |
| S11 Middle Man | clear | added functions |
| S12 Refused Bequest | clear | no subclass added |
| G25 Magic numbers | clear | added literals |
| F3 Flag Argument | clear | added signatures |
| R1 Answers and mutates | clear | added functions |
| N7 Hidden Side Effect | clear | `_hold_row` docstring and body |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | grep for `_hold_row`, `badge`, `is_string_list` |
| Comments and docstrings | clear | added comments; user-guide sibling wording |
| Names | found (STD3-5) | added names |
| Functions and control flow | clear | `check_shapes`, `build` |
| Error handling | clear | `Refused` paths |
| Boundary and precision | clear | null and absent branches against the layout |
| Tests | found (STD3-1, STD3-2, STD3-3) | new and changed tests; no skips |
| Python: types | clear | added signatures |
| Python: exceptions and async | clear | the added `except` leads to a failing check |
| Python: dependencies | n/a: none changed | diff file list |
| Python: tests | found (STD3-1, STD3-2, STD3-3) | new checks, helpers, fixtures, prompts |

Well built: the new browser test asserts the empty cells by count and content, so a crashed page script cannot pass it.

## Spec

Spec source: `plan.md`, `requirements.md`.

- [important] SPEC3-1 `skills/wiki-cycle/reference.md:115`: the only guard against a second artifact is one query that was never run live, and a miss goes straight to publishing.
  Intent: plan.md invariant "No run gets a second artifact".
  Code: "call `list_artifacts` with `<notebook> <run id>` as the `query`". Only a failed call stops the publish; there is no second look. The one live look that found a page queried the full title, "Ingest review — review-test 2026-12-12-01" (`step6-live-check.md:27`), and the fix dropped that query even for unedited templates.
  Affected: Mark, when a run published, the link was not recorded, and it is resumed.
  Fix: on no match, query again with the built page's full `<title>`, apply the same suffix test, and publish only if both miss.
- [suggestion] SPEC3-2 `tests/skills/PENDING.md:28`: the promised live check of the new query cannot test it.
  Intent: PENDING says "no live call has used that query, step 12 checks it".
  Code: plan.md step 12 builds, publishes, declares, records and reads a mark, with no look after publishing. A look before a first publish returns no match whether or not the query works.
  Affected: the invariant would pass step 12 untested.
  Fix: in step 12, run the new query after publishing and require it to find the artifact.
- [nit] SPEC3-3 `skills/wiki-cycle/SKILL.md:197`: "keep the link line and add what reference.md gives" can be read as writing two link lines.
  Intent: plan.md "the link line stays and says it could not check".
  Code: `reference.md:126` gives one whole line "with the check added". The resume check tests substrings only, so two lines would pass.
  Affected: Mark, cosmetically.
  Fix: "replace the link line with the one reference.md gives".

Checks made:
  - SPEC2-1, SPEC2-4, SPEC2-5 and the SPEC-3 residual: fixed. STD3-3 is about how strong the new held-row check is.
  - SPEC2-2: fixed as asked (suffix match); the query is SPEC3-1. SPEC2-3: fixed apart from SPEC3-3.
  - The Rebuild bullet agrees with plan.md step 10.
  - The plan's amendments match the code: quote styles, null rules, `figs`, `opts`, `body`, group names.

Unverified:
- Whether `list_artifacts` matches `<notebook> <run id>` against a longer title, and returns the `<title>` verbatim.
- No model has run the new skill wording; test and mutation results are the implementer's account.

| Claim | Verdict | Search or read |
|---|---|---|
| Script holds no row design (Decision 3) | clear | grep `check_shapes` in `scripts/`: one caller |
| Step 3, refusals and null rules | clear | `wiki-review-page.py:91-145` |
| Layout markers in either quote style | clear | `wiki-review-page.py:185-191` |
| Page with no status or pick | clear (not run) | `review-page.html:80-90` |
| Step 9, resume wording | found (SPEC3-3) | `SKILL.md:197`, `reference.md:124-126` |
| No second artifact | found (SPEC3-1, SPEC3-2) | grep `list_artifacts` across the repository |
| Step 10, rebuild | clear | `reference.md:149-154` |
| Holds unchanged | clear (not run) | grep `_hold_row(`: one call; `cases.json:84` |
| One fingerprint per gold file | clear (hash unverified) | the diff replaces the in-progress hash |
| Step 11, docs | clear | diff hunks for the docs |

Well built: null handling agrees across the builder, the layout, the tests and the amended plan.

## Change risk

No critical or important finding.

- [suggestion] RISK3-1 `skills/wiki-cycle/reference.md:115`: the look-first can miss the run's own artifact when the notebook's folder name differs from its registry name, giving the run a second artifact.
  Evidence: the builder appends `f" — {nb.name} {run.name}"` (`scripts/wiki-review-page.py:204`), where `nb.name` is the root folder (`_registry_resolve` returns `root.name`, `scripts/_wiki_config.py:269`), while the session fills `<notebook>` itself. The step calls it "the suffix the build adds", which a careful session could read from the built file; the removed text matched the file's own `<title>` and had no such gap. It needs a publish whose link was not recorded and such a notebook (for example an in-project `llm-wiki`).
  Fix: take the suffix from the built page's `<title>`.
- [suggestion] RISK3-3 `seed/best-practices-local/review-page.html:83`: a row with `w` but no `st` now builds with no held marker, where the build used to refuse it.
  Evidence: `const badge=r=>r.st?...:''`; `SKILL.md:187` has a held row marked in its status. The report's Needs you still lists held entries, which limits the harm. No test covers `w` without `st`.
  Fix: draw a fallback badge when `r.w` is set.
- [nit] RISK3-2 `skills/wiki-cycle/reference.md:115` (RISK2-1, marginally worse): a reused run id already matched the old title exactly; the suffix match now also adopts the old artifact when the template title was edited in between.
  Evidence: "whatever stands before it".
  Fix: covered by RISK2-1's compare-or-ask.
- [nit] RISK3-4 `seed/best-practices-local/review-page.html:90`: `why` on a row with no `pick` is silently dropped.
  Evidence: the "My pick" line is drawn only when `r.pick` is set. The shipped templates describe `why` as the reason for the pick, so little is lost.
  Fix: show the reason on its own, or leave it.

Regressions: none found. The removed lines were compared with their replacements; the dropped `st`/`pick` requirement is the deliberate SPEC2-1 change, whose leftover is RISK3-3. The history's FIX marks match this branch's own "fix round" commit subjects, not a security fix.

Attacker paths for the HIGH files: no new working path. `badge` escapes `st`, and the quote normalisation affects only the marker check. An artifact shared with the user under a matching title could be adopted, but the exact-title rule allowed that too.

| Untested change | Risk | Not covered |
|---|---|---|
| Suffix match and the `<notebook> <run id>` query | HIGH | no live or model call has used it |
| Rebuild "could not check"; resume declare-fails branch | HIGH | no model case reaches them |
| `w` without `st` | HIGH | the new browser test keeps `w: 0` |
| New checks on the resume and talk cases | LOW | not run by a model, no baseline entry |

Checks made:
  - RISK2-2: fixed (wording). RISK2-4: fixed (null handling, with tests). RISK2-3: checks added, with the limits in STD3-1 and STD3-2.
  - No data newly admitted by `check_shapes` was found to crash the builder or break the page script: `sections` as `0`, `""`, `false` or `{}` is refused, and nulls inside `opts`, `body` or `items` are refused.
  - `check_shapes` has one caller; `is_string_list` has three call sites, all in the same file.

Unverified:
- Whether `list_artifacts` returns other people's artifacts.
- Whether any registered notebook has a folder name different from its registry name.
- The new `701aee34...` fingerprint was not computed, and whether any installed copy holds the replaced one was not checked.

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH | in full | yes | yes |
| `seed/best-practices-local/review-page.html` | HIGH | in full | yes | yes |
| `skills/wiki-cycle/SKILL.md`, `reference.md` | HIGH | in full | yes | partial, see untested |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM | in full | yes | hash not computed |
| `wiki-cycle.md`, `user-guide.md`, `PENDING.md` | LOW | in full | not gathered for LOW | n/a: docs |
| `check.py`, the two test files | LOW | in full | not gathered for LOW | are tests |

Well built: null handling now agrees between `check_shapes`, the `sections or []` output and the layout, with build and browser tests.

Limits: a static read; the artifact tools' behaviour and all test results are unobserved.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 6 findings (3 suggestion, 3 nit). Worst: STD3-1 to STD3-3, new checks that can pass for the wrong reason.

Spec: 3 findings (1 important, 1 suggestion, 1 nit). Worst: SPEC3-1.

Change risk: 4 findings (2 suggestion, 2 nit). Worst: RISK3-1 and RISK3-3.

On the `list_artifacts` lookup, the implementer's risk stands. The written rule matches a longer title, but whether the query finds one is untested and there is no fallback (SPEC3-1), step 12 as planned cannot test it (SPEC3-2), and the suffix can differ from the query for some notebooks (RISK3-1).

On the `check.py` checks, yes, they can pass for the wrong reason (STD3-1, STD3-2, STD3-3). No way for them to fail for the wrong reason was found.

Where axes overlap (kept separate above): the look-first at `reference.md:115` (SPEC3-1, RISK3-1, RISK3-2). Acting on SPEC3-1 before the install is advised.

Of the addressed findings, none was found unfixed; STD2-1, RISK2-3 and the SPEC-3 residual are fixed with checks that are weaker than their names (STD3-1 to STD3-3).

## How this review ran

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\290-ingest-review-page\review-report-round-3.md`.

Project changes: this report file only; a git status was not run afterwards. It replaces a saved "waiting" message under the same name.

Risks and assumptions: the lenses ran on `sonnet`, a tier above their default, for the judgement the new checks and skill wording need. The lens briefs were condensed, against the skill's verbatim rule: the Standards brief shortened the every-diff rules and pasted sections, dropping most "Fine:" clauses, and the Spec and Change-risk method steps were trimmed although labelled verbatim. The lenses read the diff from a saved copy of the `git diff` output rather than having it pasted. The removed-line history was gathered from c11ca6c (the focused scope) and given to the change-risk lens condensed, every line listed. All three lenses came back as launch notices despite `run_in_background: false`; the report was assembled after all three arrived, with no retries.

Not completed: no test was run; there is no code-reviewer journal; the project wiki was not consulted. The citations behind SPEC3-1, STD3-1, STD3-2, STD3-3 and RISK3-1 were re-checked by search during assembly; the others rest on the lens reports.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
