# Checkpoints — 265-run-dedup

Fixed point: 8d70487 (main, clean tree at the run start, 2026-12-03). Run budget started (caps from the signed
`.claude/do-code-change.json`, cost a notice). Task #265 set to doing.

## Clarify: route question — 2026-12-03

Evidence (orchestrator, run with today's `_raw_dedup.runs()` on agentic-design
`raw/2026-10-30-video-by-itstundeanthony-transcript-10.md` and `-13.md`; script in the session scratchpad):
sampled runs 67 and 46 (both over `MIN_RUNS` 40, contrary to the clarify draft's estimate); share 24% (a in b) and
35% (b in a); unsampled 5-word runs 25% / 30%. So neither the 85% duplicate line nor the 50% overlap warning fires: the
card's run-wide fingerprint check would not have caught the motivating pair. The only thing that noticed was triage's
free-text note, `triage.md:164`: "Reel: Tunde Alao reel (Oct 22): second copy of the /brag launch-video skill review."
(the first copy is line 153, a different reel URL).

Question put (AskUserQuestion, one question): how should #265 go — both / triage mark only / card as written / park.
Mark's answer, verbatim: "Both (Recommended)" — build the run-wide check as on the card (same text split across parallel
workers) AND make triage's "second copy" call a structured mark that holds that entry for him.

Consequence: requirements.md is revised to cover both halves; the size is full (a new mechanism in triage and in promote).
