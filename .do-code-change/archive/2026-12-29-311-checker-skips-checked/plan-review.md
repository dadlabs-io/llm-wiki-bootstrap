## Plan review: the checker list leaves out staged entries already checked

Plan review: FINDINGS

### Findings
1. **The final check never looks at the installed script** (ponytail)
   - **Plan section:** step 2
   - **Code:** `scripts/new-wiki.py:887-906`
   - **Case:** after a docs-only refresh the check is clean while the old script is still installed, so the next cycle lists checked entries again and refuses `--recheck`.
   - **Fix class:** plan error — finish with `install-wiki.ps1 -RefreshOnly`, then `--mode status` saying installed and current.
2. **The total and the unchanged line have no test** (regular)
   - **Plan section:** step 1
   - **Code:** `scripts/wiki-cycle-scope.py:223`
   - **Case:** a build that prints "2 of 2" instead of "2 of 4", or "0 already checked" on every run, passes.
   - **Fix class:** plan error — test `2 of 4 staged entries`, and no "already checked" text under `--recheck`.
3. **`--recheck` would read as a `/wiki-cycle` option** (regular)
   - **Plan section:** `## Docs`
   - **Code:** `skills/wiki-cycle/wiki-seed/wiki-cycle.md:39`
   - **Case:** someone types `/wiki-cycle --recheck`, which the skill does not know.
   - **Fix class:** plan error — the page gives the script command in full and says the option is the script's.
4. **Places that describe the rule are missing from the docs list** (ponytail + regular)
   - **Plan section:** `## Docs`
   - **Code:** `scripts/wiki-cycle-scope.py:8`, `:44-48`, `:193-195`; `agents/wiki-checker/wiki-seed/wiki-checker.md:14`, `:20`; `skills/wiki-cycle/wiki-seed/wiki-cycle.md:88`
   - **Case:** every entry already passed, no checker runs, and no page explains why.
   - **Fix class:** plan error — name both "skips itself" sections and the script's docstrings.
5. **The contract doc changes but keeps its version** (ponytail; regular listed it as unverified)
   - **Plan section:** `## Docs`
   - **Code:** `framework-docs/cycle-step-return-format.md:9`
   - **Case:** two different texts are both version 10.
   - **Fix class:** plan error — version 10 to 11, as earlier changes to this doc did.

### Disputed
none

### What holds up
The skip rule, the helpers it uses, the promote look-alike and the fresh sidecar on re-staging were checked against the code and hold.

### Not checked
- How a live session reacts to "--recheck lists them" on the summary line (ponytail).
- The live counts were taken as quoted; the wiki page and part of `CHANGELOG.md` were not read by a reviewer.
