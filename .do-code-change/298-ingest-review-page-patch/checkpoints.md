# Checkpoints: 298-ingest-review-page-patch

## Requirements confirmation — 2026-12-26

- Decision 1 (how the five publishing situations are tested), asked with the by-hand alternative. Mark, in the terminal, chose: "Stand-in tool (Recommended)".
- The requirements as a whole. Mark, in the terminal, after being shown the summary, the exclusions and the file: "isnt that the list we alreadyt signed off on, you are just confirming?" The session answered yes, said it would run the full process on its own branch, and asked "Want me to start the patch now?" Mark: "patch please".

Size: full — recommended by the session (Decision 1 adds a stand-in tool server, an open design choice, and more than one skill and script change); accepted by "patch please"
Branch: features/298-ingest-review-page-patch

## Plan confirmation — 2026-12-26

Asked one at a time in the terminal; Mark's chosen option, verbatim:

1. Test seams, saved sessions for the five tightened checks: "Yes, use saved ones (Recommended)"
2. The case writer may replace the named existing checks: "Yes, replace them (Recommended)"
3. `publish_files` for every publish and rebuild: "Every page (Recommended)"
4. The spend, $51.90 planned and $70.80 at most: "Yes (Recommended)"
5. If the old rebuild text already passes: "Accept it, keep the fix (Recommended)"
6. After a fixed instruction: "Same test again (Recommended)"
7. Item 12: "Use the saved run (Recommended)"
8. The red-team's eight disputed points, shown on a page with a note box each (https://claude.ai/artifact/RMCoaS1QaTg4jvifPedA3d). His note on each of the eight: "nothing to do". In the terminal: "ok the list of 8 -- yeah they are minor and not required I agree with you (answsers updated)". All eight disputes are accepted; the plan does not change for them.
9. Trivial stakes for steps 2, 3, 24 and 27, and the sign-off of the plan: "Yes, and start building (Recommended)"

The red-team's four kill-assumptions: the two marked choice are answers 5 and 6 above; the two marked plan error were fixed in the plan before this checkpoint. The plan review's one choice is answer 7; its eight plan errors were fixed before this checkpoint.

Final spend after answer 7: $48.40 planned for 50 sessions, at most $67.30 for 64. Not covered: the 36 older cases and the install, each its own yes.

Load-bearing? Yes for the spend and for what closes the rebuild step; the rest confirmed the plan as written.

Size: full — unchanged

## Docs — 2026-12-26

- Written, before any code: `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `wiki-seed/user-guide.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `tests/skills/README.md`, `tests/skills/PENDING.md`, `CHANGELOG.md`.
- docs: no notebook commit, so no hash and no prior HEAD. The three `wiki:` entries of `## Docs` were not written in this pass: the plan writes them at the final docs pass, after the install (step 27).
- `--report-only`, `--refresh-only` and `--claims-only`: their lines in both usage pages were left as they are; the revisit after slice C changes the line of each mode whose text changed.
- `PENDING.md` and `CHANGELOG.md` claim no result for #298. The revisits fill in run ids, verdicts, costs, case ids and any mode that changed.

## Plan order corrected — 2026-12-26

A plan error the docs step found, fixed by the session: steps 26 (install) and 27 (the three wiki pages) were the wrong way round. Verify's docs layer needs the wiki pages' commit, and the install waits for verify. Step 27 now runs before verify, and step 26 is a finish step. What is built, tested or paid for does not change; Mark is told in the next report.

## Docs revisit, slice A — 2026-12-26

Re-read against the build: `CHANGELOG.md`, `skills/wiki-cycle/wiki-seed/wiki-cycle.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`, `wiki-seed/user-guide.md`, `tests/skills/PENDING.md`, `tests/skills/README.md`. Differences: none in behaviour. `PENDING.md`'s two #298 rows now name slice A's runs, verdicts, costs and the new case. The README's stand-in section describes slice D, not built yet. No notebook page was touched.
