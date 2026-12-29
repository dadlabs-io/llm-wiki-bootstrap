---
title: "Cycle Step Return Format — Orchestrator ↔ Skill Contract"
date: 2026-04-24
source_url: internal://session/2026-04-24-cycle-step-return-format
ingested_by: claude-code
tier: self
confidence: high
framework-contract: true
framework-version: 11
last_reviewed: 2026-12-29
review_after: 2027-02-08
tags: [best-practice, architecture, orchestrator, wiki-cycle, schema, contract]
---

Local changes: `best-practices/local/cycle-step-return-format.md` in the wiki you are working in, then the toolset's `local/cycle-step-return-format.md`, hold this install's own changes. Read them after this doc; where they differ, the wiki's local file wins, then the toolset's, then this doc.

Practice page: [Wiki Best Practices: Authoring](../../../../agentic-design/wiki/research/wiki/wiki-best-practices-authoring.md)

# Cycle Step Return Format

The contract between `/wiki-cycle` (orchestrator) and every step-skill it invokes — `/wiki-discover`, `/wiki-update`, `/wiki-lint`, `/wiki-refresh`, `/wiki-claims`, plus **drive-fetch** (Step 1.0), **email-fetch** (Step 1.1), **triage** (Step 1.7), the **checker** (Step 2.6), the **three integration scripts** (Step 3, before the lint), **promote** (Step 5.5) and **synthesis** (Step 6.5). Any new step-skill joining the pipeline adheres to this format.

## Why this contract exists

The cycle is a pipeline of mixed Python scripts and AI-driven skills. Without a shared return format:

- The orchestrator has to parse freeform markdown per skill (fragile regex, breaks when a skill's author tweaks phrasing)
- Morning reports scrape multiple files in multiple formats
- "Tweak a decision and re-run" requires re-interpreting each skill's output structure

With a shared JSON schema + markdown sidecar:

- Orchestrator reads one structure, renders uniformly
- Humans edit the markdown for readability; JSON is auto-regenerated or served as machine-readable truth
- Mixed Python + AI skills emit the same shape — doesn't matter which emitted it
- Reports template cleanly, and if a skill's logic changes, the schema doesn't have to

## File layout per cycle run

Each cycle run lives in a dated, iteration-numbered subfolder under `_inbox/reports/`:

```
_inbox/reports/
└── 2026-04-24/
    └── 2026-04-24-01/
        ├── scratchpad.md                          ← Step 0; rewritten after EVERY step, enables --resume
        ├── models.json                            ← Step 0: the model each helper is spawned on
        ├── promote-setting.txt                   ← Step 0: the notebook's confirm_before_promote, which Step 5.5 follows
        ├── cost.json                              ← Step 0 (`cost --mark start`), completed at Step 8 (`--mark end`)
        ├── cost.md                                ← the report header reads this run's cost from it
        ├── drive-fetch.json                       ← Step 1.0
        ├── drive-fetch.md
        ├── discover.json                          ← Step 1
        ├── discover.md
        ├── email-fetch.json                       ← Step 1.1
        ├── email-fetch.md
        ├── email/                                 ← Step 1.1: each email's text
        ├── email-review.json                      ← Step 1.1: the session's decision per candidate
        ├── triage.json                            ← Step 1.7
        ├── triage.md
        ├── update.json                            ← Step 2
        ├── update.md
        ├── checker-scope.txt                      ← Step 2.6: the staged entries to check, those already checked left out (wiki-checker-config.json)
        ├── checker/<slug>.json                    ← Step 2.6: one checker report per entry
        ├── reciprocate-backlinks.json             ← Step 3 (integration scripts, first)
        ├── reciprocate-backlinks.md
        ├── index-per-folder.json
        ├── index-per-folder.md
        ├── map-compile.json
        ├── map-compile.md
        ├── lint-mechanical.json                   ← Step 3 (the lint, after the integration scripts)
        ├── lint-mechanical.md
        ├── semantic-scope.txt                     ← Step 4: the entries in scope
        ├── lint-semantic.json                     ← Step 4
        ├── lint-semantic.md
        ├── promote.json                           ← Step 5.5
        ├── promote.md
        ├── claims-scope.txt                       ← Step 6: the entries in scope
        ├── claims.json                            ← Step 6
        ├── claims.md
        ├── corroboration.md                       ← Step 6: wiki-claims-corroborate.py --report
        ├── synthesis-scope.txt                    ← Step 6.5: the entries in scope
        ├── synthesis.json                         ← Step 6.5 (written even when skipped)
        ├── synthesis.md                           ← Step 6.5: the consolidated proposal
        ├── synthesis-<area>.md                    ← Step 6.5: each agent's working notes (one or more)
        ├── refresh.json                           ← Step 7
        ├── refresh.md
        ├── 2026-04-24-01-run-cycle-report.md      ← orchestrator-assembled final
        └── 2026-04-24-01-run-cycle-report.json    ← aggregated JSON (union of step JSONs)
```

The iteration number (`01`, `02`, ...) increments for same-day re-runs. The orchestrator scans the day's folder and picks the next available `NN`.

## Common skeleton (every step emits this)

```json
{
  "skill": "wiki-discover",
  "cycle_id": "2026-04-24-01",
  "step": "discover",
  "timestamp": "2026-04-24T18:45:00-04:00",
  "status": "completed",
  "summary": {
    "<step-specific-count>": <n>,
    "<step-specific-count>": <n>
  },
  "queued":   [ { "priority": 2, "url|slug|id": "...", "reason": "...", "timestamp": "..." } ],
  "skipped":  [ { "priority": null, "url|slug|id": "...", "reason": "...", "timestamp": "..." } ],
  "deferred": [ { "priority": 3, "url|slug|id": "...", "reason": "...", "timestamp": "..." } ],
  "notes": "optional free-form agent commentary",
  "errors": []
}
```

### Required fields

| Field | Type | Notes |
|---|---|---|
| `skill` | string | Full skill name (e.g. `wiki-discover`) |
| `cycle_id` | string | `<date>-<NN>` — assigned by orchestrator |
| `step` | string | Short step name (`discover`, `update`, `lint-mechanical`, etc.) |
| `timestamp` | tz-aware ISO-8601 | When the step completed: local time with its UTC offset (Invariant 2) |
| `status` | string | `completed`, `partial`, `failed`; synthesis also uses `skipped` and `awaiting_approval` (its section) |
| `summary` | object | Step-specific counters — keep keys consistent per skill |
| `queued` | array | Items approved/produced by this step |
| `skipped` | array | Items intentionally skipped, with reason |
| `deferred` | array | Items blocked on recoverable error (retry next cycle) |
| `notes` | string | Free-form agent commentary; empty string if none |
| `errors` | array of `{code, message, item}` | Unexpected errors; blocks cycle if any — orchestrator surfaces |

## Per-skill specifics

### `/wiki-discover`

- `queued[].url` is the source URL; `priority` is 1-5
- `skipped[]` includes dedup hits (reason: "already covered by <slug>") and LOW-tier drops (reason: "LOW relevance, no tier-1 source")
- `deferred[]` includes fetch failures (reason: `"SOURCE_NOT_AVAILABLE"`, `"404"`, `"timeout"`)
- `summary` keys: `feeds_searched`, `candidates_raw`, `candidates_after_dedup`, `queries_run`

### drive-fetch (Step 1.0)

- Writes `drive-fetch.json` + `drive-fetch.md`
- `queued[]` = URLs pulled from `__FOR CLAUDE/<topic>/` and written into `_inbox/pending/`, after short-URL resolution and dedup
- `skipped[]` = dedup hits against the existing wiki or the pending queue
- `deferred[]` = items that couldn't be resolved (auth failure, unresolvable shortener)
- `summary` keys: `files_seen`, `urls_resolved`, `urls_queued`, `urls_deduped`

### email-fetch (Step 1.1)

- Written by `wiki-fetch-gmail.py fetch` (`skill: wiki-fetch-gmail`); nothing is queued until the session has judged every candidate in `email-review.json` and run `queue`, which updates the same file
- `skipped[]` = links already in the wiki, staged, or in a queue or bucket ("known"); `deferred[]` = trackers that could not be followed, with the reason
- Beyond the skeleton: `candidates[]` (numbered, `kind: link | email`), `emails[]`, `reviewed`, `archived_ids`, `label`, `done_label`
- `summary` keys: `emails_seen`, `links_found`, `candidates`, `full_text_emails`, `known`, `junk_dropped`, `redirects_followed`, `queued`, `archived`

### `/wiki-triage` (Step 1.7)

- Written by the orchestrator from the routes `/wiki-triage` made (the routing log is `_inbox/intake/triage-log.md`)
- `queued[]` = every ticket routed: `{ priority, url, folder, reason, timestamp }`, `folder` the intake bucket
- `summary` keys: `routed`, `per_folder` (bucket → count), `raws_captured_for_other_readers`, `readers_told`

### Checker (Step 2.6)

- One `checker/<slug>.json` report per staged entry in scope, written by the `wiki-checker` agent. The scope is `checker-scope.txt`: entries whose raw is a long transcript or a big raw (a long PDF, a whole repo), plus 1 in `sample_every` of the rest (by default all of them), per `wiki-checker-config.json`. An entry whose sidecar already holds a `pass`, or a `fix` marked corrected, is left out and counted on the script's summary line; `wiki-cycle-scope.py checker --recheck` lists it again
- No step JSON of its own: each report is logged to `_inbox/reports/checker-log.jsonl` (`wiki-cycle-scope.py checker-log`), the scratchpad's Phase 2.6 line counts checked / pass / fix / held, and the report lists any entry held for an uncorrected `fix` verdict
- A skipped step (an empty scope) is recorded in the scratchpad as `skipped (<why>)`

### `/wiki-update`

- `queued[].slug` is the new entry slug; `url` also included for trace; `reason` is a 1-line summary of what was ingested
- `skipped[].url` + reason (e.g., "thin content, no new technique", "already covered by <existing-slug>")
- `deferred[].url` + reason (fetch error, timeout, rate limit)
- `summary` keys: `items_attempted`, `items_ingested`, `items_skipped`, `items_deferred`

### `/wiki-lint` (mechanical)

- `queued[]` is empty (mechanical lint doesn't produce items)
- `skipped[]` is empty
- `deferred[]` is empty
- `summary` keys: `files_scanned`, `broken_links`, `orphans`, `standalone` (2026-09-24), `stale_pending`, `missing_frontmatter`, `missing_tier`, `invalid_tier`, `missing_confidence`, `invalid_confidence`, `unquoted_yaml` (since 2026-09-08 this counter is the frontmatter-loadability findings — unquoted `: ` / ` #` in a top-level value — over entries; the installed-skill scan and the qmd index-coverage check are report sections, not counters), and since 2026-10-14 `renamed_terms_left`, `supersede_bad_target`, `supersede_no_backlink`, and since 2026-11-14 `backlink_blocks_out_of_step` (pages whose backlinks block lists a page that does not link there, leaves out one that does, or is not closed; findings in `backlink_blocks: [{file, extra, missing, unclosed}]`, a row whose block sits inside an unclosed code fence also carrying `in_fence: true`; task #240) (warn-only: they do not make a run unclean). The lint runs after the integration scripts (Step 3), so a page in `backlink_blocks` with `extra` or `missing` is one the backlink rebuild got wrong; an `unclosed` or `in_fence` row is a page that needs a hand fix
- The detailed findings live in sibling arrays: `broken_links: [{file, target, link_text}]`, `orphans: [file]`, `standalone: [{file, reason}]`, etc.
- `status: "partial"` with a `not_checked: [reason]` array (2026-10-14, exit 3): part of the lint checked nothing (no entries; the search index missing, not a collection, or empty); never a clean run.
- `status: "completed"` with `summary.broken_links == 0 && summary.orphans == 0` is a clean run. A page that stands alone by design (the wiki's HOME, a hub) declares `standalone: "<reason>"` in its own frontmatter (frontmatter spec) and is listed in `standalone[]`, not counted as an orphan. There is no allowance and no built-in list: until 2026-09-24 this line allowed one orphan, meant for HOME.

### Integration scripts (Step 3, before the lint) — `reciprocate-backlinks`, `index-per-folder`, `map-compile`

All three are deterministic Python and **all three emit cycle-contract JSON when given `--cycle-id` + `--run-folder`**, each writing its own `<script-name>.json` + `.md` pair. They are steps in the contract, not side-effects.

- `queued[]` / `skipped[]` / `deferred[]` are empty — these scripts mutate files rather than producing items
- `reciprocate-backlinks` `summary` keys: `files_scanned`, `backlinks_added`, `entries_touched`
- `index-per-folder` `summary` keys: `folders_indexed`, `entries_listed`
- `map-compile` `summary` keys: `entries_total`, `folders`, `map_tokens`
- ⚠️ Because these run unattended and rewrite entry bodies, a malfunction is silent — see failure mode FM#11 in the research-agent failure-modes pre-mortem *(agentic-design :: wiki/project/architecture/research-agent-failure-modes-pre-mortem.md)*. Treat a large unexplained `backlinks_added` as a signal, not a success. Since 2026-11-14 (task #240) they run before the mechanical lint, whose `backlink_blocks_out_of_step` checks every block against the real links, so a malfunction of the backlink rebuild is no longer silent.

### `/wiki-lint --full` (semantic)

- The scope is incremental: `semantic-scope.txt` (`wiki-cycle-scope.py semantic`) lists the entries added or revised since the last semantic lint, plus this run's staged entries; `--lint-all` widens it to every entry. One agent per ~100 entries in scope, up to 4, each given a partition of the scope balanced by file count, chosen per run. Orchestrator merges their outputs. (Reworded 2026-11-10: until then this line described a partition of the whole wiki.)
- `queued[]` is empty
- Findings live in: `contradictions[]`, `missing_cross_refs[]`, `thin_coverage[]`, `concept_gaps[]`, `tier_review[]`, `other[]`
- Each finding: `{ file, line, severity: "high|med|low", description, recommended_fix }`
- `summary` keys: counts per category, per folder

### `/wiki-promote` (Step 5.5)

Writes `promote.json` + `promote.md`. Runs only when Step 0's `promote-setting.txt` says `confirm_before_promote: false` (since 2026-10-19, task #184; until then it ran in `--full` alone, whatever the setting), in every mode that ingests, and then **before Steps 6 and 6.5**: those steps read `wiki/` only, and ingest stages to `_inbox/proposed/`, so running them first misses the new entries (and, before they read `wiki/` only, produced cross-links to paths that did not exist yet). When the setting is true the step is recorded as skipped and the staged entries wait for the user.

- `queued[]` = entries moved from `_inbox/proposed/` → `wiki/<folder>/`, each with `slug` and destination folder
- `skipped[]` = staged entries deliberately held back
- `deferred[]` = entries that failed to promote (destination conflict, malformed frontmatter)
- `summary` keys: `staged_total`, `promoted`, `held`, `backlinks_added`
- After promoting, the orchestrator re-runs Step 3's integration scripts and then its lint, since promotion adds links

### Synthesis (Step 6.5)

Runs in every mode that ingests. The scope is `synthesis-scope.txt`: the `research/` entries in `wiki/` added since the last synthesis the user answered. Report-only agents review them against the canonical `project/best-practices/*` pages and propose confirm / dated watch-note / doctrine-change diffs, each in its own `synthesis-<area>.md`. The orchestrator writes `synthesis.json` + `synthesis.md` (the consolidated proposal: every scoped entry and what is proposed for it). A human gate approves what lands in canon.

- `status`: `completed` once the user has answered (even "none"); its `timestamp` is the next run's cut-off. `skipped` when the scope is empty (no agent is spawned; `notes` carries the script's line). `awaiting_approval` when nobody could answer: no canon changes, the cut-off stays put so those entries come round again, and the report's Needs you lists it

- `queued[]` = proposed doctrine changes awaiting the human gate
- `skipped[]` = entries reviewed with no best-practices implication
- `summary` keys: `entries_reviewed`, `confirmations`, `watch_notes`, `doctrine_changes_proposed`

### `/wiki-refresh`

- `queued[]` = entries flagged for refresh (with `slug`, `reason: "review_after expired"` or `"confidence decayed"`)
- `skipped[]` = entries checked and still valid
- `deferred[]` = entries that couldn't be assessed (source 404, etc.)
- `summary` keys: `entries_scanned`, `flagged_for_refresh`, `still_valid`, `deferred`

### `/wiki-claims`

- `queued[]` = new contradictions detected
- `skipped[]` = entries checked, no contradictions
- `deferred[]` = entries not yet in the claims index
- Each `queued[]` item for **cross-entry** contradictions: `{ priority, slug_a, slug_b, claim_a, claim_b, severity, confidence, reason, timestamp }` — this is a relational record, not a URL, so `slug_a`/`slug_b` replace the single `url` field from the common skeleton
- Each `queued[]` item for **intra-entry** drift (TL;DR overstates body, stale counts, frontmatter vs content): `{ priority, slug, claim_a, claim_b, severity, confidence, reason, timestamp }` — same entry, two conflicting statements inside it. Validated 2026-04-24: intra-entry drift is the highest-yield category on first run.
- `summary` keys: `claims_extracted`, `contradictions_found`, `severity_high`, `severity_med`, `severity_low`, `intra_entry_drift`, `cross_entry_contradictions`, and since 2026-10-13 (`wiki-claims-corroborate.py`) `corroboration_groups`, `well_corroborated_groups`, `single_tier4_claims`, `confidence_disagreements`
- `corroboration.md` beside it: the script's Corroboration section, pasted into `claims.md` too
- **Scope includes both cross-entry AND intra-entry** — don't just compare across files. A TL;DR that overstates the body is a real contradiction worth flagging.

## Markdown sidecar format

Each step also writes `<step>.md` alongside `<step>.json`. The markdown is a human-rendered view of the same data. **The JSON is authoritative** — if the markdown and JSON diverge, the JSON wins.

The markdown sidecar always has three sections mirroring the JSON:

```markdown
# <Step name> — <cycle_id>

**Status**: completed | partial | failed
**Timestamp**: <iso-8601>
**Summary**: <one-line counter summary>

## Queued

| Priority | URL/Slug | Reason | Timestamp |
|---|---|---|---|
| P2 | ... | ... | ... |

## Skipped

| Priority | URL/Slug | Reason | Timestamp |
|---|---|---|---|
| — | ... | ... | ... |

## Deferred

| Priority | URL/Slug | Reason | Timestamp |
|---|---|---|---|
| P3 | ... | ... | ... |

## Notes

<free-form commentary>

## Errors

(empty unless status != completed)
```

## Tweaking decisions post-hoc

If the human reviews the morning report and disagrees with a decision (e.g., a Skipped URL should be Queued):

1. Edit the markdown — move the row from one section to another, update the Reason
2. Edit the JSON directly to match, then regenerate the markdown with `/wiki-report --from-json <cycle_id>`

Because the JSON is authoritative, editing only the markdown has no effect on downstream steps — both must be updated. (A `--reconcile` mode that re-parses the markdown was described here earlier but never built; removed 2026-08-02.)

## Invariants

1. **Every step emits both JSON and MD** — never just one
2. **Timestamps are tz-aware ISO-8601** — local time with an explicit UTC offset, as `now_stamp()` in `_wiki_config.py` produces (e.g. `2026-09-08T16:32:07-04:00`). Never a naive timestamp; the zone must always be labelled. (Corrected 2026-09-08: this line said "UTC" while `cycle_id` and every date label are local-day values — a night-time run stamped in UTC lands on tomorrow's day. Date *labels* — `cycle_id`, report folders, frontmatter dates — are the local calendar day via `today_label()`.)
3. **`cycle_id` is assigned by the orchestrator**, not by individual skills — ensures uniqueness even on same-day re-runs
4. **Errors surface at the step level** — any non-empty `errors[]` flags the cycle as degraded but doesn't halt downstream steps that don't depend on this one
5. **The aggregated cycle report is built from the per-step JSONs** — never scrape markdown sidecars for the final report

## Related

- `/wiki-cycle` SKILL.md — the orchestrator implementing this contract. Skills are installed **globally** at `~/.claude/skills/wiki-cycle/SKILL.md` (a bundled install puts a copy at `<project>/.claude/skills/`), not at the repo root.
- [Wiki frontmatter best practices](./wiki-frontmatter-best-practices.md) — companion contract (for entry-level metadata)
