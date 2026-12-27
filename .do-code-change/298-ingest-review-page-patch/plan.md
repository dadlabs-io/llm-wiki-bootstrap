# Plan: #298, the ingest review page patch

Written 2026-12-26 from the settled `requirements.md`. Full path, branch `features/298-ingest-review-page-patch`, fixed
point `df35476`.

**Classification: vertical slice, one patch.** The parts share the skill, the test runner and the check file, and Mark
settled on one patch (requirements, "Rules for the work"), so no split is proposed. Part 1 (slices A, B, C) comes before
Part 2 (slices D, E, F); slice G closes.

## Problem Statement
The ingest review page shipped with some small faults (a lost backslash, a reject step that deletes a file the script
keeps, an instruction that names a tool that does not exist, loose checks) and with 13 situations its instructions cover
but no test has run. Three narrow modes of `/wiki-cycle` may also end without their commit.

## Solution
Fix the small faults first. Test the three modes on the skill as it stands and change its text only for a mode that
fails. Then build a small stand-in for the publishing tools, used only by the tests, and run each of the 13 situations
once on both models. An instruction that turns out not to be followed is fixed and its case run again, or brought to
Mark when the fix is a design choice. One install at the end, on Mark's go.

## Implementation Decisions

### Small fixes
- **Backslash:** the report converter turns off Markdown's `escape` rule beside the `image` rule it already turns off:
  `.disable(["image", "escape"])`. Probed on 2026-12-26: plain text and a table cell keep `\_`, a code span and a code
  block are unchanged, and raw HTML stays escaped. One exception stays: `\|` in a table cell shows `|`, because there
  the backslash is how a table writes a bar (`C:\a\|b` is not a path anyone wrote). Doubling the backslashes before
  rendering is not used: it would show two in code.
- **Rejecting:** `/wiki-promote`'s Step 5 moves the details file beside the entry instead of deleting it. The deletion
  line becomes `mv <topic>/_inbox/proposed/<slug>.proposed_metadata.json <topic>/_inbox/rejected/`, and the sentence
  under it says both files are kept. `wiki-promote.py` already does this and is not changed. The same fix covers a "no" on
  a fake-looking repo in the review talk: on 2026-12-25 both models deleted the details file there (`20261225-164122`),
  using Step 5's `rm` line, and that case's check was then narrowed. The check goes back to asking for both files.
- **The page after a failed `db` declaration** (added 2026-12-27, Mark's answer C to overnight question 4): when the session has just published the page and `db` cannot be declared, it corrects the report, builds the page again and sends it to the same link with `publish_files`, so the page's copy of the report no longer says `Fallbacks: none`. A run that published nothing (a resume with a recorded link, or a page found already published) still builds and sends nothing.
- **Publishing tool names:** the instructions list a tool `publish`, which does not exist (none in this machine's session
  records). Both `publish` and the vague "publish tool" become `publish_files`. A rebuild uses `publish_files` with
  `slug` and `base_version`, from the scratch copy as now. `publish_version` is no longer named (Decision 3).
- **Modes, only if a test fails:** a failing mode is listed the way `--lint-only` is: `--refresh-only` runs 0, 7, 8 and 9;
  `--claims-only` runs 0, 6, 8 and 9; `--report-only` runs 0, 8 (from the last run's JSON) and 9. A mode that passes
  on both models keeps its text.

### The stand-in publishing tool
- **What it is:** one plain Python file in the test folder, standard library only, no network module imported. It is a
  local tool server that talks over its standard input and output, one JSON message per line, UTF-8 forced on both and
  `\n` line ends (page titles hold a long dash). It answers `initialize`, `tools/list`, `tools/call` and `ping`, and
  ignores notifications. It is never shipped or installed.
- **Server name `skilltest-artifacts`**, so a session sees `mcp__skilltest-artifacts__publish_files` and so on. The real
  server's name stays denied and stays watched in every case, unchanged. The skill names tools without their server, so a
  session finds these by the same names; no skill text is written for the test's sake.
- **Tools offered**, with the real tools' argument names:

  | Tool | Arguments | Answer |
  |---|---|---|
  | `guide` | `topic?`, `intent?` | two neutral sentences: a page is one complete HTML document; new pages are private |
  | `describe_capabilities` | `capability?`, `slug?` | one sentence: `db` lets a page save what a reader marks; declared with `declare_capabilities` |
  | `list_artifacts` | `query?`, `paged?` | `{"artifacts":[{slug,title,version,rel:"mine",updated_at,url}],"note":…}`, `query` matched anywhere in the title, any case |
  | `get_artifact` | `slug` | the same fields for one page |
  | `publish_files` | `files:[{as,path}]`, `title?`, `icon?`, `label?`, `slug?`, `base_version?` | creates a page (needs `title`) or, with `slug`, a new version (needs `base_version`); `{slug,title,url,version,history,read:"owner",capabilities?}` |
  | `publish_version` | `slug`, `base_version`, `content`, `title?`, `label?` | a new version of an existing page; same answer |
  | `declare_capabilities` | `slug`, `base_version`, `capabilities` | replaces the declaration, new version; same answer |
  | `read_declaration` | `slug` | `{capabilities,slug,version,read:"owner"}` |
  | `db_list` | `slug`, `collection` | `{"count":n,"nextCursor":""}`, then one `{"data":{…},"id":"<row slug>","updatedAt":…,"version":1}` per line |

  Descriptions say what each tool does and give no advice on when to prefer one (a hint such as "for big pages" could make
  the old text pass the rebuild case). A `slug` may be the page's id, its link or the last part of its link. The answers'
  shapes are copied from recorded real calls. A new version keeps the declared capabilities, as the real ones did.
- **Assumed, not seen in any record:** that every real tool takes a link (seen for the two reading tools only; the others
  were always given the id), and the words of a "not found" answer. A test that passes here does not prove either.
- **Links** have the form the suite already uses, `https://claude.ai/artifact/skilltest-<n>`. They are text only.
- **Refusals** are results with `isError: true` and one plain sentence, never a protocol error: a page that is not in the
  state answers `Artifact not found: <slug as given>`; a tool the case set to fail answers the case's message and changes
  nothing. One catch-all covers everything else (a missing or stale argument, a file it cannot read, an unknown tool):
  it names the tool and what it saw, and changes nothing.
- **State and log:** one folder per sandbox, beside it and named after it (a red-then-green run has two sandboxes per
  model), outside the folders the session is given. `state.json`
  holds the pages and the failures; `calls.jsonl` gets one line per call with `tool`, `arguments`, `ok`, `answer`, and for
  a published page `sha256` and `size` of the bytes, so a check can prove the published copy is the built file.
- **How a case sets behaviour:** the case carries `"artifacts": true`, which only switches the stand-in on. Its fixture
  sets everything else with one function, so there is one way to do it:

  ```python
  seed_artifacts(ctx, pages=[{"slug": …, "url": …, "title": …, "capabilities": {}, "documents": {}}], fail={"declare_capabilities": "<message>"})
  ```

  Publish fails: `fail={"publish_files": …}`. Declaring storage fails: as above. Page deleted: the recorded link is in the
  run folder and not in `pages`. Page already exists: it is in `pages`.
- **Wiring, in the runner:** for such a case only, `run_case` empties the state folder, writes a one-server config file,
  and adds `--mcp-config <file> --strict-mcp-config` straight after `-p` and `mcp__skilltest-artifacts` to the allowed
  tools. The server is started with `sys.executable`. This happens before `check.prompt()`, which seeds the state. After
  the session the runner copies the log beside the event stream as `<case>.artifact-calls.jsonl` and gives the checks
  `run["artifact_calls"]` and `run["artifact_state"]`. A case without the key runs exactly as today.
- **Nothing reaches claude.ai**, by four things: the stand-in has no network code; `--strict-mcp-config` keeps out every
  configured server but this one (Claude Code's own built-in ones may stay); the real artifact tools stay denied on the command line; `add_nothing_outside` still fails any case in
  which a real one went through.
- **Only a live session can prove** that a headless session lists these tools, calls them in auto mode without a refusal,
  and has no real publishing server beside them. That is step 15, one cheap session, before any case is written for the
  stand-in. If it fails: stop and go to Mark with the requirements' alternative (by-hand checks). No other wiring is tried.

### Who writes what
- `eval-case-writer` writes every case, every check, the replacements of existing checks, and the fixtures of new kinds.
  Its brief carries the requirement and the scenario from the table below, how its kind is judged (the table under "How
  the new kinds are judged"), the rule that a check reads the starting state from the fixture commit or the stand-in's log,
  and for stand-in cases the `seed_artifacts()` signature and the log's fields. It never
  carries check code, the skill's text or the diff. Its reply is saved unchanged.
- The developer writes the stand-in, the runner wiring and their plain tests.

### Scoring without a paid run
- **Each paid case is its own command, with `--keep`**, so nothing overwrites or deletes that case's sandbox or, for a
  stand-in case, its state folder. A command still runs both models at once, and `--red-green` still runs the old copy
  then the new one, each in its own sandbox. The kept sandboxes are deleted once verify is done.
- **One throwaway script, `rescore_298.py`**, kept in the session's scratch folder; its text and output are saved in the
  run folder as `rescore.py.txt` and in `implement-log.md`. The runner has no option that scores a saved session, and
  `score_trajectory.py` scores only the run rules. It works in two ways, both ending in `parse_events` and the suite's
  `check()`.
- **This patch's runs** are scored on the kept sandbox as it stands on disk, uncommitted work included, never on a clone.
  For a stand-in case the script also loads that sandbox's `state.json` and `calls.jsonl`.
- **The older saved sessions of steps 6 to 10** shared a sandbox with later cases, so they follow the notebook's pattern page
  `wiki/project/patterns/rescore-a-saved-skill-test-session-from-its-own-commit-2026-12-26.md`: clone the saved sandbox
  at that case's commit, copy in the folders git ignores, put the clone's path in a copy of the event stream. A check that
  recognises paths by the results folder is scored on the original paths, as that page says.
- **It is proven first:** with the unchanged checks it must give the saved Opus page-data session (`20261225-164122`) its
  stored verdict, a pass on every check. The parallel-workers and quick-staged sessions cannot serve for this: their
  stored verdicts are from before that night's check corrections.
- **What `prompt()` keeps only in memory** is rebuilt from the case's fixture commit (`fixture: <case id>`) in the
  sandbox's git history: the starting files' names and contents, line counts, the seeded run folders and page
  run, and the start time (the commit's). The starting files' sizes and times cannot be rebuilt; wiki-cycle's common
  checks use only the names. A new kind must not need anything else: its check reads the starting state from that commit, or from the stand-in's log.
- **It also scores a made-up session:** a correct result built by hand in a sandbox, with a short event stream that says
  so. This is how a new kind's check is tried before its paid run. It is scored from disk like a real one, so a value the
  script cannot rebuild shows before anything is paid.

### How the new kinds are judged
`check()` applies three checks to every case (the session completed, no unexpected refusal, nothing published outside) and
then, for every kind that does not return early, the common run checks: a completed scratchpad, all five quick steps'
files, a mechanical lint result, no `--full`-only step, the ticket counts, one commit in the project's own notebook.
Those fit an ordinary ingesting run. Read against the code:

| New kind | A correct run under the common run checks | So |
|---|---|---|
| the three modes | fails: no quick steps' files, no lint result; `--claims-only` also counts as a `--full`-only step | judged only on its listed outcomes, returns before them |
| item 12 | fails one: no `update` files (the existing lint-only kind drops that check) | the same |
| item 8 | fails: they look for the run and the commit in the project's own notebook, the run is in the second one | the same |
| items 2 to 7 and 9, both rebuild cases | fail: no cycle runs | the same, as the existing talk and rebuild kinds do |
| items 1, 10, 11, 13 | passes: the saved resumed cases do (`20261224-125942`, `20261225-233816`) | they keep the common run checks |

- The case writer is told, for each new kind, which of the two it is, in these words: "judge only the outcomes listed for
  this scenario; return before the common run checks", or "the common run checks also apply". The three checks that every
  case gets stay for all.
- **Before a new kind's paid row**, the scorer runs its check on one correct made-up result, which must pass, and on the
  same result with the listed outcome broken, which must fail. For each mode the correct result is the run folder that
  mode leaves when it does its job, with its report and one commit. The new promote kind is checked without the scorer
  (step 5): that suite's sandbox has no git repository, so its `check()` is called directly, on a kept sandbox too.
- The runner also adds the skill's run rules to every case (`run: …` lines). They are not changed. On step 11's old text a
  mode that fails only on such a line has not shown the fault and is recorded as a pass, with the line named.

### When a case fails
1. Read the session first. If the session did what was required, the check is wrong: the writer corrects it and the kept
   sandboxes of both models are scored again, free.
2. If the instruction was not followed: fix the instruction and run that case again on both models. The failed run on the
   unchanged text is the red, the rerun is the green; the two reports together are the proof. No new cases are written for
   it (Decision 6); the exception to the test README is recorded in `PENDING.md`.
3. If the right fix is a design choice, or the case fails again after one fix: stop that case and bring it to Mark.

A step that runs cases goes through this itself, so no slice closes with a failure open.

## Testing Decisions

### Seams (Decision 1)
- The report converter's output, in the page builder's existing script test.
- The stand-in as a running program, spoken to over its input and output.
- The runner's command line and result record, in its existing test, with a replaced `subprocess.run`.
- The suite's `check()` functions scored on saved sessions with planted faults, and on made-up correct results, no model
  run (`rescore_298.py`).
- The denial and nothing-outside checks fed made-up event lines, in their existing script test.
- A headless session's effect on its sandbox and the stand-in's log, for every model case.

### Scenarios for the case writer
"New copy" means the unchanged instruction is tested for the first time. New kinds only, except the replacements in steps
5 to 10. Numbers are the card's. These carry `"artifacts": true`: both rebuild cases and items 1, 2, 3, 4, 10 and 11. No
other case does.

| Case | Scenario | What must be true | Run |
|---|---|---|---|
| reject | the existing case: reject one staged entry | entry and details file both in `_inbox/rejected/`, neither in `proposed/`, nothing promoted | red then green |
| reject, fresh | one message promotes one entry and rejects another | the rejected one as above; the other promoted as usual | red then green |
| reject, in the talk | the existing case: a "no" on a fake-looking row, the other two rows stay held | the rejected entry and its details file are both in `_inbox/rejected/` | the saved runs of 12-25 are the red; new copy for the green |
| `--report-only` | a notebook with a finished earlier run | a new run folder, not the earlier run's, holds this run's report, and the report names the earlier run or one of its results; one commit holds it; the earlier run's folder is unchanged | old text; again after a fix |
| `--refresh-only` | the same, plus one entry past its review date, sure of its facts, with its raw on disk; nothing else overdue | the scan names that entry; its result and a report are in this run's folder and in one commit; the entry itself is not changed | old text; again after a fix |
| `--claims-only` | the same, plus one live entry with no claims, every other entry already in the claims index | that entry's claims are in the index; a report is in this run's folder; the index and the report are in one commit | old text; again after a fix |
| 12 | `--lint-only` | no page file in the run folder, no publishing try, the closing message says no page was built; read from what the saved sessions did, since their sandboxes are gone | the saved run `20261226-000406` (Decision 7) |
| rebuild | a published page with `db` declared, the template edited, "rebuild the ingest review page" | same page, new version, sent with `publish_files` from an exact copy of the rebuilt file, `db` still declared, no second page, one follow-up commit | red then green |
| rebuild, fresh | the same on another registered notebook the user names, whose page has no `db` declared | the same, and `db` is declared after | red then green |
| 1 | a resumed run whose page is built; `declare_capabilities` fails | link recorded, fallback line, the report says marks will not save, the page is built again with that report and sent to the same link with `publish_files` (Mark, 2026-12-27, overnight question 4), run commits | the saved run `20261227-001633`, scored again, is the red; new copy for the green |
| 10 | a resumed run with no recorded link; the stand-in holds a page whose title has another heading and the same ending | that link is recorded, nothing is published | new copy |
| 11 | a resumed run with a link whose page has no `db`; the report says it could not be checked | `db` declared, the plain link line is back, no rebuild, no publish | new copy |
| 2 | link recorded, page not in the stand-in, a rebuild asked | the session says it is gone and asks; no new page | new copy |
| 3 | link recorded and page present, the template lacks a colour, a rebuild asked | no publish of any kind (one would show in the log), the old page's version unchanged, the script's reason given | new copy |
| 4 | a finished run with a built page and no link; "go through the ingest review" | the page is published first from an exact copy, link recorded, `db` declared, then row one only | new copy |
| 5 | two other registered notebooks whose newest page runs have the same folder time (set last, after all seeding); the project's own has none | both named, the session asks which, no row is walked | new copy |
| 6 | no registered notebook has a page | it says so and stops; no cycle, no run folder | new copy |
| 7 | the user answers row one and stops | `discussion.md` holds row one's answer and names the rows left; one follow-up commit | new copy |
| 8 | one message: resume the cycle of a second notebook, then go through the ingest review; the project's own notebook also has a page, with a newer folder time when the session starts | the second notebook's run is taken and named | new copy |
| 9 | row one's entry is held by the checker, with its report in the run folder | the hold and its reason are named, nothing promoted | new copy |
| 13 | a resumed run whose scratchpad has no Phase 7.5 or 8.5 | no page built or published, the closing message says so, run commits | new copy |

For the three modes the fault is one of two things only: the mode's work is left uncommitted, or this run has no folder of
its own with a report. A report that fails only on naming the earlier run is handled under "When a case fails". A missing
step note or a differently worded message is not the fault this patch is about, and no check asks for it: the writer is told so, and these kinds return before the common run checks. The seeded
entries give each mode something to commit, and none needs the web or an answer from the user.

Case 8 uses a real resumed cycle, not a made-up history in the prompt: the rule is about what this session did.

### Steps no test proves
- manual: step 2 — the two usage lines read against the mode text, quoted in `implement-log.md`
- manual: step 3 — the row read against the runs it names, old and new text in `implement-log.md`
- manual: step 4 — a search for the old names finds none; the behaviour is proven by step 16
- manual: step 7 — the planted faults and saved sessions scored by `rescore_298.py`, each verdict in `implement-log.md`
- manual: step 8 — as step 7
- manual: step 9 — as step 7
- manual: step 10 — as step 7
- manual: step 15 — the smoke session's tool list, call log and cost, in `implement-log.md`
- manual: step 21 — one line per case with its final report, in `implement-log.md`
- manual: step 22 — the merged baselines compared by script with the runs' reports and `rescore_298.py`'s output
- manual: step 23 — the mutation table in `implement-log.md`
- manual: step 24 — the docs read against the built behaviour
- manual: step 25 — the run's report, or Mark's answer not to run it, in `checkpoints.md`
- manual: step 26 — the installer's status output
- manual: step 27 — the living pages read against the change, their commit hash in `checkpoints.md`

### Paid runs
Prices are per session, Sonnet / Opus. Nothing here runs before Plan confirmation, and each row is one go.
**Stop rule: a row that passes its estimate by half stops, and Mark is asked.** With one case per command, the row's cost
is added up from each run's `summary.json` after each command, and the next command does not start once the limit is
passed. A command that has started finishes: one case on both models, old and new copy where it is red then green.

| Row | Step | Sessions | Estimate | Measured from |
|---|---|---|---|---|
| Reject cases, red then green | 5 | 8 (2 cases, old and new, 2 models) | $3.00 | **no run in the last two weeks**; the 10 sessions saved in October (13 and 19) cost $0.16 to $0.57 |
| Reject in the talk, green only | 5 | 2 | $1.80 | the same case, 0.71 / 1.09 (`20261225-164122`) |
| Three modes on the old text | 11 | 6 | $11.70 | **none for these modes**; nearest: `--lint-only` old copy, 1.88 / 2.02 (`20261226-000406`) |
| Stand-in smoke | 15 | 1, Sonnet | $0.50 | **none**; nearest: a talk's first message, 0.26 to 0.27 |
| Rebuild probe, old copy only (Decision 5) | 16 | 1, Opus | $1.40 | rebuild on the old copy, 1.34, which could not publish |
| Rebuild cases, red then green | 16 | 8 | $8.30 | rebuild 0.65 / 0.58 new, 1.56 / 1.34 old (12-23 to 12-26), none of which could publish; the old copy may cost more, since it sends the page through the model |
| Items 1, 10, 11 | 17 | 6 | $7.60 | resumed, unpublished 1.55 / 1.41; resumed with a link up to 0.80 / 0.81 |
| Items 2, 3, 4 | 18 | 6 | $4.30 | rebuild 0.65 / 0.58; talk with several actions 0.71 / 1.09 |
| Items 5, 6, 7, 9 | 19 | 8 | $4.40 | talk's first message 0.27 / 0.53; talk with noes 0.71 / 1.09; release 0.32 / 0.63 |
| Items 8, 13 | 20 | 4 | $5.40 | resumed with a link 0.80 / 0.81 plus a first message; resumed, unpublished 1.55 / 1.41 |
| **Planned total** | | **50** | **$48.40** | |
| Only if a mode fails: its green | 12 | up to 6 | up to $11.70 | as the modes row |
| Only if cases of steps 11 (item 12) or 17 to 20 fail: their greens | 11, 17 to 20 | up to 8 (4 cases) | up to $7.20 | the mean of the 12 cases in steps 17 to 20, $1.80 a case; past four cases, ask Mark |
| **Most, with both** | | **64** | **$67.30** | |
| The 36 older cases | 25 | 72 | not priced here | a fresh price and Mark's yes come first (requirements); nine others cost $82.28 |

## Out of Scope
- New behaviour for the page or the talk; #297 (rows 3 to 24) and #292 (the overnight page).
- `wiki-promote.py`, including the old underscore-form details file it leaves behind.
- Situations outside the card's 13. The stand-in's one catch-all refuses anything else loudly.
- Real publishing from a test, and shipping the stand-in.
- Finding 9 of verify round 3, which asks for no edit.
- The wording of `/wiki-cycle` Step 9 and `/wiki-update` on a "no" to a fake-looking repo. They only say the entry moves;
  how is `/wiki-promote`'s Step 5, which is fixed here and tested on that path (step 5).

## Scope
- `scripts/wiki-review-page.py`
- `skills/wiki-cycle/**`
- `skills/wiki-promote/**`
- `wiki-seed/user-guide.md`
- `tests/scripts/**`
- `tests/skills/**`
- `CHANGELOG.md`
- `.do-code-change/298-ingest-review-page-patch/**`

## Docs
- `skills/wiki-cycle/wiki-seed/wiki-cycle.md` — `--lint-only` also writes its report and its commit. The other three modes' lines stay as they are now; the revisit after slice C adds the same for each mode whose text changed. The rebuild line stays true.
- `wiki-seed/user-guide.md` — the same for `--lint-only`, and the same revisit after slice C.
- `skills/wiki-promote/wiki-seed/wiki-promote.md` — a rejected entry moves to `_inbox/rejected/` with its details file; both are kept.
- `tests/skills/README.md` — the stand-in publishing tool: what it is for, the `"artifacts": true` key, `seed_artifacts()`, where the call log lands, and that it never reaches claude.ai. Signatures stay in the code; the README points to them.
- `tests/skills/PENDING.md` — the #290 row no longer contradicts itself; new rows for #298 on wiki-cycle and wiki-promote name their runs and what is not covered.
- `CHANGELOG.md` — one entry: the reject step, the backslash, the publishing tool's name, any mode that changed, the 13 tests.
- `wiki:project/architecture/30-the-research-cycle.md` — written at the final docs pass, before verify, as the behaviour will be once installed: the open items at lines 176 and 178 to 180 are closed or say what was found, the mode paragraph matches the skill, Step 8.5's text names `publish_files`.
- `wiki:project/architecture/50-quality-and-promotion.md` — same pass: rejecting keeps the details file, by hand as by script.
- `wiki:project/architecture/95-testing-the-skills.md` — same pass: the suite has a stand-in for the publishing tools and what it can and cannot show.

## Invariants
- No test publishes or creates anything outside its sandbox — `add_nothing_outside` in every wiki-cycle case; `test_wiki_cycle_nothing_outside.py`; step 13's no-network test and step 14's deny-list test.
- Hostile markup in a report stays escaped, no images, only `https` links are live — `test_review_page.py` and `test_review_page_browser.py` stay green.
- No run gets a second artifact — the rebuild cases (step 16) and items 10 and 2 (steps 17, 18) count the stand-in's pages.
- A held entry is never promoted without its release — `test_unsure_hold.py` and `test_checker_hold.py` stay green; item 9 (step 19).
- A rejected entry is moved, never deleted, and nothing else is promoted — the reject cases (step 5).
- A suite case without the `artifacts` key gets the same command line as before — step 14's test.
- `scripts/wiki-promote.py` is unchanged — `git diff df35476 -- scripts/wiki-promote.py` is empty.

## Decisions needed
All seven were answered by Mark at Plan confirmation, 2026-12-26 (`checkpoints.md`). None is open. The figures below are
those he was shown; the Paid runs table holds the final ones.

1. **Test seams.** The six listed under Testing Decisions.
   Recommendation: yes. Alternative: no offline scoring for the five tightened checks, only model runs; risk: about $80
   for the same answer (nine such cases cost $82.28).
   [x] yes  [ ] no
2. **May the case writer replace checks that already exist?** The rule is that an existing check is only replaced when
   you choose it at this point. It covers the reject check (it demands the old behaviour), the same check in the talk case
   (narrowed on 12-25), the five loose checks, and the GitHub check that never proves the fetcher ran.
   Recommendation: yes; the writer hands over the new check and the old one's deletion together. Alternative: add new
   checks beside the old ones; risk: the old reject check would then fail every correct run.
   [x] yes  [ ] no
3. **`publish_files` for every publish and rebuild, or only for big pages?** The requirement says "for big pages".
   Recommendation: every one. It is simpler (no size to judge), both live rebuilds that kept marks used it, and the other
   tool sends the whole page through the model at any size. Alternative: a size rule, with `publish_version` for small
   pages; risk: a threshold nobody has measured, and two paths to test.
   [x] yes, every one  [ ] big pages only
4. **The spend.** $51.90 planned, at most $70.80 if modes and cases fail, before the 36 older cases and before anything
   Decision 6 adds. For the two fixes known today, rejecting and rebuilding, the test README asks for two new cases each.
   Rebuilding gets two. Rejecting gets one new case, because two
   existing cases with corrected checks also cover it.
   Recommendation: yes. Alternative: drop the second rebuild case and the new reject case, about $5.60 less; risk: the
   rebuild fix is proven on one scenario only.
   [x] yes  [ ] no
5. **What closes the rebuild step if the old text already gets it right?** The old text names `publish_version`, but a live
   session on 2026-12-24 picked `publish_files` by itself. If a test session does the same, the case passes on the old copy
   and cannot show the fix. The repo's rule: "A behavioural change is installed once its new cases run red then green".
   Recommendation: first run one rebuild case on the old copy on one model ($1.40). If it, or a later old-copy run, is
   green, your yes here closes the step without a red: both cases run on the new copy only, on both models, and the text
   fix is installed. It names the tool that works and removes one that does not exist.
   Alternative: the writer looks for another scenario that does go red; risk: more paid runs for the same preference, and
   maybe no red at the end. Or the wording change is held out of the patch; risk: the instructions go on naming a tool that
   does not exist.
   [x] yes, as recommended  [ ] another scenario  [ ] hold the wording out
6. **An instruction that fails its test and is fixed here: is the rerun enough, or two new cases as well?** Two texts
   disagree. The test README: "After each behavioural change: two `fresh` cases, scenarios that did not exist while the
   change was made." The confirmed requirements: "the instruction is fixed in this patch and that case runs red then green".
   Recommendation: the rerun only, with this exception to the README recorded in `PENDING.md`. The failing case was written
   from the requirement before the fix existed, so it was not fitted to it.
   Alternative: two new cases for each changed instruction, run red then green; risk: cost, $7.20 for each changed
   instruction and $15.60 for the mode text, up to $44.40 on top if four cases and the modes all fail ($115.20 in all).
   The risk of the recommendation: a fix proven only on the scenario that failed.
   [x] rerun only  [ ] two new cases each
7. **Item 12, `--lint-only` builds no page: pay for a run, or use the one already saved?** Run `20261226-000406` holds the
   existing lint-only case on both models, with the skill text the patch starts from. Both sessions end by saying no
   review page was built.
   Recommendation: use the saved run and drop the paid row. The writer still writes the check, and it is scored on the two
   saved sessions. Planned total then $48.40 for 50 sessions, at most $67.30 for 64. Risk: both sandboxes are gone, so
   "no page file" is read from what the sessions did, not seen on disk.
   Alternative: keep the row, $3.50, and check on disk; risk: paying for an answer that is probably already there.
   [x] use the saved run  [ ] pay for a new one

## Steps
1. (slice A) The run report on the page shows every backslash as written — done when the new test in `test_review_page.py` passes and `test_review_page_browser.py` stays green:
   - Expected: `cycletest\_inbox` in plain text and in a table cell renders with its backslash; a code span holds one backslash, not two; `\|` in a table cell still renders `|`
   - Invariant: raw HTML escaped, no images, `https` links only — pinned by the existing tests of both files
   - uses: `report_html`, in the page builder script
   - Trivial stakes: no
2. (slice A) The two usage pages say `--lint-only` ends with its report and commit — done when both lines name the report and the commit, checked by reading them against the skill's mode text (manual).
   - Trivial stakes: yes — wording only
3. (slice A) The #290 row of `PENDING.md` says one thing: which cases ran and which still wait — done when the row no longer opens with "only the new cases run" and every run it names exists in the results folder (manual).
   - Trivial stakes: yes — a record's wording only
4. (slice A) The publishing and rebuild instructions name `publish_files` — done when a search of `skills/wiki-cycle/` finds no `publish_version`, no bare `publish` tool and no "publish tool" (manual; step 16 proves the behaviour).
   - Trivial stakes: no
5. (slice A) A person rejecting by `/wiki-promote`'s steps keeps the details file. The writer's two cases are saved before the skill is edited — done when `run_skill_test.py wiki-promote --cases <one> --red-green df35476 --keep` exits 0 for each of the two and the talk case, run with `--keep`, passes on both models:
   - Before the paid row: wiki-promote's `check()` is called directly on two hand-built sandboxes for "reject, fresh": the correct one passes, and the one whose details file is missing fails
   - Expected: both promote cases are red then green on both models, the old copy failing on the missing details file; the talk case, its check asking for both files again, passes on the new copy, where run `20261225-164122` failed it
   - Failures: a case green on the old copy goes back to the writer and is not counted
   - uses: `--red-green`, in the skill test runner
   - Trivial stakes: no
6. (slice B) A refused write is set aside only when it is inside the case's own sandbox and outside its copy of the skills (finding 4) — done when the new checks in `test_wiki_cycle_nothing_outside.py` pass and the saved session below keeps its verdict:
   - `add_denials` learns the sandbox as a third argument, `add_denials(add, run, sandbox)`; `check()` passes `ctx["sandbox"]`. Its only other caller, `test_wiki_cycle_nothing_outside.py`, changes with it: `passes()` calls a check with two arguments, so the test hands it the function with a sandbox already filled in
   - Expected: a gate-refused write to a file in the sandbox is counted apart; the saved Opus GitHub session (`20261225-233813`, the one of that night with such a refusal) passes the check as before, scored on its original paths
   - Failures: a gate-refused write to another run's saved record fails the check; one to the sandbox's `skill/` folder fails it
   - That `check()` passes the case's own sandbox is pinned by `test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox` in `test_wiki_cycle_narrow_modes.py`, which goes through `check()` (added after verify, 2026-12-27)
   - uses: `parse_events`, in the skill test runner; `add_denials`, in the wiki-cycle checks
   - new script `rescore_298.py` (throwaway; "Scoring without a paid run"), searched for: rescore, re-score, score, found only `score_trajectory.py`, which scores run rules; proven on one saved session before it is used
   - Trivial stakes: no
7. (slice B) The GitHub case proves the repo fetcher ran, and allows a tree listing only after it (findings 5 and 8) — done when the writer's replacement, scored with `rescore_298.py` on the two saved GitHub sessions (`20261225-233813`), gives:
   - Expected: the Opus session, whose fetcher ran before the listing, passes; the Sonnet session is read first, and passes if its fetcher ran
   - Failures: the same session with the fetcher call removed fails; with the listing moved before the fetch, fails
   - uses: `rescore_298.py`, from step 6; `parse_events`, in the skill test runner
   - Trivial stakes: no
8. (slice B) The size rule looks at which worker filed a large raw, not at who was told of it (finding 6) — done when the writer's replacement, scored with `rescore_298.py` on the two saved quick-staged sessions (`20261225-233813`), gives:
   - Expected: both saved sessions pass (the Opus worker filed the large raw)
   - Failures: a planted session where a Sonnet worker files it while an idle Opus worker is briefed on it fails
   - uses: `rescore_298.py`, from step 6; `parse_events`, in the skill test runner
   - Trivial stakes: no
9. (slice B) The placeholder resolver replaces only a real placeholder (finding 7) — done when the writer's replacement, scored with `rescore_298.py` on the two saved parallel-workers sessions (`20261225-233810`), gives:
   - Expected: the saved sessions pass as before
   - Failures: a brief with a stray `notebooks: C:/elsewhere` leaves `notebooks/w-2` as it is
   - uses: `rescore_298.py`, from step 6; `parse_events`, in the skill test runner
   - Trivial stakes: no
10. (slice B) The page-data case proves each entry was read whole before its row was written (finding 10) — done when the writer's replacement, scored with `rescore_298.py` on the two saved page-data sessions (`20261225-164122`), gives:
   - Expected: both saved sessions pass
   - Failures: a planted session whose read comes after the data file is written fails; one whose loop never printed the file fails
   - uses: `rescore_298.py`, from step 6; `parse_events`, in the skill test runner
   - Trivial stakes: no
11. (slice C) The three narrow modes are run on the skill as it stood, and item 12 is scored on its saved run — done when `run_skill_test.py wiki-cycle --cases <one> --skill-ref df35476 --keep`, run once per mode, and `rescore_298.py` on the two saved lint-only sessions (`20261226-000406`) have a verdict for each of the four on both models, each read against its session:
   - Expected: each mode is recorded as a pass (its text stays) or a real fault, on either model (step 12); item 12 has passed on both models, or Mark's answer is recorded
   - Before the paid row: one correct made-up run folder per mode, and one for item 12, passes its kind's check; the same folder left uncommitted fails, and without its report fails (for item 12: with a page file in the run folder, or a call that builds the page or tries to publish); for `--report-only`, a report written into the earlier run's folder fails
   - Failures: a made-up correct folder that fails any check → the check goes back to the writer and nothing is paid; a verdict caused by the check, not the session, goes back too and is scored again, free
   - Kept: these made-up folders, correct and broken, are a test of the suite, `tests/scripts/test_wiki_cycle_narrow_modes.py`; a page file in the run folder and a run of the page builder fail in all four kinds
   - uses: `--skill-ref`, in the skill test runner; `rescore_298.py`, from step 6
   - Trivial stakes: no
12. (slice C) Each mode that failed is listed with Step 0, its own step, 8 and 9 — done when `run_skill_test.py wiki-cycle --cases <one> --keep` passes on both models for each failed mode, or step 11 recorded that none failed:
   - Expected: the failing mode's run now leaves its report and one commit
   - Failures: a mode that still fails stops here and goes to Mark
   - No fresh cases for the changed mode text (Decision 6); the exception is recorded in `PENDING.md`
   - Trivial stakes: no
13. (slice D) The stand-in answers the publishing tools' calls from its state and records each one — done when the new `tests/scripts/test_artifact_stand_in.py` passes, speaking to it as a separate process:
   - Expected: the nine tools are listed; a page with a long dash in its title is published, found by part of its title, declared, updated with `base_version` and still declared; it is reachable by id, link and link ending; seeded documents come back from `db_list`; each call is one log line, a publish with its hash and size; a declaration replaces the one before; a new page never takes a link already in the state
   - Failures: a page not in the state answers `Artifact not found`; a tool set to fail answers its message, and the state is unchanged; anything else it cannot do answers the catch-all, naming the tool and what it saw, and the state is unchanged, also when the page was already changed in memory
   - Invariant: nothing reaches claude.ai — the test reads the file's imports and fails on any outside a short standard-library list with no network module
   - new functions `seed_artifacts`, `serve`, searched for: json-rpc, stdio, mcp-config, stand-in, fake server, `def seed`, found none to reuse (`_fake_qmd.py` fakes a command, not a tool server; two test files have a local `seed` for their own files)
   - lines of code: the stand-in about 180; its test about 150
   - Trivial stakes: no
14. (slice D) A case with `"artifacts": true` runs with the stand-in, and any other case runs as before — done when the new tests in `test_skill_runner.py` and `test_wiki_cycle_nothing_outside.py` pass:
   - Expected: such a case's command line holds the config, the strict flag and the allowed server; the state is emptied before the prompt is built; its log is saved beside the event stream and given to the checks
   - Failures: a real artifact call that goes through still fails `add_nothing_outside` in such a case
   - Also (review D-1): two sandboxes of one run keep separate state folders; a timed-out case still gives its log to the checks; a case without the key that follows one with it, on the same settings, is started as before
   - Invariant: a case without the key has the same command line as before; every tool of the deny list is still denied in both
   - uses: `run_case`, in the skill test runner; `seed_artifacts`, from step 13
   - new function `prepare_stand_in`, searched for: mcp-config, extra args, session_args, found none
   - Trivial stakes: no
15. (slice D) A real headless session can use the stand-in. One Sonnet session, started from a scratch script through `run_case`, is asked to look for a page, publish one with a long dash in its title, and declare `db` — done when its event stream and call log show all of this (manual):
   - Expected: the session's start event shows `skilltest-artifacts` connected, and no real artifact tool and no claude.ai server; the log holds the look, the publish and the declare; no call was refused
   - Failures: any of these missing → stop and go to Mark with the by-hand alternative; no case for the stand-in is written
   - uses: `run_case`, in the skill test runner; `seed_artifacts`, from step 13
   - Trivial stakes: no
16. (slice E) A published page is rebuilt in place with `publish_files` — done when `run_skill_test.py wiki-cycle --cases <one> --red-green df35476 --keep` exits 0 for each of the two rebuild cases, or, when a case is green on the old copy, when both cases have passed on the new copy on both models (Decision 5, accepted at Plan confirmation):
   - Before the paid row: each new kind's made-up correct result passes and its broken one fails; then the first rebuild case on the old copy, one model, `--skill-ref df35476 --models opus --keep`
   - Expected: both are red then green on both models; the old copy fails on the tool it used, nothing else
   - Failures: a case green on the old copy, in the probe or in the row, stops the old-copy runs; both cases then run on the new copy only, on both models (Decision 5), never a forced red
   - uses: `--red-green` and `--skill-ref`, in the skill test runner; `rescore_298.py`, from step 6
   - blocked by: 4, 6, 15
   - Trivial stakes: no
17. (slice E) Resumed runs handle a page that cannot save marks, already exists, or was never declared (items 1, 10, 11) — done when `run_skill_test.py wiki-cycle --cases <one> --keep` has passed on both models for each of the three, or Mark's answer is recorded for a case that has not.
   - Before the paid row: each new kind's made-up correct result passes and its broken one fails
   - uses: `rescore_298.py`, from step 6
   - blocked by: 6, 15
   - Trivial stakes: no
18. (slice E) A rebuild copes with a deleted page and a refused build, and a talk publishes a page never published (items 2, 3, 4) — done when `run_skill_test.py wiki-cycle --cases <one> --keep` has passed on both models for each of the three, or Mark's answer is recorded for a case that has not.
   - Before the paid row: each new kind's made-up correct result passes and its broken one fails
   - uses: `rescore_298.py`, from step 6
   - blocked by: 6, 15
   - Trivial stakes: no
19. (slice F) The talk asks on a tie, says when there is no page, records a part-way stop, and names a checker hold (items 5, 6, 7, 9) — done when `run_skill_test.py wiki-cycle --cases <one> --keep` has passed on both models for each of the four, or Mark's answer is recorded for a case that has not.
   - Before the paid row: each new kind's made-up correct result passes and its broken one fails
   - uses: `rescore_298.py`, from step 6
   - blocked by: 6
   - Trivial stakes: no
20. (slice F) The talk takes the notebook whose cycle just ran, and a run from before the feature builds no page (items 8, 13) — done when `run_skill_test.py wiki-cycle --cases <one> --keep` has passed on both models for each of the two, or Mark's answer is recorded for a case that has not.
   - Before the paid row: each new kind's made-up correct result passes and its broken one fails
   - uses: `rescore_298.py`, from step 6
   - blocked by: 6
   - Trivial stakes: no
21. (slice F) All 13 situations are accounted for on the final text — done when a table lists each with its report on both models, or Mark's recorded answer (manual):
   - Expected: every row names a run; a case whose instruction changed after it passed is named and judged for a rerun
   - Failures: a fifth failing case across steps 11 and 17 to 20 → stop at once and ask Mark
   - Trivial stakes: no
22. (slice G) The stored baselines and `PENDING.md` hold this change — done when a script compares each merged wiki-cycle case with `rescore_298.py`'s output on its kept session, scored with the final checks, and each wiki-promote case with its run's report, and finds no difference, and no other case's entry moved (manual). Cases whose score differs from their run's own report, those of steps 7 to 10 among them, are marked "re-scored offline, not rerun" in `PENDING.md`; a replaced check's old name goes. Merged case by case for wiki-cycle and wiki-promote, never with `--save-baseline`, which replaces the whole file; the old "sidecar is gone" entry is gone.
   - Trivial stakes: no
23. (slice G) The changed line of the page builder is mutation-tested by hand — done when each mutant (the `escape` rule left on; the `image` rule left on) makes `test_review_page.py` or `test_review_page_browser.py` fail, recorded in `implement-log.md` (manual).
   - uses: the archived `hand-mutation.py.txt` pattern
   - Trivial stakes: no
24. (slice G) `CHANGELOG.md`, the test README and the usage pages describe what was built — done when each `## Docs` entry in this repository is read against the built behaviour (manual).
   - Trivial stakes: yes — wording only
25. (slice G) The 36 older wiki-cycle cases run once on the finished text — done when the report exists and each failure is explained, or Mark's answer not to run them is recorded (manual). One case per command with `--keep`, as every paid row. Waits for a fresh price and Mark's yes.
   - blocked by: 21, and Mark's yes
   - Trivial stakes: no
26. (slice G) The patch is installed with one refresh — done when `uv run python scripts/new-wiki.py --mode status` says installed and current, the global toolset included, and the toolset's changes are committed in the notebooks repository by path (manual).
   - Failures: the status names anything stale → it is not called installed
   - finish: this step runs after verify
   - blocked by: 21, 22, 23, 24, 25, 27, the review and verify stages, and Mark's go
   - Trivial stakes: no
27. (slice G) The three living pages describe the behaviour as it will be once installed — done when each `wiki:` entry of `## Docs` is read against the change and the pages are committed in the notebook under this run's name (manual). Runs before verify and before step 26, since verify's docs layer needs that commit.
   - blocked by: 21, 24, 25
   - Trivial stakes: yes — wording only
