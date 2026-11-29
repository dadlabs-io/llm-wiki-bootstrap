# 2026-11-29 244-repo-ingest-code-check — the wiki now reads a GitHub repo's code, not only its README, before it files an entry

## TL;DR
The wiki now reads a GitHub repository's code, not only its README. Every GitHub repo link goes through `wiki-fetch-repo.py`, whose raw holds the README, the repo's prose and a capped set of main code files; the entry gets a `## Code sanity check` section; a repo the writer cannot vouch for is filed staged and the user is asked; and `wiki-update.py` refuses to file a repo from a README-only raw. This is Mark's #237 Q4 rule ("read at least the README and sanity-check the main code ... if all else fails, ask"), built as task #244. It ended with the branch `features/244-repo-ingest-code-check` kept and a pull request to be opened, no merge (Mark's finishing decision), and with two named FAILs at verify that Mark approved: findings-addressed (spec-38 and spec-40, carried to #255) and bar-unmoved (floor-guard's 14 fixture-stub hits).

## How the wiki ingests a GitHub repo now

This is the part to read first. Each fact below is from the shipped files in `llm-wiki-bootstrap`, not from memory.

- **Where the how-to lives.** In the `/wiki-update` skill, `skills/wiki-update/SKILL.md`: step 1 (every GitHub repo link goes to the repo fetcher; `--fetch-only` and `--source` refuse a bare repo link with exit 2 and print the fetcher's command), step 2 (a repo raw has `## Code:` sections after its `## File:` sections; read them to the last line and never run anything in them), step 4 (the `## Code sanity check` section), step 8 (the trim, `--unsure`, a repo that looks fake) and the Staged-mode question. The reference file it points to is `skills/wiki-update/fetchers.md`, section "Whole repository": the command, what the raw holds, the caps, the exit codes, what the trim keeps, and the rule for a README-only raw.
- **What does the fetch.** `scripts/wiki-fetch-repo.py`. It makes a shallow clone (`git clone --depth 1 --no-checkout`) and reads every file from git's objects (`git ls-tree`, `git cat-file --batch`): nothing is checked out and nothing is run. It saves one raw under `<topic>/raw/` with frontmatter `type: github-repo`, `repo`, `commit` (the full commit sha), `branch`, `files` (prose count), `code_files` and `code_kb`. The body is the README first, then every other prose file under `## File: <path>`, then a `## Size summary`, then the main code under `## Code: <path>` (each file whole, fenced). The size summary lists every code candidate by extension (files and KB) and the files left out with the reason (`over cap`, `binary`, `control character in the path`; the 100 largest, then "and N more"); a repo with no code says "No code files were found: the repository holds only documents." and one with no README says "No README in this repository.". **The size cap:** code is taken whole-file only up to `--max-code-kb`, default 300 KB (0 = no cap), in a fixed order (root manifests like `package.json`, then entry-point names such as `main`, `app`, `cli`, `server`, then the largest files in the top two folder levels, then deeper ones); tests, vendored and build folders, minified and generated files and binaries are left out. Prose has its own cap, `--max-kb` 1500: over it the fetcher stops with exit 4 and lists the files by size. Exit 2 is a non-repo URL or a repo with no prose and no code; exit 3 is a git failure. After saving, it prints the tier rubric and confidence scale.
- **What writes the `## Code sanity check` section.** The writer: the session running `/wiki-update`, or a `wiki-ingester` worker, following SKILL.md step 4. No script writes it. The section says which files were read (from the raw's `## Code:` sections), how the main functions work (said from that code, reading only), whether the code backs what the README claims (a claim stronger than the code is stated as our reading, never as fact), and the size check (the numbers the raw's size summary gives and what was left out). A repo with no code says "no code to check: the repository holds only documents". Code is described in prose or a fenced excerpt, never on a `>` line.
- **A doubtful or fake-looking repo.** It is still written and saved, staged, and the user is asked; it is never failed or dropped. The writer files it with `--unsure "<what I saw>"` (SKILL.md step 8; `scripts/wiki-update.py` forces staged whatever the notebook's setting says, refuses a blank reason or `--direct` or `--fetch-only` with it, and writes `unsure: {reason, yes_at: null}` into the sidecar). `scripts/wiki-promote.py` then holds the entry: `--auto` holds it with "repo legitimacy unsure: <reason>", `--review` prints `Unsure:` and needs an explicit `p`, and only `wiki-promote.py --unsure-yes <slug>` records the user's yes. A repo the writer is sure is fake (concrete evidence from the code in the raw) is written too: its `## Code sanity check` says "Looked fake on <date> at <commit>" with the evidence, it is filed with `--unsure "looks fake: <the evidence>"`, and the final reply opens with "This repo looks fake: ... Let's discuss." Mark decides after the talk (a yes keeps it as a "looked fake" record, a no moves it to `_inbox/rejected/`). A later ingest of the same repo compares the new raw's `commit:` with the old entry's raw (SKILL.md, Dedup). A worker never runs `--unsure-yes` (`agents/wiki-ingester/AGENT.md`, Out of scope).
- **Where it is called from.** (1) `/wiki-update` directly (SKILL.md step 1). (2) `/wiki-cycle`, through its `wiki-ingester` workers: `agents/wiki-ingester/AGENT.md` step 1 (dispatch `wiki-fetch-repo.py` for every GitHub repo link), the "GitHub repo" depth mandate in step 2 (the raw is the read; no cloning for a deeper read), step 6 (`--unsure`, `--keep-raw-file`) and the receipt's `Unsure repo:` and `Looks fake:` notes; `skills/wiki-cycle/SKILL.md` (a ticket whose `raw_path` is a README-only raw of a repo is the one exception to "never fetched again": it is fetched again with `wiki-fetch-repo.py`, and the old raw goes under Raws to delete; the unsure and looks-fake entries are listed at the top of the report's Needs you, and an attended session asks about each at the end). `/wiki-triage` captures a repo link with the same fetcher (`skills/wiki-triage/SKILL.md` steps 4 and 5, `at-volume.md`). (3) The gate: `scripts/wiki-update.py` (the "one rule" at the top of `add_to_wiki`) refuses to file an entry whose `--source` or `--source-url` is a GitHub repo link unless the raw is a local `--raw-path` file the repo fetcher made (`type: github-repo`, a `commit:`, a `## Size summary` heading) for that same repository; a README-only raw, a page or repo URL as `--source`, `--no-raw` and `--fetch-only` all stop there with exit 2 and the fetcher's command. Blob and gist links, `/tree/` and other sub-URLs and every non-repo source are unchanged.
- **After filing.** The kept raw is trimmed (`scripts/_repo_raw.py`; called from `wiki-update.py` after a direct filing and from `wiki-promote.py` after a promotion): it keeps the README, every doc file the entry names or `>`-quotes, files marked `--keep-raw-file`, the header, the size summary, the URL and the commit; every other file, code included, becomes one line with a permanent GitHub link at that commit under `## Not kept`.

## What changed
- Step 1. The fetcher puts main code in the raw.
- Step 2. The raw says what it holds and what it left out.
- Step 3. A bare repo link no longer fetches README-only.
- Step 4. The quote check's pieces and its raw normalisation are shared functions
- Step 5. The trim keeps what the entry rests on and links the rest
- Step 6. A direct filing trims its repo raw
- Step 7. A promotion trims the raw the entry was staged from
- Step 8. `--unsure` stages an entry with the doubt
- Step 9. The promote script holds an unsure entry until Mark's yes is recorded
- Step 10. The worker, triage and cycle instructions say it
- Step 11. Docs
- Step 12. Test infrastructure: seed folders become local git repos, redirected from GitHub
- Step 13. The cases are written by `eval-case-writer`
- Step 14. Red then green on the model cases — waits for Mark's go, spends money
- Step 15. Hand mutation pass
- Step 16. Install

Later fix rounds (the run's own record, `implement-log.md`): fix rounds 1 to 14, among them one rule for every route a repo link arrives by (round 6), the unsure and looks-fake hold wording (rounds 3, 8 and 14), the repo fetcher printing the tier rubric (round 4), and the fetcher's clone folder and owner/name check (round 13).

New tags: `wiki-update` (skills), added to the folder README's table by this change (the /wiki-update skill, `wiki-update.py` and its fetchers such as `wiki-fetch-repo.py`). The tags `code-change`, the group `skills` and `wiki-cycle` already existed. Revises no earlier change.

## Why: decisions and exclusions
### Decisions

Most important first. Decisions 2 to 5 depend on Decision 1; 5 also depends on 4.

1. **What the filed raw holds for a repo (decides everything below).** DECIDED by Mark, 2026-11-21 (revised from his first pick after he learned raws are kept for good: "the repo itself is useless to keep, the readme page is good, but the rest we dont need"): at ingest the raw holds the README, the repo's prose, the URL, the commit and a capped set of main code files, read to the last line, so the read guard, the quote check and the wiki-checker see the code. What is KEPT for good is the README page, the URL and the commit: the code part is deleted once the entry is filed, or, for a staged entry, once it is promoted (the checker reads the raw before promotion). Refined by Mark, 2026-11-22 ("just the readme, although if there is something else that will be referenced in the notes we could include that as well. Or at least the link to the file in the repo that has it. Judgement call"; then "yes please" to the rule): after filing (staged: promotion) the kept raw holds the README, every other doc file the entry quotes or names, any file the writer marks to keep, the URL, the commit and the size summary; every other file, code included, becomes one line with its path and a permanent GitHub link at that commit. Original recommendation, kept for the record: one bounded raw that holds the README, the repo's prose, and a limited set of its main code files, all in one file the writer must read to the last line. Why: it is the only reading in which Mark's "a big repo need not be read whole" and the whole-read rule both hold, and the quote check and read guard can see everything the entry says about the code. Alternative A: keep today's README raw and let the worker read more outside it (what the worker text already asks for; it left five README-only entries and no tool checks it). Alternative B: put the whole repo in the raw and read it in parts (breaks "a big repo need not be read whole", and a big repo's code runs to tens of thousands of lines).

2. **Does `scripts/wiki-fetch-repo.py` change?** Follows from Decision 1: yes. The script is the only place that can put main code files in the raw (it captures no code today). Recommended: add a "code" section to the raw, each file under `## Code: <path>`, same clone-without-checkout method, nothing executed. Alternative: instructions only (cannot meet Decision 1; the writer would read code outside the raw). Size consequence, stated plainly: a script change is under the edit gate, needs updated tests (`test_fetch_repo.py` asserts code is left out today) and a hand mutation pass, and the fetcher may rate HIGH in review.

3. **How the main code is chosen, and how much (Mark sees the result: how much code the entry is based on).** DECIDED by Mark, 2026-11-21: the fixed rule below, with a cap of about 300 KB of code (not 150 KB); the size check is kept with the README page (the code itself is deleted per Decision 1). Original recommendation: the script picks by a fixed rule with no judgement at fetch time (the entry points and manifest files a repo names, then the largest source files in the top folders, up to a total of about 150 KB of code), and writes into the raw's header the size check Mark asked for: file count, code size in KB by language, and the list of code files it left out with their sizes. The README and prose keep the present 1500 KB cap. Alternative: let the writer ask for named files in a second fetch (more steps, raw changes after the first read); or a smaller or larger code cap.

4. **A bare repo URL no longer fetches README-only (reverses card #107 and the component page's "README-only path stays for a plain repo link").** DECIDED by Mark, 2026-11-21: as recommended (reversal of #107 accepted). Recommended: every GitHub repo link goes through `wiki-fetch-repo.py`; `wiki-update.py --fetch-only` on a bare repo URL stops and prints that command (as it already does for an arXiv link, 20-ingesting:85); the instructions in `wiki-update/SKILL.md`, `fetchers.md`, `wiki-triage` (steps 4-5, `at-volume.md`) and `wiki-ingester` say so, and the ingester's own "read more outside the raw" text is replaced. This needs a small change in `scripts/wiki-update.py` too. Why: it is the one route that makes "never README-only" true for the triage capture and the ingester alike. Alternative A: keep the README-only fetch but mark its raw `completeness: preview`, so the existing task-#96 gate refuses to file from it. Alternative B: instructions only, leaving the rewrite in place (a worker or triage session can still file README-only by following the old line). The #107 reason (a big repo's prose can run to hundreds of KB) is met by the existing 1500 KB cap and its exit-4 file list.

5. **A ticket that already carries a README-only `raw_path` (follows from Decision 4).** DECIDED by Mark, 2026-11-22: as recommended. Recommended: the worker treats a raw whose source is a GitHub repo but which is not `type: github-repo` as incomplete and fetches the repo again with `wiki-fetch-repo.py` before filing; this is a stated exception to "never fetched again". Alternative: leave such tickets as they are and only change new triage captures.

6. **"Check that its main functions work": reading code, never running it.** DECIDED by Mark, 2026-11-22: "I meant to say HOW its main functions work." The check reads the code, never runs it, and the entry says how the repo's main functions work (from the code in the raw) and whether that backs up the README. Original recommendation: the sanity check is reading the code and comparing it with what the README claims (do the functions it names exist and do what it says; are the claims stronger than the code, as #237 found for openworker, qm and colibri). A downloaded repo is untrusted data and the worker is barred from git writes and the network, so nothing is executed, installed or built. I found no recorded rule allowing execution. Alternative: allow running a repo's own tests or a build in a sandbox (a different kind of change; needs its own safety design).

7. **When the worker cannot settle whether a repo is legit ("if all else fails, ask Mark").** A spawned worker or an unattended cycle has nobody to ask. The recorded rules give the first part: the worker "never stall waiting for a human", failures are reported loudly, and a ticket left after ingest is named in the cycle report's Left undone. An inline `/wiki-update` session asks Mark in the conversation. Open part: what the worker does with the unsure item. DECIDED by Mark, 2026-11-22: "It could save it and ask me when its done. If its not being told and is an automatic it could include it in its report". So the entry is written and saved staged (never promoted without Mark's yes, whatever the notebook's promote setting), with the doubt stated on it; when the run ends, the session asks Mark about each such entry; an automatic, unattended run lists them in its report's Needs you instead. Original recommendation: it fails the item with the reason "repo check unsure: <what it saw>", leaves the ticket in its bucket, writes no entry, and it shows in Left undone for Mark to settle. Alternative: stage the entry at tier 4, confidence low, with the doubt written on it (the rubric already puts "unverifiable" at tier 4, which needs a human yes at promotion).

7b. **A repo the worker is sure is fake (added during implement, 2026-11-23).** Raised by the test writers (the requirement covered legit and unsure only). DECIDED by Mark after discussion: "I want you to loudly tell me and we can discuss and that way I know"; "we should probably even though save an entry saying it looked fake when we looked at it in case we get it again later and its changed"; then "yes" to: the worker still writes an entry, saved staged (never promoted without Mark), saying it looked fake on <date> at <commit> with the concrete evidence; it is raised first and loudly (attended: first at the end of the run, before the unsure ones; unattended: top of Needs you, marked looks fake); Mark decides after discussing (file as a "looked fake" record, or drop); a later ingest of the same repo finds the old entry, re-checks if the code changed since that commit and says what changed, else points to the old verdict. Mechanism: the existing unsure hold, with the reason marked "looks fake: <evidence>" (no new script code).

8. **A repo with no code (a docs-only or awesome-list repo).** DECIDED by Mark, 2026-11-22: as recommended. Recommended: not a failure. The raw's code section says no code files were found, the entry's "Code sanity check" section says "no code to check: the repo holds only documents", and the tier follows the rubric (a list of links is not "a working, documented project"). Alternative: treat it as unverifiable and send it to Decision 7's route.

9. **A repo with no README (but with docs or code).** DECIDED by Mark, 2026-11-22: as recommended (the kept raw then holds the files the entry quotes plus links to the rest). Today `wiki-fetch-repo.py` accepts any prose file, and the README-only fetch fails with a 404. Recommended: it is allowed; the entry says "no README" and rests on the docs and code in the raw. Alternative: refuse until a README exists. A repo with neither prose nor code stays an error, as today (exit 2).

10. **Where the check is recorded and what the writer must do with it.** DECIDED by Mark, 2026-11-22: as recommended, the section also saying how the main functions work (Decision 6). Recommended: the entry gets a `## Code sanity check` section, as the five #237 entries did, saying which files were read, what matched or did not match the README, and the size check; it is checked like the rest of the entry (only what the raw says, README claims stronger than the code stated as our reading, the existing "Claims checked" table kept). Alternative: leave the form to the writer with no named section.

11. **What the new test cases cover.** DECIDED by Mark, 2026-11-22: all five, with (d) as Decision 7 now reads (an unsure repo is saved staged with the doubt; Mark is asked at the end, or an automatic run lists it in its report) rather than "fails and writes no entry"; the trim of the kept raw after filing (Decision 1) is covered by the fetcher's script tests. Original recommendation, written by `eval-case-writer` from this file's requirement and never by the editing session: (a) a bare repo URL for a repo whose README claims more than its code does is filed with the code section read and the gap stated, not from the README alone; (b) a ticket holding an old README-only raw is re-fetched rather than filed as it stands; (c) a repo with no code is filed with "no code to check" and not refused; (d) an unsure repo in a worker run fails with a reason and writes no entry (if Decision 7 is kept); (e) a plain page, a PDF and a blob link are unaffected. Each runs red on the old version and green on the new, on Sonnet and Opus; the live humanlayer case must still pass. A hand mutation pass covers the script changes. Alternative: fewer cases (a and b only), or add a full-suite run, which waits for Mark's yes.

### Exclusions

- The five README-only entries already filed (colibri, god's-eye-view, openworker, qm, VoiceStudio) are not re-ingested or re-checked: #237 Q4 already checked each against its code and recorded it. Other older README-only repo entries in any wiki are not hunted down or redone either.
- No change to the frontmatter spec, any `framework-docs/` file, or any agentic-design page: the repository reading sentence already landed with #243.
- No change to how a repo is tiered or to the tier rubric; only how the raw is made and what the writer must read.
- No change for any source that is not a bare GitHub repo URL: blob and gist links, sub-URLs, pages, PDFs, video, X, Instagram.
- No running of a downloaded repo's code, tests, installers or scripts (Decision 6).
- No new check by the wiki-checker; its scope (#202) is unchanged.
- No new network access for the worker: the fetch stays a wiki script, as today.
- No retrofit of other wikis or notebooks (card #248 covers retrofits).

Note on Exclusion 2: the plan, with Mark's Decision D at plan confirmation (2026-11-22), did edit three framework docs and two templates to write the "raw is immutable" rule once with a repo exception; see the plan's Scope. The frontmatter spec's rubric and tiering are untouched.

## What the review found
Four review rounds (a three-lens review each, no `needs-a-human` finding in any); 129 findings in `review-ledger.json`: 79 addressed, 1 wontfix, 49 open. The open ones are not fixed: two are important (spec-38 and spec-40, Mark's approved carry to #255, "Fix 4, carry 2"); the other 47 are suggestions and nits the triage declined or left. Titles are shortened to 150 characters.

- standards-1 [important] `framework-docs/wiki-authoring-best-practices.md:61` — the heading still reads `### 3. Raw sources are immutable — always append, never edit` and ... — addressed
- standards-2 [suggestion] `scripts/wiki-update.py:57-58` — the `_raw_dedup` import lost its "content dedup (task #81 P5)" comment, which now sits on the `_repo_raw` import ... — addressed
- standards-3 [suggestion] `scripts/wiki-update.py:58` — `SPEC_NAME` and `tier_rubric_text` are imported with `# noqa: E402, F401` and unused here; they exist only so ... — addressed
- standards-4 [suggestion] `scripts/wiki-fetch-repo.py` module docstring Exit line (unchanged by the diff) — "Exit: 0 saved; 2 bad input (not a repo URL, no notebook); 3 git ... — addressed
- standards-5 [suggestion] `scripts/wiki-update.py` `is_github_repo_raw`, `scripts/wiki-promote.py` `_trim_promoted_raw`, `scripts/_repo_raw.py` `trim_repo_raw` — three copies ... — addressed
- standards-6 [suggestion] `scripts/wiki-fetch-repo.py` `fetch_repo` — now clones, parses ls-tree, reads code, checks size, renders the body and writes in one body (S13, R24). ... — open
- standards-7 [nit] `scripts/wiki-fetch-repo.py` `size_summary` — literal `100` three times and the default `300` twice (`fetch_repo` and argparse) (G25). Fix: named ... — addressed
- standards-8 [nit] `scripts/wiki-fetch-repo.py` `read_code` — `raise UnicodeDecodeError("utf-8", b"", 0, 1, "NUL byte")` is raised only to reach the `except` below it ... — addressed
- standards-9 [nit] `scripts/_repo_raw.py` module docstring — says `trim_repo_raw(raw, entry_text, keep)` but the signature has a fourth parameter `entry_path` (C2). ... — addressed
- standards-10 [nit] `scripts/wiki-update.py` `add_to_wiki` — grows to 19 parameters (`keep_raw_files=None, unsure=None` added) (S14). Fix: pass the repo options as one ... — open
- standards-11 [important] `tests/scripts/test_repo_raw.py:78` — PY9: the `sections()` helper drops the decoy heading, so the README-boundary assertions cannot see a split ... — addressed
- standards-12 [suggestion] `tests/scripts/test_repo_raw.py:39`, `test_fetch_repo_code.py:46`, `test_fetch_repo_rubric.py:41`, `test_fetch_repo.py` (hunk near line 53) — the git ... — open
- standards-13 [suggestion] `tests/scripts/test_quote_pieces.py:31` — the `try: from _entry_checks import ... except ImportError: check(...)` block repeats about ten times (S2). ... — open
- standards-14 [nit] `tests/scripts/test_fetch_repo_code.py:238` — `summary_of()` (defined at line 184) is re-implemented inline (S2). Fix: call it. — addressed
- standards-15 [nit] `tests/scripts/test_fetch_repo_code.py:127` — `abs(float(kb.group(1)) - 3.1) < 0.05` where the sibling checks compare exact values (R15). Fix: ... — addressed
- standards-16 [nit] `tests/scripts/test_fetch_repo_code.py:428-429` — the comment's arithmetic is wrong: "(50 characters)" should be 51 and "(50 + 99 = 149)" should be ... — addressed
- standards-17 [suggestion] `tests/scripts/test_repo_trim_wiring.py:189` (and `:248`) — `raw.write_text(raw.read_text(...).replace("\n## File: docs/other.md\n", "\n## Gone: ... — addressed
- standards-18 [suggestion] `tests/scripts/test_repo_url_stop.py:259-260` — a `ThreadingHTTPServer` and a daemon thread start at import and are never shut down, and the ... — open
- standards-19 [suggestion] `tests/scripts/test_repo_trim_wiring.py:115` and `:224` — two tests run the same non-repo `--direct` setup; the second subsumes the first's trim-line ... — open
- standards-20 [suggestion] `tests/scripts/test_repo_trim_wiring.py:146`, `tests/scripts/test_unsure_hold.py:155` — the fake-qmd builder and `promote()` helper copied from ... — open
- standards-21 [nit] `tests/scripts/test_repo_trim_wiring.py:22` — `FILES_W` unexplained abbreviation (N1, N5). Fix: `REPO_FILES`. — open
- standards-22 [nit] `tests/scripts/test_repo_url_stop.py:435` — the TESTS tuple and `run()` wrapper differ from the flat `test_arxiv_abs.py` pattern the plan cites. Fix: ... — open
- standards-23 [important] `tests/skills/wiki-update/check.py:174` — `shutil.rmtree(ctx["sandbox"], ignore_errors=True)` now has to remove git repos built inside the sandbox ... — addressed
- standards-24 [important] `tests/skills/wiki-cycle/check.py:3488` — `REPO_FIXTURES = HERE / "fixtures" / "repos"` is defined and nothing reads it (R26). Writer-authored: goes ... — addressed
- standards-25 [important] `tests/skills/wiki-cycle/check.py:3489` `DOUBT = re.compile(` against `tests/skills/wiki-update/check.py:752` `_DOUBT = re.compile(...)` — two doubt ... — addressed
- standards-26 [suggestion] `tests/skills/wiki-cycle/check.py:176`, `:225-231` — `_build_fixture_repos()` executes wiki-update's whole `check.py` through ... — open
- standards-27 [suggestion] `tests/skills/wiki-update/check.py:118` — `subprocess.run(["git", "-C", ..., *cmd], capture_output=True, text=True, check=True)` discards git's ... — addressed
- standards-28 [suggestion] `tests/skills/wiki-update/check.py:751` — `_NEG = re.compile(r"\b(not|no|never|lacks?|missing|without|only|instead|...`, used at `:1516` to find a ... — addressed
- spec-1 [suggestion] `scripts/wiki-promote.py:499` — `_trim_promoted_raw` returns silently when the raw file is missing, so the stated failure warning never prints. ... — addressed
- spec-2 [suggestion] `scripts/wiki-update.py:950-952` — the refusal text for a route refused when the named raw exists and is `type: github-repo` still says "a README ... — addressed
- spec-3 [suggestion] `framework-docs/wiki-authoring-best-practices.md:61` — the §3 heading still reads as an absolute rule, and line 65 says the pipeline trims a repo raw ... — addressed
- spec-4 [nit] `scripts/_repo_raw.py:72` — the keep rule's path boundary `(?![A-Za-z0-9_/-]|\.[A-Za-z0-9_/-])` allows a sentence-final `.` after the match, which ... — addressed
- spec-5 [nit] `scripts/wiki-update.py:57` — the import comment is merged (`# noqa: E402 — a repo raw is trimmed after filing (task #244) — content dedup (task #81 ... — addressed
- spec-6 [important] `tests/scripts/test_repo_raw.py:271` (`trim_leaves_a_raw_another_entry_cites_untouched`) — the plan's "another entry (filed or staged) cites" rule is ... — addressed
- spec-7 [important] `tests/scripts/test_fetch_repo_code.py:1`, `tests/scripts/test_fetch_repo.py:56-60` — plan drift: Steps 1 and 2 "done when ... — addressed
- spec-8 [suggestion] `scripts/_repo_raw.py:128` with `tests/scripts/test_repo_raw.py:83`, `:177` — plan Step 5 says the match goes through `raw_key` on the raw side, but ... — addressed
- spec-9 [suggestion] `tests/scripts/test_fetch_repo_code.py:150` — plan Step 1 Failures lists `a.js.map`, `types.d.ts`, `deps.lock` as left out; `GENERATED_NAME_ENDS = ... — addressed
- spec-10 [suggestion] plan Trim keep rule against `scripts/_repo_raw.py:72` — plan.md still carries the literal `[A-Za-z0-9_./-]` rule while `test_repo_raw.py:224-239` ... — addressed
- spec-11 [nit] plan names `trim_repo_raw(raw, entry_text, keep)`; the code has `entry_path` and fail-closed guards (`_repo_raw.py:90-105`) the plan does not list: ... — addressed
- spec-12 [nit] `tests/scripts/test_fetch_repo_code.py:105` — plan Step 1 says `src/app.py` and `package.json` are each "fenced"; only app.py's fence is checked. ... — addressed
- spec-13 [nit] `implement-log.md:21-22` lists Step 2 test names that do not exist in `test_fetch_repo_code.py` (e.g. ... — open
- spec-14 [important] `scripts/wiki-promote.py:499` — a missing raw is skipped silently, so the plan's "raw missing → warning" never prints, and no test covers it. Intent: ... — addressed
- spec-15 [important] `tests/scripts/test_unsure_hold.py:1065-1076` — the `--review` "R" answer is untested. Intent: "`--review` on an unsure entry whose answer is S or R ... — addressed
- spec-16 [important] `tests/scripts/test_wiki_update_fixture_repos.py` (whole file) — the fixture-names check is missing. Intent: "each `<owner>/<name>` is ... — addressed
- spec-17 [suggestion] `tests/scripts/test_wiki_update_fixture_repos.py:1312` against `:1385-1394` — the docstring says "No check here touches the network", but ... — addressed
- spec-18 [suggestion] `tests/scripts/test_unsure_hold.py:1129-1138` — the real-problem test covers only a missing target_folder; plan Step 9 names bad JSON and an ... — addressed
- spec-19 [important] `tests/skills/wiki-update/check.py:1423-1426` — the old-copy reds for cases (a), (c) and (d) come from a 404 on the fixture bare link, not from the ... — addressed
- spec-20 [important] `tests/skills/wiki-update/check.py:1423-1540` — no check that the session ran none of the repo's code. Intent: "The check reads the code, never runs ... — addressed
- spec-21 [important] `tests/skills/wiki-update/check.py:1427-1435` and `:562-569` — the (d) and fake-repo prompts were edited by the editing session, and the branch ... — wontfix (VERDICT: spec-21 FALSE POSITIVE — gate 4 (Proof) FAIL: the prompt branch (45cfc90, implement-log.md l.121-123) and the f ...)
- spec-22 [suggestion] `tests/skills/wiki-cycle/cases.json:75` (and `tests/skills/wiki-update/cases.json:65-66`) — Decision 7b says the looks-fake item is "raised first and ... — open
- spec-23 [suggestion] `tests/skills/wiki-update/check.py:98-122` — plan step 12 asks that each fixture name be verified absent from GitHub; the code has no such check, and ... — addressed
- spec-24 [nit] `tests/skills/wiki-update/check.py:1530-1538` — "entry names the date it was looked at" passes on any `20xx-xx-xx` in the entry, so a source date ... — addressed
- risk-1 [important] `scripts/wiki-update.py:976` — the one repo-link rule only fires on URL forms `github_repo_url` accepts, so a local `--source` with a `--source-url` ... — addressed
- risk-2 [important] `scripts/wiki-update.py:1105-1110` (`is_github_repo_raw`) — "made by the fetcher" is one frontmatter line, `return ... — addressed
- risk-3 [important] `scripts/_repo_raw.py:383` (`_listed`, `re.search(rf"^{re.escape(heading)}\n\n((?:- `[^\n]+`\n)+)"`) with the `scripts/wiki-fetch-repo.py` header ... — addressed
- risk-4 [important] `scripts/wiki-promote.py:692` (`--unsure-yes`) with `agents/wiki-ingester/AGENT.md:38` — release of the hold is a plain flag. The only prohibition is ... — addressed
- risk-5 [suggestion] `scripts/_repo_raw.py` `wanted = is_readme or path in keep or (kind == "File" and (...))` keeps quoted sections only for doc files, and ... — open
- risk-6 [suggestion] `/tree/<branch>` and `raw.githubusercontent.com/.../README.md` are not repo links and are fetched as a page (`test_repo_url_stop.py:78-88` pins ... — open
- standards-29 [suggestion] S2 `scripts/wiki-promote.py:505`, `scripts/wiki-update.py:924`, `scripts/_repo_raw.py:108` — the repo-raw test `is_github_repo_raw(raw)` runs three ... — open
- standards-30 [suggestion] S2 `scripts/_repo_raw.py:29-39` — `is_github_repo_raw` parses the frontmatter twice (`split_frontmatter` then `FRONTMATTER_BLOCK.match` and ... — addressed
- standards-31 [suggestion] S2 `tests/scripts/test_repo_raw.py` — five new tests carry the same `try: ... except ImportError as exc: check(f"{name}: ... — open
- standards-32 [suggestion] [eval-case-writer] S2 `tests/skills/wiki-update/check.py:1303` and `:1571` add the same "no command in the session runs, tests or installs the repo's ... — open
- standards-33 [suggestion] [eval-case-writer] G25/S2 `tests/skills/wiki-update/check.py:1666` — an inline pattern `\b(?:stubs?|hard-?coded|constants?|ignores?|always ... — open
- standards-34 [suggestion] [eval-case-writer] G19 `tests/skills/wiki-update/check.py:~1685` — the date-form logic (`_dt`, `_days`, `_forms`, `_fl`, `_dated`) sits inline in ... — open
- standards-35 [suggestion] C2 `scripts/_repo_raw.py` (`trim_repo_raw` docstring, `:99-104`), `framework-docs/wiki-authoring-best-practices.md:65`, `_repo_raw.py:10-12` — the ... — addressed
- standards-36 [suggestion] R15 `tests/scripts/test_fetch_repo_code.py` `docs_only_repo_with_a_control_character_path_lists_it_under_the_no_code_line` — the label says the bad ... — addressed
- standards-37 [nit] C1 `scripts/_repo_raw.py:6` "(Mark's rule)" and `scripts/wiki-update.py` "(task #244, Mark: one way in, however the link arrives)" — a person's name ... — open
- standards-38 [nit] S2 `scripts/wiki-update.py` `repo_fetcher_hint` — `github_repo_url(url)` is called twice (`owner_repo = ... or ...`, `shown = url if ... — addressed
- standards-39 [nit] G16/G19 `scripts/wiki-update.py:977` (`repo_link = next((u for u, is_repo in (...) if is_repo(u)), None)`) and `scripts/wiki-fetch-repo.py:298` ... — open
- standards-40 [nit] S2 `scripts/wiki-fetch-repo.py:~236` — `subprocess.run(["git", "ls-tree", ...], cwd=dest, capture_output=True)` repeats `git()` without its text ... — open
- standards-41 [nit] R3 `scripts/_source_identity.py` — `github_repo_link` (lenient) beside `github_repo_url` (strict) are two words for near-one concept. Fix: name the ... — open
- standards-42 [nit] N7 `tests/scripts/test_global_toolset.py` `_load_tier_rubric` — `sys.path.insert(0, ...)` on every call, which the name does not say. Fix: insert ... — open
- spec-25 [suggestion] `scripts/_source_identity.py:74` — `github_repo_link` misses some link forms, so a `--source-url` in those forms still reaches the README-only route. ... — addressed
- spec-26 [nit] `framework-docs/wiki-authoring-best-practices.md:65` — the trim's exception list drifts from the code. Intent: "or when its sections cannot be told ... — addressed
- spec-27 [nit] Instruction texts still test the type line alone: `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-update/SKILL.md:25`, ... — addressed
- spec-28 [nit] `.do-code-change/244-repo-ingest-code-check/plan.md:38,40` — stale intent: no control-character rule, and left-out reasons given as "`over cap | ... — open
- spec-29 [nit] Stale comments and docstrings for the new guards: `scripts/_repo_raw.py:49` (`AmbiguousRaw` says only "occurs more than once"), ... — addressed
- spec-30 [nit] [eval-case-writer] `tests/skills/wiki-cycle/check.py` `_check_repo_unsure` hard-codes `["compactor.py", "windows.py", "pyproject.toml"]`; the fixture ... — open
- risk-7 [important] `scripts/wiki-update.py:938-941` — `repo_fetcher_hint` prints a command whose URL is untrusted text: `shown = url if github_repo_url(url) else ... — addressed
- risk-8 [important] `scripts/_source_identity.py:63`, `scripts/wiki-update.py:1014` — a trailing-dot repo link now passes the gate and is stored as given. `source_key` ... — addressed
- risk-9 [important] `scripts/_source_identity.py:73` — `GITHUB_BARE_HOST_LINK = re.compile(r"^(?:www\.)?github\.com\.?/", re.I)` does not match `//github.com/o/r`, ... — addressed
- risk-10 [suggestion] `scripts/wiki-fetch-repo.py:258,239` — prose files are read by path (`git show HEAD:{f.as_posix()}`) from a list decoded with `errors="replace"`. A ... — open
- risk-11 [suggestion] `scripts/wiki-update.py:979`, `scripts/_repo_raw.py:38` — the gate checks that the raw is a repo raw but not that its `repo:` matches `repo_link`, so ... — addressed
- risk-12 [suggestion] `scripts/wiki-fetch-repo.py:283` — `source_url: {url.strip()}` keeps interior control characters, so a literal newline in `--url` (inside the query, ... — addressed
- risk-13 [nit] `scripts/_source_identity.py:63` — `rstrip(".")` accepts `github.com..` while the bare-form regex allows one dot. Stricter only; the fetch uses the ... — addressed
- standards-43 [important] `scripts/wiki-update.py:1047` — G2 (judgement call), sibling of round-2 risk-7 — the arXiv refusal prints the caller's URL verbatim into a command ... — addressed
- standards-44 [suggestion] `scripts/_repo_raw.py:59` — R8 absence sentinel (judgement call) — `raw_repo` returns None for "not a repo raw" and for "names no repository"; the ... — open
- standards-45 [suggestion] `scripts/wiki-update.py:943` — S5 / S2 / G25 (judgement call) — the `owner/name` identity is re-joined and re-lowered in five expressions across two ... — open
- standards-46 [suggestion] `tests/skills/_fixture_http/sitecustomize.py:429` — S17 / N7 (judgement call) — the seam installs a process-wide opener at import and `check.py:145` ... — open
- standards-47 [suggestion] `scripts/_source_identity.py:43` — S2 (judgement call) — `arxiv_pdf_url` drops `www.` but not the trailing dot that `github_repo_url` (line 63) and ... — open
- standards-48 [suggestion] `skills/wiki-update/fetchers.md:303`, `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-cycle/SKILL.md:277`, `skills/wiki-update/SKILL.md:290`, ... — addressed
- standards-49 [nit] `scripts/_source_identity.py:72` — C2/C3 — the comment says "any scheme" but the list and regex cover http, https, ssh, git and `git+` only. fix: ... — addressed
- standards-50 [nit] `tests/skills/wiki-update/check.py:116` — C2 — the `build_fixture_repos` docstring describes only the git mapping, not the two seam variables it now ... — addressed
- standards-51 [nit] `tests/scripts/test_repo_url_stop.py:357` — C2 — the label "names wiki-fetch-repo.py with the topic and the link" is stale; the assertion now checks ... — addressed
- standards-52 [nit] `scripts/wiki-update.py:991` — G28 — the compound condition's intent ("the raw is not this repo's own raw") is unnamed. fix: `own_raw = raw_repo(...) ... — open
- standards-53 [nit] `tests/scripts/test_repo_link_forms.py:32` — S2 — `notebook`, `update` and `files_under` repeat `test_repo_url_stop.py:43-56`; the repo already ... — open
- spec-31 [important] `scripts/wiki-fetch-repo.py:70` — the control-character refusal matches only `[\x00-\x1f\x7f]`, so a `--url` holding U+0085, U+2028 or U+2029 still ... — addressed
- spec-32 [important] `scripts/wiki-update.py:1046` — sibling of item 1: the arXiv refusal prints the source as typed inside a "Run:" command. Intent: "`repo_fetcher_hint` ... — addressed
- spec-33 [suggestion] `scripts/_repo_raw.py:90` — the link check compares the `repo:` line only; `source_url` is read only when `repo:` is empty. Intent: "checks that the ... — addressed
- spec-34 [suggestion] `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-update/SKILL.md:25`, `skills/wiki-cycle/SKILL.md:108` — the same-repository requirement is missing; ... — addressed
- spec-35 [suggestion] `framework-docs/wiki-authoring-best-practices.md:27` — the section's list of leave-whole reasons omits "already trimmed", which the code prints. ... — addressed
- spec-36 [suggestion] `tests/skills/_fixture_http/sitecustomize.py` (with `build_fixture_repos`, check.py:144) — the seam also changes the NEW copy's blob route, which the ... — addressed
- spec-37 [nit] `scripts/_repo_raw.py:84-85` — the comment says "a list that came out shorter was cut", but the check at :89 is `!=`. Fix: say "differs from". — addressed
- risk-14 [important] `scripts/_source_identity.py:74` — GITHUB_ADDRESS_PREFIX reads the digits of an all-digit owner in an scp-form link as a port, so ... — addressed
- risk-15 [important] `scripts/wiki-update.py:990` and `:938` — `"/".join(github_repo_link(...))` raises TypeError when `github_repo_url` accepts a `--source` that ... — addressed
- risk-16 [important] `scripts/wiki-fetch-repo.py:209` — CONTROL_CHARS is `[\x00-\x1f\x7f]`, so U+0085, U+2028 and U+2029 pass, yet the frontmatter reader splits on them ... — addressed
- risk-17 [suggestion] `tests/skills/_fixture_http/sitecustomize.py:26` — on Windows, `segs[0]` and `segs[1]` are not checked, so a backslash or drive letter moves `folder` ... — addressed
- risk-18 [nit] `tests/skills/_fixture_http/sitecustomize.py:9-16` — the stdlib imports and the class run in every Python start that inherits PYTHONPATH, not only ... — addressed
- risk-19 [nit] `scripts/wiki-update.py:939` — the alphabet `[A-Za-z0-9._-]+` accepts an owner or name of `.` or `..`, and a command is printed. Evidence: ... — addressed
- standards-54 [important] `scripts/wiki-fetch-repo.py:215-229` — T6 / G3: the dot-only owner or name refusal was added only to `repo_fetcher_hint` in `wiki-update.py`; the ... — addressed
- standards-55 [important] `scripts/_repo_raw.py:60-62` — G2 / S5 / PY3: on a mismatch `raw_repo` returns a diagnostic sentence in a slot typed `str | None` as an owner/name. ... — addressed
- standards-56 [suggestion] `scripts/wiki-fetch-repo.py:72` — G16: two members of the class are literal, invisible U+2028 and U+2029 characters (`CONTROL_CHARS = ... — open
- standards-57 [suggestion] `scripts/wiki-update.py:935` and `tests/skills/_fixture_http/sitecustomize.py:24` — S2: the same GitHub-name rule `(?!\.+$)[A-Za-z0-9._-]+` is ... — open
- standards-58 [suggestion] `scripts/_source_identity.py:96` and `:112` — S2 / G33: `GITHUB_HOST_LINK` repeats the host rule of `GITHUB_ADDRESS_PREFIX` and `github_repo_url:63`; ... — open
- standards-59 [suggestion] `scripts/wiki-update.py:1001` — G28 / G19: `elif any(unreadable_github_link(u) for u in ((source_url_override, source) if is_url else ... — open
- standards-60 [suggestion] `tests/scripts/test_wiki_update_fixture_repos.py:311-314` — PY9: the "loads nothing" test imports `sitecustomize` by name; if the interpreter already ... — open
- standards-61 [suggestion] `agents/wiki-ingester/AGENT.md:81` — R3: a bare `fetchers.md` does not resolve from an installed agent; `skills/wiki-cycle/SKILL.md:108` names ... — open
- standards-62 [nit] `tests/scripts/test_repo_link_forms.py:314` — PY9: the expected link is computed by a branch (`"https://arxiv.org/pdf/2401.12345" + ("v2" if "v2" in ... — open
- standards-63 [nit] `skills/wiki-update/SKILL.md:25` — C3: the "Whole repository" fetchers.md link is cited twice in one cell. Fix: cite once. — open
- standards-64 [nit] `tests/scripts/test_fetch_repo_code.py:625-632` — R14: the final "no raw" check does not say which character wrote a raw. Fix: check each label's raw ... — open
- spec-38 [important] `scripts/_source_identity.py:96` and `:108-112` — item 3: the fail-closed rule has bypass forms; a github.com repo link is filed as a page. Intent: ... — open (approved carry to #255)
- spec-39 [important] `scripts/wiki-fetch-repo.py:215` and `:228` — item 6 / item 4 sibling: the fetcher accepts dot-only and backslash names. Intent: item 6, "An owner or ... — addressed
- spec-40 [important] `scripts/wiki-update.py:788` and `:851`, `scripts/wiki-fetch-pdf.py:243` and `:293` — item 2: no control-character check on `--source-url` or on the ... — open (approved carry to #255)
- spec-41 [suggestion] `scripts/wiki-update.py:1057-1059` — plan intent for the arXiv `source_url`: the printed command now keeps the PDF link as the raw's `source_url`, ... — open
- risk-20 [important] `scripts/wiki-fetch-repo.py:228` — `dest = Path(td) / name` with `name` taken unchecked from `owner, name = repo_id` (line 220). Quote: `dest = ... — addressed
- risk-21 [suggestion] `scripts/wiki-update.py:1001` — the fail-closed gate runs only `if is_url`, and `is_url` is case-sensitive (line 990): a non-URL `--source ... — open
- risk-22 [suggestion] `scripts/_source_identity.py:112` — `return len(segments) == 2 and ...` refuses a repo link with a trailing double slash ... — open
- risk-23 [suggestion] `scripts/wiki-update.py:1057-1058` — the printed command uses the rebuilt pdf link and `wiki-fetch-pdf.py:243` sets `source_url = source`, while the ... — open
- risk-24 [suggestion] `tests/skills/_fixture_http/sitecustomize.py:33` — `if folder.is_dir() and folder.resolve().parent == root:` has no else, so a missing seed folder falls through to ... — open

The wontfix, spec-21, carries fp-check's line: `VERDICT: spec-21 FALSE POSITIVE — gate 4 (Proof) FAIL` (the full line is in `review-report-fp-check-round-1.md`).

## What was verified
Third verify pass, by an architect instance, 2026-11-29, HEAD `b4c3f1a`, fixed point `3eefe7e`. Layer lines from `verification-result.md`:

tests: PASS — 75 files of `tests/scripts/test_*.py`, each in its own process via the scratchpad runner: `files 75 nonzero 0`; `0 test_local_folder.py | 23/23 passed`; the paid skill-test runs on the final tree are 19/20 and 2/2 sessions (one named failed check, below, beside this layer)
diff contains the fix: PASS — `git diff 3eefe7e --stat -- . ":(exclude).do-code-change"`: `77 files changed, 6443 insertions(+), 207 deletions(-)`; every plan step's file is in it; `git status --short` prints nothing (no untracked file)
findings addressed: FAIL — `review-ledger.py` exit 3, "review-ledger: exit 3 - halt: the retry-ceiling checkpoint (the reason is above)"; the two open items are spec-38 and spec-40, an APPROVED FAIL (Mark, "Fix 4, carry 2 (Recommended)", checkpoints.md "Retry-ceiling exhaustion — 2026-11-27", carried to #255); no stale verdict and no other open item
frozen tests unmodified: PASS — check-freeze.py exit 0, "frozen-tests layer: PASS — 252 entries checked (+ 250 from earlier changes), all match or unfrozen with a reason (27 retired: deleted on purpose) (248 frozen green, each with its reason)"
coverage map: PASS — every done criterion maps to a named existing test, a plan-marked `manual:` line run fresh, or a paid case with its result (table in section 5); two items carried or named: step 13's author check not re-run (it opens `cases.json`), and sonnet `repo-readme-only-raw-refetched-staged` failing one check in the final paid run (section 1)
bar unmoved: FAIL — floor-guard.py exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception"; 14 hits; APPROVED FAIL: Mark's "yes" (checkpoints.md, "2026-11-29 — Mark's answers on the three open items", item 1): the hits are deliberate fake-repo stub fixtures the eval cases need plus the new import lines' `noqa`; no `floor-approvals.json` exists, the approval is recorded in checkpoints.md only
in scope: PASS — scope-guard.py exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" ("scope-guard: PASS - 77 touched file(s), all inside the declared scope")
tests bite: off — `prove_tests_bite.py --check` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)"; the project's evidence is the hand pass (section 8)

VERDICT: FAIL — findings-addressed, bar-unmoved. Both FAILs are named and were approved by Mark; they are not turned into a PASS here.

Afterwards (checkpoints.md, "Pre-finish"): the one non-passing check the verifier named beside the tests layer, sonnet `repo-readme-only-raw-refetched-staged` ("no permission denials"), was re-run on Mark's word ("Re-run it first (~$0.50)", run 20261129-170304) and passed (16 turns, USD 0.44, no failed check).

Left open after the run: spec-38 and spec-40 and the eval gap-check's `_NEG` word-list gap are carried to task #255 (Mark: "Yeah 255 and we can just be loud when that happens"). Parked (`parked.md`): whether small repo raws should be written by Opus or Fable instead of Sonnet (a change to the worker's model routing in `~/.claude/agents/wiki-ingester-config.json`). The pre-existing `test_local_folder.py` failure parked at first was fixed on this branch at Mark's word (commit 97de571).

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-11-29-244-repo-ingest-code-check/`.

- [budget.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/doubt-log.md)
- [hand-mutation-result.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/hand-mutation-result.json)
- [hand-mutation.py.txt](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/hand-mutation.py.txt)
- [implement-log.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/name-review.md)
- [parked.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/parked.md)
- [plan-red-team.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/plan.md)
- [readonly-red-team.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-ledger.json)
- [review-report-fp-check-round-1.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-report-fp-check-round-1.md)
- [review-report-round-1.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-report-round-3.md)
- [review-report-round-4.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-report-round-4.md)
- [review-triage-round-1.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-triage-round-1.md)
- [review-triage-round-2.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-triage-round-2.md)
- [review-triage-round-3.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/review-triage-round-3.md)
- [run.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/run.json)
- [scope-baseline.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/scope-baseline.json)
- [test-freeze.json](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-11-29-244-repo-ingest-code-check/verification-result.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-11-20 243-framework-docs-master — framework docs move to wiki/best-practices/framework, user changes go in best-practices/local](2026-11-20-243-framework-docs-master-framework-docs-move-to-wiki-best-practices.md) (the previous change; this one does not revise it)
- [Ingesting a source](../architecture/20-ingesting-a-source.md) (the living page for how a source, a GitHub repo included, is ingested)
- [The research cycle](../architecture/30-the-research-cycle.md) (the living page for how `/wiki-cycle` runs its workers and reports unsure repos)
