# Plan — #280: seed the review-page template and colours page once into the toolset's local/

Written against requirements Decisions 1-4 as confirmed by Mark on 2026-12-19, Decision 1 as his design B (20:45Z,
after the red-team: the repo ships every version's fingerprint; no record on the machine). Corrected in place for the
11 plan errors in `plan-review.md` and the red-teams' plan errors (`plan-red-team.md`, `plan-red-team-2.md`); revised
for B. Not yet
confirmed as a plan.

Classification: **vertical slice** (one feature: four user-owned files that the install creates and then respects).
Size proposed: **full**. Open Decisions 1-4 fail small-path criterion 1. The other five criteria hold: callers sit
inside Scope; no schema; no live data write in tests; no HIGH file; no existing refusal changed. Production files in
Scope: 3 code + 3 seed + docs.

## Problem Statement

The ingest review and overnight pages exist only as hand-made drafts in a session folder. The install can only ship
toolset files it replaces on every refresh, so it has no way to give a user a template and a colours page that their
edits survive.

## Solution

Four gold files in `seed/best-practices-local/`: `colours.md`, `review-page.html` (the one shared layout), and one
template per page, `ingest-review.md` and `overnight-review.md`, each opening with `layout: review-page.html` (Mark,
2026-12-19: "built for 2, but we only have 1 for now"). A second, separate list of "seeded" toolset files sits beside
`toolset_files()`. Beside the gold files ships `shipped-versions.json`: for each seeded file, the fingerprint of every
version we have ever shipped. A refresh compares the user's copy against it: missing → created; a match with an older
version → untouched, so replaced by the gold; a match with none → edited, kept and named (`edited, kept: <file>`),
status still `current`. `new-wiki.py --phase docs --overwrite-local <file>` takes the gold over an edited copy, saving
the user's copy as `<file>.bak` first.

## Implementation Decisions

- The seeded files are their own list, never added to `toolset_files()`. `toolset_status()` and `seed_toolset()` read
  that list through one new function, so `replace` and `stale` keep their meaning for every other file:
  ```python
  def toolset_seeded_files(pkg: Path) -> dict:  # {path in toolset: gold source}; created when missing, updated only while untouched
  ```
  It returns only gold files that exist (`is_file()`, as `toolset_status:186` filters), so an empty package still
  reads `not-checked`; `global_tooling_status`'s `not_checked` counts the seeded gold beside `toolset_files()` (`:1224`).
- The fingerprint list is `seed/best-practices-local/shipped-versions.json`, `{"<file name>": ["<sha256>", ...]}`, oldest
  first, the current gold's fingerprint always included. It is package data: never copied into the toolset (it is not
  in the seeded list), and nothing is written on the user's machine besides the seeded files themselves. A missing or
  unreadable list, or one of the wrong shape (not an object of file name → list of 64-hex strings), is a broken
  checkout when the package ships seeded gold (a package with no seeded gold needs no list), reported loudly: `toolset_status` gains a `problems` list naming it (printed by
  `--check`, `--mode status` and the summary; `--check` exits 1 while it is non-empty, as for `stale`); every present seeded file that differs from the gold counts as kept
  (nothing is overwritten on a guess); a real refresh also puts it in `failed`, so it exits 1 until the list is fixed.
- A fingerprint is a new `_text_fingerprint(path)`: sha256 of the bytes with CRLF replaced by LF, as `toolset_status`
  already compares (git converts line endings on checkout; the repo has no `.gitattributes`). `_sha256` hashes raw
  bytes and is not used for it. The runtime and the gold-file test call the same function.
- Per seeded file, on status and refresh: missing → `seed` (written); equals the gold → nothing; matches an older
  shipped fingerprint → `seed` (replaced by the gold); matches none → `kept`. A non-empty `seed` makes the state
  `stale`, like `add`; `kept` never does. Our own loop (Mark, 2026-12-19: "We will always roll the changes back into the
  main process"): a tweak to our copy shows `edited, kept` until it is copied into the gold and its fingerprint
  appended; then our copy equals the gold and is in step again.
- Where the lists print: `new-wiki.py --phase docs` (with and without `--check`) prints `seed`, `kept` and `problems`
  beside `add`, `replace` and `remove` (the `--check` loop at `new-wiki.py:797` and the closing count at `:816-818`). `print_summary` (`_install_tooling.py:1393`) prints `seed` and `kept`. `global_tooling_status`
  passes `kept` through, and `format_tooling_status` reads it with `.get` (older summary dicts lack it) and prints each as `edited, kept: <file>` whatever the state: its
  toolset block today prints only when the state is not `current` (`:1278`).
- `--overwrite-local <name>` takes a file name from the seeded list (`colours.md`), never a path. It is valid only with
  `--phase docs`, refused with `--check`, and acts on the named file alone: it returns before `seed_toolset`, so no
  other toolset file changes (memory "refresh installs all of HEAD"). With `--dry-run` it says what it would do and
  renames or writes nothing.
- Colours: every colour in the v1 template, `rgb(...)` values included, becomes a named placeholder. Roles that v1
  colours the same in both themes (the header band `#1a1f36`, the text on it `#e9ecf1` `#c9cfdb` `#9aa4b2`, the cyan
  on it `#61dafb`) are listed in `colours.md` with one value, marked "both themes". Each `rgb(r g b/alpha)` form in v1
  is its own role with v1's value. `transparent` and `currentColor` stay as they are, since they are not colours a user
  picks. No colour is invented.

## Testing Decisions

- Seam: `toolset_status(pkg, root)` and `seed_toolset(pkg)` on a temporary toolset and a temporary package (its own
  gold files and `shipped-versions.json`), with `$WIKI_GLOBAL_CONFIG` pointing at a temporary config, as
  `tests/scripts/test_global_toolset.py` already does.
- Seam: `format_tooling_status` and `print_summary` on a status dict holding `kept`, their output captured.
- Seam: `new-wiki.py --phase docs --overwrite-local <name>` run as a subprocess against a temporary toolset (as the
  existing `--phase docs` tests do).
- Seam: the gold files themselves, read by a test: no hex colour in the template, every colour placeholder is a role
  in `colours.md`, and each gold file's current fingerprint is in `shipped-versions.json`.
- manual: step 6 — each doc line read against steps 1-5's behaviour; listed in the run notes.

## Out of Scope

- #290 (the ingest page built by `/wiki-cycle`, answers saved with the artifact `db` capability and read back).
- An interactive prompt in `install-wiki.ps1` (Decision 3's alternative).
- Per-wiki copies in a project's own `local/`; per-project colours.
- Installing: no `-RefreshOnly`, no merge.

## Scope

- scripts/_install_tooling.py
- scripts/new-wiki.py
- seed/best-practices-local/**
- seed/how-to/_FRAMEWORK_MANAGED.md
- seed/global-toolset-README.md
- wiki-seed/**
- INSTALL-INVENTORY.md
- CHANGELOG.md
- tests/scripts/**
- .do-code-change/280-review-page-templates/**

## Invariants

- `local/README.md` is still replaced when it differs, and counts toward stale. Pinned by the existing "local README"
  checks in `tests/scripts/test_global_toolset.py`.
- A user's own file in `local/` that is not one of the four seeded names is never added, changed or removed. Pinned by
  the existing test for a user file in `local/`, plus step 2's test using one.
- A dry run writes nothing. Pinned by the existing dry-run checks, plus step 1's dry-run
  bullet.
- An OSError on one file is recorded in `failed` and the rest of the refresh runs. Pinned by the existing held-file
  tests, plus step 1's Failures bullet.

## Decisions needed

none. The four requirements Decisions were answered as recommended (Mark, 2026-12-19; `checkpoints.md`).

## Steps

1. **A new toolset gets the four files** — done when the `test_global_toolset.py` checks pass:
   - Expected: `seed_toolset` on a toolset with no `local/` files creates `colours.md`, `review-page.html`,
     `ingest-review.md` and `overnight-review.md`, each byte-identical to its gold copy (line endings aside).
     `toolset_status` then says `current`. Before the seed, a toolset without the four files is `stale`, and
     `--phase docs --check` lists them and exits 1.
   - Failures: the copy of one file raises OSError → that file is in `failed`, the other three are written, and the
     refresh ends with its summary (no traceback). A dry run → `seed` lists all four, and nothing is written.
   - Existing tests that count `failed` file operations now see the four seeded files too, and are updated to expect
     them: `test_global_toolset.py:243-248`, `:443-459`, `:562-570` (they check the old behaviour, and an earlier change
     froze them in `.do-code-change/test-freeze.json`: agreed with Mark at Plan confirmation before they are edited).
   - uses: `_guarded`, `toolset_location` (`_install_tooling.py`); new function `toolset_seeded_files`, searched for:
     "seeded", "seed_if_missing", "never replaced": found none.
   - Trivial stakes: no
2. **A file you edited is kept** — done when the tests pass:
   - Expected: edit `colours.md` after seeding, refresh → the file is untouched, listed in `kept`, `seed` is empty,
     status `current`; `print_summary` and `format_tooling_status` (state `current`) each print
     `edited, kept: colours.md`. A user file `my-notes.md` in `local/` is untouched and in no list.
   - Failures: `shipped-versions.json` missing, not valid JSON, or the wrong shape, in a package that ships seeded
     gold → `toolset_status` names it in `problems` (and
     `--check` prints it); a real refresh writes no seeded file that differs from the gold (all `kept`), puts the list
     in `failed`, exits 1, and still creates missing files. An edited copy that
     the gold has since caught up with (the file equals the new gold) → in no list, and nothing is written.
   - Trivial stakes: no
3. **A newer gold copy: untouched files follow it** — done when the tests pass:
   - Expected: in the temporary package, change the gold `review-page.html` and append its fingerprint → on refresh
     a local copy equal to the old version is replaced by the new gold; an edited copy is left as it is and listed in
     `kept`; status `current` after the refresh.
   - Trivial stakes: no
4. **`--overwrite-local <name>` takes the gold over an edited copy** — done when the `new-wiki.py` subprocess tests
   pass:
   - Expected: the user's copy is saved as `<name>.bak`, the gold is written, and exit 0. No other file in the
     toolset changes (the test snapshots the toolset before and after).
   - Failures: a name not in the seeded list (`README.md`, `../x`, an empty value) → exit 2 naming the four valid
     names, and nothing is written or renamed. `<name>.bak` already exists → exit 2 naming it (move it aside first),
     and nothing is written or renamed, so an earlier saved copy is never lost. With `--dry-run` → it prints what it
     would do, and nothing is renamed or written. With `--check`, or without `--phase docs` → exit 2, nothing written.
   - Trivial stakes: no
5. **The four gold files and their fingerprints** — done when the gold-file test passes:
   - Expected: `review-page.html` is the v1 template with every colour replaced by a named placeholder (`%C:bg%` and
     so on). No hex, `rgb(`, `hsl(` or named colour is left (`transparent` and `currentColor` allowed). Every
     `%C:[a-z0-9-]+%` placeholder names a role in `colours.md`, and every role is used. Run on v1 as it is, the test
     fails.
     `colours.md` has each role with its light and dark value from v1, or one value marked "both themes" where v1 uses
     one. `ingest-review.md` and `overnight-review.md` each open with `layout: review-page.html`, a one-line build
     rule (copy the named layout, fill its `%…%` blanks from this file and its colours from `colours.md`), then that
     page's fills from the v1 samples (title, columns, answer options, extra sections). The test checks each page's
     `layout:` names a file that ships. The three `.md` files' frontmatter passes
     `_entry_checks.check_frontmatter_loadable` (the toolset's `local/` is outside lint and search).
   - Expected: `shipped-versions.json` lists exactly the four seeded names, and each gold file's current fingerprint
     is in its list. Change a gold file without appending → the test fails and its message prints the fingerprint to add.
     `_text_fingerprint` gives the same value for one file written with CRLF and with LF.
   - Trivial stakes: no (the placeholder and fingerprint checks are logic a test pins)
6. **Docs say what the install now puts in `local/`** — done when each named line is revised. These are the local
   README; `_FRAMEWORK_MANAGED.md:36`; `global-toolset-README.md:24,40`; `user-guide.md:144,166,205`, with "Building a
   review page" pointing to the two page templates; `install.md:63`; `INSTALL-INVENTORY.md:76,189,210`; `--overwrite-local`
   in `commands.md`; a CHANGELOG entry; and the notebook's decision page
   `global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md` (it says every shipped file is replaced), revised
   once the change is in. The user guide names our own loop: a tweak shows `edited, kept` until it is copied into the
   repo's gold with its fingerprint appended, and the refresh ships it; for other users an edit is theirs, named and
   never copied over. Each states the rule once and points to the code, never copying it.
   - Trivial stakes: yes — wording only; no behaviour changes
