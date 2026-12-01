# Plan — 255-repo-link-gaps

Classification: **vertical slice**. Step 1 already gives a user something to try (`wiki-update.py` refuses an unclean link, exit 2, nothing written); each later step puts the same check in one more writer. Not a wide refactor: one new shared function and one small migrate step (2) for the repo fetcher's own copy of the control-character class.

Fixed point: HEAD when implement starts (`scope-baseline.json`). Mutation is on demand here (`.claude/do-code-change.json`, signed Mark 2026-11-20): a hand pass after the last code step (step 7). No `speed` entry, no schema step.

## Problem Statement

(1) A GitHub link spelled oddly (`https://github.com\o\r`, `https:github.com/o/r`, `https:/github.com/o/r`, `https://github.com/./o/r`, an upper-case scheme, a non-URL `--source`) is read as a page and filed. (2) Only the repo fetcher refuses a link holding a line break or C1 control character, so `wiki-update.py`, the PDF, page and YouTube fetchers and the Gmail email copy can put a link into frontmatter that the entry reader (`splitlines()`) turns into an extra line. (3) The wiki-update test's gap check (`_NEG`) fails a correct `## Code sanity check` that says "absent", "unlike" or "overstates".

## Solution

One shared function says whether a link is clean; the writers that put a link into a file call it before writing anything. Nothing is tidied or rewritten (a same-repo link is canonicalised by the existing repo gate first): a link is clean and written as given, or refused (single-link writers: exit 2, nothing written) or skipped loudly (Gmail, which carries on). `_NEG` gains three words, written by `eval-case-writer`. The refusal of an oddly spelled repo link is proved by script tests, with a `tests/skills/PENDING.md` row in place of a model case (Mark, after the Ponytail review).

## Implementation Decisions

**`link_problem(link, label="the link") -> str | None`** in the identity module. `None` for a non-string, an empty string or a clean link; otherwise the one plain sentence to print (callers add `Refusing: `, `ERROR: ` or `error: `). It tests the link exactly as given: no strip, no trim, no rewrite. In this order:
1. **Control character or white space** anywhere in it, either end included (`CONTROL_CHARS` search, or `\s`): `"<label> holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"`. The text after the label is the constant `CONTROL_CHAR_PROBLEM`, so the repo fetcher prints its own sentence from the same constant, byte for byte. A plain space gets the same sentence (Mark: any white space). **Exception (Mark): a link starting `file://` skips only the white-space test** (a local path may hold spaces); control characters in it are still refused; web links stay strict.
2. **A GitHub link spelled oddly**: the existing unreadable-link sentence, moved from the filing script into the identity module as `UNREADABLE_LINK` (one source; the filing script prints it too, text unchanged, no text of the link). A link is a GitHub link when it matches `^(?P<scheme>[a-z][a-z0-9+.-]+:)?(?P<slashes>[/\\]*)(?:[^/\\@\s?#]*@)?(?:www\.)?github\.com\.?(?=$|[/\\:?#])` with `re.I` (the scheme is at least two letters, so a drive letter `C:` is not one; `gist.github.com`, `github.com.example.org`, `github.community` do not match). It is odd when any of these holds: a backslash anywhere in it; the slash run before any `user@` or `www.` and the host is not exactly `//` after a scheme, or not nothing or `//` with no scheme (`https:github.com`, `https:/github.com`); a scheme that is not all lower case; or, taking the text after the host up to the first `?` or `#`, dropping one leading `/` or `:` (an empty remainder is clean) and then one trailing `/` unless that leaves nothing, a segment that is empty, `.` or `..`. So one trailing slash is clean, `//` at the end is not, and the bare host (`https://github.com`, `https://github.com/`) is clean but `https://github.com//` is odd.

`CONTROL_CHARS` moves into the identity module with its members written as code points (C0, DEL, C1, U+2028 and U+2029 as escapes, never literal invisible characters; closes finding standards-56 as a by-product). The repo fetcher imports it and the sentence constant and keeps its own check (it strips first; its tests pin that).

**Helpers**: searched the scripts for `control character`, `CONTROL_CHARS`, `\x00-\x1f`, `splitlines`, `normpath`, `replace("\\"`: found only the repo fetcher's class (migrated in step 2) and Gmail's `q()` quoting, which is not a check. No existing function answers "is this link clean", so `link_problem` is new and shared.

**Where each writer calls it, and the label it passes**, always before its first fetch, read of a raw or write:
- Filing script (label `--source-url`, and `--source`): in `add_to_wiki`, after the repo gate and the arXiv refusal (so a repo or arXiv link holding a line break keeps its rebuilt-command refusal), before `raw_for_source` and `acquire_source`. It checks `--source-url` (after the gate has replaced a same-repo link by its canonical form) and `--source`, except when `--source` names an existing local file (the `Path(text).expanduser().exists()` test `acquire_source` makes, False on `OSError` or `ValueError`), whatever its scheme or case. Exit 2, `Refusing: ` + sentence.
- PDF fetcher (label `--source`): first thing in `fetch_pdf` (before `raw/` is created), on `source` only when it is a URL. Returns 2, `ERROR: `.
- Page fetcher (label `--url`): first thing in `run`, before the fetch slot. Returns 2, `error: `.
- YouTube fetcher (label `--url`): first thing in `fetch_to_raw`, before the `raw/` folder and `download_transcript`. Returns 2, `ERROR: `.
- Gmail fetcher (label `the link`): in `cmd_queue`, for each approved `email`-kind candidate only (its url is the email's web link or `gmail:<id>`; `_raw_for` writes it to `raw/` as `source_url`, and `q()` leaves U+0085, U+2028 and U+2029 raw), before `_raw_for` and the `wiki-list-add.py` call: not copied, not queued, added to `step["deferred"]` with the sentence as its reason, `failed += 1` (status `partial`, exit 1), a loud line on stderr naming the candidate number and the sentence, not the link. `link`-kind candidates are not checked here (the ticket is refused when it is filed).
- Drive: no check. Typed Drive links come from a pattern that excludes white space and the ticket they make is refused when filed; Drive file links are built from the file id.

**Imports**: where a script already imports from the identity module, the names are added to that line and its marker is left as it is; the page, YouTube and Gmail fetchers get one plain new import line each, no `# noqa`.

## Testing Decisions

Seams: `link_problem` called directly, one test per rule branch; `wiki-update.py` as a subprocess on a scratch notebook with a dead proxy, in the shape of `test_repo_link_forms.py` (its `update` and `file_summary` helpers copied, not imported); the PDF fetcher through `fetch_pdf` in-process with a recording fake `download_pdf` (as `test_fetch_pdf_columns.py`); the page fetcher through `main(["--topic", ...,  "--url", ...])`; the YouTube fetcher through `fetch_to_raw` with a recording fake `download_transcript`; Gmail through `cmd_queue` as a process. New tests: `tests/scripts/test_link_problem.py` (steps 1-2), `tests/scripts/test_fetcher_link_checks.py` (steps 3-4), `tests/scripts/test_wiki_update_gap_words.py` (step 5). Tests that pass before and after (a clean link written as given) are frozen with a `--green-reason`; test names carry no `and` segment.

**Frozen tests that could expect a now-refused form to file** (read: `test_repo_link_forms.py`, `test_repo_url_stop.py`; grepped: every `tests/scripts` file that runs `wiki-update.py`, and the fetcher test files, for URLs with spaces, backslashes or odd GitHub spellings: none reaches a changed writer; `test_fetch_repo_code.py` has a backslash URL, run only by the unchanged repo fetcher):
- `github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text`, `owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command`, `owner_or_name_outside_the_github_alphabet_gets_a_refusal_with_no_command`: refused today by the repo gate or the unreadable rule, which run before `link_problem`; stay green. `demo//` is refused today and stays so.
- `printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link` and `arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed`: the repo gate and the arXiv refusal run first, which is why the call sits after them.
- `github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not` lists `https://github.com//ORGS/x` as `False`: it calls `unreadable_github_link` directly, which is not changed. Through `wiki-update.py` that link is now refused; no frozen test files it.
- Implementer notes: the direct `CONTROL_CHARS` test loops over every code point the class holds (C0, DEL, C1, U+2028, U+2029), written as escapes; the existing-file `--source` test uses an absolute path; the page test calls `main(["--topic", "t", "--vault", <dir>, "--url", ...])`.
- Every step runs the whole `tests/scripts` suite; a frozen test that fails because it files a refused link is reported to Mark, never edited.

manual: step 5 — `check.py`'s `_NEG` and `_GAP_WORDS` text equals the writer's reply byte for byte; the free replay over `tests/skills/.results/` listing every verdict flip with its sentence
manual: step 6 — each doc line read against the code it describes
manual: step 7 — `hand-mutation-result.json`: every mutant killed, or each survivor explained in `implement-log.md`

## Out of Scope

- Tidying or rewriting any link; name escaping; the Gmail step report's raw links; `wiki-list-add.py`, `wiki-dequeue.py`, `wiki-transcribe.py`, the queue tools, `wiki-fetch-drive-folder.py` and Gmail's `link` kind; `wiki-fetch-repo.py`'s own link reading.
- Routing, tiering or fetching of a clean repo link, `NOT_REPO_OWNERS`, credentials in a URL, `raw.githubusercontent.com`, arXiv's printed command, and every other open #244 finding.
- A paid model run of any kind (free replay only for `_NEG`), a full suite, `wiki-cycle`'s `check.py`, repair of entries already written. The install refresh runs at the finish on Mark's go, not as a step.

## Scope

- scripts/_source_identity.py
- scripts/wiki-update.py
- scripts/wiki-fetch-repo.py
- scripts/wiki-fetch-pdf.py
- scripts/wiki-fetch-page.py
- scripts/wiki-fetch-youtube.py
- scripts/wiki-fetch-gmail.py
- tests/scripts/
- tests/skills/wiki-update/
- tests/skills/PENDING.md
- skills/wiki-update/fetchers.md
- skills/wiki-update/wiki-seed/wiki-update.md
- CHANGELOG.md
- INSTALL-INVENTORY.md
- .do-code-change/255-repo-link-gaps/

Outside the repository (the scope guard cannot see it): the notebook page `project/architecture/20-ingesting-a-source.md` (the rule paragraph, the fetcher's sentence, the spec-38, spec-40 and `_NEG` bullets), committed in project-notebooks by path.

## Invariants

- Repo links keep their routes and refusals, a line break in one keeps the rebuilt-command refusal: the frozen tests in `test_repo_link_forms.py` and `test_repo_url_stop.py` named above, green and unedited at every step.
- The unreadable-link and name refusals keep their text and exit 2 (`github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text`, `owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command`).
- A clean link is written as given, nothing stripped; the page forms stay pages (`github_page_links_that_are_no_repo_link_are_still_filed_as_pages`; step 1's clean-link test, new, green before and after, frozen with a green-reason).
- A local `--source` file is filed whatever its name or path (`local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused`, `local_summary_inside_a_folder_named_github_com_is_still_filed`, plus step 1's exemption test).
- The repo fetcher's exit codes and its control-character message, byte for byte: `test_fetch_repo.py`, `test_fetch_repo_code.py` (step 2).
- `only` stays out of `_NEG` (#244 standards-28): the kept test in step 5.
- Frozen tests are unedited: `check-freeze.py` against `.do-code-change/test-freeze.json` at verify.

## Decisions needed

none.

## Steps

1. **`wiki-update.py` refuses an unclean link** (`scripts/_source_identity.py`, `scripts/wiki-update.py`) — done when `test_link_problem.py` passes.
   - Expected (direct `link_problem` tests, one per branch): the control-character sentence, naming the label, for `\n`, `\r`, `\t`, a space (also in a web link: `https://example.com/a b`), `\x00`, DEL, U+0085, U+2028 and U+2029 in the middle and as the first or last character, plus a direct test that `CONTROL_CHARS` itself matches U+0085, U+2028 and U+2029 (escapes in the test source, never literal; the white-space test would hide a dropped member); the `UNREADABLE_LINK` sentence for each odd GitHub form: `https://github.com\o\r`, `github.com\o\r`, `https:github.com/o/r`, `https:/github.com/o/r`, `https:///github.com/o/r/blob/main/x.md`, `/github.com/o/r/blob/main/x.md`, `HTTPS://github.com/o/r/blob/main/x.md`, `https://github.com/./o/r`, `https://github.com/o/../r`, `https://github.com/o/r/blob//main/x.md`, `https://github.com//o/r/blob/main/x.md`, `https://github.com//`, `https://github.com/o/r//`. Through `wiki-update.py` (about five subprocess tests): a control character in `--source-url` (exit 2, sentence on stderr, nothing written); an odd GitHub `--source-url` such as `https:github.com/o/r` (exit 2, the unreadable sentence, no text of the link printed, nothing written); a `--source` that is no file and holds a space or a control character (exit 2, nothing written); a `--source-url` of `https://example.com/a b` (exit 2, nothing written; kills the mutant that widens the `file://` exemption to every scheme); one clean page link filed exactly as given (exit 0, an entry); an existing local `--source` file whose path the rule would refuse (e.g. `a b/github.com/o//r.md`) filed, not refused.
   - Failures: `None`, `""` and a non-string give `None` without raising; clean links give `None`: `https://github.com/o/r/blob/main/x.md`, `https://github.com/o/r/issues/`, `https://github.com/o/r/`, `https://github.com/`, `https://github.com/orgs/x`, `https://www.github.com/o/r/blob/main/x.md`, `https://example.com?ref=a@github.com//x`, `https://gist.github.com/o/abc`, `https://github.com.example.org/o/r`, `https://github.community/t5`, `https://example.com/a?b=c`; a drive-letter path is not a GitHub link: `link_problem("C:/github.com/x/y.md")` and `link_problem("C:\\github.com\\x\\y.md")` are `None`; `file:///home/a b/x.pdf` is `None` and the same with U+2028 in the path gets the control-character sentence; a repo or arXiv link holding a line break keeps its rebuilt-command refusal (the check sits after both); a link that matches an existing entry still prints the dedup skip; `--source-url ""` behaves as today.
   - Invariant: the frozen refusal tests listed above stay green; the unreadable-link sentence is byte-identical to today's.
   Trivial stakes: no

2. **The repo fetcher uses the shared class and sentence** (blocked by 1; migrate step; `scripts/wiki-fetch-repo.py`) — done when `test_fetch_repo.py` and `test_fetch_repo_code.py` pass unchanged and one new test in `test_link_problem.py` passes.
   - Expected: the fetcher imports `CONTROL_CHARS` and `CONTROL_CHAR_PROBLEM`, drops its own copy of the class, and its refusal for a URL holding a control character prints text equal to the old literal (compared to a string in the test), exit 2, nothing written.
   - Failures: the fetcher's path-with-control-character and surrounding-white-space handling are untouched (their frozen tests stay green); exit codes 0, 2, 3, 4 unchanged.
   Trivial stakes: no

3. **The PDF, page and YouTube fetchers refuse an unclean link** (blocked by 1) — done when the three tests for them in `test_fetcher_link_checks.py` pass, one bad and one clean link each.
   - Expected: `fetch_pdf` with a URL source holding U+2028 (or a space, or an odd GitHub spelling) returns 2 with `ERROR: ` + the sentence, creates no `raw/` folder and never calls the fake `download_pdf`. `main(["--topic", ..., "--url", ...])` of the page fetcher exits 2 with `error: ` + the sentence, never calls a recording fake of the fetch slot and prints no `Fetching` line. `fetch_to_raw` returns 2, never calls the fake `download_transcript` (so the 429 fallback is not reached) and creates no `raw/` folder.
   - Failures: a clean URL reaches the fake fetch as given in all three; a local PDF path holding a space is not refused and a missing local file still exits 1.
   Trivial stakes: no

4. **Gmail skips an `email` candidate whose link is unclean, loudly** (blocked by 1) — done when the Gmail test in `test_fetcher_link_checks.py` passes.
   - Expected: `cmd_queue` over two approved `email` candidates, one with U+2028 in its url first and a clean one after it: the bad one is not copied to `raw/`, not passed to `wiki-list-add.py`, is in `deferred` with the sentence as its reason, a loud line is on stderr; the clean one is queued; `email-fetch.json` status is `partial` and the exit code 1. Setup: the run is a process in a scratch cwd with its own `.claude/wiki-config.json` and a registry pointing at the scratch notebook (`cmd_queue` resolves the topic by `topic_root` and passes no `--vault`); the hand-written step file carries every field `render_md` reads, or `write_step` raises; `email-review.json` holds a `recommend` or `skip` decision for every candidate, `--approve` is given, and each candidate has its `emails[]` entry (file, date, subject, sender) and the email file `_raw_for` reads.
   - Failures: a candidate not approved is skipped as today with its link unchecked; a `link`-kind candidate is not checked; a clean batch still ends `completed`, exit 0.
   Trivial stakes: no

5. **`_NEG` knows `absent`, `unlike` and `overstat\w*` (not `only`)** (written by `eval-case-writer`, never by the editing session) — done when `test_wiki_update_gap_words.py` passes, plus `manual: step 5`.
   - Brief to the writer (the requirement only): mode `replay`, requirements Decision 5 quoted, format "llm-wiki's test suite in `tests/skills/wiki-update/`", the case file `cases.json`, the saved sentences in `tests/skills/.results/wiki-update/` that fail the gap check on wording. Must-accept: a claim sentence with `absent`, one with `unlike`, one with `overstates`. Must-reject: a claim sentence whose only gap word is `only`, one with `unlikely`, one with `absently`, one with no gap word. Also the `_GAP_WORDS` pattern and its "(task #255 decides whether _NEG widens)" comment brought in line. The writer's text is saved unchanged.
   - Expected: the kept test loads `check.py` by `importlib.util.spec_from_file_location` (as `test_left_undone_fixture.py` does); `_NEG.search` finds each must-accept sentence (one test per word, red before the edit, green after); the free replay over the saved sessions shows no verdict change except where a sentence newly matches, each listed.
   - Failures: `_NEG.search` finds nothing in each must-reject sentence (green before and after, frozen with a green-reason naming step 7's `only` mutant); a writer reply that edits the branch of an existing kind or `wiki-cycle`'s check is refused and sent back; a must-reject sentence that now passes is a failed replay sent back to the writer, never patched by the session. No paid run.
   Trivial stakes: no

6. **Docs** (blocked by 1-4) — done as `manual: step 6`: `skills/wiki-update/fetchers.md` and `skills/wiki-update/wiki-seed/wiki-update.md` say a link holding white space or a control character, or a GitHub link spelled oddly, is refused (pointing to the script's sentence, not copying it); `CHANGELOG.md`; the `INSTALL-INVENTORY.md` row only if it lists what the identity module holds; a `tests/skills/PENDING.md` row (the refusals have script tests only, no model case); the notebook page named under Scope.
   Trivial stakes: yes — documentation only; no behaviour a test could catch

7. **Hand mutation pass** (blocked by 1-5; re-run after any fix round touching `scripts/`) — done as `manual: step 7`. On a scratch copy, one change at a time: in `link_problem`, each `CONTROL_CHARS` member group dropped, the white-space test dropped, each odd-GitHub rule dropped (backslash, dot segment, empty segment, scheme case, the no-scheme leading-`/` branch, the three-slash branch, all leading slashes after the host, the trailing-slash allowance), the `file://` exemption widened to skip the control-character test or to every scheme (the last killed by the `https://example.com/a b` tests of step 1); in `wiki-update.py`, the call moved before the repo gate or the arXiv refusal, the `--source` check dropped, the existing-file exemption dropped; in Gmail, the skip without `failed += 1`; `only` re-added to `_NEG`. Done when every mutant is killed or each survivor is explained in `implement-log.md`; script and result saved in the run folder.
   Trivial stakes: no

## Risks

- **Known gaps, flagged not closed** (Mark: a bad link is flagged loudly to be fixed when one shows up; of 414 GitHub `source_url` values filed, none is odd): a local path holding a control character (PDF `--source`, a Drive file name, the image suffix route); a backslash in a query or fragment of a GitHub link is refused too; `https//github.com/o/r` matches no GitHub pattern and is filed as a page as today (`https:// github.com/o/r` holds a space and is refused); typed Drive links and Gmail `link`-kind candidates are not checked here (refused when their ticket is filed); the Gmail step report prints skipped links raw.
- **Changed outcomes**: `https://github.com/o/r//x`, `/orgs/x//`, `/o/r/./`, `https://github.com//o/r/blob/main/x.md` and `https://github.com//` were pages (filed), now refused; a `--source` that is no file and reads like a link now exits 2 where it exited 1 (file not found), also with a plain space in it; a link with a plain space gets the "control character" sentence (reused on purpose); a `file://` link with a space is not refused; `mailto:x@github.com` is newly refused.
- **Floor guard**: the new plain import lines carry no marker and extended lines keep theirs; `floor-guard.py` exit decides at verify. Tests-bite is on demand (step 7).
- **Judgment calls**: the PDF check applies to URL sources only; the check sits after the repo gate and arXiv refusal in `wiki-update.py`.
