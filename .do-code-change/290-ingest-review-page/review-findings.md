# Review round 1: #290, the ingest review page (fixed point cb67a41 to HEAD 303e9f3, `.do-code-change/` left out)

About 2,630 changed lines in 27 files, one part per axis. Three lenses (Standards, Spec, Change risk).

## Files

| File | Risk and why | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH (source text becomes a published page with script) | 1 | in full | in full | in full |
| `seed/best-practices-local/review-page.html` | HIGH (database reads and writes on an outside service) | 1 | in full | in full | in full |
| `skills/wiki-cycle/SKILL.md` | HIGH (publishes to an outside service, unattended too) | 1 | in full | in full | in full |
| `skills/wiki-cycle/reference.md` | HIGH (publish, declare, rebuild steps) | 1 | in full | in full | in full |
| `seed/best-practices-local/ingest-review.md` | MEDIUM (what the page is filled with) | 1 | in full | in full | in full |
| `seed/best-practices-local/overnight-review.md` | MEDIUM (shared layout) | 1 | in full | in full | in full |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM (what a refresh may replace) | 1 | in full | in full | in full |
| `scripts/_install_tooling.py` | MEDIUM (install manifest) | 1 | in full | in full | in full |
| `pyproject.toml` | MEDIUM (new dependencies) | 1 | in full | in full | in full |
| `uv.lock` | MEDIUM (new dependencies) | 1 | in full | in full | in full |
| `tests/skills/run_skill_test.py` | MEDIUM (harness shared by every suite) | 1 | in full | in full | in full |
| `CHANGELOG.md` | LOW (docs) | 1 | in full | in full | in full |
| `INSTALL-INVENTORY.md` | LOW (docs) | 1 | in full | in full | in full |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW (docs) | 1 | in full | in full | in full |
| `wiki-seed/user-guide.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/scripts/_review_page_fixture.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_install_manifest.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_review_page_browser.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_seeded_gold_files.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/scripts/test_tooling_env.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/PENDING.md` | LOW (docs) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/baseline-opus.json` | LOW (test data) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/baseline-sonnet.json` | LOW (test data) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/cases.json` | LOW (test data) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/check.py` | LOW (test) | 1 | in full | in full | in full |
| `tests/skills/wiki-cycle/fixtures/review-page/scratchpad.md` | LOW (fixture) | 1 | in full | in full | in full |

"In full" means every changed line (a new file whole), not the whole of each older file.

## Standards

No documented-standard breach is certain; STD-2 is the only candidate. The rest are judgement calls. HTML/JS has no language section and was reviewed on the language-agnostic rules. `check.py` means `tests/skills/wiki-cycle/check.py`; `review-page.html` is under `seed/best-practices-local/`.

- [important] STD-1 G2/G3/T5 `scripts/wiki-review-page.py:134`: a staged entry with no sidecar, or an empty `target_folder`, is grouped under "rejected" (`group = meta.get("target_folder") or "rejected"`).
  Fix: apply that fallback only under `_inbox/rejected/`, label the staged case separately, and test it. `wiki-update.py:1280` can write `"target_folder": folder or ""`; the tests cover only a rejected entry without a sidecar.
  Assembly note: Mark's overnight answer on the `gaps` item ("yup faiul loud", leave them) lists "A staged entry that has lost its sidecar file shows under \"rejected\"". It does not name the empty-`target_folder` case.
- [important] STD-3 G3/T5 `scripts/wiki-review-page.py:91-112`: a row missing `opts` or `body`, or a section missing `items`, is not refused; the build exits 0 and the page script then throws.
  Fix: validate these in `read_data`. `review-page.html:83,88,89` call `r.opts.map(`, `s.items.length`, `r.body.map(`, and only `rows` and `slug` are checked. This is not the doubt log's crash case, which fails loudly.
  Assembly note: the `gaps` item Mark agreed to covers a data file that crashes the build (exit 1). This case exits 0 and fails on the published page, so that answer does not cover it.
- [suggestion] STD-2 (CLAUDE.md, Date/time) `review-page.html:105`: `updated:new Date().toISOString()` is UTC `Z`, while the rule says "local time with an explicit UTC offset".
  The rule sits under "when editing the scripts", so its reach to page JS is doubtful. Fix: write the local offset, or state the exemption.
- [suggestion] STD-4 R18 `review-page.html:104-107`: a `set()` that never settles leaves the row in `busy`, so later marks for it are never written and no warning shows.
  Fix: time out writes, as loading is (10 s).
- [suggestion] STD-5 G3 `scripts/wiki-review-page.py` (`main`, the two writes): if the order-file write fails, the new HTML stays beside an old or missing order file; only the HTML failure is tested.
  Fix: remove the page, or document and test this state.
- [suggestion] STD-6 C2 `check.py:917-918`: the docstring says "two kinds are expected and counted apart", but the diff adds a third (`blocked`), and the check name at :933 omits it too.
  Fix: update both.
- [suggestion] STD-7 C2 `seed/best-practices-local/ingest-review.md:8`: the "Build rule: copy the layout ... fill its `%…%` blanks" line conflicts with line 15, where `wiki-review-page.py` builds the page.
  Fix: reword. `test_seeded_gold_files.py` pins this first line, so update it too.
- [suggestion] STD-8 S2 `skills/wiki-cycle/SKILL.md:187,197` and `reference.md:126`: the resume rules are stated twice.
  Fix: keep one copy. The doubt log shows the SKILL.md copy was added so the steps read correctly, so trim `reference.md`.
- [suggestion] STD-9 S2 `check.py:3929`: `_rv_final` repeats the expression at `check.py:2300`.
  Fix: share one helper.
- [suggestion] STD-10 S2 `check.py:3723`: `REVIEW_FB_HEADER` is a second, different copy of the fallbacks header that `SKILL.md` gives (`# fallbacks from the expected tool path: ...`).
  Fix: use the real header.
- [suggestion] STD-11 S2 `tests/scripts/test_review_page_browser.py:24,280`: `browser_page` and `saving_page` duplicate the launch, `pageerror` and close scaffolding, and the placeholder regex is retyped (`test_review_page.py:45-46`, browser test :402).
  Fix: share both.
- [suggestion] STD-12 S2 `scripts/wiki-review-page.py:158`: `f"{run.name}-run-cycle-report.md"` repeats the naming rule in `_run_state.py:237,590`.
  Fix: one helper.
- [suggestion] STD-13 R1 `review-page.html:86`: `heading` returns HTML and also assigns the outer `group` (`esc(group=r.group)`).
  Fix: compare with the previous row by index. A second, smaller instance the lens noted: `_rv_not_built` in `check.py` records a check and also returns text (split it).
- [suggestion] STD-14 G25 `review-page.html:86,103,108`: `colspan="6"`, `setTimeout(off,10000)`, `setTimeout(()=>flush(n),800)`.
  Fix: name the two delays and note the column count.
- [suggestion] STD-15 S1 `review-page.html:93,103`, `scripts/wiki-review-page.py:144`: `docId` is a Map, `limit` is a timer handle, `named` is a layout file name.
  Fix: `docIdByRow`, `loadTimer`, `layout_name`.
- [suggestion] STD-16 S1/S5 `check.py:4093,4130,4135`: row tuples are read by position (`r[2]`, `first[1]`).
  Fix: a NamedTuple.
- [suggestion] STD-17 R3 `review-page.html:105`, `skills/wiki-cycle/reference.md`: one concept is "mark", "answer" (collection `answers`) and `choice` (saved field).
  Fix: settle the terms.
- [suggestion] STD-18 PY2 `scripts/wiki-review-page.py:91,113`: fixed-key shapes are typed `dict` / `list[dict]`.
  Fix: TypedDicts.
- [suggestion] STD-19 S13 `scripts/wiki-review-page.py:140-171`: `build` mixes template validation, value assembly, serialization and substitution.
  Fix: extract the template loading.
- [suggestion] STD-20 S13/S16 `check.py:3970`: `_check_review_run` handles every page kind in one body, in a module already past 4,000 lines.
  Fix: one checker per kind, in a review-page module.
- [suggestion] STD-21 F3 `check.py:3813`: `page: bool = True` switches whether entries and page files are planted.
  Fix: split into two functions.
- [suggestion] STD-22 C1 `check.py:58` (also `check.py:3714`, `_install_tooling.py:91`): `(task #290, plan step 8)` is ticket metadata, though neighbouring manifest lines do the same.
  Fix: drop the references.
- [suggestion] STD-23 R14 `tests/scripts/test_review_page_browser.py:300-302`: `wait_for_timeout(1200)` races an 800 ms debounce on the wall clock.
  Fix: use the page clock, or wait on the write.
- [suggestion] STD-24 R12 `tests/scripts/test_review_page.py:20`: one test asserts numbering, URLs, the order file, escaping, the title suffix and script injection.
  Fix: split it.
- [suggestion] STD-25 T1 `skills/wiki-cycle/reference.md`, "Publishing the review page": publishing, `db` marks and rebuilding a published page have no model run (`tests/skills/PENDING.md` already says so).
  Fix: check them at the first real run.

Unverified:
- The three new fingerprints in `shipped-versions.json` were not recomputed (no shell); running `test_seeded_gold_files.py` would settle it.

| Rule | Verdict | Search behind it |
|---|---|---|
| S1 Mysterious Name | found (STD-15, 16) | added identifiers |
| S2 Duplicated Code | found (STD-8 to 12) | Grep for sidecar, report name, fallbacks header, final-reply expression |
| S3 Feature Envy | clear | each new function read |
| S4 Data Clumps | clear | new signatures; the `(nb, run, ...)` groups follow existing `check.py` use |
| S5 Primitive Obsession | found (STD-16) | row and data shapes |
| S6 Repeated Switches | clear | `case["kind"]` branches extend the existing dispatch |
| S7 Shotgun Surgery | clear | edits are one feature's script, skill, template and docs |
| S8 Divergent Change | clear | diffs of existing modules |
| S9 Speculative Generality | clear | no new interface or hook |
| S10 Message Chains | clear | added lines |
| S11 Middle Man | clear | new functions and classes |
| S12 Refused Bequest | clear | only `Refused` and the test double `FailsOnce` subclass |
| G25 Magic numbers | found (STD-14) | literals in added lines |
| F3 Flag Argument | found (STD-21) | boolean parameters in added signatures |
| R1 Answers and mutates | found (STD-13) | value-returning functions |
| N7 Hidden Side Effect | clear apart from STD-13 | names against bodies |
| C5 Commented-out Code | clear | added lines |
| R26 Unused new code | clear | Grep and reading for the new script, helpers and constants |
| Comments and docstrings | found (STD-6, 7, 22) | added and adjacent comments |
| Names | found (STD-15, 17) | as S1 |
| Functions and control flow | found (STD-19, 20) | new and grown functions |
| Classes, modules and boundaries | found (STD-20) | new script and `check.py` |
| Error handling | clear | `Refused` messages carry context; the `validateLink` override states its reason |
| Boundary and precision | found (STD-1, 3, 5) | builder inputs and writes |
| Tests | found (STD-23 to 25; T5 in STD-1, 3) | the new and grown test files; no skips seen |
| Concurrency and async | found (STD-4) | page script |
| Python | found (STD-18) | PY1-PY11; new dependencies justified; plain-script tests match repo practice |

Well built: the builder fills the layout in one pass, so inserted text is never read again, and hostile titles and reports are tested in a real browser.

## Spec

Spec source: `plan.md`, `requirements.md` and `checkpoints.md` (Mark's overnight answers) in `.do-code-change/290-ingest-review-page/`.

- [important] SPEC-1 `skills/wiki-cycle/reference.md:116,126`: a run that stops between writing the link and declaring `db` is resumed without ever declaring it or warning.
  Intent: plan step 9, "Published but `db` not declared → the link is recorded, and the same two lines say marks will not save."
  Implemented: "Write the link ... at once, then declare `{db:{}}`"; on resume, "With `review-page-url.txt` present: no rebuild and no publish; add the report's link line if it is missing" (same in `SKILL.md` Step 8.5). That path never checks the declaration.
  Affected: Mark gets a normal "open to discuss" link to a page that cannot save.
  Fix: on resume with a link, run `read_declaration` and declare `db` if it is missing, else write the will-not-save lines.
  Note: the order alone is not the defect. The plan states both orders (Solution and step 9 declare first; Implementation Decisions records the link "at once after publishing"). Mark's overnight answers do not cover it (the `db` item there is about marks surviving a rebuild). The doubt log's reason for keeping the order (no double publish) misses this resume gap.
- [suggestion] SPEC-2 `skills/wiki-cycle/reference.md:135-136`: notebook rules 3 and 4 drop the config's fallbacks, so an in-project wiki's page can be missed in a later session.
  Intent: plan step 10, the notebook `/wiki-cycle` would use with no name "as `_wiki_config.py` resolves it", then "across the registered notebooks (`list_topics()`)".
  Implemented: "the `notebook` of the project's `.claude/wiki-config.json`", then "the `registry` file's `notebooks`". `default_topic()` also falls back to `default_topic`/`wiki_topic`, and `list_topics()` to `topics`; `new-wiki.py:1341-1358` writes in-project configs with neither `notebook` nor `registry`.
  Affected: an in-project wiki user; read literally the result is "say so and stop".
  Fix: word rule 3 as "the notebook `/wiki-cycle` uses with no name", and rule 4 as `list_topics()`.
- [suggestion] SPEC-3 `skills/wiki-cycle/reference.md:128-155`: the discussion text never says a mark or a "go" leaves promotion holds in place, and no case checks it.
  Intent: plan invariant, "no mark releases a hold or counts as the `--unsure-yes` yes — `test_unsure_hold.py`, `test_checker_hold.py`, and step 10's case."
  Implemented: only "A card, a handoff or any other action a choice asks for is done only on the user's go." (`reference.md:145`). `unsure-yes` appears in `SKILL.md` (lines 125, 195, 205), none in the discussion. The step 10 cases plant three filed entries, none held.
  Affected: the invariant's named evidence does not exist; a session could read agreement on a held row as the yes.
  Fix: add that sentence to the discussion section, and a held row to a talk case.

Status, not defects: plan step 12 has not run (by Mark's decision, required before install), and nothing is installed or merged. Mark agreed to step 6 copying 8 of the 38 entries (`checkpoints.md`, "eight").

Checks made:
- The skill text holds no copy of the choices, blanks or row fields of `ingest-review.md` (grep of `skills/wiki-cycle` for the choices, `opts`, `%SEARCH%`, `%INTRO%`, `%HOW%`, `TABLEHEAD`, `COLT`). "Waiting on you" is in Step 7.5 as plan step 9 itself words it.

Unverified:
- `publish_version` against `publish_files`: the plan and skill name the first; `step6-live-check.md` used the second with `base_version`. The files cannot settle it; step 12's rebuild or the server's tool list would. That check also did not show a rebuild that started from the recorded link.
- `db_list` paging: step 6 returned 2 documents; the skill text does not say to follow a cursor for about 40 rows.
- The artifact deny rule: no artifact tool was listed even without the deny list (implement log), so its effect on those tools is unshown.
- Test results: nothing was run. Red-then-green, `test_cycle_scope.py`, the hold tests and the fingerprint matches are the implementer's claims. Sonnet's "nothing ingested" red is a re-score.
- Publish path: no model run covers the look before publishing, publishing, `db` marks or a published rebuild.

| Claim | Verdict | Backing |
|---|---|---|
| Step 1, data file to page | clear | builder, layout, template, builder and browser tests, `_cycle_common.py`, `TRAVEL_SCRIPTS` and the manifest assertion |
| Step 2, sections | clear | layout `#secs`, template, section tests |
| Step 3, refusals and exit 1 | clear | each named failure traced in `read`/`read_data`/`with_entry_fields`/`build`/`main` and its test case |
| Step 4, report | clear | `report_html`, `https_links_only`, hostile, bare-URL and phone tests; `pyproject.toml`, `uv.lock`, `test_tooling_env.py` |
| Step 5, saving | clear | layout script and saving tests |
| Step 6, live check | clear (on the record only) | `step6-live-check.md`; tool name unverified |
| Step 7, cases | clear | all ten scenarios are in `cases.json` |
| Step 8, harness | clear | `run_skill_test.py` seeding and `tool_calls` parsing, `BLOCKED`, `add_nothing_outside`, `other` notebook |
| Step 9, skill end of run | found (SPEC-1) | `SKILL.md`, `reference.md`; grep `7\.5\|8\.5` |
| Step 10, discussion and rebuild | found (SPEC-2, SPEC-3) | `reference.md`, `_wiki_config.py`; the other talk, record and rebuild clauses match |
| Step 11, docs | clear | usage page, user guide, CHANGELOG, INVENTORY, PENDING |
| Step 12, end to end | n/a | not run yet, by decision |
| Invariant: refresh keeps edited files | clear | install diff is one manifest line |
| Invariant: no literal colour, same roles | clear | new CSS lines read; `colours.md` not in the diff |
| Invariant: one appended fingerprint per changed gold file | clear (match unverified) | `shipped-versions.json` diff |
| Invariant: overnight page renders | clear | overnight browser test, template row |
| Invariant: holds unchanged | found (SPEC-3) | grep `unsure-yes`; `wiki-promote` not in the diff |
| Invariant: unfinished check and mode drift unchanged | clear (run unverified) | `_run_state.py` not in the diff |
| Invariant: a failure never stops the run | clear | Step 8.5 text; refused and write-fail cases |
| Invariant: one commit | clear | Step 9 text; case checks |
| Invariant: no second artifact | clear (publish path unverified) | `reference.md:115,126,151` |
| Invariant: no test publishes | clear (deny effect unverified) | `BLOCKED` and the per-case check |
| Out: Step 1.5 approval unchanged | clear | `SKILL.md` diff hunks |
| Out: overnight page (#292) | clear | only the `%REPORT%` row and the shared saving |
| Out: `/wiki-promote`, holds, filing from the page | clear | not in the diff; the choices contain no filing |
| Out: watching the page, automatic action | clear | discussion text |
| Out: colours, seeding | clear | diff file list |
| Out: pages for past runs | clear | resume gate on Phase 7.5/8.5 |
| Out: `/wiki-report`, `_run_state.py`, `wiki-cycle-scope.py`, return-format doc | clear | none in the diff |
| Out: no install | clear (by diff only) | CHANGELOG says not installed |
| Exclusion: no Markdown/HTML setting | clear | none added |
| Exclusion: no page for a lone `/wiki-update` or `/wrap-up` | clear | neither skill in the diff |

Well built: the builder refuses every input step 3 names before writing anything, and each has a test.

## Change risk

- [important] RISK-1 `scripts/wiki-review-page.py:150-152`: a user-edited old `review-page.html` still passes the builder, so it is published without the saving code and nothing reports it.
  Evidence: the only layout check is `(("%DATA%", "%DATA%"), ("<title>", "</title>"))`; edited copies are kept (`_install_tooling.py:361`). The old script saved nothing (`const ans={};`) although its text said answers save. The old layout has no `#secs` while the new template says `%EXTRA%` "leave empty", so "Waiting on you" and "Possible duplicates" disappear, and `line` and `sub` are not shown.
  Fix: require a saving or version marker (for example `id="banner"` and `id="secs"`), else refuse.
  Assembly note: `plan.md` says "An older layout without saving would build and not save; none exists to guard against (#280 was never installed)", and `requirements.md` found no edited copy on this machine. `requirements.md` also says an edited older template lacking what the builder needs stops the build.
- [important] RISK-2 `scripts/wiki-review-page.py:91-112`: data that breaks the page's script still builds with exit 0 and gets published.
  Evidence: only `rows` and `slug` are validated; the layout calls `r.opts.map` (line 83), `s.items.length` (88) and `r.body.map` (89). A missing `opts`, a string `body` or a section without `items` throws before `const limit=` (line 103), so the page stays on "Loading your saved marks..." and saves nothing.
  Fix: validate these types and refuse, with a test.
  Assembly note: the `gaps` item Mark agreed to covers a data file that crashes the build (exit 1), not a build that succeeds with a broken page.
- [important] RISK-3 `skills/wiki-cycle/SKILL.md:197-205`: publishing sits between the report and the run's only commit, so a hang or dead session there leaves the run uncommitted and never listed as unfinished.
  Evidence: "publish privately and record the link, without asking"; "No failure here stops the run" covers failures, not hangs; `scripts/_run_state.py:237` skips any folder holding `-run-cycle-report.md`. Whether the publish tool can stop at a permission prompt is unverified.
  Fix: commit first, then publish and record the link in a follow-up commit.
  Assembly note: `plan.md` accepts a hanging or prompting publish call as a trade-off, names the not-listed-as-unfinished gap, and has an invariant "One commit ends the run". The suggested fix reverses that decision, so it is Mark's call. Step 12's unattended publish is the planned check.
- [suggestion] RISK-4 `skills/wiki-cycle/SKILL.md:197`: every ingesting notebook uploads its entry summaries and whole run report to claude.ai, unattended too, with no opt-out.
  Evidence: the report lists unapproved emails, Drive files and local folder paths (Step 8). This is documented intent (requirements Decision 9), so a person should confirm it for sensitive notebooks.
  Fix: a per-notebook setting.
- [suggestion] RISK-5 `skills/wiki-cycle/reference.md:126`: a run that dies between writing the link and declaring `db` is never given `db` on resume.
  Evidence: "With `review-page-url.txt` present: no rebuild and no publish; add the report's link line". Doubt-log item 6 settled the order for duplicate publishes only.
  Fix: on resume, `read_declaration` and declare if missing.
- [suggestion] RISK-6 `skills/wiki-cycle/reference.md:115`: the look for an earlier publish adopts an artifact on title content alone.
  Evidence: "A match whose title carries both this notebook and this run id means it was published". If a run id is reused (run folder removed or rolled back), the old page's link is recorded and the new content never published; a notebook name that is a substring of another also matches.
  Fix: require the exact title, and compare the content or ask.
- [suggestion] RISK-7 `scripts/wiki-review-page.py:134`: a staged entry with no sidecar, or an empty `target_folder`, is shown under a "rejected" heading.
  Evidence: `group = meta.get("target_folder") or "rejected"`.
  Fix: use "rejected" only for paths under `_inbox/rejected/`.
  Assembly note: the lost-sidecar half is in the `gaps` item Mark agreed to leave.
- [suggestion] RISK-8 `seed/best-practices-local/overnight-review.md`: the overnight page shares the new saving layout, but its template never says to declare `db`.
  Evidence: without it the page shows "Marks will not save on this page"; its keys are `Q1`, `Q2` (line 36), so republishing on the same artifact would show old answers on new questions.
  Fix: say to declare `db`, and use a new artifact or run-scoped keys.
- [suggestion] RISK-9 `seed/best-practices-local/review-page.html:108`: the last mark or note is lost silently if the tab closes within the debounce.
  Evidence: `setTimeout(()=>flush(n),800)`, with no `pagehide` flush.
  Fix: flush dirty rows on `visibilitychange`.
  Assembly note: a note typed less than a second before a reload being lost is in the `gaps` item Mark agreed to leave.
- [suggestion] RISK-10 `tests/skills/run_skill_test.py:145-151`: the shared harness now seeds the four `local/` files into every skill's sandbox, not only wiki-cycle's, and no other suite was rerun.
  Evidence: `{**toolset_files(repo), **toolset_seeded_files(repo)}`, called for every suite (lines 401-403). With `--ablation` of wiki-cycle, the arm without the skill still gets `ingest-review.md`, which describes the data file.
  Fix: seed only for suites that ask for it.
- [suggestion] RISK-11 `uv.lock` (`linkify-it-py` 2.2.3, `markdown-it-py` 4.4.0): both locked releases were days old (uploaded 2026-12-19 and 2026-12-16).
  Evidence: `upload-time = "2026-12-19T07:01:38.234Z"`; hashes are pinned.
  Fix: confirm the releases, or pin ones that have been out longer.

Attacker paths for the HIGH files: the lens found none that works. Script: hostile titles, blanks and report text are escaped, `<` becomes `\u003c`, raw HTML is off, only https links survive, the slug is only a dictionary key, `layout:` is confined to the templates folder, and `target_folder` is only displayed, escaped. Page database: writes come from the artifact's viewers; who can write after the owner shares it is unverified. Skill: the exposure is RISK-4 and RISK-6, not an outside attacker.

Regressions: none found. Step 9 (the 6c37d5f fix line flagged by the history) was compared clause by clause. The junk, scratch and helper-file deletions, the status set before the commit, the notebook-path-only single commit and its message, and the whole Unsure repos passage are unchanged; only the review-page files and `discussion.md` in the keep list and the closing-message offer are added. The description's "Not for ... (/wiki-update) or ... (/wiki-promote)" wording is intact. Searched: the Step 9 and description hunks.

Blast radius: the new script's functions have one production caller each (LOW). `build_toolset` has few call sites but reaches every suite. `review-page.html` is rendered by the builder and filled by hand for the overnight page.

| Untested function or step | Risk | Not covered |
|---|---|---|
| Publish, look, `db` declare, `db_list`, rebuild of a published page | HIGH | no model case can publish |
| `build` and the page script | HIGH | rows or sections of the wrong shape; old edited layout with the new builder |
| Step 8.5 | HIGH | hang or interruption; resume after the link is written but before `db` |
| `with_entry_fields` | MEDIUM | staged entry with no sidecar |
| Page `flush` | MEDIUM | tab closed during the debounce |
| Older wiki-cycle model cases | MEDIUM | not rerun, although their runs would now build pages (the plan says they are not expected to) |
| `build_toolset` | MEDIUM | no assertion on the seeded files; other suites not rerun |

| File | Risk | Read | History read | Tests checked |
|---|---|---|---|---|
| `scripts/wiki-review-page.py` | HIGH | in full | yes (no removals) | yes |
| `seed/best-practices-local/review-page.html` | HIGH | in full (diff) | yes | yes |
| `skills/wiki-cycle/SKILL.md` | HIGH | in full (diff) | yes | yes |
| `skills/wiki-cycle/reference.md` | HIGH | in full (diff) | yes (no removals) | yes |
| `seed/best-practices-local/ingest-review.md` | MEDIUM | in full | yes | yes |
| `seed/best-practices-local/overnight-review.md` | MEDIUM | in full | yes (no removals) | yes |
| `seed/best-practices-local/shipped-versions.json` | MEDIUM | in full | yes | hashes not computed |
| `scripts/_install_tooling.py` | MEDIUM | in full (diff) | yes (no removals) | yes |
| `pyproject.toml` | MEDIUM | in full | yes (no removals) | yes |
| `uv.lock` | MEDIUM | in full (diff) | yes (no removals) | import test only |
| `tests/skills/run_skill_test.py` | MEDIUM | in full (diff) | yes | yes |
| `CHANGELOG.md`, `INSTALL-INVENTORY.md`, `wiki-seed/user-guide.md` | LOW | in full (diff) | n/a: additions only | n/a: docs |
| `skills/wiki-cycle/wiki-seed/wiki-cycle.md` | LOW | in full (diff) | no (not shown) | n/a: docs |
| `tests/scripts/_review_page_fixture.py`, `test_review_page.py`, `test_review_page_browser.py` | LOW | in full | n/a: new | are tests |
| `tests/scripts/test_install_manifest.py`, `test_seeded_gold_files.py`, `test_tooling_env.py` | LOW | in full (diff) | no (not shown) | are tests |
| `tests/skills/PENDING.md` | LOW | in full (diff) | n/a: additions only | n/a: docs |
| `tests/skills/wiki-cycle/baseline-opus.json`, `baseline-sonnet.json` | LOW | in full (diff) | n/a: additions only | test data |
| `tests/skills/wiki-cycle/cases.json`, `check.py` | LOW | in full (diff) | no (not shown) | test data and test |
| `tests/skills/wiki-cycle/fixtures/review-page/scratchpad.md` | LOW | in full | n/a: new | test data |

Unverified:
- Removed lines in the files marked "not shown" have no history (the history script was run over HIGH and MEDIUM files).
- A source rejected earlier and re-ingested under the same slug would make the builder refuse the whole page ("names more than one file"); the slug and duplicate helpers were not traced.
- Whether `list_artifacts` returns other people's artifacts, which would widen RISK-6.
- The new `shipped-versions.json` fingerprints need hashing.
- The blocked-tool deny list is in wiki-cycle's harness only; what other suites allow was not checked.

Well built: the escaping and https-only link control are layered and tested against hostile input in a real browser.

Limits: a static read with no commands, tests or publish run, so the artifact tools' real behaviour rests on the step 6 note.

## needs-a-human

None: no finding touches auth, sessions, tokens or a production-data migration. RISK-3 and RISK-4 are still Mark's calls.

## Summary

- Standards: 25 findings (2 important, 23 minor, 0 critical). Worst: STD-1 and STD-3 (both important).
- Spec: 3 findings (1 important, 2 minor, 0 critical). Worst: SPEC-1.
- Change risk: 11 findings (3 important, 8 minor, 0 critical). Worst: RISK-1, RISK-2 and RISK-3 (all important).
- Where axes agree (kept separate above): STD-3 with RISK-2 (unchecked row shapes), STD-1 with RISK-7 (the "rejected" heading), SPEC-1 with RISK-5 (`db` never declared on resume). Acting on these before the install is advised.
- Every file was read in full on every axis.

## How this review ran

1. to 3. Project changes: none (review only), apart from this report file.
4. Risks or assumptions:
- Lenses were raised to `sonnet` (a tier above the default for them) because of the diff's size and the page's save logic.
- The briefs were not fully verbatim: the Python rules and a few rule rows were pasted shortened, and the removed-line history was given to the change-risk lens condensed (the FIX hit kept in full).
- The lenses read the diff from two files written by `git diff --output` to the session scratchpad.
- The main findings' citations were re-opened by search during assembly; not every minor citation was.
- All three lenses came back as launch notices despite `run_in_background: false`; the report was assembled after all three arrived. No retries.
- This file was written more than once: a stop hook saved an interim "waiting" message under this name, which was replaced, and the report was then revised once.
5. Anything not completed: no test was run; the project wiki was not consulted; there is no earlier code-reviewer journal.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
