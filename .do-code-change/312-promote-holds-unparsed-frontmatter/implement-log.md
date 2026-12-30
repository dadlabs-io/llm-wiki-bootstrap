# Implement log: 312-promote-holds-unparsed-frontmatter

## Steps
- Step 1: red 8/20 (before any script edit), green 20/20; 23/23 after three checks added from the mutation pass (re-frozen with its reason).
- Step 2: wording in `skills/wiki-promote`, `skills/wiki-cycle`, `skills/wiki-update` SKILL.md and `agents/wiki-ingester/AGENT.md`. The committed docs were read against what was built (the changed passages; CHANGELOG.md whole): no mismatch found.
- Not done, by instruction: `install-wiki.ps1 -RefreshOnly`, the `--mode status` check, the toolset commit.

## Existing tests (before the three checks were added; the script is unchanged since)
checker_hold 12/12, unsure_hold 36/36, promote_backlinks 14/14, folder_readme 11/11, repo_trim_wiring 32/32, related_section 9/9, cycle_script_fixes 44/44.

## Hand mutation pass on scripts/wiki-promote.py (scripts/ and tests/scripts/ copied to the session scratchpad; the repo was not mutated)
Each mutant ran against test_frontmatter_hold, test_checker_hold, test_unsure_hold, in that order, stopping at the first failure.

First pass (20 checks): M10 and M16 survived; M15 was killed only because its planted held line was fake. M19 survived; M20 was not read before the second pass replaced it.

Second pass, final test (23 checks; baselines 23/23, 12/12, 36/36). Every kill is by test_frontmatter_hold.

| id | mutant | result |
|---|---|---|
| M0 | canary, unchanged line: exit 4 -> 0 | killed |
| M1 | severity filter inverted | killed |
| M2 | severity filter removed | killed |
| M3 | never a problem | killed |
| M4 | always a problem | killed |
| M5 | join `; ` -> `, ` | killed |
| M6 | code dropped | killed |
| M7 | detail dropped | killed |
| M8 | reason wording | killed |
| M9 | --check does not ask | killed |
| M10 | --check: frontmatter wins over sidecar | killed |
| M11 | promote loop does not ask | killed |
| M12 | frontmatter hint says "fix the sidecar" | killed |
| M13 | promote loop: frontmatter wins over sidecar | killed |
| M14 | held row not recorded | killed |
| M15 | hold applied ahead of --reject-all | killed |
| M16 | hold moved after the unsure hold | killed |
| M17 | --check help clause removed | killed |
| M18 | docstring: new paragraph removed | killed |
| M19 | docstring: --check mode clause removed | SURVIVED |
| M20 | docstring: exit 4 line back to the sidecar wording | SURVIVED |

M19 and M20 change docstring prose only, no behaviour. The plan's "docstring names the new reason" is pinned by M18's paragraph. No check was added for them.
The unchanged `fix = "" if "checker" in problem` line (re-placed by the edit, not changed) and the import got no mutant.

## Pre-review fix (no logic change, mutation pass not rerun)
Date removed from the test's docstring (re-frozen with its reason); the four `# noqa: E402` markers in the first import block, the unused `timezone` and `default_vault` imports and one placeholder-less f-string removed from scripts/wiki-promote.py.
