# Review report, round 3: 259-wrap-up-living-pages

Fixed point ab21ac6 (merge-base equals it), HEAD 433feb1 (fix round 2). A focused round: the lenses saw the fix-round-2 diff (315cf91..433feb1) of five files, and raised nothing in files the fix left alone (cases.json, the baselines, the seed fixture). Spec source: requirements.md, plan.md, checkpoints.md. Both lenses (`code-reviewer-lens`, unnamed, default tier) were spawned with `run_in_background: false`; the harness ran them in the background anyway, so the review waited for both completion notifications. The lenses read the diff from a saved copy of `git diff 315cf91 433feb1` (a file on disk) and the current files, and were given the every-diff rules and the sections whose Paste-when line the diff meets (comments, names, functions, classes, tests, refactoring, Python) in the brief. No untracked files. Not raised, as settled: standards-1, standards-8, standards-15, the `?` window, the typing, the staged-entry merge (including its `one_check` keyword), the sandbox pinned-page failure, the `not_covered` list.

## File table

About 100 changed lines in the fix diff: one part per axis.

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| skills/wrap-up/SKILL.md | MEDIUM (skill prose that decides state and the closing line) | 1 | in full (changed hunks) | in full (lines 224-293, 343-362) | not run |
| skills/wrap-up/wiki-seed/wrap-up.md | LOW | 1 | in full (changed line) | in full | not run |
| tests/skills/wrap-up/check.py | LOW (tests) | 1 | in full (changed hunks, plus current lines around them) | in part (26-49, 758-830, 1268-1307, 1330-1443: every changed line) | not run |
| tests/skills/PENDING.md | LOW | 1 | in full (changed row) | in part (the changed row) | not run |
| CHANGELOG.md | LOW | 1 | in full (changed line) | in part (the changed entry) | not run |
| baselines, cases.json, seed fixture | LOW | not in the fix diff | — | — | — |

No file is HIGH. Files the fix did not touch are out of the round.

## Round-2 ids: confirmed or reopened

| id | status | evidence |
|---|---|---|
| standards-15 | not re-raised | fp-check FALSE POSITIVE, ledger `wontfix` |
| spec-10 | confirmed | `plan.md:30`: "items 2-4 are not pasted, because they name things a helper lacks" |
| spec-11 | confirmed | SKILL 5d adds `git -C <repo> status --porcelain -- <page>` before any spawn; 5f: "only when 5d's `git status` showed the page tracked and clean"; checkpoints.md records Mark's "ok sounds good". A new gap in the placeholder is raised below (Spec) |
| spec-12 | confirmed | 5e: "link the note the lint named under History, if it named one (a Code Drift page has none)" |
| spec-13 | confirmed | 5e: "keep the page's frontmatter (tags included), `kind: living`, `describes:` and Contents" |
| spec-14 | reopened | 5f now exempts `unsettled:` ("there is nothing to compare, so no read-again is required") but the same bullet block still says "restore the kept copy if the helper edited the page anyway"; with no read the session cannot know (finding in Spec) |
| spec-15 | confirmed | Step 7: "nor a living page left for item 4's reason or dropped by the user, Step 3.5 item 4" |
| spec-16 | confirmed | CHANGELOG What line: "reading `git diff` as well where `git status --porcelain` showed the page tracked and clean before the spawn" |
| spec-17 | confirmed | Step 5: "`<x>` how many of the `<k>` ended unrevised and not exempt (each makes the wrap-up INCOMPLETE)" |
| spec-18 | confirmed | Step 5: "one plain line beginning `Living pages:` with every count on it; no heading, bullet or bold in front". Run 20261202-165141 (read: report.md, 8 of 8 pass, 0 regressions) passes the check on both models |
| spec-19 | confirmed | PENDING row now records 20261202-162137 (7 of 8, the Opus miss), 163348 (pass) and 165141 (8 of 8, $11.26); 165141's report.md agrees. The run folder holds no copy of the skill, so "run on the final skill" stays unverified |
| spec-20 | confirmed, with one residual | stray comma gone, INCOMPLETE template and full Step 5 line no longer copied; the residual is in Spec below |
| spec-21 | confirmed | `from typing import NamedTuple` now in the import block (check.py:39); no mid-module import left |

Round-2 Standards items that were not ledgered (the 5-tuple, `_Final` positional construction, `Callable`/`ModuleType`, the mid-module import, the two staged-entry entry points, the restated rule in 5e, the negative-form restatement in 5b) are all confirmed fixed by the Standards lens; the `?` window remains the run's accepted call.

## Standards

- [suggestion] `tests/skills/wrap-up/check.py:807-813` (PY3): `living: str | set[str] | None` is a union parameter the body must branch on: `seeded = {living} if isinstance(living, str) else set(living or ())`. The diff changed the annotation from `set` to `set[str]` and left the union.
  Fix: make `living` a `set[str]` only, with the two string callers (lines 934 and 1031) passing `{LIVING_NAME}`, or split it into two named parameters.
- [nit] `check.py` lines 763-769 (N5): the new public NamedTuple's fields `bad_fm` and `bad_src` are abbreviations at module scope. The repo's own `fm` convention makes it a judgement call.
  Fix: `bad_frontmatter` and `bad_source_url`.
- [nit] `check.py` line 122 against the `StagedProblems(... missing_sidecar=missing ...)` construction (R3): one list is `missing` in the body and `missing_sidecar` in the field.
  Fix: use `missing_sidecar` for the local too.

Unverified:
- `_check_living_final` (lines 1437-1438) and `check()` (lines 1446-1448) both load `_entry_checks.py` and `_wiki_config.py` with the same calls; the duplication predates this diff (the diff only moved arguments to keywords), so it is not raised.

Coverage: every every-diff rule and each pasted section was a coverage row; all `clear` except PY3 (found), N5 (found), R3 (found); F3 on the `one_check` flag is settled and not raised; S12 and PY4-PY6 n/a (no subclass, no async). Searches: Grep of `_check_staged_seeded` (none left), `StagedProblems`, `Callable`, `ModuleType`, `one_check` (all used); the changed bodies read against the removed function: same check names on both paths.

Well built: the merged checker keeps the five old check names on the `one_check=False` path and the one-check name on the `True` path, and the `_Final` construction now names every field.

Checks made:
- The Grep `_check_staged_entries(` callers and the fix diff were read by me: the `set` branch now has a caller (`{LIVING_NAME, RETRY_NAME, RETRY_NOTE}` and `{LIVING_NAME}` at the two final-check handlers), so round 2's "no caller" finding is closed.
- The fix diff to check.py changes no assertion's strength (R15): the changed lines are types, a NamedTuple, keyword construction, and the merge.

## Spec

- [important] `skills/wrap-up/SKILL.md:249` and `:251` (reopens spec-14): the fix says "After an `unsettled:` return with no edit there is nothing to compare, so no read-again is required", while the `unsettled` bullet says "restore the kept copy if the helper edited the page anyway".
  Intent: plan Invariant 3 and the usage page: an item-4 page is "left unedited".
  Code: with no read after the return the session cannot tell whether the helper edited; the same gap sits in the neither-line fallback (line 254, "revise that page yourself by items 2-3"), which has no restore step.
  Affected: the page's content, and the accuracy of its WAITING ON YOU entry.
  Fix: restore the kept copy unconditionally on any `unsettled:` or neither-line return (a Write of text the session holds), or read the page after every return and compare it with the kept copy.
- [important] `skills/wrap-up/SKILL.md:240` and `:249` (the new text for spec-11): `git -C <repo> status --porcelain -- <page>` uses `<repo>`, which item 3 (line 234) defines for the code repo.
  Intent: plan Decision 3 as narrowed: `git diff` only where the page is tracked and clean, learned before the spawn.
  Code: a reader cannot tell whether `<repo>` is the notebook root or the project. With the wrong repo git errors on stderr and prints nothing on stdout, which reads as "tracked and clean", so 5f would run `git diff` on a page it never checked.
  Fix: name the root at each use, `git -C <notebook root> status --porcelain -- <page>` and `git -C <notebook root> diff -- <page>`.
- [suggestion] `skills/wrap-up/wiki-seed/wrap-up.md` line 32, a sibling of SKILL line 356 (the closing-line rule the fix rewrote): "(a failed commit or push, an answer you still owe, or flagged living pages left unrevised)" omits the exemption, so a reader takes every unrevised page as INCOMPLETE.
  Fix: "flagged living pages left unrevised that are not exempt (Step 3.5 item 4)".
- [suggestion] `skills/wrap-up/wiki-seed/wrap-up.md:73` (residual of spec-20, found by the reviewer): the shortened paragraph dropped "(`none`, `drop all` and `skip` exempt nothing the final check flags)" and says only "a page whose `living page` row you dropped". Plan Step 8 asks the usage page to say only item 4's pages and the user's by-row drops are left, and the confirmed Fact says a `none` at Step 2 exempts nothing; a reader of the usage page alone now cannot tell that `drop all` does not exempt a page.
  Fix: "a page whose `living page` row you dropped by its number (`none`, `drop all` and `skip` exempt nothing)".
- [nit] `skills/wrap-up/SKILL.md:356`: `living pages not revised` appears twice on the line (the template and the example `2 living pages not revised (a.md, b.md)`); plan Step 6's done criterion says "once".
  Fix: amend the criterion to name the template, or drop the example.

Unverified:
- `tests/skills/.results/wrap-up/20261202-165141/report.md` line 48 lists, under "Failed checks", a sonnet `stale-living-page-session-never-touched` "permission denials" entry (a denied Bash `cd ...; uv run ...` call), while the table says PASS; the line is cut off, so whether the denied call was the lint or a spawn is not known. PENDING.md's "8 of 8 pass" does not mention it. The session's `events.jsonl` in that run folder would settle it.
- That run 165141 used the final skill and checker: the folder holds no copy of the skill.
- The baseline entries and plan Invariant 8 were not in the round-2 diff and were not checked this round. The offline proof exists and was not run.

Coverage:

| Claim | Verdict | Search |
|---|---|---|
| spec-10 to spec-21 | see the table above | the diff and the files read; Grep for `nor a living page`, `living-stale`, `_check_living_stale`, `^from|^import` |
| Plan Step 6 Grep (time, room or context sentence once; `living pages not revised` once) | found | the second is the nit above |
| Plan Step 8 usage page rules | found | the residual above; the docs-check paragraph line 22 unchanged |
| Invariant 6 (COMPLETE lines) | clear | diff hunks do not touch SKILL.md lines 353-355 |
| Invariant 7 (no lint change) | clear | no `scripts/` file in the diff |
| Invariant 8 (baselines) | not looked at | not in the round-2 diff |
| Exclusions (Step 1.5, items 2-3, install, lint, do-code-change, wiki-cycle) | clear | hunks fall in SKILL.md 231-256, 283, 356 only; item 3 gained one parenthesis that points at the helper bullet |
| git status / git diff rule agrees across SKILL, CHANGELOG and usage page | clear | SKILL.md:240 and :249, CHANGELOG line 10, wrap-up.md:73 |
| Placeholders in the new text | found | `<repo>` above; `<x>`, `<k>`, `<d>`, `<s>`, `<u>` defined at SKILL.md:283 |
| Claims in PENDING against the repository | clear | seed fixture, `Agent` and `Task` in `ALLOWED_TOOLS`, no `living-stale` left, offline proof and the writer's reply exist |
| Other docs (user-guide, commands, llm-wiki) | clear | Grep `living` in `wiki-seed/` finds only "keeps the living design pages current" |

Well built: the kept-copy compare and the status check are described the same way in the skill, the usage page and the CHANGELOG, and the baseline edits of the earlier rounds stay inside the four cases.

Checks made:
- The Spec lens's spec-12 claim was checked against the lint by the lens: Code Drift rows carry a path, a value and a detail and no note.
- Results for run 20261202-165141 read by me: 8 of 8 PASS, 0 regressions against the baseline, $11.26, matching the PENDING row.

## Change risk

No file is HIGH (skill prose, tests, a changelog; no auth, authz, token, crypto, payment, external call, data migration or removed validation). The change-risk lens was not run. The file table above is the triage.

## Summary

Standards: 3 findings (1 suggestion, 2 nit); worst: the `str | set[str] | None` parameter that the body must branch on.
Spec: 5 findings (2 important, 2 suggestion, 1 nit); worst: spec-14 reopened, since an `unsettled:` return has no read that shows whether the helper edited the page; and `<repo>` is undefined where the new `git status` check uses it, so a wrong root reads as "clean".
Change risk: not run.
Round 2: spec-10, 11, 12, 13, 15, 16, 17, 18, 19, 20 and 21 confirmed (spec-20 with a residual raised as a new suggestion), spec-14 reopened, standards-15 not re-raised. The two important Spec findings are on the same item (5d to 5f) and are worth fixing together before merge; this report approves nothing.

needs-a-human: none (no auth, session, token or production-data finding; a spec resolved).

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
