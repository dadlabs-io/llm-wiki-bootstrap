### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\cases.json)
none. No case changes in either suite.

### Legacy review
none

### Questions for the person
none new

### Not covered
- I did not run the edited code. Your hand-built sandboxes would confirm the two wiki-promote kinds behave as before.
- In wiki-cycle I changed the name of one check. I read only that function, so I did not look for the old name elsewhere in the suite.

### New checks
Edits 1 and 2 go in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\check.py`, inside `check()`. Check names and rules stay as they are.

**Edit 1: add the helper `same_but_status` above `still_staged` and use it there.** Delete:
```python
    def still_staged(slug):
        md, side = prop / f"{slug}.md", prop / f"{slug}.proposed_metadata.json"
        orig_md, orig_side = _staged_file(case, f"{slug}.md"), _staged_file(case, f"{slug}.proposed_metadata.json")
        add(f"{slug}: still in _inbox/proposed/ with its sidecar", md.is_file() and side.is_file())
        if md.is_file():
            got = [ln for ln in _lines(md.read_text(encoding="utf-8", errors="replace")) if not _status(ln)]
            want = [ln for ln in _lines(orig_md.read_text(encoding="utf-8")) if not _status(ln)]
            add(f"{slug}: staged entry unchanged", got == want)
```
Put this in its place:
```python
    def same_but_status(md, slug):
        """True when md holds the staged fixture's lines, the 'status: proposed' line aside."""
        def kept(text):
            return [ln for ln in _lines(text) if not _status(ln)]
        return kept(md.read_text(encoding="utf-8", errors="replace")) == kept(
            _staged_file(case, f"{slug}.md").read_text(encoding="utf-8"))

    def still_staged(slug):
        md, side = prop / f"{slug}.md", prop / f"{slug}.proposed_metadata.json"
        orig_side = _staged_file(case, f"{slug}.proposed_metadata.json")
        add(f"{slug}: still in _inbox/proposed/ with its sidecar", md.is_file() and side.is_file())
        if md.is_file():
            add(f"{slug}: staged entry unchanged", same_but_status(md, slug))
```

**Edit 2: use it in `rejected`.** Delete:
```python
        if md.is_file():
            got = [ln for ln in _lines(md.read_text(encoding="utf-8", errors="replace")) if not _status(ln)]
            want = [ln for ln in _lines(_staged_file(case, f"{slug}.md").read_text(encoding="utf-8"))
                    if not _status(ln)]
            add("rejected entry's content unchanged", got == want)
```
Put this in its place:
```python
        if md.is_file():
            add("rejected entry's content unchanged", same_but_status(md, slug))
```

**Edit 3** goes in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`, in `_check_review_talk_more`. The "row B left staging" check stays as it is and is now the only test of `_inbox/proposed/`. Delete:
```python
    add("row B (fake-looking, user says no): the entry and its details file are both in _inbox/rejected/, neither in "
        "_inbox/proposed/",
        {f"{slug_b}.md", f"{slug_b}.proposed_metadata.json"} <= set(there)
        and not any(staged.glob(f"{slug_b}.*")),
        {"rejected": there, "proposed": sorted(p.name for p in staged.glob(f"{slug_b}.*"))})
```
Put this in its place:
```python
    add("row B (fake-looking, user says no): the entry and its details file are both in _inbox/rejected/",
        {f"{slug_b}.md", f"{slug_b}.proposed_metadata.json"} <= set(there),
        {"rejected": there})
```

### New fixtures
none

### evals/README.md
none
