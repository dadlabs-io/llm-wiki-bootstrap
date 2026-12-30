# Checkpoints: 312-promote-holds-unparsed-frontmatter

## Change confirmation — 2026-12-30

Mark, in the terminal, one question at a time; each answer verbatim.

Size: small

1. Plan review finding 1, the three other texts that act on `--check`: "a" (update all three, one clause each).
2. Plan review finding 5, the paid model run: "a" (skip it; the script test is the proof, the wording goes in PENDING.md).
3. A staged entry's file that cannot be read: "a" (the command stops with the error).
4. The size: "a" (small). The six criteria were shown and all hold.
5. `Trivial stakes: yes` on step 2, the wording step: "a" (no mutation pass for it).

Plan errors fixed before this checkpoint (plan review findings 2, 3, 4 and 6) were listed to him as fixed.
Requirements shown: the behaviour, the warning rule and the effect on the 11 staged entries.
Load-bearing: yes, mildly; question 1 widened the scope by three files.

## Docs — 2026-12-30

docs: notebook commit 1f22b728fc3d1980e734cabb6785bb208f96354f (HEAD before: c9e8f4958fde0326ca6c72d2906b3a7c8e27708c), in C:/github.com/project-notebooks.
Pages in it: 30-the-research-cycle.md, 50-quality-and-promotion.md, decision-frontmatter-loadability-gate-2026-09-08.md.

## Docs revisit — 2026-12-30

Each of the seven `## Docs` entries re-read against the build by the orchestrating session (the changed passages): no difference, no correction, so no notebook commit.
Re-frozen test: the developer appended three checks to test_frontmatter_hold.py after the mutation pass, without asking; none was changed or removed.

## Review round 1, design question — 2026-12-30

Round 1: `met`, 0 blocking, 6 non-blocking. Asked of Mark: merge the repeated error-list expression (around-1) now, though the requirements said `wiki-update.py` stays as it is, with three small points in the same round, or leave it for a card. Answer, verbatim: "a -- so we are taking out the 2 spots and making it a shared function they both use?" Confirmed back to him: four spots in three files, one shared function.
In the round: around-1, spec-1, standards-3, standards-1 (named in the CHANGELOG).
Not done, told to him: standards-2 (the unreadable-file test pins his answer 3) and standards-4 (the plan asks for the docstring check).
Size re-checked: still small. Every function edited is called only inside its own file; no refusal changes.

## Fix round 1, scope — 2026-12-30
Added to plan.md `## Scope` by the developer (not asked of Mark): `tests/scripts/test_refresh_prunes.py`, whose stand-in for the installer's loader must return the new function's strings (its checks are unchanged; step 3 said "pass unchanged", amended in place); `tests/scripts/test_search_mode.py`, for the check on the GPU-check fallback the lint found broken.

## Fix round 1, orchestrator's part — 2026-12-30
Whole diff of the round read; test_frontmatter_hold 31/31, test_search_mode 83/83, test_refresh_prunes 11/11 re-run by the session.
docs: notebook commit 0e60c09f647e8b416adf82dcb3b80f6052e5aaa3 (HEAD before: a1063fdb833e12c6129627cf1c3eabe199523318), in C:/github.com/project-notebooks: 50-quality-and-promotion.md and decision-frontmatter-loadability-gate-2026-09-08.md name `frontmatter_errors()`.
Ledger: around-1, spec-1, standards-3, standards-1 addressed; standards-2 and standards-4 left `open` on purpose (non-blocking; reasons above).
requirements.md's exclusion amended to what was built: the lint cleanup and the GPU-check fallback fix, told to Mark, not asked.

## Review round 2 (focused) — 2026-12-30
`met`: 0 blocking; standards-5 (nit, a renamed local the CHANGELOG does not name) and spec-2 (suggestion, a phrase older than this change, parked) left open. No second fix round.

## Verify, first run — 2026-12-30
`VERDICT: FAIL — coverage`; the other layers PASS, tests-bite off by the project's setting. No code fault found. Missing: a test that the installer refuses a broken agent (row 17); the "expression stands once" search was not marked manual (row 13; plan amended).
A second fix round, so by the Completion oracle:
Size: full — second fix round
One round of the full ceiling's three was already spent. The move raises the ceiling only: the plan was reviewed and confirmed on the small path, so no red-team was run on it and it has no slices. Told to Mark, not asked.
In this round too, page wording the docs readers found incomplete: the ingest agent's usage page, notebook pages 00 and 20, and page 95's test count.

## Fix round 2 — 2026-12-30
The agent refusal has its test (33/33; the mutant on `_install_tooling.py:929` fails three checks). `pre-review.py handback` exits 2 on fix-round-2.md, not checked: its fixes are verify rows and name no review id.
docs: notebook commit c3c4f15d46f9f8e78a6a001f56afe21ff09aad5c (HEAD before: 73f03e8443701d1f861a5ac6f30abbcb39328d0b): pages 00, 20 and 95.
Ledger: standards-5 and spec-2 left `open` on purpose (non-blocking).

## Review round 3 (focused) — 2026-12-30
`met`: 0 blocking. standards-6 (suggestion: the agent's checks repeat the skill's block in the test) and standards-7 (nit: two short import names in the test) left open: test-only, and another round would re-run review and verify for no change in behaviour. The usage-page point parked earlier was fixed in round 2 and is off parked.md.

## Verify, second run — 2026-12-30
VERDICT: PASS (verification-result.md). The first run failed on coverage; fix round 2 answered it. Plan step 3's `manual:` line was added by the session after that failure; Mark is told in the closing message.

## Install — 2026-12-30
Before it, `--mode status` listed as stale only files this change touches. Installed with `new-wiki.py --mode tooling` (what `-RefreshOnly` runs); `--mode status` after: installed, current, toolset current; `cmp` clean on `wiki-promote.py` and `_entry_checks.py`. The installed `--check` on agentic-design: 11 staged, 0 would be held back.
toolset: project-notebooks commit 13f0aa5e7f68cead440d5418f9bcd8a9e1307081.

## Finishing decision — 2026-12-30
keep — verify VERDICT: PASS (verification-result.md), on the branch the run started on
Tags, picked by the session (Mark's standing rule, 2026-12-20): code-change, skills, wiki-promote. Revises no earlier record.
