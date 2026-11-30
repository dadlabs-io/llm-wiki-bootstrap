# Plan — 255-repo-link-gaps

Classification: **vertical slice**. Three small features, each built as increments that work end to end through the script and its test: odd spellings of a GitHub repo link are read as the repo link (steps 1-6), a control character in a link is refused where it would be written into a file (steps 7-13), and the wiki-update gap check knows three more gap words (steps 14-15). It is not a wide refactor: no shared name or interface changes across the code base; the one migrate step (7) moves the repo fetcher onto a helper the other writers then share.

Fixed point: HEAD when implement starts (`scope-baseline.json` is captured there). Mutation is **on demand** in this repo (`.claude/do-code-change.json`, signed Mark 2026-11-20): a change that edits a file under `scripts/` gets a hand mutation pass on its changed lines after the last step's green (step 16); no engine run. No `speed` entry, no `step_gates`, no `CONSTRAINTS.md` (floor only).

## Problem Statement

Three gaps #244 carried here. (1) A GitHub repo link written oddly (`https://github.com\o\r`, `https:github.com/o/r`, `https:/github.com/o/r`, `https://github.com/./o/r`, `https://github.com/o/r//`, an upper-case scheme or a non-URL `--source`) is not read as the repo link, so it passes the fail-closed rule as a page (or, for `demo//`, is falsely refused). (2) Only the repo fetcher refuses a link holding a line break or a C1 control character; `wiki-update.py` and the PDF, page, YouTube, Drive and Gmail writers put such a link into frontmatter, where the entry reader (`splitlines()`) turns U+0085, U+2028 or U+2029 into an extra frontmatter line. (3) The wiki-update test's gap check (`_NEG`) fails a correct `## Code sanity check` that says "absent", "unlike" or "overstates".

## Solution

(1) One normaliser, `tidy_github_link`, applied at the one repo-link gate of `wiki-update.py` to `--source-url` and to `--source` (an existing local file excepted); every later decision (repo link, known page, unreadable) reads the tidied text with the functions that exist today. Obvious mistakes are tidied; a `..` segment, an empty segment inside a two-segment path and whitespace in the path are not obvious and are refused loudly as unreadable. A link that tidies to a repo gets the existing repo refusal (or, filed from the fetcher's raw, the canonical `https://github.com/<owner>/<name>` stored); one that is only a page keeps today's route. (2) The repo fetcher's character class and sentence move into the identity module as shared helpers; `wiki-update.py`, the PDF, page, YouTube, Drive and Gmail writers each check the link they write, before they fetch or write, with the same sentence naming the flag. (3) The `_NEG` word list gains `absent`, `unlike` and `overstat\w*` (not `only`), written by `eval-case-writer`, saved unchanged, proved by a free replay and the paid red-then-green run Mark chose.

## Implementation Decisions

Pinned here because a tier-down implementer would otherwise invent them. Names of functions and behaviours only: where the code lives is in the steps.

**`tidy_github_link(url) -> str`** (new, identity module). Pure; never raises; `None` or an empty string gives `""`. It changes a link only when, after the repairs below, it is a github.com host link by the existing `GITHUB_HOST_LINK`; every other input is returned exactly as given (a Windows path, another host, a backslash in another host's link). It does these, in this order, on a working copy:
1. strip surrounding white space;
2. split off the query and fragment at the first `?` or `#` and leave them untouched; in the rest (the head, scheme included), read `\` as `/`, **before** the scheme repair, so `https:\\github.com\o\r` and `https:\github.com/o/r` reach the repair as `https://github.com/o/r` and `https:/github.com/o/r`;
3. repair the scheme on the head: `http` or `https` in any case, followed by none, one or two slashes and then a github.com host (optionally `www.`, a user and a trailing dot), becomes lower-case `http://` or `https://` (three or more slashes, whether typed or made by step 2, are not repaired);
4. after the host: drop trailing empty segments (every trailing `/`), then drop each `.` segment that is followed by another segment. A final `.` is kept **only when it is the owner or the name segment** (at most one segment stands before it once the earlier dot segments are dropped): it is then an owner or repo name of only dots, and `GITHUB_NAME` already refuses it (frozen test `owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command` expects exit 2 for `https://github.com/example/.`). A final `.` after the repo name (a third segment, e.g. `https://github.com/o/r/.`) is dropped, so the link reads as the repo link. Leading and interior empty segments are never touched; `..` is never touched.

A consequence shown to Mark (Risks): `https://github.com/./demo`, refused today by the name rule, now has its `.` dropped (it is followed by another segment) and reads as the owner page `https://github.com/demo`, a page filed as typed. A test pins it (step 2).

| input | tidied |
|---|---|
| `https://github.com\o\r`, `https:\\github.com\o\r`, `https:\github.com/o/r`, `https:github.com/o/r`, `https:/github.com/o/r`, `HTTPS://github.com/o/r`, `https://github.com/o\r` | `https://github.com/o/r` |
| `https://github.com/./o/r`, `https://github.com/o/./r` | `https://github.com/o/r` |
| `https://github.com/o/r//` | `https://github.com/o/r` |
| `https://github.com/o/r/.`, `https://github.com/o/r/./` | `https://github.com/o/r` (a final `.` after the repo name is dropped) |
| `https://github.com/./demo` | `https://github.com/demo` (an owner page; filed as typed) |
| `github.com\o\r` | `github.com/o/r` |
| `https://github.com/o/r?x=a\b#f\g` | unchanged (tail untouched) |
| `https://github.com/example/.`, `https://github.com/example/./` | `…/example/.` (final `.` is the name segment, kept; the second also loses its trailing slash) |
| `https://github.com//o/r`, `https://github.com/o//r`, `https://github.com/o/../r`, `https://github.com o/r`, `https:///github.com/o/r` | unchanged |
| `https://example.com\a\b`, `C:\notes\github.com\x`, `""`, `None` | unchanged / `""` |

**`unreadable_github_link` gains two refusals** and nothing else changes in it: a `..` segment anywhere in the path of a github.com host link is unreadable (the owner/name case `…/example/..` is still read first by `github_repo_link` and gets its existing refusal), and white space anywhere in the path of a github.com host link (the path being what stands before any `?` or `#`) is unreadable: directly after the host (`https://github.com o/r`) or further in (`https://github.com/example/demo/x y`). Both are new case-insensitive patterns; the host pattern `GITHUB_HOST_LINK` is not changed. An interior empty segment in a path of three or more segments (`https://github.com/example/demo//x`) keeps today's behaviour (a page, filed as typed); whether to refuse it is Decisions needed 7. Segment counting stays: empties dropped, refuse only when exactly two remain and the owner is not reserved, so `https://github.com//ORGS/x` stays a page-shaped `False` (frozen table) and `https://github.com//example/demo` stays refused.

**`github_repo_link`, `github_repo_url`, `GITHUB_HOST_LINK`, `source_key` and `repo_fetcher_hint` are not changed.** Only the `add_to_wiki` gate calls the normaliser, so `_repo_raw.py`'s and `wiki-promote.py`'s reads of a stored (already canonical) `source_url` are out of reach.

**The gate** reads `gate_url = tidy(--source-url)` and `gate_source = None if --source names an existing local file else tidy(--source)`. The repo test is `github_repo_link(gate_url)` then `github_repo_link(gate_source)` (the lenient reader for both, since a `--source` that names an existing local file has already been set aside as `None`; today `--source` uses the strict `github_repo_url`). A repo link read from `gate_source` is refused outright: the only route in for a repo is a local `--source` summary plus `--source-url` and a fetcher-made `--raw-path`, so a `--source` that is not a file but reads as a repo link (`HTTPS://github.com/o/r`, `https:github.com/o/r`, `github.com/o/r`, `github.com\o\r`) gets exit 2 with the canonical command whether or not a `--raw-path` is given. The refusal condition keeps its other clauses (`--fetch-only`, `--no-raw`, no `--raw-path`, a raw of another repository or none). The unreadable test runs on both values, for `--source` whatever its scheme or case (Decision 3). `names_existing_file(text)` is a small new function in the filing script: it is the `Path(text).expanduser().exists()` test the local-file branch of `acquire_source` makes, and it returns False, never raises, for text the operating system cannot take as a name (`OSError`, `ValueError`). A page link keeps today's route and is stored as typed; only a repo link is replaced by the canonical form, as today (Decision 8).

**The control-character helpers** (identity module): `CONTROL_CHARS`, the repo fetcher's class (the C0 controls, DEL, the C1 controls, U+2028, U+2029) written by code point, never as literal invisible characters (this closes the open finding standards-56 as a by-product); `control_char_problem(value, label) -> str | None`, which strips the value first (the fetcher's frozen check treats surrounding white space as the user's paste, not a control character) and returns the one sentence `"<label> holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"` or `None`; and `escape_controls(text)`, the fetcher's escaper moved. The sentence has one source: the helper. Each caller adds its own prefix (`ERROR: `, `Refusing: `, the page fetcher's `error: `), and the repo fetcher passes the label `the URL` so its message stays byte-identical. **Each writer writes the stripped value** it checked (a trailing U+2028 would otherwise be written as a blank line inside frontmatter). Only URLs are written stripped: in `wiki-fetch-pdf.py` (and any writer taking a local path, the filing script's `--source` path included) a path is checked for control characters but not rewritten by the strip; it is used as given (`os.path.exists` and the `file://` form), so a path whose only odd character is a trailing newline passes the check and fails later as a missing file.

**Where each check sits** (refusals that print a rebuilt link win, then the control check runs before the first fetch, read of a raw or write):
- filing script: after the GitHub gate and after the arXiv refusal, before `raw_for_source` and `acquire_source`. A link holding a line break that is a repo link or an arXiv link keeps its rebuilt-command refusal (frozen tests `printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link` and `arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed`). Dedup runs earlier and only compares text; if it matches an entry it skips with exit 0 and writes nothing. It checks `--source-url` and `--source` as given (a local path too, since `file://<path>` is what is written as `source_url`); exit 2, nothing written, `Refusing: ` prefix.
- PDF fetcher: first thing in `fetch_pdf`, on `source` (URL or path, both end in `source_url`), exit 2; the script returns 1 for every error today, so wherever its docstring lists exit codes, 2 is added.
- page fetcher: first thing in `run`, on `args.url`, before the fetch slot is taken and before the `Fetching` line (Instagram posts go through the same `args.url`), exit 2.
- YouTube fetcher: first thing in `fetch_to_raw`, before `download_transcript` and so before the 429 fallback into `wiki-transcribe.py`, exit 2.
- Drive: first thing in `save_file_raw`, on `item["url"]`; it raises `RuntimeError(problem)`, which `queue_drive_files` already turns into a skipped item, a counted failure and a printed line. That line prints `item['file']`, which may itself hold the character: it is printed through `escape_controls`. Decision 2 (skip, loud, carry on) is met by the existing mechanism; nothing else of the batch changes.
- Gmail: the check is needed, since `q()` (`json.dumps(..., ensure_ascii=False)`) escapes `\n`, `\r`, `\t` and every other C0 control, but writes U+0085, U+2028, U+2029 and DEL raw (probed). It sits in `cmd_queue` before `_raw_for` for a candidate of kind `email`; how a bad candidate is handled is Decisions needed 2.

**Imports.** Where a script already imports from the identity module (filing script, repo fetcher, PDF fetcher, Drive fetcher) the names are added to that line. The page, YouTube and Gmail fetchers get one new import line each, in the style of their own imports (`# noqa: E402` after the `sys.path` insert); see Decisions needed 3.

**Test names** carry no `and` segment (`check-freeze.py freeze` refuses one). New tests go in new files; no frozen test file is edited (appending to one changes its `test+module` hash for every frozen test in it).

## Testing Decisions

Seams, proposed here and confirmed at Plan confirmation:
- The tidy and unreadable functions: called directly (pure text → text) in a new `tests/scripts/test_repo_link_tidy.py`, and the gate through `wiki-update.py` as a subprocess on a scratch notebook with a dead proxy, exactly as `test_repo_link_forms.py` does (its `update`, `file_with_link` and `write_repo_raw` shape, copied into the new file, not imported from a frozen one).
- The control helpers: called directly in a new `tests/scripts/test_source_link_control_chars.py`. Each writer through the seam its neighbouring test uses: the filing script as a subprocess (nothing fetched shows as no `Fetching:` line in its output); the PDF fetcher through `fetch_pdf` in-process (module load, as `test_fetch_pdf_columns.py` does) with a recording fake `download_pdf`; the page fetcher through its `main(argv)` (the check fires before Chromium); the YouTube fetcher through `fetch_to_raw` with a fake `download_transcript` that records its calls and the url it was given; Drive through `queue_drive_files` with a fake service copied from `test_drive_files.py` (that file runs its whole suite at import, so it is never imported); Gmail through `cmd_queue` over a run folder holding a step file written directly (one approved `email` candidate whose url holds U+2028, one clean).
- The gap check: a free replay (a scratchpad script that only reads `check.py` and `tests/skills/.results/`) and the paid run through `run_skill_test.py`.
- **Named trade-off, no model case.** `tests/skills/README.md` asks for red-then-green model cases on a behavioural change to a script a skill calls. These refusals are deterministic and a model never types a malformed link (links reach it from fetcher printouts); requirements.md's Decision 10 and Exclusions settle script tests only and one paid run (Decision 6). A `tests/skills/PENDING.md` row (step 17) tells the next full run to look.
- A Windows path with a drive letter, a path in a folder named `github.com` and a local file named like a link are inputs the tests must include (they are the false positives a normaliser can make).

manual: step 14 — `check.py`'s `_NEG` and `_GAP_WORDS` text equals the writer's returned text byte for byte (exact-text check, pasted in `implement-log.md`); the free replay's output pasted beside it: the writer's must-accept sentences accepted, must-reject rejected, and every flip over the saved sessions listed with its sentence
manual: step 15 — the run's `report.md` path, per case per model verdict and the exit code (read, not the report's wording), cost reported to Mark before the next case; any failed check classified (false fail of the check, or a model miss)
manual: step 16 — `hand-mutation-result.json`: every mutant killed, or each survivor explained in `implement-log.md`; re-run after any fix round that touches `scripts/`
manual: step 17 — each doc line read against the code it describes (the docs have no test); the greps pasted in `implement-log.md`
manual: step 18 — `--mode status` output saying installed and current, global toolset included, pasted in `checkpoints.md`

## Out of Scope

- The repo fetcher's own link reading (it already fails closed on an odd spelling); no change to how a clean repo link is routed, tiered or fetched, the trim, `--unsure`, or anything else #244 built.
- `wiki-transcribe.py` (`--url` of a speech source writes `source_url:` unchecked), `wiki-list-add.py`, `wiki-dequeue.py`, the queue and triage tools, and the Drive "entries" path (links read out of a text file are queued through `wiki-list-add.py`): not in the card or the requirements. The YouTube fetcher's check runs before it falls back to `wiki-transcribe.py`, so that route is covered; a direct run of the transcriber is a candidate follow-up.
- A page link written oddly stays a page and is fetched or stored as typed (a blob link with backslashes is not repaired); `https:///github.com/o/r` (three slashes), credentials in a URL, `raw.githubusercontent.com`, `NOT_REPO_OWNERS`, arXiv's printed command (spec-41, risk-23), the fixture seam's fall-through (risk-24): open #244 findings not named in the card.
- No new GitHub name or alphabet rule (`GITHUB_NAME` as is); no re-ingest or repair of entries already written with an odd `source_url`.
- No model case for the new refusals (named in Testing Decisions); no full suite; `wiki-cycle`'s `check.py` holds no `_NEG` and is not touched.
- The eval cases and `check.py` are never written by the editing session; the paid run's cost beyond step 15, and a replay round the writer's own questions ask for, wait for Mark.

## Scope

- scripts/_source_identity.py
- scripts/wiki-update.py
- scripts/wiki-fetch-repo.py
- scripts/wiki-fetch-pdf.py
- scripts/wiki-fetch-page.py
- scripts/wiki-fetch-youtube.py
- scripts/wiki-fetch-drive-folder.py
- scripts/wiki-fetch-gmail.py
- tests/scripts/
- tests/skills/wiki-update/
- tests/skills/PENDING.md
- skills/wiki-update/fetchers.md
- skills/wiki-update/wiki-seed/wiki-update.md
- CHANGELOG.md
- INSTALL-INVENTORY.md
- .do-code-change/255-repo-link-gaps/

Outside the repository, so the scope guard cannot see it: the llm-wiki-bootstrap notebook's `wiki/project/architecture/20-ingesting-a-source.md` (the rule's paragraph near line 103, the fetcher's control-character sentence near 132, and the "carried to task #255" and `_NEG` bullets near 403-411, which list spec-38, spec-40 and the gap as open), committed in project-notebooks by path; the global toolset's docs, refreshed by step 18 and committed by path (`notebooks/global-toolset`).

## Invariants

Existing refusals and routes this change must keep, each with the test that pins it (all in `tests/scripts/`, frozen, and green and unedited at every step):
- A repo link with a line break keeps its repo refusal with the canonical fetcher command and no text of the link: `printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link`, `printed_fetcher_command_is_the_canonical_link_whatever_shell_text_the_query_or_fragment_holds` (`test_repo_link_forms.py`).
- An arXiv link with a line break keeps the arXiv refusal and its rebuilt command: `arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed`; the arXiv refusal's ordering before reuse: `test_arxiv_abs.py`.
- An unreadable github.com link is refused (exit 2, nothing written, nothing of the link printed): `github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text`, including `https://github.com//example/demo` and `https://github.com/example/de mo`, which stay refused.
- `https://github.com/example/.`, `/example/..`, `/../demo` keep their name refusal with no command: `owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command`; an owner or name outside the GitHub alphabet: `owner_or_name_outside_the_github_alphabet_gets_a_refusal_with_no_command`.
- The page forms stay pages (blob, gist, `/tree/`, `/issues/`, `/pull/`, releases, owner page, `/orgs/x`, `/sponsors/x`, `gist.github.com`, `github.com.example.org`, `github.community`): `github_page_links_that_are_no_repo_link_are_still_filed_as_pages`, `github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not` (`test_repo_link_forms.py`), `maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged`, `blob_gist_links_rewrite_to_their_raw_file`, `local_summary_with_no_raw_path_is_filed_for_a_page_blob_or_issues_source_link` (`test_repo_url_stop.py`).
- A local file named like a link is filed, not refused: `local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused`, `local_summary_inside_a_folder_named_github_com_is_still_filed`.
- Every clean repo link keeps its route (refused with the fetcher command, or filed from the fetcher's raw of the same repository, stored canonical): `bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw`, `github_repo_type_raw_through_raw_path_files_the_entry` (`test_repo_url_stop.py`), `repo_link_written_another_way_is_stored_in_the_entry_as_the_canonical_link`, `raw_of_another_repo_is_refused_naming_both_repos_writing_no_entry` and the other raw-of-another-repo tests (`test_repo_link_forms.py`); the dedup, `--revises` and reuse routes: `test_dedup_content.py`, `test_fetch_only_reuse.py`.
- The repo fetcher's refusals and exit codes (0, 2, 3, 4) and its control-character message: `test_fetch_repo.py`, `test_fetch_repo_code.py` (the control-character checks near lines 528-720 and the surrounding-white-space check near 759); its message stays byte-identical (step 7).
- The identity module's other behaviour: `test_source_identity.py` (no change to `github_repo_link`, `github_repo_url`, `source_key`).
- The quote and wiki-update gates, install manifest and runner are unchanged: `test_quote_check.py`, `test_install_manifest.py`, `test_skill_runner.py` stay green.
- The `_NEG` change keeps the #244 standards-28 fix: a sentence with a claim term and `only` as its only gap word is still rejected (pinned by the writer's must-reject case in step 14; no test pinned it before).
- Frozen tests are unedited: `check-freeze.py` against `.do-code-change/test-freeze.json` at verify (all earlier entries).

## Decisions needed

1. **Split the `_NEG` widening off as its own change?** Background: the three gaps share no step and no function except that the link fixes and the control-character fixes both change one function in the filing script (those two stay one change). The `_NEG` widening is a test-side edit written by another agent plus a paid run; it needs none of the script changes and they need none of it. The skill's rule is to propose the split.
   - Recommended: split. The `_NEG` change (steps 14-15, about USD 12-14 and the writer round) runs as its own change; this run keeps steps 1-13 and 16-18. Risk of splitting: a second run's clarify, plan and review overhead for a small edit, and Mark confirmed all three gaps as one change at requirements.
   - Alternative: keep together (the plan is written whole). Risk: one larger review; the paid run waits for the script steps; a failed replay round delays an unrelated install.
   - [ ] split   [ ] keep together

2. **A Gmail candidate whose link holds a control character: what happens?** Background: Gmail's queue step reads a batch of approved links from newsletters and copies each full-text email into a raw, writing the link into its frontmatter. Mark's Decision 2 named single-link tools (stop, exit 2) and Drive (skip that item, say so loudly, carry on), but not Gmail, which is a batch like Drive.
   - Recommended: skip that candidate, record it in the existing `deferred` list with the one sentence, print a loud line naming its title (control characters escaped), carry on with the rest, and let the step end `partial` as it does for any failed candidate. Risk: none new; the email stays unqueued for the user to look at.
   - Alternative: stop the whole queue at the first bad link (exit 2). Risk: nothing of that run is queued and the archive step stays blocked until someone edits the link out.
   - [ ] skip the candidate   [ ] stop the queue

3. **New `# noqa: E402` import lines.** Background: in these scripts every import after the `sys.path` insert carries `# noqa: E402`. #244's verify failed the bar-unmoved layer (`floor-guard.py` exit 1) for eight such lines and no approval was recorded; there it flagged the extended import lines too. This change adds one import line each to the page, YouTube and Gmail fetchers, and extends one import line each in the filing script, the repo fetcher, the PDF fetcher and the Drive fetcher: the four extended lines will be flagged as well, not just the three new ones.
   - Recommended: accept them as a named exception at verify, approval recorded now: it is the file's own convention (every import after the `sys.path` insert in these scripts carries it).
   - Alternative A: a plain new import line without the suppression (there is no `[tool.ruff]` in `pyproject.toml`, so nothing in the project reads `E402`). Risk: it departs from the file's own convention in three files, and the guard may still count the line as new.
   - Alternative B: import inside the function (no suppression; unusual here). Risk: a different import style in three files, to avoid one named FAIL.
   - [ ] accept the convention   [ ] plain import line   [ ] import inside the function

4. **A model case for the new refusals?** Background: `tests/skills/README.md` asks that a behavioural change to a script a skill calls be installed only once its new cases run red then green on both models; `wiki-update.py` is that script, and steps 4 and 8 change what it refuses and one exit code (1 to 2). The plan as written names this as a trade-off and relies on script tests plus a `PENDING.md` row; requirements.md settles script tests and the `_NEG` paid run only, and does not waive model cases.
   - Recommended: one fresh case for the link gate (a mangled repo link is refused with the fetcher command), written by `eval-case-writer`, run red then green against `2044b6b`, about USD 3-4; the plan then gains a step before step 18 (the writer round, the run). It follows the README rule.
   - Alternative: waive for this change, recorded here, `PENDING.md` row as planned. Risk: step 18 installs a changed `wiki-update.py` that no model session has run, against the README's rule.
   - [ ] one fresh case   [ ] waive

5. **Keep the paid red-green run of step 15? (re-asked)** Background: Mark chose it at requirements (Decision 6, about USD 10-15). The red-team found it cannot show anything about `_NEG`: the old copy at `2044b6b` fails because it has no `## Code sanity check` and no repo raw, whatever `_NEG` holds, and a wider list can only pass more often on the new copy, so a pass does not show the list is right. The same three cases already ran red then green against the same ref on both models in #244; since then only `check.py` changed. The free replay (step 14) is what tests the list.
   - Recommended: free replay only (USD 0); drop step 15. Risk: no fresh model session grades the widened check.
   - Alternative 1: green-only on the new tree, about half the cost (about USD 6-7). Alternative 2: the full red-green as planned (USD 12-14). Risk: the money buys little new evidence.
   - [ ] free replay only   [ ] green-only   [ ] full red-green

6. **Control characters that can reach the frontmatter through a Drive file name or a Gmail subject.** Background: the Drive writer's `item["url"]` is built from the Drive id and cannot hold a control character, so the planned Drive check never fires on a real file. What can reach the raw's frontmatter is the file name (written as `title:` and `drive_file:`) and, in Gmail, the subject and author: they are written through JSON quoting that leaves U+2028 and U+0085 raw, and the entry reader's `splitlines()` would add a frontmatter line. Mark's Decision 1 was about links.
   - Recommended: leave as planned and record the exposure as a follow-up (this change stays on links, as asked). Risk: a Drive file name or Gmail subject holding U+2028 still writes an extra frontmatter line.
   - Alternative: also check the file name and the subject at those two writers with the same helper, the Drive and Gmail handling of Decisions 2 and the step 12 and 13 rules. Cost: about two more call sites and two tests, and a wider refusal (a file or email is skipped for its name).
   - [ ] leave, follow-up   [ ] also check names and subjects

7. **An empty segment in the middle of a longer GitHub path (`https://github.com/example/demo//x`).** Background: with the empty segments dropped this path has three segments, and the unreadable rule refuses only a two-segment path, so today such a link passes as a page and is filed as typed. Mark's requirement 4 says an empty segment inside the path is refused; his examples (`github.com//o/r`, `github.com/o//r`) are two-segment forms, which this plan refuses. A longer path may be a page link that works today (GitHub reads `//` in a path), so refusing it could turn away a link that is fine.
   - Recommended: leave today's behaviour (filed as a page as typed). Risk: a mangled repo-page link with a doubled slash is filed without a word.
   - Alternative: refuse an interior empty segment in a github.com path of any length as unreadable. Risk: a page link that works today is refused; one more rule, test and mutant.
   - [ ] leave as is   [ ] refuse at any length

## Steps

Every step ends with a stakes line. "blocked by" is stated where a step waits on more than the one before it. Where a step adds a function it names the helpers it uses and what was searched for.

1. **A backslash, or a missing `//` after `https:`, in a GitHub link no longer hides a repo link** (`scripts/_source_identity.py`, `scripts/wiki-update.py`) — done when the new `tests/scripts/test_repo_link_tidy.py` passes, one test per form.
   - Expected: as `--source-url` beside a local summary, each of `https://github.com\example\demo`, `https:\\github.com\example\demo`, `https:\github.com/example/demo`, `https:github.com/example/demo`, `https:/github.com/example/demo`, `https://github.com/example\demo` → exit 2, the canonical fetcher command (`wiki-fetch-repo.py --topic nb --url https://github.com/example/demo --ingested-by <who>`) printed once, nothing written; filed with `--raw-path` of a fetcher-made raw of the same repository → exit 0 and the entry's `source_url:` line is `https://github.com/example/demo`. `tidy_github_link` called directly returns the table's outputs for these inputs.
   - Failures: the same link with a raw of another repository → exit 2 naming both repositories, no entry; `tidy_github_link` of `""`, `None`, `https://example.com\a\b` and `C:\notes\github.com\x` returns them unchanged, no exception; a backslash in a query or fragment is untouched.
   - Invariant: the frozen tests listed above for the printed command and the canonical storage stay green.
   uses: `GITHUB_HOST_LINK`, `github_repo_link`, `github_repo_url` (identity module), `repo_fetcher_hint`, `resolve_topic_path` (filing script). New function `tidy_github_link`, searched for: `replace("\\"`, `normpath`, `dot segment`, `tidy`, `normali`, `canonical_url` (Drive: strips tracking parameters, not link spelling), `clean_url` (Gmail: the same), `source_key` (a comparison key, not a link to act on), found none.
   Trivial stakes: no

2. **`.` segments are dropped** (blocked by 1) — done when `test_repo_link_tidy.py`'s dot-segment tests pass.
   - Expected: `https://github.com/./example/demo`, `https://github.com/example/./demo`, `https://github.com/example/demo/.` and `https://github.com/example/demo/./` as `--source-url` are refused with the canonical command exactly as in step 1, or filed from a same-repo raw with the canonical `source_url`; `https://github.com/./demo` (the dot is dropped, an owner page) is filed as a page (exit 0, `source_url:` as typed), no refusal.
   - Failures: `https://github.com/example/.` and `https://github.com/example/./` are still refused by the name rule with no command (a final `.` that is the owner or name segment is kept; no link text printed); `https://github.com/example/../demo` is not tidied (step 5 refuses it).
   Trivial stakes: no

3. **A trailing empty segment no longer falsely refuses a repo link (risk-22)** (blocked by 1) — done when `test_repo_link_tidy.py`'s trailing-slash tests pass.
   - Expected: `https://github.com/example/demo//` and `https://github.com/example/demo///` as `--source-url` get the repo route like `…/demo` (exit 2 with the canonical command, or filed from a same-repo raw, stored canonical); `https://github.com/example/demo//?tab=readme` likewise.
   - Failures: `https://github.com//example/demo`, `https://github.com/example//demo` and `https://github.com/example//demo//` are still refused as unreadable (exit 2, the fixed sentence, nothing of the link printed, nothing written); `https://github.com//ORGS/x` and `https://github.com/orgs/example//` are still pages (filed, exit 0).
   Trivial stakes: no

4. **`--source` is judged by the same rule as `--source-url`, whatever its scheme or case, unless it names an existing local file** (blocked by 1) — done when `test_repo_link_tidy.py`'s source tests pass.
   - Expected: `--source HTTPS://github.com/example/demo`, `--source https:github.com/example/demo`, `--source github.com/example/demo` (no such file) and `--source github.com\example\demo`, each beside a fetcher-made same-repo `--raw-path`, and each without one → exit 2 with the canonical command, nothing written (before: these cleared the gate, because the strict reader wants a full `https://` and the URL test was case-sensitive, and failed later at `acquire_source` with exit 1, file not found); `--source github.com//example/demo` and `--source HTTPS://github.com//example/demo` (no such file) → exit 2, the fixed unreadable sentence, nothing written.
   - Failures: `--source github.com/example/demo` that exists in the working folder as a local file is filed (frozen `local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused`); `names_existing_file` called with a string holding NUL, `"a\x00b"`, returns False and raises nothing (an argument vector cannot hold NUL, so a direct call); a source of an unrelated nonexistent path (no github.com host) behaves as today (exit 1, file not found).
   uses: `Path.expanduser().exists()` as `acquire_source` does. New function `names_existing_file`, searched for: `exists(`, `is_file(`, `resolve_topic_path`, found no function of this shape; one caller (the gate), so not a shared helper.
   Trivial stakes: no

5. **What is not obvious is refused as unreadable, loudly** (blocked by 1) — done when `test_repo_link_tidy.py`'s refusal tests pass.
   - Expected: `https://github.com/example/../demo`, `https://github.com/example/demo/..`, `https://github.com example/demo` and `https://github.com/example/demo/x y` (white space further in the path) as `--source-url` → exit 2, the existing fixed sentence (`Refusing: a link on github.com is written in a form this script cannot read…`), nothing written, no text of the link printed; `unreadable_github_link` returns True for each when called directly.
   - Failures: `https://github.com/example/..` and `https://github.com/../demo` keep their existing name refusal (not the new sentence); `https://github.com.example.org/o/r`, `https://github.community/t5` and `https://github.com/orgs/x` are still not unreadable; the frozen table `github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not` stays green.
   uses: `unreadable_github_link`, `GITHUB_HOST_LINK` (extended in place; one caller). New patterns for white space in the path (directly after the host, and further in), searched for: `\s+` patterns beside `GITHUB_HOST_LINK`, found none.
   Trivial stakes: no

6. **Known page forms stay pages under the normaliser** (blocked by 1, 2, 3) — done when `test_repo_link_tidy.py`'s page tests pass. These pin existing behaviour and are green before and after, so none can be confirmed red: each is frozen with `check-freeze.py freeze --green-reason "<why it cannot fail first, and how its bite was proven>"`, the reason naming the step-16 mutants that kill it (the gate storing the tidied page link instead of the typed one; the unreadable rule widened to any path of three or more segments; the `..` rule applied to a host that is not github.com).
   - Expected: each as `--source-url` beside a local summary is filed (exit 0, an entry written, `source_url:` as typed): `https://github.com/example/demo/blob/main/README.md`, `/tree/main`, `/pull/5`, `/issues/1`, `https://github.com/orgs/example/people`, `https://github.com/sponsors/example`, `https://github.com/example`, `https://gist.github.com/example/abc123`, `https://github.com.example.org/o/r`, and the odd spellings of a page: `https://github.com/orgs/example//` and `https://github.com/example/demo/pull/5//`.
   - Failures: none beyond the refusals of steps 1-5 (a page-shaped link that tidies to a repo link is refused, never filed as a page).
   Trivial stakes: no

7. **The control-character class, sentence and escaper are shared; the repo fetcher uses them** (`scripts/_source_identity.py`, `scripts/wiki-fetch-repo.py`) — done when the new `tests/scripts/test_source_link_control_chars.py` helper tests pass and `tests/scripts/test_fetch_repo.py` and `tests/scripts/test_fetch_repo_code.py` pass unchanged.
   - Expected: `control_char_problem` returns the sentence for a value holding `\n`, `\r`, `\t`, `\x00`, `\x1f`, DEL, U+0085, U+009F, U+2028 or U+2029 (one test per class member group), naming the label given; returns `None` for a clean link and for one whose only odd characters are surrounding white space (trailing `\n`, a leading space, a trailing U+2028); `escape_controls` writes `\x0a` and `\u2028` forms; the repo fetcher's refusal text with label `the URL` equals the old literal sentence byte for byte (compared to a string in the test).
   - Failures: `control_char_problem(None, "x")`, `("", "x")` and a non-string return `None` without raising; the fetcher still exits 2 for a URL holding a line break, writes nothing, and its paths-with-control-characters behaviour (left out and listed) is unchanged.
   - Invariant: the fetcher's exit codes 0, 2, 3, 4 (`test_fetch_repo.py`, `test_fetch_repo_code.py`).
   uses: the fetcher's `CONTROL_CHARS` and `escape_controls` (moved, not copied). **Migrate step**: the fetcher drops its local `CONTROL_CHARS`, `escape_controls` and the literal sentence and imports them; no other look-alike exists (searched for: `control character`, `CONTROL_CHARS`, `splitlines`, `\x00-\x1f` over `scripts/`, found only the fetcher's; Gmail's `q()` is a JSON quoting, not a check).
   Trivial stakes: no

8. **`wiki-update.py` refuses a control character in `--source-url` or `--source`** (blocked by 7) — done when `test_source_link_control_chars.py`'s filing-script tests pass.
   - Expected: `--source-url "https://example.com/a<U+2028>title: x"`, and the same with U+0085, U+2029, `\n` and `\t`, beside a local summary → exit 2, `Refusing: --source-url holds a control character …` on stderr, nothing written under the notebook; the same for `--fetch-only` with a URL `--source` (no `Fetching:` line in the output, nothing written) and for a local `--source` path holding one; a link with only a trailing `\n` or U+2028 → filed (exit 0) and the entry's `source_url:` line holds the link with no trailing break.
   - Failures: `--source-url ""` and an absent `--source-url` behave as today; a repo link with a line break keeps the repo refusal and one command, an arXiv link with a line break keeps the arXiv refusal (the check sits after both); a link that matches an existing entry's source still prints the dedup skip (exit 0, nothing written).
   - Invariant: the frozen tests named under Invariants for line breaks in a repo link and in an arXiv link.
   uses: `control_char_problem` (step 7). No new function.
   Trivial stakes: no

9. **`wiki-fetch-pdf.py` refuses a control character in `--source`** (blocked by 7) — done when the PDF test in `test_source_link_control_chars.py` passes.
   - Expected: `fetch_pdf` called with `source` `"https://example.com/a.pdf<U+2028>title: x"` (and with U+0085, U+2029 and `\n`) → returns 2, `ERROR: --source holds a control character …` on stderr, no raw written, the recording fake `download_pdf` never called, no `Downloading:` line; a clean URL with a trailing newline reaches `download_pdf` as the stripped URL.
   - Failures: a local path holding a control character → exit 2, nothing written; a missing local file still exits 1 as today; a local path whose only odd character is a trailing newline passes the check and is used as given, not stripped (exit 1, file not found).
   uses: `control_char_problem`. No new function.
   Trivial stakes: no

10. **`wiki-fetch-page.py` refuses a control character in `--url`** (blocked by 7) — done when the page test in `test_source_link_control_chars.py` passes.
    - Expected: `main(["--topic", "nb", "--url", "https://example.com/a<U+2028>x", ...])`, and the same with U+0085, U+2029 and `\n`, → exit 2, `error: --url holds a control character …` on stderr, no raw, no fetch slot taken, no `Fetching` line (an Instagram post URL the same); a clean URL with a trailing newline reaches `render` stripped (a recording fake).
    - Failures: an unknown notebook with a bad link: the link refusal comes first, exit 2.
    uses: `control_char_problem`. No new function.
    Trivial stakes: no

11. **`wiki-fetch-youtube.py` refuses a control character in `--url`** (blocked by 7) — done when the YouTube test in `test_source_link_control_chars.py` passes.
    - Expected: `fetch_to_raw` with `https://www.youtube.com/watch?v=abcdef1<U+2028>x`, and the same with U+0085, U+2029 and `\n`, → returns 2, `ERROR: --url holds a control character …` on stderr, `download_transcript` never called (recorded), no raw, the 429 fallback to `wiki-transcribe.py` not reached; a clean URL with a trailing newline reaches `download_transcript` stripped.
    - Failures: a clean link with a failing download still returns 1 as today.
    uses: `control_char_problem`. No new function.
    Trivial stakes: no

12. **Drive skips an item whose link holds a control character, loudly** (blocked by 7) — done when the Drive test in `test_source_link_control_chars.py` passes.
    - Expected: `queue_drive_files` over items, one per case, whose `url` holds U+2028, U+0085, U+2029 or `\n` (the first also has `file` holding `\n`), each beside a clean item (the copied fake service): each bad item's result is `(file_id, "error", <the sentence>)`, nothing written for it under `raw/`, the printed `file not queued:` line carries the first item's name escaped (`\x0a`), the clean item beside it is queued; the counts per pair are 1 failed, 1 queued.
    - Failures: an item with a clean link is unchanged; the whole folder is never aborted.
    uses: `control_char_problem`, `escape_controls`; `queue_drive_files`' existing per-item `except`. No new function.
    Trivial stakes: no

13. **Gmail's queue step handles a candidate whose link holds a control character** (blocked by 7; the handling is Decisions needed 2) — done when the Gmail test in `test_source_link_control_chars.py` passes. As recommended: skip and carry on.
    - Expected: `cmd_queue` over a run folder with approved `email` candidates, one per case with U+2028, U+0085, U+2029 or `\n` in its `url`, each beside a clean one: the bad one is not copied to `raw/` and not passed to `wiki-list-add.py`, it is in the step's `deferred` list with the sentence as its reason and a loud line names its title escaped; the clean one is queued; the step status is `partial` and the exit code 1, as for any failed candidate.
    - Failures: a candidate of any other kind is not checked here (its link goes to the queue tool, Out of Scope); a clean candidate with a trailing U+2028 is written stripped (the JSON-quoted `source_url:` value holds none).
    uses: `control_char_problem`, `escape_controls`, `_row`, `step["deferred"]` as the existing failed-candidate branch does. No new function. Loop: one regex over each approved `email` candidate's link, linear in the number of approved candidates, no scan of another table per candidate.
    Trivial stakes: no

14. **`_NEG` knows `absent`, `unlike` and `overstat\w*` (not `only`)** (blocked by nothing in steps 1-13; written by the `eval-case-writer`, never by the editing session) — done as `manual: step 14`.
    - Brief (requirement only, never the check's current code beyond what the case file already carries): mode `replay`; Decision 5 quoted verbatim; the format "llm-wiki's test suite in the folder `tests/skills/wiki-update/`"; the case file `tests/skills/wiki-update/cases.json`; the saved sentences the session finds by reading `tests/skills/.results/wiki-update/` entries of the three repo kinds (code-check, fake, doubt) that fail the gap check on wording; must-accept: a claim sentence using `absent`, `unlike` and `overstates` each; must-reject: a claim sentence whose only gap word is `only` (the #244 standards-28 accident), a sentence with `unlikely` and one with `absently`, and a sentence with no gap word; and a request to bring the `_GAP_WORDS` pattern and its "(task #255 decides whether _NEG widens)" comment in line with the decision. The writer's questions go to Mark, never answered from the check's text.
    - Expected: the writer's text is saved unchanged, confirmed by an exact-text comparison (an earlier apply script turned `\b` into backspace bytes); the free replay accepts every must-accept sentence and rejects every must-reject; over the saved sessions each repo-kind check verdict is unchanged except where a sentence newly matches, each such flip listed with its sentence; `uv run python tests/scripts/test_skill_runner.py` passes (the suite still loads).
    - Failures: a writer reply that edits an existing kind or touches `wiki-cycle`'s check is refused and sent back; a must-reject sentence that now passes is a failed replay and goes back as `replay`, never patched by the session.
    Trivial stakes: no

15. **The paid red-then-green run of the repo cases on both models** (blocked by 14; waits for Mark's go and states its cost first) — done as `manual: step 15`.
    - Command: `uv run python tests/skills/run_skill_test.py wiki-update --cases repo-code-check-readme-overclaims-staged,repo-looks-fake-entry-saved-staged-and-raised-first,repo-doubtful-legitimacy-saved-staged-and-asked --red-green 2044b6b`. The three cases are the kinds whose check reads `_NEG`; 2044b6b is the last commit before #244's changes, so the old copy files README-only entries (it has no `## Code sanity check`, a failure `_NEG` never reaches). What the run proves is that these cases still separate the old copy from the new under the widened check, on fresh sessions; that the widening did not loosen the check is what step 14's must-reject replay shows, not this run. `--red-green HEAD` is not used: these three cases file through a clean `--source-url` plus a fetcher-made `--raw-path`, a route this change's new refusals leave alone, so every case would pass on the old copy too and the run would exit 1 with no information. Whether to keep this paid run at all is re-asked at Decisions needed 5. `run_skill_test.py` takes `check.py` from the working tree for both copies (checked), so the old copy is graded by the widened check. Cost anchor: #244's run B, three cases on both models, USD 13.80 (run A for the doubtful case, USD 4.25), so about USD 12-14 against Mark's quoted 10-15.
    - Expected: each case red on the old copy and green on the new copy on both models, the exit code 0 read from the run, not the report's wording; the first case's real cost reported before the rest run.
    - Failures: a case green on the old copy goes back to the writer as `replay` with the old run's reply, never counted as proof; a new-copy fail whose failed check carries "MAY BE A FALSE FAIL" is a gap wording the check still does not know, reported to Mark, never a pass; a red whose only cause is the old copy's HTTP 404 is reported as such (the seam of `tests/skills/_fixture_http/` should prevent it).
    Trivial stakes: no

16. **Hand mutation pass** (blocked by 1-13; re-run after any fix round that touches `scripts/`) — done as `manual: step 16`. A script in the pattern of `.do-code-change/archive/2026-11-20-243-framework-docs-master/hand-mutation.py.txt`, run on a scratch copy of the repo, plants one change at a time in the changed lines of the eight scripts: each tidy rule removed or reversed (scheme repair, the `\` read, the `\` read moved after the scheme repair, the final-`.` keep applied to every final `.` and again dropped for every final `.`, trailing-slash drop, the tail left alone), the `..` refusal, the whitespace refusal limited to directly after the host (the path-wide whitespace refusal removed), `names_existing_file` returning True always, the `gate_source` None branch, a `--source` repo link no longer refused outright, the three step-6 mutants above, each member group of `CONTROL_CHARS` removed (DEL, `\x85`, U+2028, U+2029), the strip-first, each writer's check moved after its first fetch or write, the check placed before the repo gate or the arXiv refusal in the filing script, Drive's per-item skip turned into an abort, Gmail's skip turned into a stop. Done when every mutant is killed by a test file or each survivor is explained in `implement-log.md`; the script and its result are saved in the run folder as `hand-mutation.py.txt` and `hand-mutation-result.json`.
    Trivial stakes: no

17. **Docs** (blocked by 1-13) — done as `manual: step 17`. `skills/wiki-update/fetchers.md` ("Whole repository": a link is read after the obvious mistakes are tidied; the refusal and its sentence are the script's own, pointed to, not copied), `skills/wiki-update/wiki-seed/wiki-update.md` (the usage page: the same, and a control character in a link is refused with exit 2), `CHANGELOG.md`, `INSTALL-INVENTORY.md` (the `_source_identity.py` row only if it lists what the module holds), a `tests/skills/PENDING.md` row (the filing script and the fetchers changed; no model case, named in Testing Decisions), and the notebook page `project/architecture/20-ingesting-a-source.md` (outside the repo: the rule paragraph and the fetcher's sentence updated, the spec-38, spec-40 and `_NEG` bullets rewritten as closed, with the one-source rule: a pointer, not a copy of the refusal text). No skill instruction changes: `skills/wiki-update/SKILL.md` does not describe link spellings or control characters (read whole), so no skill wording row is needed.
    Trivial stakes: yes — documentation only; no behaviour a test could catch

18. **Install** (runs at the finish, after verify shows PASS and on Mark's go; never before verify: Mark objected to installing before verify at #244) — done as `manual: step 18`. First check for held installs (a refresh installs all of HEAD; compare the installed scripts with `main` and list what `--mode status` calls stale), then the repo's SOP: `uv run python scripts/new-wiki.py --mode tooling --tool claude-code --bootstrap-source C:/github.com/llm-wiki-bootstrap`, then `uv run python scripts/new-wiki.py --mode status`, which must say installed and current, the global toolset included; the toolset's changes committed in project-notebooks by path (`notebooks/global-toolset`). Verify records this step as manual and deferred to the finish by this plan.
    Trivial stakes: yes — the SOP's refresh; no code changes here and nothing a test could catch

## Risks and assumptions

- **The dot rule is narrower than "drop dot segments".** A final `.` that is the owner or name segment is kept so the frozen name refusal for `https://github.com/example/.` holds; the alternative is an unfreeze Mark agrees to. A final `.` after the repo name is dropped (`https://github.com/o/r/.` reads as the repo link). Shown for objection in the report.
- **`https://github.com/./demo` changes from refused to filed (shown to Mark).** The name rule refuses it today; with the leading dot dropped it reads as the owner page `https://github.com/demo`, filed as a page as typed. It follows from his "drop dot segments"; a test pins it (step 2).
- **White space anywhere in a github.com path is refused**, so a page link such as `https://github.com/example/demo/blob/main/a b.md` (a file name with a space, unencoded) is now refused as unreadable where it was filed as a page.
- **`--source` local paths are checked for control characters** (Decision 1 named the URL form), because `file://<path>` is what is written as `source_url`. A local path containing a control character is now refused.
- **Surrounding white space is stripped and written stripped** by each checked writer (a small visible change for a link pasted with a trailing newline).
- **`names_existing_file` and the gate** change the exit code for a nonexistent local `--source` named like a github.com link: exit 2 (unreadable) where it was exit 1 (file not found).
- **Floor guard** will flag the three new import lines and the four extended ones (Decisions needed 3); tests-bite is off (on demand) and passes without stopping, named at the Finishing decision.
- **Paid run**: green or red on a model's judgment is one session each; a single flip is noise until rerun (README rule), reported as such.
- Searched, not read in full: `tests/skills/wiki-update/check.py` (read around `_NEG`, `_GAP_WORDS` and `_gap_detail`), `cases.json` (ids and kinds only), `run_skill_test.py` (the `--red-green` and check-file lines only), `INSTALL-INVENTORY.md` line 123 (a long line, matched only), `wiki-fetch-drive-folder.py` and `wiki-fetch-gmail.py` (the writers and the queue loops read, not the files).
