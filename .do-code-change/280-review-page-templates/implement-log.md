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

## Dispatch 2 — steps 2, 3, 4 (all in tests/scripts/test_seeded_local_files.py)
- Step 2 Expected: red 6 of 7 new tests failed for the missing behaviour (`kept` absent; `_text_fingerprint` stubbed to raise NotImplementedError first); all frozen with `--red-command`. Green: `kept` in `toolset_status`, printed by `print_summary`, `format_tooling_status` (any state), `new-wiki.py --phase docs` (and `--check`). Last run of the file: `50/50 passed`.
- Step 2 Failures (broken `shipped-versions.json` -> `problems`, `failed`, exit 1): NOT BUILT. Conflict: the frozen step-1 tests build their package with `_package`, which writes no list; under the plan's rule that package is broken and `failed` would hold the list problem, turning `test_one_failed_copy_is_listed_failed_the_other_three_are_written` red. Fix needs `_package` to write a valid list = an unfreeze of the five step-1 entries (they load `_package`), which this dispatch cannot confirm. Proposed: `_package` also writes the list; re-freeze the five with `--unfrozen-reason` citing step 2. The list-gating doubt cycle waits on it.
- Step 3: red (`test_an_untouched_copy_follows_a_newer_gold`) failed for the right reason; `_shipped_versions` reads the list (missing/unreadable/odd shape -> nothing matches -> kept). `test_an_edited_copy_is_kept_when_the_gold_moves` passed at once: frozen green, bite shown by mutating the older-version branch to always-seed (it then failed), line restored.
- Step 4: red (the option did not exist; the two refusal tests' first red was vacuous because argparse's unknown-option error also exits 2, so they were strengthened to demand a refusal of the option's own and then frozen); green `_overwrite_local` in new-wiki.py plus the check in `main()`. One frozen test re-frozen with reason (expected .bak bytes built through text-mode write_text). One test added after the doubt cycle (missing local copy: no "saved" claim).
- Search before new functions: `_text_fingerprint`, `_shipped_versions`, `_overwrite_local`, `toolset_seeded_files` checked with Grep for `_text_fingerprint|"kept"|problems`: found none that do this job.
