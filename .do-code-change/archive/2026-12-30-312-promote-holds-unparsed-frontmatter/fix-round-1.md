# Fix round 1: 312-promote-holds-unparsed-frontmatter

## around-1: one shared `frontmatter_errors`, called by all four places
Refactor, no new branch.
Docs: INSTALL-INVENTORY.md (helpers row names `frontmatter_errors`), CHANGELOG.md 2026-12-30, the module docstring of `_entry_checks.py`
- Search: Grep `frontmatter_errors|check_frontmatter_loadable|_frontmatter_ok` over the repo, and afterwards Grep `if sev == .ERROR` over `scripts/`, which finds the expression once, in `_entry_checks.py`.
- Sites fixed: `wiki-promote.py` `_frontmatter_problem`; `wiki-update.py` `write_curated` and `regate_entry`; `_install_tooling.py` `_frontmatter_ok`, with its loader's `getattr`, docstring and WARN line naming the new function. The lint's two calls are untouched.
- Refusal texts: unchanged. Pinned before the move for filing, re-gate and installer (none of the three had a check of its text), green on the old code.

## spec-1: exit 0 of `--check` also means the entry's frontmatter parses
One-line correction, no new branch.
Docs: skills/wiki-update/SKILL.md, agents/wiki-ingester/AGENT.md
- Search: Grep `Exit 0 means|names a full-path` over `skills/` and `agents/`: two matches, both fixed.

## standards-3: the test fixture's backlinks are the documented objects
One-line correction, no new branch.
Docs: no documented behaviour changed
- Search: the fixture has one `suggested_backlinks`, in `stage()` of `test_frontmatter_hold.py`.

## standards-1: the CHANGELOG names the shared function and the cleanup
One-line correction, no new branch.
Docs: CHANGELOG.md 2026-12-30, INSTALL-INVENTORY.md

## GPU-check fallback: it raised NameError instead of reporting no GPU
One-line correction, no new branch.
Docs: CHANGELOG.md 2026-12-30, its own bullet
- Found by ruff (F841, F821) on a changed file, not by a review finding. `_load_gpu_check` binds the message before the lambda; red first in `test_search_mode.py`.

## Lint cleanup the Pre-review gate forces
No behaviour change. `_entry_checks.py`: three `l` variables renamed. `wiki-update.py`: unused `timedelta` and `default_topic` imports, the `# noqa: E402` markers on the two import lines edited, four f-strings without placeholders. `_install_tooling.py`: one f-string. `test_search_mode.py`: its older `l` variables renamed. `uv run ruff check --no-cache --force-exclude` on the seven changed Python files: All checks passed.

## Departures from the plan
- `test_refresh_prunes.py`: its stand-in for the installer's loader returned a tuple; it now returns a string, as the new function does. Its checks are unchanged. Step 3 said the existing tests pass unchanged; plan.md is amended in place, with the file and `test_search_mode.py` added to `## Scope`, and a note in checkpoints.md. The edit gate refused the first edit of the file until Scope listed it.

## Checks
- new function, searched for: the expression's four copies (Grep above); they are the callers moved onto it.
- Tests and the mutation pass: implement-log.md.
- No `.pre-commit-config.yaml` and no `CONSTRAINTS.md` in the repository root.
