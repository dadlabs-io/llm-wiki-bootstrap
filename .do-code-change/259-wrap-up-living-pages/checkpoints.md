# Checkpoints — 259-wrap-up-living-pages

Run started 2026-12-02 on Mark's "begin" (terminal), after #270 merged. Fixed point ab21ac6 (main). Task #259.

## Requirements confirmation — 2026-12-02

Asked one Decision at a time (Mark's 2026-11-15 rule), each with its recommendation against its alternative; the `follows from` Facts in `requirements.md` were shown in the questions' background and not asked.

- Decision 1 (reversal of #188's Step 7 line): "Yes, INCOMPLETE (Recommended)". A flagged living page left unrevised makes the closing line `⚠️ WRAP-UP INCOMPLETE: <n> living pages not revised (<names>) ⚠️`. Unsettled pages (item 4) and rows the user dropped keep it COMPLETE.
- Decision 2 (when helpers revise): "Fixed rule (Recommended)". The session revises its own change's pages; every other flagged page goes to one fresh helper agent each, in parallel; a helper edits in place or returns "unsettled: <question>".
- Decision 3 (how a helper's revision is checked): "Session reads each diff (Recommended)". The session reads each helper's page diff against what the lint named; then the lint re-runs as a bookkeeping check only.
- Decision 4 (the existing stale case's check): "Update it (Recommended)".
- Size: full — answer "Full (Recommended)". The criterion that decides it: an existing rule changes (the closing line's INCOMPLETE condition, #188). The other five hold. Production files: about two (`skills/wrap-up/SKILL.md`, its usage page), plus the test checker and new cases.
- Branch: features/259-wrap-up-living-pages — answer "Feature branch (Recommended)".

Load-bearing opinion: this one mattered. Decision 1 reverses a recorded rule, and Decision 2 settles a design that Mark's own wording ("if short on room") left as a guess.
