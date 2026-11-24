---
title: "wiki-report — skill"
type: how-to
artifact: skill
name: wiki-report
installed_by: install-wiki
date: 2026-07-31
---

# wiki-report — skill

A single-page morning report on the state of the wiki: what changed, what's queued, what needs attention, and what to do next. It exists so review can be a batch activity — you read one page and give direction, instead of approving each ingested item one at a time. It never changes a wiki entry: the only files it writes are its own report and, when run on its own, the lint report that its mechanical lint pass refreshes.

**Trigger:** */wiki-report* — also "morning report", "wiki status", "what changed in the wiki", "show me the wiki health". Takes an optional topic, `--since <date>` (default: the last seven days), and `--brief` for counts and recommendations only.

**Input / Output:** Run as part of a full cycle, it assembles the report from the per-step JSON files that cycle's steps wrote, rather than re-running any of them. Run on its own, it gathers its own data: recent commits, entry counts, a fast mechanical lint, the sizes of the pending, proposed, and discovered queues, and the entries whose `review_after` date has passed. The report covers what changed, the pending work, what needs attention (overdue entries, contradictions from the latest claims report, lint counts, open concept gaps), and a best-practices gap analysis: practices a recent entry recommends that the project does not follow yet (NEW), components documented as built that have drifted (DRIFT), and better approaches the wiki now documents (UPGRADE). It writes a markdown report plus a JSON aggregate under `_inbox/reports/<date>/<cycle-id>/` (`_inbox/` sits beside `wiki/` at the notebook root), and prints the report inline — it is meant to be read, not filed and forgotten.

**When it skips itself:** it never runs the expensive semantic lint; it cites the latest existing report instead. With no claims report yet it says so and suggests [`wiki-claims`](./wiki-claims.md). Status pages a wiki does not have (a cycle overview, a getting-started status table) are skipped.

**Works with:** [`wiki-cycle`](./wiki-cycle.md) invokes it as the cycle's last step before the commit and supplies the per-step JSONs. It summarizes output from [`wiki-lint`](./wiki-lint.md) for health counts, [`wiki-refresh`](./wiki-refresh.md) for stale entries, [`wiki-claims`](./wiki-claims.md) for contradictions, [`wiki-discover`](./wiki-discover.md) for candidate decisions, [`wiki-list`](./wiki-list.md) for the pending queue, and [`wiki-promote`](./wiki-promote.md) for entries awaiting approval.

**Fallbacks:** inside a cycle, the report has a Fallbacks section, then Left undone, then Needs you, read from the run folder's `fallbacks.txt`: one line for each step that used a substitute for its expected tool path (a different agent type, fetcher or model, a command run again, a timeout worked around), "Fallbacks: none" when nothing did, or "Fallbacks: not checked (no fallbacks.txt in the run folder)" for any run folder with no `fallbacks.txt` (a run begun before the rule, or resumed from one). With `--brief` it adds one line, "Fallbacks: N — see the full report", only when there were some.

**Left undone:** inside a cycle, the report has a Left undone section between Fallbacks and Needs you: the run folder's `left-undone.txt`, written by the cycle's scope script at the report step, copied word for word. It names every queue the run left, with the count, why and the way out, says "Left undone: nothing" when there is none, and says "not checked" with the reason for a queue it could not count; a run folder without the file reads "Left undone: not checked (no left-undone.txt in the run folder)", and a report run on its own "not checked (standalone report: no run folder)". The Numbers table's Stale count and the Needs-you count of semantic findings are copied from it. With `--brief` it adds the file's first line, followed by "— see the full report" when that line counts queues, or the no-file line when there is no file. The rules are in the docstring of `_run_state.py` (`left-undone`).

**Note:** The report gives at most five concrete recommendations. It is a review checkpoint, not an automation trigger, so it never acts on what it finds. Its last section, **⚠️ Needs you**, lists everything waiting on you, one line each: entries to promote, entries the checker held, GitHub repository entries held as unsure (each with the doubt its writer stated and what releases it: your yes, then `wiki-promote.py --unsure-yes <slug>`), pages to save as PDF (each with the folder to save it into, as a full path you can paste), Drive files left, earlier cycle runs that never finished (one line per run, with how to resume or close it), backlink blocks the cycle's rebuild left out of step (only when there are any: the count and the first pages), emails not yet approved, and semantic lint findings or synthesis to approve. If nothing is waiting, it says "Nothing.", so you can read the report from the bottom.
