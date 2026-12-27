# Review round G-2: the fixes of round G-1 (298-ingest-review-page-patch)

Focused round. Scope: `git diff f237557 9c5aaf4` on `PENDING.md`, `implement-log.md`, `checkpoints.md` and `parked.md`, and notebook commit `343eb5c3` (two living pages). One part, wording only. Files round G-1 reviewed and the fix left alone are out of the round.

| Finding of G-1 | Result |
|---|---|
| standards-60 (four headings) | fixed; small inaccuracies in the new headings, below |
| standards-61, spec-35, around-7 (baseline counts) | fixed: 17 new, 1 first entry, 3 replaced; the total "22" needs a word, below |
| standards-63 (date on page 50) | not fixed: the new text gives an install that has not happened |
| standards-65 (`--lint-only`) | fixed; the sentence reads badly, below |
| spec-33 (runs on the final text) | fixed and true |
| spec-34 (a "no" to an unsure repo) | fixed and true |
| spec-36 (page-data in the list) | fixed |
| spec-37 (runs left out of the log) | fixed and true |
| spec-38 (where the report names lost marks) | fixed and true |
| standards-62, standards-64 | open on purpose; both are in `parked.md` |

## Standards
- [important] `50-quality-and-promotion.md:112` (notebook): "(since task #298, installed 2026-12-27; ...)" states an install that has not happened, so standards-63 is not closed.
  - Case: the installed `C:/Users/mark/.claude/skills/wiki-promote/SKILL.md` lacks the new sidecar lines; the install is plan step 26, after verify.
  - Fix: "(since task #298, 2026-12-26; before, the hand steps deleted the sidecar)", the date `PENDING.md:29` gives.
- [nit] `30-the-research-cycle.md:176` (notebook): "(`--lint-only` builds no page was scored on an earlier run's sessions, not a new one)" reads as a broken sentence.
  - Fix: "(the `--lint-only` case, which builds no page, was scored on an earlier run's sessions, not a new one)".
- [nit] `tests/skills/PENDING.md:28`: "Each of these 22 entries" follows a list of 17 + 1 + 3 = 21; 22 is right only with the unchanged page-data entry, which the text does not say.
  - Fix: "Each of these 21 entries, and page-data, is the kept session scored ...".

Checks made:
  - The lens also raised `30-the-research-cycle.md:176` as important, saying the situation "saving marks cannot be switched on" has no run. Not upheld: it is the failed-`db` case, `20261227-111733`, passing on both models (`implement-log.md`, step 21, item 1).
  - The lens also raised the date 2026-12-27 at `30-the-research-cycle.md:178` as important. Not upheld: the fix did not touch that line, and it covers all of task #298's fixes, the last of which was committed on 2026-12-27 (`6379e4e`).

| Rule | Verdict | Search |
|---|---|---|
| S1 to S12, G25, F3, R1, N7, C5, R26 | n/a | prose only, no program code |
| Four headings (`tests/skills/README.md`, "Reporting a measurement") | clear | both #298 rows carry all four; their content is judged under Spec |
| `CLAUDE.md` conventions | clear | no date or timestamp code touched |
| True dates on the living pages | found | the first finding |
| Open items parked | clear | `parked.md`, last item |

Well built: both rows now open with the four headings, and the total cost adds up from the sessions.

## Spec
- [important] `50-quality-and-promotion.md:112` (notebook): "installed 2026-12-27" records the install as done.
  - Intent: plan step 27, the pages "describe the behaviour as it will be once installed"; step 26, the install, comes later.
  - Implemented: a dated past event, while the installed skill still deletes the sidecar.
  - Affected: a reader takes the reject fix as live; if the install slips a day, the date stays wrong.
  - Fix: the same as under Standards, drop "installed".
- [suggestion] `tests/skills/PENDING.md:28`, Compared with: "one rebuild case red then green against it", while the same row says "So it is not a clean red then green".
  - Intent: the README's heading says what the result is measured against. Implemented: it states a result the row denies (the old copy passed on Opus in `20261227-000410`).
  - Affected: someone reading only the headings. Fix: "one rebuild case on both copies, not a clean red then green".
- [suggestion] `tests/skills/PENDING.md:28`, n: "44 suite sessions, one per case, model and copy" is wrong on the second half.
  - Intent: the README asks for "how many runs of each". Implemented: 44 sessions cover 38 combinations; six are repeats (`-190018` Sonnet; Opus on the old copy in both `-000206` and `-000410`; `-111333` and `-111733`, two each).
  - Affected: whoever compares n. Fix: "44 suite sessions over 38 combinations of case, model and copy, six of them reruns".
- [nit] `tests/skills/PENDING.md:29`, Cost: "$3.18" adds two rounded figures; the eight sessions cost $3.1716.
  - Fix: "$3.17".
- [nit] `tests/skills/PENDING.md:28` and `:29`, Cost: dollars only, where the README asks for "Dollars and minutes, in all."
  - Fix: add the minutes from the run reports.

The lens also raised the "22 entries" count and the broken `--lint-only` sentence; each is listed once, under Standards.

Unverified:
  - That every offline re-score passes: not scored again in this round (round G-1 did, 44 of 44).
  - The parked note that the undated `PENDING.md` text on wiki-cycle's first baseline is out of date: not checked against that run.

Checks made:
  - Sessions and costs, from each session's `cost_usd`: 44 suite sessions, $44.41, plus $0.09 (from the log) for the session outside the suite, is the row's $44.50. wiki-promote: 8 sessions.
  - The two edited passages of `reference.md` in every kept sandbox: equal to the final text in `-111733` and the six talk and resume runs, on both models; different in every other #298 run, `-111333` and `-000206` included.
  - The stand-in's call logs: `db` failed to be declared only in `-001633` and `-111733`.
  - The lens raised "which happened only in `20261227-001633`" (`PENDING.md:28`) as important, because `-111733` failed there too. Not upheld: the sentence is about the runs that read an earlier wording ("They were not rerun"), `-111733` is not one of them, and the next sentence describes its failed declaration.
  - The baselines at f279a04 and 9c5aaf4: wiki-cycle 44 to 62 on both models, 18 added (one of them a case already in `cases.json` at df35476), 3 changed, none removed; wiki-promote 5 to 6.
  - Notebook commit `343eb5c3` holds the changes `checkpoints.md` names.

| Claim | Verdict | Search |
|---|---|---|
| Runs that read the final text (`PENDING.md:28`) | clear | the sandbox comparison above |
| Compared with, n, Cost | found | session files; README, "Reporting a measurement" |
| Baseline counts | clear | the four files at both commits; the "22" is under Standards |
| "Re-scored offline" list | clear | page-data removed |
| `implement-log.md:320` | clear | read against the step 21 list and the sandbox comparison |
| Page 50, the "no" sentence | clear | `reference.md:146`, `tests/skills/wiki-cycle/check.py:4752` |
| Page 50, the install date | found | the installed skill against the source |
| Page 30, Needs you and Fallbacks | clear | `reference.md:124` |
| Page 30, 13 situations pass on both models | clear | `implement-log.md` step 21; the reports of the 12 runs, and the saved run for `--lint-only` |
| Sibling sites on pages 30 and 50 | clear | Grep for reject, unsure, fake: no other line says an unsure repo is rejected |

Well built: the corrected list of runs matches the kept sandboxes exactly.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `tests/skills/PENDING.md` | LOW (test record) | 1 | in full | in full | — |
| `implement-log.md` | LOW (run notes) | 1 | in full | in full | — |
| `checkpoints.md` | LOW (run notes) | 1 | in full | in full | — |
| `parked.md` | LOW (run notes) | 1 | in full | in full | — |
| notebook `30-the-research-cycle.md` | LOW (docs) | 1 | in full | in full | — |
| notebook `50-quality-and-promotion.md` | LOW (docs) | 1 | in full | in full | — |

"In full" means every changed line, from the diff or as quoted in the brief; the lenses called most files "in part" because the unchanged rest was not opened. No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
- Standards: 3 findings (1 important, 2 nits). Worst: page 50 gives an install date for an install that has not happened.
- Spec: 5 findings (1 important, 2 suggestions, 2 nits). Worst: the same sentence.
- Change risk: not run, no HIGH file.
- Around lens: not run, focused round.

Both axes agree on the one blocking defect, a single word on page 50. The other six findings are wording and figures in `PENDING.md` and one sentence on page 30. Page 50 needs its fix before the slice closes, and the others are cheap to fix in the same edit.

needs-a-human: none.

Report file: `C:\github.com\llm-wiki-bootstrap\.do-code-change\298-ingest-review-page-patch\review-report-round-G-2.md`. State changes, decisions and handoffs: none (review only), apart from this file.

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - Three findings the lenses labelled important were not upheld, and one (Compared with) is reported as a suggestion instead of important, because the row itself states the true result. Each is named above with the reason, except this last one, which is named here.
  - The install state was checked during this round; the page's date would become true if the install runs on 2026-12-27.
  - I used more shell calls than my budget of 12, for the cost, wording and baseline comparisons the brief asked for.

Not completed:
  - No lens is missing. No session was scored again.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
