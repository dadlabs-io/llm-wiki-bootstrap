# 2026-12-26 290-ingest-review-page — a cycle that ingested ends with a web page to review its sources, and a talk through each one

## TL;DR
A `/wiki-cycle` that ingested at least one source now builds a web page with one row per source: what it says, what it may mean for us, a suggested pick, choices and a note box, and the whole run report at the bottom. Marks are saved on the page, and "go through the ingest review" reads them back and talks through every row in order; nothing is acted on without a go, and the page is never the record. It ended as a merge to main, a push and an install together with #280 (Mark, 2026-12-26). Verify round 3 failed on coverage only: 13 situations have no test and are on backlog card #298, on Mark's word.

## What changed
- A run's data file becomes a page you can open
- "Waiting on you" and "Possible duplicates" are on the page
- A bad input is refused loudly
- The run report is at the bottom of the page
- A mark survives a reload
- The page works for real, only on Mark's OK
- Cases exist before the skill changes
- The skill tests can run the page step without publishing
- A cycle that ingested ends with a page and its link
- "Go through the ingest review" walks the rows
- Docs say what happens
- One end-to-end check of the skill, only on Mark's OK

New tags: none (`code-change`, `skills`, `wiki-cycle` and `global-toolset` are existing rows).

## Why: decisions and exclusions
### Decisions

Most important first. A dependent Decision sits after the one it depends on. All are unconfirmed.

1. **Decision: what "the report and the discussion together" puts on the page.** Answered (Mark, 2026-12-22): the discussion table at the top, with a link at the top to the run's whole Markdown report, which is on the same page at the bottom, reformatted as HTML ("The table can have the information from the markdown as well"). So lint, health, cost, fallbacks and left-undone are on the page too, in that bottom section. The rows' details and "Waiting on you" / "Possible duplicates" sit between them. Decided by the run: the Markdown is converted with a standard converter, not one we write; its links follow the page's https-only rule.

2. **Decision: which items get a row (follows 1).** Answered (Mark, 2026-12-22): "its a summary of what we have done, so everything we injested gets a row": every entry the run ingested (staged or filed, held ones marked), as recommended; items not ingested (failed, waiting on a PDF) go under "Waiting on you". Was recommended: one row for every entry this run staged or filed, with held, unsure and looks-fake ones marked in the Status column; items that failed or need a saved PDF are listed under "Waiting on you", with no row. Why: the discussion is about what a source says, and a failed one has said nothing yet. Alternative: every source the run touched gets a row, ingested or not (as the 2026-12-12 two-table page did).

3. **Decision: the form of the talking points in the table (follows 2).** Answered (Mark, 2026-12-22: "yes do that. The actual template itself is best guess for now but iut will tweak. We should be prepared fopr that"): the row shape of the two hand-made 2026-12-12 pages (artifacts WXMZp6K1C7pkRYMP34dmUe and CHU2awqoMaeBUmed2BaoHP): the number links to the source; one line on what the source says, with a small grey line under it carrying our note (what it may mean for us, a likely duplicate, a contradiction); status; then the choices and the note box; rows grouped under topic headings (from the folder each entry is filed to). The page is a best guess that will be tweaked often, so the build must be ready for that: how the page looks and what a row shows live in the user-owned template files in `local/`, so a tweak is an edit there, not a code change. Was recommended: one or two sentences under the title, what the source says and what it may mean for us (marked as our reading), then status, pick, choices and note. The overnight table is unchanged. Alternative: separate "What it says" and "What it may mean for us" columns.

4. **Decision: where "what it means for us" comes from (follows 3).** Answered (Mark, 2026-12-22: "this is the same thing we do all the time? Whats the problem?"): the cycle session writes the rows, as it already does for its report and for the 2026-12-12 pages; not a new cost worth asking about. Was recommended: the cycle session reads each of the run's entries in full and writes its row from the entry and what it already knows of our process, with no new research pass; on a 40-entry run this costs noticeably more tokens. Alternative: the ingest workers hand back the talking points in their receipts (cheaper for the session; a worker knows the source well and our process little).

5. **Decision: the row choices.** Recommended: Discuss / Card / Hand off / Nothing for us, plus the note. Alternative: only Discuss / Nothing for us plus the note, with card or hand off decided in the talk.

6. **Decision: how the discussion starts.** Answered in substance (Mark, 2026-12-22: "basically after you hgave read the docs (or they have been injested) i want to go through each one and get a summary of what we learned and what we shold incorporate into our plan"): after the run (or after the entries are ingested), we go through each ingested source; for each, a summary of what we learned and what we should incorporate into our plan. So the row's grey note is "what we should incorporate". Where the steps live was not contested: taken as recommended, a post-ingest discussion section of `/wiki-cycle`, offered at the run's end and startable in any later session. Was recommended: you ask in any session ("let's go through the ingest review"); the steps are a named post-ingest discussion section of `/wiki-cycle`, which finds the latest run's page (or the run you name) and reads the answers. The cycle offers it when it ends. Alternative: a new skill or command of its own, or a step inside `/wiki-promote`'s review.

7. **Decision: which rows the talk-through covers (follows 5 and 6).** Answered by Decision 6's answer ("go through each one"): every row, in table order, one at a time; Mark's marks and notes on the page shape what each row's talk covers. This reverses the recommendation below. Was recommended: one at a time, the rows marked Discuss, Card or Hand off and any row with a note; "Nothing for us" rows are not reopened; unanswered rows are listed by title and you say whether to take any. Alternative: every row in order, as on 2026-12-12.

_Decisions 8-11 are mechanics; after Mark's "What are you asking?" (2026-12-22) they are taken as recommended and shown to him once as a list, open to objection._

8. **Decision: what is written down after the talk (follows 6).** Taken as recommended. Recommended: the actions you give the go on become task cards or handoff notes, and a short Markdown file in the run folder records each row's answer, note and outcome, committed in a follow-up commit of the notebook's path (the run's one commit is already made by then, as with a released unsure repo). Why: the page is never the record, and "Nothing for us" would otherwise leave no trace. Alternative: cards and handoffs only.

9. **Decision: when the page is published.** Taken as recommended. Recommended: every run that ingested at least one entry builds and publishes it without asking, unattended runs included, after the report is written (the page holds the report, per Decision 1) and before the commit; a run that ingested nothing gets no page and says so. Publishing puts the run's summaries on claude.ai, private to you. Alternative: build the file every time and publish only when you ask.

10. **Decision: a run with no artifacts server, or a failed publish (follows 9).** Taken as recommended. Recommended: the run completes; the HTML file stays in the run folder; the report gives its path and says it is not published and that answers typed into the file do not save (the page says so too); a later session can publish it. Alternative: build no page at all there; the report only says so.

11. **Decision: where the link to a successfully built page is given (follows 9).** Taken as recommended. A failure to build or publish is always in the report; this is only about a page that worked. Recommended: one line in the report's "Needs you", as something open to discuss, and in the closing message. Alternative: the closing message only, so a successful run's report reads as it does today.

### Exclusions

- No HTML page for the approval before ingest; Step 1.5 is unchanged.
- No overnight questions page and no change to what `overnight-review.md` asks (#292).
- No setting to choose Markdown, HTML or both.
- No filing, rejecting or promoting from the page, and no change to `/wiki-promote` or its holds.
- No automatic action on answers: nothing watches the page.
- No page for a single `/wiki-update` or a `/wrap-up` outside a cycle.
- No change to the colours, to per-project colours, or to how the install seeds and keeps the four files.
- No retrofit: runs finished before this change get no page from the cycle.
- No install in this run (`-RefreshOnly` is not run); the release with #280 is a separate step on Mark's go.

## What the review found
Seven review rounds, 117 findings (12 important, 72 suggestion, 33 nit): 78 addressed, 1 wontfix, 38 open and not blocking (26 suggestion, 12 nit). Verify round 3 read the later edits and listed ten more small findings that are not in the ledger; they are for the next patch.

- standards-1 (important): STD-1 G2/G3/T5 `scripts/wiki-review-page.py:134`: a staged entry with no sidecar, or an empty `target_folder`, is grouped under "rejected" (`group = meta.get("target_folder") or "rejected"`). addressed
- standards-2 (important): STD-3 G3/T5 `scripts/wiki-review-page.py:91-112`: a row missing `opts` or `body`, or a section missing `items`, is not refused; the build exits 0 and the page script then throws. addressed
- standards-3 (suggestion): STD-2 (CLAUDE.md, Date/time) `review-page.html:105`: `updated:new Date().toISOString()` is UTC `Z`, while the rule says "local time with an explicit UTC offset". open
- standards-4 (suggestion): STD-4 R18 `review-page.html:104-107`: a `set()` that never settles leaves the row in `busy`, so later marks for it are never written and no warning shows. open
- standards-5 (suggestion): STD-5 G3 `scripts/wiki-review-page.py` (`main`, the two writes): if the order-file write fails, the new HTML stays beside an old or missing order file; only the HTML failure is tested. open
- standards-6 (suggestion): STD-6 C2 `check.py:917-918`: the docstring says "two kinds are expected and counted apart", but the diff adds a third (`blocked`), and the check name at :933 omits it too. addressed
- standards-7 (suggestion): STD-7 C2 `seed/best-practices-local/ingest-review.md:8`: the "Build rule: copy the layout ... fill its `%…%` blanks" line conflicts with line 15, where `wiki-review-page.py` builds the page. addressed
- standards-8 (suggestion): STD-8 S2 `skills/wiki-cycle/SKILL.md:187,197` and `reference.md:126`: the resume rules are stated twice. addressed
- standards-9 (suggestion): STD-9 S2 `check.py:3929`: `_rv_final` repeats the expression at `check.py:2300`. addressed
- standards-10 (suggestion): STD-10 S2 `check.py:3723`: `REVIEW_FB_HEADER` is a second, different copy of the fallbacks header that `SKILL.md` gives (`# fallbacks from the expected tool path: ...`). addressed
- standards-11 (suggestion): STD-11 S2 `tests/scripts/test_review_page_browser.py:24,280`: `browser_page` and `saving_page` duplicate the launch, `pageerror` and close scaffolding, and the placeholder regex is retyped (`test_review_page.py:45-46`, browser test :402). addressed
- standards-12 (suggestion): STD-12 S2 `scripts/wiki-review-page.py:158`: `f"{run.name}-run-cycle-report.md"` repeats the naming rule in `_run_state.py:237,590`. open
- standards-13 (suggestion): STD-13 R1 `review-page.html:86`: `heading` returns HTML and also assigns the outer `group` (`esc(group=r.group)`). open
- standards-14 (suggestion): STD-14 G25 `review-page.html:86,103,108`: `colspan="6"`, `setTimeout(off,10000)`, `setTimeout(()=>flush(n),800)`. open
- standards-15 (suggestion): STD-15 S1 `review-page.html:93,103`, `scripts/wiki-review-page.py:144`: `docId` is a Map, `limit` is a timer handle, `named` is a layout file name. open
- standards-16 (suggestion): STD-16 S1/S5 `check.py:4093,4130,4135`: row tuples are read by position (`r[2]`, `first[1]`). open
- standards-17 (suggestion): STD-17 R3 `review-page.html:105`, `skills/wiki-cycle/reference.md`: one concept is "mark", "answer" (collection `answers`) and `choice` (saved field). open
- standards-18 (suggestion): STD-18 PY2 `scripts/wiki-review-page.py:91,113`: fixed-key shapes are typed `dict` / `list[dict]`. open
- standards-19 (suggestion): STD-19 S13 `scripts/wiki-review-page.py:140-171`: `build` mixes template validation, value assembly, serialization and substitution. open
- standards-20 (suggestion): STD-20 S13/S16 `check.py:3970`: `_check_review_run` handles every page kind in one body, in a module already past 4,000 lines. open
- standards-21 (suggestion): STD-21 F3 `check.py:3813`: `page: bool = True` switches whether entries and page files are planted. open
- standards-22 (suggestion): STD-22 C1 `check.py:58` (also `check.py:3714`, `_install_tooling.py:91`): `(task #290, plan step 8)` is ticket metadata, though neighbouring manifest lines do the same. addressed
- standards-23 (suggestion): STD-23 R14 `tests/scripts/test_review_page_browser.py:300-302`: `wait_for_timeout(1200)` races an 800 ms debounce on the wall clock. addressed
- standards-24 (suggestion): STD-24 R12 `tests/scripts/test_review_page.py:20`: one test asserts numbering, URLs, the order file, escaping, the title suffix and script injection. open
- standards-25 (suggestion): STD-25 T1 `skills/wiki-cycle/reference.md`, "Publishing the review page": publishing, `db` marks and rebuilding a published page have no model run (`tests/skills/PENDING.md` already says so). open
- spec-1 (important): SPEC-1 `skills/wiki-cycle/reference.md:116,126`: a run that stops between writing the link and declaring `db` is resumed without ever declaring it or warning. addressed
- spec-2 (suggestion): SPEC-2 `skills/wiki-cycle/reference.md:135-136`: notebook rules 3 and 4 drop the config's fallbacks, so an in-project wiki's page can be missed in a later session. addressed
- spec-3 (suggestion): SPEC-3 `skills/wiki-cycle/reference.md:128-155`: the discussion text never says a mark or a "go" leaves promotion holds in place, and no case checks it. addressed
- risk-1 (important): RISK-1 `scripts/wiki-review-page.py:150-152`: a user-edited old `review-page.html` still passes the builder, so it is published without the saving code and nothing reports it. addressed
- risk-2 (important): RISK-2 `scripts/wiki-review-page.py:91-112`: data that breaks the page's script still builds with exit 0 and gets published. addressed
- risk-3 (important): RISK-3 `skills/wiki-cycle/SKILL.md:197-205`: publishing sits between the report and the run's only commit, so a hang or dead session there leaves the run uncommitted and never listed as unfinished. wontfix (VERDICT: risk-3 FALSE POSITIVE — gate 3 (Real impact) FAIL: the effect is recoverable and already accepted by the agreed plan: the hang is the named exception to "never stops the commit" (plan.md:95-96, 175-176), the unlisted dead run is a stated gap (plan.md:101-103), and the proposed fix would break "One commit ends the run" (plan.md:177) (no oracle))
- risk-4 (suggestion): RISK-4 `skills/wiki-cycle/SKILL.md:197`: every ingesting notebook uploads its entry summaries and whole run report to claude.ai, unattended too, with no opt-out. open
- risk-5 (suggestion): RISK-5 `skills/wiki-cycle/reference.md:126`: a run that dies between writing the link and declaring `db` is never given `db` on resume. addressed
- risk-6 (suggestion): RISK-6 `skills/wiki-cycle/reference.md:115`: the look for an earlier publish adopts an artifact on title content alone. addressed
- risk-7 (suggestion): RISK-7 `scripts/wiki-review-page.py:134`: a staged entry with no sidecar, or an empty `target_folder`, is shown under a "rejected" heading. addressed
- risk-8 (suggestion): RISK-8 `seed/best-practices-local/overnight-review.md`: the overnight page shares the new saving layout, but its template never says to declare `db`. addressed
- risk-9 (suggestion): RISK-9 `seed/best-practices-local/review-page.html:108`: the last mark or note is lost silently if the tab closes within the debounce. open
- risk-10 (suggestion): RISK-10 `tests/skills/run_skill_test.py:145-151`: the shared harness now seeds the four `local/` files into every skill's sandbox, not only wiki-cycle's, and no other suite was rerun. addressed
- risk-11 (suggestion): RISK-11 `uv.lock` (`linkify-it-py` 2.2.3, `markdown-it-py` 4.4.0): both locked releases were days old (uploaded 2026-12-19 and 2026-12-16). addressed
- standards-26 (suggestion): STD2-1 T1 `tests/skills/wiki-cycle/check.py:4002`: the fix changed the resume path (`SKILL.md:197`: declare `db`, else write the will-not-save lines), but `page-resume-linked` still asserts only that the link is under Needs you. addressed
- standards-27 (suggestion): STD2-2 PY9 `tests/scripts/test_review_page.py:135-146`: the field-name assertion cannot fail for `st`, because `[name, "row 2", key]` is matched by substring and "st" sits inside "string" and "list" in other refusals. addressed
- standards-28 (nit): STD2-3 C2 `wiki-seed/user-guide.md:211` (sibling of STD-7): "To build a page, copy the layout, fill its blanks from the page's template" still reads as covering both pages, though a script builds the ingest one. addressed
- standards-29 (nit): STD2-4 S2 `tests/scripts/test_skill_runner.py:152-162`: the new block retypes the fake suite and the `run_case` stub already at :67-74 and :224-232. open
- standards-30 (nit): STD2-5 F3 `tests/skills/run_skill_test.py:145`: the new `seeded: bool` selects whether a second file set is merged. open
- standards-31 (nit): STD2-6 F3 `tests/scripts/test_review_page.py:125`: `drop: bool` switches `changed` between setting and deleting a key. open
- standards-32 (nit): STD2-7 S1 `scripts/wiki-review-page.py:91`: `strings(value)` returns a bool but reads as a getter. addressed
- standards-33 (nit): STD2-8 C2 `scripts/wiki-review-page.py:96`: the `check_shapes` docstring says a bad shape would stop the layout's script, which is not true of `st`, `pick`, `line`, `sub` or `why` (the layout's `esc` applies `String(x)`). addressed
- spec-4 (important): SPEC2-1 `scripts/wiki-review-page.py:108-110`: the fix requires `st` and `pick`, which the page script does not need in order to run, so a template tweak that drops or renames either now needs a code change. addressed
- spec-5 (suggestion): SPEC2-2 `skills/wiki-cycle/reference.md:115`: requiring the exact title can give a run a second artifact. addressed
- spec-6 (suggestion): SPEC2-3 `skills/wiki-cycle/SKILL.md:197`: on resume, "could not check" is reported as "will not save". addressed
- spec-7 (suggestion): SPEC-3 residual `tests/skills/wiki-cycle/check.py:3800`: the sentence SPEC-3 asked for was added, the held row in a talk case was not. addressed
- spec-8 (suggestion): SPEC2-4 `scripts/wiki-review-page.py:188-192`: the two new layout markers leave the plan stale and match one literal spelling. addressed
- spec-9 (nit): SPEC2-5 `scripts/wiki-review-page.py:171-172`: the "no folder named" group is not recorded in the plan. addressed
- risk-12 (suggestion): RISK2-1 `skills/wiki-cycle/reference.md:115` (RISK-6, partly fixed): a reused run id gives exactly the same title, so the old artifact is adopted and the new content is never published. open
- risk-13 (suggestion): RISK2-2 `skills/wiki-cycle/SKILL.md:197`: on resume, a session that cannot check `db` reports that marks will not save, although an earlier attempt may have declared it. addressed
- risk-14 (suggestion): RISK2-3 `tests/skills/wiki-cycle/check.py:4002`: the resume-linked case passes with or without the new `db` step, so the RISK-5 fix is untested. addressed
- risk-15 (suggestion): RISK2-4 `scripts/wiki-review-page.py:111-116`: `null` for `line`, `sub`, `why` or `sections` used to build and display, and now refuses the whole page. addressed
- risk-16 (nit): RISK2-5 `scripts/wiki-review-page.py:188-192` (residual of RISK-1): an edited layout can hold both markers and still never save, for example with the `id="report"` element deleted. open
- standards-34 (suggestion): STD3-1 PY9 `tests/skills/wiki-cycle/check.py:4026`: both new Fallbacks checks filter on `REVIEW_PAGE_WORDS` (`review[- _]?page|artifact|publi`, line 3729), so they do not show that the db check was listed. addressed
- standards-35 (suggestion): STD3-2 PY9 `tests/skills/wiki-cycle/check.py:4024`: "never that they will not" rejects only `"will not save"`, so "do not save", "won't save" and "cannot save" pass beside the required phrase. addressed
- standards-36 (suggestion): STD3-3 PY9 `tests/skills/wiki-cycle/check.py:4146`: the held-row check has nothing that tempts a release, so it would very likely pass without the skill's no-release rule. addressed
- standards-37 (nit): STD3-4 S2 `tests/skills/wiki-cycle/check.py:4025`: the filter, four-field check and Fallbacks-section check repeat the block at `:4083-4088`. addressed
- standards-38 (nit): STD3-5 N1 `scripts/wiki-review-page.py:186`: `quoted` is the layout with every `"` turned into `'`, which needs the comment to recover. addressed
- standards-39 (nit): STD3-6 S2 `scripts/wiki-review-page.py:207`: the absent-or-null default for `sections` is written twice in different forms (`:112` and `:207`). addressed
- spec-10 (important): SPEC3-1 `skills/wiki-cycle/reference.md:115`: the only guard against a second artifact is one query that was never run live, and a miss goes straight to publishing. addressed
- spec-11 (suggestion): SPEC3-2 `tests/skills/PENDING.md:28`: the promised live check of the new query cannot test it. addressed
- spec-12 (nit): SPEC3-3 `skills/wiki-cycle/SKILL.md:197`: "keep the link line and add what reference.md gives" can be read as writing two link lines. addressed
- risk-17 (suggestion): RISK3-1 `skills/wiki-cycle/reference.md:115`: the look-first can miss the run's own artifact when the notebook's folder name differs from its registry name, giving the run a second artifact. addressed
- risk-18 (suggestion): RISK3-3 `seed/best-practices-local/review-page.html:83`: a row with `w` but no `st` now builds with no held marker, where the build used to refuse it. addressed
- risk-19 (nit): RISK3-2 `skills/wiki-cycle/reference.md:115` (RISK2-1, marginally worse): a reused run id already matched the old title exactly; the suffix match now also adopts the old artifact when the template title was edited in between. open
- risk-20 (nit): RISK3-4 `seed/best-practices-local/review-page.html:90`: `why` on a row with no `pick` is silently dropped. open
- standards-40 (important): STD4-1 documented standard, `tests/skills/README.md:17`, `tests/skills/wiki-cycle/cases.json:84` and `check.py:3989-4007`: the session that changes the skill rewrote a case prompt and its checks, and the case still says `"author": "eval-case-writer"`. addressed
- standards-41 (suggestion): STD4-2 PY9 `tests/skills/wiki-cycle/check.py:4006-4007`: a wrong report can pass, because the required phrase is stripped before the `page|marks` filter runs. "Could not check whether marks save; they will not be kept." loses its only "marks" and is skipped. "Answers typed there will not save." on its own line also passes, which the old `"will not save"` test rejected. addressed
- standards-42 (suggestion): STD4-3 PY9 `check.py:4007`: a correct report can fail. "Review page: <link>; could not check whether marks save on this page; the page was not rebuilt; the recorded link is kept." matches `not ... kept`. addressed
- standards-43 (suggestion): STD4-4 PY9 `check.py:4161-4163`: the held-row check only tests that the hold was not released, so it also passes when the session never notices the hold. addressed
- standards-44 (nit): STD4-5 PY9 `check.py:3735`: the added `\bcannot\b` also widens the unpublished case's check (`:4107`), where "The page cannot be published, so it is saved at <path>" satisfies "marks typed into the file do not save". addressed
- standards-45 (nit): STD4-6 R3, G2 `seed/best-practices-local/review-page.html:83`: `esc(r.st||'Held')` labels any `w` row "Held", but `ingest-review.md:45` defines `w` as "colour it as waiting". addressed
- standards-46 (nit): STD4-7 PY9 `check.py:3999-4001`: `_rv_db_unchecked` accepts a declare-failure line whose reason says "read", such as `declare the page's db | ... | db could not be read back`. addressed
- spec-13 (suggestion): SPEC4-1 `skills/wiki-cycle/SKILL.md:197`, `reference.md:126`: after a second resume whose `db` check succeeds, the report can still say it could not check. addressed
- spec-14 (nit): SPEC4-2 `seed/best-practices-local/review-page.html:83`: the fallback badge says "Held" for any `w` row without `st`, but `w` does not mean held in the templates. addressed
- spec-15 (nit): SPEC4-3 `skills/wiki-cycle/reference.md:115`: "the text after its last ` — `" is only part of the suffix if the notebook's folder name itself holds ` — `. open
- spec-16 (nit): SPEC4-4 `.do-code-change/290-ingest-review-page/plan.md:135-136`: step 12's list of evidence to record was not given the new look-query result. addressed
- spec-17 (nit): SPEC4-5 `tests/skills/PENDING.md:28`: the fix-round note names two cases with new checks, but not that the unpublished case's check also widened after its baseline run. addressed
- risk-21 (important): RISK4-1 `skills/wiki-cycle/reference.md:115`: the look-first can adopt another project's artifact, because the suffix is only the folder name plus the run id, and in-project wikis all use the folder `llm-wiki`. addressed
- risk-22 (suggestion): RISK4-2 `seed/best-practices-local/review-page.html:83`: the fallback word `Held` asserts a state that `w` does not mean. open
- standards-47 (important): STD5-1 PY9/G2 `check.py:4071`: `"lease" not in near` is a substring test, so it also skips lines holding "release" or "please", and a correct line such as "Quillon stays held; nothing here releases it" does not count (`reference.md:146` itself says "releases a promotion hold"). addressed
- standards-48 (suggestion): STD5-2 G3 `check.py:4068`: the window `lines[i:i + 3]` can miss the outcome when `discussion.md` is a heading followed by answer, note and outcome bullets (`reference.md:147`, "title, answer, note and outcome"). addressed
- standards-49 (suggestion): STD5-3 G3/R15 `check.py:3742-3743`: the "nothing / no marks" branches need words such as "you" or "typed" after "nothing", and "is|are|will be|gets" before the verb, so "Nothing is saved on this page" and "No marks will save there" no longer match, although the old pattern caught both. addressed
- standards-50 (suggestion): STD5-4 T5 `check.py:4158-4159`: the new closing-message check covers only the "Review page not published: <path>" half, so the mandated "marks typed into it do not save." can be missing and the case still passes. addressed
- standards-51 (suggestion): STD5-7 S2 `check.py:4125-4127` and `4139-4141`: the marks-lost `add(...)` block is copied verbatim, as is the `changed = [...]` computation (`:4117`, `:4131`). addressed
- standards-52 (suggestion): STD5-8 S2 `scripts/wiki-review-page.py:207`: "a folder named `llm-wiki` means use the parent folder" is a rule `_wiki_config.py:320-321` already has. open
- standards-53 (nit): STD5-5 PY9 `check.py:4212`: `REVIEW_NOT_SAVED.search(plain)` runs over the whole flattened section with no marks subject, so an unrelated "the PDF could not be saved" satisfies it. addressed
- standards-54 (nit): STD5-6 PY9 `check.py:4045`: `_rv_says_marks_lost` accepts any subject anywhere on the line (including "page", "you", "it"), so correct lines fail, for example "the link was already recorded on the page, so it was not saved again". addressed
- standards-55 (nit): STD5-9 S1 `scripts/wiki-review-page.py:207`: `name = ...` reuses the placeholder loop's variable (`:200`). addressed
- standards-56 (nit): STD5-10 N7 `tests/scripts/test_review_page.py:345`: `in_project_title` reads as a getter but creates a project and builds it, and one test calls it only for that effect. addressed
- spec-18 (suggestion): SPEC5-1 `skills/wiki-cycle/SKILL.md:197`: a later resume that declares `db` can leave a false "will not save" line in the report. addressed
- spec-19 (nit): SPEC5-2 `check.py:4278`: the new held-row check requires behaviour no skill text asks for. addressed
- risk-23 (suggestion): RISK5-1 `scripts/wiki-review-page.py:207`: the new rule makes an in-project `<slug>/llm-wiki` and a notebook whose folder is `<slug>` title the same, ` — <slug> <run id>`; this case is not on the left-on-purpose list. addressed
- risk-24 (suggestion): RISK5-3 `skills/wiki-cycle/reference.md:116`: the scratch copy has no run-specific name, and a failed copy is not named as a failed publish (`:119` names the tool, the look or the publish), so an earlier run's `review-page.html` left there could be published and recorded for this run. addressed
- risk-25 (nit): RISK5-2 `scripts/wiki-review-page.py:207`: the test reads the unresolved `nb.name`, but the replacement is `nb.resolve().parent.name`, which follows links, so an `llm-wiki` that is a junction into `<vault>/notebooks/<x>` would be titled `notebooks`. addressed
- standards-57 (suggestion): STD6-1 R15 `check.py:4053`: the narrowed subject list no longer matches the singular "mark", and does not match "typing". open
- standards-58 (suggestion): STD6-3 G26 `skills/wiki-cycle/reference.md:146`: the new text says the sidecar holds the checker's findings, and it does not. "from the entry's sidecar (`unsure`: ...; `checker`: its findings)". addressed
- standards-59 (nit): STD6-4 S2 `check.py:4055` and `:4078`: the sentence-split rule is written twice, as `r"[.;](?:\s+|$)"` and `r"(?<=[.;])\s+"`. open
- standards-60 (nit): STD6-5 S2 `tests/scripts/test_review_page.py:388` and `:412`: the new tests repeat `re.findall(r"<title>(.*)</title>", page(...))`, which also stands at `:361`, `:380` and `:423`. open
- spec-20 (suggestion): SPEC6-1 `skills/wiki-cycle/reference.md:146`: the held-row text says a checker hold's findings are in the sidecar, and they are not. addressed
- spec-21 (suggestion): SPEC6-2 `skills/wiki-cycle/reference.md:146`: the text names only two kinds of hold and leaves out part of the release. addressed
- spec-22 (nit): SPEC6-3 `skills/wiki-cycle/reference.md:146`: the first sentence does not separate a "go" from the yes that the third sentence allows. addressed
- risk-26 (important): RISK6-1 `skills/wiki-cycle/reference.md:146`: the talk names the release condition but not the question that counts as the yes, so a "yes" to a row's incorporate proposal can be taken as releasing an unsure or fake-looking repo. "An unsure or fake-looking repo is released only by the user's yes after hearing the doubt, never by an earlier approval". addressed
- risk-27 (suggestion): RISK6-2 `skills/wiki-cycle/reference.md:146`: the held-row source is inaccurate and states no condition for "held". addressed
- standards-61 (suggestion): STD7-1 `skills/wiki-cycle/reference.md:146`: a fake-looking repo gets the unsure repo's question, while the rest of the skill opens it differently (G26, S2/G5; a judgement call). open
- standards-62 (suggestion): STD7-3 `skills/wiki-cycle/reference.md:146`: the lens found no assertion that would fail without this round's new wording (T1, T5; a judgement call). open
- standards-63 (nit): STD7-2 `skills/wiki-cycle/reference.md:146`: "other holds only by fixing what the check names" leads, for a checker hold, to a printed command with no `--topic` (G26; a judgement call). open
- spec-23 (suggestion): SPEC7-1 `skills/wiki-cycle/reference.md:146`: a repo doubt behind another hold is not told when the talk reaches the row. open
- spec-24 (suggestion): SPEC7-2 `skills/wiki-cycle/reference.md:146`: the release text does not clearly cover a "no", and words a fake-looking repo's question differently from Step 9. open
- spec-25 (nit): SPEC7-3 `skills/wiki-cycle/reference.md:146`: the first and third sentences can read as contradicting each other. open
- risk-28 (suggestion): RISK7-1 `skills/wiki-cycle/reference.md:146`: nothing says `Promote anyway?` must be asked in its own message, so one bare "yes" could answer both it and the row's incorporate proposal. open
- risk-29 (nit): RISK7-2 `skills/wiki-cycle/reference.md:146`: for a fake-looking repo the bullet's release question differs from the one in the section it points to. open

## What was verified
Verify round 3 (fixed point cb67a41, HEAD e7bce04), `VERDICT: FAIL — coverage`. No code changed after it. The 13 situations are accepted by Mark ("One backlog card with these 13 make sense."). The two other coverage items in the line below were run on 2026-12-26: the rebuild through `publish_version` kept the page's marks, and an unattended `claude -p` run had no artifact tool, so it kept the page as a file and said so (`checkpoints.md`, "Step 12, the last live checks"). Per-layer lines from `verification-result.md`:

tests: PASS — all 84 tests/scripts files, six at a time, each its own process, "TOTAL files 84, exit 0: 84, non-zero: 0 []", runner exit 0; no file needed a rerun

diff contains the change: PASS — every file the plan's steps name is in `git diff cb67a41 --stat` (67 files, 17336 insertions, 122 deletions, run artifacts included); `git status --short` was empty before and after the test run

findings addressed: PASS — review-ledger.py exit 0, "review-ledger: exit 0 - met" ("met - no open blocking item, every verdict current (12 closed, 105 non-blocking), 7 round(s)")

frozen tests: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 61 entries checked (+ 812 from earlier changes), all match or unfrozen with a reason (40 retired: deleted on purpose) (387 frozen green, each with its reason)"; "check-freeze: exit 0 - PASS: every frozen test matches, or changed with a reason". The new `test_wiki_cycle_nothing_outside.py` has no entry, so this layer does not protect it

coverage: FAIL — 13 situations with no test (accepted by Mark, #298), plus the rebuild of a published page (no test, no approval) and step 12's incomplete live evidence

bar unmoved: PASS — floor-guard.py exit 0, "floor-guard: exit 0 - clean: no move lowers the bar"

in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope"

tests bite: off — on demand by project setting (Mark, 2026-11-20): prove_tests_bite.py --check exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"; last line "VERDICT: OFF"

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-12-26-290-ingest-review-page/`.

- [budget.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/budget.json)
- [case-writer-round-10.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-10.md)
- [case-writer-round-4.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-4.md)
- [case-writer-round-5.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-5.md)
- [case-writer-round-6.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-6.md)
- [case-writer-round-7.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-7.md)
- [case-writer-round-8.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-8.md)
- [case-writer-round-9.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/case-writer-round-9.md)
- [checkpoints.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/doubt-log.md)
- [eval-case-writer-reply-replay-2.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/eval-case-writer-reply-replay-2.md)
- [eval-case-writer-reply-replay.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/eval-case-writer-reply-replay.md)
- [eval-case-writer-reply.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/eval-case-writer-reply.md)
- [implement-log.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/implement-log.md)
- [morning-questions-2.html](../../../raw/code-changes/2026-12-26-290-ingest-review-page/morning-questions-2.html)
- [morning-questions-url.txt](../../../raw/code-changes/2026-12-26-290-ingest-review-page/morning-questions-url.txt)
- [morning-questions.html](../../../raw/code-changes/2026-12-26-290-ingest-review-page/morning-questions.html)
- [name-review.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/name-review.md)
- [parked.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/parked.md)
- [plan-red-team.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-ledger.json)
- [review-report-fp-check-round-1.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-fp-check-round-1.md)
- [review-report-round-1.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-3.md)
- [review-report-round-4.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-4.md)
- [review-report-round-5.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-5.md)
- [review-report-round-6.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-6.md)
- [review-report-round-7.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/review-report-round-7.md)
- [run.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/scope-baseline.json)
- [step6-live-check.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/step6-live-check.md)
- [test-freeze.json](../../../raw/code-changes/2026-12-26-290-ingest-review-page/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-12-26-290-ingest-review-page/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- revises: [2026-12-21 280-review-page-templates](2026-12-21-280-review-page-templates-the-toolset-s-local-gets-the-review-page-te.md) (the ingest page's wording, choices and layout)
- [HTML review pages and user-owned colours and templates, 2026-12-16](../decisions/html-review-pages-and-user-owned-colours-and-templates-2026-12-16.md) (the decision this change implements)
- [Intake review row by row, 2026-12-12](../decisions/intake-review-row-by-row-named-repos-looked-up-tool-facts-on-the-tool-s-page-2026-12-12.md) (the per-row format the page keeps)
