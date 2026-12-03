# Plan: task #268, attach-pdfs falls back to the PDF's own opening text when the name does not match

Classification: vertical slice. Step 1 already attaches a `Medium.pdf` end to end through `wiki-triage.py attach-pdfs`; the later steps add the tag guard, tighten what the fallback may and may not do, say why a file missed, then the docs.

## Problem Statement
A PDF saved as `Medium.pdf` has no usable words in its name (`medium` and `pdf` are stop words), so `attach-pdfs` can never match it, and the output never says why a file missed. Mark ruled: read the PDF's opening text when the name fails, and say which file, how many tickets it was compared with and the closest one.

## Solution
After the name pass, each PDF it left unmatched has its page 1 read locally and its words matched against the waiting tickets the name pass did not take, by the same shared-word rule (3 shared words, or one unique URL-segment word; best score wins; a tie is ambiguous). Page 1 carries the article's tag lines (Claude Code, Software Engineering, ...) before the title, and Medium prints the same tag list again at the end of the article (both real samples do); a page-1 line that recurs verbatim on a later page is dropped, so the tags cannot make a wrong ticket match. The fallback is a new function beside `match()`; `match()` keeps its signature and behaviour, so the Drive caller is untouched. Reading writes nothing. A PDF that still misses is listed with the file, the number of tickets compared and the closest ticket.

## Implementation Decisions
- **`match()` stays as is for callers.** Its scoring loop and its pick loop move into two private helpers (`_rank`, `_assign`) in the matcher module; `match()` calls them, and so does the new function. The word-to-ticket-count (df) is counted over all tickets, as in the name pass, and `taken` seeds `_assign` so a ticket the name pass took is never offered.
- **New function** (the signature pins the interface; the implementer does not choose it):
  ```
  match_by_text(pdfs, tickets, taken) -> (matched, unmatched, ambiguous, why)
  # why: {pdf: Why(read: bool, seen: len(tickets), closest: ticket | None, shared: int, error: str | None)}
  ```
  `taken` is the set of ticket paths the name pass matched. `pdfs` is only the name pass's `unmatched`; its `ambiguous` PDFs are never passed.
- **Reader** `opening_text(pdf) -> Opening(text, error)`, in the matcher module. It loads the PDF fetcher script by path inside the function, only when called (`importlib.util.spec_from_file_location`, as `test_arxiv_abs` does), never at import: the Drive caller imports the matcher module, and that script runs `_default_vault()` and `stdout.reconfigure` on import. It calls the fetcher's existing `has_command`, `extract_page_pdftotext` and `extract_page_pypdf`, one method for the whole file (pdftotext when present and page 1 comes back non-empty, else pypdf), and returns page 1's first `OPENING_LINES = 40` non-empty lines **minus any line that recurs verbatim (stripped) on pages 2 to `LATER_PAGES = 30`**. The page count comes from `pypdf`'s reader. No OCR. Any failure of reading the file (damaged file, no text on page 1) returns no text, and a damaged file comes back with its error's type name; a broken install (pypdf missing, the fetcher script not loadable) raises. It writes no file.
- **One word set per PDF.** `words(opening text)` (same filter and stop list as the name pass) is both what is matched and what the reported closest ticket is counted on; an unreadable PDF's closest is counted on its name words.
- **The line** (in the triage script, at the existing `unmatched:` print) keeps `unmatched: <name>: no waiting ticket shares its title` and adds, in parentheses: `PDF text read` or `PDF text could not be read` (followed by `(<error type name>)` for a damaged file), `compared with N waiting ticket(s)`, and `closest: <ticket path under _inbox> shares K word(s)` (or `no closest ticket` when N is 0 or nothing is shared). The summary line is unchanged.
- **Shared helpers**
  - uses: `words`, `waiting_tickets`, `MIN_SHARED` and the matching rule (via `_rank`/`_assign`) in the matcher module; `extract_page_pdftotext`, `extract_page_pypdf`, `has_command` in the PDF fetcher script (read-only, not edited); `where()` in the attach command.
  - `opening_text`: searched for `extract_page_pdftotext`, `pdftotext`, `PdfReader` across `scripts/`: only the fetcher script has them. Its pdftotext-then-pypdf choice is six lines inside `extract_hybrid`, interleaved with OCR and counters; not factored out, because that edits a third production file for no behaviour gain. Named, not migrated.
  - `lines_pdf` (tests): searched `tests/` for a multi-line, multi-page PDF builder: only `tiny_pdf` (one page, one line). See Out of Scope.
- **Cost, by arithmetic, no timing run:** per PDF the name pass left unmatched, one pdftotext call on page 1 plus one per later page up to 30 (at most 30 calls, about 21 for the real 22-page sample); the live buckets hold a handful to a few dozen unmatched PDFs at most. Ranking is PDFs x waiting tickets set intersections, the same cost as `match()` today; no per-ticket file read.

## Testing Decisions
Seam (pre-agreed in the plan brief from Mark's clarify ruling, to be confirmed at Change confirmation): new `check(...)` cases in `tests/scripts/test_attach_pdfs.py`, red then green, through `wiki-triage.py attach-pdfs` on a temp notebook (`run_triage`, as route 1 does) and through `_pdf_match` directly on temp PDF files (as the matcher-alone sections do). Run: `uv run python tests/scripts/test_attach_pdfs.py`, exit 0.
- **Fixture.** A new `lines_pdf(pages)` in `tests/scripts/_samples.py` (`pages` a list of line lists) writes a PDF with one text line per list item. The Medium fixture is built from it to look like the two real samples. Page 1: about a dozen furniture lines (publication name, "Search", "Open in app", "Play Games", "Write", "Member-only story"), five tag lines (Claude Code / AI / Software Engineering / Programming / Developer Tools), the title, then "Author Follow 12 min read" and a standfirst. A middle page of body text. The last page repeats the five tag lines, as both real PDFs do (page 20 of 22; page 7 of 9). A second fixture is shaped like the 2026-11-09 sample: tags (Mcp Server / AI Agent / AI) before the title, the title split over two lines with a tag between ("MCP Is Dead" / "Agentic Ai" / "Dropping MCP"), the tags repeated on a later page. Never a one-line `tiny_pdf`.
- Waiting-ticket data reuses `ticket(...)` and `setup(...)` already in the file; new tickets go in the new cases' own temp notebooks where `setup`'s four would interfere.
- manual: step 5 — the usage-page paragraph and the CHANGELOG row read against the printed line from step 4 (the page names the behaviour, not the exact wording of the line).
- manual: step 5 — nothing is installed. Deployment is held for task #269 (`-RefreshOnly`, then `--mode status`); the CHANGELOG row's Migration line says so. No install step here.

## Out of Scope
- The Drive route; it keeps passing a bare name to `match()`.
- No change to `waiting_tickets()`, `set_raw_path`, `MIN_SHARED`, `STOP`, the X-handle rule; no change to any `SKILL.md`; no new installed file (`INSTALL-INVENTORY.md` unchanged).
- No fix for the 2026-11-26 case beyond the why line; no ticket-title normalising; no `--ticket/--pdf` pairing option; no OCR on the fallback read.
- No edit to the PDF fetcher script.
- `tiny_pdf` is not touched, and its PDF assembly (about 12 lines) is repeated in `lines_pdf`: `tiny_pdf` is called by `tests/scripts/test_drive_files.py` and `tests/skills/wiki-cycle/check.py`, outside Scope. Folding it onto `lines_pdf` is a later change.
- A PDF whose tag lines do not recur on a later page (not what Medium prints, in either sample) keeps its tags in the count: they could then lift a lone wrong ticket to 3 shared words. Mark ruled "the same shared-word rule"; the 3-word floor and the best-score and tie rules still apply, and a wrong attach shows as an `attached:` line naming both. A running header that recurs on every page is dropped from page 1 too; that can only lose words (a miss, listed with its why line), never add them.

## Scope
- scripts/_pdf_match.py
- scripts/wiki-triage.py
- tests/scripts/test_attach_pdfs.py
- tests/scripts/_samples.py
- skills/wiki-triage/wiki-seed/wiki-triage.md
- CHANGELOG.md

## Invariants
- `match()`'s signature and its `(matched, unmatched, ambiguous)` result are unchanged for every caller, including the Drive caller, which passes a path that is not a file: pinned by the existing matcher-alone checks in `test_attach_pdfs.py` (`pm.match([Path("Agent memory survey.pdf")], ...)` on a name with no file) and the existing "Drive:" checks, all of which stay green and unedited.
- Unmatched and ambiguous PDFs are listed, never guessed: existing checks "two equally good tickets: the PDF is listed as ambiguous, neither ticket touched" and "an unrelated PDF is listed as unmatched and left where it is".
- One shared common word that is not a whole URL segment matches nothing: existing check "one shared word that is not a whole URL segment matches nothing" (the 2026-10-06 "agent" false match).
- A ticket that already has its raw is never a candidate: existing check "a ticket that already has its raw is never a candidate".
- An attached PDF leaves the bucket with its copy beside the raw, and a second run attaches nothing twice: the existing checks of that wording.
- Reading a PDF's text writes nothing: pinned by step 3's Failures (no raw for a PDF that stays unmatched or ambiguous).

## Decisions needed
none

## Steps
1. A PDF whose name gives no words is attached by its page-1 title — done when the new check in `test_attach_pdfs.py` passes. A notebook has the waiting ticket "How To Run Claude Like a Tech Lead, Not a Senior Engineer" (a Medium URL) and a `Medium.pdf` built from the first fixture sits in its bucket.
   - Expected: `attach-pdfs` prints `attached: Medium.pdf -> <ticket>`, the ticket's `raw_path` is set and its source URL kept, the raw holds the title text, the PDF leaves the bucket, the summary reads `attached: 1`. The same for the second (split-title) fixture and its ticket. With `--dry-run`: prints `would attach: Medium.pdf -> <ticket>`, no raw, no `raw_path`, the PDF still there.
   - Failures: none of its own (the refusals are steps 2 to 4).
   - Invariant: the existing route-1 and matcher-alone checks stay green unedited (a name that already matches is attached by name; `match()`'s result).
   - uses: `words`, `waiting_tickets`, the rule via `_rank`/`_assign`, the fetcher's extractors; new functions `match_by_text`, `opening_text`, `lines_pdf` (searched above, none existed).
   Trivial stakes: no

2. The tag lines cannot lift a wrong ticket — done when the new checks in `test_attach_pdfs.py` pass. blocked by: 1.
   - Expected: a notebook with the right ticket and a wrong one sharing four tag words ("claude", "code", "software", "engineering") and nothing else: `Medium.pdf` goes to the right ticket, the wrong ticket gets no `raw_path`.
   - Failures: the same notebook with only the wrong ticket waiting: `Medium.pdf` is listed `unmatched`, stays in the bucket, `raw/` gets no file and the wrong ticket has no `raw_path` (the tags recur on the last page, so they are not counted). The same for the second fixture's tags (Mcp Server / AI Agent) against a wrong ticket sharing them.
   - Invariant: the 3-word floor and the stop list are unchanged (the existing "one shared word" check stays green).
   Trivial stakes: no

3. The fallback stays inside the ruled rule — done when the new checks in `test_attach_pdfs.py` pass. blocked by: 1.
   - Expected: a ticket the name pass took is not offered to the fallback: a PDF named by that ticket's title is attached by name, and `Medium.pdf` whose text best fits the same ticket is listed unmatched (the first stays attached).
   - Failures: (a) a PDF the name pass called ambiguous (two equally good tickets by name) whose page 1 names one of them uniquely stays ambiguous and neither ticket is touched (no fallback for it); (b) a `Medium.pdf` whose text fits two waiting tickets equally is listed `ambiguous`, neither touched; (c) in (a), (b) and the unmatched case above, `raw/` holds no new file and the PDF is still in its bucket (reading wrote nothing).
   Trivial stakes: no

4. A PDF that still misses says why — done when the new checks in `test_attach_pdfs.py` pass. blocked by: 1.
   - Expected: for an unrelated readable PDF in a notebook with 4 waiting tickets, the output line starts `unmatched: <file>: no waiting ticket shares its title` and contains `PDF text read`, `compared with 4 waiting tickets` and `closest: <ticket path>` with its shared-word count (step 2's wrong-ticket-only case names that ticket as closest with its count). The summary line keeps its form (`attached: N, ambiguous: N, unmatched: N`).
   - Failures: a file that is not a readable PDF (garbage bytes named `Medium.pdf`) is listed `unmatched` with `PDF text could not be read`, exit code 0, nothing written, the file stays; a notebook with no waiting tickets prints `compared with 0 waiting tickets` and `no closest ticket` for a readable PDF.
   - Invariant: the existing checks that "unmatched" and the file name appear in the output stay green.
   Trivial stakes: no

5. The usage page and the changelog say it — done when read against step 4's printed line. Edit the "PDFs you saved" paragraph of the wiki-triage usage page (fallback to the PDF's opening text; the unmatched list names the file, the tickets compared and the closest) and add a CHANGELOG row dated today, "Changed (saved PDFs) (task #268)", with Why / What / Tests / Migration ("none to run now; not installed; task #269 deploys"). No `SKILL.md` edit.
   Trivial stakes: yes — documentation only; no behaviour a test could catch.

## Size check (the six criteria against this plan; shown, not deciding)
Caller searches, each run to the end (the first, whole-repo `_pdf_match` search was cut off by its time limit and is not relied on):
- `scripts/`, pattern `_pdf_match|pdf_match`: `_install_tooling.py:120,126` (the install manifests name the file), `wiki-fetch-drive-folder.py:903`, `wiki-triage.py:299,358`. `skills/`: no match. `tests/scripts/`: `test_attach_pdfs.py` only. `tests/skills/wiki-cycle/check.py` and `tests/skills/wiki-triage/check.py` for `_pdf_match|shares its title|attach-pdfs|attach_pdfs|unmatched`: no match (wiki-cycle's check uses `tiny_pdf` at :759-765, which is not changed).
- `cmd_attach_pdfs`, `attach-pdfs`, `attach_pdfs` in `scripts/`: defined and dispatched only in `wiki-triage.py` (`_run_state.py:409` loads the module by path but names no attach function).

1. Open design decision: `## Decisions needed` is none; the tag risk the requirements named is closed by step 2's guard, checked against both real samples (tags repeat on page 20 of 22 and page 7 of 9). Holds.
2. Every changed function is called only from files inside Scope: `match()` is called by `wiki-triage.py` (inside), `wiki-fetch-drive-folder.py:903-904` (outside Scope; signature and result unchanged, pinned by the Invariants) and the test (inside); `waiting_tickets`, `set_raw_path`, `words` unchanged; `cmd_attach_pdfs` only from its own dispatch; the new functions have no other caller; `tiny_pdf` is not changed. Holds, the Drive caller seeing an unchanged `match()`.
3. Schema or migration: none. Holds.
4. Write to live data outside the tests: none; the fallback only reads, the attach step is the existing one, exercised on temp notebooks. Holds.
5. A file rated HIGH (auth, authz, sessions, tokens, crypto, payments, external calls): none; a local `pdftotext` subprocess is not an external call. Holds.
6. Existing refusal changed: none; "unmatched and ambiguous are listed, never guessed" stays and the `unmatched:` line gains words only. Holds.
Production files in Scope: 2 (`scripts/_pdf_match.py`, `scripts/wiki-triage.py`); also touched: 2 test files, the usage page and `CHANGELOG.md`.
