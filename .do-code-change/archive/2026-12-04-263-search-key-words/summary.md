# 2026-12-04 263-search-key-words — a delegated ingest worker retries a timed-out search once, then fails the item; the session still stops

## TL;DR
`skills/wiki-update/SKILL.md:41` told every caller to stop and report when a search timed out (exit 124), while `agents/wiki-ingester/AGENT.md:144-147`, the file a delegated worker is started from, already said to wait a minute and try once more. The skill now says a delegated ingest worker (one searching with `--caller wiki-ingester`) waits a minute, runs the same search once more with the same words and names the retry in the item's Notes, and on a second 124 fails the item as `failed: full search unavailable` with the fewer-workers note; an interactive session, a preflight failure, exit 75 and a search that prints an error still stop and report, and no keyword fallback was added. Mark's call (2026-12-04): "yes thats a perfect fix" for the retry, "first time it times out we retry, then we report if it happens again" for the plain same-words retry; the card's key-words rewording was dropped. The run ended with two named exceptions Mark accepted (tests: no model case, the paid red-then-green waived; in scope: no baseline captured, read by hand), the work kept on main, not installed (task #269 deploys); the living decision and architecture pages were revised at the finish.

## What changed
- A delegated ingest worker that gets exit 124 retries once, and the session's rule is untouched
- The CHANGELOG records the change
- PENDING.md carries a row for it
- (Step 4, the standing paid red-then-green on both models, dropped: Mark's waiver, see What was verified)

New tags: none (`wiki-update`, group skills, already in the README's table).

## Why: decisions and exclusions
### Decisions

All settled 2026-12-04 (checkpoints.md, "Requirements confirmation").

1. **A worker retries once after a 124.** Mark, put the choice (one retry for a parallel ingest worker, then stop and report as failed; the interactive session unchanged) against deleting AGENT.md's retry: "yes thats a perfect fix". This narrows the 2026-09-13 decision and `wiki-update/SKILL.md:41` for `--caller wiki-ingester` workers only, on Mark's word.
2. **The retry runs the same search again; no rewording into key words.** Put as same words (recommended: 33 of 72 timed-out queries were already 6 words or fewer, 51 of 72 timed out with the slot free, same-words retries recovered 15 of 15 counted) against the card's key-words retry. Mark: "yeah first time it times out we retry, then we report if it happens again" — a plain retry, nothing about words. So no "search with key words" text is added to wiki-update step 3, wiki-search or the helper's docstring.
3. **`agents/wiki-ingester/AGENT.md:144-147` is the rule the other text aligns to** (it already says: wait a minute, try once more, then `failed: full search unavailable` and the fewer-workers note). It follows from 1 and 2; AGENT.md changes only if its wording must, to match the skill.
4. **The helper's 124 message and code stay unchanged.** Stated to Mark as the orchestrator's call unless he objected; he did not. The message stays true for a session; the skill text governs for workers.

### Exclusions

- No change to `wiki-discover/SKILL.md:111` (its 75/124 stop-and-report stays): the request names wiki-update, the helper's docstring and wiki-search only; 0 of 72 logged timeouts came from discover.
- No change to the interactive session's rule: a person's `/wiki-update` run still stops and reports on 124.
- No keyword fallback, no `qmd search`, no grep or other substitute for a failed full search (2026-09-13 decision; 240 Exclusion). A retry is the same full search with other words.
- No new or longer timeout, no timeout that scales with query length or slot wait (the suggestion's alternative), no change to the slot count, to the worker cap of 4 (2026-10-19 decision) or to `-k`/`-C`.
- No code change to `wiki-qmd-query.py` beyond its docstring, unless Decision 4 says otherwise: no exit-code change, no automatic shortening of a query, no retry inside the helper.
- No change to `/wiki-cycle` (its fallback-reporting rule already covers a retried search) and no change to its worker-count rule.
- Not task #264 (layout-first lookup before search) and not the 2026-11-26-02 worker that swapped a search for grep: both in `parked.md`.
- The living pages in the notebook (`project/architecture/40-search-and-indexing.md`, the 2026-09-13 decision, `ingest-worker-cap-stays-at-four`) are updated at wrap-up once the change is confirmed (Mark, 2026-12-03, "decision pages reflect the code"), not in this change's diff.

Parked (parked.md, for Mark to put on his own list): task #264 (layout-first lookup); a worker that swapped a failed search for grep in cycle 2026-11-26-02 (enforcing "no substitute"); whether `wiki-discover` wants the same retry (0 of 72 logged timeouts came from it); a query-length against run-time measurement over the whole search log; GPU transcription sharing the three slots with workers' searches; exit 75 for workers (AGENT.md retries it, the skill says stop; 0 events in 7,743 logged searches).

## What the review found
One round, 11 findings; three blocking (standards-1, spec-1, spec-2), all closed; 8 non-blocking, none left to do in this change.

- standards-1 (important): no red-then-green case for a behavioural skill change — addressed (recorded as Mark's waiver in CHANGELOG and PENDING, his words quoted; the run's gate then put the waiver to him and he accepted it)
- standards-2 (suggestion): CHANGELOG says the install is deferred to #269 although CLAUDE.md names one refresh — open in the ledger (the deferral is recorded and named, task #269)
- standards-3 (suggestion): PENDING says "Aligns the skill to AGENT.md:144-147", which overstates the match — fixed in the record ("aligns on 124, adding the Notes clause; exit 75 unmatched (parked)"); ledger item still open
- standards-4 (suggestion): the worker exception sits inside the one "no fallback" bullet — open (the sentence is Mark-confirmed pinned text)
- standards-5 (nit): the new sentence carries no "On a full machine" scope — open (it already sits in the full-machine rule)
- standards-6 (nit): CHANGELOG heading says "parallel", the sentence says "delegated" — fixed in the record (heading says "delegated"); ledger item still open
- standards-7 (nit): PENDING Skill cell is a description, not a skill name — fixed in the record (`wiki-update`, source note moved to Change); ledger item still open
- spec-1 (important): `wiki-search/SKILL.md:36` tells workers to stop on any failure, which the plan said it did not — wontfix, `VERDICT: spec-1 FALSE POSITIVE — gate 2 (Reachability) FAIL: ...` (its "stop and report" is the GPU/CUDA check; its "workers alike" is about search mode, no keyword fallback; no contradiction for a 124)
- spec-2 (important): CHANGELOG and PENDING call the paid-run skip "Mark's waiver" while checkpoints.md says "read as" — addressed (his words quoted; put to him again at the pre-finish gate, "all sound good")
- spec-3 (nit): PENDING says the fake `qmd` was deleted unrun, but it was smoke-tested — fixed in the record; ledger item still open
- spec-4 (suggestion): skill says stop on exit 75 for workers while AGENT.md retries it — open, parked (never seen in 7,743 searches)

## What was verified
Verified by the architect (not the implementer). The install / `-RefreshOnly` is a named deferral to task #269 and was not run.

tests: FAIL — approved exception, named. No proving command exists: the plan's Testing Decisions name no seam for a prose change, and step 4 (the paid red-then-green on both models, the standing default of `tests/skills/README.md`) did not run. Waiver recorded in `checkpoints.md` ("Plan confirmation amended: the paid run waived") and in `CHANGELOG.md:17` and `tests/skills/PENDING.md:28`, quoting Mark: "thats just testing if we can wait. it doesnt really do what we want". The verifier noted the approval was first the orchestrator's reading of Mark's messages (his last explicit plan answer was "run it"); at the pre-finish gate Mark answered "all sound good" to "OK to finish with those two exceptions?", which makes the tests waiver his explicit word.

diff-contains-fix: PASS — `git diff a8043d9 --stat` lists `skills/wiki-update/SKILL.md` (1 added, 1 removed), `CHANGELOG.md` (+8) and `tests/skills/PENDING.md` (+1), each of the three files the plan's steps name, all committed. The one hunk in SKILL.md (`@@ -41 +41 @@`) keeps every word of the removed line and adds the parenthesis `(a delegated ingest worker's 124 is the one exception, below)` and the pinned sentence, read word for word against plan.md and against `agents/wiki-ingester/AGENT.md:144-147`. `git diff a8043d9 --stat -- scripts` printed nothing.

findings-addressed: PASS — `review-ledger.py query --diff-base a8043d9 --cap 3`, exit 0, "review-ledger: met - no open blocking item, every verdict current (3 closed, 8 non-blocking), 1 round(s)". The three blocking items: standards-1 `addressed`, spec-2 `addressed`, spec-1 `wontfix` with the fp-check line recorded. Note beside the layer: standards-1's fix asked either to run the cases or to add a waiver clause to `tests/skills/README.md`; neither happened, the item closed on the recorded waiver.

frozen tests: PASS — the run froze no test (a prose change); the run's own file exits 2 (not checked, no record). The project record `.do-code-change/test-freeze.json` was checked: "frozen-tests layer: PASS — 698 entries checked, all match or unfrozen with a reason (34 retired: deleted on purpose) (324 frozen green, each with its reason)", exit 0. This PASS covers earlier changes' tests only.

coverage: PASS — every row is manual per plan.md `## Testing Decisions` ("Seam: none that a script can reach"), with the manual check named and run; no row is `existing`, and the Invariants have no tests either, each pinned by the mechanical Grep or count run at verify (the four Greps on line 41; `keyword` 4 times before and after; no `key words`; empty `--stat` for files outside Scope and for the helper).

bar unmoved: PASS — `floor-guard.py --base a8043d9`, "floor-guard: clean (10 added, 1 removed lines checked)" / "floor-guard: exit 0 - clean: no move lowers the bar".

in scope: not checked — `scope-guard.py check`: "scope-guard: cannot check - no scope-baseline.json ... (run `scope-guard.py baseline` at the start of implement)", exit 2. No baseline was captured at implement (the orchestrator's miss) and one cannot be captured after the change. By reading, `git diff a8043d9 --stat` names only `CHANGELOG.md`, `skills/wiki-update/SKILL.md`, `tests/skills/PENDING.md` and the run's own files, all inside `## Scope`. Approved exception, Mark: "all sound good".

tests-bite: off — on demand by project setting (decided by Mark, 2026-11-20): `prove_tests_bite.py --check --base a8043d9`, "VERDICT: OFF", exit 4. No Python changed.

Not verified: how a model reads line 41 (no model case ran; the next real cycles' receipts are the check, logged in `tests/skills/PENDING.md`); the install; "15 of 15 counted timeouts recovered on one retry" (a Fact in requirements.md, not re-read).

VERDICT: FAIL — tests, in scope (both named exceptions approved by Mark at the pre-finish gate, 2026-12-04)

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-04-263-search-key-words/`.

- [budget.json](../../../raw/code-changes/2026-12-04-263-search-key-words/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-12-04-263-search-key-words/checkpoints.md)
- [parked.md](../../../raw/code-changes/2026-12-04-263-search-key-words/parked.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-04-263-search-key-words/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-12-04-263-search-key-words/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-04-263-search-key-words/readonly-red-team.json)
- [requirements.md](../../../raw/code-changes/2026-12-04-263-search-key-words/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-04-263-search-key-words/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-04-263-search-key-words/review-ledger.json)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-04-263-search-key-words/review-report-round-1.md)
- [run.json](../../../raw/code-changes/2026-12-04-263-search-key-words/run.json)
- [verification-result.md](../../../raw/code-changes/2026-12-04-263-search-key-words/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- revises: none (the change it narrows is [2026-11-15 240-report-fallbacks](2026-11-15-240-report-fallbacks-the-cycle-s-report-names-every-fallback-from-the.md), whose "stop-and-report is not softened" now has one named exception for a delegated worker's 124, on Mark's word; that record stays as it was)
- [Everyone uses the full search, fewer workers, never keyword (2026-09-13)](../decisions/full-search-for-every-caller-fewer-workers-not-keyword-2026-09-13.md), the decision this change narrows for workers' 124 and which was revised at this finish
- [40 Search and indexing](../architecture/40-search-and-indexing.md), the living page revised at this finish
- [The ingest-worker cap stays at four (2026-10-19)](../decisions/ingest-worker-cap-stays-at-four-2026-10-19.md), unchanged: the fewer-workers remedy it names is the note a failed item carries
