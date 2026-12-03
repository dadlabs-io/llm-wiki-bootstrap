# Requirements: task #268, attach-pdfs falls back to the PDF's own title when the name fails

## Facts

### The request and what it rests on
- user confirmed (task #268 card, from improver pass 2026-12-01-mixed P10): "when the name gives no words or no match, convert the PDF and match its first title lines against waiting tickets by the same shared-word rule; and print the unmatched file names in the report so a failure's cause can be seen. Failing test first: a Medium.pdf whose text starts with a waiting ticket's title is attached (unmatched today). No paid run; re-install."
- user confirmed (Mark, 2026-12-01, on the card): he saves with Chrome's default name, usually the article title with dashes/spaces.
- found in `scripts/_pdf_match.py:83`: `match()` scores each PDF by `words(pdf.stem)` only. `words()` drops words of 2 letters or fewer and the `STOP` list, which holds "medium", "pdf", "part", "post" (line 27-29). `Medium.pdf` therefore yields no words and can never match.
- found in `scripts/_pdf_match.py:77-101`: the rule is `MIN_SHARED = 3` shared words, or one shared word of 5+ letters that no other ticket has and that is a whole URL-path segment of the ticket. A ticket is taken once; two equally good tickets make the PDF "ambiguous". `match()` returns the triple `(matched, unmatched, ambiguous)`.
- wiki `project/decisions/saved-pdfs-attach-to-their-waiting-intake-ticket-matched-by-title-2026-10-06.md`: "Two tickets equally close: listed as ambiguous. No match: listed as unmatched. Nothing is guessed." Rejected there: "an 'any word no other ticket has' rule" (attached "Agent memory survey.pdf" to "Handoff files between agent sessions" on the one word "agent"; fixed in `521f94b`). This change reverses neither; the fallback uses the same rule, so it does not bring the rejected one back.
- earlier change records: none on the matcher. The archived runs that mention `_pdf_match` name it only as a caller left alone (`240-loud-backlogs/plan.md:143`, `255-repo-link-gaps/plan-red-team.md:56`).
- wiki `project/architecture/20-ingesting-a-source.md:170` and `30-the-research-cycle.md:105` describe the matcher as by title words; no recorded Decision about matching on a PDF's text exists. Finding no earlier decision on text matching is itself a Fact.

### What Mark ruled (user confirmed, `checkpoints.md`, "Clarify: scope question", 2026-12-03)
- user confirmed (Mark chose "First lines + say why (Recommended)"; option text as shown to him): "When the name doesn't match, read the PDF's opening text (the title is there, after Medium's page header) and match that. And when a PDF still doesn't match, say loudly which file, how many waiting tickets it saw, and the closest one, so the next miss shows its cause."
- user confirmed, which text: the opening text of page 1, where the title sits after the page header (the two real PDFs read below have about 22 lines of furniture before the title). This settles the clarify Decision; it is no longer asked. Mark's own words: "I think you might have toi read the first line of the PDF to see which it matches by. they are frequently the title of the PDF page."
- user confirmed, the why line: an unmatched PDF's line in the existing `unmatched:` output of `wiki-triage.py attach-pdfs` says which file, how many waiting tickets it was compared with, and the closest ticket with its shared-word count. The exact format and the report wording are the plan's.

### Callers of what changes (searched across the repository)
- `match()`: called by `wiki-triage.py:358-362` (`cmd_attach_pdfs`, unpacks the triple, PDFs are real files found in intake folders), by `wiki-fetch-drive-folder.py:903-904` (unpacks the triple and uses `found[0][1]["path"]`), and by `tests/scripts/test_attach_pdfs.py` (three calls, each unpacking the triple).
- found in `wiki-fetch-drive-folder.py:904`: the Drive caller passes `Path(item["file"])`, a bare Drive file name with no file at that path (the download sits in a temp folder). Any code that opens the PDF inside `match()` would meet a missing file there. The Drive route already wrote the raw before matching.
- `waiting_tickets()`: called by `wiki-triage.py:299` (`cmd_save_list`), `:358`, the Drive caller `:903`, and the tests. It does not change.
- no other caller of either name in `scripts/` or `skills/` (the skills only name the command: `skills/wiki-triage/SKILL.md:21,33`, `skills/wiki-cycle/SKILL.md:99,192`, `skills/wiki-report/SKILL.md:104,298`).
- found in `scripts/wiki-triage.py:392-393`: today each unmatched PDF is already printed as `unmatched: <name>: no waiting ticket shares its title`, then a summary line `attached: N, ambiguous: N, unmatched: N`. The existing test checks only that "unmatched" and the file's name appear in the output.

### How a PDF is read today
- found in `scripts/wiki-fetch-pdf.py:123-209`: text comes per page from `pdftotext` (reading order), falling back to `pypdf`, then optional OCR. The file is a script with a hyphenated name that writes a raw under the notebook's `raw/` and a copy of the PDF; `cmd_attach_pdfs` runs it as a subprocess (`wiki-triage.py:372`) only for a PDF already matched. There is no function that returns a page's text without writing a raw.
- found in `tests/scripts/_samples.py:8`: `tiny_pdf(text)` writes a one-page PDF with one line of text.

### What a real saved Medium PDF's first page looks like
- found in `agentic-design/raw/2026-11-26-how-to-run-claude-like-a-tech-lead-not-a-senior-engineer-by.md`, page 1: 22 non-empty lines of page furniture come first (publication name, "Search", "Open in app", "Play Games", "Write", "Member-only story", then five tag lines: Claude Code / AI / Software Engineering / Programming / Developer Tools), then the title, then "Jerry PM Follow 12 min read" and the standfirst.
- found in `agentic-design/raw/2026-11-09-mcp-is-dead-dropping-mcp-by-lucas-mcgregor-the-leading-indic.md`, page 1: the same furniture, five tag lines, the title split over two lines with a tag between them ("MCP Is Dead" ... "Dropping MCP"), then the byline.
- consequence: the title is not among the literal first few lines of page 1. The card's fixture ("text starts with a waiting ticket's title") is shaped unlike both real pages. The plan's test needs a fixture with furniture and tags before the title.
- found in the same two raws: the Chrome default names were `How To Run Claude Like a Tech Lead, Not a Senior Engineer _ by Jerry PM _ CodeToDeploy _ Medium.pdf` and `MCP Is Dead. Dropping MCP _ by Lucas McGregor _ The Leading Indicator _ Medium.pdf` (their `source_url: file://...` lines).

### The 2026-11-26 failure: replayed, cause still unknown
- found in `agentic-design/_inbox/reports/2026-11-26/2026-11-26-02/` (scratchpad.md:27, :60; update.md:12; the report, line 15): "attach-pdfs: 0 attached, 4 unmatched", cause stated as "the tickets' titles carry an email subtitle run on or a Read-quote-by-on-Medium wrapper the PDF names lack". The unmatched file names are in none of these files, and the `attach-pdfs` output itself was not kept.
- found in this run's `checkpoints.md` (orchestrator replay): the four real tickets (agentic-design `_inbox/done/`, frontmatter as filed with `raw_path` cleared) against Chrome-style names built from the raws' titles: today's `match()` matched all 4, none unmatched or ambiguous. So the matcher works on such names. The 11-26 cause is unknown: the saved PDFs were deleted, so either the files had other names, or the tickets were not waiting tickets at the time (bucket, source, `raw_path`).
- consequence: no fix is claimed for 2026-11-26 beyond the why line, which shows the cause the next time it happens.
- found in the 2026-11-09 evidence (`2026-11-10-01/scratchpad.md:20`): "attach-pdfs ran 2026-11-09 (5 matched; Medium.pdf attached by hand after checking its text)".

### Rules that settle points (shown at confirmation, not asked)
- follows from the card, "when the name gives no words or no match": the fallback runs only for a PDF the name pass left unmatched. A PDF the name pass called ambiguous stays ambiguous; it does not fall back.
- follows from the card, "by the same shared-word rule", and the match() docstring, "each ticket taken once": the fallback uses the same words filter, the 3-word / unique-URL-segment rule, the same tie rule (two equally good tickets: ambiguous, neither touched), and offers only tickets the name pass did not take.
- follows from the card, "No paid run": no model call in the fallback and no wiki-triage eval run; its checks are `tests/scripts/test_attach_pdfs.py` cases, red then green.
- follows from the decision page's "Nothing is guessed" and the existing line "an unmatched or ambiguous PDF is listed, never guessed": a PDF whose text cannot be read (an image-only or damaged file) stays unmatched and is listed with that reason. It is not an error and not a failed run (`failed:` is for a conversion that fails after a match).
- follows from the matcher docstring and the test "an attached PDF leaves the bucket ... left where it is": reading the text to find a title writes nothing. No raw is made for a PDF that stays unmatched or ambiguous; a matched one is converted by the existing step unchanged.
- follows from Mark's why-line ruling above: the why line is added to the existing `unmatched:` output, which keeps its `unmatched:` word and file name (the existing test reads them), and it also says whether the PDF's text was read or could not be. The summary line keeps its form. With no waiting tickets it says 0 seen and no closest ticket. `wiki-cycle` Step 1.7 and `wiki-report` already say the unmatched go in the report and read the command's output, so no `SKILL.md` change is needed for the report wording. `--dry-run` runs the fallback too, since it only reads.
- decided by the run under the card's "convert the PDF" (local text read, no model, nothing sent anywhere): the text is read locally with the tools `wiki-fetch-pdf.py` already uses (pdftotext, pypdf). Which function carries this out, and whether it lives in `_pdf_match.py` or beside the extractor, is the plan's call.
- existing convention (global CLAUDE.md, "-RefreshOnly"): the change is installed by the standing refresh (`-RefreshOnly`, then `--mode status` installed and current); the usage page text for attach-pdfs is refreshed with `--phase docs`.

## Exclusions
- The Drive route (`wiki-fetch-drive-folder.py:903`) does not get the fallback. It passes a bare name, the raw is already made when it matches, and both incidents were intake folders. Its behaviour, including a call with a path that is not a file, stays exactly as today. (Reason: the card names attach-pdfs; Mark's recorded rule to keep scope tight.)
- No change to `waiting_tickets()`, `cmd_save_list`, `set_raw_path`, the 3-word threshold, the `STOP` list, or the X-handle rule. "medium" stays a stop word.
- No fix for the 2026-11-26 case (four Chrome-title names unmatched), whose cause is unknown, beyond the why line; no normalising of ticket titles (the wrappers the suggestion `...attach-pdfs-left.md` names) and no `--ticket <name> --pdf <file>` pairing option. That suggestion was accepted as task #268 with the same card but its Fix text is wider than the card; the card's change is the one built.
- No raw is written for a PDF that stays unmatched, and no ticket is touched for an ambiguous one.
- No OCR on the fallback read; a page with no extractable text is listed as unreadable.
- No change to any `SKILL.md` (wiki-triage, wiki-cycle, wiki-report): their wording stays true, and a SKILL.md change would need a paid eval run the card rules out. Only the usage page text may change.
- No new installed file (the install lists and `INSTALL-INVENTORY.md` are unchanged unless the plan adds a module).

## Decisions
None open. The text compared is settled above (Mark: page 1's opening text, title after the furniture). One risk the plan's tests must cover: page 1's tag lines (Claude Code, AI, Programming, ...) can add words to a wrong ticket's count, the 2026-10-06 "agent" false-match risk; the 3-word and ambiguity rules are the guard, so a test needs a tag-only overlap with a second ticket. How much of page 1 is "opening text" is the plan's call within Mark's ruling (the title must be inside it for both real pages).

## Size proposal (the six criteria, `Size:` line for checkpoints.md)
Size: small, conditional on criterion 2.
1. No open design decision: holds; no Decision is open, so the plan's "Decisions needed" is expected to be "none".
2. Nothing outside the change uses what it changes: holds only if `match()` keeps working unchanged for `wiki-fetch-drive-folder.py:904` (a bare name, no file) and the triple it returns, or the Drive file is brought into Scope. `match()` is called from the Drive script and the tests; the tests are inside Scope, the Drive script is not. If the plan changes `match()`'s signature or behaviour for a non-file path, this criterion fails and the run is full.
3. No schema change or migration: holds.
4. No write to live data outside the tests: holds (the fallback only reads PDFs; the writes it leads to, a raw and a `raw_path`, are the existing attach step, exercised on temp notebooks in the tests).
5. No file the review triage would rate HIGH: holds on the files expected (`_pdf_match.py`, `wiki-triage.py`: no auth, tokens, crypto, payments, external calls; a local `pdftotext` subprocess is not an external call).
6. No existing refusal changed: holds. "Unmatched and ambiguous are listed, never guessed" stays; the unmatched line gains words, not a different outcome.
Production files shown beside the criteria, not deciding: 2 expected (`scripts/_pdf_match.py`, `scripts/wiki-triage.py`), 3 if the plan puts a page-text reader in `wiki-fetch-pdf.py`; plus a usage-page edit (`skills/wiki-triage/wiki-seed/wiki-triage.md`, docs only) and the test file `tests/scripts/test_attach_pdfs.py`.

## Not found
- The 2026-11-26-02 `attach-pdfs` output with the four unmatched file names, and the four tickets as they stood then (dequeued since); the cause of that failure.
- Any PDF saved as `Medium.pdf`: the 2026-11-09 file is gone, so no real "Medium.pdf" first page was read; the two raws above (Chrome-title-named PDFs) are the real page-1 samples.
