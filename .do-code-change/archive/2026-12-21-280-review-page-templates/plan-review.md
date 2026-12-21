## Plan review: #280, seed the review-page template and colours page once into the toolset's local/

Plan review: FINDINGS

Style run: ponytail only (Mark, 2026-12-19). It ran by hand from agent-builder's uninstalled `reviewing-plans`
(`reference/style-ponytail.md`, Method and Report shape verbatim, plus the Never-seen-live paragraph). The reviewer was
a fresh `doubt-reviewer` (Read, Grep, Glob), because `plan-reviewer` is not installed. Its brief gave the two files'
paths to read in full rather than quoting them. `readonly-guard.py check --step plan-review`: PASS, nothing changed.

### Findings

Every finding below was sorted as real and classed `plan error`. Each correction is already applied to `plan.md`.

1. **A second `--overwrite-local` loses the first `.bak`** (ponytail)
   - **Plan section:** step 4
   - **Code:** none yet (new flag)
   - **Case:** edit A, overwrite (`.bak` = A), edit B, overwrite again: the `.bak` becomes B and A is lost.
   - **Fix class:** plan error. An existing `.bak` → exit 2 naming it; nothing written. Fixed.
2. **Missing seeded files would read `current`** (ponytail)
   - **Plan section:** Implementation Decisions, step 1
   - **Code:** `scripts/new-wiki.py:802`, `scripts/_install_tooling.py:1228`
   - **Case:** an older toolset after `git pull`: `--check` exits 0 and `--mode status` says current, and then the
     refresh writes three files.
   - **Fix class:** plan error. A non-empty `seed` makes the state stale; step 1 tests it. Fixed.
3. **Tests would touch the real hash record** (ponytail)
   - **Plan section:** Implementation Decisions, Testing Decisions
   - **Code:** `scripts/_install_tooling.py:32`, `tests/scripts/test_global_toolset.py:696`
   - **Case:** a fixed `~/.claude/wiki-scripts/` path ignores the tests' `$WIKI_GLOBAL_CONFIG`.
   - **Fix class:** plan error. The record sits beside the machine config, which the tests already redirect. Fixed.
4. **A file equal to the gold but with no record would never update again** (ponytail)
   - **Plan section:** Implementation Decisions, step 2
   - **Code:** none yet
   - **Case:** a cloned notebook on a new machine, or a lost record: every later gold change is skipped.
   - **Fix class:** plan error. When the file equals the gold, its hash is recorded. Fixed.
5. **A failed record write would crash the refresh** (ponytail)
   - **Plan section:** Implementation Decisions, Invariants
   - **Code:** `scripts/_install_tooling.py:223`
   - **Case:** the record is unwritable → a traceback mid-refresh.
   - **Fix class:** plan error. The write goes through `_guarded` and lands in `failed`. Fixed.
6. **The no-colour test missed `rgb(...)` colours** (ponytail)
   - **Plan section:** step 5
   - **Code:** v1 `template.html:7`
   - **Case:** `--line`, `--card`, `--pill` and `--acc-soft` use `rgb(...)`.
   - **Fix class:** plan error. The test also rejects `rgb(`, `hsl(` and named colours. Fixed.
7. **Some v1 colours have no light/dark pair** (ponytail)
   - **Plan section:** step 5
   - **Code:** v1 `template.html:7,14,16,19,28,51`
   - **Case:** the header band and the text on it use one colour in both themes.
   - **Fix class:** plan error. Those roles get one value marked "both themes"; nothing is invented. Fixed.
8. **The plan moved Decision 1's record without saying so** (ponytail)
   - **Plan section:** Implementation Decisions
   - **Code:** `scripts/_install_tooling.py:845`
   - **Case:** requirements said "in the install manifest"; the plan used a separate file.
   - **Fix class:** plan error. The plan and the requirements now both name the separate record and why. Fixed.
9. **The "newer template" notice had no code carrying it** (ponytail)
   - **Plan section:** step 3
   - **Code:** `scripts/new-wiki.py:808-823`, `scripts/_install_tooling.py:1216`
   - **Case:** an edited copy with a newer gold copy would print nothing.
   - **Fix class:** plan error. The plan names the print loops and status fields. Fixed.
10. **`--overwrite-local --dry-run` was unspecified** (ponytail)
    - **Plan section:** step 4
    - **Code:** none yet
    - **Case:** a dry run that renames to `.bak` writes.
    - **Fix class:** plan error. A dry run renames nothing; step 4 checks it. Fixed.
11. **A comment said "created once"** (ponytail): it now says "created when missing, updated only while untouched".
    Plan error, fixed. The lean point (reuse `_sha256`) is applied too.

### Disputed
none

### What holds up
`toolset_files()` is left unchanged, so `local/README.md` and the user's other files keep today's behaviour. The
install creating a missing file holds. Nothing is installed or merged.

### Not checked
- Whether `--uninstall` should remove `~/.claude/wiki-toolset-seeded.json`. It is beside the machine config, which
  uninstall already leaves (`LEFT_ON_UNINSTALL`), so the plan leaves the record too. Step 6 names it in the install docs.
- How a page builder's placeholder pattern meets CSS `%` values (`width:100%`). The colour placeholders are `%C:<role>%`,
  which CSS never writes. The builder is #290's.
- The regular style was not run (Mark asked for ponytail). The red-team, the full path's other plan check, has not run.
