# Parked questions: 263-search-key-words

One line each: the question, where it came up, why it is outside this change.

- Task #264 (layout-first lookup before search, Mark's idea, accepted beside #263 in `raw/skill-suggestions/2026-12-01-mixed/wiki-search--wiki-qmd-query-py-timed-out.md`): it may shrink the number of full searches a worker runs and so the contention; it is its own task and changes no line of #263.
- Cycle 2026-11-26-02 `update.md:15`: "worker 3 one search replaced by grep, worker 4 ran 3 of 5 planned searches": a worker left the full search for grep on a timeout, which `wiki-update/SKILL.md:41` and the 2026-09-13 decision forbid, and the receipt says it only in passing. Whether to enforce "no substitute for a failed search" for workers (a run rule, a brief line, the cycle report naming it as a departure) is a `wiki-cycle` / `wiki-ingester` question this change does not answer.
- Does `wiki-discover` (`SKILL.md:111`, "exit 75/124 is a stop-and-report") want the same one retry? 0 of 72 logged timeouts came from discover, so there is no evidence either way.
- Measure query length against run time over the whole search log (487 ok rows on 2026-10-30 alone; 6,000 or more in all) before trusting "4-6 words": a script that reads `searches.jsonl`, not built. Decision 2 in `requirements.md` offers it as the alternative; if it is not chosen, the question stays here.
- The 2026-10-30-01 cycle ran GPU Whisper transcription (11 YouTube items, every subtitle request 429) on the same three slots as four workers' searches (`fetchers.md:107`); whether a cycle should avoid transcribing while workers search is a `wiki-cycle` scheduling question, outside the search wording.
- Living pages to revise at wrap-up (not in the diff): `project/architecture/40-search-and-indexing.md` (lines 88, 231, 259), `project/decisions/full-search-for-every-caller-fewer-workers-not-keyword-2026-09-13.md` ("workers alike").
