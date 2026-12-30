# Review round 1: 312-promote-holds-unparsed-frontmatter

Change: the working tree against ad2a6312d2b326050a092d7fab269a11a534b58a, `.do-code-change/` left out. 10 files, 239 changed lines, one part per axis. Spec source: `plan.md` and `requirements.md` in the run's folder.

## Standards
- [suggestion] `scripts/wiki-promote.py:55-73, 823` — R25 Cleanup past the task: edits unrelated to the frontmatter hold ride along with it (the unused `timezone` and `_default_vault` imports removed, `# noqa: E402` dropped from four imports, `print(f"  Backlinks to add:")` made a plain string). Fix: keep only what the new `check_frontmatter_loadable` import needs and restore the rest, or name the cleanup in the CHANGELOG entry.
- [suggestion] `tests/scripts/test_frontmatter_hold.py:158-162` — Never-seen-live rule, applied to a test: check 6 stages a non-UTF-8 entry (`write_bytes(b"\xff\xfe not text")`), a case with no evidence of having happened, and the code adds no branch for it. Fix: delete check 6, or keep it as the requester's choice.
- [suggestion] `tests/scripts/test_frontmatter_hold.py:70` — the fixture sidecar breaks the documented sidecar contract: it carries `"suggested_backlinks": ["research/tooling/old-a.md"]`, while `skills/wiki-update/SKILL.md:93` says "objects, never strings". Fix: `{"file": "research/tooling/old-a.md", "link_text": "Old A", "link_target": "<slug>.md"}`.
- [nit] `tests/scripts/test_frontmatter_hold.py:167-168` — R13 Test coupled to the implementation: it asserts wording inside the script's docstring (`"frontmatter does not parse" in " ".join(doc.split())`), so a correct rewording fails it. Fix: drop the docstring assertion; the `--help` and HELD-line checks cover what a user sees.

Unverified:
  - That each cleanup edit in the first finding was needed to turn a Pre-review check green. Commit 3a38d7c ("clear the pre-review reds") made all of them, but no check output was given to this review.

Checks made:
  - First finding: `git show 3a38d7c` shows that every edit it names came in that commit, not in the implement commit.
  - Second finding: requirements.md Decision 2 has Mark deciding that an entry file that cannot be read stops the command, and rules T3 and T5 say "the one catch-all has the one test". Both bear on whether check 6 should go.
  - Third finding: `_normalize_backlinks` (`scripts/wiki-promote.py:139`) accepts a bare string, so the fixture's shape does not break the promotion. The one sibling test in `tests/scripts/` that sets this field (`test_cycle_script_fixes.py:246`) uses objects.
  - Fourth finding: plan.md step 1 lists "The script's own help text and docstring name the new reason" among its done criteria, which is what this assertion checks.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | new names read in context |
| S2 Duplicated Code | clear, by this lens | Grep `check_frontmatter_loadable(`; it judged the repeated expression acceptable, while the Around lens reports it as a finding |
| S3 Feature Envy | clear | `_frontmatter_problem` read |
| S4 Data Clumps | clear | diff read |
| S5 Primitive Obsession | clear | the shared check is reused |
| S6 Repeated Switches | clear | no new mode branch |
| S7 Shotgun Surgery | clear | the four text edits describe one hold |
| S8 Divergent Change | clear | the new function gives one more hold reason |
| S9 Speculative Generality | clear | diff read |
| S10 Message Chains | clear | diff read |
| S11 Middle Man | clear | diff read |
| S12 Refused Bequest | clear | diff read |
| G25 Magic numbers and enums | clear | diff read |
| F3 Flag Argument | clear | no mode parameter added |
| R1 Answers and mutates | clear | the new function only reads |
| N7 Hidden Side Effect | clear | no write in the new function |
| C5 Commented-out Code | clear | diff read |
| R26 New code nothing uses | clear | called in `--check` and in the promote loop |
| Comments and docstrings | clear | docstring and help text updated with the code; ids and dates in comments left to the prescan |
| Names | clear | diff read |
| Functions and control flow | clear | the two call sites and the new function read |
| Error handling | clear | no handler added; the read error is raised |
| Tests | found | the second and fourth findings; no skipped test, no loosened assertion |
| Refactoring and scope | found | R25, the first finding |
| Python | clear | PY4-PY6 n/a (no async code); the module-level `check()` pattern matches the sibling tests |
| Documented conventions (CLAUDE.md, sidecar contract) | found | the third finding |

Well built: the hold reuses `check_frontmatter_loadable` from the shared `_entry_checks.py` instead of parsing again, and the wording matches across the script, the skill and the usage page.

## Spec
- [nit] `skills/wiki-update/SKILL.md:95` and `agents/wiki-ingester/AGENT.md:267` — the planned clause was added, but the sentence before it still understates what `--check` exiting 0 proves.
  - Intent: plan.md step 2, the three texts on `--check` "each gain one clause: the fault it names may be in the entry's frontmatter".
  - Implemented: "Exit 0 means it parses and names a folder" and "It proves the sidecar exists, parses, and names a full-path `target_folder`". Exit 0 now also means the entry's frontmatter parses (`scripts/wiki-promote.py:758`).
  - Affected: a session or ingest worker that takes the sentence as the full meaning of exit 0. The added clause limits the effect.
  - Fix: add "and the entry's frontmatter parses" to each sentence, or keep the one-clause limit Mark chose.

Unverified:
  - Whether `test_frontmatter_hold.py`, `test_checker_hold.py` and `test_unsure_hold.py` pass: not run by this review. The requester reports the new test green in Pre-review.
  - PyYAML in the installed environment: the motivating case is caught only by the YAML branch of `check_frontmatter_loadable`. `pyproject.toml` declares `pyyaml>=6.0`, and the doubt log settled the point on that basis. `import yaml` in the environment the installed script uses would confirm it.
  - Whether the entries `test_unsure_hold.py` stages through `wiki-update.py --unsure` have frontmatter that parses: that output was not read by this lens.
  - Whether the import, noqa and f-string cleanup belongs in this change: the plan is silent and no exclusion covers it.

Checks made:
  - The three notebook pages were compared with the code through `git show 1f22b728f`: they match. That commit did edit the intro of `50-quality-and-promotion.md` (it now names the promote script), which the lens had recorded as unchanged.

| Claim | Verdict | Search |
|---|---|---|
| Decision: `_frontmatter_problem` returns None or one string, findings joined by `; ` | clear | `wiki-promote.py:403-408`; Grep `_frontmatter_problem` |
| Decision: asked only when the sidecar gives no problem | clear | `:758`, `:791-795` |
| Decision: the held line ends "correct the entry's frontmatter and re-run" | clear | `:795`, `:798` |
| Decision: held before the unsure question, the prompt and any write; `--reject-all` still rejects | clear | `:785-789`, `:794-799`, `:801-829` |
| Decision: an unreadable file raises | clear | `:406-407`, no handler |
| Step 1: the good entry is promoted | clear in code | the loop from `:781`; asserted in the test's section 3; run listed under Unverified |
| Step 1: a WARNING-only entry is promoted | clear in code | the ERROR filter at `:407`; asserted with `warned` |
| Step 1: `--check` exits 1 and names `frontmatter-yaml-parse` | clear in code | `:754-769`; asserted in section 1 |
| Step 1: `--auto` exits 4, its line, still staged, nothing in the wiki | clear in code | `:796-799`, `:914`; asserted in section 3 |
| Step 1: `--review` holds without asking | clear in code | `:796-799` comes before `:829`; asserted in section 2 |
| Step 1: once corrected, `--check` exits 0 and `--auto` promotes | clear in code | asserted in section 4 |
| Step 1: an invalid sidecar is still held with "fix the sidecar" | clear in code | `:792`; asserted in section 3 |
| Step 1: help text and docstring name the reason | clear | `:19-33`, `:686-687` |
| Step 1: uses the shared check | clear | Grep `check_frontmatter_loadable` |
| Step 1: one parse per staged entry | clear | `:758`, `:794` |
| Step 2: the release bullet names the usual cause | clear | `skills/wiki-promote/SKILL.md:120` |
| Step 2: the three other texts each gain a clause | found (nit) | the finding above; the wiki-cycle text is clear |
| Step 2: the Don't line's exception | clear | `skills/wiki-promote/SKILL.md:138` |
| Step 2: install, status, toolset commit | n/a | a later finish step, meant to be undone now |
| Invariant: a bad sidecar or an uncorrected checker `fix` is still held | clear in code | `:757-762`, `:791-792` |
| Invariant: an unsure repo is held until the yes | clear in code | `:801-807` unchanged |
| Out of scope: no repair, no other check at promotion | clear | the new function only reads |
| Out of scope: the lint, `wiki-update.py` and the shared check unchanged | clear | none is in the diff's file list |
| Exclusion: existing holds and `--reject-all` unchanged | clear | `:785-807` |
| Exclusion: entries already in the wiki untouched | clear | no write added |
| Docs: usage page `wiki-promote.md` | clear | diff read |
| Docs: `INSTALL-INVENTORY.md` | clear | diff read |
| Docs: `CHANGELOG.md` | clear | diff read |
| Docs: `tests/skills/PENDING.md` | clear | four rows, no suite run, as decided |
| Docs: `30-the-research-cycle.md`, Step 2.5 | clear | the page read |
| Docs: `50-quality-and-promotion.md`, three places | clear | Grep `task #312`, the passages read |
| Docs: the loadability decision page | clear | its `Since then` list read |
| Requirements decision 1: release text and three clauses | clear | the step 2 rows |
| Requirements decision 2: anything unseen stops the command | clear | `:406-407` |

Well built: the new check sits after the sidecar check and before the unsure question, the prompt and any write, and `--reject-all` returns first, so the order matches the plan.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk | Around |
|---|---|---|---|---|---|---|
| `scripts/wiki-promote.py` | MEDIUM (business logic: what is held; a check added, none removed) | 1 | in full | in full | — | in full |
| `tests/scripts/test_frontmatter_hold.py` | LOW (test) | 1 | in full | in full | — | in full |
| `skills/wiki-promote/SKILL.md` | LOW (wording) | 1 | in full | in full | — | in full |
| `skills/wiki-cycle/SKILL.md` | LOW (wording) | 1 | in full | in full | — | in full |
| `skills/wiki-update/SKILL.md` | LOW (wording) | 1 | in full | in full | — | in full |
| `agents/wiki-ingester/AGENT.md` | LOW (wording) | 1 | in full | in full | — | in full |
| `skills/wiki-promote/wiki-seed/wiki-promote.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — | in full |

"In full" means every changed line was read, as the brief defines it. No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: FINDINGS
- [suggestion] `scripts/wiki-promote.py:406-407` — `_frontmatter_problem()` adds another copy of the "ERROR findings as `code: detail`" expression that `scripts/wiki-update.py:829` and `:1387` already hold.
  - Case: a change to which findings block an entry has to be made in every copy, or filing and promotion disagree. plan.md's "each formats its own message around the shared check" holds for the surrounding message, not for this list.
  - Fix: one `frontmatter_errors(text)` helper in `_entry_checks.py`, used by all of them. requirements.md says `wiki-update.py` stays as it is, so widening the change is the requester's choice.
  - Reviewer's addition: `scripts/_install_tooling.py:890` holds the same expression, so the new one is the fourth copy.

Nearby:
  - `scripts/wiki-promote.py:858` `main()`, `--verify` — passes `str(vault.parent)` (the topic root) where `wiki-verify.py:154` joins the vault with the topic.
    - Case: in the normal `<topic_root>/wiki` layout this gives `<topic_root>/<topic>`, which does not exist, so `--verify` only warns ("topic root not found") and the entry stays unverified.
    - Fix: pass `str(vault.parent.parent)`.
  - `scripts/wiki-promote.py:475-476` `_init_truth_status_sidecar()` — swallows a read or parse error and carries on with `existing = {}`.
    - Case: a corrupt `_signals/<slug>.json` reads as empty and is overwritten as `unverified`; its earlier fields are lost with no warning.
    - Fix: delete the `try`/`except` and let the error stop the command.
  - `scripts/wiki-promote.py:601` `reject_entry()` — looks only for the dot-form sidecar name.
    - Case: rejecting an entry with a legacy `_proposed_metadata.json` sidecar leaves that sidecar in `proposed/`; the #298 row in `tests/skills/PENDING.md` already records it.
    - Fix: use `_find_sidecar(md_path)`.
  - `scripts/wiki-promote.py:830-832` `main()` — the docstring promises exit `3  user cancelled`, but `q` only breaks out of the loop.
    - Case: answering `q` in `--review` exits 0 when nothing was held.
    - Fix: delete the `3` line from the docstring, or return 3.

| File or search | Read | Why |
|---|---|---|
| `scripts/wiki-promote.py`, `tests/scripts/test_frontmatter_hold.py` | in full | changed code |
| `skills/wiki-promote/SKILL.md`, its usage page | in full | changed |
| `skills/wiki-cycle/SKILL.md` | in part (115-209) | changed section and its callers |
| `skills/wiki-update/SKILL.md` | in part (80-109) | changed section |
| `agents/wiki-ingester/AGENT.md` | in part (250-276) | changed section |
| `CHANGELOG.md` | in part (1-24) | changed section |
| `INSTALL-INVENTORY.md` | in part (95-108) | changed row |
| `tests/skills/PENDING.md` | in part (18-32) | changed rows |
| Grep `_frontmatter_problem`, `_load_sidecar`, `promote_entry`, `_default_vault`, the script's name in `*.py` | 28 files | no importer seen that relies on a removed import |
| Grep `check_frontmatter_loadable` | 8 files | the function itself is unchanged |
| Grep HELD, exit 4, "fix the sidecar", `--check`/`--auto` in shipped folders | 11 files | exit codes keep their meaning |
| Grep `wiki-promote`, HELD, `--check` in `skills/wrap-up/SKILL.md` | 5 lines | caller |
| Grep `_inbox/proposed`, `"proposed"` in `scripts/` | 12 files | no second promotion path in the matched lines |
| Grep fixture frontmatter in six promote tests | 6 files | whether a staged fixture would now be held |
| Grep `wiki-promote.py` in `tests/skills/wiki-cycle/check.py` | matches, 4505 and 5972 among them | caller |
| Grep `def resolve_vault_topic` | 1 match | an explicit vault is returned unchanged |
| `scripts/_entry_checks.py` | in part (95-244) | callee |
| `skills/wrap-up/SKILL.md` | in full | caller; its line 192 names only the sidecar cause, but the HELD line says what to correct |
| `scripts/wiki-verify.py` | in full | callee of `--verify` |
| `tests/scripts/test_checker_hold.py` | in full | fixtures have quoted titles |
| `tests/scripts/test_unsure_hold.py` | in part (25-214) | entries are filed by `wiki-update.py` |
| `tests/scripts/test_repo_trim_wiring.py` | in part (60-229) | same |
| `tests/scripts/test_folder_readme.py` | in part (75-113) | fixtures have quoted titles |
| `tests/scripts/test_promote_backlinks.py` | in part (28-87) | same |
| `tests/scripts/test_cycle_script_fixes.py` | in part (225-274) | same |
| `tests/skills/wiki-update/check.py` | in part (1810-1837) | caller of `--check` |
| `tests/skills/wrap-up/check.py` | in part (795-829) | caller; the match at 1697 was not read |
| `tests/skills/wiki-cycle/check.py`, `scripts/_wiki_config.py`, `_install_tooling.py`, `wiki-lint-mechanical.py`, `wiki-update.py` | not read | Grep lines only |
| `wiki-fetch-drive-folder.py`, `wiki-fetch-pdf.py`, `wiki-fetch-repo.py`, `wiki-fetch-youtube.py`, `wiki-index-per-folder.py`, `wiki-index.py`, `wiki-list-add.py`, `wiki-list-process.py`, `wiki-list-render.py`, `wiki-map-compile.py`, `wiki-reciprocate-backlinks.py`, `wiki-rollback.py` | not read | matched only on `_default_vault` or `proposed` |
| `wiki-transcribe.py`, `_cycle_common.py`, `_raw_dedup.py`, `_run_state.py`, `new-wiki.py`, `wiki-cycle-scope.py`, `wiki-dequeue.py`, `wiki-feeds.py`, `wiki-review-page.py` | not read | matched; no call to the changed code in the lines shown |
| `test_wiki_cycle_nothing_outside.py`, `test_global_toolset.py`, `test_seeded_gold_files.py`, `skills/wiki-cycle/reference.md`, `skills/wiki-update/fetchers.md` | not read | matched |

Well built: the hold is one small function, asked only after the sidecar checks and before any prompt or write, so the existing holds keep their order and hints.

## Summary
Standards: 4 findings (3 suggestion, 1 nit). Worst: the three suggestions, on unrelated cleanup in the script, the unreadable-file check and the fixture's sidecar shape.
Spec: 1 finding (nit): two sentences understate what `--check` exiting 0 proves.
Change risk: not run, no HIGH file.
Around lens: 1 in-change finding (suggestion: another copy of the error-list expression) and 4 nearby items (advisory, older than this change).

The lenses differ on the repeated error-list expression: the Standards lens marked duplication clear, the Around lens reports it. Both are kept as reported. All ten files had every changed line read on both axes.

needs-a-human: none.

1. Files changed: none (review only), apart from this report: `C:/github.com/llm-wiki-bootstrap/.do-code-change/312-promote-holds-unparsed-frontmatter/review-report-round-1.md`
2. Commands that changed state: none (review only)
3. Commits: none (review only)

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk.
  - The lenses were given the path of the saved full diff to read instead of the diff's text in their briefs; each reports reading it whole or every changed line of it.
  - The lenses were launched in the foreground but the harness ran them in the background; the report was assembled after all three had reported.
  - Line references that the lenses gave as positions in the saved diff were changed to the files' own line numbers.

Not completed:
  - No test was run: a review runs none.
  - There is no code-reviewer journal in the project's notebook, so there was none to resume from.
  - The files marked `not read` in the Around table were seen only through search results.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
