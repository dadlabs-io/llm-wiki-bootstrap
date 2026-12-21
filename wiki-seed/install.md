---
title: "Installing on a fresh machine — llm-wiki"
type: how-to
pack: llm-wiki
installed_by: install-wiki
date: 2026-09-09
---

# Installing on a fresh machine

You already have this framework installed (you're reading this from inside an installed project). But if you (or someone you're helping) wants to install it elsewhere:

## One-command quick start

```powershell
# Windows (PowerShell)
git clone https://github.com/dadlabs-io/llm-wiki-bootstrap.git ~/llm-wiki-bootstrap
cd ~/llm-wiki-bootstrap
.\install-wiki.ps1 -TargetFolder C:\github.com\my-new-project
```

```bash
# Mac / Linux
git clone https://github.com/dadlabs-io/llm-wiki-bootstrap.git ~/llm-wiki-bootstrap
cd ~/llm-wiki-bootstrap
./install-wiki.sh --target-folder ~/proj/my-new-project
```

That single command:
1. Records where this clone lives and installs `/new-wiki` globally at `~/.claude/skills/new-wiki/`
2. Installs the rest of the global tooling (every wiki skill, script and agent) **only if it is missing or partial** — an installed set is left alone, never re-copied
3. Asks for anything not passed (name, description) and scaffolds the project (`llm-wiki/`, `CLAUDE.md`, config); `-ProjectFolder` / `-ResearchFolder` (`stubs` | `empty` | `none`, default `stubs`) choose the wiki's two halves. The wiki goes inside the project as `llm-wiki/` unless you pass `-VaultRoot` (and `-Registry`) to make it a notebook in your notebooks vault, which is what `/new-wiki` recommends
4. (Optional) Walks through Google Drive OAuth if `-DriveEnabled yes`
5. (Optional) Turns on the git commit hook if `-GitHooks yes` (`--git-hooks yes`): see [Blocking secrets in commits](#blocking-secrets-in-commits)

## Two-step alternative

If you want the global install first, then create projects separately:

```powershell
# One time per machine
.\install-wiki.ps1

# Restart Claude Code, then in any project folder:
> /new-wiki
```

`/new-wiki` is a conversational skill. It checks the global tooling first (use it as is; install it once if missing; never re-copy), then asks two rounds of questions — name and review gate; description, a `project/` folder (with stubs, empty, or none), a `research/` folder (the same three), and where the wiki lives; with a `research/` folder it offers to note trusted sources for discovery now (or you add them later); when the commit hook is not on, it asks whether to block secrets in commits (default no) — shows the plan, and scaffolds on your go.

## What gets installed where

**Globally (per machine):**
- `~/.claude/skills/` — every wiki skill
- `~/.claude/wiki-scripts/` — the Python helpers behind them, with their own uv environment (`pyproject.toml`, `uv.lock`, `.python-version` and the `.venv` built from them). Every skill runs a script as `uv run --project ~/.claude/wiki-scripts python ~/.claude/wiki-scripts/<script>`, so the packages the scripts need (Google APIs, PDF, YouTube, YAML, and MarkItDown, which turns fetched web pages and newsletters into Markdown) are always the locked ones, apart from any project's own environment
- `~/.claude/agents/` — the `wiki-ingester` agent, with its model config and reading list
- `~/.claude/settings.json` — a SessionStart hook that lists a wiki project's resume files at startup and after `/clear`, the read guard, and the agent guard (an ingest worker may not write to git or reach the network on its own); all three run the environment's own python (the file is backed up first; other settings are left alone)
- `~/.claude/wiki-config.json` — records where the bootstrap clone lives
- the global toolset — a notebook named `global-toolset` (in your notebooks vault, registered in `linked-notebooks.json`; `~/.claude/global-toolset` on a machine with no vault) holding these usage pages and the six framework-contract docs, once for every project; every install and refresh creates it and brings it up to date, and the skills read the framework docs from it

**Per project (when you scaffold one):**
- `<project>/.claude/wiki-config.json` — per-project config: which tooling it uses, where the wiki is, the two folder answers
- `<project>/CLAUDE.md`, `README.md`, `.gitignore`
- the wiki root — `<project>/llm-wiki/` or a registered notebook in your notebooks vault — with `README`, `wiki/` (the folders you chose; `sessions/` and `best-practices/local/` always, holding only its README: the review-page files go in the global toolset's) and `raw/sessions/`; no usage docs, which live in the global toolset
- only with `-SkillsInstall bundled`: `<project>/.claude/skills/`, `wiki-scripts/`, `wiki-templates/` (a private copy of the tooling)

For Cursor users: Cursor reads `~/.claude/skills/` and `~/.claude/agents/` natively, so the standard install above serves it too. What to set up by hand (rules, hooks, MCP, memory) and what does not work there: [`migrating-from-claude-to-cursor`](./migrating-from-claude-to-cursor.md). The older `-Tool cursor` installer (Windows only) bundles the skills into the project and generates `.cursor/rules/*.mdc` copies of them; with native loading those copies duplicate every skill.

## Prerequisites

- [uv](https://docs.astral.sh/uv/) (the installer asks to install it when it is missing; uv also fetches the pinned Python, so no separate Python install is needed)
- Git
- Node.js + `qmd` 2.8.3 or newer (`npm i -g @tobilu/qmd@latest`) for wiki search

### Optional: a GPU runtime for `qmd query` (search)

Wiki search runs on [qmd](https://github.com/tobi/qmd) 2.8.3 or newer (`npm i -g @tobilu/qmd@latest`), which bundles three small models and runs them on the machine through node-llama-cpp. Keyword search (`qmd search`) needs no model. The hybrid mode the skills use by default (`qmd query`) does, and it needs a GPU backend: on a Windows machine with an NVIDIA GPU install the CUDA runtime once, at machine level (not per project):

```powershell
winget install --id Nvidia.CUDA --version 13.2 --exact --accept-package-agreements --accept-source-agreements --override "-s cudart_13.2 cublas_13.2"
```

That installs only the runtime library and cuBLAS (no compiler, no driver; CUDA 13.1 or newer is what node-llama-cpp's prebuilt binary needs). Open a new terminal afterwards, then verify from qmd's package folder:

```bash
(cd "$(npm root -g)/@tobilu/qmd" && npx --no-install node-llama-cpp inspect gpu) | grep -E "^(CUDA|Metal):"   # must print: CUDA: available (or Metal: available)
```

Without it node-llama-cpp falls back to Vulkan, where token generation can hang indefinitely at 100% CPU (seen 2026-09-12 on an RTX 4070 + Intel iGPU laptop). A Mac uses Metal, with nothing to install.

**A machine with no GPU searches by keyword only.** The installer runs the GPU check once and records the machine's search mode in `~/.claude/wiki-config.json`: `full` when CUDA or Metal is available, `keyword` otherwise. On a keyword machine every wiki search runs qmd's keyword index (`qmd search`: no model, well under a second; the helper searches the key words together and in every pair, since that index needs every word to match), and the wiki, `/wrap-up`, the task list and ingest all work as usual. What it gives up is matching by meaning and the reranking: related entries are found by shared words only. Never run `qmd query`, `qmd vsearch` or `qmd embed` there: with no GPU the models run on the CPU and take every core (on 2026-10-02 one full search on a laptop's CPU used about 9,900 CPU-seconds and hung it without finishing). Index upkeep is `qmd update` alone; promotion and the cycle run it for you (`wiki-qmd-query.py --reindex`, which skips `qmd embed` on such a machine). When the machine gets a GPU, install its runtime (above), run `uv run --project ~/.claude/wiki-scripts python ~/.claude/wiki-scripts/wiki-qmd-query.py --set-mode full` (it refuses while the GPU check fails), then `qmd embed` once to build the meaning index; an install refresh says so when a keyword machine has a GPU available. On a `full` machine nothing changes: `/wiki-search` runs the GPU check before its first search and stops if it fails, never falling back.

**Upgrading from an older qmd (2.1 → 2.8).** After `npm i -g @tobilu/qmd@latest`, run `qmd doctor` once before anything else. Its first check migrates the old embeddings to 2.8's fingerprint; until then `qmd status` shows nearly every file as needing embedding, and re-embedding would redo them all for nothing. `qmd status` now also reports orphaned chunks, the vectors of old file versions that 2.1 never pruned: `qmd cleanup` removes them. Then `qmd embed` for any files genuinely pending. On 2.8.3 an 8 GB GPU runs three full searches at once, which is the search helper's default; on an older qmd set `WIKI_QMD_SLOTS=2`.

## Updating

```powershell
cd ~/llm-wiki-bootstrap
git pull
.\install-wiki.ps1                   # refreshes every wiki skill, script and agent, and the hook
```

The plain run is the refresh (press Enter at its two prompts, or run it non-interactively).
`-RefreshOnly` is still accepted for old scripts but does nothing extra. `wiki-upgrade.py` does the
same refresh; from inside Claude Code, `/new-wiki --sync` refreshes only the global `/new-wiki`
skill. None of these touches a project. A skill, script or agent the framework no longer ships is removed by the
refresh (since 2026-10-22): each file the install manifest lists for it, unless you edited it since, which is left and
named in the summary's `retired:` line; until then only an uninstall removed them. Each refresh also brings the global toolset's docs (these pages and the six
framework-contract docs) up to date, and removes this pack's pages that no longer ship. To refresh those docs alone, from the bootstrap clone:
```
uv run python scripts/new-wiki.py --phase docs --check   # preview, writes nothing
uv run python scripts/new-wiki.py --phase docs           # refresh
uv run python scripts/new-wiki.py --phase docs --overwrite-local colours.md   # take the framework's copy of one review-page file over yours (yours is saved as colours.md.bak first)
uv run python scripts/new-wiki.py --phase docs --save-shipped colours.md      # write the framework's copy beside yours, as colours.shipped.md
```
The refresh also creates the four review-page files in the toolset's `wiki/best-practices/local/` when they are missing, replaces one you never changed when a newer version ships (the summary says `replaced`), and never writes one you changed: it names it `edited, kept: <file>` (see the user guide's "Building a review page") and prints, under it, three choices with the command for each: overwrite it with the framework's copy (`--overwrite-local`), save that copy beside yours (`--save-shipped`), or ignore it. The installer asks nothing and reads no input, so a refresh run from a script or by Claude shows the choices and goes on. When a Claude session ran the install, it asks you about each edited file, one file at a time (ignore is the default), and runs the command you pick. Both options take one of the four file names, work only with `--phase docs` and not with `--check`, and cannot be given together; `--overwrite-local` refuses when `<file>.bak` already exists, `--save-shipped` when the `.shipped` copy already exists or there is no copy of yours. Each writes through a temporary file in the same folder, so your copy is never left half-written. When a write fails (an editor holding the file open on Windows), the run names the file and the error, exits 1, and your copy is as it was; any file a failed cleanup left behind is named in the message.
A bundled install (skills copied into the project) refreshes them by re-running the scaffold
against the same folder with `--force`.

## Blocking secrets in commits

An optional git pre-commit hook stops a commit that adds a secret (an API key, a token: [gitleaks](https://github.com/gitleaks/gitleaks) finds them) or a word on your private list (names, places, anything that must never leave the machine). It matters for a wiki because session journals, transcripts and ingested sources are all committed, and a pasted key rides along unseen.

- **Turning it on:** answer yes to `/new-wiki`'s "Block secrets in commits?", or pass `-GitHooks yes` (`--git-hooks yes`) to the installer with a project. gitleaks is installed first if missing (`winget install Gitleaks.Gitleaks` on Windows, `brew install gitleaks` on a Mac); when it cannot be installed, nothing is turned on and the command to run is shown.
- **It is machine-wide:** it sets git's global `core.hooksPath` to `~/.git-hooks`, so every commit in every repo on the machine is checked. A repo's own `.git/hooks` still run after it. A repo with its own `core.hooksPath` (husky and the like) keeps it and is not checked.
- **Your private words:** one per line in `~/.git-hooks/private-words.txt`; an install never overwrites the list.
- **do-code-change's commit check:** when that pack is installed, the hook also runs its commit check, which stops a commit that adds or changes a script no do-code-change run covers. Without the pack it says so (NOT CHECKED) and the commit goes on.
- **When it blocks:** fix the line it names; every block is fixed. `git commit --no-verify` skips the hook, only when the machine's owner has said so.
- **Its state:** `--mode status` reports `git_hooks`: `on`, `off`, or `on-no-gitleaks` (on, but gitleaks is gone: every commit is blocked as NOT checked until gitleaks is back or the hook is turned off).
- **Turning it off:** `--mode uninstall` turns it off with the rest of the tooling; on its own, `sh <clone>/tools/git-hooks/install.sh --remove`. Either way `~/.git-hooks` and your list stay.

## Uninstalling

Every global install records what it wrote in `~/.claude/wiki-scripts/install-manifest.json`: each script, skill and agent file with a fingerprint of its content, the scripts' environment, and the hook entries it added to `~/.claude/settings.json` (since 2026-10-14; an older install writes one at its next refresh). To take the tooling off the machine:

```
uv run --project ~/.claude/wiki-scripts python ~/.claude/wiki-scripts/new-wiki.py --mode uninstall --dry-run   # list what would go
uv run --project ~/.claude/wiki-scripts python ~/.claude/wiki-scripts/new-wiki.py --mode uninstall             # remove it
```

It removes exactly what the manifest lists. A file you edited after it was installed is left where it is and named, and so is anything the install did not write (a skill of your own). Your notebooks, the global toolset notebook, `~/.claude/wiki-config.json` and Playwright's Chromium are never touched; every other hook and setting in `settings.json` stays. A skill retired since an earlier install is still on the list, so it goes too. Without a manifest it removes nothing. A bundled install (skills copied into one project) has no manifest yet. If the commit hook is on, the uninstall also turns it off (`~/.git-hooks` and your private-words list stay).

## Troubleshooting

- **`gh` / `git clone` fails with auth** — repo is public now, no auth needed; check your network
- **An install or refresh ends on `⚠️ INSTALL INCOMPLETE`** — it stopped partway. The line says where (for example `skill wiki`), the error, and how many scripts, skills and agents were installed before it; the rest are still the old copies. The full error, the complete list of what is and is not done, and how to finish are in the log the line names (`~/.cache/llm-wiki/install-errors/install-<time>.log`). Ask Claude "why did the install fail? fix it": it reads that log, fixes the cause, and re-runs the install. Fixing it yourself: deal with the cause, then run `.\install-wiki.ps1` again; `--mode status` (below) confirms everything is current
- **A refresh prints `FAILED <path>: <reason>` and "the global toolset refresh is incomplete"** — one file in the global toolset could not be written or removed (most often a doc open in another program on Windows, or a plain file where a folder belongs). Every other file was refreshed, and the run exits 1. Close or move the file it names (or, when it names `shipped-versions.json` in your bootstrap clone, restore that file from git: it is broken), then run `.\install-wiki.ps1` again (or `uv run python scripts/new-wiki.py --phase docs` for the docs alone); `--mode status` then says the toolset is current
- **`/new-wiki` says the global tooling is missing or partial** — run `.\install-wiki.ps1` (no flags) once, or let the skill install it; `uv run --project <clone> python <clone>/scripts/new-wiki.py --mode status` shows what is installed, stale or missing
- **Drive OAuth fails** — see [`drive-setup`](./drive-setup.md)
- **`/new-wiki` doesn't trigger in Claude Code** — restart Claude Code after install so it picks up the new global skill
