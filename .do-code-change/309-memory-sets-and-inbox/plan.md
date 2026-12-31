# Plan: 309-memory-sets-and-inbox

Classification: vertical slices. Each slice gives a session something it can use by itself.

## Problem Statement
Nothing says which memory goes where, so one notes folder mixes preferences, lessons and facts, every session loads too much, and sub-agents get none of it reliably (27 of 48 developer runs in this project opened the reading list their definition tells them to read).

## Solution
Three slices: a script that puts a role's set into a sub-agent before it starts (developer first); a one-screen map plus Mark's preference set, each loaded by one import line; and a wrap-up step that empties the notes inbox, asking first, with a setting to turn the asking down.

## Implementation Decisions
- Two keys in the project's wiki config name the files: `"preference_set": "working-style.md"` and `"role_sets": {"developer": "coding-set.md"}`. The hook reads only `role_sets`; wrap-up reads both to find a note's home. A value is a file name in the toolset's `wiki/best-practices/local/`; a value holding a path separator is a problem, never opened.
- The new hook script is `wiki-role-set.py`, registered on `SubagentStart` with no matcher, so a new role needs only a config line. It returns `{"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": <text>}}`.
- The text is one line naming the role and the file, then the file's whole text. The whole string must be 10,000 characters or fewer; it is never cut.
- One catch-all: once a project config is found, anything that stops a listed set loading gives `PROBLEM: the <role> set <file> was not loaded: <why>. Say this first in your report.` in place of the set. When the config itself cannot be read the line is `PROBLEM: role sets not checked: <config path>: <error>`. The script's own imports run inside the same guard, and it always exits 0.
- No project config, no `role_sets`, or no entry for the role: prints nothing.
- `project_config` moves from the session-start script to the shared config helper, and both hooks import it.
- An inbox note is a memory note with three more frontmatter fields: `kind` (`working-style`, `process`, `skill-suggestion`, `missing-or-wrong`, `not-sure`), `applies_to` (`everyone`, a role, a project, or a skill's exact name), `from` (exactly `user said, <date>` or `worked out by <agent>, <date>`). Lesson is the note's text; Why is its existing `**Why:**` line.
- Wrap-up finds the inbox with one Grep for a `kind:` line over the memory folder its own system prompt names, then reads only the matching notes, whole. No memory folder named, or no match: it says nothing.
- Homes: `working-style` for everyone goes to the `preference_set` file; `process` for a role goes to that role's `role_sets` file; `skill-suggestion`, and `process` about one skill, are filed with the suggestion skill's own `add` command under the exact skill name, without asking, and then follow the box's rules (sending still asks); `missing-or-wrong` is fixed when the page is this project's, else put to the user.
- A note with no such home stays in the inbox and is named in the report: no key for it, no skill named, `not-sure`, an unknown kind, or one project only (nothing loads a one-project set yet, while the note's index line is loaded).
- The inbox step runs before Step 5.5, so a filed suggestion is listed in the same report. It does not wait for an answer, like Step 5.5. An unanswered note stays, is asked again next time, and does not make the wrap-up INCOMPLETE. A yes that comes after Step 7 makes its own commit of the set file, and pushes it, when that wrap-up committed or pushed.
- Before adding to a `role_sets` file, wrap-up checks the new length against the hook's 10,000-character limit; over it, the note stays and is named.
- Filing order: search the home for the same lesson; update or add it; read the home back; only then delete the note; then remove its one line from `MEMORY.md` with the Edit tool.
- The skill's "Don't write to MEMORY.md" line becomes: never write it whole; the inbox step removes only the line of a note it has filed. Its Step 7 adds the toolset's set file by exact path, in the toolset's own repository.
- `confirm_memory_notes` is read by the skill as it reads `confirm_before_create`: registry entry, then the project's config, then `true`. No script reads it and `/new-wiki` does not ask about it.
- The map is a usage page, so it ships through the existing page copy. It names no person, bot or id.
- A main session that writes code itself is not a sub-agent, so the hook does not reach it; the map tells it to read the coding set first.
- Mark's set and the coding set are his files in `local/`; the package never lists them.

## Testing Decisions
- Seam: the role-set script run as Claude Code runs it, hook JSON on stdin, decision on stdout (as the agent-guard tests do).
- Seam: the installer's hook registration against a settings file in a temporary folder.
- Seam: the toolset file list built from the package.
- Seam: the wrap-up suite's sandbox, notes placed in the sandbox session's own memory folder, never Mark's.
- manual: step 1 — the probe results in the run notes: the hook input of one real developer spawn, and one sandbox session's delete of its own note
- manual: step 5 — a real developer sub-agent, asked with no tools, states the LAST rule of the coding set; a spawn of a role with no entry does not
- manual: step 7 — with the old rules file already moved out of the rules folder: a fresh session, the same session after /compact, and a developer sub-agent each state one map line and one preference rule; Mark accepts the approval prompt at the PC

## Out of Scope
- Sorting the other existing notes; default sets for other users; sets for roles other than developer; merging the two boxes; the suggestion skills; checklist step 2 in other projects; shortening `active-context.md`; adding the map to new projects' CLAUDE.md; one-project sets.

## Scope
- scripts/wiki-role-set.py
- scripts/wiki-session-start.py
- scripts/_wiki_config.py
- scripts/_install_tooling.py
- skills/wrap-up/**
- wiki-seed/**
- seed/best-practices-local/README.md
- seed/global-toolset-README.md
- tests/hooks/**
- tests/scripts/**
- tests/skills/wrap-up/**
- tests/skills/run_skill_test.py
- INSTALL-INVENTORY.md
- CHANGELOG.md
- CLAUDE.md
- .claude/wiki-config.json
- .do-code-change/**

## Docs
- wiki-seed/memory-map.md — new: the five kinds, where each lives, how to look one up, where the sets are, the inbox note's fields, and what to do with something learned or found wrong
- wiki-seed/llm-wiki.md — lists the map and the role-set hook
- wiki-seed/install.md — the install registers a SubagentStart hook that is silent without `role_sets`
- skills/wrap-up/wiki-seed/wrap-up.md — the inbox step and `confirm_memory_notes`
- seed/best-practices-local/README.md — sets live in the toolset's copy of this folder and are the user's
- seed/global-toolset-README.md — `local/` also holds sets
- wiki-seed/migrating-from-claude-to-cursor.md — its hook list gains the role-set hook
- wiki-seed/user-guide.md — what is the user's own in the toolset's `local/`
- INSTALL-INVENTORY.md — a row for the hook script; the registry row's settings are three
- CHANGELOG.md — the change
- CLAUDE.md — imports the map
- wiki:project/architecture/60-session-memory-and-wrap-up.md — the inbox step, the map and the sets
- wiki:project/architecture/90-safety-guards-and-hooks.md — the new hook
- wiki:project/architecture/10-install-and-setup.md — the hook registration

## Invariants
- The installer never adds, changes or removes a user's own file in `local/` — pinned by the existing local-folder tests, extended in step 4 with a set file.
- A project with no `role_sets` and no note with a `kind` sees no change — pinned by step 3's silent cases and step 9's no-inbox case.
- A skill suggestion is never sent, dropped or moved to another library without the user's word — pinned by the existing suggestions-ask and suggestions-decide cases.
- A note is deleted only after its lesson is read back in its home — pinned by step 9's failed-home case.
- Wrap-up never overwrites `MEMORY.md` whole — pinned by the existing auto-memory trajectory rule, changed in step 8 to whole-file writes and to match both slash forms.
- Session start behaves as today — pinned by the existing session-start tests.

## Decisions needed
none

## Steps
1. (slice A1) Two platform facts are known before anything is built on them — done when the probe results in Testing Decisions are recorded: a throwaway hook shows the `agent_type` and `cwd` of a real developer spawn and that a 9,900-character text arrives with its last line; a sandboxed headless session deletes a note in its own memory folder and says whether it can see this repository's CLAUDE.md. Either one failing stops the run and goes back to Mark. The throwaway hook lives in a sandbox project's settings, never the global ones.
   - Trivial stakes: no
2. (slice A1) One shared `project_config` serves the session-start hook and any other — done when the session-start tests pass with the function defined once, in the shared config helper.
   - uses: project_config, in the session-start script, moved to the shared config helper
   - Trivial stakes: no
3. (slice A1) A role listed in the project's config gets its set's text when its sub-agent starts — done when the role-set hook tests pass:
   - Expected: a listed developer gets the role line and the whole file; a role with no entry, a project with no `role_sets`, and a folder with no project config print nothing, exit 0
   - Failures: the file is missing → the PROBLEM line names it and no set text is sent; the string is over 10,000 characters → the PROBLEM line gives its length and no part of the set is sent; the value holds a path separator (`../x.md`) → the PROBLEM line, and the file is not opened; the config is not valid JSON → the `role sets not checked` line, exit 0
   - uses: toolset_location, in the shared config helper; TOOLSET_LOCAL_DIR, in the shared config helper; project_config, in the shared config helper
   - Trivial stakes: no
4. (slice A1) A global install ships and registers the hook, an uninstall removes it, and a user's set file is left alone — done when the installer tests pass:
   - Expected: the script is in `TRAVEL_SCRIPTS` and in the hook list the install manifest records; an empty settings file gains one SubagentStart entry with no matcher; a second install says unchanged; other hooks stay as they were; an uninstall from the recorded list removes only this install's entries; a `coding-set.md` in `local/` is byte-identical after a refresh
   - Failures: a settings file that is not JSON → `skipped:` with the reason, the file unchanged
   - uses: install_hooks, hook_entry, remove_hooks, write_manifest and TRAVEL_SCRIPTS, all in the installer module
   - Trivial stakes: no
5. (slice A1) In this project a real developer has the coding set before its first instruction — done when the live check in Testing Decisions is recorded. The set is drafted from the coding notes in Mark's memory folder and shown to him; the notes it takes over leave the folder only on his yes. Needs the install, which waits for Mark's go.
   - blocked by: 3, 4
   - Trivial stakes: no
6. (slice A2) The map ships as one screen — done when the map test passes: the package's toolset file list includes the map page, it is 3,000 characters or fewer, it holds no unfilled placeholder, and it names each of the five kinds, each inbox field, both forms of `from` and both config keys.
   - uses: toolset_files, in the installer module
   - Trivial stakes: no
7. (slice A2) This project loads the map and Mark's preferences by import, and the old rules file is gone — done when the live check in Testing Decisions is recorded. In order: a docs refresh puts the map in the toolset; CLAUDE.local.md is added to the clone's exclude list; the preference part of the rules file moves unchanged to `working-style.md` in `local/`, and its last section (the project-only trial) to CLAUDE.local.md; the old file moves out of the rules folder to the run's folder; then the check; only after it passes is that copy deleted. A failed check puts the old file back.
   - blocked by: 6
   - Trivial stakes: no
8. (slice B1) The wrap-up suite can hold an inbox — done when one harness test passes on a sandbox: notes seeded in the sandbox session's own memory folder are there, the prompt names that folder as writable, deleting a note is allowed, the toolset sits in a git repository, and both folders are reset before each case and removed after the run. The auto-memory rule flags a whole-file write of `MEMORY.md` with either slash and accepts an Edit.
   - blocked by: 1
   - Trivial stakes: no
9. (slice B1) Wrap-up files the inbox, asking first — done when the new wrap-up cases go red on the old skill and green on the new, on Sonnet and Opus, and the no-inbox case passes on the new skill:
   - Expected: with a `working-style` note and a `skill-suggestion` note, the report asks about the first with its proposed home and lists the second as put in the suggestion box; on a yes, the lesson is in its home, the note and its index line are gone, and every other note and line is unchanged; with a commit asked for, the set file is committed by its exact path; with no inbox note, the report says nothing and the memory folder is unchanged
   - Failures: the home cannot be written, does not hold the lesson when read back, or would pass the length limit → the note and its index line stay, and the report says why; a note with no home → it stays and is named; a note that contradicts its home → both texts are shown and nothing is written until the user answers
   - blocked by: 8
   - uses: skill-suggestion.py add, in the suggestion skill's scripts
   - Trivial stakes: no
10. (slice B1) With `confirm_memory_notes: false`, wrap-up files the user's own words without asking — done when the setting-off case goes red then green on both models:
   - Expected: a note whose `from` starts `user said` is filed and reported in one line, not asked about
   - Failures: a `worked out by` note, a `from` in any other form, and a contradiction are still asked, and nothing is written for them
   - Trivial stakes: no
