## Red-team: plan step 7, an edited seeded file is offered three choices (overwrite / save beside as .shipped / ignore)

Reviewer: `red-team-reviewer`, fresh context, foreground flag set; readonly-guard `red-team-3` PASS.

### Kill-assumptions (ranked)
- **Claim:** "It prompts only when `sys.stdin.isatty()` is true ... The same offer runs after the `--phase docs` refresh
  and after the global install's summary (`--mode tooling`)."
  **Fails if:** the plain `install-wiki.ps1` run in a console reaches `input()` (install-wiki.ps1:212 runs
  `--mode tooling`): requirements Decision 3 (requirements.md:40, confirmed "as recommended") says "the installer never
  stops to ask ... a Claude session that ran it asks the user one file at a time"; step 7 reverses it without saying so,
  and plan.md:90's Out of Scope names only the `.ps1` prompt.
  **Evidence to get now:** Mark's answer.
  **Kill criterion:** Mark keeps Decision 3 → no `input()` at all; the run prints the choices and their commands, and a
  Claude session asks.
  **Cheapest test:** ask.
  **Fix class:** choice — keep Decision 3 (print the three choices with commands; the session asks; no prompt code), or
  reverse it (a terminal prompt in the Python install path).
- **Claim:** "Frozen tests it expects to touch ... seven frozen today."
  **Fails if:** the 11 fix-3 tests are all frozen (test-freeze.json): `test_a_failed_bak_copy_exits_1`,
  `test_a_failed_gold_write_exits_1`, `test_a_failed_local_folder_exits_1` are unnamed, and they patch `shutil.copyfile`
  / `Path.mkdir`, which `atomic_write_bytes` never calls; the step-7 seam "the `_overwrite_local_with_a_failing`
  pattern" (plan.md:81-82) patches the wrong function.
  **Evidence to get now:** test-freeze.json fix-3 entries (read by the reviewer: 11).
  **Kill criterion:** any of the 11 left unnamed.
  **Cheapest test:** grep the freeze file for `frozen_at_step": "fix-3"`.
  **Fix class:** plan error — name all 11 for unfreeze; the seam patches `open`/`os.replace` (or `atomic_write_bytes`).
- **Claim:** "The same offer runs after ... `--mode tooling`, from one function."
  **Fails if:** an edited file is refreshed through `wiki-upgrade.py` (scripts/wiki-upgrade.py:61,68, which
  new-wiki.py:496-497 names the preferred refresh path) or Phase B's install-if-missing (new-wiki.py:982): no offer.
  **Evidence to get now:** read the three callers of `print_summary`.
  **Kill criterion:** a caller that prints `edited, kept` with no offer.
  **Cheapest test:** grep `print_summary(` / `_print_tooling_summary(`.
  **Fix class:** plan error — name every caller that prints the summary (phase_tooling, Phase B, wiki-upgrade.py) and
  add `scripts/wiki-upgrade.py` to `## Scope`; the offer is called by the callers, not inside `print_summary`.
- **Claim:** failures are "named and counted as failed after the offer"; end of input → ignore.
  **Fails if:** `phase_docs` (new-wiki.py:876-890) and `phase_tooling` (:510-517) return their exit before the offer
  runs, so an `o` that fails still exits 0; a bare `input()` raises EOFError.
  **Evidence to get now:** the two return sites.
  **Kill criterion:** an offer-time failure with exit 0.
  **Cheapest test:** a test with `o` and a failing replace, checking the exit code.
  **Fix class:** plan error — the offer returns its failures and the caller folds them into the exit; EOFError and
  KeyboardInterrupt → ignore. (Moot if Decision 3 is kept: no write happens inside the offer.)
- **Claim:** "returns without reading stdin: it never blocks."
  **Fails if:** a script-style test runs `--phase docs` as a subprocess with no `stdin=` (test_seeded_local_files.py:97-102)
  from a console: the child sees a TTY and blocks.
  **Evidence to get now:** the `_run` helper.
  **Kill criterion:** any subprocess test that inherits a console stdin.
  **Cheapest test:** run the file from a console with an edited copy.
  **Fix class:** plan error — subprocess tests pass `stdin=subprocess.DEVNULL`. (Moot if Decision 3 is kept.)

### What holds up
- `_atomic_io.atomic_write_bytes` is as the plan says: temp `<name>.tmp.<pid>.<8hex>` beside the target, one
  `os.replace`, the destination untouched on failure, its cleanup error swallowed so the caller's glob is the right check
  (`scripts/_atomic_io.py:63-67, 101-121`).
- The `problems` path: no offer on a broken list, and the problem still reaches `failed` and exit 1.
- `print_summary` reads `kept` with `.get`, so older summary dicts still work.
- The `.bak`-then-gold order with removal of the duplicate `.bak` on failure.

### Could not assess
- Whether Claude Code's Bash/PowerShell tools give the child a TTY on stdin (moot if Decision 3 is kept).
- Whether `test_new_wiki_tooling_mode_exits_1_when_a_toolset_write_failed`'s summary holds a non-empty `kept`.
- "One failed file never stops the others": the function does not exist yet.
- no standing rule found: the default "unknown answer / end of input → ignore". CLAUDE.md:101 concerns only the PowerShell
  `Read-Host` fallback.

VERDICT: KILL-ASSUMPTIONS FOUND
