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

Decision 3 narrowed after review round 1 (2026-12-02):
- I told Mark in the terminal that the plan had replaced Decision 3's "git diff on the page" with a kept-copy compare made before the spawn, done as a fix without asking, and that the skill now also uses `git diff` "as an extra check where it works" (where the page is tracked and clean).
- Mark answered: "ok sounds good". That answer settles round-2 finding spec-11's question. Its one gap left, how the session learns the page is clean, goes to fix round 2.

Run's own calls on the eval-case-writer's fix-round-2 questions (2026-12-02; Mark was not asked, since none changes behaviour):
- (1) The question window stays as the writer left it; a one-sentence window would fail a correct "names the page, then asks" answer. Round-1 standards-9's remainder is accepted on that ground.
- (2) pyproject.toml has no pyright config, so the `Callable`/`ModuleType` typing checks nothing yet; it is harmless and kept.
- (3) The merge of the two staged-entry entry points is accepted: no check name changed, and run 20261202-165141 shows 0 regressions.

## Pre-finish gate — 2026-12-02

Verify (`verification-result.md`) gave three named FAILs: tests (`pinned-page-moves-to-latest-commit`, the sandbox commit hook), findings-addressed (standards-1) and bar-unmoved (floor-guard, the same replacement). I offered "approve as named exceptions and finish". Mark answered: "why would we not fix these first?". So all three are fixed in this run:
- **The sandbox commit.** The eval-case-writer gives wrap-up's fixture commits the no-hooks `core.hooksPath` that `tests/skills/wiki-update/check.py:137` already uses. The regression four then re-run on both models.
- **The floor-guard.** Mark's choice B is recorded in `floor-approvals.json` with `floor-guard.py approve-deletion`, and the guard re-runs with `--approvals`.
- **The README rule.** I asked whether `tests/skills/README.md`'s "an existing kind is never changed" should allow a replacement the requester chooses at plan confirmation. Mark answered "Amend the rule (Recommended)". The README is amended, then fp-check is run on standards-1.

Scope widened on these answers: `tests/skills/README.md`, plus the fixture-commit lines of `tests/skills/wrap-up/check.py`, which the writer edits.

Finish (2026-12-02):
- After the re-check (tests, findings-addressed and scope all PASS; bar-unmoved FAIL as a named exception, because floor-guard's `approve-deletion` cannot take a case inside a JSON case file), Mark asked why his choice could not be recorded. He was told that the guard only clears deleted files or Python test functions, and that a suggestion is filed with agent-builder.
- He answered "go". That is the go for finish with the bar-unmoved exception accepted: a PR, left unmerged, and no install (#269).

Load-bearing opinion: this one mattered. Choice A removed a test that could only have passed on both copies, and B settled a clash between two standing rules.

## Finishing decision — 2026-12-02

On the run's `features/259-wrap-up-living-pages` branch: **open a PR against main, left unmerged for Mark's merge.** Mark's word, 2026-12-02: "go" (finish), with the PR as the completion option and the bar-unmoved FAIL accepted as a named exception (floor-guard's `approve-deletion` cannot record a case inside a JSON case file; a suggestion is filed). Evidence: verification-result.md, re-check section: tests, findings-addressed and in-scope PASS, frozen PASS, coverage PASS, tests-bite off by project setting, bar-unmoved FAIL (named, approved). No install: task #269 deploys the improver-pass changes together. parked.md: none. Record tags: `code-change`, group skills, `wrap-up` (a new row in the README's tag table, named in the summary). Revises an earlier recorded change: none (it reverses #188's Step 7 line, a decision page, not a code-change record).
