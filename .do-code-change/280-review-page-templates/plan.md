# Plan — #280: seed the review-page template and colours page once into the toolset's local/

Written against the recommended answers to requirements Decisions 1-4, all confirmed by Mark on 2026-12-19. Corrected
in place for the 11 plan errors in `plan-review.md`. Not yet confirmed as a plan.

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
2026-12-19: "built for 2, but we only have 1 for now"). A second,
separate list of "seeded" toolset files sits beside `toolset_files()`. These are created when missing and updated only
while the user has not touched them. The install records each seeded file's hash when it writes it. A later refresh
compares against that record: untouched files follow our gold copy; edited files are kept and named as a notice, with
status still `current`. `new-wiki.py --phase docs --overwrite-local <file>` takes the gold over an edited copy, saving
the user's copy as `<file>.bak` first.

## Implementation Decisions

- The seeded files are their own list, never added to `toolset_files()`. `toolset_status()` and `seed_toolset()` read
  that list through one new function, so `replace` and `stale` keep their meaning for every other file:
  ```python
  def toolset_seeded_files(pkg: Path) -> dict:  # {path in toolset: gold source}; created when missing, updated only while untouched
  ```
- The hash record is `wiki-toolset-seeded.json` beside the config that `toolset_location(config_path)` read (so
  `~/.claude/` on a real machine): `{"<absolute path of the file>": "<sha256 of what we wrote>"}`, keyed by the absolute
  path, so two toolsets never share an entry. `toolset_status(pkg, root, record=None)` takes the record's path, the
  default being the one beside the global config. Every test passes a temporary one, `test_refresh_prunes.py` and
  `test_not_checked.py` included, so no test reads the real record. The record sits outside the notebook, so nothing of ours
  lands in the user's `local/` folder or their git. This moves requirements Decision 1's "a `seeded` list in the install
  manifest": the manifest lists only `~/.claude` files and is written only by the full install, while `--phase docs`
  also seeds. The record is written with `_atomic_io.atomic_write_text` inside `_guarded`, so a failed write lands in
  `failed` like any file.
- Hashes reuse `_install_tooling._sha256`, applied after normalising CRLF to LF, as `toolset_status` already compares
  (git converts line endings on checkout).
- **A seeded file that equals the gold copy** is in step, whatever the record says: its hash is recorded and nothing is
  written. This covers a lost record, and our own loop (Mark, 2026-12-19): we tweak our local copy, the tweak is copied
  into the gold, and on the next refresh our copy matches it and is untouched again, so later gold changes reach it.
- **A seeded file that is present with no hash in the record** and differs from the gold is protected: left as it
  is and never overwritten. This is the one catch-all, so a cloned notebook, a lost record, or a record from another machine never costs the user a file.
- `toolset_status()` gains two lists. `seed`: missing, or untouched (equals its recorded hash) while the gold differs;
  written on refresh. `kept`: edited (differs from its recorded hash) AND the gold differs from that recorded hash, so
  the gold moved on since we wrote it; a notice. An edited file whose gold has not moved is in neither list. A present
  file with no record that differs from the gold is in neither list: it is quietly protected (the red-team's one
  choice; recommendation A, pending Mark). A non-empty `seed` makes the state `stale`, like `add`; `kept` never does.
  The seeded list is filtered with `is_file()`, as `toolset_status:186` filters, and `global_tooling_status`'s
  `not_checked` counts the seeded gold beside `toolset_files()` (`:1224`).
- Where the lists print: `new-wiki.py --phase docs` (with and without `--check`) prints both beside `add`, `replace` and
  `remove`. `print_summary` (`_install_tooling.py:1393`) prints `seed` and `kept`. `global_tooling_status` passes `kept`
  through, and `format_tooling_status` prints each as `newer template available: <file>; yours kept` whatever the state:
  its toolset block today prints only when the state is not `current` (`:1278`).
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

- Seam: `toolset_status(pkg, root, record=<temp>)` and `seed_toolset(pkg)` on a temporary toolset, with
  `$WIKI_GLOBAL_CONFIG` pointing at a temporary config (and so a temporary record), as
  `tests/scripts/test_global_toolset.py` already does.
- Seam: `format_tooling_status` and `print_summary` on a status dict holding `kept`, their output captured.
- Seam: `new-wiki.py --phase docs --overwrite-local <name>` run as a subprocess against a temporary toolset (as the
  existing `--phase docs` tests do).
- Seam: the gold files themselves, read by a test: no hex colour in the template, every colour placeholder is a role
  in `colours.md`.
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
- A dry run writes nothing, including the hash record. Pinned by the existing dry-run checks, plus step 1's dry-run
  bullet.
- An OSError on one file is recorded in `failed` and the rest of the refresh runs. Pinned by the existing held-file
  tests, plus step 1's Failures bullet.

## Decisions needed

none. The four requirements Decisions were answered as recommended (Mark, 2026-12-19; `checkpoints.md`).

## Steps

1. **A new toolset gets the four files** — done when the `test_global_toolset.py` checks pass:
   - Expected: `seed_toolset` on a toolset with no `local/` files creates `colours.md`, `review-page.html`,
     `ingest-review.md` and `overnight-review.md`, each byte-identical to its gold copy (line endings aside), and
     records all four hashes.
     `toolset_status` then says `current`. Before the seed, a toolset without the four files is `stale`, and
     `--phase docs --check` lists them and exits 1.
   - Failures: the copy of one file raises OSError → that file is in `failed`, the other three are written, and no hash
     is recorded for the failed one. The record write raises OSError → it is in `failed`, and the refresh still ends
     with its summary (no traceback). A dry run → `seed` lists all four, and no file and no record are written.
   - uses: `_guarded`, `toolset_location` (`_install_tooling.py`); new function `toolset_seeded_files`, searched for:
     "seeded", "seed_if_missing", "never replaced": found none.
   - Trivial stakes: no
2. **A file you edited is kept** — done when the tests pass:
   - Expected: edit `colours.md` after seeding, refresh with the gold unchanged → the file is untouched, `kept` and
     `seed` are empty (nothing newer to offer), status `current`. A user file `my-notes.md` in `local/` is untouched too.
   - Failures: a seeded file present with no hash in the record → if it equals the gold, its hash is recorded and
     it is untouched; otherwise it is protected: untouched, never overwritten, and in neither `seed` nor `kept`.
     An edited copy that the gold
     has since caught up with (the file equals the new gold) → its hash is recorded, nothing is written, and the next
     gold change replaces it as an untouched file.
   - Trivial stakes: no
3. **A newer gold copy: untouched files follow it, edited ones are named** — done when the tests pass:
   - Expected: change the gold `review-page.html` → on refresh an untouched local copy is replaced, and its new hash
     is recorded. An edited copy is left as it is, listed in `kept`, and status stays `current`. `print_summary` and
     `format_tooling_status` (state `current`) each print `newer template available: review-page.html; yours kept`.
   - Trivial stakes: no
4. **`--overwrite-local <name>` takes the gold over an edited copy** — done when the `new-wiki.py` subprocess tests
   pass:
   - Expected: the user's copy is saved as `<name>.bak`, the gold is written, the hash is recorded, and exit 0. No
     other file in the toolset changes (the test snapshots the toolset before and after).
   - Failures: a name not in the seeded list (`README.md`, `../x`, an empty value) → exit 2 naming the four valid
     names, and nothing is written or renamed. `<name>.bak` already exists → exit 2 naming it (move it aside first),
     and nothing is written or renamed, so an earlier saved copy is never lost. With `--dry-run` → it prints what it
     would do, and nothing is renamed or written. With `--check`, or without `--phase docs` → exit 2, nothing written.
   - Trivial stakes: no
5. **The four gold files** — done when the gold-file test passes:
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
   - Trivial stakes: no (the placeholder check is logic a test pins)
6. **Docs say what the install now puts in `local/`** — done when each named line is revised. These are the local
   README; `_FRAMEWORK_MANAGED.md:36`; `global-toolset-README.md:24,40`; `user-guide.md:144,166,205`, with "Building a
   review page" pointing to the two page templates; `install.md:63`; `INSTALL-INVENTORY.md:76,189,210`; `--overwrite-local`
   in `commands.md`; a CHANGELOG entry; and the notebook's decision page
   `global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md` (it says every shipped file is replaced), revised
   once the change is in. The user guide names our own loop (Mark, 2026-12-19: "We will always roll
   the changes back into the main process"): a tweak goes into the repo's gold, and the refresh ships it; for other
   users an edit is theirs, warned about and never copied over. Each states the rule once and points to the code, never copying it.
   - Trivial stakes: yes — wording only; no behaviour changes
