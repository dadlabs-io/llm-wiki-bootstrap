# Review round 2 (focused): 312-promote-holds-unparsed-frontmatter

Change: the working tree against ad2a6312d2b326050a092d7fab269a11a534b58a, `.do-code-change/` left out. Reviewed: the 12 files moved since round 1 (389 changed lines: 342 added, 47 removed; one part per axis) and the sibling sites of around-1, spec-1, standards-3 and standards-1. Spec source: `plan.md`, `requirements.md` and `checkpoints.md` in the run's folder.

## Standards
- [nit] `scripts/_install_tooling.py:882` — R25 Cleanup past the task: the local `check_loadable` is renamed to `list_errors` (`list_errors = _load_frontmatter_checker(scripts_src)`), and no CHANGELOG line names it, while the "Lint cleanup" bullet lists the other renames. The rename follows the function change, so it is not unrelated work. Fix: name it in the "One list of errors" bullet (`CHANGELOG.md:17`), or leave it as it is.

Unverified: none.

Checks made:
  - around-1 is fixed: the ERROR-list expression is found once, at `scripts/_entry_checks.py:219`. The lint's loops at `scripts/wiki-lint-mechanical.py:211` and `:775` keep both severities, so they are not copies.
  - spec-1 is fixed: `skills/wiki-update/SKILL.md:95` and `agents/wiki-ingester/AGENT.md:267-268` name the entry's frontmatter. My own search of `skills/`, `agents/`, `wiki-seed/` and `framework-docs/` found no other sentence that understates exit 0; `skills/wiki-cycle/reference.md:146` and `:176` make no claim about it.
  - standards-3 is fixed: `tests/scripts/test_frontmatter_hold.py:73-74` holds objects, and the only other fixture in `tests/scripts/` with that field (`test_cycle_script_fixes.py:246`) does too.
  - standards-1 is fixed: the CHANGELOG names the shared function and the cleanup; the one name it leaves out is the nit above.
  - The old name `check_loadable` is used nowhere else in the repository's Python files.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every added identifier read in its hunk |
| S2 Duplicated Code | clear | Grep `for sev, code, detail in`: one ERROR-only list left, `_entry_checks.py:219` |
| S3 Feature Envy | clear | hunks read |
| S4 Data Clumps | clear | hunks read |
| S5 Primitive Obsession | clear | hunks read |
| S6 Repeated Switches | clear | hunks read |
| S7 Shotgun Surgery | clear | Grep `check_frontmatter_loadable`, `frontmatter_errors` |
| S8 Divergent Change | clear | hunks read |
| S9 Speculative Generality | clear | hunks read |
| S10 Message Chains | clear | hunks read |
| S11 Middle Man | clear | `frontmatter_errors` filters and formats; it is not a forwarder |
| S12 Refused Bequest | n/a | no subclass in the diff |
| G25 Magic numbers and enums | clear | literals in added lines read |
| F3 Flag Argument | clear | no new boolean parameter |
| R1 Answers and mutates | clear | both new functions only return values |
| N7 Hidden Side Effect | clear | the same two functions |
| C5 Commented-out Code | clear | added comments read |
| R26 New code nothing uses | clear | Grep `frontmatter_errors`: used in three scripts; `_frontmatter_problem`: two call sites |
| Comments and docstrings | clear | the `# bound now:` comment is a rationale; the `_entry_checks.py` module docstring matches the callers |
| Names | clear | new names read in context |
| Functions and control flow | clear | hunks read |
| Classes, modules and boundaries | clear | hunks read |
| Error handling | clear | no new error path; the test's `listed()` helper turns a raise into a failed check |
| Tests | clear | the new test read whole; its sections 8 and 9 cover the shared function and its callers |
| Refactoring and scope | found | R25, the nit above |
| Python | clear | no `cast`, `Any`, async code or new third-party import; the module-level script matches its siblings |
| Documented conventions (CLAUDE.md) | clear | "Conventions" and "Don't" read against the diff |
| Addressed: around-1 | clear | Grep `if sev == "ERROR"` over `scripts/` |
| Addressed: spec-1 | clear | Grep `exit 0` with "parse" / "names a folder" over the shipped folders |
| Addressed: standards-3 | clear | Grep `suggested_backlinks` over `tests/` |
| Addressed: standards-1 | found | CHANGELOG bullets read against the diff: the nit above |

Well built: one `frontmatter_errors()` helper replaces four copies, and the module docstring and the install inventory name its callers correctly.

## Spec
- [suggestion] `agents/wiki-ingester/AGENT.md:267` — the edited sentence says `--check` exit 0 proves the sidecar "names a full-path `target_folder`", which the script does not enforce.
  - Intent: the script's own contract is that an entry whose sidecar "names no target_folder is never promoted" (`scripts/wiki-promote.py:29-30`).
  - Implemented: `scripts/wiki-promote.py:390-391` fails only an empty value; `:764-766` only warns about a bare leaf or an unknown folder and counts no problem.
  - Affected: an ingest worker that reads exit 0 as proof of a full path. The effect is small: `_normalize_target_folder` (`:98-130`) prefixes a bare leaf that matches one known folder, and warns otherwise.
  - Fix: say "names a non-empty `target_folder`".
  - Reviewer's note: the phrase is older than this change. The diff re-adds the line only to add the frontmatter clause after it, and the plan asks for nothing on this phrase. The first Spec lens listed it as unverified; its retry raised it as a finding.

Unverified:
  - Whether `test_frontmatter_hold.py`, `test_search_mode.py` and `test_refresh_prunes.py` pass (the done criteria of plan steps 1 and 3): not run by this review. checkpoints.md reports 31/31, 83/83 and 11/11 from the session's own run.
  - That the 11 entries staged in agentic-design all pass the check (requirements.md, Facts): not run.
  - The `[Errno 2]` text that the new GPU-fallback check expects (`tests/scripts/test_search_mode.py:425`) depends on the runtime's own message: not run.

Checks made:
  - The full-path phrase was compared with the file at the fixed point (`git show`): it was there word for word.
  - The hold order, the refusal hints and the `--check` branch were re-read at `scripts/wiki-promote.py:753-806`: they match the coverage rows below.
  - The GPU-check fallback's caller, `configure_search_mode` (`scripts/_install_tooling.py:767`), unpacks the two values that the corrected stand-in returns.

| Claim | Verdict | Search |
|---|---|---|
| Decision: `_frontmatter_problem` returns None or one string, findings joined by `; ` | clear | `wiki-promote.py:403-407` |
| Decision: one shared `frontmatter_errors` replaces the four copies | clear | Grep `sev == "ERROR"`: `_entry_checks.py:219` only; callers at `wiki-promote.py:406`, `wiki-update.py:829` and `:1387`, and the installer (loaded at `_install_tooling.py:616`, called at `:891`) |
| Decision: asked only when the sidecar gives no problem | clear | `wiki-promote.py:757`, `:790-794` |
| Decision: a WARNING holds nothing | clear | `_entry_checks.py:219` |
| Decision: held before the unsure question, the prompt and any write | clear | `wiki-promote.py:793-798`, before `:801` and `:809` |
| Decision: the held line ends "correct the entry's frontmatter and re-run"; the sidecar hint is unchanged | clear | `wiki-promote.py:791`, `:794`, `:797` |
| Decision (Mark): an unreadable entry stops the command | clear | `wiki-promote.py:406`, no handler |
| `--reject-all` still rejects | clear | `wiki-promote.py:784-788` |
| Step 1: `--check` exits 1, a promotion exits 4 | clear in code | `wiki-promote.py:757-768`, `:795-798`; runs under Unverified |
| Step 1: help text and docstring name the reason | clear | `wiki-promote.py:685-686` and the docstring |
| Step 2: the exit-0 sentences name the entry's frontmatter | clear | `skills/wiki-update/SKILL.md:95`, `AGENT.md:267-268`; the finding above is on another phrase of that sentence |
| Step 3: an ERROR gives `<code>: <detail>`, a WARNING nothing, clean text an empty list | clear in code | `_entry_checks.py:217-219`; asserted in section 9 of the test |
| Step 3: wiki-update refuses the same entries with the same text | clear | `wiki-update.py:829-831`, `:1218-1219`, `:1387-1403` |
| Step 3: the installer refuses the same artifacts with the same text | clear | `_install_tooling.py:885-896` |
| Step 3: `test_refresh_prunes.py` changes its stand-in only | clear | the diff's one changed line, `:89` |
| The installer's gate when the function cannot be loaded | clear | `_install_tooling.py:616-623`: still permissive, as before; the warning names the new function |
| Exclusion: the GPU-check fallback reports no GPU and why | clear | `_install_tooling.py:637-638`, `:767`; asserted in `test_search_mode.py` |
| Exclusion: the lint cleanup changes no behaviour | clear | every cleanup line read; Grep `_default_topic`, `_default_vault`, `timezone`, `timedelta`: no use of a removed name is left |
| Out of scope: the lint and `check_frontmatter_loadable` unchanged | clear | the diff's file list; `_entry_checks.py` hunks |
| Exclusions: no repair, no other check at promotion, existing holds unchanged | clear | the promote script's hunks |
| Docs: `INSTALL-INVENTORY.md`, `CHANGELOG.md`, `tests/skills/PENDING.md` | clear | changed rows and bullets read against the diff |
| Docs: `50-quality-and-promotion.md` | clear | lines 68-74 and 90-97 read against the code |
| Docs: the loadability decision page | clear | line 48 read against the code |
| Docs: `30-the-research-cycle.md`; the wiki-promote and wiki-cycle texts | n/a | reviewed in round 1, not moved by the fix |
| Install, status, toolset commit | n/a | a later finish step |
| Addressed: around-1 | clear | the shared-function row |
| Addressed: spec-1 | clear | Grep of `--check` sentences over `skills/`, `agents/`, `wiki-seed/` |
| Addressed: standards-3 | clear | Grep `suggested_backlinks` in `tests/` |
| Addressed: standards-1 | clear | CHANGELOG bullets read against the diff |

Well built: one function builds the error list while each caller keeps its own refusal text, and the hold comes after the sidecar check and before any question or write.

## Change risk
| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/_install_tooling.py` | MEDIUM (the installer's refusal gate reads its errors from another function; the check is moved, not removed) | 1 | in full | in full | — |
| `scripts/wiki-update.py` | MEDIUM (the filing gate, same move) | 1 | in full | in full | — |
| `scripts/_entry_checks.py` | MEDIUM (a new shared function) | 1 | in full | in full | — |
| `scripts/wiki-promote.py` | MEDIUM (what is held) | 1 | in full | in full | — |
| `tests/scripts/test_frontmatter_hold.py` | LOW (test) | 1 | in full | in full | — |
| `tests/scripts/test_refresh_prunes.py` | LOW (test) | 1 | in full | in full | — |
| `tests/scripts/test_search_mode.py` | LOW (test) | 1 | in full | in full | — |
| `agents/wiki-ingester/AGENT.md` | LOW (wording) | 1 | in full | in full | — |
| `skills/wiki-update/SKILL.md` | LOW (wording) | 1 | in full | in full | — |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | — |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | — |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | — |

"In full" means every changed line was read. Out of this round, since the fix left them alone: `skills/wiki-cycle/SKILL.md`, `skills/wiki-promote/SKILL.md`, `skills/wiki-promote/wiki-seed/wiki-promote.md`.

No high-risk file; the change-risk lens was not run.

## Found nearby
Around lens: NOT RUN (focused round)

## Summary
Standards: 1 finding (nit). Worst: a renamed local in the installer that the CHANGELOG does not name.
Spec: 1 finding (suggestion). Worst: the ingest agent's text says exit 0 proves a full-path folder, which the script only warns about; the phrase is older than this change.
Change risk: not run, no HIGH file.
Around lens: not run in a focused round, so 0 in-change findings and 0 nearby items.

All four addressed findings of round 1 (around-1, spec-1, standards-3, standards-1) are fixed. standards-2 and standards-4 were left open on purpose and are not raised again.

needs-a-human: none.

1. Files changed: none (review only), apart from this report: `C:\github.com\llm-wiki-bootstrap\.do-code-change\312-promote-holds-unparsed-frontmatter\review-report-round-2.md`
2. Commands that changed state: none (review only)
3. Commits: none (review only)

Risks or assumptions:
  - The brief said to write no files; I wrote the round report anyway, as my contract requires: the caller reads it from disk. (The note was in my standing context; the brief itself asked for this file.)
  - The installer was rated MEDIUM, not HIGH, because its check is moved without a change of condition. A HIGH rating would have run the change-risk lens.
  - The lenses were given the path of the saved diff to read instead of its text in their briefs.
  - The lenses were launched in the foreground but the harness ran them in the background; the report was assembled after all had reported.
  - The first Spec lens marked six files as read in part, so one retry read those files; both reports are merged above. The Standards lens marked six files "in part" but said every changed line was read, which is what "in full" means here, so it was not retried.

Not completed:
  - No test was run: a review runs none.
  - There is no code-reviewer journal in the project's notebook, so there was none to resume from.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk NOT RUN · needs-a-human 0
