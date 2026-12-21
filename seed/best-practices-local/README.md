---
title: "Local changes to the framework docs"
date: 2026-11-19
tags: [best-practices, local, framework-contract]
tier: self
confidence: high
standalone: "the folder's guide: nothing links to it by design"
framework-contract: true
framework-version: 1
---

# Local changes

This folder is for your own changes to the framework docs in `wiki/best-practices/framework/`.

This README is a framework file. It is replaced on update, so do not edit it. Put your changes in files beside it.

- Name a file after the framework doc it changes (`wiki-authoring-best-practices.md` for a change to that doc).
- A change for every wiki on this machine goes in the global toolset's `wiki/best-practices/local/`.
- A change for this wiki only goes in this wiki's `wiki/best-practices/local/`.
- When unsure which, ask the user.

## Review-page files (the global toolset only)

In the global toolset's copy of this folder, the install also creates four files when they are missing: `colours.md` (the colours by role), `review-page.html`
(the one page layout), and `ingest-review.md` and `overnight-review.md` (what each page fills in). They are yours to
edit. A refresh replaces a copy only while it is still a version the framework shipped; a copy you changed is left as it
is and named in the summary as `edited, kept: <file>`. To take the framework's copy over yours, run
`new-wiki.py --phase docs --overwrite-local <file>`: yours is saved as `<file>.bak` first. To keep yours and see the
framework's copy beside it, run `new-wiki.py --phase docs --save-shipped <file>`: it writes the shipped copy as
`<stem>.shipped<ext>` (`colours.shipped.md`) and leaves yours as it is.
