# Parked — 244-repo-ingest-code-check

- `tests/scripts/test_local_folder.py` fails 3 of 23 (`test_phase_b_writes_local_readme_with_shipped_bytes_for_{stubs,empty,none}`: the scaffolded best-practices/local/README.md is not byte-equal to the shipped seed; likely CRLF in this checkout). Came up after steps 10-12. Outside: it fails identically on the fixed point 3eefe7e (run 2026-11-23 in a detached worktree: 20/23), and neither the test nor `seed/best-practices-local/` changed in this run. Likely belongs with #253 (the local README seed) or its own card.
