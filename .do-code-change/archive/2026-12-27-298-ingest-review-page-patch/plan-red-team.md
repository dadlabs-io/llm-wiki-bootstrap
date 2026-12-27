## Red-team: #298, fix the review page's small faults, then test the 13 situations through a stand-in publishing tool, in one patch

### Kill-assumptions (ranked)

- **Claim:** The two rebuild cases will run red on the old copy, because the old text makes a session use `publish_version` (step 16: "the old copy fails on the tool it used, nothing else").
  **Fails if:** a model given the old text picks `publish_files` by itself. The old copy then passes, `--red-green` does not exit 0, and step 16 cannot meet its done line.
  **Evidence to get now:** This has already happened once in a live session. #290's `checkpoints.md:151` says: "Rebuild on 2026-12-24 used `publish_files` with `slug` and `base_version`, not `publish_version`, which the text names." The stand-in offers both tools. Step 16 foresees the case ("reported to Mark as 'not provable red', not forced"), but it does not say whether the step is then done or whether the fix may be installed. The standing rule is in the repo's `CLAUDE.md`: "A behavioural change is installed once its new cases run red then green". `tests/skills/README.md:43-49` sends a case that is green on the old copy back to the writer and does not count it as proof.
  **Kill criterion:** either rebuild case passes on the old copy on either model.
  **Cheapest test:** after step 15, run the first rebuild case on the old copy only, on one model, before paying for the whole row.
  **Fix class:** choice — if the old copy passes: (a) Mark accepts the text fix without a red, with his answer recorded as what closes step 16; (b) the writer finds another scenario; or (c) the wording change is held out of the patch. Ask at Plan confirmation, so the paid run does not end in an undefined state.

- **Claim:** Rerunning the failed case is enough proof when an instruction is changed ("When a case fails", item 2, used by steps 11, 12 and 17 to 20).
  **Fails if:** the standing rule on fresh cases applies to those edits. The fix would then be proven only on the scenario it was written against.
  **Evidence to get now:** `tests/skills/README.md:20` says: "After each behavioural change: two `fresh` cases, scenarios that did not exist while the change was made." Steps 17 to 20 add no fresh case for a changed instruction. Step 12 adds one, and only "if only one mode failed". Decision 4 quotes the two-case rule but reports a shortfall only for rejecting. On the other side, the settled requirements ask only that "the instruction is fixed in this patch and that case runs red then green".
  **Kill criterion:** Mark, shown both texts, says the two-fresh-cases rule applies to instructions changed in this patch.
  **Cheapest test:** put the two quotes to Mark as one question at Plan confirmation.
  **Fix class:** choice — (a) rerun only, as planned, with the exception to README:20 recorded; or (b) two fresh cases for each changed instruction, with the "only if" rows of the spend table priced again.

- **Claim:** The three mode cases can tell a real fault from a pass (step 11), where the fault is only "work left uncommitted" or "no report".
  **Fails if:** the new cases also go through the suite's common checks, which ask for more than that. A mode that did its job would then be recorded as failed.
  **Evidence to get now:** The reviewer's attack was that no existing case or check covers these modes, so the claim is unproven. I read the common part of `check()` in `tests/skills/wiki-cycle/check.py` (about lines 4930-5007 and 5399-5410). It applies to every kind that is not a talk, unless that kind returns early or drops results. It asks for a completed scratchpad, a note beside every step's JSON, and all the quick lint steps' files. It also fails a run holding a `claims` or `lint-semantic` step as "full only". From the code, a correct `--claims-only` run would fail that last check. The plan says "no check asks for it" about a missing step note, but the writer's brief never carries check code and nothing tells the writer about the common checks. Step 11 softens this: a verdict caused by the check goes back to the writer and is scored again, free.
  **Kill criterion:** a correct narrow-mode run folder fails any check other than the two named faults.
  **Cheapest test:** build by hand the run folder a correct `--claims-only` run leaves, and score it through `check()` offline before step 11.
  **Fix class:** plan error — say in the plan and in the writer's brief that the three mode kinds are judged only on their listed outcomes and skip the common run checks, and score one correct hand-made run folder per mode offline before the paid row.

- **Claim:** The five tightened checks can be scored offline on saved sessions (steps 6 to 10).
  **Fails if:** nobody builds the scorer. The reviewer found no option in `run_skill_test.py` that scores a saved run, and I read the file and found none either.
  **Evidence to get now:** The plan lists offline scoring as a seam and names `parse_events`, but no step says what does the scoring or where it lives. The method exists: the notebook's pattern page `rescore-a-saved-skill-test-session-from-its-own-commit-2026-12-26.md` describes it, and page 95 calls it a throwaway script. For step 6, `add_denials(add, run)` is not given the sandbox its new rule depends on, and `test_wiki_cycle_nothing_outside.py` calls it with those same two arguments.
  **Kill criterion:** step 6 starts with no named way to score a saved session.
  **Cheapest test:** score one saved parallel-workers session with the unchanged checks, following the pattern page, and compare the result with its stored verdict.
  **Fix class:** plan error — name the throwaway scoring script and the pattern page it follows in steps 6 to 10, and say in step 6 how `add_denials` learns the sandbox and that its other caller changes with it.

### Disputed

- **Offline proof, "fails if the saved runs or their sandboxes are gone"** — disputed: runs `20261225-164122`, `20261225-233810` and `20261225-233813` are in `tests/skills/.results/wiki-cycle/`, each with both models' sandboxes. For the requester: keep it, or accept the dispute?
- **Reject in the talk, "fails if the saved red is missing or failed for another reason"** — disputed: in `20261225-164122` that case failed on both models on one check only, "the entry and its sidecar are in _inbox/rejected/". The saved commands show both sessions moving the entry and running `rm` on the details file. For the requester: keep it, or accept the dispute?
- **Rebuild red then green, "fails if the old copy runs the new scripts"** — disputed: the leak is real and has been seen once (00-system-overview.md:253-255 and page 95: an old-copy session ran the live repo's script on 2026-10-23). Here the only script that changes is the page builder, by one line about backslashes, and the red rests on which publishing tool was called. A leaked builder would not change that verdict. The standing note does say such a case "needs a check that the command ran from the copy under test". For the requester: keep it, or accept the dispute?
- **Modes, "fails if a mode passes with a wrong step list, and the text stays wrong"** — disputed: Mark confirmed testing the modes and fixing them "only if the fault is real". Leaving a passing mode's text alone is his decision. For the requester: keep it, or accept the dispute?
- **Proof per instruction, "fails if the red and the green are two separate reports"** — disputed: the requirements ask that the case runs red then green, and a failed run on the unchanged text plus a rerun shows that. It does differ from the README's single `--red-green` command. For the requester: keep it, or accept the dispute?
- **Proof per instruction, "fails if the text in steps 17 to 20 is no longer `df35476`"** — disputed: the plan claims only that the instruction under test is unchanged, and step 21 names any case whose instruction changed after it passed and judges it for a rerun. For the requester: keep it, or accept the dispute?
- **Backslash, "fails if `\|` in a table cell loses its backslash"** — disputed: the requirements do say every backslash is shown as written, and my probe confirms this one is not. But nobody has seen it happen: in the 36 saved run-cycle reports I rendered with the planned setting, none lost a backslash. The plan states the exception but does not list it under Decisions needed. For the requester: keep it, or accept the dispute?
- **Page builder, "fails if a rejected entry that now has a details file is not handled"** — disputed: `with_entry_fields` already reads a rejected entry's details file when there is one, and `test_review_page.py` already has a test that a rejected entry still builds. No change is planned or needed. For the requester: keep it, or accept the dispute?

### What holds up
- **The converter fix.** With `image` and `escape` both off, `\_` keeps its backslash in plain text and in a table cell, and a code span shows one backslash. I probed this with my own converter setup, not the script itself.
- **The reject facts.** `/wiki-promote`'s Step 5 text and the existing check both have the old delete behaviour, as the plan says.
- **The stand-in's tool names.** They match none of the blocked prefixes I read in `check.py`, so the deny list can stay as it is.
- **Merging baselines case by case, never with `--save-baseline`** (step 22). Page 95 asks for exactly this.
- **Replacing existing checks.** The README leaves that to the requester at this point, and Decision 2 asks.
- **The hand mutation pass on the page builder only.** `.claude/do-code-change.json` limits it to files under `scripts/`.
- **The GitHub case.** Both saved sessions contain a worker command naming `wiki-fetch-repo.py`, and the Opus tree listing comes after it. I read the commands, not their results.
- **The paid-runs table.** The planned total and the maximum both add up.

### Could not assess
- Whether a headless session can use the stand-in with no claude.ai server beside it. The saved talk sessions I checked started with four claude.ai connectors connected. `claude --help` says `--strict-mcp-config` ignores other MCP configurations, but only step 15 can show it. The plan stops there if it fails, which is the right place.
- Whether the real tools take a link where an id is expected, and what they say when a page is gone. The plan already labels both as assumed.
- Whether the three modes really have the fault. Only step 11 can show it.
- `CONSTRAINTS.md`: there is none in the repository, so no rule was checked against one.
- no standing rule found: a mode that passes on both models keeps its text (the requirements back it).
- no standing rule found: a refused write is set aside only inside the case's own sandbox.
- no standing rule found: `\|` in a table cell shows `|`.

VERDICT: KILL-ASSUMPTIONS FOUND
