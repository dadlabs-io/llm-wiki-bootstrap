# Review report, round 2: 259-wrap-up-living-pages

Fixed point ab21ac6 (merge-base equals it), HEAD 24e7c03 (fix commit). A focused round: the lenses saw the fix-round diff (f344255..24e7c03) of the six moved files plus each addressed finding's sibling sites, and raised nothing in files the fix left alone (cases.json, the seed fixture, PENDING.md's earlier text). Spec source: requirements.md, plan.md, checkpoints.md. Both lenses (`code-reviewer-lens`, unnamed, default tier) were spawned with `run_in_background: false`; the harness ran them in the background anyway, so the review waited for both completion notifications. No untracked files. `git status` was clean.

## File table

Moved by the fix round: CHANGELOG.md, skills/wrap-up/SKILL.md, skills/wrap-up/wiki-seed/wrap-up.md, tests/skills/wrap-up/check.py, baseline-opus.json, baseline-sonnet.json (about 590 changed lines in the fix diff, one part per axis). Untouched by the fix and so out of the round: cases.json, fixtures/seeds/decision-retry-budget-sixty.md, tests/skills/PENDING.md.

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| skills/wrap-up/SKILL.md | MEDIUM (skill prose that decides state and the closing line) | 1 | in full | in full | not run |
| skills/wrap-up/wiki-seed/wrap-up.md | LOW | 1 | in full | in full | not run |
| tests/skills/wrap-up/check.py | LOW (tests) | 1 | in full (every changed line) | in full (every changed line) | not run |
| baseline-opus.json, baseline-sonnet.json | LOW (generated) | 1 | in full (changed hunks) | in full (changed hunks) | not run |
| CHANGELOG.md | LOW (record) | 1 | in full (changed line) | in full (changed line) | not run |
| cases.json, seed fixture, PENDING.md | LOW | not in the fix diff | — | — | — |

No file is HIGH.

## Round-1 findings: confirmed or reopened

| id | status | evidence |
|---|---|---|
| standards-1 | not re-raised | Mark's plan choice B; ledger entry still `open`, decided |
| standards-8 | not re-raised | declined by the eval-case-writer (baselines key on the legacy check names) |
| standards-2 | confirmed fixed | SKILL.md 5e: "Write each brief out in full (never paste items 2 to 4, which name things a helper lacks); it holds:" |
| standards-3 | confirmed fixed | Step 5: "`<n>` and `<m>` cover the pages you handled yourself ... `<k>` counts only the other flagged pages" |
| standards-4 | confirmed fixed | 5f: "**Rejected** ... restore the kept copy" and "**`unsettled`**: restore the kept copy if the helper edited the page anyway" |
| standards-5 | confirmed fixed | CHANGELOG: "none to run now; nothing was installed, the install is deferred to task #269 (the requirements' Exclusions)" |
| standards-6 | partly: reopened as a nit | item 4 now defines "Exempt pages" and item 5 and Step 7 point to it; 5b ("they exempt nothing the final check flags") and the usage page still restate it |
| standards-7 | partly: reopened as a suggestion | helpers extracted (`_staged_header`, `_staged_entry_problems`, `_would_promote`), but the two entry points still run the same flow |
| standards-9 | partly: reopened as a suggestion | `RETRY_NEW_RE` and `_is_whole_read` fixed; the four-line window and "any `?` after the page name" remain |
| standards-10 | confirmed fixed | `last = (report.strip().splitlines() or [""])[-1].strip()` |
| standards-11 | mostly fixed: two new items under Standards | `_PageSpec`, `LivingCounts`, `_helper_page_trace_before_only` in place; `_staged_entry_problems` returns an unnamed 5-tuple and `_Final(...)` is built from 12 positional arguments |
| standards-12 | confirmed fixed | `CONFLICT_NOTE_NAME`; Grep for `NOTE2` in check.py: no match |
| standards-13 | confirmed fixed | usage page: "`(<the question for each>)`" and "joined to any other reason with `; `" |
| standards-14 | confirmed fixed | "# ---- final living-page check: a flagged page ..." has no date; Grep for `2026-12-02` in check.py: no match |
| spec-1 | confirmed fixed in the skill | 5e: "never to touch the handoff or any other file"; the plan text still says "pasted verbatim" (raised below) |
| spec-2 | partly: reopened | 5f now reads `git -C <repo> diff -- <page>` where the page is tracked and clean; CHANGELOG does not mention it; the condition narrows Decision 3 (raised below) |
| spec-3 | confirmed fixed | item 4: "add the page and its question to that section now (rewrite the section in `handoff.md`, keeping it the last one)"; 5f's `unsettled` bullet does the same; SKILL.md:108 says WAITING ON YOU is always the last section |
| spec-4 | confirmed fixed | "Every flagged page that is not exempt (item 4) is revised; lack of time, room or context is never a reason" |
| spec-5 | partly: reopened as a suggestion | the brief's "link the note the lint named under History" has no answer for a Code Drift page, which has no note |
| spec-6 | confirmed fixed | Step 5 counts paragraph defines `<n>`, `<m>`, `<k>`, `<r>`, `<s>`, `<u>`; `<x>` is left undefined (raised below) |
| spec-7 | confirmed fixed | `_is_whole_read`: `not inp.get("limit") and not inp.get("offset")` |
| spec-8 | confirmed fixed by the Spec lens (the question must follow the page name inside its own item); the Standards lens reopens the residual window (see standards-9) | `_waiting_items_naming`, `_item_asks` |
| spec-9 | confirmed fixed | usage page: "the session's own, or one a helper returns with its question, whose edit, if any, the session restores" |

## Standards

- [important] `tests/skills/wrap-up/check.py` and `baseline-opus.json`, `baseline-sonnet.json` (documented standard, `tests/skills/README.md` lines 17 and 21): "The session that changes a skill never writes or edits the cases that grade its change" and "What comes back is saved unchanged". The fix commit edits `check.py`, refactors `_check_staged_entries`, which existing kinds also call (lines 814, 915, 1012), and renames check keys in both baselines by hand, keeping the `true` values: `-"the report does not end the wrap-up as INCOMPLETE": true` becomes `+"the report's last line is not a WRAP-UP INCOMPLETE line": true`, where `--save-baseline` or `as_baseline()` from a run would write them.
  Fix: have the eval-case-writer redo the fix-round changes to the checks (replay mode) and regenerate the four cases' baseline entries from a passing run; or record that the rule was set aside for the fix round.
  Unverified: who wrote the fix-round `check.py` hunks. This is not the decided standards-1 question (the kind replacement): it concerns the round-1 fix edits.
- [suggestion] `check.py:1226` and `:794` (S2, S9): `_check_staged_seeded` and `_check_staged_entries` still run the same flow (`_staged_header`, `_staged_entry_problems`, `_would_promote`) and differ only in how many checks they report. The `set` branch added to `_check_staged_entries`, `seeded = {living} if isinstance(living, str) else set(living or ())`, has no caller: Grep finds callers at lines 814, 915 and 1012, passing nothing or a `str`.
  Fix: keep one entry point, and drop the unused `set` form if the seeded variant stays separate.
- [suggestion] `check.py:760` (S14): `_staged_entry_problems(...) -> tuple[list, list, list, list, list]` returns five same-typed lists read by position, the unnamed-tuple shape standards-11 asked to remove.
  Fix: return a NamedTuple with named fields.
- [suggestion] `check.py` construction of `_Final(case, run, ctx, add, _load(...), _load(...).today_label(), wiki, seeds, htext, report, line, counts)` (S14): twelve positional values of mixed types.
  Fix: pass keyword arguments at the construction site.
- [suggestion] `check.py:1277` (G26): `class _Final` types `add: object` and `gate: object`; `object` is not callable, so each `f.add(...)` fails a type check.
  Fix: `add: Callable[..., None]`, `gate: ModuleType`. Unverified: matters only if pyright covers `tests/`.
- [suggestion] `check.py:1055` (G17): `from typing import NamedTuple` sits between function definitions, away from the import block at lines 26-36.
  Fix: move it into the import block.
- [suggestion] `check.py:1256` (PY9, partly fixes standards-9): `for nxt in lines[i + 1:i + 4]:` keeps a four-line window and `return "?" in tail or bool(re.search(r"unsettled\s*:\s*\S", tail, re.I))` accepts a `?` anywhere after the page name in that block.
  Fix: test only the sentence that follows the page name.
- [suggestion] `skills/wrap-up/SKILL.md` item 5e (S2): the helper bullet "how to revise it in place with the Edit tool: correct every passage that note or code change makes untrue ..." restates item 3's rule and its pin rule in a second place. A helper has no skill, so some restatement is needed; the two can drift.
  Fix: a note on item 3 that item 5e's bullet must match it.
- [nit] `SKILL.md` item 5b and `wiki-seed/wrap-up.md` (S2): "they exempt nothing the final check flags" restates item 4's "Exempt pages" definition in negative form. Fix: point to item 4.

Unverified:
- Who wrote the fix-round `check.py` hunks (see the first finding); the commit message or the writer's brief would settle it.
- Whether a red-then-green run was done on the fixed copy: the results folder is not in the repository, and PENDING.md names only the earlier run `20261202-151728-red-green-ab21ac6`. The brief reports reruns `20261202-162137` and `20261202-163348`; their output was not seen.

Coverage (Standards lens; one table, searches as the lens gave them):

| Rule | Verdict | Search |
|---|---|---|
| S2/G5, S9 | found | the two staged entry points; the `set` branch's callers |
| S14 | found | `_staged_entry_problems` return type; `_Final(` construction |
| G17 | found | `from typing import NamedTuple` at line 1055 |
| G26 | found | `add: object`, `gate: object` |
| PY9, R15 | found | `_waiting_items_naming` window, `_item_asks` |
| Documented standard (`tests/skills/README.md`) | found | lines 17 and 21 read |
| S1, S3-S8, S10-S13, G25, F3, R1, N7, C5 | clear | fix hunks read; Grep for `_check_living_stale`, `NOTE2`, `after_read=`: no match |
| R26, S15 | clear | `_helper_page_trace` callers at 1308 and 1326 only; `after_read` removed |
| C1-C3, R2, N2-N6, R3 | clear | Grep for dates and TODO in added lines |
| S13, G34, G19, G28, G29, R4, G31, G16 | clear | the changed functions read |
| G7, G8, G13, G18, G35, G1, S18, R5, R6, S16, S17 | clear | the changed module read; S16 and S17 only for the new module-level names |
| R7-R11, G4 | clear | no new error path; the subprocess call moved unchanged |
| G3, G33, G2 | clear | `min(cuts)` is safe because items come from naming lines |
| T1, T3-T6, R12-R14, R15, T4 | clear | the tightened checks are stricter, not looser |
| R21-R25 | clear | the fix is a refactor that kept the checks, apart from the seeded set |
| PY1-PY3, PY7, PY10 | clear | Grep for `cast(`, `Any`, `unittest`: none |
| PY4-PY6, PY8, PY11 | n/a | no coroutines, deprecated APIs or coverage claims |

Well built: the scenario handlers with `_Final` and `_PageSpec` replace the 11-parameter function and the duplicated retry constants, and the last-line check matches the skill's closing rule.

Checks made:
- Grep of `_check_staged_entries(` confirmed the three callers pass nothing or a `str` (lines 814, 915, 1012): the `set` branch has no caller.
- `tests/skills/README.md` lines 17 and 21 were read and quoted as above.
- Grep of `fixtures/seeds` for `120`: it appears only in `decision-retry-budget.md`, not in the page the checker reads, so `RETRY_NEW_RE` cannot match the unrevised page.

## Spec

- [important] `SKILL.md:241` against `plan.md:30`: the plan fixes the helper brief as "Step 3.5 items 2, 3 and 4 pasted verbatim at run time", under "These are fixed here so the implementer does not choose them"; the skill now says "Write each brief out in full (never paste items 2 to 4, which name things a helper lacks)".
  Affected: the implementer and the next reviewer hold two incompatible specs for the brief. Context: the round-1 report itself proposed the written-out brief as the fix, so the skill is right and the plan text is stale.
  Fix: amend plan.md's "The helper's brief" paragraph to record the written-out brief.
- [important] `SKILL.md:249` against `requirements.md:50` (Decision 3, accepted by Mark): "the session reads each helper's diff of its page (`git diff` on the page)". The skill reads `git diff` only "where the page is tracked and has no other uncommitted edits"; `plan.md:31` calls it "an extra check only", and `checkpoints.md:22-27` does not list this narrowing among the plan errors fixed without asking. The skill also does not say how the session learns before the spawn that the page is clean.
  Affected: Mark's accepted wording is narrowed without his answer.
  Fix: put the narrowing to Mark in one line, or keep `git diff` unconditional for tracked pages and add a `git -C <repo> status -- <page>` before the spawn to item 5d.
- [suggestion] `SKILL.md:244`: "link the note the lint named under History" is unconditional; a Code Drift page has a code path and a pin and no note.
  Fix: "link the note the lint named under History, if it named one".
- [suggestion] `SKILL.md:244` against `:234`: the brief says "keep `kind: living`, `describes:` and Contents", where item 3 says "Keep the page's frontmatter, `kind: living`, `describes:` and Contents"; a helper may drop `tags`.
  Fix: "keep the page's frontmatter (tags included), `kind: living`, `describes:` and Contents".
- [suggestion] `SKILL.md:253` against `check.py:1176-1181`: 5f says "When a helper has returned, read its page again" with no exemption for `unsettled`, while `_helper_page_trace_before_only` skips the read-after check ("a helper that edits nothing leaves nothing to compare").
  Fix: add "(not for `unsettled`, which leaves nothing to compare)" to 5f, or make the grader require the read.
- [suggestion] `SKILL.md:356`: the Step 7 parenthetical reads "nor an exempt living page, Step 3.5 item 4"; `plan.md:155` asked it to gain "item 4's pages and the user's dropped rows". Item 4's definition covers dropped rows, so a reader must follow the pointer.
  Fix: "nor a living page left for item 4's reason or dropped by the user".
- [suggestion] `CHANGELOG.md:16`: "The session compares the helper's page with its kept copy and accepts it only when ..." never mentions `git diff`, though the skill and the usage page now do.
  Fix: add "and, where the page is tracked and clean, `git diff`".
- [suggestion] `SKILL.md:283`: `<x>` appears only in "`<x> not revised (<pages>)`"; the counts paragraph defines `<k>`, `<r>`, `<s>`, `<u>` but not `<x>`.
  Fix: "`<x>` how many of the `<k>` ended unrevised and not exempt (each makes the wrap-up INCOMPLETE)".
- [suggestion] `SKILL.md:283` (the one-line report, the Opus miss in run `20261202-162137`): the skill already says "on one line" and its Step 5 example (line 274) shows `Living pages: 1 revised (...), 0 left for you; final check flagged 1; 1 revised (1 by helpers), 0 left for you` as one plain line. The requirement is there, so one Opus run printing a bold header with the counts beneath it is mostly a compliance miss (the rerun passed, and `LIVING_LINE` already tolerates bold markers before the first count). The wording is weak in that "on one line" is a clause inside a long paragraph and nothing forbids a header or bullet.
  Fix, optional and small: next to the example, "one plain line beginning `Living pages:` with every count on it, no heading, bullet or bold in front". The failing transcript was not in the brief.
- [suggestion] `tests/skills/PENDING.md` (row for wrap-up, not in the fix diff) and the baselines: the row cites red-then-green run `20261202-151728-red-green-ab21ac6` (8 of 8) and baselines merged from it, both made on the skill and checker before the fix round; SKILL.md, check.py and the check names changed after that run, and the post-fix runs (`20261202-162137`, `20261202-163348`) are not recorded, nor the Opus miss.
  Fix: update the row with the post-fix runs and what they showed.
- [nit] `wiki-seed/wrap-up.md:26`: "makes untrue, (and by `git diff` where the page is tracked and has no other uncommitted edits), so a page ..." has a stray comma and reads awkwardly; the paragraph also copies the whole Step 5 line and the INCOMPLETE template, which `plan.md:169` says a usage page should not do beyond what a reader needs.
  Fix: "makes untrue (read with `git diff` as well where the page is tracked and clean), so ...".
- [nit] `check.py` mid-module `from typing import NamedTuple` before the living-final block: the same item as the Standards G17 finding, listed by the Spec lens too.

Unverified:
- Whether the written-out helper brief leads a helper to make the intended revisions: needs a live run, which waits for Mark's yes.
- Whether the Opus format miss came from the wording or from the model's habit: the transcript is not in the repository or the brief.
- cases.json was not in the fix diff and was not read (out of the round).
- The four-per-message batch cap against Decision 2's "in parallel": the batches run in parallel within each batch, and `checkpoints.md:27` lists the cap as applied, not asked. Not raised as a finding; Mark may want to see it.

Coverage (Spec lens):

| Claim | Verdict | Search |
|---|---|---|
| spec-1 to spec-9 | see the table above | SKILL.md, check.py, usage page and CHANGELOG hunks read; Grep for `NOTE2`, `living-stale`, `_check_living_stale`, `after_read`: none left |
| Invariant 6 (three COMPLETE lines byte-identical) | clear | the SKILL.md diff hunk near line 353: COMPLETE lines are context lines only |
| Invariant 7 (no `scripts/` file) | clear | the fix diff lists six files, none under `scripts/` |
| Invariant 8 (baseline edits only in the four cases) | clear | hunks at lines 710, 738, 776, 800 fall in the four case entries |
| Exclusions (lint, Step 1.5, items 2-3, Step 2 row and veto, no install) | clear | hunks cover SKILL.md 232-260, 266-284, 342-360 only; CHANGELOG still says nothing was installed |
| Helper brief carries whole-read, no re-file, edit only that page, lint note as source, last line | clear | SKILL.md:241-248 |
| Brief against item 3 | found | frontmatter narrowed; the History link for a Code Drift page |
| Decision 2 (fixed rule, helpers for untouched pages) | clear | SKILL.md:239-240 |
| Decision 3 (`git diff` of each helper page) | found | SKILL.md:249, conditional |
| Step 7 parenthetical (plan Step 6) | found | SKILL.md:356 |
| Step 5 one-line form (the Opus question) | answered | wording present and weak; suggestion above |

Well built: the trace helpers are split into `_spawn_checks`, `_page_reads` and `_waiting_items_naming`, and the baseline edits stay inside the four cases.

Checks made:
- Invariants 6, 7 and 8 and the Exclusions were checked against the fix diff as in the coverage table; nothing outside the four cases, no `scripts/` file and no COMPLETE-line change.

## Change risk

No file is HIGH (skill prose, tests, a changelog; no auth, authz, token, crypto, payment, external call, data migration or removed validation). The change-risk lens was not run. The file table above is the triage.

## Summary

Standards: 9 findings (1 important, 7 suggestion, 1 nit); worst: the fix commit edited the grading checks and renamed baseline keys by hand against the README's rule that the editing session never writes the cases that grade its change.
Spec: 12 findings (2 important, 8 suggestion, 2 nit); worst: the helper brief and the conditional `git diff` both depart from fixed plan and requirements text without the plan or Mark's answer being updated.
Change risk: not run.
Round 1: 11 of 23 ledger ids confirmed fixed outright (standards-2, 3, 4, 5, 10, 12, 13, 14; spec-3, 4, 7, 9 are also confirmed: 12 in all), 8 reopened or partly open (standards-6, 7, 9, 11; spec-2, 5, 6's `<x>`, 8's window; spec-1's plan text), standards-1 and standards-8 not re-raised as decided. The Standards and Spec lenses agree on the leftover `?` window and the mid-module import. Acting on the README finding and the two important Spec findings before merge is advised; this report approves nothing.

needs-a-human: none (no auth, session, token or production-data finding; a spec resolved).

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
