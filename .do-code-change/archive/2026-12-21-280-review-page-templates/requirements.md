# Requirements — #280: the review-page template and colours page, seeded once into the toolset's local/

Confirmed by Mark on Discord, 2026-12-19: each Decision below was answered as recommended (A), and the answers are recorded in `checkpoints.md`.

## Facts

- user confirmed (Mark 2026-12-16, decision `project/decisions/html-review-pages-and-user-owned-colours-and-templates-2026-12-16.md`): the wiki stays Markdown; the ingest review and the overnight questions page are HTML artifact pages in one layout (v1: project name first, an answerable table, click-through details, "Back to the table" in a sticky bar with "N of M answered").
- user confirmed (same decision): the colours are dadlabs.io's navy with the cyan, in one Markdown page listing each colour by role with light and dark values; "it is the only place the values exist. Shipped toolset docs only point to it."
- user confirmed (same decision, and Mark 2026-12-19 on Discord): the colours page and the page template live in the global toolset's `wiki/best-practices/local/`; the gold copies ship in the repo's `seed/best-practices-local/`; the install copies each one in when it is missing.
- user confirmed (Mark 2026-12-19): a user may tweak these files, so an edited copy is never overwritten without a yes; the default is NO.
- user confirmed (Mark 2026-12-19): this change is prepared, not rolled out: built and committed on `features/280-review-page-templates`, not merged, not installed.
- user confirmed, reversing part of an earlier rule: earlier change 243-framework-docs-master, Decision 7, said "Every other file in `local/` is the user's: never added, changed or removed" by install or update. Mark's 2026-12-16 decision ("a new seed-if-missing rule: these files are created in the toolset's `local/` folder when missing and never replaced") and his 2026-12-19 message narrow it: the install now adds the files this change names. Every other user file in `local/` stays untouched.
- earlier change 243-framework-docs-master, Decision 7: the README in the toolset's `local/` is ours, replaced when it differs and counted toward stale. Unchanged here.
- found in the v1 template (`_inbox/sessions/2aff09c4-…/template.html`, Mark-approved 2026-12-16): one shared HTML layout with `%PROJECT%`, `%TITLE%`, `%H1%`, `%INTRO%`, `%HOW%`, `%TABLEHEAD%`, `%COLT%`, `%EXTRA%`, `%DATA%` placeholders. Its CSS holds the colour values as hex, light and dark (`light-dark(#ffffff,#0f1221)` and so on). The two samples (`ingest.html`, `overnight.html`) are that template filled with sample rows.
- follows from the decision's "the only place the values exist": the shipped template carries no hex colours; each colour in its CSS is a named placeholder whose value the page builder copies from the colours page. (Artifact pages cannot load our own CSS, so the values are copied in when a page is built: handoff 2026-12-16.)
- follows from the same rule: the colours page's light and dark values are the ones the v1 template already uses (Mark approved that page in both themes); no new colour is invented.
- found in `scripts/_install_tooling.py:153` `toolset_files()`: every file the pack keeps in the toolset, `local/README.md` included. `toolset_status()` (182) marks a file `replace` whenever its content differs from the package, and any `replace` makes the toolset `stale`. `seed_toolset()` (234) writes every `add` and `replace`. So a file added to `toolset_files()` as it stands would be overwritten on every refresh and would make status `stale` forever once the user edits it.
- found in callers: `toolset_status` is read by `new-wiki.py:796` (`--phase docs --check`), `global_tooling_status` (`_install_tooling.py:1216`, behind `--mode status`), and the tests `tests/scripts/test_global_toolset.py`, `test_refresh_prunes.py`, `test_not_checked.py`; `seed_toolset` by the global install (`_install_tooling.py:795`) and `new-wiki.py:808` (`--phase docs`); `toolset_files` by `tests/skills/run_skill_test.py:150` (the skill-test sandbox lays out the toolset from it).
- found in `_install_tooling.py:845-884`: the install manifest (`~/.claude/wiki-scripts/install-manifest.json`) records a sha256 for the scripts, skills and agents it wrote. It does not list the toolset's files ("left on uninstall: the global toolset notebook"). (Correction to what I told Mark on Discord 2026-12-19: the manifest does not already hold the toolset's hashes.)
- found in `seed_toolset`: a file operation that raises OSError is recorded in `failed` and the rest of the refresh runs (task 243). Kept: an unchanged case.
- unchanged cases: a dry run writes nothing; another pack's `how-to/` folder is never touched; the user's other files in `local/` are never added, changed or removed; `local/README.md` is still replaced when it differs; `--mode status` still says `current` for a toolset with nothing to add, replace or remove.
- found in the docs that describe `local/` (each now says the install never touches a user file there, or that the folder is only for changes to the framework docs): `seed/best-practices-local/README.md`, `seed/how-to/_FRAMEWORK_MANAGED.md:36`, `seed/global-toolset-README.md:24,40`, `wiki-seed/user-guide.md:144,166,205`, `wiki-seed/install.md:63`, `INSTALL-INVENTORY.md:76,189,210`. Each needs a line for the new files. CLAUDE.md's rule: a change to a shipped file updates its usage page, INSTALL-INVENTORY and CHANGELOG.
- wiki: no earlier change record or troubleshooting entry on seed-if-missing; `global-toolset-one-notebook-for-every-tooling-doc-2026-10-05.md` is the toolset's decision page and says every shipped file is replaced.

## Exclusions

- #290's work: `/wiki-cycle` building its ingest review from the template, and storing and reading back the answers (the artifact `db` capability). The template's answer controls stay as v1 has them (nothing saved).
- No skill change. The overnight page is built by hand from the template until a skill does it.
- No per-project colours (decision: "left until a project asks for them"), and no copy of these files in a project wiki's own `local/` folder (new-wiki Phase B is unchanged).
- No change to the v1 layout or wording (Mark: "keep them as they are for now"); the one-line overview per ingest row stays a later tweak.
- No change to the framework docs, the six framework-contract docs, or how their local files are read.
- Not merged, not installed (`-RefreshOnly` is not run).

## Decisions

Most important first; 1 and 2 change what gets built the most.

1. **How the install knows a seeded file was edited.** **Answered B, Mark's own design (2026-12-19 20:45Z, after the red-team; replaces the earlier A):** the repo ships a list of the fingerprint (sha256, line endings normalised) of every version of each seeded file we have ever shipped. On refresh: missing → create; equals the gold → nothing; matches an older shipped version → untouched, replaced by the gold; matches none → edited, kept and never overwritten. No record on the machine. Every gold change appends its fingerprint, pinned by a test. Earlier recommendation (A, superseded): when the install writes one of these files it records the file's sha256 in a small record (`~/.claude/wiki-toolset-seeded.json`, beside the machine config; not the install manifest, which only the full install writes, while `--phase docs` seeds too). On a later refresh: file missing → create it; file matches the recorded hash (untouched) and our gold copy changed → update it quietly; file differs from the recorded hash (edited) → leave it. Alternative: no record at all, so a file is created once and never updated again; a newer gold copy is only reported. Its risk: every user keeps the first version forever unless they ask, and the "newer version" line shows on every refresh once they edit.
2. **An edited file when our gold copy is newer.** **Wording changed by Decision 1's B:** the install cannot tell which version an edited file started from, so the notice is `edited, kept: <file>` on every refresh while the file differs from every shipped version, whether or not our gold has moved. Everything else as answered (A). Recommendation as first answered: keep the user's file (default NO), name it in the install summary and in `--mode status` as a notice (`newer template available: <file>; yours kept`), with status still `current`. Taking the new one is an explicit `--overwrite-local <file>` on the refresh, which first saves the user's copy as `<file>.bak`. Alternative: no flag; the user copies the gold from the repo by hand.
3. **Who asks the question.** Recommendation: the installer never stops to ask. It reports, and a Claude session that ran it asks the user one file at a time, default No. Alternative: `install-wiki.ps1` asks with a Yes/No prompt (default No) when run by hand in a terminal; its risk: a second code path, and the CLAUDE.md note that the PowerShell prompt fallback "bypasses your role as the conversational layer".
4. **Which files ship.** Answered (A, refined by Mark 2026-12-19 20:04Z: "the second template just includes it for now so it's built for 2, but we only have 1 for now"): four files, `colours.md`, `review-page.html`, and one template per page (`ingest-review.md`, `overnight-review.md`), each naming `layout: review-page.html`. The original recommendation, three:
   - `colours.md`: the colours by role, light and dark;
   - `review-page.html`: the one shared layout, with named colour placeholders;
   - `review-pages.md`: what each page fills in (the ingest review and the overnight page: title, columns, answer options, the extra sections) and how to build a page (copy the template, fill the colours and the text).

   Alternative: two complete HTML templates, one per page. Its risk: two near-copies of the same CSS and script that must change together.

## Settled by a stated rule (shown, not asked)

- The template holds no hex colours; the page builder copies them in from `colours.md` (the decision's "only place the values exist").
- `colours.md` takes its light and dark values from the v1 template you approved.
- Gold copies in `seed/best-practices-local/`; the install creates each one when it is missing (Mark, 2026-12-19).
- The local README is still replaced; your other files in `local/` are still never touched (#243 Decision 7, narrowed only for the files above).
