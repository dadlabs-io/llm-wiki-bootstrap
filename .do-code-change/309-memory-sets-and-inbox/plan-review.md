## Plan review: role sets for sub-agents, a memory map with imported preferences, and a wrap-up inbox

Plan review: FINDINGS

### Findings
1. **The proof that the import works cannot fail, and then the old preferences file is deleted** (ponytail + regular)
   - **Plan section:** step 6 (now 7)
   - **Code:** `.claude/rules/working-with-mark.md:1-35`
   - **Case:** the old file still loads during the check, so a broken import passes; the file is untracked, so git cannot restore it.
   - **Fix class:** plan error — move the old file out first, check, delete the copy last. Fixed.
2. **One filed lesson can push a set over the limit and switch the whole set off** (ponytail + regular)
   - **Plan section:** step 7 (now 9)
   - **Code:** none yet
   - **Case:** a 9,800-character set gains 300; every developer then gets a problem line and no set.
   - **Fix class:** plan error — check the length before filing. Fixed.
3. **Some notes have no named home, or one nothing loads** (ponytail + regular)
   - **Plan section:** Implementation Decisions, Homes
   - **Code:** `seed/best-practices-local/README.md:14-20`
   - **Case:** the preference set has no file name; a one-project note moves to a file no session reads.
   - **Fix class:** plan error — a `preference_set` key; notes with no home stay and are named. Fixed.
4. **The plan does not say whether wrap-up waits for the answer** (ponytail + regular)
   - **Plan section:** step 7 (now 9)
   - **Code:** `skills/wrap-up/SKILL.md:294`, `:356`
   - **Case:** a yes after the push leaves the set uncommitted under a COMPLETE line.
   - **Fix class:** choice — don't wait (as the suggestion box does; a late yes makes its own commit; recommended, and written into the plan), or wait before committing.
5. **The test sandbox cannot run the inbox cases** (ponytail + regular)
   - **Plan section:** step 7 (now 8)
   - **Code:** `tests/skills/wrap-up/check.py:48-53`, `:378`
   - **Case:** the prompt forbids writing outside the sandbox, and the memory folder is outside it.
   - **Fix class:** plan error — a harness step of its own. Fixed.
6. **Looking for `kind` note by note hits our own read guard** (ponytail + regular)
   - **Plan section:** Implementation Decisions
   - **Code:** `scripts/read-guard.py:169`, `:224`
   - **Case:** 51 notes are refused, or all read whole.
   - **Fix class:** plan error — one Grep, then read the matches. Fixed.
7. **A suggestion note names no skill** (ponytail + regular)
   - **Plan section:** Implementation Decisions
   - **Code:** `skills/wrap-up/SKILL.md:287-289`
   - **Case:** the owner is guessed.
   - **Fix class:** plan error — `applies_to` may be a skill's exact name; the step runs before 5.5. Fixed.
8. **Install tests pass with a hook that was never shipped or is left behind** (ponytail + regular)
   - **Plan section:** step 2 (now 4)
   - **Code:** `scripts/_install_tooling.py:60`, `:986`
   - **Case:** the script missing from either list.
   - **Fix class:** plan error — both lists named and tested. Fixed.
9. **"Byte for byte" moves the project-only trial too** (ponytail + regular)
   - **Plan section:** step 6 (now 7)
   - **Code:** `.claude/rules/working-with-mark.md:37-40`
   - **Case:** the trial reaches any project importing the set.
   - **Fix class:** plan error — the two parts go to two files. Fixed.
10. **The live check could pass on a cut-off set** (ponytail + regular)
    - **Plan section:** step 4 (now 5)
    - **Code:** `scripts/wiki-session-start.py:33-36`
    - **Case:** a rule near the top survives a cut.
    - **Fix class:** plan error — ask for the last rule. Fixed.
11. **The no-inbox case can never go red** (ponytail)
    - **Plan section:** step 7 (now 9)
    - **Code:** `tests/skills/run_skill_test.py:262`
    - **Case:** old and new skill both do nothing.
    - **Fix class:** plan error — run it as a plain pass. Fixed.
12. **The rule protecting `MEMORY.md` misses Windows paths** (ponytail)
    - **Plan section:** Invariants
    - **Code:** `tests/skills/wrap-up/trajectory_rules.py:18-20`
    - **Case:** a backslash path is not matched.
    - **Fix class:** plan error — both slashes. Fixed.
13. **Nothing marks the user's own words** (regular)
    - **Plan section:** step 8 (now 10)
    - **Code:** none yet
    - **Case:** an agent's guess signed with the user's name is filed unasked.
    - **Fix class:** plan error — two fixed forms of `from`. Fixed.
14. **The problem line cannot be filled in when the config is unreadable** (regular)
    - **Plan section:** step 1 (now 3)
    - **Code:** none yet
    - **Case:** neither role nor file is known.
    - **Fix class:** plan error — its own wording. Fixed.
15. **The import step needs a docs refresh first** (ponytail)
    - **Plan section:** step 6 (now 7)
    - **Code:** `scripts/_install_tooling.py:166`
    - **Case:** the import points at a missing page.
    - **Fix class:** plan error — refresh named. Fixed.
16. **Pages left out of Docs** (ponytail + regular)
    - **Plan section:** Docs
    - **Code:** `wiki-seed/migrating-from-claude-to-cursor.md:31`, `INSTALL-INVENTORY.md:154`
    - **Case:** they would be out of date.
    - **Fix class:** plan error — four pages added. Fixed.

### Disputed
none

### What holds up
Both reviewers found the shared `project_config` move sound, and a new map page ships with no installer change.

### Not checked
- What a real sub-agent start sends, and whether a sandbox session may delete its own note: step 1 probes both.
- Imports after /compact: step 7.
- The reviewers were given the plan and requirements by path, to read whole, not pasted into the brief as the skill says.
- The corrected plan has not been reviewed again.
