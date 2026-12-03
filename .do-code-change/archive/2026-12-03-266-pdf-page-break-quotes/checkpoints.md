# Checkpoints — 266-pdf-page-break-quotes

Fixed point: 7a52a7d (main, clean tree at the run start, 2026-12-03). Run budget started (caps from the signed
`.claude/do-code-change.json`, cost a notice).

## Change confirmation — 2026-12-03

Small path: requirements, plan and size put together, one question per prompt (AskUserQuestion). Mark's answers,
verbatim from the dialog:

1. Which bare number beside a page heading is ignored: "Any bare number (Recommended)" — requirements Decision 1 as written.
2. Which side: "Both sides (Recommended)" — Decision 2 as written.
3. Docs and framework-version: "Update docs, bump to 23 (Recommended)" — Decision 3 as written, and plan Decision needed 1 = yes
   (`framework-docs/wiki-frontmatter-best-practices.md` 22 → 23). Mark added in the terminal: "top be clear for #3 I meant to
   say 1 =- yourt recommendation" (his answer is the recommendation, as recorded).
4. Size: "Small (Recommended)". The planner's strict reading missed two criteria: the version question (now answered) and
   indirect callers (`wiki-update.py` gate and `--regate`, `wiki-lint-mechanical.py`, through `check_entry_body`, files not
   edited, fewer false warnings by design). Both were put to Mark in the question; he chose small.
   Size: small
5. Trivial stakes: "Yes, both trivial (Recommended)" — steps 5 (read-only live proof) and 6 (docs) exempt from the mutation
   run; steps 1-4 no.
6. Which raws: "Every text raw (Recommended)" — Decision 4 as written.

`follows from` Facts: shown in requirements.md; none objected to. Branch: stays on main (small path; none asked for).
Seams A-C in plan.md's Testing Decisions confirmed with the plan.

## Standing instruction from the requester — 2026-12-03

Mark, terminal, verbatim: "I'm headed to bed. Can you proceed with the assigned task(s) and can you create a web page with any assumptions and or questions you have and I can review in the morning (leave place for notes to be added, and include your recommendations). I trust your judgement in deciding so you can move forward. Be sure to include your project name in the title so I know whose questions are who's. Can you then do a /wrap-up so we dont worry about lost context overnight when it clears things out? Any questions before I go?"

How the run reads it: later checkpoints (a fix round, a Pre-finish named FAIL) are decided by the run on its recommendation and listed on the morning page for Mark to reverse; the Finishing decision on main with verify PASS is `keep` (no question, per the workflow); nothing is installed (#269); /wrap-up runs at the end.

## Implement — 2026-12-03

- Step 5 live proof (developer's run, full commands in implement-log.md "Step 5"): agentic-design
  `raw/2026-10-05-22573675ada52a8ca8a97a1a4b4326b2f208a071.md`, the sentence "This work demonstrates that AI systems can
  notice anomalies in primary biological data and surface them as a human expert would, easing the curation bottleneck in
  genome mining at a large scale." (raw lines 94-102, the number `2` at line 96, `## Page 3 (pdftotext)` at line 99).
  Before (7a52a7d code): 1 "worded differently" warning. After: 0. With "easing" changed to "hindering": 1 warning after the
  change. The raw's sha256 unchanged.
- Orchestrator re-ran the suites fresh: test_quote_page_breaks.py 55/55, test_quote_check.py 40/40.
- Ruling, decided by the run under Mark's 2026-12-03 instruction (on the morning page): the hand-mutation survivor M24 (a
  level-1 `# Transcribed from` section is not ended by a `## Page` heading, so fetcher headings inside it would stay) gets no
  handling and no test. The documented form is `## Transcribed from` (skills/wiki-update/fetchers.md), and Mark's #255 rule
  is "flag bad input, don't chase every form". Survivors M5, M8, M9, M26 are equivalent (implement-log.md).

## Review round 1 and fix round 1 — 2026-12-03

- Round 1: Standards FINDINGS (standards-1 important PY9, the read_raw_text test discarded check_entry_body's result;
  standards-2 nit N2, `_PAGE_NUMBER_RE` name; standards-3 suggestion R4, nesting in drop_page_breaks), Spec CLEAR, Change
  risk not run (no HIGH file). Per-file blocking list: 1 of 1 in tests/scripts/test_quote_page_breaks.py. The reviewer's
  first report used "minor" (the orchestrator's brief named that label wrongly); the ledger refused it and the reviewer
  relabelled the two as nit and suggestion.
- Fix round 1 (inline by the orchestrator; the small path's one fix round). Decided by the run under Mark's 2026-12-03
  instruction (the frozen-test change the TDD skill asks to confirm):
  - standards-1: the frozen test `read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged` now keeps the body
    check's result and asserts no quote warning, its quote spanning the page 2-3 break of the file raw; re-frozen with
    `--unfrozen-reason` (strengthened, no assertion removed). Bite: with the drop removed from check_quotes, that check
    and 5 others failed (50/56); restored, 56/56. Search for the pattern: the only other `check_entry_body` call in the
    file (`check_entry_body_keeps_a_page_break_misquote_a_warning`) already asserts its result.
  - standards-2: `_PAGE_NUMBER_RE` renamed `_BARE_DIGITS_RE` (both uses; no other file names it, Grep of scripts/ and tests/).
  - standards-3: first left open, but `review-ledger.py fixed` refused an item with no verdict and a wontfix needs an
    fp-check FALSE POSITIVE line, which a true suggestion cannot get. Taken instead: the nearest-non-blank search moved to
    a private `_nearest_non_blank(lines, i, step)` beside `drop_page_breaks` (not a shared helper: no look-alike in
    scripts/, the transcription split walks lines differently). Behaviour unchanged: test_quote_page_breaks.py 56/56.

## Review round 2 and Pre-verify — 2026-12-03

- Round 2 (focused): Standards CLEAR, Spec CLEAR, Change risk not run; 0 findings. The reviewer first wrote its three
  "resolved" confirmations as unlabelled bullets; the ledger refused them and the reviewer moved them under `Checks made:`.
  Spec lens Unverified (carried from round 1, unchanged line): `splitlines()` splits at a form feed U+000C, which plan.md
  called "kept"; the fetcher writes `-nopgbrk`, so no raw holds one. On the morning page.
- Pre-verify ruling (orchestrator): `review-ledger.py query --cap 1` (the small path's one fix round) halted with "round 2 is
  past the cap of 1", counting the confirming review round, not fix rounds. WORKFLOW.md's Pre-verify command is written
  `--cap 3`; run as written it prints `met - no open blocking item, every verdict current (1 closed, 2 non-blocking), 2
  round(s)`. One fix round was used, the small path's allowance, and no second one is needed, so the run goes to verify.
  The ambiguity goes to agent-builder as a skill suggestion.

Load-bearing (non-binding opinion): lightly — a warn-only check that gets fewer false warnings; the raw and the quote side are untouched.

## Finishing decision — 2026-12-03

keep — verify VERDICT: PASS (verification-result.md), on the branch the run started on (main). No question asked; Mark's
standing instruction of 2026-12-03 (recorded above) applies. Nothing installed (deployment is task #269). Record tags:
`code-change`, group skills, specific tag `wiki-update`; it revises no earlier recorded change.
