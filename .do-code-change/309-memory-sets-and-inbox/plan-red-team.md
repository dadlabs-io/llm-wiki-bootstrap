## Red-team: a script gives sub-agents their role's set, a map and preferences load by import, wrap-up empties the notes inbox

### Kill-assumptions (ranked)
- **Claim:** "Seam: the wrap-up suite's sandbox, notes placed in the sandbox session's own memory folder"
  **Fails if:** the test session cannot find, or may not write in, that folder, which lies outside the sandbox
  **Evidence to get now:** one sandboxed headless session asked to delete a note it was given
  **Kill criterion:** it cannot; the inbox slice then needs another test seam before it is built
  **Cheapest test:** that one session
  **Fix class:** plan error: a probe step first, and a harness step of its own (now steps 1 and 8)
- **Claim:** "a script that puts a role's set into a sub-agent before it starts"
  **Fails if:** the real input or text limit differs from the documented one, or an error escapes the guard and drops the set silently
  **Evidence to get now:** the hook input of one real developer spawn
  **Kill criterion:** no `agent_type` of `developer`, or the last line of the text missing
  **Cheapest test:** a throwaway hook in a sandbox project
  **Fix class:** plan error: the probe (step 1), and imports inside the guard
- **Claim:** "The set is moved byte for byte"
  **Fails if:** the project-only trial section moves with it, or sub-agents stop getting the preferences and nothing checks
  **Evidence to get now:** the last section of the rules file, which I read
  **Kill criterion:** a sub-agent cannot state a preference rule after the move
  **Cheapest test:** ask one
  **Fix class:** plan error: the trial section goes to CLAUDE.local.md, and a sub-agent is part of the check (step 7)
- **Claim:** "asks first", for every note with a kind
  **Fails if:** it also asks about suggestions, which Mark's 2026-12-27 rule files at once
  **Evidence to get now:** requirements Decision 2, which names working style and process only
  **Kill criterion:** any suggestion note asked about before it is put in the box
  **Cheapest test:** the main case holds one suggestion note
  **Fix class:** plan error: suggestions go in the box without asking; sending still asks
- **Claim:** "narrowed in step 7", and the toolset commit
  **Fails if:** the test rule still refuses the Edit, the skill's own "Don't" line stands, or Step 7 of the skill never names the toolset's repository
  **Evidence to get now:** `trajectory_rules.py:18-20`, `skills/wrap-up/SKILL.md:349-350` and `:382`, which I read
  **Kill criterion:** a correct run fails its own suite
  **Cheapest test:** the rule run over one Edit and one Write
  **Fix class:** plan error: all three named in the plan

### Disputed
- **The set is not delivered when the implement step runs in the main session, not a sub-agent** — disputed: true, and accepted: the agreed design is for sub-agents, and the map sends a main session to the coding set. For the requester: keep it, or accept the dispute?

### What holds up
- The agent's name is `developer` in its installed definition, and matchers are agent names.
- The whole-text length check is needed, because text over the limit reaches the agent only as a preview.
- Reading the lesson back before deleting the note means a failure leaves a stale index line, not a lost lesson.
- Silence for a project with no entry.

### Could not assess
- Whether imports are loaded again after /compact: step 7's check settles it.
- No standing rule found: silent with no `role_sets`; `confirm_memory_notes` defaults to true (it matches the two existing settings' default).

VERDICT: KILL-ASSUMPTIONS FOUND
