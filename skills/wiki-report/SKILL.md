---
name: wiki-report
description: "Generate a morning report summarizing wiki health, recent changes, pending items, contradictions, stale entries, and promotion candidates. The batch summary for human review checkpoint #2. Use when the user says \"morning report\", \"wiki report\", \"wiki status\", \"what changed in the wiki\", \"wiki-report\", \"show me the wiki health\". Not for finding or fixing problems itself (/wiki-lint) or for running the cycle (/wiki-cycle)."
last_reviewed: 2026-09-08
review_after: 2026-12-08
reviewed_for_model: claude-fable-5-1
---

> **⚙️ Internal skill.** This is invoked by `/wiki-cycle` (the orchestrator) — users normally don't call it directly. Public-facing commands are `/wiki-cycle`, `/wiki-update`, `/wiki-search`, `/wrap-up`, `/wiki-verify`, `/wiki-rollback` and `/new-wiki`. This skill is documented + callable for programmatic use.

> **Wiki resolution (2026-09-08).** The scripts resolve the wiki through the registry (`<cwd>/.claude/wiki-config.json` → `notebook` + `registry` → `linked-notebooks.json`). Omit `--vault`; pass `--vault <vault_root>` only for a legacy in-project vault or when running from outside the project. The `--vault <notebook>/wiki` examples that used to appear here pointed registry notebooks at a folder that does not exist.

# /wiki-report

Generate a single-page morning report covering everything that changed, everything that's pending, and everything that needs attention. This is the human review checkpoint #2 from the research cycle — a batch quality review, not a per-item gate.

## Usage

```
/wiki-report                    # full report for the configured default topic
/wiki-report <topic>            # specific topic
/wiki-report --since <date>     # changes since a specific date (default: last 7 days)
/wiki-report --brief             # summary counts only, no details
```

## What You Must Do When Invoked

### Step 1 — Gather data (all read-only, no changes)

Run these in parallel where possible:

**A. Recent changes** (git log):
```bash
git log --oneline --since="7 days ago" -- llm-wiki/ | head -30
```

`<notebook>` below is the notebook root, the folder that holds `wiki/` and `_inbox/` side by side: resolve it from `.claude/wiki-config.json` through the registry (a wiki inside the project is `llm-wiki/`).

**B. Current entry count**:
```bash
find <notebook>/wiki -name "*.md" ! -name "_INDEX.md" | wc -l
```

**C. Mechanical lint** (fast, 2 seconds):
```bash
uv run --project {{WIKI_SCRIPTS_DIR}} python {{WIKI_SCRIPTS_DIR}}/wiki-lint-mechanical.py \
  --topic <topic>
```

**D. Pending queue**:
```bash
ls <notebook>/_inbox/pending/*.md 2>/dev/null | wc -l
```

**E. Proposed (staged) entries**:
```bash
ls <notebook>/_inbox/proposed/*.md 2>/dev/null | grep -v README | wc -l
```

**F. Discovery checklist** (if exists):
```bash
ls <notebook>/_inbox/discovered/*.md 2>/dev/null; ls <notebook>/_inbox/intake/*/ 2>/dev/null   # checklists, then what each bucket holds
```

**G. Stale entries** (review_after date has passed):
```bash
grep -rl "review_after:" <notebook>/wiki/ --include="*.md" | while read f; do
  date=$(grep "review_after:" "$f" | head -1 | awk '{print $2}')
  if [[ "$date" < "$(date +%Y-%m-%d)" ]]; then
    echo "$f|$date"
  fi
done
```

**H. Claims report** (if exists):
```bash
ls <notebook>/_inbox/reports/claims-report-*.md 2>/dev/null | tail -1
```

**I. Concept gaps count**:
Read `wiki/concept-gaps-things-mentioned-not-yet-covered.md` — count rows in Current gaps table.

**J. Best practices gap analysis**:
Compare what the wiki recommends as best practice against what our system actually does. Read the key best-practice entries and cross-check against current implementation state:

1. If the wiki has a cycle-setup or system-overview page (many wikis have none — skip when absent), read it: what does it say the cycle should have? What's built, what's not?
2. If the wiki has a getting-started / "Current status" page, read it — is its status table accurate?
3. Scan recent ingests — did any new entry introduce a best practice we're not following? Look for entries with tags containing `best-practice`, `architecture`, `pattern`, or `recommendation`.
4. Check if any newly ingested entry contradicts or updates an existing best practice. For example: if we ingested an article saying "staging is essential" and we're not using staging, that's a gap.
5. Check automation table — compare the checklist (feeds, discovery, ingestion, lint, staging, eval, claims, report, refresh, scratchpad, cron) against actual working state.

Flag three categories:
- **NEW**: a best practice appeared in a recently ingested entry that we don't follow yet
- **DRIFT**: a best practice we were following has drifted (status table says "built" but it's broken or unused)
- **UPGRADE**: a better approach to something we already do has been documented (e.g., a new tool replaces an old one)

### Step 2 — Generate the report

**Filename**: `_inbox/reports/<date>/<cycle_id>/<cycle_id>-run-cycle-report.md`

- `cycle_id` = `<date>-<NN>` (e.g. `2026-04-24-01`). If invoked standalone (not inside a `/wiki-cycle` run), determine `NN` by scanning the day's existing folders.
- Also write `<cycle_id>-run-cycle-report.json` alongside it — the aggregated JSON union of per-step JSONs (see [cycle-step-return-format best practice]({{TOOLSET_DIR}}/wiki/best-practices/framework/cycle-step-return-format.md)).

**Data source — when running inside `/wiki-cycle`**: read the per-step JSONs from `<run-folder>/` (`discover.json`, `update.json`, `lint-mechanical.json`, `lint-semantic.json`, `refresh.json`, `claims.json`, `synthesis.json`), `cost.md`, `unfinished-runs.txt` (earlier runs with no report), `fallbacks.txt` (steps that left their expected tool path), `left-undone.txt` (what the cycle left undone), and the triage step's retry list and unmatched PDFs (`wiki-triage.py retry-list --cycle <cycle_id>`, `attach-pdfs`'s output). The report is assembled from those — don't re-run steps.

**Data source — when running standalone**: fall back to the Step 1 data-gathering commands (git log, filesystem scans). No per-step JSONs to read.

The MD report template:

```markdown
# Wiki Cycle Report — <cycle_id>

**Topic**: <topic>
**Cycle**: <cycle_id> (<date> iteration <NN>)
**Entries**: N (±N since last report)
**Health**: <lint summary — broken/orphans/missing>
**Cost**: $N, Claude Code's estimate, from `<run-folder>/cost.md` (or "not checked" when cost.json says so; standalone: omit the line)

---

## This cycle at a glance

| Step | Queued | Skipped | Deferred | Status |
|---|---|---|---|---|
| Discover | N | N | N | ✅ |
| Update | N | N | N | ✅ |
| Lint (mechanical) | — | — | — | ✅ 0 broken links |
| Lint (semantic) | — | — | — | N findings |
| Refresh | N | N | N | ✅ |
| Claims | N | N | N | ✅ |

Pulled from `<cycle_id>/<step>.json` files. Click through to see the Queued / Skipped / Deferred tables per step.

---

## What changed (last 7 days)

| Date | Commit | Summary |
|---|---|---|
| <date> | <hash> | <message> |
...

**New entries added**: N
**Entries modified**: N
**Backlinks added**: N

---

## Pending work

| Queue | Count | Action |
|---|---|---|
| `_inbox/pending/` | N | Ingest via `/wiki-update` or `/wiki-list process` |
| `_inbox/proposed/` | N | Review via `/wiki-promote` |
| `_inbox/discovered/` | N checklists | Review candidates, approve/reject |
| `_inbox/intake/<folder>/` | N per bucket | Each bucket's reader ingests it (the user reviews a `mark` bucket) |
| Concept gaps | N open | Ingest or mark as not-needed |

---

## Attention needed

### Stale entries (review_after passed)

| Entry | Review was due | Days overdue |
|---|---|---|
| <entry> | <date> | N |
...

(If none: "All entries current.")

### Contradictions (from latest claims report)

| Severity | Count | Top issue |
|---|---|---|
| High | N | <one-line summary> |
| Medium | N | — |
| Low | N | — |

(If no claims report exists: "No claims index yet. Run `/wiki-claims` to build one.")

### Lint issues

| Issue | Count |
|---|---|
| Broken links | N |
| Orphan pages | N |
| Backlink blocks out of step | N |
| Missing frontmatter | N |
| Missing tier | N |

(If all zero: "Clean.")

---

## Best practices gap analysis

Compare what the wiki says we SHOULD do vs what we ACTUALLY do.

### New best practices (from recent ingests)

| Entry | Best practice | Our status | Gap? |
|---|---|---|---|
| <recently ingested entry> | <what it recommends> | <what we do> | YES/NO |
...

(If no new best practices found in recent ingests: "No new best practices identified since last report.")

### Drift (things we built but aren't using)

| Component | Wiki says | Actual state | Action |
|---|---|---|---|
| <component> | "Built and working" | <real state> | Update docs or fix the component |
...

(If no drift: "All documented components match actual state.")

### Upgrades available (better approaches documented)

| Current approach | Better approach (from wiki) | Source entry | Worth switching? |
|---|---|---|---|
| <what we do now> | <what the wiki suggests> | <entry> | Assessment |
...

(If no upgrades: "Current approaches are aligned with wiki recommendations.")

### Automation checklist vs reality

| # | Component | Documented status | Actual status | Match? |
|---|---|---|---|---|
| 1 | Feeds config | ✅ | <verify> | |
| 2 | Discovery | ✅ | <verify> | |
| 3 | Ingestion | ✅ | <verify> | |
| ... | ... | ... | ... | |

Only show rows where documented ≠ actual.

---

## Recommendations

Based on the data above, suggest 3-5 concrete next actions:

1. **[Priority action]** — e.g., "8 items in pending queue — run `/wiki-list process` to drain"
2. **[Stale entry]** — e.g., "3 entries past review_after — re-check against current sources"
3. **[Gap]** — e.g., "A2A protocol gap (P3) has a candidate in discovered/ — ingest it"
4. **[Discovery]** — e.g., "No discovery run in 7 days — run `/wiki-discover`"
5. **[Claims]** — e.g., "No claims index exists — run `/wiki-claims` to build baseline"

---

## Numbers

| Metric | Value |
|---|---|
| Total entries | N |
| By folder | active: N, long-term: N, orchestration: N, tooling: N, implementation: N |
| Open concept gaps | N |
| Pending ingestion | N |
| Staged (proposed) | N |
| Stale (past review_after) | N |
| Last discovery run | <date or "never"> |
| Last semantic lint | <date or "never"> |
| Last claims extraction | <date or "never"> |

Stale (past review_after) is Left undone's `Past review_after` count when that file has the line, `0` when `left-undone.txt` exists with no such line, and `not checked` when the report has no `left-undone.txt` (the two no-file states below). The Stale entries table is refresh's own list and is not changed.

---

## Fallbacks

One of three states, from `<run-folder>/fallbacks.txt`:
- the file holds only its `#` header line: `Fallbacks: none`
- the file holds fallback lines: one line each, in file order: for a file line `S | E | U | W`, exactly `- S: expected E; used U; why W`, the four fields copied word for word, nothing added or dropped
- the file is absent: `Fallbacks: not checked (no fallbacks.txt in the run folder)`, never `none`

Standalone (no run folder): omit this section.

---

## Left undone

One of three states, from `<run-folder>/left-undone.txt` (written by `wiki-cycle-scope.py left-undone`, which counts and words every line; the docstring of `_run_state.py` is the one source):
- the file exists: its text word for word, header line first, nothing counted, reworded, added or dropped by you
- the file is absent: `Left undone: not checked (no left-undone.txt in the run folder)`, never `nothing`
- standalone (no run folder): `Left undone: not checked (standalone report: no run folder)`

---

## ⚠️ Needs you

Everything waiting on the user, one line each, with what to do and where:
- **First, at the top: <N> GitHub repos that look fake** — marked `looks fake`, each slug and the evidence its writer stated (from `promote.json`'s held row whose text reads `looks fake: …`, or the receipt's `Looks fake:` note); the same release as an unsure repo below, after the user has discussed it. An attended cycle raises these before any unsure one
- <N> entries to promote — `/wiki-promote --review`
- <N> held by the checker — each with its report path
- <N> GitHub repo entries held as unsure (not the `looks fake` ones above) — each slug and the doubt the writer stated (from `promote.json`'s held row, or the receipt's `Unsure repo:` note), and what releases it: the user's yes, then `wiki-promote.py --topic <notebook> --unsure-yes <slug>`. An attended cycle asks the user about each after the report; an unattended one (`--no-confirm-discovery`) only lists it here
- **Save as PDF**: each page no fetcher could get, its link, and the folder to save it into, written out as a full path the user can paste into Chrome's Save dialog: the intake folder its ticket waits in (e.g. `C:\github.com\project-notebooks\notebooks\agentic-design\_inbox\intake\llm-wiki\`). Open it in Chrome, Print → Save as PDF into that folder (any intake folder, or the Drive folder, works); the next cycle attaches each PDF to its ticket
- <N> PDFs `attach-pdfs` could not match — each file and the tickets it might belong to
- <N> items left for retry — each link and why, and the task card each reader got
- <N> files left in Drive — each name and why
- Unfinished earlier runs (from `<run-folder>/unfinished-runs.txt`) — one line per run: its id, why, and the way out: `/wiki-cycle <notebook> --resume <cycle_id>` only for a run that has a scratchpad (the file's why says `no scratchpad` when it has none), and for every run `wiki-cycle-scope.py --topic <notebook> unfinished --mark-interrupted <cycle_id> --reason "<why>"` (the notebook this cycle ran on); only for runs the file names, and when it names none the report says nothing about earlier runs (no "none" line, no mention of an interrupted or complete one)
- Backlink blocks the rebuild left out of step: N — the first 3 pages from `lint-mechanical.json`'s `backlink_blocks` (only when its `summary.backlink_blocks_out_of_step` is above 0; nothing when 0). The cycle rebuilds the blocks right before its lint, so a page listed with extra or missing pages is one the backlink script got wrong: run `wiki-reciprocate-backlinks.py --topic <notebook>` once, and if the lint still lists it, look at the script; a page listed as a block not closed, or as a block inside an unclosed code fence, needs a hand fix to the page (add the end marker, or close the fence), which no rebuild makes: the rebuild leaves a page whose block is not closed untouched, so the cycle's next run cannot overwrite its text
- <N> email candidates not yet approved (an unattended run) — the next reviewed run asks
- Semantic lint findings (only when the semantic lint ran this run and found something). **N is copied from this run's `- Semantic findings: N …` line of `left-undone.txt`**, never counted by you; the `Semantic findings from <id>` lines of earlier runs are not this line. By that line's text, one of three wordings:
  - `<N> semantic lint findings awaiting your approval — <run-folder>/lint-semantic.md` when it says `awaiting your approval` (a fixes record exists and N is above 0)
  - `<N> semantic lint findings, applied or declined not recorded (no fix step in this mode) — <run-folder>/lint-semantic.md` when it says `no fix step in this mode` (`--lint-only --semantic`)
  - `<N> semantic lint findings, applied or declined not recorded — <run-folder>/lint-semantic.md` when it says `not checked (the fix step left no lint-fixes.txt` or `(lint-fixes.txt unreadable)`; and for any other `<N>, not checked (…)` line (a partial lint, an unreadable mode) when the run folder holds no `lint-fixes.txt` (with one, the first wording)

  Nothing for 0 findings, a record that covers every finding, no semantic lint, or a `Semantic findings: not checked (…)` line with no count (an unusable findings list, an unreadable file: Left undone carries it). With no `left-undone.txt` in the run folder there is no N: write `lint fixes awaiting approval — <run-folder>/lint-semantic.md` with no count. This line is about semantic findings only: mechanical lint findings are named in Left undone alone.
- Best-practices synthesis awaiting your approval (when `synthesis.json` says `awaiting_approval`): N entries, `<run-folder>/synthesis.md`

(If nothing waits: "Nothing.")
```

### Step 3 — Show the user

Print the report inline (not just a file path). The morning report is meant to be READ, not filed and forgotten. Show it directly, then mention where the file is saved.

If `--brief`, just show the Numbers table, Recommendations and Needs you — skip the details. After Numbers, and only when `fallbacks.txt` holds N > 0 fallback lines, add one line: `Fallbacks: N — see the full report`. Then, also after Numbers, the Left undone line: line 1 of `left-undone.txt` verbatim, followed by ` — see the full report` only when that line reads `Left undone: <N> queue(s)` (not after `Left undone: nothing` or the two `not checked` states, which are complete as they stand); the line is the file's own, so compose no count. When `left-undone.txt` is absent, print that no-file state's line instead (`Left undone: not checked (no left-undone.txt in the run folder)`, or for a standalone report `Left undone: not checked (standalone report: no run folder)`), never nothing.

**`⚠️ Needs you` is always the last section**, in the file and inline: the user reads from the bottom up and looks there first.

## After running

- Tell the user the 3-5 recommendations
- Offer to act on any of them: "Want me to drain the pending queue? Run discovery? Fix stale entries?"
- Don't auto-act — this is a review checkpoint, not an automation trigger

## Integration with the research cycle

This skill implements **Phase 8 (Human review #2)** of the research cycle. It's the batch summary that replaces per-item approval. The user reads one report, gives direction, and the system acts.

```
... → semantic lint → claims → /wiki-report → human reviews → next cycle
                                  Phase 8         Phase 8
```

## Key paths

- Reports: `<notebook>/_inbox/reports/`
- Lint report: `<notebook>/_inbox/reports/lint-report.md`
- Claims report: `<notebook>/_inbox/reports/claims-report-*.md`
- Claims index: `<notebook>/_inbox/claims-index.json`
- Concept gaps: `<notebook>/wiki/concept-gaps-things-mentioned-not-yet-covered.md`

## Don't

- Don't modify any wiki files — this is read-only
- Don't run semantic lint as part of the report (too expensive) — reference the latest existing report
- Don't generate the report silently and just save the file — SHOW it to the user
- Don't suggest more than 5 actions — the report should be a 5-minute review, not a backlog dump
