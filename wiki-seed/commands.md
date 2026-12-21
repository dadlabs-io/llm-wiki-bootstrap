---
title: "Commands reference — llm-wiki"
type: how-to
pack: llm-wiki
installed_by: install-wiki
date: 2026-09-08
---

# Commands reference — every slash command

> ⚠️ **Framework-managed file.** This is shipped by the LLM-wiki installer and may be overwritten when you refresh the framework. **Don't hand-edit.** To customize, see the wiki root's `README.md` → "Framework-managed folders".

Canonical reference for the LLM-wiki framework. Each command works inside Claude Code once the framework is installed for this project. Cursor loads the same installed skills from `~/.claude/skills/`; what else it needs is in [`migrating-from-claude-to-cursor`](./migrating-from-claude-to-cursor.md).

## The user-facing commands (these are the only ones you'll typically type)

| Command | When to use it |
|---|---|
| `/new-wiki` | Scaffold a new project. Checks the global tooling, then asks name, review gate, description, `project/` folder, `research/` folder, where the wiki lives, and with a `research/` folder whether to name trusted sources now (the page is created either way), and, when the commit hook is not on, whether to block secrets in commits. Only needed to **start** a project. |
| `/wiki-update <url>` | Add one external reference (article, paper, video) to the wiki right now |
| `/wiki-cycle` | Batch ingest — discover, ingest (staged), then promoted or left for your review by the notebook's `confirm_before_promote`, lint, backlinks and indexes, best-practices synthesis of the research promoted since the last one, morning report, commit. `--full` adds semantic lint, claims and refresh. The daily/weekly command for `research/`. |
| `/wiki-search "<query>"` | Hybrid BM25 + vector + LLM-reranked search across your wiki |
| `/wrap-up` | End of session: updates the session journal and resume dashboards, revises the living design pages that went out of date, proposes durable entries (you confirm), stages them, and offers to promote them. |
| `/task-list` | The project's task list: one card per task in `wiki/tasks/`, worked in the order `tasks/ORDER.md` sets (NOW is the first not done). Show it ("with details", or "details on 25", for a whole card), add a task, mark one done, reorder ("put 5 first"), add a dated note to a card, tick a step or add one, see each card's steps done/total, make one card a part of a bigger one ("make 5 a part of 3") and see the parts in the list and in NOW, move one to the backlog (it keeps its owner) and back, remove one only on your word. Plain speech works as well: "add a task …", "move 5 to the backlog", "delete task 4", "what's on my list". |
| `/wiki-promote` | Walk staged entries in `_inbox/proposed/` and accept/reject each one; promotion also brings the search index up to date |
| `/wiki-verify` | Mark an entry verified — entries never self-certify |
| `/wiki-rollback` | Roll an entry back to its verified ancestor |
| `/dream` | Reread this project's sessions for what keeps going wrong (`/dream`) or what they teach about one question (`/dream "<topic>"`); a cited report in `_inbox/reports/dreams/`, nothing changed without you |

## The internal commands (invoked by other commands, you usually don't type these)

These are listed for completeness. `/wiki-cycle` invokes them in order; you can also call them directly when debugging.

| Command | What it does |
|---|---|
| `/wiki-discover` | Search the notebook's trusted sources (`_config/feeds.md`, created empty by `/new-wiki` with a `research/` folder) for new content, dedupe, queue candidates for your review |
| `/wiki-triage` | Give each queued source one owner (an intake bucket), and attach each PDF you saved for a page no fetcher could get to the ticket waiting for it |
| `/wiki-list` | Manage the `_inbox/pending/` queue |
| `/wiki-lint` | Mechanical lint (broken links, orphans, frontmatter, and the body checks that mirror the ingest gate — TL;DR, Related links, tags, stubs, unquoted numbers) and optionally semantic lint |
| `/wiki-claims` | Extract claims from entries, find contradictions |
| `/wiki-refresh` | Scan for stale entries (`review_after` date passed) |
| `/wiki-report` | Generate the morning report from a cycle run |
| `/wiki` | Browse the wiki — show the current `_INDEX.md` |

## Daily rhythm

**For the `project/` half (what you build):**
1. Start a session — at startup and after `/clear` the SessionStart hook lists the resume files (`sessions/active-context.md`, then `sessions/<persona>/handoff.md`, `tasks/ORDER.md` and the NOW card, each if present) and the session reads them before its first reply; the Resuming section in CLAUDE.md is the fallback where no hook is installed; the `_MAP.md` is always-loaded via CLAUDE.md
2. Code + decide + investigate
3. `/wrap-up` at end — distills the session
4. Accept wrap-up's promote offer, or run `/wiki-promote --review` later for anything left staged

**For the `research/` half (what you ingest):**
1. If Drive ingest is enabled, drop URLs into Drive (`__FOR CLAUDE/<project-slug>/`) throughout the day
2. Or `/wiki-update <url>` for one-offs
3. `/wiki-cycle` once a day/week — discovers, ingests, lints; then `/wiki-promote --review` for what it staged
4. `/wiki-search "<query>"` whenever you need to look something up

## See also (deeper docs per command)

- [`user-guide`](./user-guide.md) — the whole system on one page: how an entry gets in, the cycle, where everything lives
- [`getting-started`](./getting-started.md) — your first hour with a freshly-scaffolded project
- [`wiki-update`](./skills/wiki-update.md) — `/wiki-update` in depth (direct vs staged, the gate, dedup)
- [`wiki-cycle`](./skills/wiki-cycle.md) — `/wiki-cycle` orchestrator + mode flags
- [`wrap-up`](./skills/wrap-up.md) — `/wrap-up` categories + safety
- [`task-list`](./skills/task-list.md) — `/task-list`: the cards, the order and NOW, the backlog, the two rules, what it runs for each phrase
- [`wiki-search`](./skills/wiki-search.md) — `/wiki-search` ranking model
- [`drive-setup`](./drive-setup.md) — Google Drive OAuth one-time setup
- [`install`](./install.md) — installing the framework on a fresh machine

## Review-page files

- `new-wiki.py --phase docs --overwrite-local <file>` — take the shipped copy of one review-page file over one you edited.
- `new-wiki.py --phase docs --save-shipped <file>` — write the shipped copy beside one you edited, as `<name>.shipped.<ext>`. The refresh prints both commands under each file it kept; [`install`](./install.md) says how they work.

## Where to ask the agent for help

You can always ask in plain English. The agent has this file loaded (CLAUDE.md imports it) and reads the other pages in this folder when a question needs them. Try things like:

- "How do I add a single URL to the wiki?"
- "Show me what's in the wiki"
- "What's the difference between `/wiki-cycle` and `/wiki-update`?"
- "How do I look up prior decisions?"

The agent will route to the right command + walk you through it.
