# Requirements: 265-run-dedup — a run-wide duplicate check, and a structured "second copy" mark from triage

Drafted by the clarify step with no requester to answer. Every open point is a Decision with a recommendation and its
alternative, written to be asked as one standalone question. Nothing here is a design. The change has two halves, by
Mark's ruling in `checkpoints.md` (2026-12-03): **(a)** the run-wide fingerprint check on the card, and **(b)** triage's
"second copy" call becomes a structured mark that holds that entry for the user.

## Facts

### The request, the ruling, and the evidence
- user confirmed (task #265 card, Mark 2026-12-01, "widened"): "when a run finishes, compare everything it added
  (staged and filed) with itself and with the whole existing wiki by the same fingerprint dedup, and hold the second
  of any pair for the user." The tactical alternative, "triage sends copies to one worker", is not chosen. The failing
  test first for half (a) is "two entries staged in one batch whose raws are 85%+ the same are flagged (nothing flags them
  today)"; the route is "script test red then green; a wiki-cycle case only if the step text changes; re-install".
- user confirmed (Mark, 2026-12-03, `.do-code-change/265-run-dedup/checkpoints.md`, "Clarify: route question"; his
  answer verbatim "Both (Recommended)"): build the run-wide check as on the card (the same text split across parallel
  workers) AND make triage's "second copy" call a structured mark that holds that entry for him. The constants of the
  fingerprint stay as they are.
- found in `checkpoints.md` (the orchestrator ran today's `_raw_dedup.runs()` on the two /brag raws, agentic-design
  `raw/2026-10-30-video-by-itstundeanthony-transcript-10.md` and `-13.md`): sampled runs 67 and 46 (both over
  `MIN_RUNS = 40`); share 24% (-10 in -13) and 35% (-13 in -10); unsampled 25% / 30%. **Neither the 85% duplicate line nor
  the 50% overlap warning fires: half (a) would not have caught the pair that motivated the card.** The two raws are
  separate Whisper transcripts of two different Instagram reels (different reel URLs, `triage.md:153` and `:164`) of the
  same video; I read both raws in full this run and they differ in timestamps, punctuation, wording ("$6" against "six
  dollars") and caption, but hold the same 134-word talk (`word_count: 134`, `duration_seconds: 44`).
- found in the agentic-design run folder `_inbox/reports/2026-10-30/2026-10-30-01/` (read this run):
  `lint-semantic.md:18` ("The two /brag entries describe the same video ... the content-dedup in wiki-update.py (85%
  same text) did not stop the second from being staged"; fix named: keep the earlier upload, retire the other with
  `superseded_by`); `lint-semantic.md:63` (the Oct 22 /brag is tier 4, the Sept 16 one tier 3); `triage.md:153` and `:164`
  (the second reel: "second copy of the /brag launch-video skill review", free text in the note column);
  `update.md:95,100` (the two entries written by `worker-12` and `worker-13`); `promote.md:108,113` (both promoted);
  `2026-10-30-01-run-cycle-report.md:74` ("content dedup missed the identical /brag raw in one batch").
- found in agentic-design `_inbox/intake/triage-log.md`: three rows call a duplicate in free text and still route the
  item to a bucket where it is ingested like any other: row 47 (2026-10-05, "same five-plugin list as the Nick Saraev reel
  (duplicate)", bucket `agent-builder`), row 63 (2026-10-05, "same anti-sycophancy prompt as the eluna.ai post
  (duplicate)", `main`), row 448 (2026-10-30, the /brag reel, `main`). Nothing acts on those words today.
- earlier change / wiki record: no `.do-code-change/archive/*/requirements.md` mentions content dedup or a triage
  duplicate mark (14 archived records listed). The one wiki decision on the subject is
  `wiki/project/decisions/content-dedup-in-three-layers-exact-near-identical-overlap-2026-10-06.md` (below). Nothing
  recorded reverses or forbids either half.

### What the existing content dedup does (found in `scripts/_raw_dedup.py`, read in full)
- `check_raw(raw, topic_root)` compares ONE raw with every other file in `raw/`. Three layers: exact copy (same size,
  then SHA-256), near-identical text (`NEAR = 0.85` of the new raw's sampled 5-word runs found in an older raw), partial
  overlap (`OVERLAP = 0.50` to `NEAR`, a warning). `SAMPLE = 4` keeps one run in four by hash; fewer than `MIN_RUNS = 40`
  sampled runs gets no text verdict.
- A twin counts as a duplicate **only when a filed entry (`wiki/`) or a staged entry (`_inbox/proposed/`) cites it** by
  `raw_path`; a raw nobody cites is only a `Note:` line. That is why two workers racing missed each other's raws when the
  other's entry was not yet staged.
- Fingerprints use the built-in `hash()` of each 5-word string: comparable only inside one process; nothing is stored
  between runs (general knowledge about Python's per-process string hash seed, not run here). Only `.md .txt .html .htm
  .vtt .srt` raws get a text verdict; a PDF gets the exact-copy layer only.
- wiki `wiki/project/decisions/content-dedup-in-three-layers-...-2026-10-06.md` (Mark, 2026-10-06): the three layers;
  "Rejected: a hash of the whole text file ... 8-word runs ... so 5-word runs at 85% were chosen"; "About 4 s on
  agentic-design's 1,666 raws" for one raw against all.
- wiki `wiki/project/architecture/20-ingesting-a-source.md` (Step 2 and the exit-code list): "A twin counts only if a
  filed or staged entry cites it ... otherwise it is a `Note:`"; `--check-duplicate` prints `duplicate_of=` and exits 3;
  "Dedup skips exit 0: callers must parse `duplicate_of=`".
- wiki `20-ingesting-a-source.md:380` and `wiki-authoring-where-we-stand.md`: "A duplicate already in the wiki is retired,
  not deleted: `superseded_by:` + `status: superseded`"; the authoring doctrine carves out "same content at another URL"
  as the case for retiring one in place.

### Existing callers of what half (a) would touch (one search per name)
- `check_raw`: `scripts/wiki-update.py` at three sites: after `--fetch-only` (line 1107), at filing with `--raw-path`
  (line 1157; a duplicate prints `Skip (dedup)` and exits 0 unless `--force`), and `--check-duplicate` (line 1356; exit 3).
  Each relies on one raw being compared with raws an entry already cites.
- `citing_entries`: `wiki-update.py:1079` and `scripts/_repo_raw.py:156`; both rely on it listing entries in `wiki/` and
  `_inbox/proposed/` by the raw's file stem. `report`: the same three `wiki-update.py` sites; the ingester's brief parses
  its `duplicate_of=` line.
- `tests/scripts/test_dedup_content.py` (11 checks, including "a twin no entry cites: not a duplicate (exit 0), but
  said") and the wiki-update skill-test case `dedup-article` pin today's behaviour.
- No caller of `_raw_dedup.py` exists in `wiki-cycle`, `wiki-promote.py`, `wiki-cycle-scope.py` or `wiki-triage.py`.
  Note also (found in `wiki-update.py:1100-1112` and `skills/wiki-triage/SKILL.md` step 4): triage's capture
  (`wiki-update.py --fetch-only`) already runs `check_raw` and prints its lines, so triage sees today's verdict; the
  triage skill says nothing about what to do with one.

### What a run adds, and what holds an entry (found in the code and the skills)
- found in `skills/wiki-cycle/SKILL.md`: workers always stage (`--staged`) into `_inbox/proposed/`; Step 2.5 ("always,
  after ingest") runs `wiki-dequeue.py` then `wiki-promote.py --check`; Step 2.6 is the checker; Step 5.5 promotes only
  when `confirm_before_promote` is `false`; Step 8's "⚠️ Needs you" names each kind of held entry one by one; Step 1.7 lists
  "the tickets in every bucket whose reader is this session" for this session to ingest.
- found in `skills/wiki-cycle/SKILL.md` Step 2: the orchestrator writes `update.json` once from every worker's receipt.
  Nothing else records which staged entries are THIS run's; `staged()` in `scripts/_cycle_common.py:31` returns every
  file in `_inbox/proposed/`, earlier runs' leftovers included.
- found in `scripts/wiki-promote.py` (`_load_sidecar`, lines 363-398): an entry is held from promotion by its sidecar
  (`<slug>.proposed_metadata.json`): the `unsure` state (released by the user's yes, `wiki-promote.py --unsure-yes <slug>`)
  and the checker's uncorrected `fix` verdict. `--check` exits 1 naming each held entry, `--auto` skips it (exit 4), Step 8
  lists it under ⚠️ Needs you. These are the only two kinds of hold the code knows.
- found in `scripts/wiki-update.py` (lines 1307-1308, 1458-1504): the only path from the worker to the sidecar's hold is
  a command-line flag on the filing call: `--unsure "<what I saw>"` writes `meta["unsure"] = {"reason": ..., "yes_at":
  None}`; it is refused with `--direct` and with `--fetch-only`, and prints "held for the user's yes".

### What triage does today, and how a ticket reaches a worker (half (b); `skills/wiki-triage/SKILL.md`, `scripts/wiki-triage.py`, `skills/wiki-triage/at-volume.md`, `agents/wiki-ingester/AGENT.md`, read in full)
- Triage moves each ticket from `_inbox/pending/` into one bucket folder `_inbox/intake/<folder>/` with a one-line
  `--reason`, via `wiki-triage.py route <ticket> --to <folder> --reason "<one line>" [--raw raw/<file>]
  [--save-as-pdf paywall|login|blocked] [--retry "<why>" --cycle <id>] [--by]`; it appends a row to
  `_inbox/intake/triage-log.md` (date, item, folder, reason, by). `route` refuses a folder that is not a bucket (exit 2).
- Structured marks on a ticket exist already and are written into its frontmatter by `route`: `raw_path` (`--raw`),
  `save_as_pdf` (`--save-as-pdf`) and `retry` (`--retry`); `--retry` and `--save-as-pdf` exclude each other (exit 2). A
  wrong call is fixed by routing the ticket again; routing to the bucket it is in rewrites it in place; "A ticket is never
  deleted".
- The skill has no duplicate concept. Its rules that bear on one: "Triage never drops an item for being off-topic: it
  goes to `main` with that reason, and its reader decides"; "Don't ingest, promote or delete anything: triage only moves
  tickets and captures raws"; "Don't guess between two buckets: that is what `main` is for." In volume runs "the session
  routes from a report, not the raw: a call that hinges on a detail the report left out can be wrong"
  (`at-volume.md:38`).
- Ticket to worker (`skills/wiki-cycle/SKILL.md` Step 2; `agents/wiki-ingester/AGENT.md` steps 1, 2, 6, 7): the session
  lists the tickets of the buckets it reads and hands each worker a slice. A ticket's `raw_path` means "file from that raw,
  never fetch it again". The worker files with `--staged` and moves the ticket to `_inbox/done/`; `wiki-dequeue.py` also
  moves tickets whose source is now an entry. The worker's brief carries the ticket's `source` and `raw_path`; the only
  ticket state the ingester's text says it acts on are `raw_path` and the save-as-PDF path. (I did not find the ingester
  acting on `retry`; not verified.)
- The ingester's text on a copy found at ingest: "Exit 3 with `duplicate_of=` is a dedup hit: report it and move on,
  unread"; "Don't ingest a dedup hit unless the caller explicitly said force; report it instead"; "Read before you
  reject — every item fully fetched and read before any skip decision ... No title-pattern or domain-heuristic
  rejections, ever."
- A bucket's reader may be another project (agentic-design has `main` for llm-wiki and `agent-builder`, among others), so
  the two copies of one source can sit in different readers' buckets and be ingested in different sessions.

### Settled by a stated rule (shown at confirmation, not asked)
- follows from Mark's ruling "Both": half (a) is built as the card says, with `_raw_dedup.py`'s layers and constants
  unchanged; it is now a Fact that half (a) alone would not catch the /brag pair.
- follows from the card's "a wiki-cycle case only if the step text changes": `skills/wiki-cycle/SKILL.md` must name
  the check and Step 8's ⚠️ Needs you list is enumerated kind by kind, so the step text changes and one wiki-cycle
  skill-test case is part of the change (red then green). Half (b) also changes `skills/wiki-triage/SKILL.md`'s command
  list, so a wiki-triage skill-test case is part of it too, by the same rule.
- follows from Mark's decision 2026-10-06 ("Duplicates retired, not deleted") and the triage rule "A ticket is never
  deleted": the run never deletes, supersedes or rewrites an entry or a ticket on its own; the user decides what happens
  to a held one.
- follows from SKILL.md Step 2.5, "always, after ingest": the run-wide check runs in every mode that ingests,
  `--direct` included; a mode that ingests nothing does not run it.
- follows from `check_raw`'s existing rule that an uncited raw is "a `Note:`, not a duplicate": a raw no entry cites is
  not held for by half (a).
- follows from the card's "hold the second of any pair for the user" and Mark's "holds that entry for him": a hold waits
  for the user; nothing in either half releases itself.

## Exclusions
- No change to the per-source check: `--fetch-only`, `--check-duplicate` (exit 0/2/3, `duplicate_of=`) and the filing-time
  `Skip (dedup)` behave exactly as today; a worker's own dedup stays. Half (a) is a second look after the workers finish.
- No change to the 85% / 50% / 5-word / 1-in-4 / 40-run values: half (a) uses today's fingerprint, and does not try to
  catch the /brag pair; the triage mark (b) is what catches that kind.
- No automatic detection of a "second copy" by triage: the mark is the session's own judgment, as the free-text note is
  today. Triage gains a way to record it, not a detector.
- No change to how tickets are split across workers (the card's alternative, "triage sends copies to one worker", is not
  chosen).
- Nothing is deleted, superseded, retired, merged or edited automatically, staged or filed, ticket or entry.
- No audit of pairs already inside the existing wiki: "the whole existing wiki" is what a run's additions are compared
  AGAINST, not an all-against-all sweep.
- No second fingerprint, no stored fingerprint index, no semantic or embedding comparison, no PDF or image content
  comparison beyond today's exact-copy layer.
- The already-promoted /brag pair in agentic-design is not repaired here (that notebook's own lint finding).
- The ingester still never runs `--unsure-yes` or any release; only the user's yes releases a hold.

## Decisions

Ordered by how much the answer changes what gets built; Decisions 1 to 3 matter most. Each is askable alone.

1. **Decision (matters most), half (b): a ticket triage marks "second copy" — is it still ingested and then held, or not
   ingested at all?** Recommended: still ingested and staged by its worker, then held from promotion with the mark's
   reason shown to the user; Mark's words are "holds that entry", triage's own rule is "never drops an item ... its reader
   decides", and a wrong call (triage often judges from a report, not the raw) then costs a release, not a lost source.
   The cost is that a worker reads a copy it will not be allowed to promote. Alternative: the ticket stays unread in its
   bucket, listed for the user in the report (a ticket is never deleted), and is ingested in a later cycle only after the
   user's yes: nothing wasted on a true copy, but a wrong call delays a good source by a cycle and the user must act
   before anything exists to read.

2. **Decision (matters most), both halves: what "hold" means for a staged entry and for one already filed.**
   Recommended: a staged entry is held from promotion (it stays in `_inbox/proposed/`, `wiki-promote.py` will not promote
   it, `--check` names it, ⚠️ Needs you lists it with the entry it is a copy of and why it was held) until the user decides:
   **keep both** (the user's yes releases it, as `--unsure-yes` does for an unsure repo) or retire or reject it themselves
   (the retire-not-delete rule). An entry already filed (a `--direct` run, or an earlier promote) is only reported with
   both slugs; no filed entry is edited. Alternative: report-only for staged entries too (no hold, no new refusal in
   promote), so a `confirm_before_promote: false` cycle would still promote the copy.

3. **Decision (matters most), both halves: one kind of hold in promote for the triage mark and the fingerprint check, or two.**
   Recommended: one kind, "possible duplicate", with a reason line saying how it was found (marked by triage as a copy of
   `<source>`, or `N%` of the same text as `<entry>`), one release (the user's yes), one line in ⚠️ Needs you; an entry
   found by both ways is one hold, one line. Alternative: two kinds, each with its own release command and report
   wording (more precise, but two things for the user to learn and two additions to `wiki-promote.py`, the report skill and
   their docs).

4. **Decision, half (b): what the mark names as the first copy.** Recommended: the first copy's **source URL** (the
   same identity every duplicate check already uses, `source_key`), because a ticket's file moves to `done/` and an
   entry may carry a slug the ticket never had. Alternative: the first copy's ticket file name (easy while it waits,
   stale after it is ingested).

5. **Decision, half (b): what happens when a mark names a first copy the notebook does not know.** Recommended: the
   triage command refuses it (exit 2, saying so) when no ticket (pending, any bucket, done) and no entry (`wiki/`,
   `_inbox/proposed/`) has that source, so a mistyped link fails loudly at triage rather than holding an entry for no
   reason. Alternative: accept any text and record it as written (as the free-text note is today), the reader checking
   it later.

6. **Decision, half (b): the first copy produced no entry (its fetch failed, it was left for retry, it is in another
   reader's bucket not read this run).** Recommended: the second copy is held anyway, and the report line says the first
   copy has no entry yet, so the user decides with that in view (the run cannot tell failed from not-yet). Alternative: the
   hold is dropped when the first copy has no entry by the time the run finishes, and one line in the report says the
   marked copy was filed normally because its first copy never arrived.

7. **Decision, half (a): when exactly "when a run finishes" is.** Recommended: right after the workers hand back, in
   Step 2.5 beside the existing staging check, before the checker (Step 2.6, whose agents cost money) and before any
   promotion. That covers entries staged this run and entries `--direct`-filed this run. Alternative: also, or instead,
   after Step 5.5 promotes, so "filed" includes this run's promoted entries (a pair found then can only be reported, not
   held).

8. **Decision, half (a): which of a fingerprint pair is "the second".** (For a triage mark the marked entry is the second
   by definition.) Recommended: by the raw's `fetched_at`, falling back to file modified time, then entry name; an older
   entry in the wiki is always the first. For the /brag pair that holds the Oct 22 reel, which is also triage's "second
   copy". Alternative: by when the entry was staged, or by the source's upload date (the lint suggested "keep the earlier
   upload").

9. **Decision, half (a): what counts as "everything the run added".** Recommended: the entries named in this run's own
   `update.json` (staged or `--direct`-filed); leftover staged entries from earlier runs count only as part of "the
   existing wiki" compared against, so a leftover is never newly held by this run. Alternative: check every entry in
   `_inbox/proposed/` each run (a pair the user already released would come back unless a release is remembered).

10. **Decision, half (a): do partial overlaps (50-85%) show up?** Recommended: shown as a `Warning:` line in the report
    beside the held ones, never held, as the per-source check treats them today. Alternative: not shown at all.

11. **Decision, both halves: what the user sees and where.** Recommended: one line per held entry under ⚠️ Needs you in
    Step 8: the held entry's slug, the entry or source it copies, how it was found (triage mark, exact copy, `N%` of the
    same text) and what releases it; no new section and no new step file in the run folder (the hold and its reason live in
    the entry's sidecar). Alternative: a step file of its own (`dedup.json` + `.md`, a new row in the cycle step-return-format
    contract doc) and its own report section.

12. **Decision, half (a): an entry with no readable `raw_path`.** Recommended: skipped by the check and counted in one
    line ("N entries had no raw to compare"). Alternative: skipped silently.

13. **Decision, half (b): undoing a wrong mark.** Recommended: routing the ticket again without the mark clears it
    (rewritten in place, logged), as a wrong bucket call is fixed today; an entry already held is released by the user's
    yes. Alternative: a separate unmark command, which keeps the history explicit but adds a command to learn.

## Size proposal (for the `Size:` line at the checkpoint; the production-file count is shown, not deciding)

Proposed: **full**. Mark's route adds a new mechanism in triage (a structured mark on a ticket, carried to the staged
entry) and in promote (a new kind of hold), so criteria 1 (open design decisions), 3 (a sidecar/ticket field), 4 (it
writes holds into live staged sidecars) and 6 (promote's list of holds grows) do not hold as small.

Production files likely in `## Scope` (shown, not deciding), about 11-14: `scripts/_raw_dedup.py`, `scripts/wiki-promote.py`,
`scripts/wiki-triage.py`, `scripts/wiki-update.py` (the flag that carries the mark into the sidecar),
`scripts/wiki-cycle-scope.py` (or the script the cycle calls), `skills/wiki-cycle/SKILL.md`, `skills/wiki-triage/SKILL.md`,
`skills/wiki-update/SKILL.md`, `agents/wiki-ingester/AGENT.md`, `skills/wiki-promote/SKILL.md`, `skills/wiki-report/SKILL.md`,
their `wiki-seed/` usage pages, and a CHANGELOG row; plus the tests (a script test per half, a wiki-cycle and a
wiki-triage skill-test case and their baselines). Re-install after (`-RefreshOnly`, then `--mode status`).

## Not found / not verified
- The workers' timing for the /brag pair (which entry staged first): only `update.md`'s table is on record.
- Whether the ingester acts on a ticket's `retry` field (not found in `agents/wiki-ingester/AGENT.md`).
- The `update.json` field layout (which key lists a run's staged slugs): not read.
- `skills/wiki-report/SKILL.md`, `skills/wiki-promote/SKILL.md` and the `wiki-seed/` pages were located by search, not read in
  full.
