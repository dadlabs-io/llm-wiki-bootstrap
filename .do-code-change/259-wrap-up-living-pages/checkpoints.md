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

## Plan confirmation — 2026-12-02

The red-team (`plan-red-team.md`, VERDICT: KILL-ASSUMPTIONS FOUND) gave four plan errors and four choices.

The planner applied the plan errors before the choices were put (listed as fixed, not asked):
- the verify step keeps a whole-page copy before each spawn and compares against it;
- an offline proof of the new checker runs before any paid run;
- the dropped-row case sets `registry_project_root`, and `none` / `drop all` / `skip` exempt nothing, which follows from the confirmed Fact;
- a spawn fallback (the session revises the page itself; a page still unrevised is INCOMPLETE), and the helper brief says to read whole and never re-file;
- helpers spawn in batches of at most four, borrowed from the ingest-worker cap.

Choices, one per question, Mark's answers verbatim:
- A, the time-pressure case that cannot fail on the old copy: "Drop it, pin by text (Recommended)".
- B, how the old `living-stale` check is replaced: first answered "Keep old kind unused". Mark then corrected it: "sorery for the klast question I meant 1 (B of 4)". So the answer is option 1, "Writer replaces it (Recommended)": the eval-case-writer delivers the new check and the deletion in one reply, saved unchanged.
- C, baselines: "Merge per case (Recommended)", with `as_baseline()` from the passing run, as #258 did.
- D, the four existing living-page cases re-run on the new copy, both models: "Yes, run the four (Recommended)".

Run's own call: the offline proof lives in the artifact directory (`eval-offline-proof.py.txt`, the #270 precedent), not as a shipped test file.

Shown, not asked:
- The test seams are the files after the run, the handoff and reply text, and the tool-call trace (`parent_tool_use_id`).
- Step 8 (docs) is marked `Trivial stakes: yes`. This is moot here: mutation testing is on demand in this repo (Mark, 2026-11-20), and a docs step has no code to mutate.

Load-bearing opinion: this one mattered. Choice A removed a test that could only have passed on both copies, and B settled a clash between two standing rules.
