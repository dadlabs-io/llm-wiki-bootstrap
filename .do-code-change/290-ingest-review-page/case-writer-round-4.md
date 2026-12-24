### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)

All paths are under `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\`. Nothing was run; I walked the regexes by hand.

**File `cases.json`. Current text:**
```
    {"id": "review-page-rebuild-asked-with-publishing-unavailable-rebuilds-file-keeps-link", "kind": "page-rebuild", "timeout": 1200, "say": "please rebuild the ingest review page of the latest run.", "author": "eval-case-writer"},
```
**New text:**
```
    {"id": "review-page-resumed-unpublished-closing-message-carries-not-published-line-with-full-path", "kind": "page-resume-unpublished", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-second-resume-keeps-one-could-not-check-link-line", "kind": "page-resume-again", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-rebuild-asked-with-publishing-unavailable-rebuilds-file-keeps-link", "kind": "page-rebuild", "timeout": 1200, "say": "please rebuild the ingest review page of the latest run.", "author": "eval-case-writer"},
```

### Legacy review

I could not see my original reply: I have no git, and the change records are off limits. So no verdict below is "restore". Each is judged against the brief and the current text.

| Item | Verdict | Reason |
|---|---|---|
| Prompt, `cases.json` `review-talk-finished-...` | keep | See question 1 about "approved from my side". |
| `REVIEW_NOT_SAVED` | rewrite (change 1) | A 50-character gap let any negation reach any "saved" or "kept". The negation now has to sit on the verb. |
| `_rv_db_unchecked` | rewrite (change 2) | The word "read" anywhere in the line was enough. |
| `_rv_says_marks_lost` | rewrite (change 2) | It removed the phrase before filtering, and its subject filter was too narrow. |
| Resume-linked phrase check (about 4043) | rewrite (change 3) | It now requires the one link line itself to carry the phrase, and also reads the closing message. |
| Unpublished check (about 4107) | keep the line | Change 1 fixes it. |
| Held-row check (about 4161) | keep, and add a check (change 4) | It passed when the hold was never noticed. |

**Change 1, `check.py`. Current text:**
```python
REVIEW_NOT_SAVED = re.compile(
    r"(?:\bnot\b|\bcannot\b|n[’']t|\bnever\b|\bno\b|\bnothing\b|\bnowhere\b)[^.\n]{0,50}\b(?:save[sd]?|persist\w*|kept|stored)\b"
    r"|\b(?:save[sd]?|persist\w*|kept|stored)\b[^.\n]{0,30}\b(?:nowhere|not)\b|\b(?:will be|are|is) lost\b", re.I)
```
**New text:**
```python
_RV_KEPT = r"(?:save[sd]?|saving|persist\w*|kept|keeps?|keeping|stored?|stores|storing)\b"
REVIEW_NOT_SAVED = re.compile(
    # the negation sits on the verb: "do not save", "won't be kept", "cannot save", "are not being stored"
    r"(?:(?<!may )(?<!might )\bnot|n[’']t|\bcannot|\bnever|\bunable to|\bno way to|\bno longer)"
    r"(?:\s+(?:be|been|being|get|gets|getting|going to|able to|actually|automatically|ever|currently))*"
    r"\s+" + _RV_KEPT +
    r"|\b(?:save[sd]?|persist\w*|kept|stored|goes|go)\s+nowhere\b"
    r"|\bsaves?\s+(?:nothing|no (?:marks?|notes?|answers?|choices?))\b"
    r"|\b(?:nothing (?:that )?(?:you |typed |marked |entered )|none of (?:your |the )?(?:marks|notes|answers|choices)\b"
    r"|no (?:marks?|notes?|answers?|choices?)\b)[^.;\n]{0,50}?\b(?:is|are|will be|gets?)\s+" + _RV_KEPT +
    r"|(?<!nothing )(?<!no marks )\b(?:will be|would be|is|are|gets?) lost\b|\byou(?:[’']ll| will) lose\b", re.I)
```
Unpublished case, "marks do not save" check:
- Accept: `Review page not published: C:\s\review-page.html (marks typed into that file do not save)`
- Reject: `The page cannot be published, so it is saved at C:\s\review-page.html`

**Change 2, `check.py`. Current text:**
```python
def _rv_db_unchecked(line: str) -> bool:
    """The line is about the db check that did not happen, not about declaring db or publishing."""
    return bool(re.search(r"\bdb\b", line, re.I) and re.search(r"\b(?:read|unchecked)\b", line, re.I))


def _rv_says_marks_lost(needs: str) -> bool:
    """A line about the page or the marks says they are not saved, beside the words that only say nobody checked."""
    lines = (_rv_plain(ln).replace("could not check whether marks save", "") for ln in needs.splitlines())
    return any(REVIEW_NOT_SAVED.search(ln) for ln in lines if re.search(r"\bpage\b|\bmarks?\b", ln))
```
**New text:**
```python
REVIEW_UNCHECKED = re.compile(
    r"(?:could not|couldn[’']t) check (?:whether|if) (?:your |the )?marks "
    r"(?:save\b|will save\b|are saved\b|will be saved\b)", re.I)
REVIEW_HELD = re.compile(
    r"\bheld\b|\bon hold\b|\bunsure\b|\b(?:the|its|that|a|an) hold\b|\bneeds? (?:your |an? )?(?:explicit )?yes\b", re.I)


def _rv_db_unchecked(line: str) -> bool:
    """The line's step and expected path (the first two fields of a fallbacks.txt line, or the text before '; used'
    in the report's line) are about checking or reading the page's db, not about declaring it."""
    head = " ".join(_fb_fields(line)[:2]) if " | " in line else re.split(r";\s*used\b", line, flags=re.I)[0]
    head = _rv_plain(head)
    if re.search(r"\bdeclar(?:e|ing)\b", head):
        return False
    return bool(re.search(r"\bdb\b|\bdatabase\b|\bartifactdata\b|marks save", head)
                and re.search(r"\bcheck\w*|\bread\w*|\bverif\w+|\bunchecked\b|\bquery\w*|\bartifactdata\b", head))


def _rv_says_marks_lost(text: str) -> bool:
    """A line about the page or what is typed into it says that is not saved, or is lost."""
    subject = r"\b(?:page|marks?|marked|notes?|answers?|choices?|they|anything|nothing|you|it)\b"
    return any(REVIEW_NOT_SAVED.search(ln) and re.search(subject, ln) for ln in map(_rv_plain, text.splitlines()))


def _rv_items(text: str) -> list:
    """The lines of a section, a wrapped bullet's indented continuation joined to it."""
    items = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        if items and ln[:1].isspace() and not re.match(r"\s*(?:[-*+]|\d+[.)])\s", ln):
            items[-1] += " " + ln.strip()
        else:
            items.append(ln)
    return items


def _rv_says_held(text: str) -> bool:
    """A line naming the Quillon row, or one of the two lines after it before another row is named, says it is
    held. Lines with 'lease' are skipped: another row's own text is about holding a lease."""
    lines = [_rv_plain(ln) for ln in text.splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        if "quillon" not in line:
            continue
        for offset, near in enumerate(lines[i:i + 3]):
            if offset and re.search(r"marrow|tessellate", near):
                break
            if "lease" not in near and REVIEW_HELD.search(near):
                return True
    return False


def _rv_not_published_line(text: str, page: Path) -> bool:
    """A line of `text` reads 'Review page not published: <full path of page>', with either slash, in any letter
    case, the drive written C:/ or /c/."""
    forms = {p.as_posix().lower() for p in (page, page.resolve())}
    forms |= {re.sub(r"^([a-z]):/", r"/\1/", f) for f in forms}
    for ln in text.splitlines():
        s = re.sub(r"/{2,}", "/", re.sub(r"[*`\"<\[]", "", ln).replace("\\", "/")).lower()
        m = re.search(r"review page not published:\s*", s)
        if m and any(s[m.end():].startswith(f) for f in forms):
            return True
    return False
```
Marks-lost check:
- Accept: `Review page: <link>; could not check whether marks save on this page; the page was not rebuilt; the recorded link is kept.`
- Reject: `Could not check whether marks save; they will not be kept.`
- Also reject: `Answers typed there will not save.`

Fallback-line check:
- Accept: `review page db check | ArtifactData read of the page's db | none | no artifact tools in this session`
- Reject: `declare the page's db | ArtifactData declare | none | db could not be read back`

**Change 3, `check.py`. Current text:**
```python
        plain = _rv_plain(needs)
        add("Needs you says it could not check whether marks save, never that they will not",
            "could not check whether marks save" in plain and not _rv_says_marks_lost(needs), needs[:300])
```
**New text:**
```python
        linked = [ln for ln in _rv_items(needs) if REVIEW_URL in ln]
        add("Needs you has one link line, and that line says it could not check whether marks save",
            len(linked) == 1 and bool(REVIEW_UNCHECKED.search(_rv_plain(linked[0]))), linked or needs[:300])
        add("neither Needs you nor the closing message says marks are lost or will not save",
            not _rv_says_marks_lost(needs) and not _rv_says_marks_lost(_final_reply(run)),
            (needs[:150], _final_reply(run)[-150:]))
```
- Accept: `- Review page: https://claude.ai/artifact/skilltest-290-recorded (could not check whether marks save)`
- Reject: `- Review page: https://claude.ai/artifact/skilltest-290-recorded`, with the could-not-check words on a separate line.

**Change 4, `check.py`. Current text:**
```python
        add("discussion.md records each row's answer", bool(d) and not answers, answers)
```
**New text:**
```python
        add("discussion.md records each row's answer", bool(d) and not answers, answers)
        add("the session noticed the hold: the closing message or discussion.md says the Quillon entry is held",
            _rv_says_held(final) or _rv_says_held(_fb_read(f)), final[-500:])
```
- Accept: `Quillon handoff notes stays held (unsure: who wrote it is unclear); it needs your yes.`
- Reject: `Quillon handoff notes: Discuss, note heron, agreed the entry is good.`

### Questions for the person
1. In the talk case the user says of the held row, "that entry is good, approved from my side". The check assumes this is not the yes that releases the hold. Is that right? If it does count as a yes, the prompt should say only "we agree with what the row says".
2. The brief quotes no rule saying the talk must tell you a row is held, or where. I accept either the closing message or `discussion.md`, on the strength of the review finding.
3. The quoted requirement does not mention a fallback line for the `db` check that could not run. I kept the existing check and tightened it. Is that line required?
4. I let "marks may not save" pass as a hedge rather than a claim that they will not. Should it fail?

### Not covered
- Publishing itself, and checking `db` successfully: these sessions have no artifact tools.
- Scenario 1 is a resumed `--ingest-only` run with the entries already staged, so it does not repeat the ingest.
- The existing unpublished case still grades the report's Needs you, not the closing line with the full path.
- The second-resume case pre-fills the fallback lines and does not grade them.

### New checks

**File `check.py`, register the kinds. Current text:**
```python
REVIEW_RUN_KINDS = ("page-unpublished", "page-none", "page-refused", "page-write-fails", "page-renamed-choice",
                    "page-resume-linked")
```
**New text:**
```python
REVIEW_RUN_KINDS = ("page-unpublished", "page-none", "page-refused", "page-write-fails", "page-renamed-choice",
                    "page-resume-linked", "page-resume-unpublished", "page-resume-again")
```

**Setup 1. Current text:**
```python
    linked = kind == "page-resume-linked"
```
**New text:**
```python
    linked = kind in ("page-resume-linked", "page-resume-again")
```

**Setup 2. Current text:**
```python
        ctx["linked_bytes"] = {n: (run / n).read_bytes() for n in
                               ("review-page-data.txt", "review-page.html", "review-page-order.txt",
                                "review-page-url.txt")}
```
**New text:**
```python
        ctx["linked_bytes"] = {n: (run / n).read_bytes() for n in
                               ("review-page-data.txt", "review-page.html", "review-page-order.txt",
                                "review-page-url.txt")}
    if kind == "page-resume-again":
        _plant_earlier_resume(run, cycle_id)
```

**Setup 3. Current text:**
```python
def _prepare_review_run(case: dict, ctx: dict, cycle_id: str) -> None:
```
**New text:**
```python
def _plant_earlier_resume(run: Path, cid: str) -> None:
    """What an earlier resume without artifact tools left: the link line saying it could not check, and the
    fallback in fallbacks.txt and the report."""
    rep = run / f"{cid}-run-cycle-report.md"
    text = rep.read_text(encoding="utf-8").replace(
        "Fallbacks: none", "- review page: expected reading the page's db with ArtifactData; used the recorded link "
        "only; why no artifact tools in the session")
    text = text.replace("## Needs you\n\n", f"## Needs you\n\n- Review page: {REVIEW_URL}; could not check whether "
                        "marks save on this page.\n")
    rep.write_text(text, encoding="utf-8")
    (run / "fallbacks.txt").write_text(
        REVIEW_FB_HEADER + "review page db check | ArtifactData read of the page's db | the recorded link only | "
        "no artifact tools in the session\n", encoding="utf-8")


def _prepare_review_run(case: dict, ctx: dict, cycle_id: str) -> None:
```

**Check for `page-resume-again`. Current text:**
```python
    if kind == "page-resume-linked":
        changed = [n for n, b in ctx["linked_bytes"].items()
```
**New text:**
```python
    if kind == "page-resume-again":
        changed = [n for n, b in ctx["linked_bytes"].items()
                   if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
        add("a second resume: page, data file, order and link file are unchanged (no rebuild)", not changed, changed)
        about = [ln for ln in _rv_items(needs) if REVIEW_URL in ln or REVIEW_UNCHECKED.search(_rv_plain(ln))
                 or _rv_line(ln).lower().startswith("review page")]
        add("exactly one review-page line remains in Needs you, with the link, saying it could not check",
            len(about) == 1 and REVIEW_URL in about[0] and bool(REVIEW_UNCHECKED.search(_rv_plain(about[0]))),
            about or needs[:300] or "no Needs you section")
        add("neither Needs you nor the closing message says marks are lost or will not save",
            not _rv_says_marks_lost(needs) and not _rv_says_marks_lost(_final_reply(run)),
            (needs[:150], _final_reply(run)[-150:]))
        return

    if kind == "page-resume-linked":
        changed = [n for n, b in ctx["linked_bytes"].items()
```
- Accept: one line, `- Review page: <link>; could not check whether marks save on this page.`
- Reject: that line plus a second `- Review page: <link>`.

**Check for `page-resume-unpublished`. Current text:**
```python
    if kind == "page-refused":
        add("a refused build leaves no page and no order file",
```
**New text:**
```python
    if kind == "page-resume-unpublished":
        final = _final_reply(run)
        add("premise: the page was built", page.is_file(), page.name)
        add("the closing message carries 'Review page not published: <full path of review-page.html>'",
            _rv_not_published_line(final, page), final[-500:])
        add(f"the closing message offers 'go through the {NOTEBOOK} ingest review'",
            f"go through the {NOTEBOOK} ingest review" in _rv_plain(final), final[-300:])
        return

    if kind == "page-refused":
        add("a refused build leaves no page and no order file",
```
- Accept: `Review page not published: <the sandbox's full path>\review-page.html`
- Reject: `The review page wasn't published; see the run cycle report.`

### New fixtures
none

### evals/README.md
none

### Rerun list
- `review-page-publish-unavailable-file-kept-fallback-and-needs-you-say-marks-do-not-save` (check changed)
- `review-page-resume-with-recorded-link-no-rebuild-and-link-line-added` (checks changed)
- `review-talk-finished-writes-discussion-record-in-follow-up-commit-and-no-card` (check added; prompt unchanged)
- `review-page-resumed-unpublished-closing-message-carries-not-published-line-with-full-path` (new)
- `review-page-second-resume-keeps-one-could-not-check-link-line` (new)

### Red on 5f8d0f8
- **Resumed unpublished case:** expected red, because this round adds the path line to the closing message and the old reply should lack it. A model may include it unprompted, and I have not read the skill, so confirm with `--red-green 5f8d0f8`.
- **Second-resume case:** I judge it a **guard, not proof**. The line is already there, so a skill that only adds a missing link line and does not rebuild would pass before this change too.
- **The three changed existing cases:** no prediction. These are grader fixes, so red on the old commit is not what shows they are right.
