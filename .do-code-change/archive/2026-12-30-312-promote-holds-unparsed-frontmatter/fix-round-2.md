# Fix round 2: 312-promote-holds-unparsed-frontmatter

The findings in this round are verify rows and a docs reader's wording gap (verification-result.md, checkpoints.md), not review ids, so no heading names one.

## Verify row 17: the installer's refusal of a broken agent is now tested
Test only, no new branch.
Docs: no documented behaviour changed
- Search: Grep `_frontmatter_ok\(` over `scripts/`: the definition and two calls, `_install_tooling.py:903` (skills) and `:929` (agents). Both calls are now pinned.
- Site changed: the installer section of `tests/scripts/test_frontmatter_hold.py`. It breaks `TRAVEL_AGENTS[0]`'s `AGENT.md` in the same dry install; the whole-list check now expects the skill's and the agent's entry (still `==`), and two checks were added for the agent's entry and refusal line.
- Frozen green, since the code was already right: bite shown by mutant R2-M1 (implement-log.md), 30/33 against 33/33 unmutated.

## The ingest agent's usage page names frontmatter beside a broken sidecar
One-line correction, no new branch.
Docs: agents/wiki-ingester/wiki-seed/wiki-ingester.md
- Search: Grep `promote script's check|broken sidecar` over the repository, `.do-code-change/` left out: this sentence, and one long line in `tests/skills/PENDING.md` (not opened past the match).

## Checks
- `pre-review.py handback` on this file: exit 2, `names no fix` (no review id to name; none invented).
- `uv run python tests/scripts/test_frontmatter_hold.py`: 33/33 passed.
- `uv run python tests/scripts/test_seeded_gold_files.py`: 51/51 passed.
- `uv run python tests/scripts/test_seeded_local_files.py`: 324/324 passed.
- `uv run python tests/scripts/test_global_toolset.py`: 91/91 passed.
- `uv run ruff check --no-cache --force-exclude` on the test file: All checks passed!
- check-freeze.py: `frozen-tests layer: PASS — 2 entries checked (+ 949 from earlier changes), all match or unfrozen with a reason (49 retired: deleted on purpose) (446 frozen green, each with its reason)`
- scope-guard.py check: `scope-guard: exit 0 - PASS: every touched file is inside the declared scope`
- floor-guard.py --base ad2a631: `floor-guard: clean (356 added, 52 removed lines checked)`
- No `.pre-commit-config.yaml`; no `CONSTRAINTS.md` in the repository root (as fix round 1 recorded).
- No doubt cycle (neither fix adds a branch) and no name review (no test name changed).
