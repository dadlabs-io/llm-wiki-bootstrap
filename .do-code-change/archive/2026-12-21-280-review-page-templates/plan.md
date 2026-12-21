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
status still `current`. The refresh never touches the edited file itself; it prints three choices per file and asks
nothing (step 7; Decision 3 kept, Mark 2026-12-20): overwrite it with the gold (`new-wiki.py --phase docs --overwrite-local <file>`, the user's copy saved as
`<file>.bak` first), copy the gold beside it as `<stem>.shipped<ext>` (`--save-shipped <file>`), or ignore it.

## Implementation Decisions

- The seeded files are their own list, never added to `toolset_files()`. `toolset_status()` and `seed_toolset()` read
  that list through one new function, so `replace` and `stale` keep their meaning for every other file:
  ```python
  def toolset_seeded_files(pkg: Path) -> dict:  # {path in toolset: gold source}; created when missing, updated only while untouched
  ```
  It returns only gold files that exist (`is_file()`, as `toolset_status:186` filters), so an empty package still
  reads `not-checked`; `global_tooling_status`'s `not_checked` counts the seeded gold beside `toolset_files()` (`:1224`).
  _2026-12-21 (fix round 7): `toolset_status` still reads `not-checked` when no toolset doc ships, so a package holding
  only the seeded gold now makes `global_tooling_status` read `not-checked` as well (its `state`, `complete`, `current`,
  and `--mode status` exit 3), though `not_checked` does not list "toolset docs" for it._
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
  shipped fingerprint → `replace` (replaced by the gold; printed "replaced", counted "changed"); matches none →
  `kept`. A non-empty `seed` or `replace` makes the state `stale`, like `add`; `kept` never does.
  _2026-12-21: this changed in fix round 6: an older shipped copy used to go to `seed` (the line above said so) and now
  goes to `replace`, so "seeded" means only a file that was missing. The round-6 fix brief._ Our own loop (Mark, 2026-12-19: "We will always roll the changes back into the
  main process"): a tweak to our copy shows `edited, kept` until it is copied into the gold and its fingerprint
  appended; then our copy equals the gold and is in step again.
- Where the lists print: `new-wiki.py --phase docs` (with and without `--check`) prints `seed`, `kept` and `problems`
  beside `add`, `replace` and `remove` (the `--check` loop at `new-wiki.py:797` and the closing count at `:816-818`). `print_summary` (`_install_tooling.py:1393`) prints `seed` and `kept`. `global_tooling_status`
  passes `kept` through, and `format_tooling_status` reads it with `.get` (older summary dicts lack it) and prints each as `edited, kept: <file>` whatever the state: its
  toolset block today prints only when the state is not `current` (`:1278`).
- `--overwrite-local <name>` takes a file name from the seeded list (`colours.md`), never a path. It is valid only with
  `--phase docs`, refused with `--check`, and acts on the named file alone: it returns before `seed_toolset`, so no
  other toolset file changes (memory "refresh installs all of HEAD"). With `--dry-run` it says what it would do and
  renames or writes nothing. How it writes is step 7's: through a temp file and one `os.replace`.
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
- Seam (step 7): the choice-text function in `_install_tooling.py`, called with a `kept` list (and `problems`) and its
  returned lines compared; `print_summary` and `phase_docs` output captured with a `kept` file; the two write helpers
  with the atomic write path patched to fail (`os.replace`, or the temp-file `open`, or `atomic_write_bytes` as
  `_install_tooling` imports it), never `shutil.copyfile` or `Path.mkdir`; `--save-shipped` / `--overwrite-local` as
  subprocesses, as in step 4. No input function and no `isatty` exist to stub. Tests go in
  `tests/scripts/test_seeded_local_files.py`.
- manual: step 6 — each doc line read against steps 1-5's behaviour; listed in the run notes.
- manual: step 7's doc lines (the docs half only; its code half is tested) — each line read against step 7's tests, listed in the run notes.

## Out of Scope

- #290 (the ingest page built by `/wiki-cycle`, answers saved with the artifact `db` capability and read back).
- Any interactive prompt in the install (Decision 3, kept 2026-12-20).
- Per-wiki copies in a project's own `local/`; per-project colours.
- Installing: no `-RefreshOnly`, no merge.

## Scope

- scripts/_install_tooling.py
- scripts/new-wiki.py
- scripts/wiki-upgrade.py
- scripts/_wiki_config.py (one comment only: the `TOOLSET_LOCAL_DIR` comment; added 2026-12-21 for the open
  small items Mark asked to fix)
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
- A refresh never writes an edited seeded file without an explicit choice (`--overwrite-local` or `--save-shipped`). Pinned by
  the existing kept-untouched tests (steps 2-3) plus step 7's test that prints the choices and compares the toolset's
  bytes before and after.
- The install never asks a question and never reads stdin; it prints the choices (Decision 3). `--check` and `--dry-run`
  write nothing. Pinned by the existing `--check` / dry-run tests plus step 7's tests that the printing writes nothing.
- Exit codes: 0 done, 1 an I/O failure (a named file), 2 a refused request (unknown name, existing `.bak` or
  `.shipped`, bad flag combination) with nothing written. Pinned by step 4's tests and step 7's. Printing the choices adds no failure and changes no exit code.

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
   - (How the gold is written, and its failure paths, are rewritten by step 7; this step's other bullets stand.)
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
7. **An edited file gets three choices, printed** (Mark, 2026-12-20; Decision 3 kept: the installer never asks;
   replaces the `--overwrite-local` write of step 4 and closes the round-3 findings standards-18, standards-19, spec-15,
   spec-16) — done when the new tests in `tests/scripts/test_seeded_local_files.py` pass and the rewritten frozen tests
   (below) pass:
   - Expected (the choices): for each edited seeded file (`kept` non-empty, `problems` empty) the refresh leaves it
     untouched, keeps printing `edited, kept: <file>`, and prints under it the three choices, each with its command:
     overwrite it with the shipped copy (yours saved as `<file>.bak`): `new-wiki.py --phase docs --overwrite-local
     <file>`; copy the shipped one beside it as `<stem>.shipped<ext>` (`colours.shipped.md`,
     `review-page.shipped.html`): `new-wiki.py --phase docs --save-shipped <file>`; or do nothing. The text is built
     once, by one function in `_install_tooling.py` (`edited_file_choices(kept, problems)`, returning the lines).
     Nothing reads stdin, there is no `input()` and no `isatty`, and the printing writes nothing, so it adds no failure
     and does not change the exit code (the existing `failed` and `problems` rules decide it). With a non-empty
     `problems` (a broken list, where `kept` is only a guess) the choices are not printed. The docs say that a Claude
     session that ran the install asks the user one file at a time (default: do nothing) and runs the chosen
     command; no code does it.
   - Expected (where it prints): in `print_summary` (`_install_tooling.py:1433`), beside the `edited, kept` lines it
     already prints (:1467), and in `phase_docs` (`new-wiki.py`, after its `edited, kept` line at about :797, with and
     without `--check`; `phase_docs` does not call `print_summary`). That covers every caller that shows edited files
     after a refresh: `--phase docs`; `phase_tooling` (`new-wiki.py:510`); Phase B's install-if-missing
     (`new-wiki.py:982`); `scripts/wiki-upgrade.py:68`. Chosen over printing from each caller because the three
     `print_summary` callers then cannot drift and a new caller gets it for free; `phase_docs` calls the same function
     for its own list. `print_summary` reads `problems` from the toolset dict with `.get` and passes it on (add it to
     the dict `global_tooling_status` / the install summary builds if it is absent). `--mode status` is unchanged (it
     keeps printing `edited, kept` only, via `format_tooling_status`).
   - Expected (the flag): `new-wiki.py --phase docs --save-shipped <file>` writes the gold beside the user's file as
     `<stem>.shipped<ext>`; exit 0, the user's file and every other file unchanged. Valid under the same rules as
     `--overwrite-local` (a seeded name, never a path; `--phase docs` only; not with `--check`; `--dry-run` says what it
     would do and writes nothing). Why this name: it says what it saves (the shipped copy), and it matches the
     `.shipped` suffix it creates and `shipped-versions.json`; `--copy-gold` would be the only word in the tool that
     says "gold", which is our own name for the repo copy.
   - Expected (the write): `--overwrite-local` and `--save-shipped` call two shared functions in
     `_install_tooling.py`, `overwrite_seeded_file(...)` and `save_shipped_copy(...)` (the old copy-then-put-back code in
     `_overwrite_local` is deleted, not kept beside them). Each writes the gold through the existing
     `_atomic_io.atomic_write_bytes` (a temp file in the same folder, then one `os.replace`), so the destination is never
     truncated and a failed write leaves it as it was. `overwrite_seeded_file` order: write the user's copy to
     `<file>.bak` the same way, then the gold over `<file>`; a failure after the `.bak` exists removes the `.bak` again
     (it only duplicates the untouched file).
   - Failures (all exit 1 from the flags; the user's file is byte-equal to before in every case, which each test
     compares):
     - the temp write of the gold fails → the file and any `.bak` are as they were; message names the file and the
       OSError; no "nothing was written" claim unless the folder was checked for a leftover temp.
     - the `os.replace` fails → same as above; the `.bak` made for this run is removed.
     - a leftover temp file (the helper's own cleanup failed) or a leftover `.bak` that could not be removed → the
       message names its path; checked by globbing `<file>.tmp.*` after any failure. (`atomic_write_bytes` swallows its
       own cleanup error, so the check is made by the caller.)
     - `<file>.bak` exists before `--overwrite-local` → exit 2, nothing written or renamed; the earlier `.bak` is never
       replaced.
     - `<stem>.shipped<ext>` exists before `--save-shipped` → exit 2 naming it ("move it aside first"); it is never
       overwritten, because it may hold the user's merge of an earlier shipped copy.
     - no local copy of the file → `--save-shipped` refuses (exit 2: nothing is edited, a plain refresh creates it);
       `--overwrite-local` keeps its step-4 behaviour of writing the gold with no `.bak`.
     - both `--overwrite-local` and `--save-shipped` given → exit 2, nothing written.
   - Invariants: a refresh never writes an edited file without an explicit choice; the install reads no stdin;
     `--check` and `--dry-run` write nothing; exit codes 0/1/2 as in `## Invariants`; no choices are printed for a
     non-empty `problems`.
   - Frozen tests it touches (`.do-code-change/280-review-page-templates/test-freeze.json`, the 11 entries with
     `frozen_at_step` `fix-3`, listed from the file; nothing in the shared `.do-code-change/test-freeze.json`, and none
     of the three `test_global_toolset.py` ones). All pin the copy-then-put-back code, which is deleted, and patch
     `shutil.copyfile` / `Path.mkdir`, which `atomic_write_bytes` never calls. Re-pointed = same behaviour claim, seam
     moved to the atomic write path, assertions kept or strengthened; replaced = the cause no longer exists, so a new
     test pins the new failure instead:
     1. `test_a_failed_bak_copy_exits_1`: re-pointed (the `.bak` temp write fails).
     2. `test_a_failed_bak_copy_message_names_the_file_with_the_os_error`: re-pointed.
     3. `test_a_failed_bak_copy_leaves_no_bak_with_the_users_file_intact`: re-pointed.
     4. `test_a_failed_gold_write_exits_1`: re-pointed (the gold's temp write fails).
     5. `test_a_failed_gold_write_message_names_the_file_with_the_os_error`: re-pointed.
     6. `test_a_failed_gold_write_leaves_the_users_file_untouched_with_no_bak`: re-pointed; the "puts back" becomes "the
        user's file is untouched and the `.bak` made for this run is removed".
     7. `test_a_failed_put_back_exits_1`: replaced by the `os.replace`-fails exit-1 test (there is no put-back).
     8. `test_a_failed_put_back_message_names_the_file_with_the_bak_path`: replaced by the `os.replace`-fails message
        test (names the file and the OSError).
     9. `test_a_failed_temp_write_with_no_local_folder_exits_1_leaving_no_colours_or_temp_file`: re-pointed (the temp write cannot create its file in the local folder).
     10. `test_a_failed_temp_write_with_no_local_folder_names_the_file_with_the_os_error`: re-pointed.
     11. `test_a_failed_put_back_keeps_the_bak_with_the_users_bytes`: replaced by the leftover-`.bak`-cannot-be-removed
         test (the `.bak` named, holding the user's bytes).
     The other `test_overwrite_local_*` tests, and the tests pinning `edited, kept: <file>` output, are expected to stay
     green unchanged. Each unfreeze is put to Mark in one plain line before it is edited, as in earlier rounds.
   - Docs (all already in `## Scope`; each states the rule once and points to the printed message, never copying it):
     `wiki-seed/install.md` (the `--overwrite-local` paragraph, replacing the put-back sentence; add `--save-shipped`
     and the printed choices, and that a Claude session relays them one file at a time), `wiki-seed/commands.md` (the
     `--overwrite-local` line; add `--save-shipped`), `wiki-seed/user-guide.md` (the "Building a review page" sentence
     on edited files), `INSTALL-INVENTORY.md` (the toolset-docs bullet), `CHANGELOG.md` (the #280 entry), and the
     `--overwrite-local` help text in `new-wiki.py` plus a `--save-shipped` one. Read against the tests; listed as
     `manual` in Testing Decisions.
   - uses: `_atomic_io.atomic_write_bytes` (`scripts/_atomic_io.py`), `toolset_seeded_files`, `toolset_status`,
     `toolset_location`, `print_summary` (`_install_tooling.py`). New functions `overwrite_seeded_file`,
     `save_shipped_copy`, `edited_file_choices`, searched for: "atomic", "os.replace", ".bak": found only
     `atomic_write_bytes` (reused) and the old code in `_overwrite_local`, which this step migrates onto the new
     functions in the same change (its tests stay as its checks).
   - Trivial stakes: no (a write path and refusals)

_2026-12-20: amended after the retry-ceiling answer (checkpoints.md, "Retry-ceiling exhaustion"): added step 7 (three-choice offer, `--save-shipped`, temp-file write), and rewrote in place the Solution sentence, the `--overwrite-local` decision, Testing Decisions, Invariants and a pointer in step 4 to match. Why: round 3 reached the retry ceiling on `_overwrite_local` and Mark chose the redesign over more patches._

_2026-12-20 (later): step 7 revised after the red-team (`plan-red-team-3.md`) and Mark's choice to keep Decision 3: the interactive prompt (`input()`, `isatty`, answer handling, prompt-time refusals, offer-time failure counting) is removed and replaced by printed choices with commands, built once in `_install_tooling.py` and printed from `print_summary` and `phase_docs`; all 11 fix-3 frozen tests are named with re-point or replace; `scripts/wiki-upgrade.py` added to Scope; the Testing Decisions seam, Invariants, Solution and Out of Scope lines edited to match._
