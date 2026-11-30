# Checkpoints — 255-repo-link-gaps

## Requirements confirmation — 2026-11-30

Asked one question per Decision (AskUserQuestion, background first). Answers verbatim:

1. Which scripts get the hidden-character check: "All five + --source (Recommended)".
2. What happens on a bad link: "Stop; Drive skips the item (Recommended)".
3. --source gate on a non-URL / upper-case --source: "Check it, skip real files (Recommended)".
4. How far a mangled GitHub link is tidied (Decision 9 folded in): "We should try to clean iot up as best we can, but I Thiunk ifg tehre isa  prpbolemt and its not obvcious, then we can discuss. fail loud. I suspect most have been ok right?"
   - Answer to his question, given in the terminal: of 414 distinct GitHub `source_url` values filed across every notebook, none uses an odd spelling (the odd forms come from the #244 reviewer's hand trace, not from real use).
   - Recorded as: obvious mistakes tidied (backslash, `./`, trailing `//`, scheme case, missing `//` after `https:`); anything not obvious (`..`, an empty middle segment, whitespace) refused loudly as unreadable, nothing written, for discussion.
5. "only" in `_NEG`: "Add 3, not 'only' (Recommended)".
6. Paid run after widening `_NEG`: "Paid red-green run" (not the recommendation).
7. Wording of the new refusals: "Reuse existing sentences (Recommended)".
8. What is stored for a tidied link: first answer "we will discuss mangled links and probably fix. if for some reason its garbage and no new link is found, then we will not add anything but we will discuss each case on its own"; settled by a follow-up question (tidy silently vs stop and show the tidied link): "Tidy and carry on".

The follows-from and decided-by-the-run list (requirements.md, last section) was shown in the terminal for objection, not asked.

Size: full — existing refusals change (newly refused control-character URLs and mangled links; `demo//` no longer refused) and the changed fetchers have callers outside the change (wiki-update, wiki-triage, wiki-cycle skills, wiki-ingester agent). Mark: "Full (Recommended)".
Branch: features/255-repo-link-gaps — Mark: "features/255-repo-link-gaps (Recommended)".

Load-bearing (non-binding opinion): moderately — Decisions 4 and 8 decide which links get through to an entry; the rest follow the repo fetcher's existing behaviour.
