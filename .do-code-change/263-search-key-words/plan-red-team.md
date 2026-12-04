# Red-team: a parallel ingest worker retries a timed-out search once (task #263)

Run by a fresh `architect` instance with `strategy-red-team` (its `red-team-reviewer` in the foreground), 2026-12-04,
against `plan.md` at 0d91e87. Read-only guard: PASS (969 files, HEAD unchanged). Written by the orchestrator from the
report.

## Kill-assumptions (ranked)

1. **Claim:** "Recommended: keep the manual evidence, no paid run" (Decisions needed 1).
   **Fails if:** the standing rule makes red-then-green mandatory for a changed rule and the plan has neither a waiver
   from Mark nor a model-free red.
   **Evidence:** `tests/skills/PENDING.md:11` "A behavioural change runs its new cases red then green before it is
   installed (Mark, 2026-10-17) ... a changed rule or gate"; `tests/skills/README.md` "Red then green always; anything
   more is asked first". The #255 waiver (PENDING.md:30, "ok drop both") was a script change refused by the script
   itself, not a rule change. PENDING.md holds a third route: "Red shown without a model instead (Mark's OK)"
   (new-wiki row, 2026-11-19); `model-mix` (2026-10-22) "cannot go red headless".
   **Kill criterion:** installing before Mark waives breaks "only Mark waives".
   **Cheapest test:** put to Mark: the paid run (~$8.3, ~28 min plus the hung-search minutes), a free offline proof, or
   an explicit waiver; state that red-green is the standing default and manual is a waiver.
   **Fix class:** choice for Mark; the "Recommended" wording presenting a waiver as default is a plan error. (Step 3 is
   conditional on the answer, so it records no waiver Mark has not given; the reviewer overstated that.)

2. **Claim:** "Exit 75 is not touched ... that disagreement is left as it is."
   **Fails if:** a worker meeting exit 75 reads three incompatible instructions (`AGENT.md:144-145` retry on 75 or 124;
   `SKILL.md:41` stop on 75; the helper "stop and report").
   **Evidence:** requirements Decisions 1-4 cover 124 only; no decision of Mark's on 75.
   **Kill criterion:** a real gap if workers meet 75 in practice.
   **Cheapest test:** count `wiki-ingester` gpu-busy rows in `~/.cache/wiki-qmd/searches.jsonl`.
   **Fix class:** choice; at least name an owner in `parked.md`.

3. **Claim:** "`scripts/wiki-qmd-query.py` is not touched (Decision 4)".
   **Fails if:** a worker meets "stop and report" in the helper's 124 message (`wiki-qmd-query.py:961-966`, every
   caller) at the moment it gets the 124, and follows that over the skill.
   **Kill criterion:** the retry never happens.
   **Cheapest test:** state the contradiction in Out of Scope; let the skill sentence say the worker retries despite the
   helper's message, or let the message name the caller.
   **Fix class:** contract gap (one sentence); the message itself is Mark's Decision 4.

4. **Claim:** two copies of the worker rule (SKILL.md and AGENT.md), compared once by hand.
   **Fails if:** a later edit drifts one copy; no test reads `AGENT.md`. The copies already differ: `AGENT.md:146`
   "never filed without its cross-links" vs the plan's "never filed without step 3's search".
   **Fix class:** plan error for the clause (align it); a drift test is a choice (extra work).

5. **Claim:** the exception is keyed on `--caller wiki-ingester`, and the skill carries the rule because the
   `general-purpose` fallback worker has no `AGENT.md`.
   **Fails if:** that fallback worker does not pass the marker (`wiki-cycle` names no `--caller`; the helper's default
   caller is `session`, `wiki-qmd-query.py:851`).
   **Cheapest test:** the sentence says who a worker is ("a delegated ingest worker, `--caller wiki-ingester`").
   **Fix class:** plan error, one line.

6. **Claim:** no new reporting (wiki-cycle:71 covers it).
   **Fails if:** a retry that works is never reported; wiki-cycle:71 names "a script run again after exit 75" and "a
   timeout worked around by another tool", not a same-words retry after 124; neither the sentence nor AGENT.md tells the
   worker to note a successful retry.
   **Cheapest test:** add "name the retry in the item's Notes" to the sentence, or state retries are not reported.
   **Fix class:** choice.

7. **Claim:** the Invariant Greps over the diff pin "no `keyword`" / "no `key words`".
   **Fails if:** counts over `git diff` include the removed `-` line.
   **Cheapest test:** scope to added lines (`git diff -U0 a8043d9` then `+` lines).
   **Fix class:** plan error, one line.

## What holds up

- The sentence's three parts match `AGENT.md:144-147` (a minute's wait, one more try, `failed: full search
  unavailable`, fewer parallel workers); the line-41 quote matches `SKILL.md:41`.
- Seam facts: `WIKI_QMD_BIN` read at `scripts/_wiki_config.py:489`, used by five script tests; the suite's `check.py`
  sets `WIKI_QMD_INDEX` and `WIKI_QMD_CALLER` only.
- Already agrees: wiki-cycle:115, `agents/wiki-ingester/wiki-seed/wiki-ingester.md:92-94`, the wiki-update usage page;
  `wiki-search/SKILL.md:36` names no worker 124 rule; `wiki-discover/SKILL.md:111` carries no `--caller` marker.
- Staying out of the helper, discover, cycle and usage pages fits Decision 4 and the Exclusions. Dropping
  `wiki-search/SKILL.md` from Scope fits Decision 2 but is not explained (small gap).
- Deferring `-RefreshOnly` to #269 follows the 12-02/12-03 precedent but departs from `CLAUDE.md`'s SOP; it should be a
  named deferral shown to Mark.

## Could not assess

- no standing rule found: exit 75 left unaligned; discover left stop-and-report; the helper message unchanged for
  workers.
- The 2026-09-13 decision page's "workers alike" half becomes wrong once this lands (wrap-up update, per Mark's
  "decision pages reflect the code").
- Whether a worker given the sentence retries and files, and whether a `general-purpose` fallback worker sends the
  marker: needs the paid run or a live cycle.
- PENDING.md lines 83-191 not read; `check.py` not re-read beyond its env keys; task #269's held installs not checked.

VERDICT: KILL-ASSUMPTIONS FOUND
