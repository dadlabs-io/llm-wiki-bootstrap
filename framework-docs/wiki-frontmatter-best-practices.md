---
title: "Wiki Frontmatter — Best Practices & Canonical Field Reference"
date: 2026-04-21
source_url: internal://synthesis/2026-04-21-wiki-frontmatter-best-practices
ingested_by: claude-code
tier: self
confidence: high
framework-contract: true
framework-version: 23
last_reviewed: 2026-10-23
review_after: 2027-01-20
tags: [best-practices, frontmatter, wiki, authoring, self-authored, canonical, spec, icarus-schema]
---

Local changes: `best-practices/local/wiki-frontmatter-best-practices.md` in the wiki you are working in, then the toolset's `local/wiki-frontmatter-best-practices.md`, hold this install's own changes. Read them after this doc; where they differ, the wiki's local file wins, then the toolset's, then this doc.

Practice page: [Wiki Best Practices: Frontmatter and Source Tiers](../../../../agentic-design/wiki/research/wiki/wiki-best-practices-frontmatter-and-tiers.md)

# Wiki Frontmatter — Best Practices & Canonical Field Reference

Single source of truth for what every entry's YAML frontmatter must contain. Enforces principle 9 (dependency tracking) from [wiki-authoring-best-practices.md](./wiki-authoring-best-practices.md). Any deviation from this spec is a gap to close, not a new pattern to accept.

**Scope**: applies to all markdown entries under `wiki/` in any topic. Does **not** apply to `_inbox/`, `_config/`, `raw/`, `answers/`, `README.md`, or `_INDEX.md`.

---

## Required fields (every entry)

| Field | Type | Values / format |
|---|---|---|
| `title` | string | Human-readable title. Quote if it contains `:` or `"` or special YAML chars. |
| `date` | ISO date | `YYYY-MM-DD` — the date the entry was authored / first compiled. Immutable after creation. |
| `source_url` | URL or `internal://...` | Canonical pointer to origin. See [source_url conventions](#source_url-conventions) below. |
| `ingested_by` | enum | One of: `claude-code`, `clawd`, `cli`, `human`. Who compiled the entry. |
| `tier` | int or literal `self` | `1`, `2`, `3`, `4` for external sources (see [tier rubric](#tier-rubric)); literal `self` for self-authored synthesis. |
| `confidence` | enum | `high`, `medium`, `low`. Author's confidence in the entry's claims. |
| `last_reviewed` | ISO date | `YYYY-MM-DD` of the last human or agent re-read. Update when content is verified. |
| `review_after` | ISO date | `YYYY-MM-DD` when the entry should be re-checked. See [review cadence](#review-cadence-default-review_after-offset). |
| `tags` | list | At least 3 tags. Inline `[a, b, c]` or block list form both accepted. |

## Conditional field — `raw_path`

**Required** for entries that compile from an ingested raw source (external URL, paper, video, repo). Points to the raw file under `raw/` (what may change in a raw: [authoring best practices, principle 3](./wiki-authoring-best-practices.md)).

**Omit** for self-authored synthesis entries (tier `self`). Those have `source_url: internal://...` and no raw artifact. The older explicit marker `raw_path: (none — self-authored)` means the same and stays valid, but new entries leave the field out (2026-09-15: the spec, `wiki-update.py --no-raw`, the lint and every writer now agree). **Exception**: a self-authored entry built over artifacts preserved unchanged under `raw/` names them in `raw_path`, so the full record stays one link away and the no-deletion rule covers it. A code-change summary names its run's folder (2026-09-14); a `/wrap-up` entry names the session snapshot it was written from, when one was saved.

| Case | `raw_path` | Example |
|---|---|---|
| External ingest (URL, paper, video) | Required | `raw_path: raw/2026-04-08-llm-wiki.md` |
| Self-authored synthesis | Omit (do not write `null`; the older `(none — self-authored)` marker is still accepted) | — |
| Session-derived entry (`/wrap-up`, tier `self`) with a saved snapshot | The snapshot | `raw_path: raw/sessions/2026-09-15-skill-tests.md` |
| Re-fetched / poisoned raw | Point at newer file; preserve older under a `.poisoned-*` suffix per principle 3 | `raw_path: raw/2026-04-21-foo-clean.txt` |
| Code-change summary (`project/code-changes/`, tier `self`) | The folder holding the run's working files, copied unchanged | `raw_path: raw/code-changes/2026-09-14-house-fetcher/` |

Path is relative to the topic root (the folder containing `_INDEX.md`), **not** the wiki root. Always starts with `raw/`.

## Optional fields

| Field | Purpose | When to include |
|---|---|---|
| `aliases` | list | Alternate titles for search — include when the entry covers something known by multiple names. |
| `origin` | enum | One of: `inline`, `wrap-up`, `wiki-update`, `wiki-cycle`. Which skill/path filed this entry. The agent stamps it, following the CLAUDE.md template (`origin: inline` for an entry it files during a session) and the `/wrap-up` entry template (`origin: wrap-up`); no script writes it. Useful at `/wiki-promote --review` time to spot whether the agent filed it during the session (inline) or batched at session end (wrap-up). Default if omitted: `wiki-update`. |
| `status` | `proposed` \| `superseded` | `proposed` marks an entry staged in `_inbox/proposed/`: `wiki-update.py --staged` writes it, and `wiki-promote` strips the `proposed` line when it moves the entry into the wiki, so a promoted entry never carries it. `superseded` is set by hand alongside `superseded_by` (see that row). |
| `cycle_id` | string | The lint names it, with `origin`, as the place for cycle provenance (never `ingested_by`), but no script, skill, template or agent in this install writes it into an entry: `cycle_id` is the run's id in step files, run folders and `--cycle-id` arguments. Set by hand if wanted; nothing checks it. |
| `superseded_by` | relative path | When an entry is retired in favor of another, point to the successor, with `status: superseded` alongside. Keep both entries per both-sides-stay (principle 4). A retired entry stays on disk but leaves the INDEX, the MAP and search results, and the lint exempts it from the body checks and the orphan list (`is_superseded()` in `_entry_checks.py`, 2026-09-14). The value is a path (or a bare slug), never a note: any value retires the entry, so "(none yet)" hides a live entry. The successor names the retired entry back, a link or its slug, so each leads to the other (lint, 2026-10-14). |
| `describes` | relative path, optionally `<path>@<commit>` | The code this entry describes — a file or folder in the project's repo, optionally pinned to the commit it was read at (`bootstrap/scripts/wiki-promote.py@1f90bf4`). Only for a `project/` entry about code: a component, a script's behaviour, an architecture rule enforced in code. It gives staleness a **content trigger**: when that file moves on, the entry is flagged for re-reading without waiting for `review_after`. Calendar review still applies — the two signals catch different failures, see [review cadence](#review-cadence-default-review_after-offset). The path is relative to the project's repo: the notebook's `project_root` in the registry (`linked-notebooks.json`), or the folder above `llm-wiki/` for a wiki inside its project. Omit it on every entry that does not describe code; a missing `describes` is never a lint error. (added 2026-09-16; checked by the lint since 2026-09-17) |
| `kind` | `living` \| `history` \| `source` \| `working` | The page's kind (authoring principle 13). Each folder has a default: `project/architecture/` is `living`; `project/decisions/`, `code-changes/`, `troubleshooting/` and `sessions/` journals are `history`; `research/` is `source`; handoff, active context and task cards are `working`. Write it on every living page (`kind: living`, so lint, wrap-up and search can tell living pages apart wherever they sit) and on any page outside its folder's default. The lint's "Design Pages Behind Their Notes" check reads it: a `kind: living` page anywhere is checked; a page in `project/architecture/` or `project/components/` marked `kind: history` is not. (added 2026-10-19; replaces the one-day `keep_current: true` flag) |
| `standalone` | quoted string: the reason | A page that no other page is meant to link to — the wiki's `HOME.md`, a hub — says so in its own frontmatter: `standalone: "the landing page: reading starts here"`. The lint then leaves it off the orphan list and lists it apart with the reason, and the cycle counts a run clean only at zero orphans. The reason is required: a blank value, `true` or `yes` is not honoured, and the page stays an orphan with a note. It is the one way to exempt a page; there is no built-in list. (added 2026-09-24) |
| `hub_tag` | one tag | A hub page, one that gathers a topic from across folders (agentic-design's Obsidian hub collects every entry tagged `obsidian`, wherever it is filed), names the tag it collects: `hub_tag: obsidian`. Every live entry carrying that tag belongs on the hub; the lint lists the ones it does not link yet, and `/wiki-cycle` adds a line for each after an ingest. A folder's `_INDEX.md` is not a hub: a script already lists every entry in its own folder. (added 2026-10-23, task #204) |
| `source_completeness` | `preview` \| `summary` | The entry was filed from a raw that holds only part of its source: the raw's own frontmatter says `completeness: preview` (the opening only: an X Article or long post, a paywalled page) or `summary` (a description in place of the source). A raw with no `completeness:`, or `full`, is the whole source. `wiki-update.py` refuses to file from a partial raw and writes this field only when the user said to file it anyway (`--partial-source '<why>'`), so the entry never reads as covering the whole source. Never written by hand. (added 2026-10-11, task #96) |
| `recall_count` | int | Reserved for future memory-signal tracking (principle 10 federation, memory architecture). Do not write manually yet. See [memory-signals-sidecar-vs-frontmatter-pattern.md](./memory-signals-sidecar-vs-frontmatter-pattern.md) — the sidecar pattern is the production-bound implementation route; this field is the frontmatter mirror for entries where the signal is editorially-set, not telemetry-derived. |
| `access_count` | int | Same as above — reserved. |

## Optional fields — truth-status and lineage (icarus schema)

Adopted from the icarus-memory-infra schema *(agentic-design :: wiki/research/active/icarus-memory-infra-esaradev-2026.md)* (MIT-licensed vocabulary lift; we do not take icarus as a runtime dependency — see icarus-integration-plan.md *(llm-wiki-bootstrap :: wiki/project/decisions/icarus-integration-plan-2026-05-21.md)* §1). These five fields layer truth-status and forward/backward lineage onto entries; they are **optional** at the schema level but have **write-time invariants** when used.

| Field | Type | Values / format | Purpose |
|---|---|---|---|
| `verified` | enum | `unverified` (default) \| `verified` \| `temporal` \| `contradicted` \| `rolled_back` | Truth-status. Default `unverified` when omitted. Production retrieval ranks `verified` highest, then `unverified`, then `temporal` (was correct as-of-a-past-date), then `contradicted` lowest, `rolled_back` excluded by default. The `temporal` value splits off "still correct but stale by date" from "was wrong" (cycle 2026-05-24-01 refinement, TDS Alexander 3-time-problems framing). |
| `revises` | slug | Relative path to the older entry this one revises | Backward lineage. Used by rollback walks to reach the verified ancestor. |
| `review_of` | slug | Relative path to the entry this one audits / re-evaluates | Forward lineage for `type: review` entries — the audited target. |
| `contradicted_by` | slug | Relative path to the newer entry that contradicts this one | Set on the older side of a contradiction pair. **Required iff `verified='contradicted'`.** |
| `synthesis_of` | list of slugs | Relative paths to the research entries this project entry distills | ACL lineage from project → research synthesis. When a `project/` entry draws claims from one or more `research/` entries, list them here so ACL-aware retrieval can detect distillation chains and propagate access constraints (e.g., NDA-bound, customer-private). Cycle 2026-05-24-01 refinement (Databricks Lakebase). |
| `type` | enum | `decision` \| `observation` \| `attempt` \| `rollback` \| `review` | Entry kind. Default: not set (treated as a regular entry). |

### Write-time invariants

These must be checked at write time (during ingest / promote / hand-edit), not retrieval time. The `wiki-lint-mechanical.py` script enforces them with `--strict` mode failing CI:

1. **No self-certification** — `verified: verified` cannot be set on the initial write of an entry. Only a separate verify step (e.g., `/wiki-verify <slug>`) can set it. This prevents an entry from asserting its own truth.
2. **Contradiction needs a target** — if `verified: contradicted`, then `contradicted_by:` must be present and must point at an existing entry.
3. **Rollback needs an ancestor** — if `type: rollback`, then `revises:` must be present and point at an existing entry (the verified ancestor it restores).
4. **Review needs a target** — if `type: review`, then `review_of:` must be present and point at an existing entry (the audited target).
5. **Reference integrity** — `revises`, `review_of`, `contradicted_by`, and every entry in `synthesis_of` (when present) must each resolve to a real file under `wiki/`.

---

## Value conventions

### source_url conventions

- **External URL**: full `https://...` URL of the canonical source.
- **Self-authored synthesis**: `internal://synthesis/<YYYY-MM-DD>-<slug>`
- **Self-authored session doc**: `internal://session/<YYYY-MM-DD>-<slug>`
- **Self-authored plan / implementation**: `internal://plan/<YYYY-MM-DD>-<slug>`
- **Self-authored spec** (this doc): `internal://synthesis/<YYYY-MM-DD>-<slug>`

### tier rubric

From [wiki-authoring-best-practices.md principle 7](./wiki-authoring-best-practices.md):

| Tier | Value | Source type |
|---|---|---|
| 1 | `1` | Peer-reviewed / primary — papers, arXiv preprints included (see below), official spec docs, source code |
| 2 | `2` | Established documentation — vendor/framework docs, official blog posts that pass the vendor-post rule below |
| 3 | `3` | Reputable expert / first-hand — founder posts, expert blogs, conf talks, journalism (KDnuggets, VentureBeat, Karpathy gists, Simon Willison, Hamel Husain, Lance Martin); a named practitioner's first-hand post on any platform; a single-maintainer repository that works and is documented (see below) |
| 4 | `4` | Community / unverified — Reddit and forum threads, anonymous gists, unsourced or SEO posts, vendor marketing, retellings of someone else's work, early or unverifiable repositories — **never auto-ingest**, human review only |
| self | `self` | Self-authored synthesis, plans, specs, session notes |

When unsure between two adjacent tiers, prefer the LOWER tier (more conservative). Tiers 1–3 are auto-ingestible; tier 4 always queues for human approval.

**A research paper on arXiv is tier 1, reviewed or not** (Mark, 2026-10-11: "we're talking about scientific documents"). A position or workshop paper is still a paper. That a preprint is unreviewed, or rests on a small or synthetic study, lowers the entry's `confidence`, never its tier, and the entry says why. (Cycle 2026-10-11-01 filed 23 arXiv papers at tier 1 and one, an opinion paper, at tier 2: the rubric did not say.)

#### Posts and individual repositories: tier the author and the evidence, not the platform (2026-09-23)

Where a source is hosted says little about it: Medium carries both an engineer's measured account of their own system and an SEO listicle, and GitHub carries both a code-verified survey and a weekend experiment. Until 2026-09-23 this table put "Medium" and "an individual's repository" in tier 4 wholesale, and one cycle's triage and the session that filed the same items tiered similar repositories 2, 3 and 4. The rule:

| Source | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|
| **A post** — Medium, Substack, X long-form, a personal or company dev blog | — (an official vendor post is tier 2 or tier 4 by the rule under this table) | A named practitioner writing first-hand: their own system, their own measured results, or an author with a track record in this wiki | Anonymous or unsourced; SEO or listicle; vendor marketing for its own product; a retelling of someone else's work (tier it by the original — ingest the original where you can) |
| **An individual's GitHub repository** | Adopted: several maintainers or an organisation, tagged releases, evidence of outside use | One maintainer, a working and documented project; to judge it, read at least the README and sanity-check the main code (not all of a big repo); if unsure, check size or that the main functions work; else ask the user | Early, unreleased, or unverifiable (a README with nothing behind it) |

An official vendor post with something checkable behind it (code, docs, a public benchmark) is tier 2; one that is pitch alone is tier 4.
Checkable means the post gives some evidence for its claims that you could open and test them against: code you can run, docs that describe the feature as claimed, or a benchmark with its numbers and method published. A claim like "30% faster" with nothing behind it is pitch, and so is a link only to a product page, a pricing page or a sign-up.

How deeply **we** read a source raises our `confidence`, never its tier: tier describes the source, confidence our entry. A retelling keeps its author's figures `sourced` via the author (authoring best practices, principle 5).

**Restatement rule (2026-08-01; template synced to v3 on 2026-09-02).** This table is the only place the tier rubric is defined, and the confidence scale below is the only place confidence is defined. Folder READMEs, `_INDEX` files, eval rubrics, skill definitions and entry bodies **link here; they do not restate it.** A paraphrase cannot be lint-checked, ages independently of the thing it paraphrases, and — where it also claims to be "the same as elsewhere" — actively deters verification. The same rule applies to any rule in this document. If a folder needs a rubric this table does not support, that is a gap to close here, not a local variant to publish there. (Why it matters: on 2026-09-02 the `wiki-update` skill's own paraphrase of the confidence scale had drifted from this table and an ingest had to guess which won. Precedence is now stated in the project CLAUDE.md: framework-contract docs first.)

### confidence scale

- `high` — claims are well-sourced, recently verified, from tier 1-2 sources
- `medium` — tier 3 source, older entry, or synthesis with some inference
- `low` — tier 4, speculative, or flagged for re-review

### review cadence (default `review_after` offset)

| Content type | Default offset |
|---|---|
| Peer-reviewed / primary (tier 1) | +1 month |
| Established documentation (tier 2) | +2 months |
| Reputable expert / first-hand (tier 3) | +2 months |
| Community / blog / forum (tier 4) | +3 months |
| Self-authored (spec, best practice, decision, session note, plan) | +3 months |

The cadence follows importance, not source stability (revised 2026-09-13; the earlier table ran the other way, +12 months for tier 1 down to +3 for tier 4). A tier-1 entry carries the most weight, so it is re-checked most often — has it been superseded, does the wiki still agree with it. Three months is the floor. Refresh is one monthly pass (`/wiki-refresh`), so the offsets set the size of that batch rather than a daily load. `wiki-update.py` writes these offsets from `--tier`; the lint's backfill hint quotes the same numbers.

Author can override — these are defaults, not hard rules. Shorter cadence is fine for fast-moving topics. `review_after` stays an explicit field rather than being derived from `last_reviewed` + tier: it can be overridden per entry, the refresh scan and lint stay a plain date comparison, and a later change to this table does not silently move existing entries. Whoever bumps `last_reviewed` bumps `review_after` with it.

#### Content-triggered staleness, alongside the calendar (added 2026-09-16)

A date is the wrong instrument for one common failure and the only instrument for another, so the framework keeps **both** signals and neither replaces the other:

| Signal | Catches | Misses |
|---|---|---|
| `review_after` (calendar) | The entry the world moved past: a vendor changed, a better approach appeared, our own thinking shifted. Nothing in our repo has to change for the entry to go wrong. | Code that changed the day after the entry was written: the entry looks fresh for the rest of its cadence. |
| `describes` (content) | The `project/` entry whose subject changed in the repo — the component was rewritten, the flag renamed, the guard removed. | Everything that is not our code, which is most of the wiki. |

So: `review_after` stays mandatory on every entry and is the floor. `describes` is optional, is only for `project/` entries about code, and adds an earlier trigger on those. An entry carrying both is re-read when *either* fires.

What the flag means is "the code this describes has changed — re-read the entry", **not** "this entry is wrong". A rename or a move fires it just as a rewrite does, so the lint reports it as a prompt to check, the reader confirms or corrects the entry, and bumping `last_reviewed` (with a fresh commit in `describes`) clears it.

**Enforcement: `wiki-lint-mechanical.py`, section "Code Drift" (2026-09-17), warn-only even with `--strict`.** Where the path resolves: the registry entry's `project_root` (relative to the registry file, like `root`; `/new-wiki` writes it for a vault notebook with a project folder), or the folder above an in-project `llm-wiki/`. There is no guessing: a vault notebook without `project_root` has no repo. The lint sorts each `describes` into one of three lists:

- **Changed** — with a pinned commit, the path differs between that commit and the working tree (so an uncommitted edit counts); with a bare path, a commit touched it after the end of the `last_reviewed` day (else `date`), or it has uncommitted edits. The day the entry was read is trusted, so pin a commit when precision matters.
- **Invalid** — the field itself is wrong: an absolute path, a path outside the repo, a path that no longer exists (moved or deleted, which is drift too), an unknown commit, or `describes` on an entry outside `project/`.
- **Not checked** — no repo to compare against (no `project_root`, or the folder is not a git repo). Listed by name, never counted as clean.

---

## Examples

### External ingest (tier 1 — peer-reviewed paper)

```yaml
---
title: A-MEM — Agentic Memory for LLM Agents (Xu et al., 2025)
date: 2026-04-11
source_url: https://arxiv.org/abs/2502.12110
raw_path: raw/2026-04-13-2502-12110-a-mem-agentic-memory-for-llm-agents.md
ingested_by: claude-code
tier: 1
confidence: high
last_reviewed: 2026-04-11
review_after: 2026-05-11
tags: [a-mem, memory, arxiv, agentic, peer-reviewed, zettelkasten, neurips]
---
```

### External ingest (tier 2 — practitioner video)

```yaml
---
title: "Architecting Agent Memory — Richmond Alake, MongoDB"
date: 2026-04-18
source_url: https://www.youtube.com/watch?v=W2HVdB4Jbjs
raw_path: raw/richmond-architecting-W2HVdB4Jbjs-clean.txt
ingested_by: claude-code
tier: 2
confidence: high
last_reviewed: 2026-04-18
review_after: 2026-06-18
tags: [agent-memory, mongodb, richmond-alake, memorizz, ai-engineer, video]
---
```

### Self-authored synthesis

```yaml
---
title: LLM Wiki Authoring — Best Practices
date: 2026-04-18
source_url: internal://synthesis/2026-04-18-wiki-authoring-best-practices
ingested_by: claude-code
tier: self
confidence: high
last_reviewed: 2026-04-18
review_after: 2026-07-18
tags: [best-practices, wiki, knowledge-base, self-authored, synthesis]
---
```

Note: no `raw_path`.

### Self-authored implementation plan

```yaml
---
title: "agentmemory Setup — Session Memory Implementation Plan"
date: 2026-04-10
source_url: internal://plan/2026-04-10-agentmemory-setup
ingested_by: claude-code
tier: self
confidence: medium
last_reviewed: 2026-04-10
review_after: 2026-07-10
tags: [implementation, agentmemory, session-memory, mcp, self-authored]
---
```

---

## When to update frontmatter

- **On creation**: fill all required fields. Non-negotiable.
- **On re-read / verification**: bump `last_reviewed` to today's date; push `review_after` forward by the default offset for that content type.
- **On content edit**: bump `last_reviewed` if the edit reflects new verification; leave untouched if it's a typo fix or cross-ref update.
- **On raw source re-fetch**: update `raw_path` to point at the new file; preserve the old raw under `.poisoned-<date>` suffix per principle 3 (immutability).
- **On retirement**: add `superseded_by: <path>` and `status: superseded`; do not delete the entry (principle 4 both-sides-stay + memory principle "no deletion, only forgetting"). Fold anything only the retired copy says into the successor first, point curated links elsewhere in the wiki at the successor, and give the successor one link back to the retired entry (for example "Replaces [old title](old-slug.md)"). A duplicate (the same source filed twice) is retired this way; a later snapshot of an evolving source is not a duplicate — link the two with `revises:` and keep both.

## Lint enforcement

Mechanical checks `/wiki-lint` performs (or should perform):

**Loadability (2026-09-08, `_entry_checks.check_frontmatter_loadable()`)** — checked on the RAW block, before any field check, because an unparseable block makes a YAML loader drop *every* field:
- a top-level plain (unquoted) value containing `: ` or ending in `:` — error `frontmatter-unquoted-scalar`
- a top-level plain value starting with a YAML indicator (`* & ! % @` or a backtick) — error `frontmatter-reserved-indicator`
- a top-level plain value containing ` #` — warning `description-comment-truncates` (YAML starts a comment; the value is silently cut)
- anything else PyYAML rejects, when PyYAML is installed — error `frontmatter-yaml-parse`
The same check runs over the installed `~/.claude/skills/*/SKILL.md` and `~/.claude/agents/*.md`, and the installer refuses to install a skill or agent that fails it (the loader would list the skill by its H1 and never trigger it by description — four shipped skills were in that state until this date). Fix: double-quote the value, escape inner `"`.

**Core schema checks:**
- All required fields present
- `date`, `last_reviewed`, `review_after` are valid ISO dates
- `tier` is `1`, `2`, `3`, `4`, or `self`
- `confidence` is one of the three enum values
- `raw_path` exists on disk (if present)
- `raw_path` is required iff `tier != self` (a `self` entry carries one only for artifacts preserved under `raw/`, e.g. a code-change summary's folder)
- `source_url` is either `http(s)://...` or `internal://...`
- `ingested_by` is one of the known values
- `tags` has length ≥ 3
- no orphans: a page no other page links to gets a link, or declares `standalone: "<reason>"` and is listed apart (2026-09-24)

**Body checks (2026-09-02, `_entry_checks.py`)** — the mechanical half of the eval rubric, shared verbatim between `wiki-update.py` (hard pre-write gate: refuses to file on an error unless `--no-gate '<reason>'`) and `wiki-lint-mechanical.py` (warn-only backlog view over existing entries):
- `## TL;DR` section present (a bold `**TL;DR**` lead also counts) — error
- `## Related …` section with ≥ 2 links to wiki entries — error (warning when `tier: self`)
- `tags` ≥ 3 — warning
- fewer than 30 non-blank body lines AND fewer than 300 words, with no `stub` tag — warning
- numeric claims in prose outside a `>` blockquote — warning (numbers are quoted and attributed, never paraphrased). Not on a `kind: living` page: its figures describe our own system, not an outside source (2026-10-22)
- each quote on a `>` line is compared with the text of `raw_path` (2026-09-23), with any piece under four words skipped. A double-quoted span is checked on its own, and a `>` line with none is checked whole, minus a trailing ` — attribution`. The comparison ignores case, punctuation, line breaks, HTML entities, transcript timestamps, speech fillers, and a PDF page's `## Page N (...)` heading with the bare page number beside it (so a quote across a page break is not reported). `...`, `…` and a `[bracketed insertion]` split a quote into pieces that must appear in the raw in that order. A piece gets a warning when it is **worded differently** (one end matches, the rest does not), **not found** (a wrong quote, or a raw that lacks the passage), or **out of order**. Callouts (`> [!note]`), a forward pointer (a `>` line opening with a bold label and a link to a wiki page, such as `> **Current design:** [60 Members](../architecture/60-members.md)`; 2026-10-22), fenced code and raws with no text (PDF, image) are not checked. The fix is the source's exact words, or the line moved out of `>` as paraphrase.
Exempt: wiki-root hub pages, `_`-prefixed system files, `framework-contract: true` docs, `type: rollback|review` entries.

**Icarus schema checks** (default WARN; `--strict` flips to error / non-zero exit):
- `verified` (when present) is one of `unverified` \| `verified` \| `temporal` \| `contradicted` \| `rolled_back`
- `type` (when present) is one of `decision` \| `observation` \| `attempt` \| `rollback` \| `review`
- `verified: verified` is NOT set on initial write (reject — only `/wiki-verify` can flip this)
- `verified: contradicted` requires `contradicted_by:` field present
- `type: rollback` requires `revises:` field present
- `type: review` requires `review_of:` field present
- `revises`, `review_of`, `contradicted_by`, and every entry in `synthesis_of` (when present) point at existing files under `wiki/`

**Retirement links and renamed terms (2026-10-14, warn-only even with `--strict`):**
- every `superseded_by` resolves to an entry (a path relative to the entry, or a bare slug anywhere in the wiki); a parenthetical note is flagged as not a path
- that successor names the retired entry back (its file name appears in the successor, as a link or the slug)
- a renamed term is not left in our own pages. The notebook keeps `_config/renamed-terms.md` (beside `wiki/`), a table with one row per old name, so several old names can map to one new name: `| Old name | New name | Since | Note |`. The lint looks for each old name as a whole word in any case, in pages with `tier: self` or under `project/`, decision entries excepted (they record the names in use at the time); frontmatter, fenced code, `>` quotes and link targets are not read, inline code is (a backticked file or command name is where an old name usually lingers). Whoever renames a term adds its row. No table, no check (the report says so).

**Hubs behind their tag (2026-10-23, warn-only):** for each page declaring `hub_tag`, every live entry carrying that tag (a retired one excepted) that the hub does not link is listed under the hub.

Entries failing any check get listed in the next lint report for manual fix.

## Skill and agent definitions carry lifecycle fields too (2026-09-02; agents 2026-09-08)

The `SKILL.md` files that govern every ingest, and the `AGENT.md` of every shipped agent, are governance artifacts and decay like entries do. Each carries `last_reviewed`, `review_after` (3-month cadence, same as self-authored specs), and `reviewed_for_model` (the model id the procedure was last checked against — harness behaviour is model-relative). `/wiki-refresh` scans them alongside entries and lists overdue ones in its report. Claude Code ignores the extra keys; the Cursor rule converter reads only `description`. Their frontmatter is also subject to the loadability check above — a governance artifact that does not parse governs nothing. The six framework-contract docs carry `framework-version` in addition; a project copy whose version is behind the template's is stale, and `new-wiki.py --phase docs` replaces it.

## Related

The six framework-contract docs, of which this is one. They are installed together, once, at `wiki/best-practices/framework/` in the global toolset (the `global-toolset` notebook) by every global install, and refreshed by `new-wiki.py --phase docs`; this list is the hub so none of them is an orphan in a fresh wiki.

- [wiki-authoring-best-practices.md](./wiki-authoring-best-practices.md) — the operational principles this spec enforces (especially principles 9 and 11)
- [cycle-step-return-format.md](./cycle-step-return-format.md) — the orchestrator ↔ step-skill JSON contract
- [tiered-context-loading.md](./tiered-context-loading.md) — how agents load the wiki (map → folder index → entry) and say where they stopped
- [memory-signals-sidecar-vs-frontmatter-pattern.md](./memory-signals-sidecar-vs-frontmatter-pattern.md) — why access signals and truth-status events live in a sidecar, not here
- [wiki-search-bucket-rerank-spec.md](./wiki-search-bucket-rerank-spec.md) — how the optional `verified:` field sorts search results
