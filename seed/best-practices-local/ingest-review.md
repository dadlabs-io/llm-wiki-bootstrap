---
title: "Ingest review page"
date: 2026-12-20
tags: [best-practices, local, review-page]
layout: review-page.html
---

Build rule: copy the layout named above (`review-page.html`), fill its `%…%` blanks from this file and its `%C:<role>%` colours from `colours.md`.

# Ingest review page

What the page of an ingest cycle fills in. Each source gets a decision and a note; its details sit below the table, with
a link back.

| Blank | Fill |
|---|---|
| `%PROJECT%` | the project's name |
| `%TITLE%` | `Ingest review` |
| `%SEARCH%` | `An ingest review page: a summary table where each source gets a decision (discuss, file, card, hand off or reject) and a note, with a link to its details below and a link back to the table. Dark navy with a cyan highlight.` |
| `%H1%` | `Ingest review` |
| `%INTRO%` | one line: the cycle and the notebook, how many items need a decision, how many wait on the user's PDF (`Cycle <id> in <notebook>: N items need a decision; M wait on your PDF.`) |
| `%HOW%` | `Answer every row in the table, or click a title to read its details, answer there, and come back.` |
| `%TABLEHEAD%` | `Decide each item` |
| `%COLT%` | `Item` |
| `%EXTRA%` | the sections after the table: `Waiting on you` (what to save as a PDF, and into which intake folder) and `Possible duplicates` (`I think <a> looks like <b>: <why>`), each `<h2>` heading and a `<ul class="list">` |
| `%DATA%` | the object below |

## The data

`%DATA%` is one JavaScript object, `{"figs": [...], "rows": [...]}`.

- `figs`: the figures in the header, each `{"v": <number>, "l": "<label>"}`, with `"hot": 1` for the one that needs the
  user (cyan). Sample labels: `to decide`, `filed`, `need your PDF`, `possible duplicate pair`.
- `rows`: one per source, in table order. Each row:
  - `n`: the source's number; `url`: its link (the number links to it; `""` for none); `t`: its title.
  - `st`: the status shown in the table (`Filed (staged)`, `Needs your PDF`, `Not read`); `w`: `1` to colour it as waiting.
  - `pick`: the suggested answer; `why`: the reason, one short clause.
  - `opts`: the answer options, always `["Discuss", "File", "Card", "Hand off", "Reject"]`.
  - `body`: the details, a list of paragraphs (a nested list of strings shows as bullets): what the source says, then
    what it means for us.
