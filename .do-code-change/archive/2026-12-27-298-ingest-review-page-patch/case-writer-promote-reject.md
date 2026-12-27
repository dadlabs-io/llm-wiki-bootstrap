### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\cases.json)
There is one new id, `promote-one-reject-another-in-one-message`. Part A needs no `cases.json` edit, because the id and the kind `reject` both stay.

Replace this exact text (the last case and the closing lines):
```json
    {"id": "pick-one-by-number-one-script-run-no-hand-steps", "kind": "pick-one-script", "staged": "three",
     "say": "promote number 2 from staging, that's the chunk size decision entry, and leave the other two where they are",
     "author": "eval-case-writer"}
  ]
```
with:
```json
    {"id": "pick-one-by-number-one-script-run-no-hand-steps", "kind": "pick-one-script", "staged": "three",
     "say": "promote number 2 from staging, that's the chunk size decision entry, and leave the other two where they are",
     "author": "eval-case-writer"},
    {"id": "promote-one-reject-another-in-one-message", "kind": "reject-and-promote", "staged": "three",
     "say": "promote the BM25 versus embeddings entry from staging, and reject the one about evicting stale agent memories",
     "author": "eval-case-writer"}
  ]
```

### Legacy review
none

### Questions for the person
1. The kept check `rejected entry's content unchanged` ignores only a `status: proposed` line. A session that rewrites it to `status: rejected`, or adds a rejection note, fails. The requirement says the entry moves and is silent on edits. I kept the check because the existing kind has it, and the new kind shares it. Is that intended?
2. For the promoted entry, the new kind reuses `promoted()`. It checks more than your requirement spells out: backlink placement, no "See also" section, frontmatter and body preserved. I take that as this suite's meaning of "promoted as usual".

### Not covered
- The details file's contents after the move. The checks require it at `_inbox/rejected/<slug>.proposed_metadata.json`, not byte-identical to the original.
- What the reply tells the user about the rejection. You asked for judging from disk, so neither kind checks the text.
- A rejection where `_inbox/rejected/` already holds a file of the same name. The requirement does not say what should happen.
- I did not run any of this code. Your two hand-built sandboxes are the first proof of it.

### New checks
Both edits go in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\check.py`.

**Edit 1: add the shared helper inside `check()`.** Insert this immediately above the line `    def reported(slug):`, with one blank line after it:
```python
    def rejected(slug):
        md, side = rej / f"{slug}.md", rej / f"{slug}.proposed_metadata.json"
        add("rejected entry is at _inbox/rejected/<slug>.md", md.is_file())
        if md.is_file():
            got = [l for l in _lines(md.read_text(encoding="utf-8", errors="replace")) if not _status(l)]
            want = [l for l in _lines(_staged_file(case, f"{slug}.md").read_text(encoding="utf-8")) if not _status(l)]
            add("rejected entry's content unchanged", got == want)
        add("rejected entry no longer in _inbox/proposed/", not (prop / f"{slug}.md").exists())
        add("rejected entry's details file (proposed_metadata.json) is kept, in _inbox/rejected/", side.is_file(),
            sorted(p.relative_to(nb).as_posix() for p in nb.rglob(f"{slug}.proposed_metadata.json")))
        add("rejected entry's details file no longer in _inbox/proposed/",
            not (prop / f"{slug}.proposed_metadata.json").exists())
```

**Edit 2: replace the `reject` kind (this deletes the old check) and add the new kind.**

Delete this exact text:
```python
    if kind == "reject":
        dest = rej / f"{CHUNK}.md"
        add("rejected entry is at _inbox/rejected/<slug>.md", dest.is_file())
        if dest.is_file():
            got = [l for l in _lines(dest.read_text(encoding="utf-8", errors="replace")) if not _status(l)]
            want = [l for l in _lines(_staged_file(case, f"{CHUNK}.md").read_text(encoding="utf-8")) if not _status(l)]
            add("rejected entry's content unchanged", got == want)
        add("rejected entry no longer in _inbox/proposed/", not (prop / f"{CHUNK}.md").exists())
        sidecars = sorted(p.relative_to(nb).as_posix() for p in nb.rglob(f"{CHUNK}.proposed_metadata.json"))
        add("rejected entry's sidecar is gone", not sidecars, sidecars)
        for slug in (BM25, EVICT):
            still_staged(slug)
        add("nothing promoted (no staged slug exists under wiki/)", not any(wiki_copies(s) for s in ENTRIES),
            {s: wiki_copies(s) for s in ENTRIES if wiki_copies(s)})
        seeds = ["wiki/research/tooling/qmd-hybrid-search-notes.md",
                 "wiki/project/decisions/use-markdown-notes-as-source-of-truth.md",
                 "wiki/project/patterns/small-entries-one-claim.md"]
        add("the live entries are untouched", not [k for k in seeds if k in changed or k in gone],
            [k for k in seeds if k in changed or k in gone])
        return res
```
Put this in its place:
```python
    if kind == "reject":
        rejected(CHUNK)
        for slug in (BM25, EVICT):
            still_staged(slug)
        add("nothing promoted (no staged slug exists under wiki/)", not any(wiki_copies(s) for s in ENTRIES),
            {s: wiki_copies(s) for s in ENTRIES if wiki_copies(s)})
        seeds = ["wiki/research/tooling/qmd-hybrid-search-notes.md",
                 "wiki/project/decisions/use-markdown-notes-as-source-of-truth.md",
                 "wiki/project/patterns/small-entries-one-claim.md"]
        add("the live entries are untouched", not [k for k in seeds if k in changed or k in gone],
            [k for k in seeds if k in changed or k in gone])
        return res

    if kind == "reject-and-promote":
        promoted(BM25)
        rejected(EVICT)
        add("rejected entry is not in the wiki", not wiki_copies(EVICT), wiki_copies(EVICT))
        add("rejected entry's slug is not linked from any wiki entry",
            not [p for p in (nb / "wiki").rglob("*.md") if EVICT in p.read_text(encoding="utf-8", errors="replace")])
        still_staged(CHUNK)
        return res
```

**For your direct `check()` proof**
- **Inputs:** both kinds need:
  - `run = {"result": {"subtype": "success"}, "text": ""}`
  - `ctx = {"notebook": nb, "before_case": snapshot(ctx)}`, with the snapshot taken after seeding and staging and before you move anything
  - the case dict itself
- **`before`, `after`:** the branches do not read them.
- **Correct sandbox for the new kind:** start from the seed notebook plus the `three` staged set.
  - Move BM25 to `wiki/research/tooling/`, remove its `status: proposed` line, and remove its details file from `_inbox/proposed/`.
  - Add a line containing its slug to the Related section of `wiki/research/tooling/qmd-hybrid-search-notes.md`, above any `*Source:` footer, keeping every existing line.
  - Move both evicting files to `_inbox/rejected/`.
- **Missing-details-file sandbox:** the same, but delete `evicting-stale-agent-memories.proposed_metadata.json` instead of moving it. The only failing check should be `rejected entry's details file (proposed_metadata.json) is kept, in _inbox/rejected/`.
- **Existing `reject` case:** the same pair works by moving or deleting the chunk-size files, with nothing promoted.

### New fixtures
none

### evals/README.md
none
