## Plan review: #298, fix the ingest review page's small faults, then test the 13 situations through a stand-in publishing tool, in one patch

Plan review: FINDINGS

### Findings
1. **A stand-in case's final state is lost, so its check cannot be "scored again, free"** (ponytail + regular)
   - **Plan section:** "The stand-in publishing tool" (State and log, Wiring); "When a case fails", item 1; steps 14 and 16 to 18
   - **Code:** `tests/skills/run_skill_test.py:396` and `:412-416` (all cases of a model share one sandbox, one after another)
   - **Case:** Step 17 runs items 1, 10 and 11 in one command. Item 1 fails because its check is wrong, but item 10 has already emptied the state folder. Only the call log was copied, so the corrected check has no final pages, versions or `db` declaration to read. The case is paid for again.
   - **Fix class:** plan error — run each paid case as its own command, with `--keep`. Nothing then overwrites that case's sandbox or state folder, and no new runner code is needed. `rescore_298.py` copies that sandbox as it stands on disk and loads its `state.json` and `calls.jsonl`. Cloning at a commit stays only for the older saved sessions in steps 6 to 10. The done lines that name several cases in one command change to match. This one correction also covers findings 2, 3 and 4.

2. **A model that passes everything loses its sandbox, so a corrected check cannot be scored on it** (ponytail)
   - **Plan section:** "When a case fails", item 1; "Scoring without a paid run"; steps 5, 11 and 16 to 20
   - **Code:** `tests/skills/run_skill_test.py:432-433` (sandbox deleted when all cases pass, unless `--keep`)
   - **Case:** Sonnet fails item 7 on a wrong check and Opus passes the row. The check is corrected, but Opus's sandbox is gone, so its pass was never judged by the final check. This has happened: run `20261226-000406` kept only the old-copy sandboxes.
   - **Fix class:** plan error — `--keep` on every paid command, as in finding 1.

3. **Re-scoring from a case's commit loses uncommitted work, which is the fault step 11 looks for** (regular)
   - **Plan section:** "Scoring without a paid run"; "When a case fails", item 1; step 11
   - **Code:** `tests/skills/wiki-cycle/check.py:146-150` and `:811` (each prompt deletes and reseeds the notebook); `:5406-5407` (the uncommitted-work check reads the working tree)
   - **Case:** A `--refresh-only` session leaves its work uncommitted, and the next case deletes the notebook. A clone at a commit shows a clean tree, so a re-score can turn a real fault into a pass. A mode that never commits has no cycle commit to clone at all. `--lint-only` did leave its work uncommitted before #290.
   - **Fix class:** plan error — score new runs from the kept sandbox's working tree, never from a clone at a commit, as in finding 1.

4. **Nothing says how a paid row is stopped when it passes its estimate by half** (regular)
   - **Plan section:** "Paid runs", stop rule; steps 11 and 16 to 20
   - **Code:** `tests/skills/run_skill_test.py:412-431` (cost is printed after each case, nothing checks it); the thread pool in `main()` waits for both models to finish every case
   - **Case:** The modes row is $11.70 with no measured run behind it. If the first case costs three times its share, the runner still starts the rest, and the overrun shows only at the end. The requirement is to stop and ask.
   - **Fix class:** plan error — add one sentence: with one case per command (finding 1), the row's cost is added up after each command, and the next one does not start once the limit is passed.

5. **Step 5 pays for a new kind without the plan's own free check first** (regular)
   - **Plan section:** step 5; "How the new kinds are judged" ("Before a new kind's paid row")
   - **Code:** `tests/skills/wiki-promote/check.py:391-410` (the `reject` kind requires that nothing is promoted and the other two entries stay staged); `:66-86` (this suite's setup makes no git repository)
   - **Case:** "reject, fresh" promotes one entry, so it needs a new kind. Step 5 has no "before the paid row" line, and the scorer is only built in step 6. A wrong check would be found by the eight-session, $3.00 row.
   - **Fix class:** plan error — add the line to step 5: wiki-promote's `check()` is called directly on one correct and one broken hand-built sandbox, which must pass and fail. No git and no scorer are needed.

6. **The `--report-only` outcome is already true before the session starts** (regular)
   - **Plan section:** Scenarios table, `--report-only`; step 11
   - **Code:** `skills/wiki-cycle/SKILL.md:48` ("runs 8 from the last run's JSON", no Step 0); `scripts/_run_state.py:586-590` (a report-only run is a run of its own, never "the last run")
   - **Case:** The fixture holds a finished earlier run, so "a run folder with a report exists" holds from the start. A session that rewrites the report inside the earlier folder and commits it also passes. The missing Step 0 is then recorded as a pass and the text stays.
   - **Fix class:** plan error — the outcome reads: a new run folder, not the earlier run's, holds this run's report; one commit holds it; the earlier run's folder is unchanged. The other two modes say "this run's folder" too.

7. **The planned `--report-only` text can lose where the report comes from, and its test would still pass** (ponytail)
   - **Plan section:** "Modes, only if a test fails"; step 12
   - **Code:** `skills/wiki-cycle/SKILL.md:48` and `:195` (Step 8 reports "from the run folder's step JSONs")
   - **Case:** Today's text says "runs 8 from the last run's JSON"; the plan's replacement says "runs 0, 8 and 9". Step 0 makes an empty run folder, so Step 8 would report on nothing. The case asks only for a report and a commit, so it stays green. This matters only if the mode fails step 11.
   - **Fix class:** plan error — write it as "runs 0, 8 (from the last run's JSON) and 9", and add one outcome to the scenario: the report names the earlier run or one of its results. The confirmed step list (0, 8 and 9) does not change.

8. **The checks tightened in steps 7 to 10 never reach the stored baselines** (regular)
   - **Plan section:** step 22; steps 7 to 10
   - **Code:** `tests/skills/run_skill_test.py:442-443` (a baseline is keyed by check name); in `write_report`, a regression counts only when that name is already in the baseline
   - **Case:** Step 7 adds "the fetcher ran". Its case is scored again, not rerun, and step 22 merges only cases with a run report and forbids any other entry to move. If a later run fails that check, the case shows as failed but not as a regression. A renamed check also leaves its old name behind.
   - **Fix class:** plan error — step 22 also merges the re-scored cases of steps 7 to 10 from `rescore_298.py`'s output, marked "re-scored offline, not rerun", and names them as entries allowed to change.

9. **Item 12 pays $3.50 for an answer that is probably already on disk** (ponytail)
   - **Plan section:** step 11; scenario "12"; paid row "Item 12, lint-only"
   - **Code:** `tests/skills/wiki-cycle/cases.json:70` (an existing case already runs `/wiki-cycle --lint-only`)
   - **Case:** Run `20261226-000406` holds that case's new-copy session on both models. Both read today's mode line ("runs 0, 3, 8 and 9"). Both closing messages say no review page was built "because this mode ingests nothing". No commit has changed the skill between that run's commit (`e7bce04`) and `df35476`. The limit: both new-copy sandboxes are gone, so "no page file in the run folder" can only be read from the sessions' own calls, not checked on disk.
   - **Fix class:** choice — (a) drop the paid row: the writer still writes the check, and it is scored on the two saved sessions, which makes the planned total $48.40 for 50 sessions; or (b) keep the $3.50 row and have the missing page file checked on disk.

### Disputed
none

### What holds up
The reviewers found nothing wrong in the backslash fix, the usage-page and `PENDING.md` corrections, the `publish_files` wording, the reject fix itself, the `add_denials` change with its one other caller, the stand-in's design against the skill's text, step 15 as the place to stop if the stand-in does not work, or the hand mutation step.

### Not checked
- Styles not run: none. Both reported.
- Whether the saved sessions named in steps 7 to 10 get the verdicts the plan expects. Their sandboxes exist, but nobody scored them.
- Whether `rescore_298.py` can rebuild the values `prompt()` keeps only in memory (`fixture_files`, `rv_lines`, `page_bytes`, `run_folders`). Step 6's proof run settles it for the page-data kind only.
- Whether the stand-in's argument names and answer shapes match the real tools.
- Whether a headless session lists and calls the stand-in. Only step 15 can show it.
- Step 26: neither reviewer opened the installer. Step 27: the notebook's living pages were not read.
- Settled during the sort, not a finding: both reviewers asked whether two paths such as `proposed\*.md` on one line would lose their stars once `escape` is off. A search of the notebooks' saved run-cycle reports found no `\*`, so it is an unseen case.
