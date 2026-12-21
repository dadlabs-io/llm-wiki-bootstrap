---
title: "Colours for review pages"
date: 2026-12-20
tags: [best-practices, local, colours]
---

# Colours for review pages

The one place the colour values exist. The page layout (`review-page.html`) holds a named placeholder, `%C:<role>%`, for
every colour; when a page is built, each placeholder is replaced by the value written here. This file is yours:
change a value and the next page you build uses it.

A role under "Light and dark" is written into the page as `light-dark(<light>,<dark>)`. A role under "Both themes" is
written as its one value. Keep each value in backticks, as it is below.

## Light and dark

| Role | Light | Dark | Used for |
|---|---|---|---|
| `bg` | `#ffffff` | `#0f1221` | the page background, the input fields |
| `ink` | `#1a1f36` | `#e9ecf1` | the main text |
| `ink2` | `#3b4260` | `#c9cfdb` | the text of the details |
| `mut` | `#5a6179` | `#9aa4b2` | small labels, the table head, the note |
| `line` | `rgb(26 31 54/.14)` | `rgb(255 255 255/.12)` | rules and borders |
| `card` | `#f6f7fb` | `rgb(255 255 255/.04)` | the details cards |
| `prim` | `#1a1f36` | `#2c3557` | the number buttons |
| `acc` | `#0e7490` | `#61dafb` | the highlight: the chosen answer, focus rings |
| `acc-ink` | `#ffffff` | `#0f1221` | text on the highlight |
| `acc-soft` | `#e0f4fa` | `rgb(97 218 251/.14)` | the soft highlight behind a waiting status |
| `acc-txt` | `#0b5a70` | `#61dafb` | highlighted text and links |
| `pill` | `#e9ecf4` | `rgb(255 255 255/.08)` | the status pill |

## Both themes

| Role | Value | Used for |
|---|---|---|
| `band` | `#1a1f36` | the navy header band and the sticky bar |
| `band-ink` | `#e9ecf1` | the text on the band |
| `band-ink2` | `#c9cfdb` | the intro text on the band |
| `band-mut` | `#9aa4b2` | the small text on the band |
| `band-acc` | `#61dafb` | the cyan on the band |
| `prim-ink` | `#e9ecf1` | the number on a number button |
