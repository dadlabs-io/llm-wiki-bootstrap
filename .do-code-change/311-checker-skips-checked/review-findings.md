# Review report, round 4 (focused): the checker list leaves out entries already checked (task #311)

Change: `git diff bfb9b41 HEAD` without `.do-code-change/` (one row of `INSTALL-INVENTORY.md`), plus project-notebooks commit `cb2e2d05` (two pages), plus the sibling sites of spec-5, spec-6, spec-7 and standards-2. Fixed point of the whole change: `65949f2`. One part per axis. Notebook pages are under `C:/github.com/project-notebooks/notebooks/llm-wiki-bootstrap/wiki/project/architecture/`.

## Standards
- [suggestion] `INSTALL-INVENTORY.md:58` — the selection rules now follow the exception, so "whose raw is a transcript" can be read as describing the `fix` entries and not the spawn rule.
  - Quote: "except one already passed, or a `fix` marked corrected (2026-12-29, task #311), whose raw is a transcript of `min_transcript_minutes`+ (default 15)"
  - Fix, as the lens gave it: put the exception back at the end of the sentence, after "of the rest".
  - Reviewer's note: that order is the one spec-5 was raised against. Wording that meets both: "`/wiki-cycle` leaves out an entry already passed, or a `fix` marked corrected (2026-12-29, task #311), and spawns one for each other staged entry whose raw is a transcript of ..., or a raw of ..., and for 1 in `sample_every` ... of the rest".
- [suggestion] `INSTALL-INVENTORY.md:58`, `00-system-overview.md:124`, `30-the-research-cycle.md:22` and `:83` — S2 Duplicated Code / S7 Shotgun Surgery, a judgement call: the same skip rule is written out in four places the diff touched, and must be kept the same in each.
  - Quote: `30-the-research-cycle.md:83`, "An entry whose sidecar already holds a `pass`, or a `fix` marked corrected, is left out before those rules"
  - Fix: keep the full rule in the inventory row and the Step 2.6 section and have the two summaries point to it, or accept the repetition as house style.
  - Reviewer's note: the four places are in three files; the lens wrote "four files".

Checks made:
  - standards-2: the fix holds. `00-system-overview.md:124` is back to about 110 columns, in line with its neighbours, and line 125 keeps the indent.
  - Sibling of standards-2: none missed. Lines 22 and 83 of `30-the-research-cycle.md` are long, but were long before this fix, and that page does not wrap its bullets.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | n/a, prose only, no identifier added | changed lines read in context |
| S2 Duplicated Code | found | the same rule in four changed places |
| S3 Feature Envy | n/a, no code | diff read |
| S4 Data Clumps | n/a, no code | diff read |
| S5 Primitive Obsession | n/a, no code | diff read |
| S6 Repeated Switches | n/a, no code | diff read |
| S7 Shotgun Surgery | found, with S2 | the same four places |
| S8 Divergent Change | n/a, no code | diff read |
| S9 Speculative Generality | n/a, no code | diff read |
| S10 Message Chains | n/a, no code | diff read |
| S11 Middle Man | n/a, no code | diff read |
| S12 Refused Bequest | n/a, no code | diff read |
| G25 Magic numbers | clear | the literals are the existing defaults, dates and task numbers |
| F3 Flag Argument | n/a, no code | diff read |
| R1 Answers and mutates | n/a, no code | diff read |
| N7 Hidden Side Effect | n/a, no code | diff read |
| C5 Commented-out Code | clear | no commented-out statement in the changed lines |
| R26 New code nothing uses | n/a, no code added | diff read |

Well built: "a `fix` marked corrected" is now the same phrase in every changed place, replacing the vaguer "corrected".

## Spec
- [suggestion] `50-quality-and-promotion.md:270` — a missed sibling of spec-7: the page still says the checker reads every entry, with no exception.
  - Intent: requirements.md's decision, "an entry is skipped only when its sidecar shows `pass`, or `fix` with `corrected` true".
  - Implemented: the page says "It reads every entry with a raw since 2026-10-31 (task #236)"; the code skips first, `if not args.recheck and already_checked(nb, e):` (`scripts/wiki-cycle-scope.py:216`), before the pick rules (229-233).
  - Affected: a reader who expects each cycle to read every staged entry again.
  - Fix: "It reads every entry with a raw since 2026-10-31 (task #236), until it passes or its `fix` is marked corrected". (The lens's own wording added "once", which its spec-7 check shows to be untrue of an uncorrected `fix`; left out here.)
- [nit] `00-system-overview.md:60` — a second place on this page says every entry is checked, with no exception beside it.
  - Intent: the same decision.
  - Implemented: "ingest with `wiki-ingester` workers, check every entry with `wiki-checker`", against `scripts/wiki-cycle-scope.py:216`.
  - Affected: a reader of the Cycle summary who does not reach line 124.
  - Fix: "check every staged entry not yet passed or corrected with `wiki-checker`".
- [nit] `INSTALL-INVENTORY.md:58` — the exception now stands before every rule, but "whose raw is a transcript of ..." follows "a `fix` marked corrected" and can be attached to it.
  - Intent: plan.md's Solution, "Before the existing rules, `checker` reads each staged entry's sidecar and leaves out one whose verdict is `pass`, or `fix` with `corrected` true."
  - Implemented: the skip at `scripts/wiki-cycle-scope.py:216`, then the rules at 229, 231 and 233.
  - Affected: a maintainer reading the row as the rule for what the checker is sent.
  - Fix, as the lens gave it: move the exception to after "of the rest". Reviewer's note: that is spec-5's old place again; the wording in the first Standards finding meets both.

Checks made:
  - spec-5 (blocking): the fix holds. The exception stands before all three rules, as the code does; what remains is the nit above.
  - spec-6: the fix holds in the row, `00-system-overview.md:124` and `30-the-research-cycle.md:22`. No sibling missed: `wiki-checker.md:14` and `:20`, `wiki-cycle.md:47` and `:88`, and `INSTALL-INVENTORY.md:118` say "corrected" beside the check it belongs to. This settles round 3's first unverified item.
  - spec-7: the fix holds at `00-system-overview.md:234` and `30-the-research-cycle.md:179`, and the fixer's reason is right: `already_checked` (line 202) is False for an uncorrected `fix`, so it is listed again and "once each" would be untrue. Siblings were missed: the first two findings above.
  - Are the changed sentences true of `already_checked` and `cmd_checker`: all six are. The inventory row is true but can be misread, as said above.
  - The live `wiki-checker-config.json` holds `sample_every` 1, `min_raw_kb` 60 and `min_transcript_minutes` 15, so "these rules pick every entry with a raw" is true at the installed settings as well as the script's defaults.

| Claim | Verdict | Search |
|---|---|---|
| `INSTALL-INVENTORY.md:58` | found (nit) | row read against script 195-246 |
| `00-system-overview.md:124-125` | clear | read against script 202 and 216 |
| `00-system-overview.md:234` | clear | the same |
| `30-the-research-cycle.md:22` | clear | Grep "every entry", "corrected" in the architecture folder; script 216 |
| `30-the-research-cycle.md:83` | clear | `spot_checked` (192) is always true at 1; the skip comes first |
| `30-the-research-cycle.md:179` | clear | script 202 and 216 |
| spec-5 | clear, fix holds | script 216 before 229-233 |
| spec-6 | clear, fix holds | the three places and `30-the-research-cycle.md:83` |
| spec-7 | clear, fix holds at both named places | script 202 and 216 |
| Sibling: `50-quality-and-promotion.md:270` | found | page read whole |
| Sibling: `00-system-overview.md:60` | found | lines 59-61 read |
| Sibling: `30-the-research-cycle.md:164` | clear | it defines the setting's value 1 |
| Sibling: `wiki-checker.md:14`, `:18`, `:20` | clear | the exception is in the same paragraph; 18 defines the setting |
| Sibling: `wiki-cycle.md:47`, `:88` | clear | page read whole |
| Sibling: `INSTALL-INVENTORY.md:118` | clear | row read |
| Sibling: `cycle-step-return-format.md:63`, `:163` | clear | 163 says "a `fix` marked corrected" |
| Sibling: `CHANGELOG.md:16` | clear | says "a `fix` marked corrected" |
| Other mentions in the docs | clear | Grep of framework-docs, agents, seed, templates, wiki-seed, skills and `README.md`; other root files not searched again |

Well built: the skip runs before every pick rule, and the summary line's total counts the left-out entries, as the page says.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — |
| `00-system-overview.md` (project-notebooks `cb2e2d05`) | LOW (docs) | 1 | in full | in full | — |
| `30-the-research-cycle.md` (project-notebooks `cb2e2d05`) | LOW (docs) | 1 | in full | in full | — |

"In full" means every changed line was read. The Standards lens marked the two notebook pages "in part" because it did not open their unchanged rest; it listed every changed line as read, so it was not run again.
Files the earlier rounds reviewed and this fix left alone are out of this round, sibling sites aside.
No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 2 findings (2 suggestions). Worst: the inventory row's new order can be misread.
Spec: 3 findings (1 suggestion, 2 nits). Worst: `50-quality-and-promotion.md:270`, a missed sibling of spec-7.
Change risk: not run, no HIGH file.
Around lens: not run (focused round).
All four fixes hold. spec-7 left two siblings behind. No finding this round is labelled critical or important. Both axes name the inventory row; neither lens's own fix should be used as written, since it brings spec-5 back.

needs-a-human: none.

Report file: `C:/github.com/llm-wiki-bootstrap/.do-code-change/311-checker-skips-checked/review-report-round-4.md`

1-3. Changes made: none (review only), apart from this report file.

Risks or assumptions:
The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (That note was in my session context; the task brief itself asked for this file.)
Both lenses ran on their default model, with no retry.
The notes marked "Reviewer's note", and the reworded fix for `50-quality-and-promotion.md:270`, are mine and not a lens's.

Not completed:
No test and no install was run, as asked.
Root files other than `INSTALL-INVENTORY.md`, `CHANGELOG.md` and `README.md` were not searched for siblings.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
