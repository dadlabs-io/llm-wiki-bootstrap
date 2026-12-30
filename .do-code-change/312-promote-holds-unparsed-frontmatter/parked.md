# Parked: outside this change

From review round 1, `Nearby:` (older than this change, advisory; as the reviewer reported them, not reproduced):

- for the task list: `scripts/wiki-promote.py:858`, `--verify` passes the notebook's own folder where `wiki-verify.py` adds the notebook's name again, so it looks for `<notebook>/<notebook>`, warns "topic root not found" and leaves the entry unverified.
- for the task list: `scripts/wiki-promote.py:475`, a corrupt `_signals/<slug>.json` is read as empty and overwritten as `unverified`, losing its earlier fields with no warning.
- for the task list: `scripts/wiki-promote.py:601`, `reject_entry()` looks only for the dot-form sidecar, so a legacy `_proposed_metadata.json` is left behind in `proposed/` (already noted in PENDING.md, #298).
- for the task list: `scripts/wiki-promote.py:830`, the docstring promises exit 3 for a cancelled review, but `q` exits 0.

From review round 2:

- for the task list: `agents/wiki-ingester/AGENT.md:267` says `--check` exit 0 proves the sidecar names a full-path `target_folder`; the script only warns about a bare folder name and still exits 0. Older than this change (ledger spec-2, suggestion, left open).

From the docs readers:

- for the task list: `agents/wiki-ingester/wiki-seed/wiki-ingester.md:59` says the promote script's check catches "a broken sidecar"; it now also catches frontmatter that does not parse. True but incomplete; a few words.
