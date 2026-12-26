---
title: "Overnight questions page"
date: 2026-12-20
tags: [best-practices, local, review-page]
layout: review-page.html
---

Build rule: copy the layout named above (`review-page.html`), fill its `%…%` blanks from this file and its `%C:<role>%` colours from `colours.md`.

# Overnight questions page

What the morning page after an overnight run fills in. Each question the run stopped on gets an answer and a note; its
background sits below the table, with a link back. The page ends with what was done and what was not.

When you publish it, use a new artifact for each run (its rows save under `Q1`, `Q2`, so an earlier run's artifact
would show old answers on new questions) and declare `{db:{}}`, which lets the page save the marks.

| Blank | Fill |
|---|---|
| `%PROJECT%` | the project's name |
| `%TITLE%` | `Overnight questions` |
| `%SEARCH%` | `A morning page after an overnight run: a summary table of questions with options A, B, C and a note each, a link to each question's background below and a link back. Ends with what was done and what wasn't. Dark navy with a cyan highlight.` |
| `%H1%` | `Overnight` |
| `%INTRO%` | one line: what ran, and how many questions it stopped on, naming the one that blocks the finish (`The change ran overnight: built, tested and reviewed. It stopped on N questions; one blocks the finish.`) |
| `%HOW%` | `Answer every question in the table, or click a question to read its background, answer there, and come back.` |
| `%TABLEHEAD%` | `Questions for you` |
| `%COLT%` | `Question` |
| `%EXTRA%` | the sections after the table: `Done overnight` (what was built, tested, reviewed, filed) and `Not done, and why`, each `<h2>` heading and a `<ul class="list">` |
| `%REPORT%` | leave empty |
| `%DATA%` | the object below |

## The data

`%DATA%` is one JavaScript object, `{"figs": [...], "rows": [...]}`.

- `figs`: the figures in the header, each `{"v": <number or text>, "l": "<label>"}`, with `"hot": 1` for the one that needs
  the user (cyan). Sample labels: `questions`, `done overnight`, `not done`, `spent`.
- `rows`: one per question, in table order. Each row:
  - `n`: `Q1`, `Q2`, and so on; `url`: `""` (a question has no link); `t`: the question, ending in a question mark.
  - `st`: the status shown in the table (`Blocks the finish`, `Blocks the review`, `Your call`); `w`: `1` to colour it
    as blocking.
  - `pick`: the suggested answer; `why`: the reason, one short clause.
  - `opts`: the answer options, always `["A", "B", "C", "Other"]`.
  - `body`: the background, a list of paragraphs, then one nested list of strings, one per option (`A. Approve it: the
    line isn't ours`), so the user sees what each letter means.
