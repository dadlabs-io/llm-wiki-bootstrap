# Review report, round 1: 259-wrap-up-living-pages

Fixed point ab21ac6 (merge-base equals it), HEAD f344255. Spec source: the run's requirements.md, plan.md, checkpoints.md, plan-red-team.md. Both lenses (code-reviewer-lens, unnamed, foreground, default tier) ran; the foreground flag was written on each spawn and both reports came back by completion notification. Change-risk lens not run: no HIGH file.

## File table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| skills/wrap-up/SKILL.md | MEDIUM (skill prose that decides state and the closing line) | 1 | in full | in full | not run |
| skills/wrap-up/wiki-seed/wrap-up.md | LOW | 1 | in part (changed lines) | in full | not run |
| tests/skills/wrap-up/check.py | LOW (tests) | 1 | in part (every changed hunk) | in part (every changed line; lines 1-875 also) | not run |
| tests/skills/wrap-up/cases.json | LOW | 1 | in part (changed hunks) | in full | not run |
| tests/skills/wrap-up/fixtures/seeds/decision-retry-budget-sixty.md | LOW | 1 | in full | in full | not run |
| tests/skills/wrap-up/baseline-opus.json, baseline-sonnet.json | LOW (generated) | 1 | in full (diff) | in part (diff in full) | not run |
| CHANGELOG.md | LOW (record) | 1 | in full (changed lines) | in part (changed lines) | not run |
| tests/skills/PENDING.md | LOW (record) | 1 | in part (changed row) | in part (changed row) | not run |

Size: 6+2+1+13+14+275+14+... changed lines in all, about 570 outside the generated baselines (about 220 in them); under 3,000, one part per axis. No untracked files. `.do-code-change/` and `tests/skills/.results` excluded as the brief says.

## Standards

- [important] `tests/skills/wrap-up/cases.json` and `check.py` (documented standard, `tests/skills/README.md`): the diff re-kinds the existing case `stale-living-page-session-never-touched` from `living-stale` to `living-final-check` and deletes `_check_living_stale`. The README says a new kind's check is a `kind == "<new>"` branch "(an existing kind is never changed)".
  Fix: restore `living-stale` and add `living-final-check` as a new kind with a new case id; or record that the standard was set aside on purpose.
  Context from the run (not a reason to drop it): checkpoints.md records Mark's answer on 2026-12-02, "Writer replaces it", choosing the delete in one writer reply, after plan-red-team.md quoted this very rule. The finding stays because the README itself was not amended.
- [important] `skills/wrap-up/SKILL.md` item 5e: the helper brief "pastes items 2, 3 and 4 of this step verbatim", and those items name things a helper lacks: item 2 "each change Step 1 found (and each candidate filed in Step 3)", item 3 "link the session's note under History now", item 4 "named in the handoff's `⚠️ WAITING ON YOU`". Item 4 conflicts with the same brief's "edit only that page" and its `unsettled:` reply.
  Fix: a helper-specific brief (page, lint section, note path, source-of-truth rule, `revised:` or `unsettled:` reply) instead of pasting items 2 to 4. (The Spec lens raises the same point on its own axis.)
- [important] `SKILL.md` item 5a/5c and Step 5: it is unstated whether `final check flagged <k>` counts the pages the session touched. Item 5a lists "the living pages in its ... sections"; 5c says the session revises the touched ones. The `touched-and-helper` check expects `nums[2] == 1` with one session page and one helper page, so it counts only the helper page.
  Fix: say in item 5a or Step 5 which pages `<k>` counts.
- [important] `SKILL.md` item 5f: "accept it only when the passages that changed are the ones the lint's note or code change makes untrue" gives no outcome for a rejected helper edit, and for `unsettled:` it does not say whether edits the helper already made are put back.
  Fix: state the reject and `unsettled:` outcomes, including restoring the kept copy.
- [important] `CHANGELOG.md` entry, Migration line: "none to run; nothing was installed (task #269 deploys the improver-pass changes together)". Repo CLAUDE.md names a standing refresh after any skill or usage-page change.
  Fix: run the refresh, or point at the record of Mark's deferral. Requirements Exclusions say "No install and no toolset refresh: task #269 deploys", so this may be intended; the lens could not see Mark's decision.
- [suggestion] `SKILL.md` item 4, item 5, Step 7 item 5, usage page (internal coherence): the exemption rule is stated four times in different words, and item 5 says absolutely "Every page it flags is revised." Fix: state it once and point the others at it. (The Spec lens raises the absolute sentence separately.)
- [suggestion] `check.py` `_check_staged_seeded` (S2): copies about 25 lines of `_check_staged_entries` (line 749); the only difference is the filter `p.name not in seeded`. Fix: let `_check_staged_entries` take a collection for `living`.
- [suggestion] `check.py` `_revised_page_checks` (S2): repeats the kind, `last_reviewed` and old-claim checks `_check_living` already makes. Fix: share one helper.
- [suggestion] `check.py` `_check_living_final` and `_page_reads` (PY9, R15): the new-rule check `r"120|elapsed|budget"` passes on any page containing the word "budget"; `not inp.get("limit")` accepts a Read that has an `offset`; the unsettled `"?" in near` window spans four lines.
  Fix: match the note's value, reject `offset`, tighten the window. (Spec raises the offset and "?" points too.)
- [nit] `check.py` check named "the report does not end the wrap-up as INCOMPLETE" (R15, N2): it asserts `"WRAP-UP INCOMPLETE" not in report`, the whole report, not the last line. Fix: check the last line or rename.
- [nit] `check.py` `_check_living_final` and helpers (S13, S14, S4, F3, G25, R4): one function of about 110 lines with four scenario branches; `_revised_page_checks` takes 11 parameters; the retry constants are passed twice; `_helper_page_trace(..., after_read: bool = True)` is a flag argument; `nums[0]` to `nums[5]` index an unnamed tuple; `_page_reads` nests `for`, `if`, `if`. Fix: one function per scenario, unpack `n, m, k, r, s, u = nums`, two functions in place of the flag.
- [nit] `check.py` `NOTE2_NAME` and `NOTE2_SEED` (S1, N5, N6): the "2" needs the body to decode. Fix: `CONFLICT_NOTE_NAME` and `CONFLICT_NOTE_SEED`.
- [nit] `wiki-seed/wrap-up.md` against `SKILL.md` Step 5 and Step 7 (R3): the usage page writes `(<question each>)`, the skill `(<the question for each>)`, and the usage page's INCOMPLETE string omits the `; ` join with other reasons. Fix: copy the exact strings.
- [nit] `check.py` comment "# ---- final living-page check (2026-12-02)" (C1): a dated change-history line in code. Existing docstrings cite task numbers, so a judgement call. Fix: drop the date.

Unverified:
- PENDING.md's red-then-green run `20261202-151728-red-green-ab21ac6` (8 of 8, $20.34) and the baseline merges: result files were not in the lens's brief.
- That `parent_tool_use_id` is how the runner records a helper's calls: `run_skill_test.py` and `_trajectory.py` were not read.
- Whether deferring the refresh (CHANGELOG Migration line) was Mark's decision: see the finding.
- `SKILL.md` frontmatter `last_reviewed: 2026-10-19` was not moved though the skill changed today; no quoted repo rule requires it.
- The `not_covered` list was not audited, as told.

Coverage (Standards lens; every row closed, searches as the lens gave them):

| Rule | Verdict | Search |
|---|---|---|
| S1, N5, N6 names | found | `NOTE2_*`; `LIVING_LINE` read |
| S2 duplicated code | found | `_check_staged_seeded` vs `_check_staged_entries`; `_revised_page_checks` vs `_check_living` |
| S3, S5, S6, S7, S8, S9, S10, S11, S12 | clear | every new check function read; `scenario ==` chain appears only in `_check_living_final` |
| S4 data clumps | found | retry constants passed together twice |
| G25 magic numbers | found | `nums[0]`, `nums[2]` to `nums[5]` |
| F3 flag argument | found | `after_read: bool = True` |
| R1, N7 | clear | new helpers return values or call `add` only |
| C5 commented-out code | clear | grep of added lines |
| R26 new code nothing uses | clear | each new function and constant has a caller in the file |
| C1 metadata in a comment | found | the dated comment line |
| C2, C3, R2 | clear | read; grep TODO |
| N2, N3, R3 | N2/N3 clear; R3 found (usage page strings) | names read in context |
| S13 long function | found | `_check_living_final` |
| S14 long parameter list | found | `_revised_page_checks`, 11 parameters |
| R4 deep nesting | found | `_page_reads` |
| G34, G19, G28, G29, G31, G16, S15 | clear | read |
| Classes/modules (S16, G8, G7, G17, G18, G13, S17, S18, R5, R6, G35, G1) | clear | new code in the suite's module, existing style |
| Error handling (R7, R8, R9, G4, R10, R11) | clear | the one `except (OSError, json.JSONDecodeError)` is narrow |
| Tests T1, T3, T5, T6, R12, R13, R14, T4 | clear | each scenario has a case; grep `skip` none |
| R15 softened assertion | found | new-rule regex; "?" window; name vs `not in` |
| R21, R22, R24, R25 | clear | read |
| R23 failing test deleted | found, cross-referenced | `_check_living_stale` deleted: first finding |
| PY1 to PY8, PY10, PY11 | clear | grep `cast`, `Any`: none; stdlib only; no async |
| PY9 passes for the wrong reason | found | the regex and the `limit`-only whole-read check |
| Documented repo standards | found | README "existing kind is never changed"; CLAUDE.md refresh |
| SKILL.md internal coherence | found | the k count, helper brief, accept/reject, exemption wording |

Well built: the scenarios separate the session's own page from the helper's by `parent_tool_use_id`, so a session that edits a helper's page is caught, and the dropped-row case checks the report line, not the page alone.

Checks made:
- The three `✅ WRAP-UP COMPLETE: …` lines in Step 7 item 5 were compared with ab21ac6 in the diff: only the `⚠️ WRAP-UP INCOMPLETE` line changed; the three COMPLETE lines are context lines, byte-identical.

## Spec

- [important] `skills/wrap-up/SKILL.md:235-241`: the pasted item 4 tells a helper to name its page in the handoff, while the same brief tells it to edit only its page and not read the handoff.
  Intent: item 5e "and to edit only that page" and "not the session's journal or handoff"; item 4 "is left unedited and named in the handoff's `⚠️ WAITING ON YOU`".
  Affected: a helper following the pasted item 4 may write `handoff.md` or disobey its brief.
  Fix: paste only items 2, 3 and the `unsettled:` return into the brief; the session names the page in WAITING ON YOU itself (item 5f).
- [important] `SKILL.md:242`: Mark accepted Decision 3 as a `git diff` check; the skill compares a kept copy and never mentions `git diff`.
  Intent: requirements.md:50 "the session reads each helper's diff of its page (`git diff` on the page)"; checkpoints.md "Session reads each diff (Recommended)". Item 5f says "compare it with the copy you kept in d".
  Context: plan.md line 31 shows the plan changed this after the red-team (kept copy primary, `git diff` an extra where the page is tracked and clean), and checkpoints.md lists the change as "fixed, not asked". The Decision text in requirements.md was not amended.
  Affected: the shipped mechanism is not the one Mark accepted in words.
  Fix: put the kept-copy mechanism to Mark and amend requirements Decision 3 and the CHANGELOG entry, or restore the `git diff` extra.
- [important] `SKILL.md:93` and `:104` against `:235` and `:242`: the handoff is written at Step 0.5 before Step 3.5 can name any page, and no step says to rewrite it.
  Intent: item 4 and item 5f name the page "in `⚠️ WAITING ON YOU`".
  Affected: a page named by item 4 or by a helper's `unsettled:` line may be missing from WAITING ON YOU, which the `unsettled` case checks. The ordering predates this change for item 4 and Step 1.5; the helper path adds cases.
  Fix: item 5f adds "then rewrite the handoff's WAITING ON YOU section (Step 0.5 (a))".
- [suggestion] `SKILL.md:236`: "Every page it flags is revised." contradicts item 4 and item 5b, which leave flagged pages unrevised. Fix: "Every page it flags is revised, except one item 4 or item 5b leaves."
- [suggestion] `SKILL.md:234` and `:241`: the pasted item 3 says "link the session's note under History now", but the brief names only the lint's note path. Fix: in item 5e, "link the note the lint named".
- [suggestion] `SKILL.md:272`: "Living pages: <n> revised" does not say whether helper-revised pages count in n; the check reads n as session-only. Fix: define n as session-revised pages only.
- [suggestion] `check.py` `_page_reads`: `not inp.get("limit")` accepts a Read with `offset`, so a partial read counts as whole before the spawn. Fix: also require no `offset`.
- [suggestion] `check.py` unsettled branch: "carries a question" passes on any "?" within four lines of the page's WAITING line. Fix: require the question to follow the page path or the `unsettled:` text.
- [nit] `skills/wrap-up/wiki-seed/wrap-up.md:78`: "Two kinds of page ... (a helper returns its question ...)" covers only helper-returned pages; SKILL item 4 also covers the session's own. Fix: "a page it cannot settle (item 4)".

Unverified:
- Whether the lint flags `20-upload-sync.md` in `dropped-living-page-row-is-not-revised` (`registry_project_root` is set in cases.json); a lint run on the sandbox would settle it.
- Plan Step 9's red-then-green results (8 of 8) and the baseline counts in PENDING.md: no run output in the brief. The Step 9 regression run's pin case failure is the known one.
- `.do-code-change/259-wrap-up-living-pages/eval-offline-proof.py.txt` was not in the brief.
- Whether a real general-purpose helper's calls carry the spawn's id as `parent_tool_use_id`; the grader assumes it.
- Whether an unsettled helper returns `unsettled:` in the live case.
- `wiki-seed/user-guide.md`, `commands.md`, `llm-wiki.md`: checked by Grep only for the old rule, not read whole.
- Invariant 1 (items 2-3 unchanged, existing cases green): no hunk in `_check_living` or `_check_living_pin`, but no run in the brief.

Coverage (Spec lens):

| Claim | Verdict | Search |
|---|---|---|
| Step 3.5 numbering and letters; "item 5 b" reference | clear | SKILL.md read whole; :235 matches :238 |
| Step 2 veto (by-row drop) | clear | :176-178, :238; no hunk at :165-188 |
| Step 1.5 docs claim still not INCOMPLETE | clear | Grep "nor a docs claim Step 1.5 left in" matches :345 once; no hunk in :143-163 |
| Ordering: handoff before WAITING ON YOU | found | third finding |
| Pasted items 2-4 vs helper brief | found | first and fifth findings |
| Three COMPLETE lines byte-identical | clear | diff context lines; only the INCOMPLETE line changed |
| Usage page matches the skill | found (nit) | wrap-up.md read whole |
| Invariant 2 no-living-pages skip | clear | no hunk for that case |
| Invariants 3, 4 | clear | cases at cases.json:529-530; items 4 and 5b |
| Invariant 5 Step 1.5 untouched | clear | no hunk in :143-163 |
| Invariant 6 COMPLETE lines | clear | diff context |
| Invariant 7 lint untouched | clear | diff file list: no scripts/ entry |
| Invariant 8 baselines only four ids | clear | one hunk per baseline; other ids no hunk |
| Steps 2-5 helper flow, comparison, Step 5 line | found | findings 1, 2, 3, 6, 7 |
| Step 6 wording (time never a reason; INCOMPLETE line) | clear | Grep "Lack of time" once at :236; the old "nor a living page Step 3.5 left there" clause gone |
| Step 7 closing line | clear | only the INCOMPLETE line changed |
| Step 8 docs, CHANGELOG, PENDING | clear | reversal named, "nothing was installed"; PENDING row present; Grep of the three wiki-seed pages found no old rule |
| Decision 1 reversal asked | clear | checkpoints.md; Step 7 line |
| Decision 2 split | clear | item 5c, 5e |
| Decision 3 `git diff` | found | second finding |
| Decision 4 stale check replaced | clear | `_check_living_stale` and dispatch removed |
| Exclusions (lint, Step 1.5, items 2-3, Step 2 row, no install) | clear | diff file list |
| ALLOWED_TOOLS gains Agent, Task | clear | diff |
| Four cases vs Testing Decisions table | clear | `_check_living_final` branches against plan rows |
| Cases passing for the wrong reason | found | offset and "?" findings |
| `drop all` / `skip` exempt nothing | clear | item 5b names all three |

Well built: the helper-revised branch requires every edit to the retry page to carry a spawn's id as parent and none an empty parent, and the read-order checks are tied to the spawn position, so a session that revises the page itself fails the case.

Checks made:
- The same byte-identical comparison of the three COMPLETE lines (Standards section) satisfies the plan's Invariant 6.
- Invariant 7 (`git diff ab21ac6 --stat -- scripts/wiki-lint-mechanical.py` empty): the changed-file list from `git diff --numstat` holds no `scripts/` file.

## Change risk

No file is HIGH (skill prose and tests: MEDIUM and LOW; no auth, authz, tokens, crypto, payments, external call, data migration or removed validation). The change-risk lens was not run. The file table above is the triage.

## Summary

Standards: 13 findings (5 important, 2 suggestion groups worth acting on, 4 nit); worst: the existing `living-stale` kind was changed and deleted against `tests/skills/README.md`, a documented standard (Mark chose the replacement on 2026-12-02, but the README still says otherwise), and the helper brief's pasted items 2-4 contradict "edit only that page".
Spec: 9 findings (3 important, 5 suggestion, 1 nit); worst: the helper brief tells the helper to name its page in the handoff while forbidding it to touch the handoff, and the handoff is written before Step 3.5 with no rewrite step.
Change risk: not run.
The two axes agree on the helper brief (pasted items 2-4) and on the weak `offset` and "?" checks. Acting on the helper-brief and handoff-ordering findings before merge is advised; this report approves nothing.

The known `pinned-page-moves-to-latest-commit` failure and the `not_covered` list were not re-raised.

needs-a-human: none (no auth, session, token or production-data migration finding; a spec resolved).

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
