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

Load-bearing (non-binding opinion): lightly — a warn-only check that gets fewer false warnings; the raw and the quote side are untouched.
