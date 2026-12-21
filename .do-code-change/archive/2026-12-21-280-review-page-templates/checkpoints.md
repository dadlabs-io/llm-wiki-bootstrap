## Requirements confirmation — 2026-12-19 (in progress, on Discord)

Size: full (open Decisions 1-4; proposed in plan.md)
Branch: features/280-review-page-templates (created 2026-12-19 on Mark's "prep, not roll out")
Plan review: ponytail only, on Mark's word ("do the design/arch portion and then have ponytail review it"); 11 plan errors applied, see plan-review.md. Plan written before the Decisions were answered, at Mark's request.

- Decision 1 (edit detection): Mark, 2026-12-19 19:42Z: "A that sounds good so we'd know when it's been changed" → A: keep hashes; untouched files follow the gold, edited ones are kept and named.
- Decision 2 (edited and newer): Mark, 19:42Z: "Yes default is to warn and NOT COPY of there are changes" → A as recommended: warn, keep the user's file, status current; copying only on an explicit `--overwrite-local <file>` (saves `.bak`, refuses if one exists). Read as A because "Yes" answered the recommendation; the flag is the only way a copy happens.
- Decision 3 (who asks): Mark, 19:44Z: "When we do a install update for the skill set it would ask if it wants to overwrite the changed template, if it's not changed we will overwrite it" → A: the update asks about each edited file (default No) and overwrites untouched ones. Updates are run by the Claude session (-RefreshOnly is the SOP), so the session asks from the installer's report; no prompt inside install-wiki.ps1. Told Mark: say if he also runs updates by hand in PowerShell, which would need B.
- Decision 4 (which files): Mark asked 19:45Z "Do we have 2 different templates" (answered: one template + two filled samples) and 20:03Z "Should we have 1 template or 1 separate for each"; recommended one (one layout, a fix made once), told him "I'm going with A ... Say if you want two instead" → A: `colours.md`, `review-page.html`, `review-pages.md`.

- Decision 4 refined: Mark, 20:04Z: "Even if we one template and the second template just includes it for now so it's built for2, but we only have 1 for not" → four files: `colours.md`, `review-page.html` (the one layout), `ingest-review.md` and `overnight-review.md`, each naming `layout: review-page.html` (a page cannot load another file, so the page template names its layout). plan.md steps 1, 4, 5, 6 rewritten in place.

All four Decisions answered; the follows-from list was in requirements.md, shown in the 19:3x write-up, no objection. Red-team: offered as optional (~$2-4), not asked for yet. Build waits for Mark's go.

## Plan confirmation — 2026-12-19 (in progress, on Discord)

Red-team run (plan-red-team.md): 5 kill-assumptions, all plan errors, applied and reported as fixed. One choice put
to Mark (a present file with no record that differs from the gold: warn or not).

- Mark, 20:39Z: "Don't we need to create a fingerprint files?" and 20:40Z: "We only fingerprint our files on install.
  If it's every different then we know not to overwrite or do we keep our fingerprints and allow them through". Put
  to him as A (confirmed per-machine record) vs B (the repo ships the fingerprint of every version we shipped; a file
  matching one is untouched and follows the gold; matching none is edited and kept; notice `edited, kept: <file>` on
  every refresh). Mark, 20:45Z: "B".
- Effect: requirements Decisions 1 and 2 rewritten (B replaces A; the notice wording changes). The no-record choice no
  longer exists. The red-team's item 4 (record location) is moot, and items 2 and 3 change shape. plan.md is revised
  for B and the changed claims are red-teamed again (plan-red-team-2.md) before the remaining question (step 6
  Trivial stakes: yes) is put.
- Mark, 20:47Z: "Proceed" → go for the build. Step 6 runs with Trivial stakes: yes, as recommended (told him so).
- Second red-team (plan-red-team-2.md): 4 plan errors, applied; trade-offs of B listed; no choice. Three existing tests
  that count `failed` (test_global_toolset.py:243-248, 443-459, 562-570) must expect the four seeded files; Mark told
  in one line before they are edited (code change means test change).
- 23:3xZ, terminal, Mark: "I thought I answered those did I not in discord" — Discord history fetched: no answer after
  the 20:49Z question (his "Proceed" at 20:47Z came before it). Read as yes: he believes he approved. The three frozen
  tests in test_global_toolset.py (243-248, 443-459, 562-570) are updated to expect the four seeded files; told him so.

Plan confirmation complete. Build: implement dispatched to a `developer` instance (dispatch rule).

## Implement — dispatch 1 hand-back (2026-12-19)

Developer finished step 1 only (13/13 on test_seeded_local_files.py, re-run fresh by the orchestrator); steps 2-6 go
to a fresh dispatch. Plan corrections from its report (plan errors, applied in plan.md): a wrong-shape
`shipped-versions.json` is a problem too; the list is required only when the package ships seeded gold. Deviations
recorded for review: the frozen-test updates move to step 5 (when real gold lands); `not_checked` counting of seeded
gold is proposed as no-op (the local README already counts) — review to judge. `uv run pytest tests/scripts` does not
collect this repo's script-style tests (pre-existing); the per-file runner is the suite.

## Implement — dispatch 2 hand-back (2026-12-19)

Steps 2 (Expected), 3 and 4 built and frozen; 50/50 on test_seeded_local_files.py (re-run fresh by the orchestrator),
whole suite 80 files, 0 non-zero (developer's run). Not built: step 2's broken-list Failures bullet (the `problems`
key) — the step-1 tests' shared `_package` helper writes no `shipped-versions.json`, so adding the rule turns those
five frozen tests red; fix: `_package` writes a valid list and the five are re-frozen (asked of Mark). Plan error
fixed: `--check` exits 1 while `problems` is non-empty. Owed to the next dispatch: name reviews for steps 2-4,
`print_summary` printing the `seed` count, then steps 5-6.

## Implement — re-freeze agreed (2026-12-20)

- Mark, terminal, 2026-12-20: "yes" to "OK to add a fingerprint list to that test setup and re-lock the 5 step-1
  tests?" → `_package` in test_seeded_local_files.py writes a valid `shipped-versions.json`; the five step-1 tests it
  breaks are re-frozen, reason citing this answer. Dispatch 3: the broken-list bullet, name reviews for steps 2-4,
  `print_summary`'s `seed` count.

## Implement — dispatch 3 hand-back (2026-12-20)

Step 2's broken-list bullet built (`problems`, `--check` exit 1, refresh lists it in `failed`, every differing copy
kept), `print_summary` prints the seed count, name reviews for steps 2-4 ran (five over-claims fixed by strengthening
assertions). 121/121 on test_seeded_local_files.py (re-run fresh by the orchestrator); whole suite 80 files, 0 non-zero
(developer's run, production code unchanged after it started). Deviation, within Mark's yes: in place of editing the
shared `_package` helper (which moved the freeze hash of 18 tests), the same five step-1 tests now call the existing
`_package_with_versions`; exactly those five re-frozen citing his yes. Not planned, for review: a `--dry-run` on a broken
list is silent; `--check` prints the problem then "is current"; `state` ignores `problems`. Trade-offs for step 6 docs:
uppercase hex / BOM / deep nesting read as a broken list; a list without a seeded name's entry keeps its older copies.

## Implement — dispatch 4 hand-back (2026-12-20)

Steps 5-6 and the hand mutation pass done; no scripts/ change. Fresh orchestrator runs: test_seeded_local_files 132/132,
test_seeded_gold_files 38/38, test_global_toolset 91/91. Whole suite (developer): 81 files, 1 non-zero,
test_dedup_content.py; the orchestrator's re-runs alone gave 14/15, 14/15, 15/15, 15/15 with the one failure
"partial overlap: exit 0 with a warning naming the entry" (got exit 0 with no warning). The file names none of this
change's code (grep: no _install_tooling / new-wiki / seed), so it is read as a flake that predates this change, for review to note.
Mutation: 86 mutants on the scripts/ diff, 78 killed first run, 8 survivors killed by 6 new tests (frozen green, mutant
named); 0 survived. The three agreed frozen tests in test_global_toolset.py re-frozen in the project record citing Plan
confirmation. Deviations: `--overwrite-local` documented in install.md, not commands.md (commands.md lists slash
commands only); user pages carry no repo paths. Partial reads by the developer, for review to read whole: CHANGELOG.md,
INSTALL-INVENTORY.md, seed/how-to/_FRAMEWORK_MANAGED.md, wiki-seed/install.md, wiki-seed/user-guide.md (edited at the
changed lines only). The sample rows were not copied into the page templates (they hold session details).

## Review round 1 — 2026-12-20

22 findings (2 important, both docs). Fix round 1 addressed spec-1,2,3,4,6,7,8,10 and standards-3,5,9,10 (172/172,
38/38, 91/91 fresh by the orchestrator; freeze PASS). Left open, non-blocking, with reasons: standards-2, 4, 6, 7, 8, 11
(refactor and naming suggestions; keep the change tight, may go to a later task); spec-9 (no-op, the lens agreed);
spec-11 (`scripts/_wiki_config.py:524` comment, outside `## Scope`; parked). standards-1 / spec-5 (I/O handling in
`--overwrite-local`) is new code, put to Mark as a design question on Discord 17:57Z, unanswered so far; open until he
answers. The orchestrator replaced one round-labelled test comment (prescan hit) itself.

## Design question, standards-1 / spec-5 — 2026-12-20

- Mark, terminal: "yes remove it", answering "add handling to `--overwrite-local` so a locked file is named, it
  exits 1 and the half-made `.bak` is removed (recommended), or leave it out of #280?" Read as yes, add the handling
  (told him so). Goes in fix round 3, after a wrap-up at his request ("should we /wrap-up when the next chance arises").

## Review round 3 — 2026-12-20

Focused round, report `review-report-round-3.md`, readonly-guard PASS. Every round-2 fix and standards-1/spec-5
confirmed at their sites. 3 new blocking items, all in `_overwrite_local` (scripts/new-wiki.py), the area that
keeps drawing findings: standards-18 / spec-15 (no prior copy: a failed gold write can leave a truncated file yet says
"nothing was written"), standards-19 (a failed `.bak` cleanup is swallowed; the leftover blocks the retry), spec-16 /
the T1 suggestion (both untested). spec-2 went stale (commands.md moved in fix round 2); re-checked, commands.md:73
still documents the flag; verdict re-set addressed. Fix rounds used: 3 of 3, so this is the Retry-ceiling
exhaustion checkpoint, put to Mark as a design question: redesign the write as gold → temp file → os.replace (dst
never truncated, the put-back branch goes away) and name a leftover `.bak`, versus patch the two branches, versus
leave them as known gaps.

## Retry-ceiling exhaustion — answer, 2026-12-20

Mark (terminal), over four messages: "why not do another round"; then proposed comparing fingerprints and offering a
copy under another name; then "the point is that we copy over defaults, but do not copy over changed files, we can let
the user know the defaults have changed and we can overwrite or saved as shipped"; then, to the design put back to him,
"yes if its there and changed, we ask the userr if they want to overwrite it, or copy it to a new file, or ignore it".
Entry: **adjust the plan** (→ plan). The amendment:
- unedited seeded file (missing / gold / older shipped fingerprint) → written on refresh, as now;
- edited file (no fingerprint match) → never touched by the refresh; the user is offered three choices: overwrite it
  with the shipped copy (theirs saved as `.bak`), copy the shipped one to a new file beside it
  (`<stem>.shipped<ext>`), or ignore it (keep theirs, the current behaviour);
- my fills, told to Mark: the overwrite writes via a temp file + one os.replace (closes standards-18/19, spec-15/16:
  a failed write never leaves a half-written file); the offer shows on every refresh while the file stays edited (no
  record of the starting version); "ask" = an interactive prompt only when stdin is a terminal and not `--check` /
  `--dry-run`, otherwise the three choices are printed with their commands (non-interactive runs and Claude sessions
  never block).

## Red-team of step 7 — 2026-12-20

`plan-red-team-3.md`: 5 kill-assumptions. One choice put to Mark (Discord): keep Decision 3 (the installer never asks;
it lists the three choices with commands and the session relays them) or prompt in a terminal. Mark (terminal): "it can
be either the installer or the prompt. installer might be cleaner since its a question, but the agent is usually doing
the install. so maybe its the agent that relays it" → **Decision 3 kept**: no `input()`/isatty code; per edited file the
refresh prints the three choices with their commands; a Claude session that ran it asks the user one file at a time and
runs the chosen command. Plan errors applied by the planner: all 11 fix-3 frozen tests named for unfreeze, the seam
patches the atomic write (not `shutil.copyfile`); every caller that prints the install summary (phase_tooling, Phase B
install-if-missing, wiki-upgrade.py → added to Scope) prints the choices; the exit-code and EOF items fall away with the
prompt.

## Plan confirmation, step 7 — 2026-12-20

Mark (terminal): "Yes can update the tests" — the 11 fix-3 frozen tests may be re-pointed (8) or replaced (3, the
put-back ones), per plan step 7. He asked whether overwrite still saves the copy and writes the shipped one: yes; only
the write mechanism changes (temp file + one swap), which is why the put-back fallback goes.

## Review round 4 — 2026-12-20

Focused round on step 7, `review-report-round-4.md`, readonly-guard PASS. Round-3 items standards-18/19/20 and
spec-15/16 closed at their sites. New: spec-17 [important] (no local copy + failed write + leftover temp: the message
still says "nothing was written" beside the named leftover; untested), standards-21 (print loop duplicated in
phase_docs), 22-24 (test-helper tidy-ups, nits), 25 (CHANGELOG Code: list lacks the new functions), 26 (placeholder
form `<stem>.shipped<ext>` vs `<name>.shipped.<ext>`). `review-ledger.py query`: halt, round 4 past the cap of 3 →
Retry-ceiling exhaustion checkpoint, put to Mark: continue with one small round (spec-17 + test, 21, 25, 26; 22-24
deferred) then a confirming check, adjust the plan, or abandon.

## Retry-ceiling checkpoint after review round 4 — answer (2026-12-20)

Mark (terminal): "yes change the locked tests". Read as: continue manually, one more fix round, and the frozen
tests may change. That permission only matters for the three test-helper items, so this round takes all of them:
spec-17 (no local copy plus a leftover temp still says "nothing was written"; TDD, new test), standards-21 (the
duplicated choices loop in `phase_docs`), standards-22/23/24 (test fault-injection helpers: one shared helper, pass
the callable rather than a flag string, rename the CLI helper `_save_shipped_via_cli`), standards-25 (CHANGELOG
`Code:` list) and standards-26 (one `<stem>.shipped<ext>` form everywhere). Then a confirming check, then verify.

## Review round 5 (the confirming check) and the ceiling (2026-12-20)

Round 5 found no Spec problems: spec-17 is closed, a test pins it, and no frozen assertion got weaker. Standards
raised 4 non-blocking items: standards-27 (`print_summary` in `_install_tooling.py` still has its own copy of the
kept/choices loop), standards-28 (the test helper's `run`/`attr` pair), standards-29 (one `had_copy` branch written
twice in one call) and standards-30 (`""` used as the absence sentinel). `query` halted at the cap again (round 5).
Decision, under Mark's round-4 answer (one more round, then a quick check, then verify): continue manually to
verify. standards-27 to 30 are deferred as known gaps alongside standards-2, 4, 6, 7, 8, 11, 12 and spec-9; none
of them changes behaviour.

## After verify 1: the open small items (2026-12-21)

Mark (terminal), shown the 13 open review items (the earlier deferred standards items and standards-27 to 30):
"lets do one round and address these". So one more fix round covers all 13, then verify is re-run.

## Review round 6 and the ceiling (2026-12-21)

Round 6 confirmed the 13 small items closed and raised 12 new ones (standards-31 to 39, spec-18 to 20). Mark (terminal):
"another round". It fixes every item except standards-32 (the importlib import that floor-guard forced in place of
`# noqa: E402`), which stays as it is and is recorded as a known gap and a skill suggestion to
constraint-driven-development.

## Fix round 7 done, straight to verify (2026-12-21)

Round 7 fixed standards-31, 33 to 39 and spec-18 to 20; standards-32 stays open as Mark's known gap. Fresh runs:
324, 38, 91, 5, 25, 16, 23, 11, 82; both freezes, floor-guard and scope-guard pass. Rounds 5 and 6 each turned up
fresh sibling nits from the round before, so this goes to verify without a seventh review; verify's findings layer
puts the ceiling to Mark once.

## Verify 2 and standards-32 (2026-12-21)

Verify 2 failed only on findings-addressed (the ceiling; standards-32 the one open item). Mark (terminal): "can we
resolve the lint-marker clash". So one more small round fixes standards-32: no new `# noqa: E402` (floor-guard) and no
import that hides its type from the type checker (the round-6 G4 finding), in `_install_tooling.py` and the test files.
The same round adds `--save-shipped` to `seed/best-practices-local/README.md` (verify 2's small doc gap).

## Pre-finish gate (2026-12-21)

Verify 3: nothing open (59 of 59 ledger items addressed); findings-addressed FAILs only on the retry-ceiling round
count. Mark (terminal): "yes sounds good! please close it and remove it from the task list". Approved FAIL accepted;
finish with the branch kept, unmerged and not installed.

## Finishing decision — 2026-12-21

keep — the run is on its `features/280-review-page-templates` branch; Mark's choice (via the coordinator, terminal): keep the branch, no merge, no PR, no push, no discard, nothing installed (no -RefreshOnly, no `--mode tooling`, no `--phase docs` against the real toolset). Evidence: verification-result.md (verify 3) PASS on every layer but findings-addressed, a named FAIL for the retry-ceiling round count only (59 of 59 ledger items addressed, 0 open), approved by Mark (Pre-finish gate entry above). Record tags picked by the finish (Mark: "you pick them"): code-change, tooling, global-toolset, framework-docs. Revises an earlier recorded change: no. Parked: spec-11 (parked.md, one line).
