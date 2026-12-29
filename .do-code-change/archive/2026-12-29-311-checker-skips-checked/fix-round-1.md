# Fix round 1 (by the session)

## spec-1: a test reads the script's usage line, its `checker` paragraph and cmd_checker's docstring
One-line correction, no new branch.
Docs: no documented behaviour changed

## spec-2: the unreadable-sidecar rule says it does not hold under --recheck
One-line correction, no new branch. Searched `cannot be read` in the changed docs and the script: the script's paragraph, CHANGELOG.md and the notebook page carried it; all three corrected.
Docs: CHANGELOG.md and wiki:project/architecture/30-the-research-cycle.md corrected

## standards-1, spec-3: the curly-quotes test uses an em dash, which real sidecars hold
One-line correction, no new branch. The old test is retired, the new one frozen.
Docs: no documented behaviour changed

## around-1: the usage page names lint fixes beside hand edits as a reason for --recheck
One-line correction, no new branch.
Docs: skills/wiki-cycle/wiki-seed/wiki-cycle.md corrected

## Also changed
- The same usage-page line said "the 1-in-10 spot check"; it now says all of the rest are picked since 2026-10-31. Searched `1-in-10` and `1 in 10` in the shipped docs: the checker's own page tells it as history, left.

## Checks
- `test_cycle_scope.py`: 340/340 on the script; 336/340 on a copy with four planted bugs (ascii read, no `[--recheck]` in the usage line, no "already checked" in either docstring), one failure per bug.
- ruff clean. The two new test names were not sent to a name reviewer; review round 2 is asked to judge them.
