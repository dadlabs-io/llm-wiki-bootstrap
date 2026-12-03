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
