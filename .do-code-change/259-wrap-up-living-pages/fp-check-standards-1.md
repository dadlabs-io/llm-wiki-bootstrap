# fp-check — standards-1 (review round 1), under the amended README rule

**Finding.** The change replaced the existing `living-stale` kind, which breaks `tests/skills/README.md`'s rule "an existing kind is never changed".

**Rule amended.** On 2026-12-02 Mark answered "Amend the rule (Recommended)" (checkpoints.md, Pre-finish gate). The rule now reads: an existing kind is never changed "unless the requester chooses at plan confirmation to have the writer replace it: the writer then delivers the new kind and the old one's deletion in one reply, saved unchanged".

**The check.** A general-purpose agent ran fp-check on 2026-12-02 and wrote no project file. The amended rule's three conditions all hold:
1. **Mark chose the replacement at plan confirmation.** Choice B, "Writer replaces it", is recorded in checkpoints.md as of commit e481a83, before the implement commit f344255.
2. **One writer delivered both in one reply.** eval-case-writer `a43b55c90af1075d0` was the only writer before f344255. Its single reply carried the `living-final-check` kind and the exact deletion of `_check_living_stale` and its dispatch.
3. **The reply was saved unchanged.** Rebuilding check.py from `f344255^` plus that reply (plus the brief's `Agent`/`Task` allowlist line) equals the committed file. All four cases and the seed are verbatim.

**Divergence found.** Two of the seven `not_covered` lines in cases.json were reworded by the session; the other five are the writer's words. So implement-log.md's "Reply saved unchanged: four cases and `not_covered`" overstates it. These are coverage notes, not a check or a case, and they are outside the amended rule's "new kind and the old one's deletion". The writer's offered suite-notes section was not saved anywhere.

```
VERDICT: standards-1 FALSE POSITIVE — gate 4 (Proof) FAIL: Mark chose "Writer replaces it" at plan confirmation (checkpoints.md as committed in e481a83; AskUserQuestion option 1 plus his queued correction "I meant 1 (B of 4)"), eval-case-writer a43b55c90af1075d0 (the only writer before f344255) delivered the `living-final-check` kind and the exact deletion of `_check_living_stale` and its dispatch in one SubagentHandback, and rebuilding f344255's check.py from f344255^ plus that reply (plus the brief's Agent/Task line) equals the committed file (True), with all four cases and the seed verbatim, which meets the amended tests/skills/README.md rule
```
