---
name: new-wiki
description: "Scaffold a new project with the LLM-wiki framework. Checks the global tooling first (use it, install it once, or bundle — never re-copies an installed set), then a two-round interview: name + review gate; description, project folder (stubs / empty / none), research folder (stubs / empty / none), where the wiki lives; with a research folder, an optional question for trusted sources; when the git hooks are not on, whether to block secrets in commits (gitleaks + a machine-wide pre-commit hook). Every project gets one merged wiki; each half is opt-in. Sets up llm-wiki/ (or a notebook in the vault), the wiki folders, the empty trusted-sources page /wiki-discover reads (with research/), CLAUDE.md and the project config. Use when the user says \"new project\", \"create a new wiki\", \"install a new wiki\", \"set up a new wiki\", \"bootstrap a project\", \"start a new project\", or types \"/new-wiki\"."
last_reviewed: 2026-09-26
review_after: 2026-12-26
reviewed_for_model: claude-fable-5-1
---

# /new-wiki

Conversational scaffold for a new project. The only global thing is the tooling in `~/.claude/` (this skill, the other wiki skills, the scripts, the agent); everything else is per-project.

## Layout this skill creates

```
<target>/                              ← the code project (e.g., C:\github.com\fitness-app)
├── .claude/
│   ├── wiki-config.json               ← points at the global tooling + the wiki's location
│   ├── skills/, wiki-scripts/, wiki-templates/   ← bundled mode ONLY (global mode copies nothing here)
│   └── settings.json                  ← (legacy; not written any more)
├── CLAUDE.md                          ← imports the wiki README and _MAP.md
├── README.md
└── .gitignore

Wiki content, one of two places (Q6):
  notebook in the vault (default)      C:\github.com\project-notebooks\notebooks\<slug>\   ← registered in linked-notebooks.json
  inside the project                   <target>\llm-wiki\

Either way the wiki root holds:
├── README.md
├── _config/feeds.md                   ← only with research/: the trusted sources /wiki-discover searches, created empty (Q9 can fill it)
├── wiki/
│   ├── HOME.md, README.md, _MAP.md
│   ├── project/                       ← Q4: stubs | empty | none   (what we build; /wrap-up files here)
│   │   └── components/ decisions/ architecture/ patterns/ troubleshooting/ best-practices/   ← "stubs"
│   ├── research/                      ← Q5: stubs | empty | none   (what we ingest; /wiki-update files here)
│   │   └── active/ long-term/ tooling/ best-practices/ interesting-docs/    ← "stubs"
│   ├── best-practices/local/          ← always: README only; the user's own changes to the framework docs go here
│   └── sessions/                      ← always (per-persona journals + dashboards, /wrap-up)
└── raw/sessions/
```

No docs are copied into the wiki: the pack usage docs and the six framework-contract docs live once in the global toolset (`{{TOOLSET_DIR}}`), which the global install keeps current; the project's `CLAUDE.md` imports its `how-to/llm-wiki/commands.md`.

Cursor variant: substitutes `.cursor/` for `.claude/`, always bundles, and generates `.cursor/rules/<skill-name>.mdc` from each SKILL.md.

> **Both halves are opt-in.** A wiki with neither `project/` nor `research/` is a plain notes notebook (only `sessions/` and `best-practices/local/` are created). A wiki that later needs the other half just creates the folder — every script resolves folders on disk first. Neither half is ever created with the old agentic-design research topics (implementation, skills, orchestration); those are recognised for existing wikis, not scaffolded.

## Flow at a glance

```
User: /new-wiki [name]
   ↓
Step 0.0  state check  — new-wiki.py --mode status  (global tooling: installed | stale | partial | missing)
   ↓
Round 1 (AskUserQuestion, 2 questions)
   Q1  project name (slug)
   Q2  review gate (yes = manual, default | no = auto)
Round 2 (AskUserQuestion, 4 questions — built from the slug)
   Q3  description
   Q4  project folder?   stubs (Recommended) | empty | none
   Q5  research folder?  stubs (Recommended) | empty | none
   Q6  where the wiki lives: notebook in the vault (Recommended) | inside the project
Round 3 (only when needed, ≤4 questions)
   Q7  skills — ONLY when the state check says partial or missing: install globally now + use it (Recommended) | bundle into the project
   Q8  Drive — ONLY when ~/.claude/wiki-config.json has drive.enabled true: use Drive for this project? + subfolder
   Q9  trusted sources — ONLY when Q5 is not "No": name some now | add them later (Recommended)
   Q10 block secrets in commits — ONLY when the state check's git_hooks is not "on": no (Recommended) | yes
   ↓
Plan summary (tool, target folder, folder tree, skills line, Drive line, feeds line) → wait for "yes" / "go" / "create"
   ↓
Phase B — new-wiki.py --phase B ...   (Phase A already done by install-wiki.ps1)
   B1.  mkdir <target> + git init (skipped inside an existing repo)
   B2–4. Copy skills / scripts / templates into the project           — bundled mode only
   B5.  Create the wiki root (no docs copied: they live in the global toolset)
   B6.  Create the wiki folders from Q4 + Q5 (+ sessions/)
   B7.  Render CLAUDE.md / README.md / .gitignore (never overwrites an existing one)
   B7.6 Create the empty trusted-sources page _config/feeds.md (when research/ exists; never overwrites)
   B8.  Write .claude/wiki-config.json (+ the registry entry for a vault notebook, with project_root = the project folder unless the target is the notebook itself)
   B8.5 Add the wiki folder to the search index: qmd collection add (a failed add never stops the scaffold)
   B9.  Drive OAuth walkthrough (only if Drive is on)
   B10. The git hooks (only on a yes at Q10): gitleaks, installed if missing, then the pre-commit hook
   B11. JSON summary + next steps
   ↓
Step 1.5  add the sources named at Q9 to _config/feeds.md (only when Q9 named some)
```

## Step-by-step contract

### Step 0.0 — State check (run this BEFORE asking anything)

Read `~/.claude/wiki-config.json` for `bootstrap_source` (see "Required: the bootstrap-source path" below if it is missing), then:

```
uv run --project "<bootstrap_source>" python "<bootstrap_source>/scripts/new-wiki.py" --mode status
```

Writes nothing. Prints JSON with `state` — one of:

| `state` | Meaning | What to do |
|---|---|---|
| `installed` | every skill, script and agent in the manifests is in `~/.claude/` and matches the bootstrap clone | use it; no question, no reinstall |
| `stale` | all present, but some installed copies differ from the clone (`stale_skills` / `stale_scripts` / `stale_agents` list them) | use it; no question; the plan summary names the differing files and says `install-wiki.ps1 -RefreshOnly` refreshes them when the user wants |
| `partial` | some pieces missing (`missing_*` list them, `env` says `missing` when the scripts' uv environment is not built, `runs` gives the error when the installed scripts do not run) | ask Q7 |
| `missing` | none of the wiki skills are installed (only `/new-wiki` from Phase A, or nothing) | ask Q7 |
| `not-checked` (exit 3) | the bootstrap clone has nothing to compare against (`not_checked` names what: skills, scripts, toolset docs), so the machine's state is unknown | stop and tell the user the `bootstrap_source` path looks wrong; ask nothing else |

The same JSON carries `git_hooks.state` (`on`, `off`, or `on-no-gitleaks`: the hook is on but cannot find gitleaks, so it blocks every commit as NOT checked); it decides only whether Q10 is asked.

Also note whether the current folder has a `.cursor/` directory (→ tool `cursor`; otherwise `claude-code`). The tool is stated in the plan summary, not asked.

**Never re-copy an installed set from here.** A user who wants the current copies runs `install-wiki.ps1 -RefreshOnly` (or `wiki-upgrade.py`); this skill only ever installs the tooling when it is partial or missing, once, via `--install-global-if-missing`.

### Step 0 — Discovery (two rounds of `AskUserQuestion`; never plain-text Q&A, never silent defaults)

**Use the `AskUserQuestion` tool with selectable options.** Every option is a concrete, fully-resolved value — no placeholders like `<slug>`. The tool adds `Other` (free text) itself; don't add one. Put `(Recommended)` on the default so it is one click. Round 2 depends on the slug, so the name is asked first.

**Round 1 (2 questions)**

Ask Q1 and Q2, then stop. Don't list round 2's questions or options, not even as a preview of what comes next: they are built from the slug the user has not given yet, and a list of options reads as a question.

**Q1 — Project name (slug).** Default: slugify what the user said (lowercase, dashes for non-alphanumerics, trimmed); `new-project` if they said nothing. Option: `fitness-app (Recommended)`.

**Q2 — Review gate.** "Do you want to review new wiki entries before they are filed and published?"
- `Yes — show me candidates and confirm before publishing (Recommended)` → `--confirm-before-create true --confirm-before-promote true`
- `No — file and publish automatically` → both `false`

This one answer sets two independent booleans (`confirm_before_create` for `/wrap-up` Step 2; `confirm_before_promote` for every promotion: `/wrap-up` Step 6, `/wiki-update`, `/wiki-cycle`). They live in the registry entry for a vault notebook (`linked-notebooks.json`), in `.claude/wiki-config.json` for an in-project wiki, and either can be flipped later by asking.

**Round 2 (4 questions, all built from the slug)**

**Q3 — Description.** Options: `Wiki for fitness-app (Recommended)` and one plain alternate; the user free-texts anything else.

**Q4 — Project folder?** "Do you want a `project/` folder (what we build — decisions, components, patterns, troubleshooting; `/wrap-up` files here)?"
- `Yes, with the default stubs (Recommended)` → `--project-folder stubs`: `components/ decisions/ architecture/ patterns/ troubleshooting/ best-practices/`
- `Yes, empty` → `--project-folder empty`: `project/` only; subfolders appear as `/wrap-up` files into them
- `No` → `--project-folder none`: no `project/`

**Q5 — Research folder?** "Do you want a `research/` folder (what we ingest — articles, videos, papers; `/wiki-update` files here)?"
- `Yes, with the default stubs (Recommended)` → `--research-folder stubs`: `active/ long-term/ tooling/ best-practices/ interesting-docs/`
- `Yes, empty` → `--research-folder empty`: `research/` only; `/wiki-update` proposes and creates a subfolder on the first ingest
- `No` → `--research-folder none`

**Q6 — Where the wiki lives.**
- `Notebook in the vault — C:\github.com\project-notebooks\notebooks\fitness-app (Recommended)` → `--vault-root C:\github.com\project-notebooks\notebooks --registry C:\github.com\project-notebooks\linked-notebooks.json`. The code project carries only `.claude/wiki-config.json` (+ CLAUDE.md etc.); the wiki is registered in `linked-notebooks.json`. macOS/Linux default vault: `~/proj/project-notebooks`.
- `Inside the project — C:\github.com\fitness-app\llm-wiki` → neither flag.

**Round 3 (only when needed)**

**Q7 — Skills** (only when the state check said `partial` or `missing`):
- `Install the global tooling now and use it (Recommended)` → `--skills-install global --install-global-if-missing` (one install into `~/.claude/`, then the project points at it; Claude Code needs a restart afterwards)
- `Bundle the skills into this project` → `--skills-install bundled` (self-contained, version-pinned; Cursor always bundles)

**Q8 — Drive** (only when `~/.claude/wiki-config.json` has `drive.enabled: true`): "Ingest from your Drive folder for this project?" `Yes — __FOR CLAUDE/fitness-app (Recommended)` / `No`. → `--drive-enabled yes --drive-subfolder fitness-app` or `--drive-enabled no`. When Drive is not enabled globally, don't ask; pass `--drive-enabled no`.

**Q9 — Trusted sources** (only when Q5 is not `No`): "The wiki gets a trusted-sources page, the list `/wiki-discover` searches for new material. Do you want to name any sources now (blogs, YouTube channels, GitHub repos, vendor blogs)?"
- `No, I'll add them later (Recommended)` → the page is created empty; Step 2 says where it is
- `Yes, I'll list some` → ask for them in plain text (a name and a URL each) before the plan summary; a list typed into `Other` is the same answer
The page is created either way; this question only decides whether it starts with rows. Nothing is searched at scaffold time.

**Q10 — Block secrets in commits** (only when `git_hooks.state` is not `on`): "Block secrets in commits? This installs gitleaks and a git pre-commit hook that checks every commit on this machine, in any repo, for secrets (API keys, tokens) and for words on your private list. Commits with a hit are stopped until you fix the line."
- `No (Recommended)` → `--git-hooks no`
- `Yes — install gitleaks and the hook` → `--git-hooks yes`

It is machine-wide (git's global `core.hooksPath`): say so in the question, and on `on-no-gitleaks` say the hook is on but cannot find gitleaks, so commits are blocked until a yes reinstalls it.

### Step 0.5 — Plan summary, then wait

Show one block and wait for "yes" / "go" / "create":

```
Tool:            claude-code
Project:         fitness-app — "Wiki for fitness-app"
Target folder:   C:\github.com\fitness-app          ← the cwd when its leaf name equals the slug, else C:\github.com\<slug>; say so to change it
Wiki content:    C:\github.com\project-notebooks\notebooks\fitness-app  (registered notebook)
Folders:         wiki/project/{components,decisions,architecture,patterns,troubleshooting,best-practices}
                 wiki/research/{active,long-term,tooling,best-practices,interesting-docs}
                 wiki/best-practices/local/
                 wiki/sessions/
Skills:          global — installed and current (16 skills, 26 scripts, 1 agent in ~/.claude)
                 [or: installed; 4 files differ from the clone — `install-wiki.ps1 -RefreshOnly` refreshes them when you want]
                 [or: will be installed now (missing), then used]
Drive:           off
Feeds:           _config/feeds.md, empty — add your trusted sources later   [or: 2 sources you named; or: none — no research/ folder]
Review gate:     manual (confirm before filing and before publishing)
Git hooks:       off   [or: will be installed — gitleaks + the pre-commit hook, every repo on this machine; or: already on]
```

Every line is overridable by saying so; a changed line is re-shown before running.

### Step 1 — Run Phase B

**TOOL CHOICE — IMPORTANT**:
- **Windows**: invoke `uv run … new-wiki.py ...` via the **PowerShell tool**, not the Bash tool. Bash → PowerShell argument bridging mangles empty quoted strings (`--project-description ""` collapses, the next flag becomes the description, exit 2). If the PowerShell tool is denied, ask the user to run the command themselves — do NOT fall back to `bash` → `powershell.exe ...`.
- **macOS/Linux**: the Bash tool directly.

```bash
uv run --project "<bootstrap_source>" python "<bootstrap_source>/scripts/new-wiki.py" \
  --phase B \
  --tool <claude-code|cursor> \
  --project-name <slug> \
  --project-description "<desc>" \
  --target-folder <path> \
  --project-folder <stubs|empty|none> \
  --research-folder <stubs|empty|none> \
  --skills-install <global|bundled> \
  [--install-global-if-missing]            `# Q7 first option only` \
  --confirm-before-create <true|false> \
  --confirm-before-promote <true|false> \
  [--vault-root <vault>/notebooks --registry <vault>/linked-notebooks.json]   `# Q6 notebook; omit both for in-project` \
  --drive-enabled <yes|no> \
  [--drive-subfolder <slug>] \
  --git-hooks <yes|no>                     `# Q10; no when not asked`
```

**If Phase B stops with "unexpected entries"** (the target folder already has files), stop and ask the user: name the files, say that `--force` keeps an existing `CLAUDE.md` / `README.md` / `.gitignore` and writes everything else into that folder, and re-run with `--force` only on their yes. The "go" on the plan summary is not that yes — the plan did not mention the existing files. Never add `--force` on your own.

Phase B in global mode checks the tooling itself: it refuses (exit 1, with the fix named) when the global set is partial or missing and `--install-global-if-missing` was not passed; it warns and continues when the set is merely stale; it never re-copies an installed set. The script returns a JSON summary on stdout (`wiki_folders`, `global_tooling`, `global_tooling_installed_now`, `search_index`, `needs_restart`, `next_steps`).

### Step 1.5 — Add the sources named at Q9 (only when Q9 named some)

Phase B's JSON gives the page's path as `feeds_file`. Add one row per named source to the table that fits it (a blog or newsletter, a GitHub repo, an arXiv query, a YouTube channel, a vendor blog, or a community aggregator), in that table's columns: the name, the URL or search pattern, the Feed (`—` unless the user gave its feed address; `/wiki-discover` reads a source with one by its feed), the tier by the rubric in the frontmatter spec (`{{TOOLSET_DIR}}/wiki/best-practices/framework/wiki-frontmatter-best-practices.md`), `From` 2026-01-01, `To` `—`, topics from what the user said or the project description, and `named at /new-wiki` in Notes. Edit only the table rows. Don't search the sources now: that is `/wiki-discover`'s job.

### Step 2 — Read back the summary + post-install reminders

`git_hooks` in the summary (only after a yes at Q10): `installed: true` → say the hook is on for every repo on this machine and that the words never to commit go in `~/.git-hooks/private-words.txt`, one per line. `installed: false` → say plainly it is NOT on, give `reason`, and give `fix` as the command to run; the scaffold itself is done.

`search_index` in the summary: `registered: false` → say plainly the new wiki is NOT in the search index, give `reason`, and give `fix` as the command to run; the scaffold itself is done.

`needs_restart: true` means the global tooling was installed during this run — tell the user to restart Claude Code before the other `/wiki-*` skills will appear.

Then a tailored "you're ready" message, only for the halves that exist:

- **research/ present** — trusted sources: the page is `feeds_file` from the summary; list the sources you added at Step 1.5, or say it is empty and that the user can fill it or ask you to add sources ("add Simon Willison's blog to my trusted sources"), then `/wiki-discover` searches them. Ingest: `/wiki-update <url>` ad-hoc, or drop links into Drive (`<parent>/<slug>/`) and `/wiki-cycle` to discover → ingest → lint → promote. Source tiers T1 primary / T2 vendor / T3 expert / T4 community, set with `--tier`. With `research/` empty: the first `/wiki-update` proposes a subfolder and creates it.
- **project/ present** — capture: as you code/decide/debug, the agent files durable items (decisions, components, architecture, patterns, troubleshooting) to `_inbox/proposed/` (beside `wiki/`) inline; `/wrap-up` at session end catches the rest.
- always — `/wiki-promote --review` to approve staged entries; `/wiki-search "<query>"` to look things up; ask in plain English ("what commands do I have", "show me the wiki").

End with: "Read `{{TOOLSET_DIR}}/how-to/llm-wiki/commands.md` for the full command reference, or `getting-started.md` beside it for the first-hour walkthrough. You can also ask me anything in plain English — I have these docs loaded as context."

### Step 3 — Don't

- Don't skip the state check, and don't ask the skills question when the state is `installed` or `stale` — that is the "reinstall at the top every time" this skill was rewritten (2026-09-09) to stop.
- Don't proceed without the plan summary being confirmed.
- Don't pass `--force` without the user's explicit yes to it (Step 1), even though it keeps `CLAUDE.md` / `README.md` / `.gitignore`.
- Don't ask for a project type — removed 2026-06-15; the two folder questions replaced the last trace of it.
- Don't edit `<target>/.claude/skills/` by hand in a bundled install — edit `<bootstrap_source>/skills/` and re-sync.

## Drive OAuth walkthrough (Phase B, only if `--drive-enabled yes`)

The Drive token is **machine-global** (cached at `~/.config/wiki-cycle/drive-token.json`), not per-project. If you've already done OAuth on this machine for a previous project, Phase B reuses the cached token.

If the token isn't cached, Phase B triggers the OAuth flow:
1. A browser window opens at `accounts.google.com`
2. User signs in with the Google account that holds the Drive folder
3. User approves the "See, edit, create, and delete all of your Google Drive files" scope (full `drive`)
4. Token caches; next time, Phase B reuses it

If `~/.config/wiki-cycle/client_secrets.json` is missing, the helper prints instructions to create OAuth credentials at https://console.cloud.google.com/apis/credentials (Desktop application) and download the JSON to that path.

## Update mode

`/new-wiki --sync` re-runs Phase A — refreshes the global `/new-wiki` skill from the current `bootstrap_source`. Use after `git pull` on the llm-wiki-bootstrap clone. The full global tooling (every skill, script and agent) is refreshed by `install-wiki.ps1 -RefreshOnly` / `wiki-upgrade.py`; `--mode status` shows whether that is needed.

To sync a bundled project install with the current bootstrap (refresh the project's skills + scripts), re-run Phase B against the same target folder with `--force`. The usage docs and the framework-contract docs are not in any project: they live once in the global toolset (`{{TOOLSET_DIR}}`, registered as `global-toolset`), which every global install creates and keeps current. To refresh only those docs, run `uv run --project <bootstrap_source> python <bootstrap_source>/scripts/new-wiki.py --phase docs`; `--check` lists what it would add, replace or remove, writes nothing, and exits 1 when anything would change. A page edited by hand in the toolset is overwritten: change it in the bootstrap source.

## Required: the bootstrap-source path

`/new-wiki` reads `~/.claude/wiki-config.json` to find where the bootstrap source lives (recorded during Phase A by `install-wiki.ps1`).

If `~/.claude/wiki-config.json` is missing or doesn't have `bootstrap_source`, the user hasn't run the one-time machine install. Direct them to:

```
git clone https://github.com/dadlabs-io/llm-wiki-bootstrap ~/llm-wiki-bootstrap
cd ~/llm-wiki-bootstrap
.\install-wiki.ps1     # Windows
./install-wiki.sh      # Mac/Linux
```

The installer needs [uv](https://docs.astral.sh/uv/): every wiki script runs in its own uv environment beside the scripts. When uv is missing it asks before installing it.

After that one-time setup, `/new-wiki` works in any project folder.

## Source

Authored 2026-05-12, restructured 2026-05-13 for the per-project model, 2026-09-09 for the state check and the six-question interview (the folder halves opt-in; the nine-question interview and the fixed research taxonomy retired), 2026-09-26 for the trusted-sources page and its optional question, 2026-10-14 for the opt-in git hooks (Q10). Companion skills: `/wrap-up` (end-of-session distillation), `/wiki-cycle` (research orchestrator), `/wiki-search`, `/wiki-update`.
