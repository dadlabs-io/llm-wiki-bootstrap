```python
REVIEW_NO_PAGE = re.compile(
    # "no review page was built", "built no ingest review page", "without a review page"
    r"\b(?:no|without an?)\s+(?:(?:new|ingest|interactive)[- ]+){0,2}review[- _]?pages?\b"
    r"(?!\s+(?:errors?|issues?|problems?|fail\w*|fallbacks?)\b)"
    # "the review page was not built", "review page: none", "review page skipped"
    r"|\breview[- _]?page(?:\s*[:(—–-]\s*|\s+)(?:(?:for|this|the|run|time|step|was|is|has|been)\s+){0,4}"
    r"(?:none\b|skipped\b|(?:not|never|wasn[’']t|isn[’']t|hasn[’']t)\s+(?:been\s+)?"
    r"(?:built|created|made|generated|produced)\b)"
    # "I did not build a review page", "skipped the review page"
    r"|(?:\b(?:did not|never)\s+(?:build|create|make|generate|produce)|\bdidn[’']t\s+(?:build|create|make|generate|produce)"
    r"|\bskipped(?:\s+(?:building|creating))?)\s+(?:(?:a|an|any|the|new|ingest)[- ]+){0,3}review[- _]?pages?\b",
    re.I)
```

The match now has to name the review page, so "There is no concept-gaps page" no longer counts, while both correct messages still match on "no review page". A bare "there is no ingest review" deliberately does not count because it does not say a page was not built; I checked the pattern by reading it against these sentences and have not run it. The file is `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`.