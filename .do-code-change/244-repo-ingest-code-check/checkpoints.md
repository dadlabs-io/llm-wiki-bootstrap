# Checkpoints — 244-repo-ingest-code-check

## Run start — 2026-11-20
- Fixed point: HEAD `3eefe7e` (main), clean tree checked at session start (`git status --short` printed nothing).
- Task: #244, set `doing` ("do-code-change: clarify requirements").
- Mark: "so 244 next" (terminal) — picks the task; not a go for paid test runs.
- Budget: started 23:51:19Z, caps 2200 turns / 720 active minutes / $120 (cost a notice, Mark 2026-11-19).

## Requirements confirmation — 2026-11-20 (in progress, one question at a time)
- Decision 1 (what the repo raw holds): Mark chose "README + docs + main code (Recommended)". Then (2026-11-21), on learning raws are kept for good: "no its jkust the repo itself is useless to keep, the readme page is good, but the rest we dont need -- for repos can the rule be just the readme page and the url". Proposed: code saved only until the entry is filed (staged: promoted), then deleted; README, URL and commit kept. Mark: "oh opkay - I thought you meant stored forever in raw" … "yes pleawse - then continue". Recorded in requirements.md Decision 1.
- Decision 2 (wiki-fetch-repo.py changes): follows from Decision 1; to be shown in the follows-from list, not asked.
- Decision 3 (how main code is chosen, cap): asked; Mark stopped the dialog to clarify (the storage question above). Re-asked: Mark chose "Fixed rule, ~300 KB cap" (not the recommended 150 KB).
- Decision 4 (plain repo link no longer README-only; reverses #107): Mark chose "Always the repo fetcher (Recommended)".
- New question from Decision 1 (which doc files stay in the kept raw): Mark, 2026-11-22: "I think just the readme, although if there is something else thatr will be referenfces in the notes we could include taht as well. Or at least the link to the file in the repo that has it. Judgement call. That dfoable?" Proposed: keep README + docs the entry quotes or names + files the writer marks; every other file (code included) a permanent link at the commit. Mark: "yes please". Recorded in requirements.md Decision 1.
- Decision 5 (old tickets with a README-only raw): Mark chose "Re-fetch old README raws (Recommended)".
- Decision 6 (run the code?): Mark: "I meant to say HOW its main functions work." So the check is reading only (nothing executed), and it says how the repo's main functions work, from the code read.
- Decision 7 (worker unsure a repo is legit): Mark: "It could save it and ask me when its done. If its not being told and is an automatic it could include it in its report". Recorded as: the entry is saved staged (never promoted without Mark's yes) with the doubt written on it; at the end of the run the session asks Mark about it; an automatic (unattended) run lists it in its report's Needs you.
- Decision 8 (repo with no code): Mark chose "File it, say 'no code' (Recommended)".
- Decision 9 (repo with no README): Mark chose "Allow, entry says 'no README' (Recommended)".
- Decision 10 (where the check is recorded): Mark chose "A '## Code sanity check' section (Recommended)" — files read, how the main functions work, whether the code backs the README, the size summary.
- Decision 11 (new test cases): Mark chose "All five, (a)-(e) (Recommended)", as updated for his answers: (a) plain repo link with README claiming more than its code → code check section, gap stated; (b) waiting ticket with README-only raw re-fetched; (c) docs-only repo filed "no code"; (d) unsure repo saved staged with the doubt, Mark asked at the end / listed in an automatic run's report; (e) page, PDF, single-file GitHub link unchanged. The keep-README-quoted-docs-links trim after filing is covered by the fetcher's script tests. Cost estimate at plan time; no paid run without Mark's go.
- Follows-from list shown (not asked): wiki-fetch-repo.py changes (Decision 2, from 1), small wiki-update.py change (from 4), instruction changes in wiki-update / fetchers.md / wiki-triage / wiki-ingester, no framework-doc or agentic-design change. No objection.
- Size: full — the six small criteria fail: a script changes (wiki-fetch-repo.py, wiki-update.py), existing rules change ("never fetched again", README-only path), the fetcher makes an external call (likely HIGH in review). Shown to Mark, not objected to.
- Branch: features/244-repo-ingest-code-check — Mark: "it can go on its own branch if you want -- or yuou can go on its own branch iuf you would prefer" (left to the run; own branch chosen).
- Load-bearing opinion: this one mattered — Decision 1 changed twice and reshapes the fetcher.
- Requirements confirmation complete 2026-11-22.
