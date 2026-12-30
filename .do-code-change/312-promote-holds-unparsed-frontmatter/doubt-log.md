# Doubt log: 312-promote-holds-unparsed-frontmatter

## Step 1: the frontmatter hold in wiki-promote.py

CLAIM: "`_frontmatter_problem` and its two call sites hold an entry with a frontmatter ERROR in `--check` and in the promote loop, change no other hold, and never run for `--reject-all`."
Cycle 1: without PyYAML a YAML-only error is not found — noise (pyyaml is a declared dependency in pyproject.toml, and the hold is by design the lint's own check); an unreadable entry mid-run raises after earlier promotions, skipping the rebuild — noise (unseen case; Mark's decision that it stops the command, and `promote_entry` reads the same way today); the `--check` line carries no release hint — contract misread ("held line" means the promote loop's HELD line; `--check` carries no hint for any reason, and step 2's clauses cover it); the lint skips exempt files (`_` prefix, rollback or review type, superseded) and the promote check does not — noise (no staged entry of those kinds has been seen; the requirement is to run the check on each staged entry).
STOP: trivial findings

## Fix round 1

No non-trivial decision: a move of one expression into `frontmatter_errors` (no new branch) and a one-line correction to the GPU-check fallback, each pinned by a check.
