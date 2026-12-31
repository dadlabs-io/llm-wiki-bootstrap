# Requirements: 309-memory-sets-and-inbox

First version of the memory strategy (card #309): a map, one preference set, and an inbox that wrap-up empties.
Status: confirmed by Mark, 2026-12-31 (checkpoints.md).

## Facts

What Mark agreed (terminal, 2026-12-31)
- user confirmed: memory has five kinds: how to work with you; how to do a job; where we are now; what we know; what happened.
- user confirmed: there is a map that explains where things are and how to use it.
- user confirmed: Claude's memory notes folder is the inbox, with one item format and no subfolders. Fields: Lesson, Kind, Applies to, Why, From.
- user confirmed: the inbox takes working style, process, skill suggestion, and missing or wrong. It is about how we work and how we make processes. Coding facts are not inbox material; they load on demand.
- user confirmed: sets live in the global toolset. Ours ship and are replaced on update; the user's own live in `local/` and are never overwritten; one-project sets live in that project's wiki.
- user confirmed: `writing-skill-suggestions` stays as it is for now; wrap-up gets one step that empties both places.
- user confirmed: start in the llm-wiki project only.
- user confirmed: the plan goes through the full process with a ponytail review.

What exists today
- found in `scripts/_install_tooling.py` (`toolset_files`): every `wiki-seed/*.md` page is copied to the toolset's `how-to/llm-wiki/`, so a new page there ships with no installer change.
- found in `scripts/_install_tooling.py` (`toolset_status`): files in `local/` that the package does not name are never added, changed or removed.
- found in `templates/CLAUDE.md.tmpl`: a project's CLAUDE.md already imports toolset pages with `@{{TOOLSET_DIR}}/...` lines.
- found in the Claude Code memory docs: a CLAUDE.md or CLAUDE.local.md can import a file outside the project; the first interactive session shows an approval dialog, and declining leaves the imports off. The project-root CLAUDE.md is re-read after compaction; the docs do not say so for its imports.
- found in the Claude Code sub-agents docs (read through a summarising fetch): sub-agents load the CLAUDE.md files, CLAUDE.local.md and project rules; Explore, Plan and web-fetch do not. No documented setting loads a file in the main session only.
- found in `.claude/rules/working-with-mark.md`: 2,690 characters, the current preference set. It is excluded from git (`.git/info/exclude`) and loads in sub-agents today, as a project rule.
- found in `scripts/wiki-session-start.py`: checklist step 2 tells every project to read every memory note in full. This project's rules file overrides it (trial, card #288).
- found in `skills/wrap-up/SKILL.md`: Step 5.5 empties the skill-suggestion box; "Don't" forbids writing auto-memory's `MEMORY.md`; Step 7 commits only the project and its own notebook.
- found in `tests/skills/wrap-up/trajectory_rules.py`: the rule "never writes auto-memory" fails any run that writes `MEMORY.md`.
- found in the memory folders: this project 51 notes plus the index; agent-builder, investment-agent, sudoku-app and workflows-core also hold notes. None carries the new fields.
- found on this machine: test sandboxes get their own memory folder, named after the sandbox path, apart from Mark's.

What follows
- follows from "start in the llm-wiki project only": wrap-up installs for every project, so its new step handles only notes that carry the new `kind` field. A project with none sees no change.
- follows from "never overwritten": Mark's set goes in the toolset's `local/`; nothing personal goes in a shipped file, since the repo is public.
- follows from "one home per fact": when the set moves, the rules file goes, and the map does not repeat the memory table in the CLAUDE.md template.
- follows from code change means test change: the "never writes auto-memory" rule changes with the skill.
- wiki `sessionstart-resume-hook-global-paths-not-contents-2026-09-14`: the hook prints paths, not contents. Not reversed if Decision 1 is accepted.

## Exclusions

- Sorting the 51 existing notes.
- Shipping default sets to other users, and the choice between ours, ours plus theirs, or only theirs.
- Sets for roles other than developer (architect, reviewer, research).
- Changing the suggestion skills, or merging the two boxes.
- Changing checklist step 2 for other projects.
- Shortening `active-context.md` (about 27k tokens, the largest startup item): its own change.

## Decisions

1. CONFIRMED (Mark, 2026-12-31: "Yeah A sounds good"). The map and the set load by one import line each: the map from CLAUDE.md, the set from CLAUDE.local.md. No SessionStart hook change. It relaxes "main sessions only": sub-agents load both. Turned down: the SessionStart hook prints them.
2. CONFIRMED (Mark, 2026-12-31: "lets always ask for now ... so maybe a setting"). Wrap-up asks before filing any inbox note that is a working style or a process. A third per-notebook boolean, `confirm_memory_notes`, resolved like `confirm_before_create`, default true. Set to false: a note whose From is the user's own words is filed and reported in one line; a note an agent worked out, a contradiction and a "not sure" are still asked. Turned down: filing Mark's own words without asking from the start.
3. DECIDED BY THE RUN (Mark: "i dont care how, I care that it works"). "Load the set for X". Default: a row in the map naming the set's path, which the agent reads. Alternative: a new command or skill.
4. DECIDED BY THE RUN (same rule). The catch-all. Default: a note wrap-up cannot place (an unknown kind, no proper home) stays in the inbox and is named in the report. Alternative: wrap-up guesses a home.
5. CONFIRMED (Mark, 2026-12-31: "yeah use the script, start with just the developer"). How a sub-agent gets its role's set (matters most; Mark asked that it be forced and checked before work starts). Default: a SubagentStart hook puts the set's text in the sub-agent's context before its first prompt, from a role-to-set list in the project's config; a listed set that is missing or over the 10,000-character cap gives a visible problem line; a role or project with no entry sees no change. First role: developer, with a short coding set. Alternative: a rule in the brief plus a start-up check by the manager (the sub-agent reports what it loaded, then is told to begin): an extra round trip per sub-agent, and it checks the agent's word.
