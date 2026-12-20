# Implement log — 280-review-page-templates

Baseline before any edit (`run_all.py`, every tests/scripts/test_*.py as a standalone script): `files 79, non-zero 0`.
`uv run pytest tests/scripts -q` does not work on this repo (the files are scripts that sys.exit at import; pytest INTERNALERROR "SystemExit: 0" on test_global_toolset.py, run at baseline).

## Step 1 — green (partial: see below)
- New file `tests/scripts/test_seeded_local_files.py` (5 tests, run with test names as arguments). Red witnesses frozen for test 1, 3, 4, 5; test 2 frozen green with a reason (bite shown by mutating `or seed` out of the state).
- Last run of the file: all pass (13/13 before the dry-run snapshot was widened; the dry-run test then 4/4).
- Code: `SEEDED_FILE_NAMES`, `toolset_seeded_files` in `scripts/_install_tooling.py`; `seed` key in `toolset_status` (stale when non-empty); seed loop in `seed_toolset` through `_guarded`; `new-wiki.py` phase_docs prints SEED (check), `seeded` lines and a closing count.
- Search: new function `toolset_seeded_files`, searched for: toolset_seeded, _text_fingerprint, seeded, sha256, hashlib, fingerprint; found none besides `_sha256` (raw bytes, not usable).
- A first green wrote the `_guarded` copy before its test; I deleted it back to a plain copy, ran the failure test red, froze it, then re-added the guard.
- Moved from step 1 to step 5: the three frozen tests in test_global_toolset.py (they use the real package, which holds no gold files until step 5).
