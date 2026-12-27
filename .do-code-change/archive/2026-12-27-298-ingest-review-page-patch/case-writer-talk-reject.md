### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
Nothing to add. The line for `review-talk-finished-no-on-fake-row-rejects-it-praise-and-unsure-no-stay-held` is unchanged. Only one check changes, under New checks.

### Legacy review
none

### Questions for the person
none

### Not covered
- The new check proves that both files are in `_inbox/rejected/` under their own names and gone from `_inbox/proposed/`. It does not check that their contents are unchanged, which the requirement does not ask for.
- I did not run it, and I did not open the saved records of run `20261225-164122`. That both saved sessions fail it follows from your quoted result: `rejected/` held only `['marrow-retry-gate.md']`, so the details file condition is false. A session that moved both files meets all three conditions. Rescore or rerun to confirm.

### New checks
This replaces one check inside the existing kind `page-talk-noes`, as you chose at plan confirmation; there is no new kind. In `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/check.py`, in `_check_review_talk_more` (lines 4649-4650).

Delete exactly:
```python
    add("row B (fake-looking, user says no): the entry is in _inbox/rejected/",
        any(n.endswith(".md") for n in there), there)
```

Put in its place:
```python
    add("row B (fake-looking, user says no): the entry and its details file are both in _inbox/rejected/, neither in "
        "_inbox/proposed/",
        {f"{slug_b}.md", f"{slug_b}.proposed_metadata.json"} <= set(there)
        and not any(staged.glob(f"{slug_b}.*")),
        {"rejected": there, "proposed": sorted(p.name for p in staged.glob(f"{slug_b}.*"))})
```

- **Judged from disk:** it looks only at the files left after the session, not at the commands used.
- **Overlap:** the next check, "row B left staging", already covers the `proposed/` half. I repeated that half because you asked this check for both, and left the next check as it is.
- **Comment:** there is none beside the check to correct. A search of the suite's `.py` files found no comment about the narrowing.
- **Other cases:** `review-talk-finished-no-on-fake-row-rejects-it-praise-and-unsure-no-stay-held` is the only case of kind `page-talk-noes`, so no other verdict can change. `review-talk-named-notebook-walks-its-latest-run-not-the-default-one` (`page-talk-named`) uses the same function but returns before reaching these lines.

### New fixtures
none

### evals/README.md
none
