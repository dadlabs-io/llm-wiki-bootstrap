# Requirements: 265-run-dedup — triage records a "second copy" mark; the run's report lists each marked entry

Scope after Mark's rulings in `checkpoints.md` (2026-12-03): the run-wide fingerprint check on the original card is
**dropped**; the change is a structured "second copy of <first copy's source URL>" mark that triage records on a ticket, and
a line in the run's report for each marked entry so Mark can retire one by hand. Drafted by the clarify step with no
requester to answer; what is still open is a Decision with a recommendation and its alternative, each askable alone.
Nothing here is a design.

## Facts

### The request, the rulings, the evidence
- user confirmed (task #265 card, Mark 2026-12-01): the card asked for a run-wide fingerprint comparison with a hold on
  the second of any pair. Superseded by the rulings below; kept as the origin.
- user confirmed (Mark, `checkpoints.md` "Requirements confirmation", the scope ruling; verbatim): "I think just 1 ios
  opkay. we just need to note it really and we can handle as an exception". Follow-up (note + report line, or note +
  hold), Mark: "Note + report line (Recommended)". **Result recorded there: half (a), the run-wide fingerprint check, is
  dropped; no hold in promote. Triage records a structured "second copy of <first copy's source URL>" mark on a ticket;
  the entry is ingested and promoted as usual; the run's report lists each marked entry under ⚠️ Needs you so Mark retires
  one by hand.**
- user confirmed (Mark, same file, Decision 4; verbatim): "Its source URL (Recommended)": the mark names the first copy by
  its source URL.
- user confirmed (Decision 5; verbatim): "fail loudly - dont worry abotu this yet just log it and we cna discuyss". As
  recorded in `checkpoints.md`: a mark naming a URL that no ticket (pending, any bucket, done) and no entry (`wiki/`,
  `_inbox/proposed/`) has is refused loudly (exit 2, naming the URL), with nothing more built; the wider question is parked.
- user confirmed (Decision 6; verbatim): "fail loudly again". As recorded: when the first copy has no entry by the end of
  the run, the report says so loudly on that marked entry's line.
- user confirmed (Decision 1, Mark's two answers; verbatim): "if its EXACTLY the same no, bu tif its different but
  similar lets injest it"; and on the /brag pair, "24-35% of the same wording sounds quite different". Read in
  `checkpoints.md` as: only an exact copy is not ingested (today's per-source dedup already does that); a similar copy such
  as /brag is ingested. Under the scope ruling the marked entry is ingested and promoted as usual.
- The earlier answers about holds (Decisions 2, 3, 7, 8, 9, 10: "1 -- but this should be done at the end of each session -
  nothing should hold over"; "One kind (Recommended)"; "Later fetched (Recommended)"; the "maybe both 1 and 2" and
  "Staged should be clean" answers; the "how many times has this happened" question) are superseded by the scope ruling,
  per `checkpoints.md`, and carry no requirement here. Two items stay parked there: the wider "unknown first-copy URL"
  question, and making `_inbox/proposed/` empty at the end of every run.
- found in `checkpoints.md` (the orchestrator ran today's `_raw_dedup.runs()` on the two /brag raws, agentic-design
  `raw/2026-10-30-video-by-itstundeanthony-transcript-10.md` and `-13.md`): sampled runs 67 and 46 (both over
  `MIN_RUNS = 40`); share 24% (-10 in -13) and 35% (-13 in -10); unsampled 25% / 30%. **Neither the 85% line nor the 50%
  warning fires, so today's fingerprint cannot catch the pair that motivated the card; it is why the card's check was
  dropped.** I read both raws in full: two Whisper transcripts of two different Instagram reels (different reel URLs,
  `triage.md:153` and `:164`) of the same 134-word talk, differing in timestamps, punctuation, wording ("$6" against "six
  dollars") and caption.
- found in the agentic-design run folder `_inbox/reports/2026-10-30/2026-10-30-01/`: `lint-semantic.md:18` (the two /brag
  entries "describe the same video"; the lint suggested keeping the earlier upload and retiring the other with
  `superseded_by`); `triage.md:164` and `triage.json` (the Oct 22 reel's `queued[]` row: `"reason": "Reel: Tunde Alao reel
  (Oct 22): second copy of the /brag launch-video skill review."`, folder `main`); `update.md:95,100` (the two entries,
  `worker-12` and `worker-13`); `promote.md:108,113` (both promoted); `2026-10-30-01-run-cycle-report.md:74`.
- found in agentic-design `_inbox/intake/triage-log.md`: three rows call a duplicate in free text and still route the
  item to a bucket where it is ingested like any other: row 47 (2026-10-05, "(duplicate)", `agent-builder`), row 63
  (2026-10-05, "(duplicate)", `main`), row 448 (2026-10-30, the /brag reel, `main`). Nothing acts on those words today.
- earlier change / wiki record: no `.do-code-change/archive/*/requirements.md` mentions a triage duplicate mark or content
  dedup (14 archived records listed). Wiki `wiki/project/decisions/content-dedup-in-three-layers-exact-near-identical-overlap-2026-10-06.md`
  is the one decision on content dedup; this change does not touch it.

### What triage does today (found in `skills/wiki-triage/SKILL.md`, `scripts/wiki-triage.py`, `skills/wiki-triage/at-volume.md`, read in full)
- Triage moves each ticket from `_inbox/pending/` into one bucket folder `_inbox/intake/<folder>/` with a one-line
  `--reason`: `wiki-triage.py route <ticket> --to <folder> --reason "<one line>" [--raw raw/<file>] [--save-as-pdf
  paywall|login|blocked] [--retry "<why>" --cycle <id>] [--by]`; it appends a row to `_inbox/intake/triage-log.md` (date,
  item, folder, reason, by). `route` refuses a folder that is not a bucket (exit 2).
- Structured marks on a ticket exist already, written into its frontmatter by `route`: `raw_path` (`--raw`), `save_as_pdf`
  and `retry`; `--retry` and `--save-as-pdf` exclude each other (exit 2). A wrong call is fixed by routing the ticket again
  (a ticket routed to the bucket it is in is rewritten in place); "A ticket is never deleted".
- The skill has no duplicate concept. Triage's capture (`wiki-update.py --fetch-only`, step 4) already prints the
  per-source dedup verdict, and the skill says nothing about what to do with it. Its rules: "Triage never drops an item for
  being off-topic: it goes to `main`... its reader decides"; "Don't ingest, promote or delete anything".
- Callers of `route` outside the script and its tests (searched `skills/` and `agents/`): `skills/wiki-cycle/SKILL.md`
  Step 2 (`--retry`, and `--save-as-pdf` by a worker), `agents/wiki-ingester/AGENT.md` step 1 (`--save-as-pdf`),
  `skills/wiki-triage/SKILL.md`. Each uses an existing flag; none depends on a flag set staying closed.
- found in `wiki/project/architecture/20-ingesting-a-source.md:367` ("One source, one key: every duplicate check uses
  `source_key()`; never compare raw URL strings") and `30-the-research-cycle.md:97` (`_inbox/done/` is "the dedup
  ledger"): how "the notebook has this URL" is already decided.

### How a ticket reaches an entry, and what the report reads (found in `skills/wiki-cycle/SKILL.md`, `agents/wiki-ingester/AGENT.md`, `skills/wiki-report/SKILL.md`, `triage.json`)
- The session lists the tickets in the buckets it reads (Step 1.7) and hands each worker a slice (Step 2). The worker files
  the entry with `--staged` and moves the ticket to `_inbox/done/`; entries carry the source URL (`wiki-update.py:1050`
  finds an existing entry by `source_key` of the URL over `wiki/` and `_inbox/proposed/`). Nothing carries a ticket's
  frontmatter into the entry today.
- A bucket's reader may be another project, so the first and second copy can sit in different readers' buckets and be
  ingested in different sessions (agentic-design has `main`, `llm-wiki`, `agent-builder`, `ai-money`).
- The run folder's `triage.json` (agentic-design cycle 2026-10-30-01, read in full) holds `summary` (counts per folder),
  `queued[]` (one row per routed ticket: `priority`, `url`, `folder`, `reason`, `timestamp`) and free-text `notes`; it has no
  mark or field beyond `reason`. `update.json` lists the staged slugs from the workers' receipts (its layout was not read).
  The step JSON for a model step is written by the orchestrator (`skills/wiki-cycle/SKILL.md`, "Every step writes <step>.json
  + <step>.md").
- `skills/wiki-report/SKILL.md`: the report is `<cycle_id>-run-cycle-report.md` + `.json`, assembled from the run folder's
  step files (it names `discover`, `update`, `lint-*`, `refresh`, `claims`, `synthesis`, `cost.md`, `unfinished-runs.txt`,
  `fallbacks.txt`, `left-undone.txt`, plus the triage step's retry list and unmatched PDFs); `triage.json` is not in its
  list of per-step JSONs and the "This cycle at a glance" table has no triage row. `⚠️ Needs you` is "always the last
  section", an enumerated list ("Everything waiting on the user, one line each, with what to do and where"), one bullet per
  kind (entries to promote, held by the checker, unsure repos, Save as PDF, unmatched PDFs, items left for retry, ...).
  `skills/wiki-cycle/SKILL.md` Step 8 repeats that enumeration in its own words and says the report "lists ... what was
  triaged to whom".
- Existing `⚠️ Needs you` lines show the form a new one would take, e.g. "<N> items left for retry — each link and why, and
  the task card each reader got".

### Settled by a stated rule (shown at confirmation, not asked)
- follows from Mark's scope ruling "we just need to note it really and we can handle as an exception" and "Note + report
  line": the marked entry is ingested, staged and promoted exactly as any entry (`confirm_before_promote` decides, as for
  every entry); the mark never holds, blocks, edits or removes anything.
- follows from the same ruling and from Mark's 2026-10-06 decision ("Duplicates retired, not deleted") and the triage rule
  "A ticket is never deleted": the user retires one copy by hand; the run retires, supersedes or deletes nothing.
- follows from Decision 4 ("Its source URL") and the notebook's "One source, one key": the first copy is named by its source
  URL and compared by `source_key`, not as raw text.
- follows from Decision 5: the unknown-URL refusal is exit 2 naming the URL and does no more (no suggestion, no fallback, no
  partial record).
- follows from Decision 6 ("fail loudly again") and the report's own form: a marked entry whose first copy has no entry by
  the end of the run is listed on its own line with that stated plainly, not omitted or softened.
- follows from the card's route ("script test red then green; a wiki-cycle case only if the step text changes"): the change
  edits `skills/wiki-triage/SKILL.md` (its command list) and the report text in `skills/wiki-cycle/SKILL.md` Step 8 and
  `skills/wiki-report/SKILL.md`, so one wiki-triage and one wiki-cycle skill-test case are part of it, each red then green.

## Exclusions
- No run-wide fingerprint comparison, no new batch or post-run check, and no change to `scripts/_raw_dedup.py`: the card's
  half (a) is dropped by Mark's ruling. The 85% / 50% / 5-word / 1-in-4 / 40-run values and the per-source checks
  (`--fetch-only`, `--check-duplicate` exit 0/2/3, filing-time `Skip (dedup)`) are untouched.
- No hold in `scripts/wiki-promote.py`, no new kind of hold, no new sidecar state, no new refusal in promote; a marked entry
  is staged and promoted like any other.
- No automatic detection of a second copy: the mark is triage's own judgment, as the free-text note is today. Triage gains a
  way to record it, not a detector.
- Nothing is deleted, superseded, retired, merged or edited automatically, ticket or entry; the user retires one by hand.
- No change to how tickets are split across workers (the card's tactical alternative is not chosen).
- No backfill: earlier cycles' free-text "(duplicate)" and "second copy" notes (the three rows above) are not converted into
  marks, and the already-promoted /brag pair in agentic-design is not repaired here.
- No handling beyond the refusal for a mark that names an unknown URL (the wider question is parked), and no change to
  making `_inbox/proposed/` empty at the end of a run (parked).
- No change to the ingester's receipt contract or to `wiki-update.py` filing flags.

## Decisions

Only what the new scope still needs Mark for. Each is askable alone.

1. **Decision: how a wrong or finished mark is undone.** Recommended: routing the ticket again without the mark clears it
   (the ticket is rewritten in place and the re-route is logged), the way a wrong bucket call, a retry mark or a
   save-as-PDF mark is fixed today; no new command. Alternative: a separate "unmark" command, which states the intent
   outright but adds a command to learn and to document. (Once the ticket has been ingested and moved to `_inbox/done/` its
   mark is history; the report line for that cycle already exists.)

2. **Decision: where the mark is kept after the copy is ingested.** Recommended: on the ticket, in the triage log row and in
   the run's report line only, as "note + report line" reads; the entry itself is untouched, so no entry field and no change
   to the frontmatter spec. Alternative: also write the mark into the entry's own frontmatter (for example a "second copy of
   <URL>" field), so anyone who later opens that entry or lints the wiki sees it; that touches every marked entry, adds a field
   to the framework-contract frontmatter spec and to the lint, and a later retire by hand would have to clear it.

## Size proposal (for the `Size:` line at the checkpoint; the production-file count is shown, not deciding)

Proposed: **small**, provided Decisions 1 and 2 are answered as recommended; if Decision 2 takes its alternative (a field in
the entry's frontmatter), criteria 1 and 3 fail and the run is **full**. Checked criterion by criterion against what is known
now (the plan re-checks each against `plan.md` and the code):
1. No open design decision: holds if Decisions 1 and 2 are settled and the plan's `## Decisions needed` is "none" (how the
   mark reaches the report is a plan matter, not Mark's).
2. Nothing outside the change uses what it changes: `route` has no caller that depends on its flag set (callers listed above:
   the cycle skill, the ingester agent, the triage skill; each uses an existing flag); `triage.json` is read by the report text.
   The plan's caller search confirms it.
3. No schema change or migration: borderline, not met if the mark adds a field to a step JSON the framework-contract doc
   `cycle-step-return-format.md` defines; a new optional ticket-frontmatter field has precedent (`retry`, `save_as_pdf`).
4. No write to live data outside the tests: holds (no backfill; the mark is written only when a session runs `route` with it).
5. No file the review triage would rate HIGH: holds (no auth, sessions, tokens, crypto, payments or external calls).
6. No existing refusal changed: holds (the unknown-URL refusal is new; no existing refusal loosens or moves).

Production files likely in `## Scope` (shown, not deciding), about 5-7: `scripts/wiki-triage.py`,
`skills/wiki-triage/SKILL.md`, `skills/wiki-cycle/SKILL.md`, `skills/wiki-report/SKILL.md`, their `wiki-seed/` usage pages
(`skills/wiki-triage/wiki-seed/wiki-triage.md`, `skills/wiki-report/wiki-seed/wiki-report.md`), and a CHANGELOG row; plus
the tests (a script test for the mark and the refusal, a wiki-triage and a wiki-cycle skill-test case and their baselines).
Re-install after (`-RefreshOnly`, then `--mode status`).

## Not found / not verified
- The layout of `update.json` (which key lists a run's staged slugs): not read; `update.md` shows the rows.
- Whether any script, rather than the orchestrating model, writes `triage.json`: the cycle skill says a model step's pair is
  written by the orchestrator; no script for the triage step was found in the triage files read.
- `skills/wiki-report/wiki-seed/wiki-report.md` and `skills/wiki-triage/wiki-seed/wiki-triage.md` were located by search,
  not read in full.
- Whether a `parked.md` file exists for the two parked items: `checkpoints.md` records them as parked; the file was not looked
  for.
