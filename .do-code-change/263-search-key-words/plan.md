# Plan: a parallel ingest worker retries a timed-out search once (task #263)

Classification: vertical slice. The whole change is one rule, a worker's reaction to exit 124, so the first step already gives a worker the behaviour; later steps are the record. It is a prose change to one skill line (no code, no schema, no function), which is why the steps are few.

## Problem Statement

`skills/wiki-update/SKILL.md` says a search that exits 124 (timed out) is stop and report, for every caller. The `wiki-ingester` worker's own agent file already says wait a minute, try once more, then fail the item. A worker reads both and gets two rules (requirements, Facts, "What the shipped text says today"). Mark settled 2026-12-04 that a worker retries once, then reports; a session keeps stop and report.

## Solution

Change one line of `wiki-update/SKILL.md` (the "The search is this machine's search; there is no fallback" hard rule, line 41): add a one-sentence exception for a parallel worker (`--caller wiki-ingester`) on exit 124: wait a minute, run the same search once more with the same words, and on a second 124 fail the item as `failed: full search unavailable` with the receipt note that the batch needs fewer workers. Everything else in the line stays word for word. `agents/wiki-ingester/AGENT.md` already says this, so it is not edited. A CHANGELOG entry and a PENDING.md row record it. The paid red-then-green run is one question for Mark (Decisions needed); the plan's default evidence is manual.

## Implementation Decisions

- **The worker rule is written out in the skill, not only pointed to.** The wiki-cycle skill falls back to a `general-purpose` worker when `wiki-ingester` is not installed (`wiki-cycle/SKILL.md`, Step 2), and that worker has no `AGENT.md`; a skill line that only said "as the agent file says" would leave it with the old rule. So the skill carries the rule in one sentence and `AGENT.md` keeps its own: two copies, one per reader, with the same three parts (wait a minute and try once more; a second failure marks the item `failed: full search unavailable`; the receipt says fewer parallel workers). Step 1's manual check reads the two against each other.
- **The retry is the same search with the same words.** Decision 2: no key-words rewording, so no text about words is added anywhere.
- **Exit 75 is not touched.** Decision 1 and the brief name 124 only, and requirements' "follows from" list says everything else about 75 stays as written. `AGENT.md:144` still retries 75 for a worker while the skill says stop; that disagreement is left as it is and listed under Out of Scope.
- **The replacement text pins the decision** (a cheaper implementer decides whatever the plan leaves open). In line 41, the clause `or the search helper exits 75 (GPU busy after retries) or 124 (timed out), stop and report it;` gets the words `(a parallel worker's 124 is the one exception, below)` inserted before the semicolon, and this sentence is inserted after `never switch a machine to keyword to get past a failure.` and before `On any machine, a search that prints an error`:

  > A parallel worker (`--caller wiki-ingester`) that gets 124 waits a minute and runs the same search once more, with the same words; a second 124 fails the item as **failed: full search unavailable** (it is re-run later, never filed without step 3's search) and its receipt says the batch needs fewer parallel workers.

  No other character of the skill changes. `last_reviewed` / `review_after` stay (the skill's own review cycle is not this change's).
- **No usage-page change.** The `wiki-update` usage page's step 3 does not state the stop rule, and the `wiki-ingester` usage page already says "a search that still fails after one retry fails the item ('full search unavailable')" (read whole, both). `wiki-search`'s text (`SKILL.md:36`, usage page line 55: "the remedy is fewer parallel workers"; its usage page line 16: "a timed-out query is reported and fixed, never worked around", said of a person's `/wiki-search`) contradicts nothing for workers. `wiki-cycle/SKILL.md:115` already says "full search unavailable" means fewer workers next time and line 71 already lists a re-run after exit 75 as a fallback to report.
- **Helpers:** none. No new function; the change is prose (searched: `124`, `timed out`, `stop and report`, `stop-and-report`, `full search unavailable` across `skills/`, `agents/`, `wiki-seed/`, `scripts/`, `tests/`).

## Testing Decisions

- **Seam: none that a script can reach.** The change is an instruction in a skill; no function or output changes, and `scripts/wiki-qmd-query.py` is not touched (Decision 4). No `tests/scripts/` test reads this line (Grep of `tests/` for "stop and report" and "process tree killed" found no match, requirements Facts).
- **Is a red possible? Honestly: only by building a seam, and then it shows less than it costs.**
  - The wiki-update suite runs a headless session that reads `SKILL.md`, never `AGENT.md`, so on the old copy a session cast as a worker would be told "stop and report" on 124: a red is possible in principle (it can also fail to be red, if the model retries on its own, in which case the case "passes on the old copy too" and proves nothing).
  - The sandbox cannot force a 124 today: `tests/skills/wiki-update/check.py` sets only `WIKI_QMD_INDEX` and `WIKI_QMD_CALLER` (setup, its env dict). A seam exists but is new: `WIKI_QMD_BIN` (read by `_wiki_config.qmd_command`, already used by five script tests) can point at a seed wrapper that hangs past the helper's 120 s the first time it is called with `query` and then answers. That is a new seed file plus one line in the suite's `setup()` env, delivered by `eval-case-writer` with its two cases and saved unchanged (README: "any new seed file in full"; whether `setup()` may be edited by the writer is the writer's question back to Mark, not answered here). The prompt must also cast the session as a worker (`--caller wiki-ingester`).
  - What a green would show: that a session reading the new skill line retries once. What it would not show: any change in a real cycle, where workers already retry because `AGENT.md` is their system prompt (cycle reports: 15 of 15 counted timeouts recovered on one retry, requirements Facts, Source B).
  - Cost (requirements, "Cost estimate", from run `20261128-182920-red-green-2044b6b`: $4.17 for one case, four sessions, 14 minutes): two fresh cases about $8.3 and 28 minutes, plus about 2 to 4 extra minutes per session for the hung search (a second-124 case hangs twice, plus the minute's wait); money for the extra minutes is small. A rerun for noise adds the same again, and a third case goes over Mark's "under ~10 dollars". The honour rule holds: this planning session did not read `cases.json`; the cases come from `eval-case-writer` from the requirement and scenarios, never from the skill line or this diff.
  - Scenarios for the writer if the run is chosen: (1) a worker gets one 124 and then results: it retries once and files; (2) a worker gets 124 twice: no third try, no keyword search, no grep, item `failed: full search unavailable`, nothing filed; (3) an interactive session gets 124: stops and reports (the unchanged half; passes old and new, so it is a guard, not a red). The writer picks two; (1) and (2) are the ones the old text fails.
- **The default evidence is manual**, one line per step below, plus a live check: the PENDING.md row says the next real cycle's receipts are where a worker's one retry and its `failed: full search unavailable` line show.
- manual: step 1 — `git diff a8043d9 -- skills/wiki-update/SKILL.md` shows exactly one removed and one added line, both line 41; the added line holds every word of the removed line plus the two insertions in Implementation Decisions; the inserted sentence read against `AGENT.md:144-147` and requirements Decisions 1 to 4 (wait a minute, once more, same words, `failed: full search unavailable`, fewer workers; nothing about key words, keyword search or grep); `git diff a8043d9 --stat` for `agents/`, `scripts/`, `skills/wiki-discover/`, `skills/wiki-cycle/`, `skills/wiki-search/` and every `wiki-seed/` page is empty.
- manual: step 2 — the CHANGELOG entry read against the diff: it says the interactive session still stops, the exit 75 disagreement is unchanged, no code or install, and the format follows the entry above it.
- manual: step 3 — the PENDING.md row read against the diff and the Decisions-needed answer: it says what was not tested and what the next real cycle checks.
- manual: step 4 — only if Mark picks the paid run: the report's Red then green table (each case red then green on both models, with the checks that failed on the old copy), quoted in `checkpoints.md`.

## Out of Scope

- A keyword-wording retry or any key-words text (Decision 2); a change to `-k`, `-C`, the 120 s timeout, the slot count or the worker cap of 4.
- `scripts/wiki-qmd-query.py`, its docstring and its 124 message (Decision 4); no exit-code or retry change in the helper.
- `skills/wiki-discover/SKILL.md:111` (its 75/124 stop-and-report stays; 0 of 72 logged timeouts came from discover) and `skills/wiki-cycle/**` (its fallback-reporting rule already covers a re-run).
- **Exit 75 for a worker.** `AGENT.md:144` retries on 75 or 124; the skill now retries on 124 only, so a worker still reads "stop" from the skill and "wait and retry" from its agent file on 75. Not changed here (Decision 1 and the brief name 124); for the orchestrator to park (`parked.md`) or put to Mark.
- `agents/wiki-ingester/AGENT.md`: its lines 144-147 are the rule the skill aligns to and already match Decisions 1 to 3, so they are not reworded.
- The installed copies: `-RefreshOnly` and `--mode status` run at the finish or in the deploy task (#269, as the 2026-12-02 and 2026-12-03 entries did), not as a step here.
- The living notebook pages (`40-search-and-indexing.md`, the 2026-09-13 decision): updated at wrap-up, not in this diff (requirements Exclusions).
- Tasks #264 and the 2026-11-26-02 grep substitution (both in `parked.md`).

## Scope

- skills/wiki-update/SKILL.md
- CHANGELOG.md
- tests/skills/PENDING.md
- tests/skills/wiki-update/** (only if the Decision below picks the paid run)

## Invariants

Each existing refusal below has no test; each is pinned by the mechanical check beside it, run at verify.

- A session's 124, a preflight failure on a full machine, and exit 75 stay stop and report: `Grep` of `skills/wiki-update/SKILL.md` finds, still on line 41, the words `if the preflight fails, or the search helper exits 75 (GPU busy after retries) or 124 (timed out), stop and report it` (only the parenthesis insertion is new, so the check matches the two halves around it: `exits 75 (GPU busy after retries) or 124 (timed out), stop and report it` and `never switch a machine to keyword to get past a failure`).
- A search that prints an error instead of results is stop and report, and an entry is never filed without step 3's search: `Grep` finds `On any machine, a search that prints an error instead of results` and `an entry is never filed without step 3's search` unchanged on line 41.
- Never a keyword switch on a full machine: the same line still holds `never switch a machine to keyword to get past a failure`, and the diff adds no occurrence of `keyword` beyond the one in the removed line's own text.
- No key-words text added: `git diff a8043d9 -- skills/wiki-update/SKILL.md` contains no `key words`.
- Nothing outside Scope moved: the `--stat` check in step 1's manual line (agents, scripts, discover, cycle, search, usage pages).
- The helper's behaviour is unchanged: `git diff a8043d9 -- scripts/` is empty.

## Decisions needed

1. **Run the paid red-then-green, or keep the manual evidence?** `tests/skills/README.md` asks a behavioural skill change to run two fresh `eval-case-writer` cases red then green on both models, and only Mark waives that ("red/green always, ask before doing more").
   - Recommended: **keep the manual evidence, no paid run.** Real workers already retry (`AGENT.md` is their system prompt; 15 of 15 counted timeouts recovered on one retry), so a green case would show only that a session reading the skill line retries; a red needs a new seam (a hanging fake `qmd` through `WIKI_QMD_BIN`, a `setup()` env line, a worker framing) that does not exist today; and a red is not certain (a model may retry on the old text too, which counts as no proof). Precedent: task #255's model case was dropped by Mark ("ok drop both"). The PENDING.md row records the gap.
   - Alternative: **run it**: step 4 below, two fresh cases from `eval-case-writer`, red then green on Sonnet and Opus, about $8.3 and 28 minutes plus the hung-search minutes, more if a case needs a rerun. Risk: it pays for a new test seam and proves the skill text, not worker behaviour in a cycle; a red that does not appear sends a case back to the writer (mode `replay`) and adds cost.
   - [ ] keep the manual evidence (recommended)   [ ] run the paid red-then-green (step 4 goes ahead on his go)

## Steps

1. A parallel worker that gets exit 124 retries once, and the session's rule is untouched — done when step 1's manual check passes (`git diff` shows only line 41 changed, the inserted sentence matches `AGENT.md:144-147` and Decisions 1 to 4, the `--stat` check is empty) and every Invariants check passes (the four `Grep` checks):
   - Expected: a worker reading line 41 learns that a 124 means wait a minute, run the same search once more, and on a second 124 fail the item as `failed: full search unavailable` with the fewer-workers receipt note.
   - Failures: (the instruction's refusal cases, all unchanged, each proved by its `Grep` above) an interactive session's 124 → still stop and report; a preflight failure or exit 75 → still stop and report; a search that prints an error instead of results → still stop and report, the entry never filed without step 3's search; a worker's second 124 → no third try, no keyword search, no grep in its place (`never switch a machine to keyword` kept; the sentence names no other route).
   - Invariant: the refusals above and the helper unchanged, by the Invariants checks.
   - uses: no helper; no new function (searched: the terms in Implementation Decisions, found none to share).
   Trivial stakes: no
2. The CHANGELOG records the change — done when manual step 2 passes: a `## 2026-12-04` entry above `## 2026-12-03` titled for the worker's one retry on a timed-out search (task #263) with Why (the skill said stop, the agent file said retry; Mark 2026-12-04), What (the one line, the sentence's three parts, same words, session unchanged, exit 75 and the helper unchanged), Tests (as the Decision's answer: manual evidence, or the run's id and result) and Migration (none to run now; install deferred to task #269).
   Trivial stakes: yes — a changelog entry; no behaviour changes
3. PENDING.md carries a row for it — done when manual step 3 passes: one row, skill `wiki-update` (and `wiki-ingester` agent, unedited, named as the rule's source), date 2026-12-04, the change, the proof used, and in "Why it was not run": no model case if the Decision stays manual, saying a session ignoring the line is not caught and that the next real cycle's receipts (a worker's retry, a `failed: full search unavailable` line) are the check; or the run id if step 4 ran.
   Trivial stakes: yes — a log row; no behaviour changes
4. (Only if the Decision picks the paid run. **Awaiting Mark's explicit go; not started without it; blocked by: 1.**) Red then green on both models — done when `uv run python tests/skills/run_skill_test.py wiki-update --cases <the two new cases> --red-green a8043d9` exits 0, the report's Red then green table gives each case and model "red then green", and the failed checks on the old copy are for the right reason (the old text stopped and reported on a first 124):
   - Expected: the two `eval-case-writer` cases (saved unchanged; the seed wrapper for `WIKI_QMD_BIN` and the `setup()` env line delivered by the writer) fail on the old copy and pass on the working tree on Sonnet and Opus.
   - Failures: a case that passes on the old copy goes back to the writer (mode `replay`) with the old run's reply, never counted as proof; a case failing on the new copy goes back to step 1's wording.
   - Cost: about $8.3 and 28 minutes plus the hung-search minutes (estimate from run `20261128-182920-red-green-2044b6b`); a rerun is a new ask.
   Trivial stakes: no
