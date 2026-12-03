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

## Requirements confirmation — 2026-12-03 (one question per prompt)

- Decision 1 (a triage-marked second copy: ingest then hold, or not ingest). Mark, verbatim: "if its EXACTLY the same
  no, bu tif its different but similar lets injest it". Follow-up put: does the /brag pair (one video, two reels, 24-35%
  shared wording) count as exactly the same? Mark, verbatim: "24-35% of the same wording sounds quite different".
  Read as: "exactly the same" = the same file (exact-copy layer) or 85%+ the same text by today's fingerprint — not
  ingested, listed for him; a triage-marked copy that is only similar (the /brag kind) is ingested, then held from
  promotion with the mark's reason (his "Both" ruling: "holds that entry"). Shown again at the end of this checkpoint.
- Decision 2 (what hold means). First answer, verbatim: "wehy do we want to jold this?" — explained (the card's own
  words; /brag both promoted, lint suggested retiring one by hand; hold = decide before it lands). Asked again; Mark,
  verbatim: "1 -- but this should be done at the end of each session  - nothing should hold over". Read as: a staged
  second copy is held from promotion and put to him for keep-both / retire **before the session's run ends**; no hold is
  left waiting into a later session. A filed copy is only reported.
- Decision 3 (one hold kind or two): "One kind (Recommended)".
- Decision 4 (the mark names the first copy by): "Its source URL (Recommended)".
- Decision 5 (unknown first-copy URL). Mark, verbatim: "fail loudly - dont worry abotu this yet just log it and we cna
  discuyss". Read as: the triage command refuses it loudly (exit 2, naming the URL) with no further handling built; the
  wider question goes to parked.md for discussion. Shown again at the end of this checkpoint.
- Decision 6 (marked copy whose first copy produced no entry). Mark, verbatim: "fail loudly again". Read as: the marked
  copy is not promoted; the run reports it loudly as a problem (the first copy has no entry), put to him before the
  session ends like every hold (Decision 2). Shown again at the end of this checkpoint.
- Decision 7 (when the run-wide check runs). Mark, verbatim: "mayb e both 1 and 2 for now to see if we need to do both,
  we can probasbly drop 2 after we see we are good with jkust 1". Read as: run it at Step 2.5 (after the workers,
  before the checker and promote; can hold) AND again after Step 5.5 (report only), the second marked as a trial to drop
  once the first proves enough.
- Decision 8 (which of a pair is the second): "Later fetched (Recommended)".
- Decision 9 (what "the run added" covers). Mark, verbatim: "as soon as we have handled it from prposed and its in staged
  it should be gone from proposed. Staged should be clean when we are done. We should noit be leaving artifacts in those
  folders when we are \"done\"". Read as: `_inbox/proposed/` is empty when a run is done, so the check covers everything in
  it; an entry left there from an earlier run is reported loudly as a leftover rather than silently compared. Making
  every run end with an empty proposed/ beyond this change's holds is parked (its own task). Shown again at the end.
- Decision 10 (partial overlaps). Mark, verbatim: "hgow many times has this happened and are we sependiong more time
  trying to deal with something that has happened once then just dealing with it as an excpetion?" Orchestrator counted
  (grep of agentic-design `_inbox/reports/`): about eight duplicate pairs since May; workers skipped four themselves
  (2026-10-05-02 update.md:68-69, 2026-10-05-04 update.md:56), lint caught and retired three (2026-07-17-01 report:36),
  one uncited duplicate raw deleted (2026-10-16-02 report:40); one copy promoted through parallel workers (/brag,
  2026-10-30-01), which the run-wide text check would not have caught; no "Warning: overlap" line in any report.
- **Scope ruling** (question: triage mark only / handle as exception / keep both). Mark, verbatim: "I think just 1 ios
  opkay. we just need to note it really and we can handle as an exception". Follow-up (note + report line, or note +
  hold). Mark: "Note + report line (Recommended)".
  **Result: half (a), the run-wide fingerprint check, is dropped. No hold in promote.** The change is: triage records a
  structured "second copy of <first copy's source URL>" mark on a ticket; the entry is ingested and promoted as usual;
  the run's report lists each marked entry under ⚠️ Needs you so Mark retires one by hand. This supersedes the "Both"
  route ruling above and Decisions 2, 3, 7, 8, 9 and 10 (all about holds or the run-wide check), kept here as the trail.
  Decisions 4 (name the first copy by its source URL), 5 (unknown URL: refuse loudly, exit 2; wider question parked) and 6
  (first copy has no entry: say so loudly in the report) still apply. The parked "proposed/ empty at run end" item stays
  parked.

## Run closed — 2026-12-03

Asked next (undoing a mark), Mark, verbatim: "What does it make sense I don't think we need to have to worry about a
second copy of AURL matching a 1st copy of AURL that we don't have the URL for It's kind of pointless to have that and I
think we're really making a mountain out of a molehill here What is the issue that you're having". The orchestrator
recommended building nothing. Mark, verbatim: "If we have two URL's that match or that you think they're the same fail
loudly just tell me Just say hey I think this article looks like that article and we can confirm it then we don't need
to have an entire process to do this You just need to let me know and we can Idi identify it It should happen extremely
rarely".

Outcome: `manual` (the requester ended the run before plan). Nothing built; no code changed (the diff from 8d70487 is
this folder only). The rule is kept as the orchestrating session's standing behaviour (its memory,
`possible-duplicates-just-tell-mark`): a suspected pair is told to Mark loudly with both links, and he confirms.
