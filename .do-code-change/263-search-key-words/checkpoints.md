# Checkpoints — 263-search-key-words

Fixed point: a8043d9 (main, clean tree at the run start, 2026-12-03). Run budget started (caps from the signed
`.claude/do-code-change.json`, cost a notice). Task #263 set to doing. Started on Mark's word (Discord DM,
2026-12-03): "Remove from they list and proceed work 263".

## Requirements confirmation: Decision 1 (worker retry) — 2026-12-04

Put to Mark (terminal; Discord DM same text): can a parallel ingest worker retry a timed-out search once, then stop and
report it as failed? Interactive sessions keep stop-at-once. Recommended yes (both docs agree; what workers already do;
15 of 15 counted timeouts recovered on one retry); alternative no (delete AGENT.md's retry). Mark, verbatim: "yes thats a
perfect fix". This narrows the 2026-11-15 #240 stop rule for workers only, on Mark's word. Decision 3 (AGENT.md in
scope, aligned to the one rule) follows from it.

## Requirements confirmation: Decisions 2-4, size, branch — 2026-12-04

Decision 2 put (terminal): on retry, same words (recommended) or the card's key words? Mark, verbatim: "yeah first time
it times out we retry, then we report if it happens again". Read as a plain retry of the same search: no key-words
rewording anywhere. Decision 4 (helper message and code unchanged, docstring as needed) was stated as the orchestrator's
call "unless you object"; no objection. Decision 3 follows from 1. requirements.md rewritten in place.
Size: full — criterion 6 fails (an existing stop rule, `wiki-update/SKILL.md:41`, changes for workers); the change itself
is small (prose aligning the skill to AGENT.md). Production files: about 2 (skill text; AGENT.md only if its wording must).
Branch: stays on main (Mark's standing pattern on this repo; no feature branch asked for).
Load-bearing (non-binding): lightly — a docs rule every ingest worker follows, no code.
