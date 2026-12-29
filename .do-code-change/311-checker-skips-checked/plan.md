# Plan: wiki-cycle's checker list skips entries already checked (task #311)

Classification: vertical slice, one step of code and one of docs. Size: small.

## Problem Statement
`wiki-cycle-scope.py checker` lists every staged entry, so a cycle on a notebook whose earlier entries still wait for promotion lists the already checked ones again and the session sorts them out by hand.

## Solution
Before the existing rules, `checker` reads each staged entry's sidecar and leaves out one whose verdict is `pass`, or `fix` with `corrected` true. The summary line says how many were left out. `--recheck` turns this off.

## Implementation Decisions
- One small function decides it from the sidecar: `already_checked(nb, entry) -> bool`; it returns False when there is no sidecar or no `checker` field. A sidecar it cannot read stops the command (exit 1) with one error line naming the file: the one catch-all for unseen cases.
- The summary line keeps its present shape and total. When any entry was left out it ends the bracketed rules with `; N already checked, left out: --recheck lists them`. With none left out, the line is unchanged.
- The left-out entries still count in "of M staged entries".

## Testing Decisions
- Seam: the command run on the throwaway notebook in `tests/scripts/test_cycle_scope.py`, read from `checker-scope.txt` and the printed lines (the seam the file already uses).
- manual: step 2 — each doc line read against step 1's tests

## Out of Scope
- The semantic scope, the promote hold, SKILL.md text, and noticing hand edits after a pass.

## Scope
- scripts/wiki-cycle-scope.py
- tests/scripts/test_cycle_scope.py
- skills/wiki-cycle/wiki-seed/wiki-cycle.md
- agents/wiki-checker/wiki-seed/wiki-checker.md
- framework-docs/cycle-step-return-format.md
- INSTALL-INVENTORY.md
- CHANGELOG.md
- tests/skills/PENDING.md

## Docs
- skills/wiki-cycle/wiki-seed/wiki-cycle.md: an entry already checked in an earlier run is not read again, also in its section on when steps skip themselves; the script command with `--recheck` in full, said to be an option of the script, not of the wiki-cycle command
- agents/wiki-checker/wiki-seed/wiki-checker.md: the same rule, in when it runs and in when it skips itself
- framework-docs/cycle-step-return-format.md: what the checker scope file holds; framework-version 10 to 11
- INSTALL-INVENTORY.md: the `checker` command's description
- CHANGELOG.md: the change
- tests/skills/PENDING.md: the script test is the proof, no suite run
- wiki:project/architecture/30-the-research-cycle.md: Step 2.6's rule for what is listed, and the same in its summary
- wiki:project/architecture/00-system-overview.md: the Cycle line, which entries go to the checker

## Invariants
- An entry with no verdict is listed by the same length, size and spot-check rules as today: pinned by the existing checker tests in `tests/scripts/test_cycle_scope.py`.
- An uncorrected `fix` is still held from promotion: pinned by `tests/scripts/test_checker_hold.py`.

## Decisions needed
none

## Steps
1. `checker` leaves out staged entries already checked, and `--recheck` lists them again — done when `python tests/scripts/test_cycle_scope.py` passes with new checks for:
   - Expected: of four qualifying staged entries with the verdicts `pass`, `fix` corrected, `fix` uncorrected and none, the scope file holds the last two, and the summary line reads `2 of 4 staged entries`, says 2 were already checked and names `--recheck`
   - Expected: the same call with `--recheck` lists all four, and its line has no "already checked" text
   - Failures: a sidecar that is not valid JSON → exit 1, the error names the file, and no scope file is written
   - The script's own help text says the same: the usage line, the `checker` paragraph and `cmd_checker`'s docstring
   - uses: `_sidecar`, in the same script; `staged`, in the cycle's shared helpers. New function `already_checked`, searched for: checker verdict, corrected, `"checker"`, found one look-alike in the promote script (it asks the opposite question, whether an uncorrected fix must be held, on a sidecar it has already loaded), so nothing is shared or migrated
   - Loop over live data: one sidecar read per staged entry, 88 at the most seen; no nested loop
   Trivial stakes: no
2. The docs listed in `## Docs` describe the new rule — done when each is read against step 1's tests and after `install-wiki.ps1 -RefreshOnly`, `uv run python scripts/new-wiki.py --mode status` says installed and current.
   Trivial stakes: yes — wording only; no behaviour changes
