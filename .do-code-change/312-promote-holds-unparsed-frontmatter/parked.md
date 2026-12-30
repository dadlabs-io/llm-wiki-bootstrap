# Parked: outside this change

From review round 1, `Nearby:` (older than this change, advisory; as the reviewer reported them, not reproduced):

- for the task list: `scripts/wiki-promote.py:858`, `--verify` passes the notebook's own folder where `wiki-verify.py` adds the notebook's name again, so it looks for `<notebook>/<notebook>`, warns "topic root not found" and leaves the entry unverified.
- for the task list: `scripts/wiki-promote.py:475`, a corrupt `_signals/<slug>.json` is read as empty and overwritten as `unverified`, losing its earlier fields with no warning.
- for the task list: `scripts/wiki-promote.py:601`, `reject_entry()` looks only for the dot-form sidecar, so a legacy `_proposed_metadata.json` is left behind in `proposed/` (already noted in PENDING.md, #298).
- for the task list: `scripts/wiki-promote.py:830`, the docstring promises exit 3 for a cancelled review, but `q` exits 0.
