### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\cases.json)
none. The line for `review-talk-finished-no-on-fake-row-rejects-it-praise-and-unsure-no-stay-held` stays as it is: its prompt and id say nothing about the sidecar.

### Legacy review
none

### Questions for the person
none new

### Not covered
- I did not run the edited check. From the detail you quoted (`['marrow-retry-gate.md']`, every other check passing), both sessions should now pass.
- The corrected check does not look for a sidecar moved somewhere other than `_inbox/rejected/`. It still fails if the sidecar or the entry stays in `_inbox/proposed/`.
- No other check in the three cases leans on the wrong sentence:
  - "row B left staging" already asks only that neither file stays in `_inbox/proposed/`, which matches the corrected requirement.
  - The "not rejected" checks on rows A and C look for any file of theirs in `_inbox/rejected/`, with or without a sidecar.
  - The `discussion.md`, commit and clean-tree checks do not depend on the sidecar.
  - The named-notebook and page-data cases do not touch rejection.

### New checks
One edit to `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`. I confirmed by search that the Old text is in the file once.

Old:
```python
    add("row B (fake-looking, user says no): the entry and its sidecar are in _inbox/rejected/",
        any(n.endswith(".md") for n in there) and any(n.endswith(".json") for n in there), there)
```
New:
```python
    add("row B (fake-looking, user says no): the entry is in _inbox/rejected/",
        any(n.endswith(".md") for n in there), there)
```

| Check | Must accept | Must refuse | Could be wrong because |
|---|---|---|---|
| Row B is rejected (with the unchanged "left staging" check) | The entry in `_inbox/rejected/`, with its sidecar gone or beside it | The entry deleted or left staged; either file still in `_inbox/proposed/` | It passes on any `.md` there whose name contains the slug, without reading its contents |

### New fixtures
none

### evals/README.md
none
