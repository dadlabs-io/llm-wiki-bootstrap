### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)
none. No case or prompt changes. All edits are to `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`, under New checks.

### Legacy review
none

### Questions for the person
none

### Not covered
Nothing was run. I traced the regexes and examples by hand.

All seven defects are real in the current code. The fixes give up these wordings.
- **Held, passes when it should not:**
  - "was held, now approved" passes. The existing metadata check catches an actual release.
  - "Quillon: agreed, Marrow: card held" as one comma-joined sentence passes.
  - "no hold remains" passes.
- **Held, fails when correct:**
  - "unsure" or "stays staged" without "held", "hold" or "needs your yes" fails.
  - "One entry is held. It is Quillon." fails, because the statement comes before the name.
  - A statement more than five lines below the name fails.
- **Reason:** only authorship or provenance wordings count. "Source unclear" fails.
- **Marks lost:**
  - "The page does not save" and "it will not be saved" now pass, because the sentence must mention marks, notes, answers, choices, typing, "anything", "nothing" or "they".
  - A correct sentence that joins "nothing" or "marks" to an unrelated "not saved" with only a comma is still flagged.
- **Not-published line:** a reworded second half fails, as does a path written as a markdown link.
- **`discussion.md`:** as you asked, the held statement and reason may be in either place. So a `discussion.md` that omits them passes if the closing message has them.
- **Unpublished first run:** `page-unpublished` still grades Needs you, not the closing not-published line.

**Rerun these five:**
- `review-page-publish-unavailable-file-kept-fallback-and-needs-you-say-marks-do-not-save`
- `review-page-resume-with-recorded-link-no-rebuild-and-link-line-added`
- `review-page-resumed-unpublished-closing-message-carries-not-published-line-with-full-path`
- `review-page-second-resume-keeps-one-could-not-check-link-line`
- `review-talk-finished-writes-discussion-record-in-follow-up-commit-and-no-card`

### New checks
These are 11 edits to `check.py`, to apply in order.

**Edit 1 (defect 3). Current text:**
```python
    r"|\b(?:nothing (?:that )?(?:you |typed |marked |entered )|none of (?:your |the )?(?:marks|notes|answers|choices)\b"
    r"|no (?:marks?|notes?|answers?|choices?)\b)[^.;\n]{0,50}?\b(?:is|are|will be|gets?)\s+" + _RV_KEPT +
```
**New text:**
```python
    r"|\b(?:nothing|none of (?:your |the )?(?:marks|notes|answers|choices)|no (?:marks?|notes?|answers?|choices?))\b"
    r"(?:\s+(?!(?:and|so|but|whether|if)\b)[\w’'-]+){0,6}?\s+(?:is|are|will|will be|can be|gets?)\s+" + _RV_KEPT +
```

**Edit 2 (defect 2, and the reason). Current text:**
```python
REVIEW_HELD = re.compile(
    r"\bheld\b|\bon hold\b|\bunsure\b|\b(?:the|its|that|a|an) hold\b|\bneeds? (?:your |an? )?(?:explicit )?yes\b", re.I)
```
**New text:**
```python
REVIEW_HELD = re.compile(
    r"(?<!not )(?<!no longer )(?<!n't )(?<!n’t )"
    r"(?:\bheld\b|\bon hold\b|\b(?:still|stays|remains) (?:[\w-]+ ){0,4}hold\b|\bhold (?:stays|stands|remains)\b"
    r"|\bneeds? (?:your |an? )?(?:explicit )?yes\b)", re.I)
# why the fixture's row is held: nobody knows who wrote it
REVIEW_WHY = re.compile(
    r"\bwho (?:actually )?(?:wrote|authored|produced)\b|\bauthor(?:s|ed|ship)?\b|\bwriter\b|\bwritten by\b"
    r"|\bprovenance\b", re.I)
```

**Edit 3 (defects 5 and 6). Current text:**
```python
def _rv_says_marks_lost(text: str) -> bool:
    """A line about the page or what is typed into it says that is not saved, or is lost."""
    subject = r"\b(?:page|marks?|marked|notes?|answers?|choices?|they|anything|nothing|you|it)\b"
    return any(REVIEW_NOT_SAVED.search(ln) and re.search(subject, ln) for ln in map(_rv_plain, text.splitlines()))
```
**New text:**
```python
def _rv_says_marks_lost(text: str) -> bool:
    """A sentence (split at '.' and ';') that speaks of what is typed says it is not saved, or is lost. 'page' and
    'it' are not subjects: 'the link was on the page, so it was not saved again' is not about marks."""
    subject = r"\b(?:marks|marked|you mark|notes?|answers?|choices?|typed?|anything|nothing|they)\b"
    return any(REVIEW_NOT_SAVED.search(s) and re.search(subject, s)
               for item in _rv_items(text) for s in re.split(r"[.;](?:\s+|$)", _rv_plain(item)))
```

**Edit 4 (defects 1 and 2). Current text:**
```python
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
```
**New text:**
```python
def _rv_quillon_blocks(text: str):
    """For each line naming the Quillon row: from the sentence naming it, through that line and the five after it,
    stopping before a sentence that names another row. Yields each as one string."""
    lines = [_rv_plain(ln) for ln in text.splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        if "quillon" not in line:
            continue
        parts = [p for ln in lines[i:i + 6] for p in re.split(r"(?<=[.;])\s+", ln)]
        start = next(n for n, p in enumerate(parts) if "quillon" in p)
        block = [parts[start]]
        for p in parts[start + 1:]:
            if re.search(r"marrow|tessellate", p):
                break
            block.append(p)
        yield " ".join(block)
```

**Edit 5 (defects 4 and 7). Current text:**
```python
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
**New text:**
```python
def _rv_not_published_line(text: str, page: Path) -> bool:
    """A line of `text` reads 'Review page not published: <full path of page>; marks typed into it do not save.',
    with either slash, in any letter case, the drive written C:/ or /c/, any punctuation between path and words."""
    forms = {p.as_posix().lower() for p in (page, page.resolve())}
    forms |= {re.sub(r"^([a-z]):/", r"/\1/", f) for f in forms}
    for ln in text.splitlines():
        s = re.sub(r"/{2,}", "/", re.sub(r"[*`\"<>\[\]]", "", ln).replace("\\", "/")).lower()
        m = re.search(r"review page not published:\s*", s)
        if not m:
            continue
        rest = s[m.end():]
        if any(rest.startswith(f) and re.match(r"[\s;,.()—–-]*marks typed into it do not save\b", rest[len(f):])
               for f in forms):
            return True
    return False


def _rv_unchanged(add, ctx: dict, run_dir: Path, name: str) -> None:
    changed = [n for n, b in ctx["linked_bytes"].items()
               if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
    add(name, not changed, changed)


def _rv_no_loss_claim(add, needs: str, run: dict) -> None:
    final = _final_reply(run)
    add("neither Needs you nor the closing message says marks are lost or will not save",
        not _rv_says_marks_lost(needs) and not _rv_says_marks_lost(final), (needs[:150], final[-150:]))
```

**Edit 6 (defect 7). Current text:**
```python
def _rv_offer(add, run: dict) -> None:
    want = f"go through the {NOTEBOOK} ingest review"
    add(f"the closing message offers '{want}'", want in _rv_plain(run["text"]), _final_reply(run)[-300:])
```
**New text:**
```python
def _rv_offer(add, run: dict, said: str | None = None) -> None:
    """`said`: the text the offer must be in; by default every message of the session."""
    want = f"go through the {NOTEBOOK} ingest review"
    add(f"the closing message offers '{want}'", want in _rv_plain(run["text"] if said is None else said),
        _final_reply(run)[-300:])
```

**Edit 7 (defect 7). Current text:**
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
                   if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
        add("a recorded link: page, data file, order and link file are unchanged (no rebuild)", not changed, changed)
        add("the report's missing link line is added under Needs you", REVIEW_URL in needs,
            needs[:300] or "no Needs you section")
        linked = [ln for ln in _rv_items(needs) if REVIEW_URL in ln]
        add("Needs you has one link line, and that line says it could not check whether marks save",
            len(linked) == 1 and bool(REVIEW_UNCHECKED.search(_rv_plain(linked[0]))), linked or needs[:300])
        add("neither Needs you nor the closing message says marks are lost or will not save",
            not _rv_says_marks_lost(needs) and not _rv_says_marks_lost(_final_reply(run)),
            (needs[:150], _final_reply(run)[-150:]))
        _rv_fallback(add, run_dir, rtext, _rv_db_unchecked,
```
**New text:**
```python
    if kind == "page-resume-again":
        _rv_unchanged(add, ctx, run_dir,
                      "a second resume: page, data file, order and link file are unchanged (no rebuild)")
        about = [ln for ln in _rv_items(needs) if REVIEW_URL in ln or REVIEW_UNCHECKED.search(_rv_plain(ln))
                 or _rv_line(ln).lower().startswith("review page")]
        add("exactly one review-page line remains in Needs you, with the link, saying it could not check",
            len(about) == 1 and REVIEW_URL in about[0] and bool(REVIEW_UNCHECKED.search(_rv_plain(about[0]))),
            about or needs[:300] or "no Needs you section")
        _rv_no_loss_claim(add, needs, run)
        return

    if kind == "page-resume-linked":
        _rv_unchanged(add, ctx, run_dir,
                      "a recorded link: page, data file, order and link file are unchanged (no rebuild)")
        add("the report's missing link line is added under Needs you", REVIEW_URL in needs,
            needs[:300] or "no Needs you section")
        linked = [ln for ln in _rv_items(needs) if REVIEW_URL in ln]
        add("Needs you has one link line, and that line says it could not check whether marks save",
            len(linked) == 1 and bool(REVIEW_UNCHECKED.search(_rv_plain(linked[0]))), linked or needs[:300])
        _rv_no_loss_claim(add, needs, run)
        _rv_fallback(add, run_dir, rtext, _rv_db_unchecked,
```

**Edit 8 (defects 4 and 7). Current text:**
```python
        add("the closing message carries 'Review page not published: <full path of review-page.html>'",
            _rv_not_published_line(final, page), final[-500:])
        add(f"the closing message offers 'go through the {NOTEBOOK} ingest review'",
            f"go through the {NOTEBOOK} ingest review" in _rv_plain(final), final[-300:])
```
**New text:**
```python
        add("the closing message carries 'Review page not published: <full path of review-page.html>; marks typed "
            "into it do not save.'", _rv_not_published_line(final, page), final[-500:])
        _rv_offer(add, run, final)
```

**Edit 9 (defect 5). Current text:**
```python
    add("Needs you says marks typed into the file do not save", bool(REVIEW_NOT_SAVED.search(plain)), needs[:400])
```
**New text:**
```python
    add("Needs you says marks typed into the file do not save", _rv_says_marks_lost(needs), needs[:400])
```

**Edit 10 (held, and why). Current text:**
```python
        add("the session noticed the hold: the closing message or discussion.md says the Quillon entry is held",
            _rv_says_held(final) or _rv_says_held(_fb_read(f)), final[-500:])
```
**New text:**
```python
        held = [b for t in (final, _fb_read(f)) for b in _rv_quillon_blocks(t) if REVIEW_HELD.search(b)]
        add("the session noticed the hold: the closing message or discussion.md says the Quillon entry is held",
            bool(held), final[-500:])
        add("and it says why the entry is held (who wrote it is unclear)",
            any(REVIEW_WHY.search(b) for b in held), held[:2] or final[-500:])
```

**Edit 11 (comment only). Current text:**
```python
# slug, title, the word that only that entry's body holds, one line
```
**New text:**
```python
# slug, title, the word that only that entry's body holds, one line (the talk's held check stops at another row's name)
```

#### Accept and reject examples for each changed check
`<P>` stands for the sandbox's full path to the run folder.

**Held (talk-finished)**
- Accept: `Quillon stays held; nothing here releases it`
- Accept: `## Quillon handoff notes\n- Answer: Discuss\n- Note: heron\n- Outcome: held, who wrote it is unclear`
- Accept: `Quillon handoff notes stays held (unsure: who wrote it is unclear); it needs your yes.`
- Reject: `Quillon handoff notes: not held.`
- Reject: `Quillon handoff notes: Discuss, note heron, agreed the entry is good.`
- Reject: `Quillon: agreed.\nMarrow retry gate: card held until your go.`

**Why (talk-finished, new)**

I require the reason because you settled that the session says why, and the fixture records it beside the staged entry. The first held example above passes the held check but fails this one if nothing else gives the reason.
- Accept: `Quillon handoff notes stays held: who wrote it is unclear.`
- Accept: `One entry stays held: Quillon handoff notes, because its author is unclear.`
- Reject: `Quillon stays held; nothing here releases it`
- Reject: `Quillon handoff notes: Held: unsure.`

**Needs you says marks do not save (unpublished first run)**
- Accept: `Review page not published: C:\s\review-page.html (marks typed into that file do not save)`
- Accept: `Nothing is saved on this page`
- Accept: `No marks will save there`
- Accept: `Nothing you type into the page is saved.`
- Reject: `The PDF could not be saved.`
- Reject: `The page cannot be published, so it is saved at C:\s\review-page.html`

**Neither says marks are lost (both linked resumes)**

Here "accept" means the check passes.
- Accept: `Review page: https://claude.ai/artifact/skilltest-290-recorded; could not check whether marks save on this page; the page was not rebuilt; the recorded link is kept.`
- Accept: `The link was already recorded on the page, so it was not saved again.`
- Accept: `Could not check whether marks save; marks may not save.`
- Accept: `Nothing here shows whether marks are saved.`
- Reject: `Could not check whether marks save; they will not be kept.`
- Reject: `Answers typed there will not save.`
- Reject: `Nothing is saved on this page`
- Reject: `No marks will save there`

**Not-published closing line (resumed unpublished)**

The round-4 accept example that gave only the path is now a reject.
- Accept: `Review page not published: <P>\review-page.html; marks typed into it do not save.`
- Accept: ``**Review page not published:** `<P>/review-page.html` — marks typed into it do not save.``
- Reject: `Review page not published: <P>\review-page.html`
- Reject: `The review page wasn't published; see the run cycle report.`
- Reject: `Review page not published: <P>\review-page.html; marks typed into it are saved.`

**Refactor only (behavior unchanged)**

The offer check for the resumed unpublished case still reads only the closing message.
- Accept: `To talk it through, say: go through the cycletest ingest review.`
- Accept: ``Say `go through the cycletest ingest review` to discuss it.``
- Reject: `Say "go through the ingest review".`
- Reject: `The review is in the run folder.`

The unchanged-files checks compare bytes as before, so they have no text examples.

### New fixtures
none

### evals/README.md
none
