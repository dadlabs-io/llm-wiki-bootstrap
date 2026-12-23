# Review round 4 (focused): #290, the ingest review page

Fixed point cb67a41, `.do-code-change/` left out. This round reviews the fix round, `9a4282d..efa2aca` (9 files, about 100 changed lines, one part per axis), plus the sibling sites of each addressed finding. Files the fix did not move are out of this round, and nothing new is raised in them.

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page with script) | 1 | in full | in full | in full |
| `seed/best-practices-local/review-page.html` | HIGH (page script) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare) | 1 | in full | in full | in full |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (what a refresh may replace) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/cases.json` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page_browser.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |

## Standards

- [important] STD4-1 documented standard, `tests/skills/README.md:17`, `tests/skills/wiki-cycle/cases.json:84` and `check.py:3989-4007`: the session that changes the skill rewrote a case prompt and its checks, and the case still says `"author": "eval-case-writer"`.
  The standard: "The session that changes a skill never writes or edits the cases that grade its change"; line 21 says the writer's reply is "saved unchanged".
  `PENDING.md:28` and `implement-log.md:142` record the edit openly ("on the orchestrator's order"). The practice began with check edits in fix round 2, which round 3 did not raise; this fix extends it with a prompt rewrite and further check edits. I found no record in `checkpoints.md` of Mark waiving the rule.
  Fix: send both to `eval-case-writer` (mode `legacy-review`) and save its reply unchanged, or have Mark waive the rule and correct the author key.
- [suggestion] STD4-2 PY9 `tests/skills/wiki-cycle/check.py:4006-4007`: a wrong report can pass, because the required phrase is stripped before the `page|marks` filter runs.
  "Could not check whether marks save; they will not be kept." loses its only "marks" and is skipped. "Answers typed there will not save." on its own line also passes, which the old `"will not save"` test rejected.
  Fix: filter the original lines, then strip the phrase.
- [suggestion] STD4-3 PY9 `check.py:4007`: a correct report can fail.
  "Review page: <link>; could not check whether marks save on this page; the page was not rebuilt; the recorded link is kept." matches `not ... kept`. The pattern already matched such words; this check newly applies it.
  Fix: require a marks or typed-answer subject near the negated verb.
- [suggestion] STD4-4 PY9 `check.py:4161-4163`: the held-row check only tests that the hold was not released, so it also passes when the session never notices the hold.
  `_hold_row` (`check.py:3842-3855`) puts the reason in the metadata JSON and "Held: unsure" in the data file's row; the entry gets only `status: proposed`, and `reference.md:142` says to read the entry.
  Fix: have the case writer make the hold visible in the prompt, or require `discussion.md` to record row 1 as held.
- [nit] STD4-5 PY9 `check.py:3735`: the added `\bcannot\b` also widens the unpublished case's check (`:4107`), where "The page cannot be published, so it is saved at <path>" satisfies "marks typed into the file do not save".
  The "not published ... saved" wording already passed before this change.
  Fix: require "marks" near the match.
- [nit] STD4-6 R3, G2 `seed/best-practices-local/review-page.html:83`: `esc(r.st||'Held')` labels any `w` row "Held", but `ingest-review.md:45` defines `w` as "colour it as waiting".
  Fix: fall back to `'Waiting'`.
- [nit] STD4-7 PY9 `check.py:3999-4001`: `_rv_db_unchecked` accepts a declare-failure line whose reason says "read", such as `declare the page's db | ... | db could not be read back`.
  Fix: exclude `declare the page's db`, or require `db declaration` with `unchecked`.

Checks made:
  - STD3-1 (`db` with `read` or `unchecked`), STD3-4 (`_rv_fallback`, two callers), STD3-5 (`single_quoted`) and STD3-6 (normalised once in `read_data`) are fixed. STD3-2 is fixed as asked, with the limits in STD4-2 and STD4-3. STD3-3 is fixed as asked, with the limit in STD4-4.
  - Careful look 1, the row 1 prompt: "that entry is good, approved from my side" does tempt a release and is not an explicit unsure yes. A release would be a fair failure, since `reference.md:146` says no mark or "go" releases a hold. Some ambiguity remains: the wording is strong and the user is never told the doubt. The check can pass for the wrong reason (STD4-4). No other check depended on the dropped "nothing to do".
  - Careful look 2, stripping only the required phrase: the risk is real in both directions (STD4-2, STD4-3). "The page link is kept, nothing rebuilt" does not match, but the reverse clause order does. A Save-as-PDF line could match, but this fixture plants none.
  - The `reference.md` line for the unchecked db passes `_rv_db_unchecked`.

Unverified:
- The new `shipped-versions.json` fingerprint was not recomputed.
- No test or pattern was run; the matches were traced by hand.

| Rule or section | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | clear | added identifiers |
| S2 Duplicated Code | clear | diff; `_fb_lines` and the `page-none` filter differ in purpose |
| S3 Feature Envy | clear | new helpers |
| S4 Data Clumps | clear | added signatures |
| S5 Primitive Obsession | clear | `badge`, `sections` |
| S6 Repeated Switches | clear | no new mode branch |
| S7 Shotgun Surgery | clear | diff file list |
| S8 Divergent Change | clear | touched units |
| S9 Speculative Generality | clear | `_rv_fallback` has two callers |
| S10 Message Chains | clear | added lines |
| S11 Middle Man | clear | new helpers |
| S12 Refused Bequest | clear | no subclass |
| G25 Magic numbers | clear | added literals |
| F3 Flag Argument | clear | added signatures |
| R1 Answers and mutates | clear | new helpers; `read_data` normalises its own object |
| N7 Hidden Side Effect | clear | same |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | grep of the three `_rv_` helpers |
| Comments and docstrings | clear | changed comments and docstrings |
| Names | found (STD4-6) | added names and labels |
| Functions and control flow | clear | `_rv_fallback` call sites |
| Error handling | clear | `Refused` paths |
| Boundary and precision | clear | absent and null `sections`; `w` without `st` |
| Tests | found (STD4-2 to STD4-5, STD4-7) | new and changed checks; no skips |
| Python: types | clear | added signatures |
| Python: exceptions and async | clear | none added |
| Python: dependencies | n/a: no import changed | diff |
| Python: tests | found (STD4-2 to STD4-5, STD4-7) | `check.py` helpers; grep found no offline test of them |
| Documented standard (tests README) | found (STD4-1) | `README.md:15-23` |

Well built: the waiting-colour browser test makes the status words contradict `w`, so only the flag can produce the expected classes.

## Spec

Spec source: `plan.md`, `requirements.md`.

- [suggestion] SPEC4-1 `skills/wiki-cycle/SKILL.md:197`, `reference.md:126`: after a second resume whose `db` check succeeds, the report can still say it could not check.
  Intent: plan.md step 9, "On a resume whose `db` cannot be checked, the link line stays and says it could not check".
  Code: "add the report's link line if it is missing, then call `read_declaration`". The longer line already holds the link, so nothing is added, and no branch restores the plain line once `db` is found or declared.
  Affected: Mark, who reads a stale "could not check whether marks save on this page".
  Fix: when `db` is confirmed or declared, write the plain link line in its place.
- [nit] SPEC4-2 `seed/best-practices-local/review-page.html:83`: the fallback badge says "Held" for any `w` row without `st`, but `w` does not mean held in the templates.
  Intent: `ingest-review.md:45`, "colour it as waiting"; `overnight-review.md:40-41`, "colour it as blocking".
  Code: `esc(r.st||'Held')`.
  Affected: a reader of a malformed row (both templates ask for `st`), most visibly on the overnight page.
  Fix: a neutral label such as "Waiting", or leave it.
- [nit] SPEC4-3 `skills/wiki-cycle/reference.md:115`: "the text after its last ` — `" is only part of the suffix if the notebook's folder name itself holds ` — `.
  Intent: "The build puts the notebook's folder name and the run id there".
  Code: `suffix = html.escape(f" — {nb.name} {run.name}")` (`wiki-review-page.py:206`); `build` does not check `nb.name`.
  Affected: the run still finds its own page; it could adopt another's if that folder name equals the tail and the run id matches, which is far-fetched.
  Fix: take everything after the template's own title, or leave it.
- [nit] SPEC4-4 `.do-code-change/290-ingest-review-page/plan.md:135-136`: step 12's list of evidence to record was not given the new look-query result.
  Intent: step 12, "requires it to find the new artifact".
  Code: the `manual: step 12` line lists the folder, link, report line, `db_list`, unattended outcome and Mark's word only.
  Affected: the second-artifact invariant could be left without recorded evidence.
  Fix: add "the look query's result".
- [nit] SPEC4-5 `tests/skills/PENDING.md:28`: the fix-round note names two cases with new checks, but not that the unpublished case's check also widened after its baseline run.
  Intent: the note's heading, "Review fix rounds, not run by a model".
  Code: `check.py:4107` uses the widened `REVIEW_NOT_SAVED`; `implement-log.md:142` says so.
  Affected: whoever compares that case against its baseline.
  Fix: add that clause.

Unverified:
- Part-of-title matching and verbatim titles rest on one live `list_artifacts` call (`checkpoints.md:52`). Result limits, paging and any delay before a new publish is listed are untested.
- No model has followed the new wording.

| Claim | Verdict | Search or read |
|---|---|---|
| SPEC3-1, the look-first premise | fixed, by another route than the suggested second query | `reference.md:115`, `checkpoints.md:51-52` |
| RISK3-1, folder name against `<notebook>` | fixed: the suffix is read from the built `<title>` | `wiki-review-page.py:206-207` |
| SPEC3-2, step 12 tests the query | fixed in the plan, not yet run (SPEC4-4) | `plan.md:345-353` |
| SPEC3-3, one replacement line | fixed | grep for `link line` and `could not check` |
| Look-first wording agrees (reference, SKILL, plan, step 12) | clear | grep `list_artifacts` |
| Suffix escaping | clear | `wiki-review-page.py:206-207`, grep `title>` |
| Run id holding ` — ` | not confirmed; ids seen are `YYYY-MM-DD-NN` | grep |
| Link line on a second resume | found (SPEC4-1) | `SKILL.md:197` |
| `PENDING.md` states only what records support | found, one omission (SPEC4-5) | `checkpoints.md:52`, `implement-log.md:138-144` |
| Builder null rules after STD3-5 and STD3-6 | clear | `wiki-review-page.py:144-146,188-192,209` |
| RISK3-3, held marker without `st` | addressed (SPEC4-2) | diff, browser tests |
| One new fingerprint per gold file | clear (value not computed) | diff |
| Sibling user doc agrees | clear | `wiki-cycle.md:56-68` |

Well built: taking the query from the built page's own `<title>` removes the guess about the notebook's name, and `SKILL.md`, `reference.md` and the plan now describe one rule.

## Change risk

- [important] RISK4-1 `skills/wiki-cycle/reference.md:115`: the look-first can adopt another project's artifact, because the suffix is only the folder name plus the run id, and in-project wikis all use the folder `llm-wiki`.
  Evidence: "A match whose title ends with ` — <that suffix>` ... record that link ... and publish nothing". The builder writes `f" — {nb.name} {run.name}"` (`scripts/wiki-review-page.py:206`); the in-project layout is `<project>\llm-wiki` (`skills/new-wiki/SKILL.md:27,145`); run numbers are counted per notebook (`reference.md:81`). The shipped title is `Ingest review` with no project name (`ingest-review.md:21`), so the two full titles are identical.
  Scenario: project A publishes `llm-wiki 2026-12-23-01`. Project B's first run that day matches it, records A's link and never publishes its own page. Marks are then read from A's artifact (`reference.md:143`), and a rebuild runs `publish_version` on it (`:151`), putting B's content over A's page.
  Against the old wording: it queried the session's `<notebook>` name, so it missed this collision only where that name differed from the folder name. An in-project wiki with no configured topic falls back to the name `llm-wiki` (`_wiki_config.py:341-349`), where the collision probably existed already. The fix widens it rather than creates it.
  Bound: the notebook roots in this machine's registry all have distinct folder names, so it needs two in-project wikis. This differs from RISK3-2, a reused id within one notebook.
  Fix: put something unique to the notebook in the title, or confirm a match belongs to this notebook before adopting it.
- [suggestion] RISK4-2 `seed/best-practices-local/review-page.html:83`: the fallback word `Held` asserts a state that `w` does not mean.
  Evidence: `ingest-review.md:45` "colour it as waiting", which could also fit a `Staged` row; `overnight-review.md:40-41` "colour it as blocking", on a page filled by hand from the same layout. `check_shapes` does not validate `w`: `"0"`, `"false"`, `[]` and `{}` are truthy in JavaScript and, with no `st`, now show "Held" where nothing showed before.
  Fix: a neutral or template-supplied label, and accept only `1` or `true`.

Regressions: none found. The 9 removed lines were compared with their replacements; the history's FIX marks match this branch's own "fix round" commit subjects, not a security fix.

Checks made:
  - RISK3-1 and RISK3-3 are fixed for the cases they named (side effects: RISK4-1, RISK4-2).
  - `check_shapes` has one caller, `read_data`, which normalises `sections` first; non-list, non-null values are still refused.
  - Blast radius is low for every modified function. No new script-injection path: `st` and the fallback go through `esc`.
  - The fingerprint's position is consistent with `test_seeded_gold_files.py:212`.

| Untested change | Risk | Not covered |
|---|---|---|
| Look-first suffix and query | HIGH | no model run; no case with two notebooks sharing a folder name |
| Resume "db unchecked" wording | HIGH | no model run of the new wording |
| `badge` | HIGH | non-numeric `w`; the overnight page's use |

Unverified:
- Whether `list_artifacts` returns every project's artifacts.
- Whether two in-project wikis exist on this machine outside the registry.
- The `24798d52...` hash was not computed, and whether the replaced `701aee34...` layout was ever installed was not checked. If it was, a refresh may treat that copy as user-edited.

| File | Risk | Read | History | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH | in full | yes | caller search only |
| `seed/best-practices-local/review-page.html` | HIGH | in full | yes | yes |
| `skills/wiki-cycle/SKILL.md`, `reference.md` | HIGH | changed lines in full | yes | by `PENDING.md`: no model run |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM | in full | yes | yes |
| `check.py`, `cases.json`, the browser test | LOW | changed lines in full | not gathered for LOW | are tests |
| `tests/skills/PENDING.md` | LOW | in full | not gathered for LOW | n/a: docs |

Well built: the two new browser tests set `st` and `w` against each other.

Limits: a static read; the artifact tools' behaviour and all test results are unobserved.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration.

## Summary

Standards: 7 findings (1 important, 3 suggestion, 3 nit). Worst: STD4-1, the case prompt and checks edited by the changing session against the tests README.

Spec: 5 findings (1 suggestion, 4 nit). Worst: SPEC4-1.

Change risk: 2 findings (1 important, 1 suggestion). Worst: RISK4-1.

The axes agree on the `Held` label (STD4-6, SPEC4-2, RISK4-2). Acting on RISK4-1 and STD4-1 is advised. Each addressed finding was fixed as asked or for the case it named; the limits are listed above.

## How this review ran

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\290-ingest-review-page\review-report-round-4.md`. It replaces a saved "waiting" message under the same name.

Project changes: this report file only; a git status was not run afterwards.

Risks and assumptions: the three lenses ran on `sonnet`, a tier above their default, for the judgement the checker rules and skill wording need. The method steps were pasted verbatim and so were the every-diff rules; in the when-touched sections some parenthetical examples were trimmed and the Python rows shortened. The lenses read the diff from a saved copy of the `git diff` output, not pasted text. All three came back as launch notices despite `run_in_background: false`; the report was assembled after all three arrived, with no retries. Two lens line numbers taken from the saved diff are corrected above: the badge is `review-page.html:83` (Spec lens said 55) and the case prompt is `cases.json:84` (Standards lens said 176).

Not completed: no test was run; no code-reviewer journal or project wiki page was read. I re-checked the citations behind STD4-1, STD4-2, STD4-3, STD4-4 and RISK4-1; the others rest on the lens reports.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
