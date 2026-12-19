## Red-team (second run): #280 revised for Mark's design B, shipped fingerprints in place of a machine record

This run checked only the claims B changed. The reviewer was a fresh `red-team-reviewer` (Sonnet). It came back as a
launch notice, and I waited for it. `readonly-guard.py check --step red-team-2` passed. The first run's report is
`plan-red-team.md`, and its items 1, 2 and 5 still stand as applied.

### Kill-assumptions (ranked)
- **Claim:** "each gold file's current fingerprint is in `shipped-versions.json`, pinned by a test"
  **Fails if:** three existing tests count the files in `failed`. They are `test_global_toolset.py:243-248`
  (`failed_paths == sorted(DOC_NAMES + ["README.md"])`), `:443-459` (`len(failed) == 1`) and `:562-570`
  (`len(DOC_NAMES) + 1` operations). The four new seeded writes under `local/` add four names to each, so all three
  go red.
  **Evidence to get now:** those lines
  **Kill criterion:** the suite is red after step 1
  **Cheapest test:** run them after step 1
  **Fix class:** plan error. Step 1 updates all three to expect the four seeded files. They test the old behaviour,
  so updating them is part of the change (Mark's rule "code change means test change"). Because they grade my own
  change, Mark is told in one line before they are edited. Applied.
- **Claim:** "A fingerprint is `_install_tooling._sha256` of the content after normalising CRLF to LF"
  **Fails if:** `_sha256(path)` hashes `read_bytes()` raw (`_install_tooling.py:856-858`) and cannot normalise. A test
  using it on a CRLF Windows checkout (there is no `.gitattributes`) would record CRLF hashes that no LF machine
  matches.
  **Evidence to get now:** `_install_tooling.py:856-858`
  **Kill criterion:** the test's fingerprint differs from the runtime's for the same checked-out file
  **Cheapest test:** fingerprint one gold file written once with CRLF and once with LF; both give the same value
  **Fix class:** plan error. A new `_text_fingerprint(path)` hashes the bytes with CRLF replaced by LF. The runtime
  and the test both call it, and step 5 adds the CRLF/LF test. Applied.
- **Claim:** "A missing or unreadable list → … the refresh names the list's problem in `failed`"
  **Fails if:** `toolset_status` returns no `failed` (`:205`), so `--check`, `--mode status` and a dry run say nothing.
  A real refresh would exit 1 ("refresh is incomplete", `new-wiki.py:819-821`) on every run until the list is fixed.
  **Evidence to get now:** `_install_tooling.py:205,245-258`; `new-wiki.py:797,819-821`
  **Kill criterion:** a broken list stays silent somewhere it should be reported
  **Cheapest test:** step 2's broken-list case, run once through status and once through a real refresh
  **Fix class:** plan error. The list is package data pinned by a test, so a broken one means a broken checkout and
  should be reported loudly (memory "flag bad input"). `toolset_status` gains a `problems` list that names it, and
  `--check`, `--mode status` and the summary all print it. A real refresh also puts it in `failed` and exits 1 until
  it is fixed. Nothing is overwritten meanwhile. Applied.
- **Claim:** "`new-wiki.py --phase docs` … prints `seed` and `kept`"
  **Fails if:** the refresh's closing line counts only added, replaced and removed (`new-wiki.py:816-818`), and
  `--check` loops over three keys only (`:797`).
  **Evidence to get now:** `new-wiki.py:794-823`
  **Kill criterion:** a seeded file is written or kept with no line saying so
  **Cheapest test:** step 1's `--check` subprocess test greps the four names; step 2 greps `edited, kept`
  **Fix class:** plan error. Both printers are named in the plan, and `format_tooling_status` reads `kept` with
  `.get`, so the existing summary dicts without it (`test_global_toolset.py:549-554`) still pass. Applied.

### Trade-offs the plan accepts (design B, Mark's pick)
- A version of a gold file that reached a toolset without its fingerprint being appended is kept from then on as
  "edited". An example is a `--phase docs` run on an unfinished branch. It is safe, it is named on every refresh, and
  `--overwrite-local` clears it. The test pins only the current gold.
- A copy that exactly equals an older shipped version is replaced without asking. Under B that is what "untouched"
  means, and it is what Mark chose.
- A BOM, a lone CR, or an editor's trailing newline makes a copy count as edited, so it is kept. That is safe, and the
  notice names it.
- `kept` and a missing seeded file can both show at once (state `stale` from `seed`). That is consistent with the rules.

### What holds up
- `pkg` is the repo checkout for the install, for `--phase docs` and for status, so `seed/` and the list are
  always there. Nothing installs a copy of the package without `seed/`.
- Nothing copies `seed/best-practices-local/` wholesale. `new-wiki.py:963-967` copies only the README, so the list
  never leaks into a project's `local/`.
- A separate seeded list keeps `replace`, `stale` and `not-checked` meaning what they did.
- Temporary packages work: `toolset_files` skips missing sources (`test_global_toolset.py:498-508` already does this).
- `test_refresh_prunes.py`, `test_not_checked.py` and `run_skill_test.py:150` are unaffected.

### Could not assess
- no standing rule found: "a copy matching an older shipped version is replaced without asking". It is Mark's B, and
  the requirements' "never overwritten without a yes" applies only to edited copies.
- no standing rule found: "`kept` never makes the state stale".
- Whether Windows editors add a BOM or a trailing newline in practice. That needs a real edit.
- The doc lines step 6 names. They were read when the plan was written; the build re-reads them.

VERDICT: KILL-ASSUMPTIONS FOUND
