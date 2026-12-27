---
title: "User guide — llm-wiki"
type: how-to
pack: llm-wiki
installed_by: install-wiki
date: 2026-09-25
---

# llm-wiki — user guide

> ⚠️ **Framework-managed file.** This is shipped by the LLM-wiki installer and may be overwritten when you refresh the framework. **Don't hand-edit.** It lives once, in the global toolset, for every project; to change it, change the framework.

The one page to read to know how this system works: what it is, the commands you type, how an entry gets into the wiki, what the research cycle does, and where everything lives. The other pages in this folder go deeper: [`commands.md`](./commands.md) is the full command reference, [`getting-started.md`](./getting-started.md) your first hour, and `skills/<name>.md` one page per skill.

## What llm-wiki is

A knowledge wiki that an AI agent maintains for a project, built from two kinds of material:

- **What you build** (`wiki/project/`): decisions, patterns and bugs from your own working sessions, written by `/wrap-up` at the end of each one, which also keeps the living design pages in `project/architecture/` current.
- **What you read** (`wiki/research/`): articles, papers, videos, repositories and posts, ingested from their full text by `/wiki-update` and `/wiki-cycle`, with a raw copy of every source kept beside the wiki.

It is plain Markdown under git. Every entry carries the same frontmatter (tier, confidence, dates, source), a mechanical gate refuses an entry that is missing its structure, nothing an agent writes counts as verified until a person says so, and a hybrid search reads the whole thing back when a question comes up.

## The commands you type

| Command | What it does |
|---|---|
| `/new-wiki` | Start a project, or add a wiki to an existing one: checks the tooling, asks a few questions, scaffolds the wiki (with a `research/` folder, also the empty trusted-sources page discovery reads). |
| `/wiki-update <url>` | Ingest one source now: fetch it in full, write the entry, then file it or stage it by the notebook's `confirm_before_promote` (`--staged` / `--direct` for one run). Two or more URLs are queued for the cycle instead. |
| `/wiki-cycle` | The research cycle: gather, triage, ingest, check, lint, report. `--full` adds the deeper passes. |
| `/wiki-search "<query>"` | Hybrid search (keyword + meaning + reranking) across the wiki. |
| `/wrap-up` | End of a session: the journal, the resume files, and the session's durable entries, staged and offered for promotion; any skill suggestions in the box are put to you. |
| `/task-list` | The project's task list: one card per task, worked in a set order (NOW is the first not done), and a Backlog for tasks set aside (each keeps its owner); a card holds the task's details, steps and a dated log, shown on request ("details on 25"), with each card's steps done/total in the list; "tick step A2 on 12" and "add a step to 12: …" change the steps; "make 5 a part of 3" makes one card a part of a bigger one, and the list shows the parts; plain speech works too ("add a task …", "mark 3 done", "put 5 first", "move 5 to the backlog"). |
| `/wiki-promote` | Review staged entries and move the ones you approve into `wiki/`. |
| `/wiki-verify` | Mark an entry verified. Entries never certify themselves. |
| `/wiki-rollback` | Walk an entry back to its last verified version. |

The rest (`/wiki-discover`, `/wiki-triage`, `/wiki-lint`, `/wiki-claims`, `/wiki-refresh`, `/wiki-report`, `/wiki-list`, `/wiki`) are steps the cycle runs for you; you can call any of them directly. [`commands.md`](./commands.md) lists them all.

## How an entry gets into the wiki

1. **Written from the full source.** The agent saves the source verbatim to `raw/`, checks it is not a copy of one the wiki already holds under another link (the same file, or nearly the same text), then reads the whole article, transcript, PDF or repository and writes an entry: a TL;DR, the body, a Related section linking other entries, a footer naming the source.
2. **Gated by a script.** Before anything is written, `wiki-update.py` checks the draft mechanically. It refuses to file an entry with no TL;DR, fewer than two Related links, or its sections out of order; the agent fixes the draft and tries again. It warns on the rest: fewer than three tags, a short entry not tagged `stub`, a figure paraphrased instead of quoted, a `>` quote not found word for word in the raw. A quote the agent read off an image (a slide, a screenshot) is written into the raw first and listed on its own line, so you know to compare it with the image. A fix made after filing is re-checked with `--regate`.
3. **Staged or filed: one setting, `confirm_before_promote`.** When it is `true` (the default), every new entry waits in `_inbox/proposed/` for your yes: `/wiki-update` and `/wrap-up` ask on the spot, and a cycle's entries wait for `/wiki-promote`. When it is `false`, entries go into `wiki/` without asking (a cycle still holds any the checker flagged). `--staged` or `--direct` overrides it for one run.
4. **Checked.** Every entry is read against its source by a second agent, the `wiki-checker`, before it can be promoted.
5. **Linked in.** Promotion resolves the links, adds a backlink to every page the entry links to, regenerates the indexes and the map, and brings the search index up to date, so the new entry is findable at once.
6. **Verified by a person.** An entry starts `unverified`; `/wiki-verify` records who checked it and when.

## The research cycle

`/wiki-cycle` runs the research half end to end. A quick run (the default):

```
gather ──► your review ──► triage ──► ingest ──► checker ──► lint + links ──► report ──► commit
(Drive,    (approve the    (one owner  (index      (long        (backlinks,
 feeds,     recommended)    per source; rebuilt,   transcripts) indexes, map)
 email)                     your saved  up to 4
                            PDFs)       workers,
                                        staged)
```

A run that ingested something also builds a [review page](#building-a-review-page) of what it read, published privately, with its link in the report; say "go through the ingest review", then or later, to talk it through one source at a time.

Every run that ingests also synthesises: the research entries promoted since the last synthesis you answered are read against your best-practices pages, and the changes it proposes wait for your approval.

`--full` adds a semantic lint of what is new, fixes, promotion of the staged entries, contradiction hunting across claims, and a scan for stale entries. Run it weekly, or after a big batch.

You have **two checkpoints**: after discovery and email, the session marks every find *recommend* or *skip* with a reason, and the run pauses for you to say "approve recommended" or adjust (a tier-4 source is never approved for you); and the next morning, `/wiki-report` summarises the run and `/wiki-promote --review` walks what it staged. Changes to your best-practices pages are applied only with your approval.

| Mode | Runs |
|---|---|
| _(none)_ / `--quick` | The quick run above. |
| `--full` | Everything. |
| `--ingest-only` | Triage and ingest what is already queued; no gathering. |
| `--discover-only` | Gather and write the checklist, then stop. |
| `--prompt-for-urls` | You paste URLs; they are ingested. |
| `--lint-only [--semantic]` | The mechanical lint (plus the semantic pass), then its report and its commit. |
| `--claims-only` · `--refresh-only` · `--report-only` | One step on its own. |

Modifiers: `<notebook>` (another registered notebook), `--direct` (file into `wiki/` as the workers go, overriding `confirm_before_promote` for that run), `--no-confirm-discovery` (no discovery pause, for unattended runs; email still waits for you), `--resume <cycle_id>`, `--since <hours>`, `--all-topics`, `--lint-all`. The [`wiki-cycle`](./skills/wiki-cycle.md) page has each step and when it skips itself.

## Common workflows

**"I just read something worth keeping."**
```
/wiki-update https://example.com/article
```

**"I collected links all day."** Paste them all into one `/wiki-update` (they are queued), drop them in your Drive folder if Drive ingest is on, then:
```
/wiki-cycle --ingest-only
```

**"The report says a page needs saving as PDF."** A page no fetcher can get (a paywall, a login, a site that blocks it) is never copied out of your browser. The report's **⚠️ Needs you** section lists it with its link and the folder to save it into, as a full path you can paste into Chrome's Save dialog (usually the notebook's `_inbox\intake\llm-wiki\`). Open it in Chrome, Print → Save as PDF into that folder; the next cycle attaches the PDF to the ticket waiting for it, by its title, and files it with its full text. A PDF it cannot match is listed for you, never guessed.

**"I filed newsletters under my wiki label."** With email on (the [Drive and Gmail setup](./drive-setup.md) page), a quick run or `--discover-only` reads the label, recommends what is worth ingesting, and moves the handled emails to the done label, marked read:
```
/wiki-cycle --discover-only
```

**"Find new material from sources I trust."** List them in `_config/feeds.md` (or ask the agent to add them), then:
```
/wiki-cycle --discover-only
```

**"Weekly deep pass."**
```
/wiki-cycle --full
```

**"What does the wiki say about X?"**
```
/wiki-search "<terms>"
```

**"I'm done for the day."**
```
/wrap-up
```
It files what the session decided and learned, updates the resume files the next session reads at startup, and (if the project's setting says so) commits and pushes.

## Where everything lives

A notebook (in a notebooks vault, or `<project>/llm-wiki/` for a wiki kept inside the project):

```
<notebook>/
├── README.md                     what this notebook covers
├── _INDEX.md                     generated: every entry, by folder
├── _config/feeds.md              the trusted sources discovery searches (with research/; you fill it)
├── _signals/<slug>.json          truth-status sidecars (/wiki-verify, /wiki-rollback)
├── raw/                          the sources, as fetched (see Rules the layout keeps)
├── _inbox/                       work in progress
│   ├── pending/                  queued sources; _pending-list.md is the view
│   ├── intake/<bucket>/          sources triaged to one reader; README.md lists the buckets
│   ├── done/                     ingested tickets; the ledger dedup reads (never prune)
│   ├── failed/                   tickets that failed, with the reason
│   ├── proposed/                 staged entries awaiting /wiki-promote   (only while it has some)
│   ├── rejected/                 entries declined at promotion           (only while it has some)
│   ├── discovered/               discovery checklists                    (only while it has some)
│   ├── skill-suggestions/        notes on a skill that got in the way; /wrap-up asks what to do with each; a sent one waits for its skill's owner to collect it; archive/ keeps the dropped ones
│   └── reports/                  every generated report; one folder per cycle run
└── wiki/
    ├── HOME.md                   the landing page
    ├── _MAP.md                   generated: the compressed map the agent always loads
    ├── best-practices/local/     your own changes to the framework docs; its README says how it works (the global toolset's also holds the four review-page files)
    ├── project/                  what you build: decisions, patterns, bugs, architecture, …
    ├── research/<folder>/        what you read, one folder per subject
    ├── tasks/                    task cards, one per task, and ORDER.md   (from the first task added)
    └── sessions/                 the agent's working memory
        ├── active-context.md     the resume pointer
        └── <persona>/            handoff.md and <YYYY-MM>/ journals
```

A notebook has only the halves it was created with (`project/`, `research/`, or neither); the other can be added any time.

The usage docs (this page and the others in `how-to/`) and the framework-contract docs are not in any notebook: they live once, in the **global toolset**, a notebook named `global-toolset` that the global install keeps current. Each project's `CLAUDE.md` imports `commands.md` from there, and the skills read the framework docs there.

## Rules the layout keeps

- **`raw/` is a log of what was read.** What may change in a raw file, and the one case where the pipeline does it (a GitHub repo's raw is trimmed once its entry is filed), is written once, in the authoring best practices (principle 3, in `wiki/best-practices/framework/`).
- **Links are written by bare file name** (`[x](some-entry.md)`); the scripts turn them into the right relative paths on promotion.
- **Generated files are never hand-edited:** `_INDEX.md`, `_MAP.md`, the per-folder `_INDEX.md` files, and the `BACKLINKS-AUTO` block at the end of an entry. A file starting with `_` is a view, not an item.
- **An empty `_inbox/` folder is removed.** `proposed/`, `rejected/` and `discovered/` exist only while they hold something, so the listing alone shows what awaits you.
- **A source waits in `pending/`, is triaged into an `intake/` bucket, and moves to `done/` once ingested.** `done/` is what stops a source being ingested twice.
- **A page nothing links to** is an orphan, unless its frontmatter declares `standalone: "<reason>"` (the landing page does).
- **`sessions/` is working memory, not curated content.** `/wrap-up` writes it; the lint and the indexes skip it, and search still finds it. Task cards (`tasks/`) are skipped too, search included; the lint checks them against their own rules instead.
- **The global toolset is framework-managed:** its `how-to/` pages and `wiki/best-practices/framework/` docs are refreshed from the framework, and a local edit is overwritten. Ask for the change in the framework instead, or put your own change in a `best-practices/local/` folder (see [The framework contracts](#the-framework-contracts)). The four review-page files in the toolset's `local/` are the exception: they are yours once created (see [Building a review page](#building-a-review-page)).

## The ideas it is built on

llm-wiki follows Chappy Asel's [self-improving AI stack](https://x.com/chappyasel/status/2041166770472644721), five layers deep:

| Layer | What it is | Here |
|---|---|---|
| **L1 — Knowledge base** | Structured Markdown plus an index. | The entries, their frontmatter, `_INDEX.md`, the search. |
| **L2 — Agent memory** | Load a small map always, the detail on demand. | `_MAP.md` always loaded; per-folder `_INDEX.md` when needed; full entries through search. |
| **L3 — Context engineering** | Load just in time; search before reading. | The [tiered context loading](../../wiki/best-practices/framework/tiered-context-loading.md) contract. |
| **L4 — Agent systems** | Skills, routed. | The skills, with `/wiki-cycle` orchestrating the research half. |
| **L5 — Self-improvement** | A read-write loop that compounds. | The cycle, and `/wrap-up` feeding each session's lessons back in. |

## When you're stuck

- **What's in this wiki?** Read `wiki/_MAP.md` (short) or `_INDEX.md` (everything), or type `/wiki`.
- **How do I add something?** `/wiki-update <url>`.
- **How do I find something?** `/wiki-search "<terms>"`.
- **What broke?** `/wiki-cycle --lint-only`.
- **What contradicts what?** `/wiki-cycle --claims-only`.
- **Is anything out of date?** `/wiki-cycle --refresh-only`.
- **What did the last cycle do?** `/wiki-cycle --report-only`.
- **Where did we leave off?** `wiki/sessions/active-context.md`, then your persona's `handoff.md`.
- **What's waiting on me?** The last section of the handoff, **⚠️ WAITING ON YOU**, and of each cycle report, **⚠️ Needs you**. Both always come last, so you can read from the bottom.

Or ask the agent in plain English; it reads these pages when a question needs them.

## The framework contracts

In the global toolset's `wiki/best-practices/framework/`, refreshed with the framework:

- [Wiki frontmatter](../../wiki/best-practices/framework/wiki-frontmatter-best-practices.md): the metadata every entry carries.
- [Wiki authoring](../../wiki/best-practices/framework/wiki-authoring-best-practices.md): how an entry's body is laid out.
- [Tiered context loading](../../wiki/best-practices/framework/tiered-context-loading.md): how an agent consults the wiki.
- [Cycle step return format](../../wiki/best-practices/framework/cycle-step-return-format.md): what each cycle step writes.
- [Memory signals: sidecar vs frontmatter](../../wiki/best-practices/framework/memory-signals-sidecar-vs-frontmatter-pattern.md): where truth-status lives.
- [Search bucket rerank](../../wiki/best-practices/framework/wiki-search-bucket-rerank-spec.md): how search orders results by truth-status.

These docs are replaced on every refresh, so your own changes to them go in a `wiki/best-practices/local/` folder instead: the wiki's own, for that wiki, and the toolset's, for every wiki on the machine. A new wiki starts with that folder and a README in it saying how to use it (the toolset's folder also gets the review-page files); each doc opens with a "Local changes" line saying where its local files are read from.

## Building a review page

The ingest review and the overnight questions page are HTML pages in one layout. The toolset's `wiki/best-practices/local/` holds what builds them, created by the install when missing: `colours.md` (every colour by role, light and dark: the only place the values exist), `review-page.html` (the layout, with a `%C:<role>%` placeholder for each colour), and one template per page, `ingest-review.md` and `overnight-review.md`, each naming the layout and listing what that page fills in. To build the overnight questions page, copy the layout, fill its blanks from the page's template and its colours from `colours.md`.

The ingest review is built by [`/wiki-cycle`](./skills/wiki-cycle.md) itself at the end of a run that ingested something (a script fills the layout from the data the session writes per `ingest-review.md`, and adds the run report), published as a private artifact and discussed row by row when you say "go through the ingest review". The overnight questions page is still filled by hand.

These four files are yours. A refresh replaces a copy only while it is a version the framework shipped; one you changed is kept and named in the summary as `edited, kept: <file>`, with three choices printed under it: take the framework's copy over yours (yours saved as `<file>.bak`), save that copy beside yours as `<stem>.shipped<ext>`, or ignore it. A Claude session that ran the install asks you which, one file at a time, and runs the command for you; [`install`](./install.md) has the commands. If you work on the framework itself, a tweak to your copy shows as `edited, kept` until it is copied into the repo's `seed/best-practices-local/` copy with its fingerprint appended to `shipped-versions.json`; the next refresh then ships it.

## Further reading

- [Karpathy — the LLM wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): the pattern this builds on.
- [Chappy Asel — the self-improving AI stack](https://x.com/chappyasel/status/2041166770472644721): the five layers.
- [Chroma — context rot](https://research.trychroma.com/context-rot): why more tokens is not better recall.
