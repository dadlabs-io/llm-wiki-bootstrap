## Plan review: wiki-promote holds an entry whose frontmatter does not parse (task #312)

Plan review: FINDINGS

### Findings
1. **Three texts still say what `--check` names is a sidecar fault** (regular; ponytail raised the first as unverified)
   - **Plan section:** step 2, Scope, Docs; requirements Decision 1 (only `/wiki-promote`'s text changes)
   - **Code:** `skills/wiki-cycle/SKILL.md:125`, `skills/wiki-update/SKILL.md:95`, `agents/wiki-ingester/AGENT.md:266-269`
   - **Case:** a cycle's `--check` exits 1 for an entry with a badly quoted title; the skill says to fix the sidecar, which is valid. Only the printed reason points at the entry.
   - **Fix class:** choice — (a) add one clause to each of the three texts, with the files in Scope and PENDING.md (recommended); (b) leave them, since the printed reason names the entry's frontmatter.
2. **`/wiki-promote`'s own Don't list contradicts the release instruction** (regular)
   - **Plan section:** step 2
   - **Code:** `skills/wiki-promote/SKILL.md:137`
   - **Case:** the new bullet says to correct the entry's frontmatter; line 137 says not to modify the entry during promotion except to remove `status: proposed`.
   - **Fix class:** plan error — step 2 also adds to line 137 "except to release a held entry, as above".
3. **The architecture page would contradict itself** (regular)
   - **Plan section:** Docs, the `50-quality-and-promotion.md` bullet
   - **Code:** that page, lines 70-72 (who uses the frontmatter check), 88-92 (`--check` runs only `_load_sidecar`), 257 (what is never promoted)
   - **Case:** only line 257 is updated, and lines 88-92 still say `--check` judges the sidecar only.
   - **Fix class:** plan error — the Docs bullet names all three places.
4. **The printed reason does not say which field is wrong for the fault seen live** (regular + ponytail)
   - **Plan section:** step 2; Implementation Decisions
   - **Code:** `scripts/_entry_checks.py:208`
   - **Case:** for a title with inner double quotes the detail is expected to be only the parser's first line, "while parsing a block mapping": no field, no line number.
   - **Fix class:** plan error — step 2's release bullet names the usual cause: a double quote inside a double-quoted title, to be written `\"`.
5. **Skipping the paid model run is Mark's choice, and the plan lists no decision** (regular)
   - **Plan section:** Decisions needed; requirements Decision 1
   - **Code:** `CLAUDE.md:154`, `tests/skills/PENDING.md:11-13`
   - **Case:** the card's route names a run of wiki-promote's cases before and after; the plan drops it.
   - **Fix class:** choice — (a) no paid run, script test plus a PENDING.md row (recommended); (b) the before-and-after run on both models.
6. **The refreshed usage page would be left uncommitted in project-notebooks** (ponytail)
   - **Plan section:** step 2
   - **Code:** `CLAUDE.md:164-165`
   - **Case:** `-RefreshOnly` copies the page into the global toolset, and step 2 counts as done with that copy uncommitted.
   - **Fix class:** plan error — step 2 ends with a commit of `notebooks/global-toolset` in project-notebooks, by path.

### Disputed
none

### What holds up
The check sits at the right two places, a WARNING does not hold an entry, `--reject-all` and the existing holds are kept, and `--unsure-yes`, the third caller of `_load_sidecar`, promotes nothing and needs no check.

### Not checked
- By the sorting session: the lines cited in findings 1, 3 and 4 were not reread for this sort (the session was out of context). Confirm them before correcting the plan.
- The exact parser text in finding 4: both reviewers took it from reading, not a run. `check_frontmatter_loadable('---\ntitle: "The "best" way"\n---\n')` settles it.
- After step 1, also run the other tests that call `wiki-promote.py`: test_checker_hold, test_unsure_hold, test_promote_backlinks, test_folder_readme, test_repo_trim_wiring, test_related_section, test_cycle_script_fixes.
- The reviewers did not check the live counts (11 staged entries that pass, 113 at the most) or the decision page.
