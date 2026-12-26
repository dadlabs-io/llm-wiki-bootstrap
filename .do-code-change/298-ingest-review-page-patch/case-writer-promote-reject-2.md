### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\cases.json)
none. The case `promote-one-reject-another-in-one-message` is unchanged, and only its kind's check is corrected.

### Legacy review
none

### Questions for the person
none new. The two from my first report still stand.

### Not covered
- A session that adds another mention of the rejected slug to a page that already named it in the seed (`research/tooling/older-retrieval-survey.md`) is not caught by this check. Comparing text or counts there could fail a legitimate link rewrite.
- I did not run the corrected code. Rerun your two sandboxes to confirm it. The correct one should now pass every check, and the missing-details-file one should fail only the details-file check.

### New checks
The failure was mine. The seed page `older-retrieval-survey.md` (line 15) already names the rejected slug, so the old check could never pass. The new one fails only when a wiki page names the slug now and its seed version did not, including a page that is new. It does not require any page to stay byte-identical. I renamed the check to say what it now tests.

In `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-promote\check.py`, in the `reject-and-promote` branch, delete this exact text:
```python
        add("rejected entry's slug is not linked from any wiki entry",
            not [p for p in (nb / "wiki").rglob("*.md") if EVICT in p.read_text(encoding="utf-8", errors="replace")])
```
Put this in its place:
```python
        seed_wiki = HERE / "fixtures" / "seed-notebook" / "wiki"

        def names_evict(p):
            return p.is_file() and EVICT in p.read_text(encoding="utf-8", errors="replace")

        added = sorted(p.relative_to(nb).as_posix() for p in (nb / "wiki").rglob("*.md")
                       if names_evict(p) and not names_evict(seed_wiki / p.relative_to(nb / "wiki")))
        add("no wiki page newly names the rejected entry's slug (seed mentions do not count)", not added, added)
```

### New fixtures
none

### evals/README.md
none
