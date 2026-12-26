# fp-check: risk-3, round 1, change #290

Scope: the one disputed finding. Result: the mechanism it describes is real, but it is not a defect against the agreed plan. It is a recoverable gap that the plan names and accepts.

## Step 0: the claim restated

- Defect: Step 8.5 (build and publish the review page) runs after the run report is written and before the run's only commit (Step 9).
- Trigger: a publish or declare call that hangs or waits on a prompt, or a session that dies, during Step 8.5.
- Claimed impact: the run stays uncommitted and `unfinished` never lists it.
- Actor: no attacker. This is a claim of wrong behaviour in the operator's own cycle run.
- Proposed fix: commit first, then publish and record the link in a follow-up commit.
- Recent change: Step 8.5 came in with c0dd8a8 (steps 9-10 of this change).

## Step 1: the path

- `skills/wiki-cycle/SKILL.md:197-203`: Step 8.5 runs after the report. A non-zero exit of the build adds a "Needs you" line and goes on to Step 9.
- `skills/wiki-cycle/reference.md:115-124`: publishing looks for an earlier publish, publishes, records the link, declares `db`. A failed or unavailable publish writes fallback lines and goes on. Neither path handles a call that never returns.
- `skills/wiki-cycle/SKILL.md:205`: Step 9 commits once, the notebook's path only.
- `scripts/_run_state.py:232-247`: `unfinished` skips any run folder that holds `<id>-run-cycle-report.md` (line 237), before it looks at the scratchpad's Status.

Both halves of the mechanism hold on reading. SKILL.md:203 "No failure here stops the run" speaks of failures and says nothing of a hang.

## Step 2: the trigger

A session can die at any point, so that trigger needs nothing special. Whether the publish call can actually stop at a prompt is not verified here, and nothing I read proves it either way. The verdict does not depend on it, because the plan accepts that outcome too.

## Step 3: impact, against the agreed spec

The plan settles each part of the finding:

- Hang or prompt, `plan.md:95-96`: "A publish or declare call that hangs or waits on a prompt is accepted as a trade-off (tool calls time out; Mark runs with full permissions). The run keeps its one commit."
- The invariant itself, `plan.md:175-176`: "A build or publish failure never stops the run, its report or its commit (a hanging tool call is the accepted exception)".
- Dead session not listed, `plan.md:101-103`: "a run that dies after its report, in Step 8.5, is not listed as unfinished, the same as a death in Step 9 today". `_run_state.py:237` confirms the comparison: a folder with a report is skipped whichever later step died.
- The proposed fix, `plan.md:177`: "One commit ends the run". Committing before publishing would break it.
- The fix was already weighed: `plan-red-team.md:26` offered "commit the run before publishing and put the link in a follow-up commit" as the alternative, before implementation. The plan took the other option.

What Mark saw: `checkpoints.md:26` records that the plan and the red-team were shown at Plan confirmation, and that "a hanging publish call accepted as a trade-off" was among the mechanics shown once. No objection is recorded. None of his quoted replies speaks to that item, and the checkpoint line does not list the "not listed as unfinished" gap separately (it is in plan.md).

Real cost if it happens: the run's files stay in the working tree, uncommitted. Step 8.5 deletes nothing. `--resume <id>` can finish the run if the id is known (reference.md:126), but `unfinished` will not offer it. Since a later cycle's Step 9 adds the whole notebook path, I infer it would commit the leftover files; I did not run that. This is a recoverable robustness gap, not harmless, and not a broken invariant or done criterion.

One fair point for the finding: Step 8.5 adds a build and a publish to the window between report and commit, so the window is wider than the Step 9 death the plan compares it with. The plan says so in effect ("keeps that window to build and publish").

## Step 4: sketch

```
cycle run -> Step 8 writes <id>-run-cycle-report.md
          -> Step 8.5 publish call never returns, or the session dies
          -> Step 9 not reached: notebook changes uncommitted
next run  -> unfinished_runs(): report file exists -> continue (folder not named)
```

No existing test expresses the whole claim. `tests/scripts/test_cycle_scope.py:353-377` covers which folders `unfinished` names, not an interrupted Step 8.5. I ran no test.

## Step 5: devil's advocate

1. Pattern rather than defect? Partly. "Side effect before commit" looks risky; here the order is deliberate, and the report has to exist first because the page embeds it.
2. Assuming control of data a trusted component sets? No. The claim involves no actor-supplied data.
3. Condition proven or assumed? A session death is possible. A publish prompt or hang is assumed, not proven.
4. Defence-in-depth against primary control? The unfinished listing is a recovery aid. The run's output is still on disk without it.
5. Pattern-matching on scary code? No: the path is as described. The question is whether it breaks anything agreed, and it does not.
6. Dismissing it as unlikely? No. The verdict rests on the plan's accepted trade-off and the recoverable effect, not on likelihood.
7. Inventing a mitigation? I re-read `SKILL.md:197-205` and `_run_state.py:226-247` after concluding. I do not rely on "tool calls time out" or "full permissions": both are the plan's statements, unverified here.

## Step 6: gates

| Gate | Result | Evidence |
|---|---|---|
| 1 Process | pass | Steps 0-5 above |
| 2 Reachability | pass | Any cycle that ingested reaches Step 8.5; a session death needs no actor |
| 3 Real impact | FAIL | No privilege boundary and no data lost. The hang is the named exception to the invariant (plan.md:175-176), the unlisted death is a stated gap (plan.md:101-103), and the fix would break "One commit ends the run" (plan.md:177) |
| 4 Proof | pass | Sketch in Step 4, from reading; not run |
| 5 Bounds | pass | Report exists, then interruption before commit: line 237 skips the folder |
| 6 Environment | pass | No platform protection shown that prevents it |

## Still open (not part of the verdict)

Plan step 12 includes one unattended publish. I did not read a recorded result for it. If it shows that an unattended publish stalls or waits on a prompt, the run would end uncommitted on every such cycle, which is a different weight from a rare death. That result should then go back to Mark, since the trade-off was accepted on the premise in plan.md:95-96.

VERDICT: risk-3 FALSE POSITIVE — gate 3 (Real impact) FAIL: the effect is recoverable and already accepted by the agreed plan: the hang is the named exception to "never stops the commit" (plan.md:95-96, 175-176), the unlisted dead run is a stated gap (plan.md:101-103), and the proposed fix would break "One commit ends the run" (plan.md:177) (no oracle)
