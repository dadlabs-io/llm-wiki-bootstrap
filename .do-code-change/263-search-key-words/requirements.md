# Requirements: ingest workers search with key words; one retry on a 124 (task #263)

Run `263-search-key-words`, fixed point a8043d9. Clarify step, written 2026-12-03. Nothing here is confirmed by the requester yet: every `## Decisions` entry is open until put to Mark.

## Facts

### The request and where it came from
- user confirmed (task #263 card, wiki `tasks/263-ingest-workers-search-with-key-words-one-retry-on.md`; Mark accepted it 2026-12-01 per the suggestion file's "Decision (2026-12-01, Mark): accepted as task 263"): "Change: search with the key words (wiki-update step 3, wiki-qmd-query.py docstring, wiki-search SKILL.md:36); under parallel workers only, on a 124 retry once with the key words, then stop and report. Route: a wiki-update case red then green on both models (paid, under ~10 dollars), re-install."
- found in `raw/skill-suggestions/2026-12-01-mixed/proposals.md` P6: the Change line adds "(about 4-6)" key words; its only evidence is `RF/update.md:146`: "Search: several 124 timeouts on long queries with the 3 GPU slots shared; workers retried with short queries; worker-1 asked for fewer parallel workers." (RF = agentic-design `_inbox/reports/2026-10-30/2026-10-30-01/`).
- found in `raw/skill-suggestions/2026-12-01-mixed/wiki-search--wiki-qmd-query-py-timed-out.md`: worker 1 of cycle 2026-10-30-01 (11 YouTube items) met exit 124 on "longer multi-clause queries" with all 3 slots busy; "the same idea phrased in 4-6 words then ran in about 30 s; worked around on items 7, 8 and 9 by rephrasing". One worker's own account, 3 items. Its proposed fix: "keep search terms short, or scale the timeout with queue wait / query length".
- found in the same file: task #264 ("investigate layout-first lookup before search, Mark's idea") was accepted beside #263; it is a separate task (see `parked.md`).

### What the shipped text says today (the rule being changed)
- found in `skills/wiki-update/SKILL.md:41`: "On a full machine, if the preflight fails, or the search helper exits 75 (GPU busy after retries) or 124 (timed out), stop and report it; never switch a machine to keyword to get past a failure." Step 3 (line 52) says "3 to 5 key terms from the source"; line 54: "Parallel workers add `--caller wiki-ingester --compact`".
- found in `agents/wiki-ingester/AGENT.md:144-147`: "If a search exits 75 (GPU still busy after retries) or 124 (timed out), wait a minute and try once more; if it fails again, mark the item **failed: full search unavailable** (it is re-run later, never filed without its cross-links) and say in the receipt that the batch needs fewer parallel workers." Line 126: "3-5 key terms". So the worker's own agent file already allows one retry after a minute, and `wiki-update/SKILL.md:41`, which the worker reads in full, says stop. The two disagree today, and neither says to change the query. (The card's "the workers' retry broke the rule" is therefore true only of SKILL.md:41, not of AGENT.md.)
- found in `skills/wiki-search/SKILL.md:36`: the 120-second timeout, the three GPU slots, "a fourth caller waits for a slot", "the remedy is fewer parallel workers". No word on query length.
- found in `scripts/wiki-qmd-query.py` (docstring lines 1-99; message at lines 961-967): the docstring says "124 = timed out" and "when the GPU is full, searches wait their turn". At a timeout the helper prints "qmd query timed out after 120s (process tree killed) — stop and report; run the --preflight GPU check" and exits 124. No test greps that message (`tests/` search for "process tree killed" and "stop and report": no match).
- found in `skills/wiki-discover/SKILL.md:111`: "Full machine: GPU slot + timeout, exit 75/124 is a stop-and-report, not a fallback." A third place stating the stop rule; discover searches are parallel too (log: 151 discover searches in cycle 2026-09-14-01 per its report).
- found in `skills/wiki-cycle/SKILL.md:71`: the report names "a script run again after exit 75" and "a timeout worked around by another tool" as fallbacks; `.do-code-change/archive/2026-11-15-240-report-fallbacks/requirements.md` Decision 5 (Mark, 2026-11-15): a worker names any fallback it used in the receipt's Notes and the orchestrator copies it into the report.
- found in `skills/wiki-update/fetchers.md:107`: speech transcription "takes one of the search's GPU slots"; and `update.md:146` of the 2026-10-30-01 cycle: "YouTube: every subtitle request 429, all 11 transcribed locally". So that cycle ran GPU transcription on the same three slots as its searches.

### Earlier records on this subject
- earlier change `2026-11-15-240-report-fallbacks`: Exclusion "No change to which fallbacks are allowed ... the 2026-09-13 rule stays: on a full machine a failed full search is stop-and-report, never a keyword downgrade"; Decision 1 (Mark, 2026-11-15): "the stop-and-report rule is not softened". Its Fact quotes the 2026-09-13 decision: "a failed full search is 'stop-and-report (exit 75 after retries, 124 on timeout)'".
- wiki `project/decisions/full-search-for-every-caller-fewer-workers-not-keyword-2026-09-13.md` (Mark's words: "if we have to fall back fall back to fewer agents running in parallel"; "We dont need to make it faster and lower quality"): "The interactive session and workers alike: a failed full search is stop-and-report (exit 75 after retries, 124 on timeout)". This is what a worker retry on 124 touches.
- wiki `project/decisions/ingest-worker-cap-stays-at-four-2026-10-19.md`: the cap of 4 workers stays; "If `--stats` starts showing gpu-busy failures or median waits near the search time, revisit." (2026-10-19 counts: 5,630 searches, 41 timeouts.)
- wiki `project/decisions/word-pair-keyword-search-on-every-machine-2026-10-02.md`: the helper already derives key words from the query for its own keyword step (`key_terms()`: stop words dropped, at most 8). The full search receives the query as typed.
- wiki `project/architecture/40-search-and-indexing.md:88, 231, 259`: the living page restates "timeout exits 124", "never fall back ... A GPU failure exits 75 and a timeout exits 124".
- no earlier change record and no wiki entry on search query length, or on a retry with other words, was found (Grep of `.do-code-change/archive/**/requirements.md` and `<notebook>/` for exit 124, GPU slot, key words, query length).

### How a timeout happens in the code (found in `scripts/wiki-qmd-query.py`)
- `run_search` (lines 370-397) takes a GPU slot first (`acquire_slot`, waits up to `--max-wait` 900 s), then starts `qmd query` under `--timeout` 120 s. The 120 s counts the `qmd query` run only, not the wait for a slot. The card's "wait for a GPU slot past the 120 s timeout" does not describe the code.
- a timeout is never retried by the helper (returns at once with outcome `timeout`, exit 124); only GPU-full errors are retried, with back-off.

### Occurrence count (how often 124 happens)
Source A, the search log `C:/Users/mark/.cache/wiki-qmd/searches.jsonl` (this machine, all callers, query cut at 80 characters), read with Grep:
- 72 timeout rows (`"outcome": "timeout"`, rc 124, run_s 120.6 to 121.8), 2026-09-23 to 2026-11-26. By caller: wiki-ingester 63, question-set 7, triage 1, session 1, discover 0.
- 20 of them on 2026-10-30 (19 wiki-ingester, 1 session), against 487 ok searches that day; 55 of the 487 ok searches took 60 to 119 s.
- 51 of the 72 show `waited_s` 0.0 (the slot was free; the 120 s was spent in the search itself); 21 waited 1 to 143 s first.
- query length, hand-counted words: 33 of the 72 had 6 words or fewer, 13 had 4 or fewer ("supercompiler AI coding", "Karpathy autoresearch", "XML tags prompts", "Ollama local model serving", "Claude Managed Agents cookbook"). Longest 14. Count is by eye, off by one or two at most.
- 5 queries were run again unchanged after a timeout and timed out again: "guardian agents runtime oversight confidence thresholds redact escalate block" (3 times, 12:57, 13:00, 13:05 on 2026-10-30), "Claude Managed Agents cookbook", "prompt templates Instagram carousel", "Context7 Graphify 21st MCP Strix", "Jerry PM treat Claude like a junior teammate brief plan review the diff" (twice each; the last two on 2026-11-26).
- the one logged rewording after a timeout: 2 minutes after the third "guardian" timeout, "guardian agent that supervises other agents" (6 words) ran ok in 27.8 s (13:07:28). Other slow ok searches that day: "Anthropic AI-native SDLC playbook" (4 words) 60.1 s, "OpenAI Agents SDK first agent Python" (6) 108.4 s, "prompting Claude Opus 5.5 rules" (5) 112.9 s.
- timestamps cluster (3 timeouts within 36 s on 2026-10-05 19:06; 7 in 9 min on 2026-10-06 11:13; 5 on 2026-11-26 03:05 to 03:18).

Source B, cycle reports in `agentic-design/_inbox/reports/` (every report whose update/scratchpad/run report mentions a search timeout):

| Cycle | Timeouts it reports | Source line |
|---|---|---|
| 2026-09-23-01 | 1, retried ok | update.md:31 |
| 2026-10-05-03 | "several", re-run; one entry filed with 2 of 4 planned searches | update.md:26, 44 |
| 2026-10-09-01 | 3, each passed on retry | 2026-10-09-01-run-cycle-report.md:46 |
| 2026-10-11-01 | 5, each retry succeeded | update.md:57 |
| 2026-10-12-01 | 3 (exit 124; workers 1, 2, 4), each retried once and succeeded | update.md:34 |
| 2026-10-16-01 | 2, each retried and completed | update.md:33 |
| 2026-10-30-01 | "several" (log: 20 that day); workers retried with short queries | update.md:146 |
| 2026-11-10-01 | 1 (exit 124, worker 2), retry ok | update.md:14 |
| 2026-11-26-01 | not counted (log: 7); "why full search timed out under GPU contention shared by four workers" | run-cycle-report.md:101 |
| 2026-11-26-02 | not counted (log: 3); worker 1 one retry, worker 3 one search replaced by grep, worker 4 ran 3 of 5 planned searches | update.md:15 |

- counted in reports: 15 timeouts across 6 cycles (1+3+5+3+2+1), every one recovered on one retry. Four more cycles say "several" or give no number. Cumulative figures the reports quote: 8 (2026-10-05-02), 13, 21, 38 (2026-10-12), 60 (2026-10-30) lifetime timeouts; 6,318 logged searches at 2026-10-30, so about 1% of searches.
- not shown by any source: whether long queries time out more often than short ones across the whole log (ok-search run time against query length was not computed: no tool here sums a log), and what share of the key-words retries succeed (one logged case).

### Unchanged cases the change must keep
- found in `agents/wiki-ingester/AGENT.md:144-147`: the one-minute wait before a retry, the item "failed: full search unavailable" when the retry also fails, and the receipt note that the batch needs fewer parallel workers.
- found in `skills/wiki-update/SKILL.md:41`: on any machine, a search that prints an error instead of results ("no qmd collection", an unknown notebook) is stop and report; a preflight failure on a full machine is stop and report; never a keyword switch.
- found in `scripts/wiki-qmd-query.py`: exit codes (0, 2, 75, 124), the 120 s default, the three slots, the retry of GPU-full errors, "NEVER a fallback to `qmd search`".
- found in `skills/wiki-update/SKILL.md:54` and `tests/skills/wiki-update/trajectory_rules.py`: every search names `--notebook`, is never cut with `head`/`tail`, never `-k` below 30; a retry keeps all of these.
- found in `tests/skills/wiki-update/check.py:1753-1759`: the suite's own checks count only `outcome == "ok"` rows of the helper log and require `k` of 30.

### Follows from a stated rule (shown at confirmation, not asked)
- follows from the card, "under parallel workers only": the retry is for a `wiki-ingester` worker (the same marker `SKILL.md:54` uses, `--caller wiki-ingester`); an interactive `/wiki-update` session keeps stop and report on 124. Everything else about 75 stays as written.
- follows from the card, "retry once ... then stop and report": a second 124 on the retry ends the item as `failed: full search unavailable` (AGENT.md:145-147), no third try, no keyword search, no grep in its place.
- follows from earlier change `2026-11-15-240-report-fallbacks` Decision 5 (Mark, 2026-11-15) and `wiki-cycle/SKILL.md:71`: a worker that retries on a 124 names it in its receipt's Notes and the cycle report lists it; this change adds no new reporting.
- follows from `tests/skills/README.md` ("A **behavioural** change to a skill ... is installed once its new cases run red then green ... on both models"; "two `fresh` cases"; "The session that changes a skill never writes or edits the cases that grade its change"; "Honour rule: the editing session does not read the suite's cases"): the cases come from the `eval-case-writer` agent, run red then green on sonnet and opus, then the SOP (`-RefreshOnly`, `--mode status` current), a CHANGELOG entry and the usage pages (`CLAUDE.md`, Conventions).
- follows from Mark's standing rule, "no paid or model run without his explicit go": the red-then-green run is recorded as an estimate and is not run by this step.

### Cost estimate of the paid run (recorded, not run)
- found in `tests/skills/.results/wiki-update/20261128-182920-red-green-2044b6b/report.md`: one case, two models, old copy and new, 4 sessions: "$4.17 in all, 14 min" (sonnet $0.47 and 2.6 min, opus $1.62 and 4.1 min per new session).
- so two fresh cases about $8.3 and 28 min; one case about $4.2. A rerun for noise adds the same again. A case that has to hang a search for 120 s to make a real 124 adds about 4 minutes a session, little money. Inside the card's "under ~10 dollars" for one or two cases; a rerun or a third case goes over.
- found in `tests/skills/wiki-update/check.py` (read whole): the sandbox sets `WIKI_QMD_INDEX` and `WIKI_QMD_CALLER` only. Nothing makes the helper exit 124 (no fake `qmd`, no timeout variable; `--timeout` is the helper's own flag, default 120). Making a 124 in a case is a test-seam question for the plan and `eval-case-writer`, not decided here.

## Exclusions

- No change to `wiki-discover/SKILL.md:111` (its 75/124 stop-and-report stays): the request names wiki-update, the helper's docstring and wiki-search only; 0 of 72 logged timeouts came from discover.
- No change to the interactive session's rule: a person's `/wiki-update` run still stops and reports on 124.
- No keyword fallback, no `qmd search`, no grep or other substitute for a failed full search (2026-09-13 decision; 240 Exclusion). A retry is the same full search with other words.
- No new or longer timeout, no timeout that scales with query length or slot wait (the suggestion's alternative), no change to the slot count, to the worker cap of 4 (2026-10-19 decision) or to `-k`/`-C`.
- No code change to `wiki-qmd-query.py` beyond its docstring, unless Decision 4 says otherwise: no exit-code change, no automatic shortening of a query, no retry inside the helper.
- No change to `/wiki-cycle` (its fallback-reporting rule already covers a retried search) and no change to its worker-count rule.
- Not task #264 (layout-first lookup before search) and not the 2026-11-26-02 worker that swapped a search for grep: both in `parked.md`.
- The living pages in the notebook (`project/architecture/40-search-and-indexing.md`, the 2026-09-13 decision, `ingest-worker-cap-stays-at-four`) are updated at wrap-up once the change is confirmed (Mark, 2026-12-03, "decision pages reflect the code"), not in this change's diff.

## Decisions

Most important first. 1 is the one that changes what is built; 2 depends on 1; 3 and 4 depend on 1 and 2.

1. **(Matters most. A reversal.) May a worker retry once after a 124?** It reverses the 2026-09-13 decision ("The interactive session and workers alike: a failed full search is stop-and-report (exit 75 after retries, 124 on timeout)") and relaxes `wiki-update/SKILL.md:41` for workers; `AGENT.md:144` already does it in practice. I recommend yes: one retry, still the full search, then stop and report as `failed: full search unavailable`; the interactive session unchanged. Alternative: keep stop and report everywhere, which means deleting the retry from `AGENT.md:144-147` too (the batch then loses an item on any 124; the reports show 15 of 15 counted timeouts recovered on one retry).
2. **(Follows from 1.) What does the retry change: the words, or nothing?** The card says retry with the key words (about 4-6). The evidence is thin and mixed: for it, one logged rewording ran in 27.8 s after three timeouts of the same 9-word query, and one worker says the same for items 7 to 9; against it, 33 of 72 timed-out queries had 6 words or fewer, same-words retries timed out again 5 times and succeeded 15 of 15 in the counted reports, and slow ok searches (60 to 119 s) include 4 and 5-word queries, with timeouts clustered in time, the slot usually free (`waited_s` 0.0 in 51 of 72), and GPU transcription sharing the slots in the 2026-10-30 cycle. I recommend shipping the key-words retry as the card says, worded as "shorter queries have run faster; a 124 is retried once with the 4 to 6 key words", with no claim about the cause (nothing says slot wait, query expansion or contention is it). Alternative: keep AGENT.md's same-words retry after a minute and add nothing about words (the least change; a retry of the same words has failed 5 times in the log), or measure run time against query length over the log first (a script; not done).
3. **(Follows from 1 and 2.) Is `agents/wiki-ingester/AGENT.md:144-147` in this change?** It is not in the card's file list, but it holds the worker's current retry rule ("wait a minute and try once more") beside the new one. I recommend yes: one wording in `wiki-update` step 3 for a `--caller wiki-ingester` worker, and AGENT.md's lines changed to match (keep the minute's wait and the failed-item outcome). Alternative: leave AGENT.md as is, which leaves a worker two retry rules that differ.
4. **(Follows from 1 and 2.) Does the helper's own 124 message change?** It prints "stop and report" at each timeout, which a worker will see beside a skill that tells it to retry once. I recommend leaving the script unchanged apart from its docstring, as the card names it, and letting the skill text govern for workers; the message stays true for a session. Alternative: reword the message to name the worker retry (a script change, a test, and a wider review, since every caller of the helper reads it).

Assumptions I am making until told otherwise (not asked): the new cases are two `fresh` ones from `eval-case-writer` run red then green on sonnet and opus, about $8.3 (above); how the sandbox produces a 124 is for the plan, and a seam may be needed in `tests/skills/wiki-update/check.py`.

## Size (proposed; Mark may always choose full)

**Size: full.** Criterion by criterion, per `WORKFLOW.md` "Two sizes", with the production-file count shown beside them and not deciding: 4 production files on the recommended route (`skills/wiki-update/SKILL.md`, `skills/wiki-search/SKILL.md`, `agents/wiki-ingester/AGENT.md`, the docstring of `scripts/wiki-qmd-query.py`), plus usage pages, CHANGELOG and the test files.

1. No open design decision (`plan.md`'s `## Decisions needed` is "none"): not yet known. Four Decisions are open here, and the plan has one more question of its own (how the sandbox gets a 124). Holds only if all four are answered as recommended and the plan adds none.
2. Nothing outside the change uses what it changes: probably holds on the recommended route (prose and a docstring; no function, constant or interface changes). The same stop rule is restated in `wiki-discover/SKILL.md:111` and `wiki-cycle/SKILL.md:71` and the usage pages, which the plan's caller search must read. It fails if Decision 4 rewords the helper's message (every caller of the helper reads it).
3. No schema change or migration: holds.
4. No write to live data outside the tests: holds. The red-green sessions use the sandbox's own qmd index; each run appends lines to the real `~/.cache/wiki-qmd/searches.jsonl` under a per-case caller, as the suite does today.
5. No file the review triage would rate HIGH (auth, authz, sessions, tokens, crypto, payments, external calls): holds as far as I can tell; the script's edit is a docstring and it starts only a local `qmd` process, no network call. The review triage decides.
6. No existing refusal changed: **fails.** "On exit 124, stop and report" (`wiki-update/SKILL.md:41`) is a recorded stop rule (2026-09-13 decision; 240 Decision 1 "not softened"), and Decision 1 relaxes it for workers. It is not a keyword downgrade, which is the part 240 protected, but the rule itself changes. Small is arguable only if the change is read as aligning `wiki-update` with the retry `AGENT.md` already allows; I propose full anyway.

## Not read, or read in part

- `tests/skills/wiki-update/cases.json`: not read (the honour rule: the session that edits the skill does not read the cases). `baseline-sonnet.json` and `baseline-opus.json`: not read (only a count for "cost" was tried; none found). `check.py` and `trajectory_rules.py` read whole.
- `skills/wiki-discover/SKILL.md`: line 111 only, through Grep. `skills/wiki-cycle/SKILL.md` and `reference.md`: Grep matches for 124, timeout, exit 75 and stop-and-report only. `skills/wiki-update/wiki-seed/wiki-update.md` and `skills/wiki-search/wiki-seed/wiki-search.md`: Grep for 124 and key words only (no match for 124).
- The cycle reports other than their update/scratchpad/run-report lines for timeouts; the whole of `2026-10-30-01-run-cycle-report.md` was not read. `searches.jsonl` was read through Grep (the 72 timeout rows whole; ok rows by count and by sample), not line by line.
- `.claude/wiki-config.json` and the registry root were taken as given by the run's brief (notebook `llm-wiki-bootstrap`); the product-manager journal folder `wiki/sessions/product-manager/` does not exist, so there was no journal to resume from.
