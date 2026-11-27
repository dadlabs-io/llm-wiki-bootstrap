# fp-check, round 1, finding spec-21

## Step 0 - the claim restated
Defect alleged: the prompt wording for the (d) doubtful and fake repo cases (`check.py` prompt branch, `:562-569` at ec718ac) and the fake-reply check branch (`:1427-1445`, with the comment "2026-11-25 paid run, opus" at `:1439`) were written or changed by the editing session, not by eval-case-writer.
The claim rests on the requirements rule that the editing session does not read or write the suite's cases while it edits, and on the plan's rule that the writer returns the cases, `check()` branches and seed files.
Claimed impact: a pass of the (d) or fake case could come from the harness wording, not from the skill.
Class: process or spec breach (test-authorship separation). No attacker is involved. The "victim" is the independence of the test.
The claim restates coherently, so there is no UNCLEAR CLAIM.
Context: line numbers are from ec718ac, the commit round 1 reviewed. The comment line is 1439 there; the finding's own text cites `:1438-1440`.

## Step 1 - tracing who wrote each line
The history of `tests/skills/wiki-update/check.py` on the branch, with the commit that introduced each cited piece:

| Piece | Introduced in | Record of authorship |
|---|---|---|
| Prompt branch `repo-doubt`/`repo-fake`, the replacement "except a question the skill has you put to the user: put that question in your final reply..." (ec718ac `:542-545` and `:563-566`) | 45cfc90, "step 13, eval-case-writer cases saved" (`git log -S"put that question in your final reply"` returns this commit only) | implement-log.md l.121 "Saved unchanged, `author: eval-case-writer`". l.123 lists "the `repo-refetch` and combined `repo-doubt`/`repo-fake` prompt branches after `redirect`" among the writer's saved content. |
| Fake-reply check judging `r["result"]` (the final reply), with the comment "(2026-11-25 paid run, opus)" | 2f2c3fb, "test fix, writer replay 2 after the re-run". Its diff changes only the fake-reply check and the cases.json fixture. | checkpoints.md l.59: "Writer replay (2) saved unchanged: check.py fake-first check judges the final reply (r["result"]) only..." |
| Earlier version of the same check (loud opening line, first 6 lines) | b2bbd93, fix round 4 | checkpoints.md l.54: "Writer replay (fix round 4) saved unchanged: ... check.py repo-fake check ..." |

Every later commit on these lines is also a recorded replay. Replay 6 (2632fb8, l.119) and replay 7 (5f549a6, l.133) are both "applied unchanged".
The one piece the implement-log marks as written by the editing session is the wiki-cycle `setup()` seam (l.127, "written by the editing session"). It is a different file (`wiki-cycle/check.py`) and not part of this finding.
The dated comment is the writer's by design. The brief for replay 2 carried the paid-run evidence (checkpoints l.57, then l.58 "Writer replay launched for both test-side failures"). A "replayed failure" is a mode eval-case-writer exists for.

Git cannot tell the writer from the editing session: every commit is by the one author, with the same trailer. The separation therefore rests on the run's own records (implement-log.md, checkpoints.md, and the commit messages, which say "writer replay" and "saved unchanged" for each). The writer's raw returns are not stored in the artifact directory, so I could not diff a return against the saved text.
No record, in any of the three places, says the editing session reworded a prompt line or a check branch of cases (d) or fake.

## Step 2 - the trigger
The claim needs the editing session to have written or altered these lines. The commit messages, implement-log and checkpoints all give the writer as author. No contrary entry exists. The round-1 lens worked from the diff alone: review-triage-round-1.md says it did not read checkpoints.md, so it saw dated, evidence-driven comments and inferred the editing session wrote them.

## Step 3 - impact
If the premise were true, the authorship rule would be breached. A breach of the rule is a stated invariant, so it would count as real impact. With the premise unsupported, there is no breach. The concern that "a pass may come from the harness wording" is a different matter: harness wording written by the writer is within the plan's rules and is exactly the writer's role.

## Step 4 - proof sketch
`edit by editing session -> prompt/check text -> case result`. The first arrow has no evidence in the record. The only commits touching the lines carry writer-replay labels. No existing test expresses authorship, so no run applies (no oracle).

## Step 5 - devil's advocate
1. Pattern: dated comments naming a paid run look like hand tuning. They are also what a replay carrying run evidence produces, and the record says that is what happened.
2. Trusted-source assumption: I rely on the orchestrator's records. They are the run's own logs, entered at each step and corroborated by three separate files and the commit messages, but they are not independent of the party the dispute is about.
3. The trigger is not proven; it is contradicted by the record, and nothing in the record supports it.
4. Not a defense-in-depth question.
5. Not applicable.
6. I am not dismissing the claim because it is unlikely. I am dismissing it because the record contradicts its premise.
7. No mitigation was invented. I read the diffs of 605072a, 45cfc90, b2bbd93 and 2f2c3fb, the implement-log step 13 section and the checkpoints from Step 14 onward.
Residual uncertainty: the "saved unchanged" claim cannot be checked against the writer's raw returns. That is a limit of the record, not something a second pass over the code could settle, so I did not take a second pass.

## Step 6 - gates
| Gate | Result |
|---|---|
| 1 Process | pass: every step has cited evidence (diffs, log lines) |
| 2 Reachability | the premise (editing session authored the lines) is not shown; see gate 4 |
| 3 Real impact | would pass if the premise held; moot |
| 4 Proof | FAIL: no record shows the editing session wrote or changed the lines; every commit that touched them is labelled a writer replay saved unchanged, and the prompt branch is listed under the writer's saved content (implement-log.md l.121-123) |
| 5 Bounds | n/a (no arithmetic) |
| 6 Environment | pass (nothing prevents it, nothing enforces it either) |

Caveats for the ledger keeper: the verdict is a finding about the dispute's premise only. It says nothing about whether the (d) and fake cases are good tests; the harness-wording worry is a design matter for the writer's cases, not this finding. The authorship record is the run's own logs; git cannot separate the two authors.

VERDICT: spec-21 FALSE POSITIVE — gate 4 (Proof) FAIL: the prompt branch (45cfc90, implement-log.md l.121-123) and the fake-reply check with its dated comment (b2bbd93, 2f2c3fb, checkpoints.md l.54 and l.59) are each recorded as eval-case-writer output saved unchanged, and no record shows the editing session wrote or changed them
