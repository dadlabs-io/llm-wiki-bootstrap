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

## Plan confirmation — 2026-11-30

Put to Mark on a review page (https://claude.ai/artifact/X4kvBmygTW24hoXJCLJjKv), one question per `## Decisions needed` item and per red-team choice, each with background, the options, my pick (and the planner's where it differed), and a notes box. His notes, verbatim, read from the page's `notes` collection:

- q0, a simpler tidy rule (round-2 red-team; options: use the tidied link only when it reads as a clean `github.com/owner/name` repo link, else judge the link as typed [my pick] / keep tidying every link and patch each edge case): "agreed - simple /smallst fix makes sense"
- q8, a space or `..` deep in a GitHub page link (round-2 R2-4; options: refuse it anywhere / refuse it only where it spoils a repo link [my pick]): "agreed"
- q1 = plan Decisions needed 5, keep the paid before-and-after run? (options: free replay only [my pick] / green-only run / full red-green as chosen): "agreed"
- q2 = plan Decisions needed 4, a model case for the new refusals? (options: add one case, run red then green, about USD 3-4 [my pick] / waive it with a PENDING.md row): "agreed"
- q3 = plan Decisions needed 6, Drive and Gmail names and subjects (options: escape them now [my pick; the planner's was the follow-up] / card a follow-up): "agreed"
- q4 = plan Decisions needed 7, an empty segment deeper in a long GitHub path (options: refuse as unreadable [my pick; the planner's was leave as a page] / leave as a page): "agreed"
- q5 = plan Decisions needed 2, a Gmail link with a hidden character (options: skip that link loudly and carry on [my pick] / stop the batch): "agredg"
- q6 = plan Decisions needed 1, split the `_NEG` change off (options: keep it in this run [my pick; the planner's was split] / split): "agreed"
- q7 = plan Decisions needed 3, the new import lines (options: plain import, no noqa [my pick; the planner's was keep the marker as a named exception] / keep the marker / import inside the function): "agreed"
- q0-general, the assumptions list: "all sopunds good"

Recorded as: every question answered with my pick. Decision 6 in requirements.md is rewritten (free replay only, no paid red-green of the repo cases; the one new model case is separate).

Red-team items:
- Round 1: K3 and K4 (plan errors) fixed by the planner (470dca9). K1, K2, K5 (choices) are Decisions needed above, answered.
- Round 2: R2-1, R2-2, R2-5 (plan errors) are removed by q0's design (the tidied link is used only when it reads as a clean repo link, so no link refused today becomes a filed page); R2-3 (plan error: where the whitespace-after-host test sits) is applied by the planner as a plan error; R2-4 (choice) is q8, answered.

Next: the planner revises plan.md in place for these answers, then a red-team of the revision before implement.

Load-bearing (non-binding opinion): yes — q0 decides which mangled links are refused and which are filed, the point of the change.

## Plan confirmation, round-3 red-team choices — 2026-11-30

Asked on Discord, one at a time, background first. Answers verbatim:

- R3-1, the queue ticket gets the raw name/link (options: A the Drive and Gmail writers pass the escaped name and stripped link to `wiki-list-add.py`, that script unchanged [my pick] / B leave out and say so / C card a follow-up). Mark first asked: "Should we treat all weeks the same characters and everything? Like do we need to have separate processes for each and" (answered: one shared check every writer calls; only the action on a hit differs, a link refused, a name escaped). Then: "A"
- R3-3 (2), the no-`only` pin (options: A keep the must-fail sentences as a kept test file [my pick] / B mark the row `none`, the replay as one-off proof): "A"
- R3-4, repo typos the small rule leaves as pages (`https//github.com/o/r`, `https:// github.com/o/r`, `github.com\o\r`) (options: A keep the small rule and list them as not fixed, filed as today [my pick] / B widen the repair): "A let's wait until these actually show up as a problem"

Plan errors, applied by the planner without a question: R3-2 (the mixed dot-and-empty tail forms in step 2's list, the table and Risks; the dot drop and trailing-empty drop repeat until neither applies) and R3-3 (1) (step 17's refusal reworded to "edits the branch of an existing kind"; the shared `_NEG` constant is the allowed edit).

Next: the planner revises plan.md for these, then a red-team of that revision.

## Plan confirmation, Gmail non-email link kinds — 2026-11-30

Raised by the planner while applying R3-1: a Gmail candidate whose kind is not `email` hands its link to `wiki-list-add.py` unchecked and unstripped. Asked on Discord (options: A every kind's link through the same check, a hidden character skipped loudly and the batch carries on [my pick] / B leave the other kinds and name the gap). Answer verbatim: "Agreed all links go through the same check"

## Plan confirmation, round-4 red-team — 2026-11-30

R4-4, the Gmail step report prints skipped/deferred links raw (options: A escape them through the shared check [my pick] / B leave the report and note it). Asked on Discord. Answer verbatim:

"We don't need to handle every single way. A link could be bad. We just need to be able to flag it so when we have one we can correct it. There are so many ways we could have one that's invalid and trying to solve. All of those right now is pointless. Most of them are shared using Google's share for a link so they should be pretty clean, but if it isn't, we need to know about it and we can address it then"

Recorded as: B for R4-4 (the report is left as is, named in Risks). And a scope rule for the rest of the run: a bad link or name is flagged loudly so it can be corrected when one shows up; the change does not try to close every way one could be malformed.

Applied to the round-4 plan errors:
- R4-1 (Drive file name through the PDF fetcher and the image suffix): no new sanitising of the local file name. The plan's claim is corrected instead: a PDF-kind item whose name holds a hidden character fails loudly through the PDF fetcher's refusal (flagged, counted failed, the batch carries on), and the step-15 test asserts that; the image-suffix route is named in Risks as a known gap, to fix if it ever shows up.
- R4-2, R4-3, R4-5 (a mutant that cannot be killed, the stripped Gmail link never rebound, the batch-status assertion): applied, since each makes one of the plan's own tests or claims wrong.

## Plan confirmation, round-5 red-team — 2026-11-30

R5-1 and R5-2 (the stripped value is not rebound at every writer) put to Mark as a design question on Discord (options: A no trimming at all — any hidden character anywhere in a link, ends included, is refused or skipped loudly, and surrounding ordinary spaces are written as typed as today [my pick; corrected in a second message to "no trimming of anything, ordinary spaces included"] / B keep trimming and rebind the stripped value at every writer). Answer verbatim: "Let's start with A. If we start seeing problems come up we can fix them. Does that make sense?"

Recorded as: A. The strip-before-check design is removed: `control_char_problem` tests the value as given; nothing is stripped or rebound; this reverses the review-page assumption "links get spaces and line breaks around them trimmed before they're checked and written". R5-1 and R5-2 are removed by it. R5-3, R5-4, R5-5 (plan errors) are applied by the planner.

## Plan confirmation, simplification — 2026-11-30

After round 5 the plan had grown to 21 steps and about 11,000 words; Mark: "Wait why is it longer. That doesn't make sense as or should be greatly simplified". The round-6 red-team was stopped. Asked on Discord whether to rewrite the plan lean or also cut scope. Answer verbatim:

"why cant we just write 1 link cleaner function and if it for now just checks if the link is clean and if not it reports an error and we see if that is an issue we can fix automatically in the future?"

Recorded as (my reading, sent back to him on Discord with "shout if I've read you wrong"): one shared function `link_problem(link)` returns a reason when a link is not clean, else nothing. Not clean: a control character or any white space anywhere in it; a GitHub link spelled oddly (backslash, a `.` or `..` segment, an empty segment, an upper-case scheme, `https:` without `//`). Every link writer calls it; a single-link writer stops with the reason and writes nothing (exit 2); Drive and Gmail skip that item loudly and carry on. Dropped: all tidying (q0's tidy rule, Decision 8's stored tidied link, risk-22's `demo//` stays refused), the Drive and Gmail name escaping (q3, R3-1), every edge-form handling added by red-team rounds 2-5. Kept: the `_NEG` widening with its kept test (Decision 5, R3-3 A), the free replay (Decision 6), the one new model case (now for the refusal of an oddly spelled repo link), the `--source` check (Decision 3). requirements.md is cut to match; plan.md is rewritten from scratch.

## Plan confirmation, round-6 red-team — 2026-11-30

Round 6 found four plan errors (no choices), applied by the planner (90c4bd5). Asked on Discord whether to skip the red-team of that small revision and start coding (A, my pick) or run one more red-team first (B). Answer verbatim: "B"

## Plan confirmation, round-7 red-team — 2026-11-30

Round 7 found five plan errors (test strength, one sentence), applied by the planner (4691eae). Asked on Discord: A start coding (my pick) / B another red-team first. Answer verbatim: "b"

## Plan confirmation, round-8 red-team — 2026-11-30

Round 8 found two plan errors, applied by the planner (6882ae3); its noted item (a local PDF whose path holds a space, passed as `--source-url file://...`, now refused) was put to Mark with A start coding / B another red-team. Answer verbatim:

"for a file a space *IS* allowed though. I try not to put spaces in but some might. Although we havent had any yet so lets wait and see if we get any. That make sense? So yes it can fail with a space and we can address it then or think it makes sense to deal with it now?

If the plan needs fixes lets do the fixes and then review again. Easier then fixing the code that has the errors in it"

Recorded as: B, and a standing rule for this run: plan fixes are followed by another red-team until one comes back clean. The file-name space asked back (my pick: a `file://` link skips only the white-space rule, control characters still refused).

File-name space, answer verbatim: "You seem to understand the space, so what are you asking? Lets fix it now". Recorded as: a `file://` link skips only the white-space rule; control characters are still refused; one test.

## Plan confirmation, Ponytail review — 2026-11-30

Mark suggested a Ponytail review ("You could also ask ponytail to give it a review as well"; then "dont worry so much about ponytail if you want"); it was already running and finished (plan-ponytail-review.md). Finding 1 (drive letter read as a scheme) and finding 5 (test trim) applied as plan errors. Findings 2-4 put to Mark on Discord (drop the Drive typed-link and Gmail `link`-kind checks, bad links still refused at filing; drop the paid model case for a PENDING.md row; my pick both). Mark: "which doi hyou recommend". Answered: both. Recorded as: both dropped. Gmail `email`-kind keeps its check (it writes a raw).
Mark, verbatim: "ok drop both".

## Plan confirmation, final — 2026-11-30

Rounds 12 and 15 came back NONE FOUND (rounds 13-14: one test row, one regex class, applied). The plan's link rule was run as written over 50 examples (`probe-link-rule.py`, no mismatches). Asked on Discord whether to start coding. Answer verbatim: "Yes. Begin coding"

Load-bearing (non-binding opinion): moderately — the rule decides which links are refused; every refusal is loud and nothing is tidied.

## Review round 1, standards-1 (2026-11-30)
- Finding: two GitHub-link rules (`unreadable_github_link` from #244, new `link_problem`). fp-check (`review-report-fp-check-round-1.md`): FALSE POSITIVE as worded, since neither rule subsumes the other.
- Mark (Discord): "why do we need 2?" Answer given: two checks, one function. Plan amendment: `link_problem` takes the #244 unreadable-pair test as its last rule; the separate early call in `wiki-update.py` goes; a link matching an existing entry then gets the dedup skip before the refusal. Done in fix round 1; tests decide what else moves.

## Review round 3, closing review (2026-11-30)
- Ledger query: met (0 open blocking, 3 rounds). Round 3's 8 findings are non-blocking nits/suggestions, left open; the review loop stops here and goes to verify.
- Plan amendment (fix round 2, from review finding standards-15): `link_refusal`'s `exists()` catches `RuntimeError` as well as `OSError`/`ValueError` (plan.md:26), because `Path("~/x.md").expanduser()` raises it when no home folder can be found.

## Verify FAIL, Mark's question (2026-12-01)
- Mark: "why should we allow these exceptions instead of fixing them?"
- tests layer: `test_wiki_update_fixture_repos.py` seed README check fails on CRLF line endings (pre-existing on a02efca). Decision: fix it in this run; scope amendment adds `tests/scripts/test_wiki_update_fixture_repos.py`.
- bar-unmoved (four `# noqa: E402`): the real fix is a package layout for the whole repo; asked Mark to approve the four lines and add that as its own task. Answer pending.
- Mark (Discord, 2026-12-01): "ok so yes for both for now, but lets create a card so we can do 2." Approved: the four `# noqa: E402` lines stand as a named exception for this change (bar-unmoved layer); task #257 created for the package layout. The fixture-repos test fix goes ahead in this run.

## Finishing decision (2026-12-01)
- Mark (Discord): "6 of 8... So we not fixing the 2?" Answered: bar-unmoved is his approved noqa exception (#257); tests-bite is off by the project's on-demand setting, hand pass 50/50 plus 1. Mutation tool offered, recommended skip.
- Mark: "Ok so it's good. We merge with A pr now". Option: open a PR and merge it. Pre-finish: bar-unmoved taken as the approved named FAIL.
