## Plan review: Phase B of new-wiki adds the new wiki folder to the search index

Plan review: FINDINGS

### Findings
1. **Any "already exists" from qmd counts as registered, even for another folder** (ponytail + regular)
   - **Plan section:** Implementation Decisions, "Exit 0 is registered"; step 2, the "already exists" check
   - **Code:** `scripts/new-wiki.py:1384` (where the call goes); qmd's `dist/cli/qmd.js:1561-1573`
   - **Case:** on Mac/Linux qmd names every notebook's collection `wiki`, so a second notebook gets "already exists" for a different folder and the scaffold says it is searchable when it is not. Read from the source; nobody has reported it.
   - **Fix class:** plan error — "already exists" counts as registered only when qmd's output also names this wiki folder; anything else falls to the catch-all. No Mac branch. Decision 3 in requirements.md is reworded to match, and is put to the requester as reworded.
2. **The by-hand commands include the re-index that decision 1 rejects** (ponytail)
   - **Plan section:** Implementation Decisions, `fix` command 2; step 2, the check that runs both commands
   - **Code:** `scripts/wiki-qmd-query.py:275`
   - **Case:** a user whose add failed once is told to refresh every notebook on the machine, though the add alone is enough when it works.
   - **Fix class:** plan error — `fix` holds the add command only; the re-index comes back in both paths if the requester flips decision 1.
3. **Step 3 is called "wording only", but the read-back line is an instruction no script test covers** (regular)
   - **Plan section:** step 3's stakes line; Docs, the `tests/skills/PENDING.md` row
   - **Code:** `skills/new-wiki/SKILL.md:223-235`
   - **Case:** the add fails, and the session's closing message leaves the command out; every planned test still passes.
   - **Fix class:** plan error — the stakes line and the PENDING row say the read-back is unproven until the next new-wiki run. Whether to run the sessions now is requirements decision 4, already a question for the requester.
4. **The printed command drops the index name the real call used** (regular)
   - **Plan section:** Implementation Decisions, `fix` command 1
   - **Code:** `scripts/_wiki_config.py:480`
   - **Case:** in a new-wiki test session (`WIKI_QMD_INDEX` set) the add fails, the session runs the printed command, and it writes to the real index.
   - **Fix class:** plan error — the printed command carries the same `--index` as the call.
5. **"What qmd printed" does not say which stream** (regular; contract gap)
   - **Plan section:** Implementation Decisions, the catch-all
   - **Code:** `scripts/wiki-lint-mechanical.py:238`; qmd prints the folder path twice on stdout before indexing
   - **Case:** a failure while indexing shows progress lines in the 200 characters and hides the error.
   - **Fix class:** plan error — stderr, or stdout when stderr is empty, as the lint does; read as UTF-8 with errors replaced, as the repo's other qmd calls do.
6. **With no qmd, the reason does not say how to get it** (ponytail; contract gap)
   - **Plan section:** Implementation Decisions, "no qmd"
   - **Code:** `scripts/wiki-qmd-query.py:252`
   - **Case:** the user runs the printed command and gets "command not found".
   - **Fix class:** plan error — the reason uses the search helper's own words, which name the install command.
7. **The timeout has a test and a seam of its own, for a case nobody has seen** (ponytail)
   - **Plan section:** Testing Decisions, "Seam (timeout only)"; step 2, the timeout check
   - **Code:** none yet
   - **Case:** no evidence that the add ever hangs; it ends in the same catch-all the missing-program check tests.
   - **Fix class:** plan error — the time limit stays in the catch-all; its seam and test go, and the plan says it is untested.

### Disputed
none

### What holds up
Both reviewers found step 1's guards sound: the suite's settings reach the session, both test helpers copy the environment, and the other Phase B tests stop before the new call.

### Not checked
- The four `wiki:` pages under `## Docs`.
- Whether a killed or failed add leaves a half-filled collection (qmd saves the entry before it indexes): read from the source, not run.
- Whether `--name <full path>` would fix the Mac/Linux naming: needs a run there.
- That the freeze check stays clean after step 1's edits: the plan's own done line runs it.
