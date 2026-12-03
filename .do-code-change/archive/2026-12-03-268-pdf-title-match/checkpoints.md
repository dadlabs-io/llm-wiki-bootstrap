# Checkpoints — 268-pdf-title-match

Fixed point: 08120a2 (main, clean tree at the run start, 2026-12-03). Run budget started (caps from the signed
`.claude/do-code-change.json`, cost a notice). Task #268 set to doing.

## Clarify: scope question — 2026-12-03

Clarify's draft found the 2026-11-26 PDFs carried Chrome-title names that should have matched by name. Put to Mark:
say-why only / both / fallback as on the card / park. Mark, verbatim: "I think you might have toi read the first line
of the PDF to see which it matches by. they are frequently the title of the PDF page. IUs thge problem in matching it
back?"

Orchestrator replay (session scratchpad `replay_1126.py`): the four real tickets from agentic-design `_inbox/done/`
(`3-2026-10-30-001853-…ponytail…`, `…115014-…harness…`, `…115016-…plugin…`, `…115017-…tech-lead…`), their frontmatter as
filed with raw_path cleared, against Chrome-style names built from the raws' titles (e.g. "How To Run Claude Like a Tech
Lead, Not a Senior Engineer _ by Jerry PM _ CodeToDeploy _ Medium.pdf"): today's `match()` matched all 4, none
unmatched or ambiguous. So the matcher works on such names; the 11-26 cause is unknown (the saved PDFs were deleted):
the files had other names, or the tickets were not waiting tickets (bucket, source, raw_path).

Put again: first lines + say why / first lines only / say why only. Mark: "First lines + say why (Recommended)".
Option text as shown: "When the name doesn't match, read the PDF's opening text (the title is there, after Medium's
page header) and match that. And when a PDF still doesn't match, say loudly which file, how many waiting tickets it
saw, and the closest one, so the next miss shows its cause."

This settles clarify's Decision (which text): the opening text of page 1, where the title sits after the page header
(the two real Medium PDFs read by clarify have ~22 lines of furniture before the title).

## Change confirmation — 2026-12-03

Shown: requirements (no open Decisions), plan.md (steps 1-5, seam: new checks in `tests/scripts/test_attach_pdfs.py`
with a `lines_pdf` Medium-shaped fixture; step 5 `Trivial stakes: yes`, steps 1-4 no), size criterion by criterion
(all six hold; 2 production files). Put as one choice (build as planned on the small path / full path). Mark: "Build as
planned (Recommended)".
Size: small
Branch: stays on main (small path; none asked for). Seam and step 5's trivial stakes accepted with the plan.
Post-plan (small): the six criteria re-checked against plan.md and its caller searches (plan.md "Size check"); none
fails. Load-bearing (non-binding opinion): lightly — a read-only fallback inside one command; the Drive caller's
`match()` is unchanged and pinned.

## Review round 1 and fix-round rulings — 2026-12-03

Prescan (before the round): 4 dates in test comments, fixed by the orchestrator; two frozen tests re-frozen with
`--unfrozen-reason` (docstring of the `split_title_pdf` helper only); check-freeze PASS. Read-only guard PASS.
Round 1: Standards FINDINGS (1 important, 10 suggestion, 6 nit), Spec FINDINGS (2 suggestion, 1 nit), Change risk not run
(no HIGH file). Blocking: 1 of 1 in scripts/_pdf_match.py.

Rulings (orchestrator; standards-1 and spec-1 pull opposite ways, settled together on Mark's standing "fail loudly"
rule, #255 and today's #265 answers):
- standards-1 + spec-1: a broken install (pypdf missing, fetcher not loadable) keeps raising loudly; plan.md's Reader
  line is rewritten to say so ("any failure of reading the file returns None; a broken install raises"). The per-file
  catch stays, but the cause is kept: `why` records the exception's type name and the line reads `PDF text could not be
  read (<TypeName>)`. Both addressed.
- Do: standards-2 (two named readers, one `if`, no E731), -4 (NamedTuple for why), -5 (drop the unused `read=`
  parameter), -6 (docstring names the stdout reconfigure), -8 (name the first page object number), -9 (delete the
  process-history comment and the `# Step N:` labels), -10 (one plural helper), -11/spec-2 (the real count), nits -12,
  -14, -15, -16, -17 (a line recurring only on page 31 stays), spec-3 (pages 2 to 30).
- Left open, non-blocking: standards-3 (plan.md decided an unreadable PDF's closest is counted on its name words; the
  line still helps), standards-7 (tiny_pdf's shared writer: plan.md Out of Scope, callers outside Scope), standards-13
  (two near-duplicate tests read clearer apart).
- Spec Unverified (closest may name a taken ticket; name-ambiguous candidates not reserved): no change; requirements
  hold literally, recorded here.

## Review round 2 and Pre-verify — 2026-12-03

Fix round 1 committed (80e0adb); `review-ledger.py fixed` exit 0; prescan clean; check-freeze PASS; suites 56/56 and
Drive 21/21. Round 2 (focused): every addressed round-1 finding confirmed fixed; 10 new non-blocking (Standards 2
suggestion 4 nit, Spec 2 suggestion 2 nit); read-only guard PASS. Pre-verify: `review-ledger.py query --cap 3` printed
`met - no open blocking item, every verdict current (1 closed, 29 non-blocking), 2 round(s)`.
Ruling (orchestrator): no second fix round (it would move the run to full for wording only). The true wording slips are
fixed after the finish as a docs-only commit (WORKFLOW Scope: a docs-only change goes straight to finishing): spec-6 (the
CHANGELOG and usage page say the type name is on every unreadable line; the code gives it only for a damaged file),
spec-7 (the CHANGELOG's case count), spec-4 (plan.md's Reader signature). The test-only suggestions (standards-18/19,
spec-5) and the nits stay open, non-blocking.

## Verify 1 and fix round 2 — 2026-12-03

Verify (architect, fresh): VERDICT: FAIL — bar-unmoved. `floor-guard.py --base 08120a2` exit 1, two `silenced-checker`
moves: the new `# noqa: BLE001` on `_pdf_match.py`'s per-file `except`, and the widened `from _samples import lines_pdf,
tiny_pdf  # noqa: E402`. Every other layer PASS (tests-bite off by the project setting). floor-guard has no approval route
for a silenced checker (`--approvals` is for deleted tests only). Routed to implement as fix round 2 by the orchestrator;
the repo runs no linter (no ruff config), so both markers silenced nothing: the `except` keeps a plain comment, the
original `tiny_pdf` import line is restored unchanged and `lines_pdf` imported on its own line. floor-guard re-run: exit 0
clean.
Size: full — second fix round (the small path allows one; the rounds already spent count toward the full ceiling of 3).
The same round fixes the true wording slips round 2 found, so no docs-only commit is needed after the finish: spec-6
(CHANGELOG and usage page: the type name only when the file itself failed to open), spec-7 (CHANGELOG: 19 test
functions, 38 checks), spec-4 (plan.md's Reader signature returns `Opening(text, error)`). Suite 56/56; check-freeze PASS.
spec-4's verdict stays `open` in the ledger although plan.md was corrected: plan.md lives in `.do-code-change/`, which
`review-ledger.py fixed` leaves out of the diff, so it refused "addressed" ("did not move"). Non-blocking.

## Review round 3 and Pre-verify 2 — 2026-12-03

Round 3 (focused on fix round 2): spec-6, spec-7, spec-4 confirmed fixed; 5 new non-blocking (Standards 3 nit, Spec 2
suggestion), all on wording: the docs' "when the file itself failed to open" is narrower than the code (the type name is
set for any exception while reading, opening or extracting; a page that fails to extract inside the fetcher gives none).
Read-only guard PASS. Pre-verify first printed standards-1 STALE (fix round 2 changed its line's comment only); the
orchestrator re-read `_pdf_match.py:141-158`, the fix holds, verdict re-set addressed. Query then: `met - no open
blocking item, every verdict current (1 closed, 34 non-blocking), 3 round(s)`.
Ruling (orchestrator): the full path's round ceiling (3) is reached; the wording findings (standards-24, spec-8, spec-9)
are fixed after the finish as a docs-only commit ("when the file could not be read"), the rest stay open non-blocking.

## Finishing decision — 2026-12-03

keep — verify VERDICT: PASS (verification-result.md), on the branch the run started on

Evidence: verification-result.md (re-verify at HEAD e079715) shows PASS on every layer, tests-bite off by the project's on-demand setting. Record tags: `code-change`, group skills, `wiki-triage` (new row). Revises an earlier recorded change: none. parked.md: none. Not pushed, not installed (task #269 deploys). The orchestrator commits round 3's docs-only wording fix (standards-24, spec-8, spec-9: CHANGELOG.md and the wiki-triage usage page) after this finish.
