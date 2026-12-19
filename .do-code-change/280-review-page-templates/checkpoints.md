## Requirements confirmation — 2026-12-19 (in progress, on Discord)

Size: full (open Decisions 1-4; proposed in plan.md)
Branch: features/280-review-page-templates (created 2026-12-19 on Mark's "prep, not roll out")
Plan review: ponytail only, on Mark's word ("do the design/arch portion and then have ponytail review it"); 11 plan errors applied, see plan-review.md. Plan written before the Decisions were answered, at Mark's request.

- Decision 1 (edit detection): Mark, 2026-12-19 19:42Z: "A that sounds good so we'd know when it's been changed" → A: keep hashes; untouched files follow the gold, edited ones are kept and named.
- Decision 2 (edited and newer): Mark, 19:42Z: "Yes default is to warn and NOT COPY of there are changes" → A as recommended: warn, keep the user's file, status current; copying only on an explicit `--overwrite-local <file>` (saves `.bak`, refuses if one exists). Read as A because "Yes" answered the recommendation; the flag is the only way a copy happens.
- Decision 3 (who asks): Mark, 19:44Z: "When we do a install update for the skill set it would ask if it wants to overwrite the changed template, if it's not changed we will overwrite it" → A: the update asks about each edited file (default No) and overwrites untouched ones. Updates are run by the Claude session (-RefreshOnly is the SOP), so the session asks from the installer's report; no prompt inside install-wiki.ps1. Told Mark: say if he also runs updates by hand in PowerShell, which would need B.
- Decision 4 (which files): Mark asked 19:45Z "Do we have 2 different templates" (answered: one template + two filled samples) and 20:03Z "Should we have 1 template or 1 separate for each"; recommended one (one layout, a fix made once), told him "I'm going with A ... Say if you want two instead" → A: `colours.md`, `review-page.html`, `review-pages.md`.

- Decision 4 refined: Mark, 20:04Z: "Even if we one template and the second template just includes it for now so it's built for2, but we only have 1 for not" → four files: `colours.md`, `review-page.html` (the one layout), `ingest-review.md` and `overnight-review.md`, each naming `layout: review-page.html` (a page cannot load another file, so the page template names its layout). plan.md steps 1, 4, 5, 6 rewritten in place.

All four Decisions answered; the follows-from list was in requirements.md, shown in the 19:3x write-up, no objection. Red-team: offered as optional (~$2-4), not asked for yet. Build waits for Mark's go.
