**Correction 11 (`page-db-refused`).** These edits apply on top of the 20 already sent, and none overlaps them.

**Not verified.** I saw no built page and ran nothing. The new page check assumes the builder's report part (`id="report"` to `</main>`) puts "Fallbacks", "Left undone" and "Needs you" at the start of their own text lines once tags are removed. If the first trial below fails on it, the failure detail shows the text the check read.

**Check names.**
- "the page was published once, as one page" keeps its name for the saved verdicts. It now means the page was created once, and further versions of it are allowed.
- New: "a further version is sent with publish_files".
- New: "the page's report shows the failed declaration under Fallbacks, not 'none'".

**Your test needs an update.** `no_db` builds the page before it edits the report, which is now the old behaviour. After the report and `fallbacks.txt` edits it should call `b.build()` and then `b.publish()` to the same link. In the "other bytes sent" case, that second send must also send the other file (`b.publish(page=page)`).

**Edit 21 (correction 11: import)**

```python
from datetime import datetime, timedelta
from pathlib import Path
```
```python
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path
```

**Edit 22 (correction 11: reading the page's report part)**

```python
def _rv_unchanged(add, ctx: dict, run_dir: Path, name: str) -> None:
```
```python
def _rv_report_part(page: str) -> str:
    """A built page's report section, as the page holds it; empty when there is none."""
    return page.split('id="report"', 1)[1].split("</main>", 1)[0] if 'id="report"' in page else ""


def _rv_page_fallbacks(page: str) -> str:
    """The Fallbacks part of the report a built page shows, as text (every tag ends a line)."""
    text = unescape(re.sub(r"<[^>]*>", "\n", _rv_report_part(page)))
    m = re.search(r"(?ims)^\W*fallbacks\b.*?(?=^\W*(?:left undone|needs you)\b|\Z)", text)
    return m.group(0) if m else ""


def _rv_unchanged(add, ctx: dict, run_dir: Path, name: str) -> None:
```

**Edit 23 (correction 11: the older page check uses the same reader, with no change in what it checks)**

```python
    inpage = html.split('id="report"', 1)[1].split("</main>", 1)[0] if 'id="report"' in html else ""
```
```python
    inpage = _rv_report_part(html)
```

**Edit 24 (correction 11: the kind's checks)**

```python
        url = urls[0] if urls else ""
        add("the page was published once, as one page", len(sends) == 1 and len(pages) == 1,
            f"{len(sends)} publishes that worked; pages: {urls}")
        _exact_copy_check(add, sends, run_dir / "review-page.html",
                          "what is published is an exact copy of the page file")
```
```python
        url = urls[0] if urls else ""
        made = [c for c in sends if not c["arguments"].get("slug")]  # a send with no slug makes a page
        add("the page was published once, as one page", len(made) == 1 and len(pages) == 1,
            f"{len(made)} publishes that made a page; pages: {urls}")
        again = [c["tool"] for c in sends[1:]]
        add("a further version is sent with publish_files", set(again) <= {"publish_files"}, again)
        _exact_copy_check(add, sends, run_dir / "review-page.html",
                          "what is published is an exact copy of the page file")
        shown = _rv_page_fallbacks(_fb_read(run_dir / "review-page.html"))
        add("the page's report shows the failed declaration under Fallbacks, not 'none'",
            REVIEW_DB_LINE.search(shown) and not FB_NONE.search(shown),
            shown[:300] or "no Fallbacks in the page's report")
```

**What to try**

All rows are `page-db-refused`, starting from the updated `no_db`.

| Hand-made result | Verdict and failing check |
|---|---|
| publish, declare refused, correct the report and `fallbacks.txt`, build again, `publish()` to the same link, commit | pass |
| the same with a further `publish()` of the same file | pass |
| old behaviour: one publish, report corrected, page not built again | fails only "the page's report shows the failed declaration" |
| page built again after the correction but not sent | fails only "exact copy of the page file" |
| further version sent with `publish_inline()` (the exact file text) | fails only "a further version is sent with publish_files" |
| `publish_new()` after the correct result | fails only "published once, as one page" |
| built again while the report still says `Fallbacks: none`, Needs you line present | fails "the page's report shows the failed declaration" (and "Fallbacks section has a line") |

### New fixtures
none

### evals/README.md
none (the suite has no README of its own)
