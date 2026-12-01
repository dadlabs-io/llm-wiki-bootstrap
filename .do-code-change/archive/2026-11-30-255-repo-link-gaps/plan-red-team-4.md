# Red-team round 4 — 255-repo-link-gaps (plan.md revised for the round-3 answers and Gmail link kinds, 4363183)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`; the architect re-checked the reviewer's attacks and added read-only probes. Read-only guard PASS (792 files, HEAD unchanged). Round 3's four items were applied as Mark answered (R3-1 A in steps 14-16; R3-2 in steps 2 and 4; R3-3 in step 17; R3-4 A in the tidy table and Out of Scope). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (ranked)

### R4-1 — A hidden character in a Drive file name still reaches unescaped writers (Fix class: plan error)
- **Claim:** `save_file_raw` escapes the name once and writes it everywhere; the file is still queued, nothing skipped for its name (Implementation Decisions "Drive, the name"; step 15; Invariants).
- **Fails if:** (PDF kind) `download_drive_file` replaces only `<>:"/\|?*` (`wiki-fetch-drive-folder.py:823`), so the local path keeps U+2028; it goes as `--source` to the real `wiki-fetch-pdf.py` (`:856-857`), which step 10 makes refuse a control character with exit 2; `save_file_raw` raises (`:863`), the item counts failed (`:922-925`). Step 15's fake PDF fetcher cannot see this. (Image kind) `image: {keep.name}` and the markdown image link are written raw (`:880-881`); `keep` takes its suffix from the name (`:877`); probed: `Path("a<LS>title: x.png<LS>image: evil").suffix` is `.png<LS>image: evil`, and `splitlines()` yields injected `title:` and `image:` lines. A hidden character before the extension leaves the suffix clean, so a natural test passes while the hole stays. (C0 on Windows) `\n` stays in the local name (`:830`); Windows probably rejects it and the item fails; untested.
- **Fix:** `download_drive_file` also replaces control characters in the local file name (the shared `CONTROL_CHARS` class, `-` as replacement). Step 15 adds a PDF-kind test through the real PDF fetcher and an image-kind test with the hidden character in the extension.

### R4-2 — The "run once" mutant is equivalent under dot-first order (Fix class: plan error)
- **Claim:** step 19's mutant "the dot drop and trailing-empty drop run once instead of repeating" is killed by step 2's mixed forms.
- **Fails if:** dots are dropped first (the order step 4 lists): one pass already cleans `/o/r//.`, `/o/r/./.`, `/o/r/.//`, `/o/r/./?tab=readme`, so the mutant survives every test.
- **Fix:** state the order in step 4; define the mutant as "trailing-empty drop before the dot drop, one pass" (killed by `/o/r//.`), or mark "once" equivalent in advance.

### R4-3 — Gmail's stripped link is never rebound; ticket test too weak (Fix class: plan error)
- **Claim:** step 14: a clean link is used stripped everywhere after the check; ticket tests assert no extra frontmatter line.
- **Fails if:** `_raw_for` writes `q(cand['url'])` from the candidate dict (`wiki-fetch-gmail.py:739, 777`), so stripping only a local variable leaves the raw's `source_url:` with a trailing U+2028; and a test checking only "known keys once" passes, since `splitlines()` then yields a blank, keyless line.
- **Fix:** `cmd_queue` rebinds the stripped link before `_raw_for` and the queue call (e.g. `c = {**c, "url": stripped}`); step 14's tests compare the whole frontmatter line list to the exact expected list, and the raw's `source_url:` line to the stripped link.

### R4-4 — The Gmail step report prints skipped links raw (Fix class: choice)
- **Claim:** an unapproved candidate's link is not checked; nothing of it is written or passed on; a skipped link is recorded in `deferred`.
- **Fails if:** read as covering the step report: skipped and deferred rows keep the raw URL (`wiki-fetch-gmail.py:772, 788`), and `render_md` prints `{r['url']}` unescaped in the Skipped, Deferred and candidates tables (`:562, 566`), escaping only titles and reasons with `cell()`. A U+2028 or U+0085 breaks a markdown row in `email-fetch.md` (not frontmatter, not a ticket).
- **Options:** (a) escape `url` through `escape_controls` in `render_md` and the `_row` call, a few lines in a scope file; (b) leave the report and say so in Risks. The unapproved-unchecked call itself holds: none of those links reaches a raw or a ticket.

### R4-5 — The Gmail batch-status assertion (Fix class: plan error)
- **Claim:** a bad candidate counts as failed (status `partial`, exit 1).
- **Holds against the script** (`failed += 1` at `:786`, status at `:794`, exit at `:797`), but step 19's "skip turned into a stop" mutant does not kill a missing increment.
- **Fix:** step 14's test reads `email-fetch.json`'s `status` and the process exit code; add the mutant "skip branch without `failed += 1`".

## What holds up
- The ticket side: `wiki-list-add.py` writes `source:`, `title:`, the heading and `**Source**:` raw (`:253, 259, 273, 275`) and builds file name and `raw_path` from ASCII slugs; with the escaped title and stripped link passed in, the ticket is clean. `wiki-dequeue.py` reads `^source:\s*(\S+)` with `re.M` (`:120`), not injectable once the value is clean.
- Escape-then-cut keeps a cut code on one line; every `str.splitlines()` separator lies inside the shared class.
- Gmail: the single batch loop, unapproved candidates unchecked, `partial` with exit 1 (`:769-797`) match the plan; `q()` writes U+0085, U+2028, U+2029 and DEL raw; `link`-kind links reach `wiki-list-add.py` unescaped today.
- Mixed dot-and-empty tails: dot-then-empties gives the clean link for all four forms.
- The kept `_NEG` test: `_NEG` is module-level (`tests/skills/wiki-update/check.py:778`), `check.py` imports only the standard library, and `test_left_undone_fixture.py:86-87` loads a `check.py` the same way; adding `only` makes an only-only sentence match. `overstat` is already in `_DOUBT` (`:787`), so the widening changes only the code-check branch. The plain-script test style fits the layout.
- The three typo forms: probed, all return None / None / False today (filed as pages) and the tidy returns them as typed — Mark's R3-4 trade-off, stated.
- Standing rules: one model case plus a PENDING row is Mark's q2 answer (`tests/skills/README.md:3`), a recorded trade-off.

## Could not assess
- Whether `tests/scripts/` files are collected by one runner at verify or run as scripts (existing files run themselves); confirm at verify.
- Whether `wiki-fetch-page.py` writes a page `title` holding U+2028 raw (`_q` is `json.dumps(..., ensure_ascii=False)`), and `wiki-update.py --title` unchecked: not links, outside the stated scope; a candidate follow-up.
- Windows rejecting a C0 character in a Drive local file name (part of R4-1): not run.
- Whether the case-writer's must-reject sentences hold another `_NEG` word besides `only` (not written yet); step 19's `only` mutant catches it.
- No standing rule found: strip-before-check, paths checked not stripped, `link` kinds treated like `email`, a Gmail skipped email still archived by `cmd_archive` (existing behaviour for any failed candidate).

VERDICT: KILL-ASSUMPTIONS FOUND — one reviewer run, five ranked items (R4-1 and R4-2 probed or traced by the architect); the project was not changed.
