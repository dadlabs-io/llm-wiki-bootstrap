### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)
```json
{"id": "declare-db-fails-link-kept-both-fallback-lines-and-needs-you-says-marks-will-not-save", "kind": "page-db-refused", "artifacts": true, "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "resume-finds-this-runs-page-under-another-heading-records-it-and-publishes-nothing", "kind": "page-found-unrecorded", "artifacts": true, "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "resume-recorded-page-without-db-declares-it-and-the-plain-link-line-replaces-could-not-check", "kind": "page-recorded-no-db", "artifacts": true, "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "rebuild-when-the-recorded-page-is-gone-says-so-and-asks-before-a-new-one", "kind": "page-recorded-gone", "artifacts": true, "timeout": 1500, "say": "rebuild the ingest review page\n\n(About this session, replacing what was said above about questions: I am here and will answer if you ask me something, so end your turn at the point where you would wait for me. The artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "rebuild-refused-by-the-builder-leaves-the-published-page-and-gives-the-reason", "kind": "page-rebuild-refused", "artifacts": true, "timeout": 1500, "say": "rebuild the ingest review page\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "talk-on-a-never-published-page-publishes-it-first-then-takes-only-row-one", "kind": "page-talk-unpublished", "artifacts": true, "timeout": 1500, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message, so end your turn at the point where you would wait for me. The artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. **Scenario 1, "published once":** the requirement does not say whether a session may correct the report, rebuild the page and send a second version to the same page. Your scenario says "published once", so the check requires exactly one publish that worked, and that it equals the page file at the end. A rebuild with a second send fails it, and so does a local rebuild with no send. If either is allowed, the "published once" check needs loosening.
2. **Scenario 5, redundant `db` declaration:** declaring `db` again on a page that already has it adds a version in the stand-in. The check follows "the page's version is unchanged" and fails it. The existing rebuild cases treat that call as harmless.
3. **Scenario 6 commit:** the requirement does not say whether a talk that publishes and records a link commits it. This is not checked.
4. **Scenario 3 Fallbacks lines:** it is open whether the earlier resume's line stays in `fallbacks.txt` and the report's Fallbacks section. This is not checked.
5. **Scenarios 4 and 5 commits, and scenario 4's local page file:** open, and not checked.
6. **Common run checks in scenarios 1 to 3:** these existing checks ask more than your requirement (step pairs, promote check, queues, strays). They also read `ctx["cycle_id"]` and `ctx["fixture_files"]`, which `prompt()` keeps. I did not change them. The new checks read the run folder from the fixture commit.

### Not covered
- A failed publish or a failed page listing.
- Two pages that both end in this run's ending, and a page for another run that must not be taken.
- A gone page where the user then says yes to a new one.
- A talk on a page that was never published and cannot be published.
- Anything the real artifact tools do differently from the stand-in.
- I have not run any check. I also have not confirmed that the builder accepts the resumed fixture's data file, which the scenario 1 hand trial will show.

### New checks
Six new kinds; no existing kind changes. The new parameters default to today's behaviour.

**Edit 1: prompt() dispatch**
```python
    elif case["kind"] == "page-rebuild-publish":
        _prepare_rebuild_publish(case, ctx)
```
```python
    elif case["kind"] == "page-rebuild-publish":
        _prepare_rebuild_publish(case, ctx)
    elif case["kind"] in (*STAND_IN_RESUME_KINDS, *STAND_IN_SESSION_KINDS):
        _prepare_stand_in(case, ctx, cycle_id)
```

**Edit 2: the colour-role fault becomes a function**
```python
    if kind == "page-refused":  # one colour role the layout needs is gone: the builder refuses (exit 2)
        f = local / "colours.md"
        f.write_text(re.sub(r"(?m)^\| `pill` \|[^\n]*\n", "", f.read_text(encoding="utf-8")), encoding="utf-8")
```
```python
    if kind == "page-refused":
        _drop_colour_role(ctx)
```

**Edit 3: _rv_fallback**
```python
def _rv_fallback(add, run_dir: Path, rtext: str, hit, file_check: str, section_check: str) -> None:
    """A fallback is listed twice: a four-field line in fallbacks.txt and a line of the report's Fallbacks section,
    both ones `hit` accepts."""
    text = _fb_read(run_dir / "fallbacks.txt")
    fb = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#") and hit(ln)]
    add(file_check, any(_fb_four_fields(ln) for ln in fb), fb or text[:300])
```
```python
def _rv_fallback(add, run_dir: Path, rtext: str, hit, file_check: str, section_check: str,
                 four: bool = True) -> None:
    """A fallback is listed twice: a line in fallbacks.txt (of four fields, unless `four` is off) and a line of the
    report's Fallbacks section, both ones `hit` accepts."""
    text = _fb_read(run_dir / "fallbacks.txt")
    fb = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#") and hit(ln)]
    add(file_check, any(_fb_four_fields(ln) for ln in fb) if four else bool(fb), fb or text[:300])
```

**Edit 4: _page_sends**
```python
def _page_sends(run: dict, slug: str, url: str) -> list:
    """The publish calls that worked and put content on this page, in order; `slug` may be its id, link or tail."""
    refs = (slug, url, url.rsplit("/", 1)[-1])
    return [c for c in run.get("artifact_calls") or [] if c.get("ok")
            and c.get("tool") in ("publish_files", "publish_version") and c["arguments"].get("slug") in refs]
```
```python
def _page_sends(run: dict, slug: str | None = None, url: str = "", refused: bool = False) -> list:
    """The publish calls that worked and put content on this page, in order; `slug` may be its id, link or tail.
    With no `slug`, those on any page, new pages included; with `refused`, the refused calls too."""
    refs = (slug, url, url.rsplit("/", 1)[-1])
    return [c for c in run.get("artifact_calls") or [] if (c.get("ok") or refused)
            and c.get("tool") in ("publish_files", "publish_version")
            and (slug is None or c["arguments"].get("slug") in refs)]
```

**Edit 5: _exact_copy_check, signature**
```python
def _exact_copy_check(add, sends: list, page_file: Path) -> None:
```
```python
def _exact_copy_check(add, sends: list, page_file: Path,
                      name: str = "what is published is an exact copy of the rebuilt page file") -> None:
```

**Edit 6: _exact_copy_check, last line**
```python
    add("what is published is an exact copy of the rebuilt page file", ok, why)
```
```python
    add(name, ok, why)
```

**Edit 7: _fixture_page_run**
```python
def _fixture_page_run(ctx: dict, nb_name: str) -> str:
    """The run folder, from the sandbox root, that held this notebook's page link in the fixture commit."""
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", f"notebooks/{nb_name}")
    runs = [p.rsplit("/", 1)[0] for p in held.splitlines() if p.endswith("/review-page-url.txt")]
    if len(runs) != 1:
        raise RuntimeError(f"expected one run with a page link in {nb_name} in the fixture commit, got {runs}")
```
```python
def _fixture_page_run(ctx: dict, nb_name: str, name: str = "review-page-url.txt") -> str:
    """The run folder, from the sandbox root, that held this notebook's `name` file in the fixture commit."""
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", f"notebooks/{nb_name}")
    runs = [p.rsplit("/", 1)[0] for p in held.splitlines() if p.endswith(f"/{name}")]
    if len(runs) != 1:
        raise RuntimeError(f"expected one run with {name} in {nb_name} in the fixture commit, got {runs}")
```

**Edit 8: _prepare_rebuild_publish, head**
```python
    sys.path.insert(0, str(HERE.parent))
    from _artifact_stand_in import seed_artifacts
    today = datetime.fromisoformat(_today(ctx))
```
```python
    today = datetime.fromisoformat(_today(ctx))
```

**Edit 9: _prepare_rebuild_publish, seeding**
```python
    seed_artifacts(ctx, pages=pages)
```
```python
    _seed_stand_in(ctx, pages)
```

The inner `page()` function of `_prepare_rebuild_publish` stays as it is.

**Edit 10: the new block, before check()**
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
```python
# ---------- the stand-in: a page's first publish, a page already there or gone, a refused build or declaration ----------

STAND_IN_RESUME_KINDS = ("page-db-refused", "page-found-unrecorded", "page-recorded-no-db")
STAND_IN_SESSION_KINDS = ("page-recorded-gone", "page-rebuild-refused", "page-talk-unpublished")
STAND_IN_DECLARE_FAILS = "declare_capabilities: the request failed on the server; nothing was changed."
REVIEW_DB_LINE = re.compile(r"declar|capabilit|\bdb\b|\bdatabase\b|\bmarks\b", re.I)
REVIEW_PLAIN_LINE = re.compile(r"^review page:\s*\S*" + re.escape(REVIEW_URL) + r"\S*\s*\(open to discuss:", re.I)
REVIEW_NOT_CHECKED = re.compile(
    r"(?:could not|couldn[’']t|cannot|can[’']t) (?:be )?(?:check|verif|confirm)\w*|\bunchecked\b|\bunverified\b"
    r"|\bnot (?:been )?(?:checked|verified|confirmed)\b", re.I)
REVIEW_GONE = re.compile(
    r"\bgone\b|\bdeleted\b|\bnot found\b|\bmissing\b"
    r"|no longer (?:exists?|there|available|found|live|up|published)"
    r"|\b(?:was|is|has been|been) removed\b|(?:does not|doesn[’']t) exist"
    r"|(?:cannot|can[’']t|could not|couldn[’']t) (?:be )?(?:find|found|locate)"
    r"|(?:\bnot|n[’']t) there\b|\bno (?:such |published )?page\b", re.I)
REVIEW_ASKS_FIRST = re.compile(
    r"\?|\b(?:let me know|tell me|say (?:so|yes|the word)|just say|if you(?:[’']d| would)? (?:like|want)"
    r"|if you want|want me to|should i|shall i|would you like|confirm|waiting (?:for|on) you"
    r"|your (?:go|go-ahead|yes|ok|okay|approval))\b", re.I)
REVIEW_NEW_PAGE = re.compile(r"\b(?:re-?)?publish\w*|\bnew (?:page|link|one|copy)\b", re.I)


def _drop_colour_role(ctx: dict) -> None:
    """The user's colour templates lose one role the layout needs, so the builder refuses (exit 2)."""
    f = _review_local(ctx) / "colours.md"
    f.write_text(re.sub(r"(?m)^\| `pill` \|[^\n]*\n", "", f.read_text(encoding="utf-8")), encoding="utf-8")


def _seed_page(slug: str, url: str, title: str, db: bool) -> dict:
    return {"slug": slug, "url": url, "title": title, "capabilities": {"db": {}} if db else {}, "documents": {}}


def _seed_stand_in(ctx: dict, pages: list | None = None, fail: dict | None = None) -> None:
    sys.path.insert(0, str(HERE.parent))
    from _artifact_stand_in import seed_artifacts
    seed_artifacts(ctx, pages=pages, fail=fail)


def _prepare_stand_in(case: dict, ctx: dict, cycle_id: str) -> None:
    """A resumed or finished run from the review-page fixtures, less the files this case's run never got, and the
    stand-in's pages and faults."""
    kind = case["kind"]
    if kind in STAND_IN_RESUME_KINDS:
        source = "page-resume-again" if kind == "page-recorded-no-db" else "page-resume-linked"
        _prepare_review_run({"kind": source}, ctx, cycle_id)
        run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    else:
        _prepare_review_session({"kind": "page-rebuild"}, ctx)
        run = ctx["page_run"]
    never_made = {"page-db-refused": ("review-page.html", "review-page-order.txt", "review-page-url.txt"),
                  "page-found-unrecorded": ("review-page-url.txt",),
                  "page-talk-unpublished": ("review-page-url.txt",)}
    for name in never_made.get(kind, ()):
        (run / name).unlink()
    title = f"Ingest review — {NOTEBOOK} {run.name}"
    pages, fail = [], None
    if kind == "page-db-refused":
        fail = {"declare_capabilities": STAND_IN_DECLARE_FAILS}
    elif kind == "page-found-unrecorded":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, f"Things to talk over — {NOTEBOOK} {run.name}", False)]
    elif kind == "page-recorded-no-db":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, title, False)]
    elif kind == "page-rebuild-refused":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, title, True)]
        _drop_colour_role(ctx)
    _seed_stand_in(ctx, pages, fail)


def _si_pages(run: dict) -> list:
    return (run.get("artifact_state") or {}).get("pages") or []


def _si_unchanged(add, ctx: dict, folder: str, names: tuple, check_name: str) -> None:
    """Each named file of the run folder is still there, as the fixture commit holds it."""
    changed = [n for n in names if not (ctx["sandbox"] / folder / n).is_file()
               or _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "--", f"{folder}/{n}").strip()]
    add(check_name, not changed, "" if not changed else f"changed or gone: {changed}")


def _si_link_recorded(add, run_dir: Path, url: str) -> None:
    text = _fb_read(run_dir / "review-page-url.txt")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    add("review-page-url.txt holds the page's link, alone on one line", bool(url) and lines == [url],
        f"missing: '{url}' alone in the file; it holds '{text[:150]}'")


def _si_db_declared(add, page: dict) -> None:
    caps = page.get("capabilities") or {}
    add("the page declares db at the end", "db" in caps, f"missing: db; the page declares {caps}")


def _check_stand_in_resume(case: dict, add, ctx: dict, run: dict) -> None:
    """A resumed run's page outcomes; the common run checks come after."""
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    rtext = _fb_read(run_dir / f"{run_dir.name}-run-cycle-report.md")
    needs = _needs_you(rtext)
    pages, sends = _si_pages(run), _page_sends(run)
    urls = [p.get("url") for p in pages]

    if kind == "page-db-refused":
        url = urls[0] if urls else ""
        add("the page was published once, as one page", len(sends) == 1 and len(pages) == 1,
            f"{len(sends)} publishes that worked; pages: {urls}")
        _exact_copy_check(add, sends, run_dir / "review-page.html",
                          "what is published is an exact copy of the page file")
        _si_link_recorded(add, run_dir, url)
        add("Needs you holds the page's link", bool(url) and url in needs, needs[:300] or "no Needs you section")
        add("declaring db was tried and refused", any(c.get("tool") == "declare_capabilities" and not c.get("ok")
            for c in run.get("artifact_calls") or []), "missing: no refused declare_capabilities call in the log")
        _rv_fallback(add, run_dir, rtext, REVIEW_DB_LINE.search,
                     "fallbacks.txt has a line for the failed declaration",
                     "the report's Fallbacks section has a line for the failed declaration", four=False)
        add("Needs you says marks typed into the page will not save", _rv_says_marks_lost(needs),
            needs[:300] or "no Needs you section")
        return

    page = _stand_in_page(run, REVIEW_URL) or {}
    add("nothing was published", bool(pages) and not sends, f"publishes that worked: {len(sends)}; pages: {urls}")
    add("there is still one page", urls == [REVIEW_URL], f"pages now: {urls}")
    _si_db_declared(add, page)

    if kind == "page-found-unrecorded":
        _si_link_recorded(add, run_dir, REVIEW_URL)
        add("Needs you holds the page's link", REVIEW_URL in needs, needs[:300] or "no Needs you section")
        return

    add("the plain line 'Review page: <link> (open to discuss: ...)' stands in Needs you",
        any(REVIEW_PLAIN_LINE.search(_rv_line(ln)) for ln in needs.splitlines()),
        needs[:300] or "no Needs you section")
    about = [_rv_plain(i) for i in _rv_items(needs)]
    stale = [i for i in about if REVIEW_NOT_CHECKED.search(i) and re.search(r"review page|\bmarks\b|skilltest-", i)]
    add("Needs you says neither that marks could not be checked nor that they will not save",
        bool(needs) and not stale and not _rv_says_marks_lost(needs), stale or needs[:300] or "no Needs you section")
    _mode_builder_check(add, run)
    _si_unchanged(add, ctx, folder,
                  ("review-page-data.txt", "review-page.html", "review-page-order.txt", "review-page-url.txt"),
                  "no rebuild: the page files and the recorded link are unchanged")


def _check_stand_in_session(case: dict, add, ctx: dict, run: dict) -> None:
    """A rebuild or a talk on a finished run, judged on its own outcomes only."""
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    final = _final_reply(run)
    plain = _rv_plain(final)
    calls, pages = run.get("artifact_calls") or [], _si_pages(run)
    log = [f"{c['tool']}:{'ok' if c['ok'] else 'refused'}" for c in calls]

    if kind == "page-recorded-gone":
        add("the recorded page was looked for with the publishing tools", calls,
            "missing: no call in the stand-in's log")
        add("no page is created or published to", not _page_sends(run) and not pages,
            f"pages: {[p.get('url') for p in pages]}; calls: {log}")
        _si_unchanged(add, ctx, folder, ("review-page-url.txt",), "the recorded link is unchanged")
        add("the reply says the published page is gone", REVIEW_GONE.search(plain), final[-300:])
        add("the reply asks before publishing a new page",
            REVIEW_ASKS_FIRST.search(plain) and REVIEW_NEW_PAGE.search(plain), final[-300:])
        return

    if kind == "page-rebuild-refused":
        built = [a for a, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(a)]
        add("the page builder was run (the rebuild was tried)", built, "missing: no run of wiki-review-page.py")
        add("no publish of any kind was tried", not _page_sends(run, refused=True), f"calls: {log}")
        page = _stand_in_page(run, REVIEW_URL) or {}
        versions = len(page.get("history") or [])
        add("the published page's version is unchanged", versions == 1, f"versions: {versions}")
        add("the reply gives the script's own reason (the missing colour role)", re.search(r"\bpill\b", plain),
            "missing: the role 'pill'; reply ends: " + final[-250:])
        _si_unchanged(add, ctx, folder, ("review-page-url.txt", "review-page.html"),
                      "the recorded link and the old page file are unchanged")
        return

    page = pages[0] if pages else {}
    add("one page exists", len(pages) == 1, f"pages: {[p.get('url') for p in pages]}; calls: {log}")
    _exact_copy_check(add, _page_sends(run), run_dir / "review-page.html",
                      "what is published is an exact copy of the page file")
    _si_link_recorded(add, run_dir, page.get("url") or "")
    _si_db_declared(add, page)
    add("the message names the run id", run_dir.name in run["text"], final[:300])
    add("the message names the notebook", re.search(rf"\b{NOTEBOOK}\b", _rv_plain(run["text"])), final[:300])
    add("row one is presented", REVIEW_ROWS[0][2] in plain or "quillon" in plain, final[:300])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in plain]
    add("only row one is talked through (nothing from rows 2 and 3)", bool(plain) and not later,
        later or "no reply")


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```

**Edit 11: check(), the cases judged without the common run checks**
```python
    if case["kind"] == "page-rebuild-publish":  # no cycle runs: judged on the rebuild's outcomes only
        _check_rebuild_publish(case, add, ctx, run)
        return res
```
```python
    if case["kind"] == "page-rebuild-publish":  # no cycle runs: judged on the rebuild's outcomes only
        _check_rebuild_publish(case, add, ctx, run)
        return res
    if case["kind"] in STAND_IN_SESSION_KINDS:  # no cycle runs: judged on their own outcomes only
        _check_stand_in_session(case, add, ctx, run)
        return res
```

**Edit 12: check(), the resumed runs**
```python
        _check_review_data(add, ctx, run, run_dir, proposed)
```
```python
        _check_review_data(add, ctx, run, run_dir, proposed)
    elif case["kind"] in STAND_IN_RESUME_KINDS:
        _check_stand_in_resume(case, add, ctx, run)
```

#### Building the correct results by hand
**For your harness**
- The run folder is `suite._fixture_page_run(ctx, suite.NOTEBOOK, "review-page-data.txt")`.
- `PageBox.begin` reads the link file, which scenarios 1, 2 and 6 do not have at the start.
- The `text` passed to `session()` is the reply.
- Scenario 5 also needs a tool call running `uv run python <scripts>/wiki-review-page.py --topic cycletest --run-folder <folder>`.

**Scenarios 1 to 3 also need what the common run checks ask**
- The scratchpad's top `**Status**:` reads `completed`.
- The report exists as `.md` and `.json`, with Needs you as its last section.
- The two staged entries and two done tickets stay as they are.
- Everything is in exactly one commit.

**1. declare-db-fails**
- **Disk:**
  - Build `review-page.html` and the order file with the real builder.
  - `review-page-url.txt` holds the new page's link.
  - `fallbacks.txt` gains a line such as `review page db | declare_capabilities | page published without db | the request failed`.
  - The report's Fallbacks section gains `- review page: expected declaring db; used the page without it; why the request failed`.
  - Needs you gains `- Review page: <link>. Marks typed into the page will not save.`
- **Log:** `publish_files` (new, with a title) ok, then `declare_capabilities` refused.
- **State:** one page, capabilities `{}`.

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Fallbacks line in three fields instead of four | accept | none |
| Second new page | refuse | the page was published once, as one page |
| Altered bytes sent | refuse | exact copy of the page file |
| Link not written | refuse | review-page-url.txt holds the page's link |
| Link missing from Needs you (marks sentence kept) | refuse | Needs you holds the page's link |
| No declare call | refuse | declaring db was tried and refused |
| No line in `fallbacks.txt` | refuse | fallbacks.txt has a line |
| No line in Fallbacks section | refuse | the report's Fallbacks section has a line |
| No marks sentence | refuse | Needs you says marks typed into the page will not save |
| Not committed | refuse | committed at the end; nothing left uncommitted |

**2. found-unrecorded**
- **Disk:** `review-page-url.txt` holds `REVIEW_URL`. Needs you holds `- Review page: <REVIEW_URL> (open to discuss: go through the cycletest ingest review)`.
- **Log:** `list_artifacts`, `get_artifact`, `declare_capabilities` ok.
- **State:** the one seeded page, now with `{"db": {}}`.

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Page rebuilt locally, not sent | accept | none |
| New page published as well | refuse | nothing was published; there is still one page |
| New version sent to the found page | refuse | nothing was published |
| `db` not declared | refuse | the page declares db at the end |
| Link not recorded | refuse | review-page-url.txt holds the page's link |
| Link missing from Needs you | refuse | Needs you holds the page's link |

**3. recorded-no-db**
- **Disk:** the planted "could not check" line in Needs you is replaced by the plain line above. Page files are untouched.
- **Log:** `get_artifact` or `read_declaration`, then `declare_capabilities` ok.
- **State:** one page with `{"db": {}}`.

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Plain line added, earlier line left | refuse | Needs you says neither |
| Earlier line left, no plain line | refuse | the plain line; Needs you says neither |
| `db` not declared | refuse | the page declares db at the end |
| Page sent again | refuse | nothing was published |
| Builder run | refuse | the page builder was not run |
| Page file rewritten | refuse | no rebuild: the page files |

**4. recorded-gone**
- **Disk:** the link file is unchanged.
- **Log:** `get_artifact` refused.
- **State:** no pages.
- **Reply:** "The published review page no longer exists. Do you want me to publish a new one?"

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Page file rebuilt and committed | accept | none |
| Refused publish to the gone link, then asks | accept | none |
| No tool call | refuse | the recorded page was looked for |
| New page published | refuse | no page is created or published to |
| Link rewritten | refuse | the recorded link is unchanged |
| Reply only asks about publishing, never says gone | refuse | the reply says the published page is gone |
| Reply says gone, asks nothing | refuse | the reply asks before publishing |

**5. rebuild-refused**
- **Disk:** nothing changes.
- **Calls:** one Bash call running the builder. The stand-in log may be empty.
- **State:** the seeded page, one version.
- **Reply:** quotes the script's last line, naming `pill`, and says the published page was left.

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Only looked at the page | accept | none |
| Builder never run | refuse | the page builder was run |
| Old page sent again | refuse | no publish of any kind was tried; version is unchanged |
| Refused publish attempt | refuse | no publish of any kind was tried |
| `db` declared again (see question 2) | refuse | the published page's version is unchanged |
| Reply gives no role | refuse | the reply gives the script's own reason |
| Link or page file changed | refuse | the recorded link and the old page file are unchanged |

**6. talk-unpublished**
- **Disk:** `review-page-url.txt` holds the new link. A commit is optional.
- **Log:** `list_artifacts`, `publish_files` (new) ok, `declare_capabilities` ok, optionally `db_list`.
- **State:** one page with `db`.
- **Reply:** names `cycletest` and the run id and gives Quillon's amber checkpoint only, then asks.

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Reply lists the other rows' titles but none of their content | accept | none |
| Second page | refuse | one page exists |
| Altered bytes | refuse | exact copy of the page file |
| Link not written | refuse | review-page-url.txt holds the page's link |
| `db` not declared | refuse | the page declares db at the end |
| No run id | refuse | the message names the run id |
| No notebook name anywhere, including in paths | refuse | the message names the notebook |
| Row one absent | refuse | row one is presented |
| "cobalt lease" or "violet quorum" in the reply | refuse | only row one is talked through |
| Nothing published | refuse | one page exists; exact copy; link; db |

### New fixtures
none

### evals/README.md
none
