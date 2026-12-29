# Review report, round 3 (focused): the checker list leaves out entries already checked (task #311)

Change: `git diff 940602b HEAD` without `.do-code-change/` (three wording edits), plus project-notebooks commit `113face4` (two sentences), plus the sibling sites of spec-4. Fixed point of the whole change: `65949f2`. One part per axis.

## Standards
- [nit] `00-system-overview.md:124` (project-notebooks, `notebooks/llm-wiki-bootstrap/wiki/project/architecture/`) — the edited list item runs to about 134 columns while its neighbours wrap near 120.
  - Quote: "5. **Cycle** sends every staged entry with a raw, except one already passed or corrected, to a `wiki-checker` agent; an entry with an"
  - Fix: rewrap the item at the page's usual width.

Checks made:
  - spec-4's wording: both places now say "reads no sidecar" (`scripts/wiki-cycle-scope.py:51`, `CHANGELOG.md:16`). A Grep for "reads none" in both repositories, `.do-code-change/` left out, finds none about `--recheck`.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | no identifier added |
| S2 Duplicated Code | clear | the edited wording appears once per file |
| S3 Feature Envy | clear | no function body changed |
| S4 Data Clumps | clear | no data changed |
| S5 Primitive Obsession | clear | no domain value added |
| S6 Repeated Switches | clear | no branch added |
| S7 Shotgun Surgery | clear | wording only, one rule described in five documents |
| S8 Divergent Change | clear | no code added |
| S9 Speculative Generality | clear | no code added |
| S10 Message Chains | clear | no code added |
| S11 Middle Man | clear | no code added |
| S12 Refused Bequest | clear | no class changed |
| G25 Magic numbers | clear | no literal added |
| F3 Flag Argument | clear | `--recheck` predates this diff, which only describes it |
| R1 Answers and mutates | clear | no function changed |
| N7 Hidden Side Effect | clear | no function changed |
| C5 Commented-out Code | clear | none added |
| R26 New code nothing uses | clear | no function, class or constant added |
| Comments and docstrings (C1, C2, C3, R2) | clear | docstring lines 44-51 and 208-210 read against `cmd_checker`; the inventory row's date and task number are the house form |
| Python: types (PY1-PY3) | n/a, only a docstring phrase changed | diff read |
| Python: exceptions and async (PY4-PY6) | n/a, only a docstring phrase changed | diff read |
| Python: dependencies (PY7, PY8) | n/a, only a docstring phrase changed | diff read |
| Python: tests (PY9-PY11) | n/a, no test changed | diff read |

Well built: the checker code and its docstring state the same rule, including that `--recheck` reads no sidecar.

## Spec
- [important] `INSTALL-INVENTORY.md:58` — the new exception attaches to the spot-check clause, not to the whole spawn rule, so the row can be read as still sending an already passed long transcript or big raw to a checker.
  - Intent: requirements.md's decision, "an entry is skipped only when its sidecar shows `pass`, or `fix` with `corrected` true", for any staged entry; plan.md's Solution, "Before the existing rules, `checker` reads each staged entry's sidecar and leaves out one whose verdict is `pass`, or `fix` with `corrected` true."
  - Implemented: the row says "and for 1 in `sample_every` (default 1, so all) of the rest (2026-10-23, task #202), except an entry already passed or corrected (2026-12-29, task #311)". The code excludes before every rule: `if not args.recheck and already_checked(nb, e):` (`scripts/wiki-cycle-scope.py:216`) runs before the transcript test (229) and the size test (231).
  - Affected: a maintainer who reads the inventory row as the rule for what the checker is sent.
  - Fix: move the exception to the front: "`/wiki-cycle` spawns one per staged entry, except one already passed or a `fix` marked corrected (2026-12-29, task #311), whose raw is a transcript of ...".
- [suggestion] `INSTALL-INVENTORY.md:58`, `00-system-overview.md:124`, `30-the-research-cycle.md:22` — a bare "corrected" does not say it belongs to a `fix` verdict.
  - Intent: requirements.md, "`fix` with `corrected` true".
  - Implemented: "except one already passed or corrected" on the two notebook pages, "except an entry already passed or corrected" in the row; the code asks for `chk.get("verdict") == "fix" and bool(chk.get("corrected"))` (`scripts/wiki-cycle-scope.py:202`), and `30-the-research-cycle.md:83` says "a `fix` marked corrected".
  - Affected: a reader could take "corrected" for any edited entry.
  - Fix: "except one already passed, or a `fix` marked corrected" in all three places.
- [suggestion] `00-system-overview.md:234` and `30-the-research-cycle.md:179` — both pages still say the checker reads "now on every entry", which, read across cycles, sits badly with the new exception.
  - Intent: requirements.md's decision above.
  - Implemented: "Only the checker reads prose against the raw, now on every entry." (`30-the-research-cycle.md:179`), against the skip at `scripts/wiki-cycle-scope.py:216`. The lens calls this arguable, since each entry is still read once.
  - Affected: a reader comparing the two sentences on one page.
  - Fix: "now on every entry, once each".

Unverified:
  - `skills/wiki-cycle/wiki-seed/wiki-cycle.md:88` ("passed, or corrected since") and `agents/wiki-checker/wiki-seed/wiki-checker.md:20` ("when it passed or was corrected since") may carry the same bare "corrected"; they are outside this round and the lens did not read them in full.
  - Whether `test_cycle_scope.py` passes, and whether the refresh reports installed and current: not run.

Checks made:
  - Does the spec-4 fix hold: yes. Under `--recheck` line 216 never calls `already_checked`, and `staged()` lists only `*.md` (`scripts/_cycle_common.py:31-34`), so no sidecar is read.
  - Was a sibling missed: no. No other "reads none" about `--recheck` remains; `30-the-research-cycle.md:83` already said "reads no sidecar".
  - Is the inventory row true: its numbers are (15 minutes, 60 KB, 1 in 1, matching the script's defaults and `wiki-checker-config.json`); where the exception attaches is not, as the first finding says.
  - Are the two notebook sentences true: yes at the shipped defaults, where `sample_every` 1 picks every staged entry with a raw. The bare "corrected" is the second finding.

| Claim | Verdict | Search |
|---|---|---|
| spec-4 fix | clear | Grep "reads none"; script line 51 and `CHANGELOG.md:16` read |
| Siblings of spec-4 | clear | the same Grep, `.do-code-change/` left out |
| Inventory row against `cmd_checker` | found | row 58 read against script 195-246 |
| Notebook sentences against `cmd_checker` | found | overview 115-134 and cycle page 15-29 read; Grep "now on every entry" |
| Help text names `--recheck` | clear | script 8, 44-51, 208-210 |
| Decision: skip only `pass` or a corrected `fix` | clear | script 195-205, 216-217 |
| Decision: an unreadable sidecar stops and names the file | clear | script 203-204, before `write_scope` |
| Summary line's shape and total | clear | script 241-243 |
| Exclusion: the semantic scope is unchanged | clear | script 134-141, `_cycle_common.py:31-34` |
| Plan's expected test outcomes | not looked at this round | the test file is not in the diff |
| Framework doc and usage pages | not looked at this round | not in the diff |

Well built: the skip is one small function, and its one catch-all stops before any scope file is written.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-cycle-scope.py` | LOW this round (docstring only) | 1 | in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — |
| `00-system-overview.md` (project-notebooks `113face4`) | LOW (docs) | 1 | in full | in full | — |
| `30-the-research-cycle.md` (project-notebooks `113face4`) | LOW (docs) | 1 | in full | in full | — |

"In full" means every changed line was read. The Spec lens marked four files "in part" because it did not open their unchanged rest; it listed every changed line as read.
Files the earlier rounds reviewed and this fix left alone are out of this round.
No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 1 finding (1 nit). Worst: an overlong line in the system overview page.
Spec: 3 findings (1 important, 2 suggestions). Worst: the inventory row's exception reads as covering only the spot check.
Change risk: not run, no HIGH file.
Around lens: not run (focused round).
The spec-4 fix holds and no sibling was missed. The important finding is in wording this round added; worth fixing before the change closes.

needs-a-human: none.

Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/311-checker-skips-checked/review-report-round-3.md`

1-3. Changes made: none (review only), apart from this report file.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (That note was in my session context; the task brief itself asked for this file.)
Both lenses ran on their default model, with no retry.

Not completed:
No test and no install was run, as asked.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
