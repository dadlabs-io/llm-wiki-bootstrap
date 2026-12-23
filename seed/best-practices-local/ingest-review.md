---
title: "Ingest review page"
date: 2026-12-22
tags: [best-practices, local, review-page]
layout: review-page.html
---

Build rule: `wiki-review-page.py` fills the layout named above (`review-page.html`): its `%…%` blanks from this file, its `%C:<role>%` colours from `colours.md`.

# Ingest review page

What the page of an ingest cycle fills in: a summary of what was read and what we think each source applies to, for a
discussion afterwards. Each source gets an answer and a note; its details sit below the table, with a link back.

The cycle writes these words into `review-page-data.txt` in the run folder, and `wiki-review-page.py` builds the page
from it.

| Blank | Fill |
|---|---|
| `%PROJECT%` | the project's name |
| `%TITLE%` | `Ingest review` |
| `%SEARCH%` | `An ingest review page: what an ingest cycle read, one row per source, each with an answer (discuss, card, hand off or nothing for us) and a note, with a link to its details below and a link back to the table. Dark navy with a cyan highlight.` |
| `%H1%` | `Ingest review` |
| `%INTRO%` | one line: the cycle and the notebook, how many sources were ingested, how many wait on the user's PDF (`Cycle <id> in <notebook>: N sources ingested; M wait on your PDF.`) |
| `%HOW%` | `Mark the rows you want to talk about and add notes. Afterwards we go through every row.` |
| `%TABLEHEAD%` | `What we ingested` |
| `%COLT%` | `What it says` |
| `%EXTRA%` | leave empty |

`%REPORT%`, at the bottom of the layout, is not yours to fill: the builder puts the run report there as a page section.
Delete it from the layout to leave the report off the page.

## The data

`review-page-data.txt` is one JSON object: `{"blanks": {…}, "figs": [...], "rows": [...], "sections": [...]}`. `blanks` holds the blanks
of the table above, by name without the `%`.

- `figs`: the figures in the header, each `{"v": <number>, "l": "<label>"}`, with `"hot": 1` for the one that needs the
  user (cyan). Sample labels: `ingested`, `filed`, `held`, `need your PDF`.
- `rows`: one per source ingested, in any order (the page groups them by folder and numbers them). Each row:
  - `slug`: the entry's file name without `.md`.
  - `line`: what the source says, in one line.
  - `sub`: the small grey line under it: what we should incorporate, or what it applies to; a likely duplicate or a
    contradiction goes here too.
  - `st`: the status shown in the table (`Filed`, `Staged`, `Held: unsure`); `w`: `1` to colour it as waiting.
  - `pick`: the suggested answer; `why`: the reason, one short clause.
  - `opts`: the answer options, always `["Discuss", "Card", "Hand off", "Nothing for us"]`.
  - `body`: the details, a list of paragraphs (a nested list of strings shows as bullets): what the source says, then
    what it means for us, marked as our reading.

- `sections`: headed lists after the table, each `{"h": "<heading>", "items": ["..."]}`; an empty list shows nothing.
  - `Waiting on you`: what was not ingested (failed, or to be saved as a PDF, and into which intake folder).
  - `Possible duplicates`: `I think <a> looks like <b>: <why>`.

The title, the link, the folder and the number of each row come from the entry itself; do not write them.
