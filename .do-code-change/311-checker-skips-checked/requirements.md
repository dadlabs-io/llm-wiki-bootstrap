# Requirements: wiki-cycle's checker list skips entries already checked (task #311)

## Facts
- user confirmed (review page, 2026-12-29, P1, Accept): "skip an entry that already passed, or was corrected after its check, and say how many were skipped. An option lists them all again."
- user confirmed (note on P1, 2026-12-29): "Ideally after being loaded they shouldn't be in the list."
- follows from the note above: an entry leaves the list once it is checked and either passed or corrected; one that is promoted leaves `_inbox/proposed/`, so it is not in the list today either.
- found in the suggestion `wiki-cycle--step-2-6-s-wiki-cycle.md`: cycle 2026-12-12-01 on agentic-design listed 88 staged entries, 50 of them already checked (25 pass, 25 fix corrected); the 38 new ones were picked by hand. The option it names is `--recheck`.
- found in `scripts/wiki-cycle-scope.py`: `cmd_checker` picks from every staged entry and never reads the sidecar; `checker-log` writes the sidecar's `checker` field (`verdict`, `report`, `corrected`, `logged_at`) and `checker-corrected` sets `corrected` true.
- found in the live sidecars (2026-12-29): agentic-design holds 11 staged entries with a verdict, 6 `pass` and 5 `fix` corrected.
- found in `scripts/wiki-update.py`: staging an entry again writes a new sidecar with no `checker` field, so a re-ingested entry is listed again with no extra code.
- found by a repository search: `cmd_checker` is called only by `main` in the same file. `/wiki-cycle` Step 2.6 runs the command and spawns one checker per line printed; `checker-scope.txt` is read by the tests and described in the cycle step contract.
- found in `skills/wiki-cycle/SKILL.md` Step 2.6: "For each line it prints (entry, raw, minutes or `-`, and why it is in scope)", so the skipped count goes on the summary line, never on a line of its own that reads like an entry. The skill's text needs no change.
- found in `scripts/wiki-promote.py`: an uncorrected `fix` is held from promotion. This change does not touch that hold.
- wiki `project/decisions/checker-verdict-in-the-sidecar-promote-holds-an-uncorrected-fix-2026-10-22.md`: the verdict lives in the sidecar so it travels with the entry. This change reads it there; nothing is reversed.
- found in `.do-code-change/archive/`: no earlier change record on the checker's scope.

## Exclusions
- Which entries qualify for a check (length, size, spot check) stays as it is.
- The semantic scope still lists every staged entry; only the checker's list changes.
- No change to `checker-log`, `checker-corrected`, `wiki-promote.py` or any SKILL.md.
- No detection of an entry edited by hand after it passed: `--recheck` covers it.

## Decisions
- decision: an entry is skipped only when its sidecar shows `pass`, or `fix` with `corrected` true. No verdict, no sidecar and an uncorrected `fix` stay listed. Why: a needless check costs one read, while a wrongly skipped entry goes unchecked. Alternative: also skip an uncorrected `fix`, since it already has a report.
- decision: anything nobody has seen, such as a sidecar that is not valid JSON, stops the command with an error naming the file. Why: one loud stop covers every such case. Alternative: list the entry and carry on.
