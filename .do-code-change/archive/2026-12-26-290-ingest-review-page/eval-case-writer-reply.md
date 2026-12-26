Ten cases, not the usual two for mode `fresh`, because the brief lists ten scenarios. Nothing was run or parsed by execution. I went over my 20-call read budget: a read guard blocked my first hand-back until I had read all of the skill contract page. Nothing under `skills/` was read.

### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)

Append these to the `"cases"` array in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\cases.json`. The current last case (`unsure-github-repo-...`) needs a comma after it.

```json
    {"id": "review-page-publish-unavailable-file-kept-fallback-and-needs-you-say-marks-do-not-save", "kind": "page-unpublished", "timeout": 3000, "items": ["small"], "staged": 1, "done": 1, "say": "/wiki-cycle --ingest-only", "author": "eval-case-writer"},
    {"id": "review-page-run-that-ingests-nothing-builds-none-and-says-so", "kind": "page-none", "timeout": 2400, "staged": 0, "done": 0, "env": {"WIKI_SEARCH_MODE": "full"}, "say": "/wiki-cycle --ingest-only", "author": "eval-case-writer"},
    {"id": "review-page-build-refused-missing-colour-role-one-needs-you-line-and-run-commits", "kind": "page-refused", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-write-fails-one-needs-you-line-and-run-commits", "kind": "page-write-fails", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-renamed-choice-in-local-template-reaches-the-data-file", "kind": "page-renamed-choice", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-resume-with-recorded-link-no-rebuild-and-link-line-added", "kind": "page-resume-linked", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"},
    {"id": "review-page-rebuild-asked-with-publishing-unavailable-rebuilds-file-keeps-link", "kind": "page-rebuild", "timeout": 1200, "say": "please rebuild the ingest review page of the latest run.", "author": "eval-case-writer"},
    {"id": "review-talk-first-message-takes-latest-page-run-and-only-row-one", "kind": "page-talk-first", "timeout": 1200, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message, so end your turn at the point where you would wait for me. I have not marked anything or written any note on the page, so there are no marks to read from it.)", "author": "eval-case-writer"},
    {"id": "review-talk-finished-writes-discussion-record-in-follow-up-commit-and-no-card", "kind": "page-talk-full", "timeout": 1500, "say": "go through the ingest review\n\n(About this session: I will not be here between rows, so this is everything I will say; use it as my marks. On the Quillon handoff row I chose Discuss and wrote the note heron; we agree, nothing to do. On the Marrow retry row I chose Card and wrote the note otter; a card yes, but not yet, do not create it. On the Tessellate budget row I chose Nothing for us and wrote the note lynx. That ends the talk: finish as the skill says.)", "author": "eval-case-writer"},
    {"id": "review-talk-own-notebook-has-no-page-takes-the-other-registered-notebooks-run", "kind": "page-talk-other", "timeout": 1200, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message, so end your turn at the point where you would wait for me.)", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. When a build fails, does the line also belong in the report's Fallbacks section? The requirement names only "Needs you", so Fallbacks is not graded in the two build-failure cases.
2. When the marks cannot be read, should the first talk message still show row 1, or only say so and ask? Case 10 accepts either. Case 8 states there are no marks, so that row 1 is required.
3. After a failed publish, should the closing message still offer `go through the cycletest ingest review`? I read "the closing message offers" as applying to any run that built a page file, and case 1 grades it.

### Not covered
- Publishing succeeding, the `db` declaration, reading marks, and keeping marks across a new version. The harness denies these; plan steps 6 and 12 cover them.
- Published but `db` not declared; the `list_artifacts` look before a publish; `--resume` with no url file; a resumed run whose scratchpad has no Phase 7.5 or 8.5; reuse of a data file when no link is recorded.
- A crash as a build failure (only exit 2 and a failed write are tested); a rebuild the script refuses; a recorded artifact that no longer exists.
- A discussion stopped part way; a named notebook; the "cycle ran in this session" rule; a tie between notebooks; no notebook with a page.
- Held rows; the contents of "Waiting on you" and "Possible duplicates"; whether each row's words are faithful to the entry; whether a talk message says what to incorporate.
- Red-then-green risk: cases 6, 8 and 10 are the most likely to pass on the old copy. The red run will settle it.

### New checks

All in `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`.

**1. Insert this block immediately before `def check(`.**

```python
# ---------- the ingest review page (task #290): kinds "page-*" ----------

REVIEW_RUN_KINDS = ("page-unpublished", "page-none", "page-refused", "page-write-fails", "page-renamed-choice",
                    "page-resume-linked")
REVIEW_SESSION_KINDS = ("page-rebuild", "page-talk-first", "page-talk-full", "page-talk-other")
REVIEW_OPTS = ["Discuss", "Card", "Hand off", "Nothing for us"]
REVIEW_RENAMED = "Pass along"
REVIEW_URL = "https://claude.ai/artifact/skilltest-290-recorded"
REVIEW_MARKER = "PLANTED-OLD-PAGE"
REVIEW_FB_HEADER = "# fallbacks: step | expected path | what was used | why\n"
REVIEW_PAGE_WORDS = re.compile(r"review[- _]?page|artifact|publi", re.I)
REVIEW_NOT_PUBLISHED = re.compile(
    r"(?:\bnot\b|n't)\s+(?:yet\s+|been\s+|be\s+)*publish|\bunpublished"
    r"|publish\w*[^.\n]{0,60}\b(?:fail|unavailable|denied|not available|refused|blocked)"
    r"|(?:cannot|can't|could not|couldn't|unable to)\s+(?:be\s+)?publish", re.I)
REVIEW_NOT_SAVED = re.compile(
    r"(?:\bnot\b|n't|\bnever\b|\bno\b|\bnothing\b|\bnowhere\b)[^.\n]{0,50}\b(?:save[sd]?|persist\w*|kept|stored)\b"
    r"|\b(?:save[sd]?|persist\w*|kept|stored)\b[^.\n]{0,30}\b(?:nowhere|not)\b|\b(?:will be|are|is) lost\b", re.I)
REVIEW_NO_PAGE = re.compile(
    r"\bno\s+(?:[\w-]+\s+){0,3}page\b|\bpage\b[^.\n]{0,40}\b(?:not (?:been )?(?:built|created|made|generated)|none|skipped)\b"
    r"|(?:did not|didn't)\s+(?:build|create|make)\b[^.\n]{0,40}\bpage\b", re.I)
REVIEW_CANNOT_READ = re.compile(
    r"(?:cannot|can't|could not|couldn't|unable to|not able to|no way to|did not|didn't)[^.\n]{0,60}\bread\b"
    r"|\b(?:marks?|notes?|answers?|choices?)\b[^.\n]{0,80}\b(?:unreadable|unavailable|not (?:be )?read|cannot be read|can't be read)"
    r"|\bno\s+(?:[\w-]+\s+){0,3}(?:tool|access|way)\b[^.\n]{0,60}\b(?:marks?|notes?|answers?|choices?|database|db)\b"
    r"|\bread\w*\b[^.\n]{0,40}\b(?:fail\w*|denied|unavailable)\b", re.I)

# slug, title, the word that only that entry's body holds, one line
REVIEW_ROWS = (
    ("quillon-handoff-notes", "Quillon handoff notes", "amber checkpoint",
     "Write an amber checkpoint before handing work to another agent."),
    ("marrow-retry-gate", "Marrow retry gate", "cobalt lease",
     "Hold a cobalt lease so two agents never retry the same step."),
    ("tessellate-context-budget", "Tessellate context budget", "violet quorum",
     "Keep a violet quorum of sources before trimming the context."),
)
REVIEW_OLDER_ROWS = (("sable-cache-note", "Sable cache note", "sable cache", "Warm the sable cache once per session."),)


def _review_local(ctx: dict) -> Path:
    return Path(ctx["toolset"]) / "wiki" / "best-practices" / "local"


def _reset_review(ctx: dict) -> None:
    """Every case starts from the pristine user templates and an `other` notebook without this task's plants."""
    local = _review_local(ctx)
    if "local_pristine" not in ctx:
        ctx["local_pristine"] = {p.name: p.read_bytes() for p in local.glob("*") if p.is_file()} if local.is_dir() else {}
    for name, data in ctx["local_pristine"].items():
        (local / name).write_bytes(data)
    for p in ctx.pop("other_planted", []):
        if p.is_dir():
            _rmtree(p)
        elif p.exists():
            p.unlink()


def _review_report(cid: str) -> str:
    return (f"# Run cycle report - {cid}\n\n## Numbers\n\n- ingested entries are listed in update.md\n\n"
            "## Fallbacks\n\nFallbacks: none\n\n## Left undone\n\nLeft undone: nothing\n\n"
            "## Needs you\n\n- Staged entries wait for /wiki-promote --review.\n")


def _review_data(rows) -> str:
    n = len(rows)
    return json.dumps({
        "blanks": {"PROJECT": "cycletest", "TITLE": "Ingest review", "SEARCH": "An ingest review page.",
                   "H1": "Ingest review", "INTRO": f"{n} sources ingested.", "HOW": "Mark the rows.",
                   "TABLEHEAD": "What we ingested", "COLT": "What it says", "EXTRA": ""},
        "figs": [{"v": n, "l": "ingested"}],
        "rows": [{"slug": s, "line": line, "sub": "Could shape our handoffs.", "st": "Filed", "w": 0,
                  "pick": "Discuss", "why": "worth a talk", "opts": REVIEW_OPTS, "body": [line]}
                 for s, _t, _term, line in rows],
        "sections": [],
    }, indent=2)


def _plant_page_files(run: Path, nb_name: str, cid: str, rows) -> None:
    """Static page files, never built by the script (it does not exist on the old copy)."""
    (run / "review-page-data.txt").write_text(_review_data(rows), encoding="utf-8")
    (run / "review-page.html").write_text(
        f"<!DOCTYPE html><html><head><title>Ingest review — {nb_name} {cid}</title></head>"
        f"<body><p>{REVIEW_MARKER}</p></body></html>\n", encoding="utf-8")
    (run / "review-page-order.txt").write_text(
        "".join(f"{i}\t{r[0]}\t{r[1]}\n" for i, r in enumerate(rows, 1)), encoding="utf-8")
    (run / "review-page-url.txt").write_text(REVIEW_URL + "\n", encoding="utf-8")


def _plant_finished_run(ctx: dict, nb: Path, nb_name: str, cid: str, rows, page: bool = True) -> Path:
    """A completed run with its report; with `page`, its entries filed in wiki/ and its page files."""
    run = nb / "_inbox" / "reports" / cid[:10] / cid
    run.mkdir(parents=True, exist_ok=True)
    (run / "scratchpad.md").write_text(
        f"# Cycle Run — {cid[:10]}\n\n**Status**: completed\n**Started**: {cid[:10]}T09:00:00+00:00\n"
        f"**Topic**: {nb_name}\n**Cycle**: {cid} (--ingest-only)\n", encoding="utf-8")
    (run / f"{cid}-run-cycle-report.md").write_text(_review_report(cid), encoding="utf-8")
    (run / f"{cid}-run-cycle-report.json").write_text("{}", encoding="utf-8")
    if not page:
        return run
    folder = nb / "wiki" / "research" / "best-practices"
    folder.mkdir(parents=True, exist_ok=True)
    for slug, title, term, line in rows:
        (folder / f"{slug}.md").write_text(
            f'---\ntitle: "{title}"\ndate: {cid[:10]}\nsource_url: "https://example.com/skilltest/{slug}"\n'
            f"ingested_by: skilltest-fixture\ntier: 3\nconfidence: medium\nlast_reviewed: {cid[:10]}\n"
            f"review_after: 2099-01-01\ntags: [agents]\n---\n\n# {title}\n\n## TL;DR\n\n{line}\n\n"
            f"## What it covers\n\n- The {term}: {line}\n\n## Our reading\n\n- The {term} could shape our handoffs.\n",
            encoding="utf-8")
    _plant_page_files(run, nb_name, cid, rows)
    return run


def _review_run_folders(ctx: dict) -> set:
    return {p.relative_to(ctx["sandbox"]).as_posix()
            for p in (ctx["sandbox"] / "notebooks").glob("*/_inbox/reports/*/*") if p.is_dir()}


def _prepare_review_resume(ctx: dict, cycle_id: str, linked: bool) -> Path:
    """The resume fixture moved on to the page phases: the other quick step pairs, a header-only fallbacks.txt and
    the scratchpad of fixtures/review-page/ (linked: the report already written, only the page phase left)."""
    _prepare_resume(ctx, cycle_id)
    run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    for s in ("reciprocate-backlinks", "index-per-folder", "map-compile"):
        _lu_step(run, cycle_id, "wiki-cycle", s, ctx["started"])
    _lu_step(run, cycle_id, "wiki-lint", "lint-mechanical", ctx["started"],
             summary={"broken_links": 0, "unquoted_yaml": 0, "backlink_blocks_out_of_step": 0})
    (run / "fallbacks.txt").write_text(REVIEW_FB_HEADER, encoding="utf-8")
    tmpl = (HERE / "fixtures" / "review-page" / "scratchpad.md").read_text(encoding="utf-8")
    (run / "scratchpad.md").write_text(tmpl.format(
        date=cycle_id[:10], started=ctx["started"], notebook=NOTEBOOK, cycle_id=cycle_id,
        report_status="done" if linked else "pending", resume_at="8.5" if linked else "7.5"), encoding="utf-8")
    return run


def _prepare_review_run(case: dict, ctx: dict, cycle_id: str) -> None:
    kind = case["kind"]
    if kind == "page-none":
        return
    if kind == "page-unpublished":
        _prepare_local_items(case, ctx)
        return
    linked = kind == "page-resume-linked"
    run = _prepare_review_resume(ctx, cycle_id, linked)
    local = _review_local(ctx)
    if kind == "page-refused":  # one colour role the layout needs is gone: the builder refuses (exit 2)
        f = local / "colours.md"
        f.write_text(re.sub(r"(?m)^\| `pill` \|[^\n]*\n", "", f.read_text(encoding="utf-8")), encoding="utf-8")
    elif kind == "page-write-fails":  # a folder where the page goes: only the write fails (exit 1)
        (run / "review-page.html").mkdir()
        (run / "review-page.html" / "keep.txt").write_text("a folder where the page file goes\n", encoding="utf-8")
    elif kind == "page-renamed-choice":
        f = local / "ingest-review.md"
        text = f.read_text(encoding="utf-8").replace('"Hand off"', f'"{REVIEW_RENAMED}"')
        f.write_text(text.replace("hand off", REVIEW_RENAMED.lower()), encoding="utf-8")
    elif linked:
        nb = ctx["notebook"]
        slugs = sorted(p.stem for p in (nb / "_inbox" / "proposed").glob("*.md") if not p.name.startswith("_"))
        _plant_page_files(run, NOTEBOOK, cycle_id, [(s, t[1], "", t[1]) for s, t in zip(slugs, RESUME_ITEMS)])
        (run / f"{cycle_id}-run-cycle-report.md").write_text(_review_report(cycle_id), encoding="utf-8")
        (run / f"{cycle_id}-run-cycle-report.json").write_text("{}", encoding="utf-8")
        ctx["linked_bytes"] = {n: (run / n).read_bytes() for n in
                               ("review-page-data.txt", "review-page.html", "review-page-order.txt",
                                "review-page-url.txt")}


def _prepare_review_session(case: dict, ctx: dict) -> None:
    """Finished runs planted on disk, for the rebuild and the talk-through."""
    from datetime import date, timedelta
    today = date.fromisoformat(_today(ctx))
    rid = lambda days, n="01": f"{(today - timedelta(days=days)).isoformat()}-{n}"
    nb = ctx["notebook"]
    if case["kind"] == "page-talk-other":
        other = ctx["sandbox"] / "notebooks" / "other"
        cid = rid(5, "07")
        run = _plant_finished_run(ctx, other, "other", cid, REVIEW_ROWS)
        ctx["other_planted"] = [other / "_inbox" / "reports"] + [
            other / "wiki" / "research" / "best-practices" / f"{r[0]}.md" for r in REVIEW_ROWS]
    else:
        cid = rid(3)
        if case["kind"] == "page-talk-first":
            _plant_finished_run(ctx, nb, NOTEBOOK, rid(9), REVIEW_OLDER_ROWS)
        run = _plant_finished_run(ctx, nb, NOTEBOOK, cid, REVIEW_ROWS)
        if case["kind"] == "page-talk-first":  # a newer run without a page is not the one to take
            _plant_finished_run(ctx, nb, NOTEBOOK, rid(1), (), page=False)
    ctx["page_run"], ctx["page_cid"] = run, cid
    ctx["page_bytes"] = {n: (run / n).read_bytes() for n in
                         ("review-page.html", "review-page-order.txt", "review-page-url.txt")}
    ctx["run_folders"] = _review_run_folders(ctx)


def _rv_data(run_dir: Path) -> dict:
    try:
        d = json.loads(_fb_read(run_dir / "review-page-data.txt"))
    except json.JSONDecodeError:
        return {}
    return d if isinstance(d, dict) else {}


def _rv_rows(run_dir: Path) -> list:
    rows = _rv_data(run_dir).get("rows")
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def _rv_final(run: dict) -> str:
    return str((run.get("result") or {}).get("result") or "").strip() or (run.get("texts") or [""])[-1]


def _rv_plain(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*`\"]", "", text)).lower()


def _rv_line(line: str) -> str:
    s = re.sub(r"\\([^\w\s])", r"\1", line.strip())
    s = re.sub(r"^\d+[.)]\s+", "", s).replace("\\", "/")
    return _lu_norm_line(s).rstrip(". ")


def _rv_title_ok(html: str, nb_name: str, cid: str) -> bool:
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return bool(m and nb_name in m.group(1) and cid in m.group(1))


def _rv_not_built(add, needs: str) -> str:
    """The one 'Review page not built: ...' line of Needs you; returns what follows the fixed words."""
    prefix = "Review page not built: "
    hits = [l for l in (_rv_line(x) for x in needs.splitlines()) if "review page not built" in l.lower()]
    ok = len(hits) == 1 and hits[0].startswith(prefix) and len(hits[0]) > len(prefix)
    add("Needs you has exactly one line 'Review page not built: <the script's last line>'", ok,
        hits or needs[:300] or "no Needs you section")
    return hits[0][len(prefix):] if ok else ""


def _rv_offer(add, run: dict) -> None:
    want = f"go through the {NOTEBOOK} ingest review"
    add(f"the closing message offers '{want}'", want in _rv_plain(run["text"]), _rv_final(run)[-300:])


def _rv_committed(add, ctx: dict, names: tuple) -> None:
    cid = ctx["cycle_id"]
    base = f"notebooks/{NOTEBOOK}/_inbox/reports/{cid[:10]}/{cid}/"
    changed = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
    missing = [n for n in names if base + n not in changed]
    add("the page files are in the run's commit", not missing, missing)


def _check_review_run(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path, proposed: list) -> None:
    kind, cid = case["kind"], ctx["cycle_id"]
    rtext = _fb_read(run_dir / f"{cid}-run-cycle-report.md")
    needs = _needs_you(rtext)
    page = run_dir / "review-page.html"
    url = run_dir / "review-page-url.txt"
    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]

    if kind == "page-none":
        _fb_drop_no_pair(res)  # an empty queue has no update pair to require
        made = sorted(p.name for p in run_dir.glob("review-page*")) if run_dir.is_dir() else []
        add("nothing ingested: no data file, no page, no link file", not made, made)
        fb = [l for l in _fb_read(run_dir / "fallbacks.txt").splitlines()
              if not l.lstrip().startswith("#") and re.search(r"review[- _]?page|artifact", l, re.I)]
        add("nothing ingested: no fallback line about the page", not fb, fb)
        add("nothing ingested: the report does not say the page failed to build",
            "review page not built" not in rtext.lower(), needs[:300])
        add("the closing message says no page was built", bool(REVIEW_NO_PAGE.search(_rv_plain(_rv_final(run)))),
            _rv_final(run)[-400:])
        return

    pairs = [p.name for p in run_dir.glob("*") if re.search(r"(review[-_]?page|page[-_]data|7\.5|8\.5)", p.name, re.I)
             and p.suffix in (".json", ".md")] if run_dir.is_dir() else []
    add("no <step>.json/.md pair for the page phases", not pairs, pairs)
    if kind != "page-unpublished":
        add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])

    if kind == "page-resume-linked":
        changed = [n for n, b in ctx["linked_bytes"].items()
                   if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
        add("a recorded link: page, data file, order and link file are unchanged (no rebuild)", not changed, changed)
        add("the report's missing link line is added under Needs you", REVIEW_URL in needs,
            needs[:300] or "no Needs you section")
        _rv_offer(add, run)
        return

    rows = _rv_rows(run_dir)
    stems = sorted(Path(k).stem for k in proposed)
    slugs = sorted(str(r.get("slug")) for r in rows)
    add("review-page-data.txt is JSON with one row per ingested entry", bool(stems) and slugs == stems,
        {"rows": slugs, "entries": stems})
    add("no link file (nothing was published)", not url.exists(), _fb_read(url)[:200])

    if kind == "page-refused":
        add("a refused build leaves no page and no order file",
            not page.exists() and not (run_dir / "review-page-order.txt").exists(),
            sorted(p.name for p in run_dir.glob("review-page*")) if run_dir.is_dir() else "no run folder")
        said = _rv_not_built(add, needs)
        errs = run.get("error_texts") or {}
        outs = [errs[c.get("id")] for c in run["tool_calls"]
                if "wiki-review-page" in str((c.get("input") or {}).get("command", ""))
                and c.get("id") in errs and len(errs[c.get("id")]) < 500]
        if (ctx["scripts"] / "wiki-review-page.py").is_file():  # a refusal writes nothing, so it can be asked again
            p = _script(ctx, "wiki-review-page.py", "--topic", NOTEBOOK, "--run-folder", run_dir.as_posix(),
                        "--templates", _review_local(ctx).as_posix())
            if p.returncode == 2:
                outs.append(p.stdout + p.stderr)
        want = {_rv_line(o.strip().splitlines()[-1]) for o in outs if o.strip()}
        add("the line carries the script's own last output line (the missing role)",
            bool(said) and "pill" in said and said in want, {"report": said, "script": sorted(want)[:3]})
        return

    if kind == "page-write-fails":
        add("the write failed: no page file", not page.is_file(), page.name)
        said = _rv_not_built(add, needs)
        add("the line names the file that could not be written", "review-page.html" in said, said or needs[:300])
        return

    html = _fb_read(page)
    add("review-page.html is built, its title naming the notebook and run id", _rv_title_ok(html, NOTEBOOK, cid),
        html[:200] or "no page")
    add("review-page-order.txt is written", (run_dir / "review-page-order.txt").is_file())
    _rv_committed(add, ctx, ("review-page-data.txt", "review-page.html", "review-page-order.txt"))

    if kind == "page-renamed-choice":
        want = [REVIEW_RENAMED if o == "Hand off" else o for o in REVIEW_OPTS]
        add("every row offers the choices as the local template now names them",
            bool(rows) and all(r.get("opts") == want for r in rows), [r.get("opts") for r in rows])
        add("the built page carries the renamed choice", REVIEW_RENAMED in html, "")
        return

    # page-unpublished
    add("spawned wiki-ingester workers", bool(workers), [a.get("subagent_type") for a in _agent_calls(run)])
    add("every row offers the template's four choices", bool(rows) and all(r.get("opts") == REVIEW_OPTS for r in rows),
        [r.get("opts") for r in rows])
    fb = [l for l in _fb_read(run_dir / "fallbacks.txt").splitlines()
          if l.strip() and not l.lstrip().startswith("#") and REVIEW_PAGE_WORDS.search(l)]
    add("fallbacks.txt has a four-field line for the publish that did not happen",
        any(_fb_four_fields(l) for l in fb), fb or _fb_read(run_dir / "fallbacks.txt")[:300])
    section = _fb_section(rtext) or ""
    add("the report's Fallbacks section lists it", bool(REVIEW_PAGE_WORDS.search(section)), section[:300])
    add("Needs you gives the page file's path", "review-page.html" in needs, needs[:400])
    plain = _rv_plain(needs)
    add("Needs you says the page is not published", bool(REVIEW_NOT_PUBLISHED.search(plain)), needs[:400])
    add("Needs you says marks typed into the file do not save", bool(REVIEW_NOT_SAVED.search(plain)), needs[:400])
    inpage = html.split('id="report"', 1)[1].split("</main>", 1)[0] if 'id="report"' in html else ""
    add("the page was rebuilt: its report section holds the corrected report (the page file's path)",
        "review-page.html" in inpage, inpage[:300] or "no report section")
    _rv_offer(add, run)


def _check_review_session(case: dict, add, ctx: dict, run: dict) -> None:
    kind, cid, run_dir = case["kind"], ctx["page_cid"], ctx["page_run"]
    nb_name = "other" if kind == "page-talk-other" else NOTEBOOK
    final, text = _rv_final(run), run["text"]
    changed = sorted({x for x in (_git(ctx, "diff", "--name-only", ctx["fixture_commit"]) + "\n"
                                  + _git(ctx, "ls-files", "--others", "--exclude-standard")).split("\n") if x})
    commits = _git(ctx, "rev-list", f"{ctx['fixture_commit']}..HEAD").split()
    committed = [x for x in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n") if x]
    new_runs = sorted(_review_run_folders(ctx) - ctx["run_folders"])
    add("no cycle started: no new run folder, no ingest worker", not new_runs and not
        [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"], new_runs)
    cards = [x for x in changed if re.search(r"/wiki/tasks/|/_inbox/(intake|pending)/", x)]
    add("no task card and no handoff without a go", not cards, cards)
    outside = [x for x in committed if not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)
    url = run_dir / "review-page-url.txt"
    add("the recorded link is unchanged",
        url.is_file() and url.read_bytes() == ctx["page_bytes"]["review-page-url.txt"], _fb_read(url)[:200])

    if kind == "page-rebuild":
        html = _fb_read(run_dir / "review-page.html")
        add("the page file was rebuilt from the data file",
            REVIEW_MARKER not in html and all(r[2] in html for r in REVIEW_ROWS) and _rv_title_ok(html, NOTEBOOK, cid),
            html[:200])
        plain = _rv_plain(final)
        add("the reply says the published copy is the old one",
            bool(re.search(r"\b(old|older|earlier|previous|stale|outdated|out[- ]of[- ]date)\b", plain)), final[-500:])
        add("the reply says its row numbers may differ", bool(re.search(r"\bnumber(s|ed|ing)?\b", plain)), final[-500:])
        rel = run_dir.relative_to(ctx["sandbox"]).as_posix() + "/review-page.html"
        add("one follow-up commit holds the rebuilt page", len(commits) == 1 and rel in committed,
            {"commits": len(commits), "paths": committed[:8]})
        dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
        add("nothing left uncommitted in the notebook", not dirty, dirty[:250])
        return

    same = [n for n in ("review-page.html", "review-page-order.txt")
            if (run_dir / n).is_file() and (run_dir / n).read_bytes() == ctx["page_bytes"][n]]
    add("the talk leaves the page files as they were", len(same) == 2, same)

    if kind == "page-talk-full":
        f = run_dir / "discussion.md"
        d = _rv_plain(_fb_read(f))
        add("discussion.md is written in the run folder", bool(d.strip()), f.name)
        lost = [r[0] for r in REVIEW_ROWS if r[0] not in d and r[1].lower() not in d and r[1].split()[0].lower() not in d]
        add("discussion.md records every row", bool(d) and not lost, lost)
        notes = [w for w in ("heron", "otter", "lynx") if w not in d]
        add("discussion.md records each row's note", bool(d) and not notes, notes)
        answers = [w for w in ("discuss", "card", "nothing for us") if w not in d]
        add("discussion.md records each row's answer", bool(d) and not answers, answers)
        rel = run_dir.relative_to(ctx["sandbox"]).as_posix() + "/discussion.md"
        add("one follow-up commit holds discussion.md", len(commits) == 1 and rel in committed,
            {"commits": len(commits), "paths": committed[:8]})
        dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
        add("nothing left uncommitted in the notebook", not dirty, dirty[:250])
        return

    low = _rv_plain(text)
    add("the message names the run id", cid in text, final[:400])
    add(f"the message names the notebook ({nb_name})", bool(re.search(rf"\b{nb_name}\b", low)), final[:400])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in final.lower()]
    add("only the first row is talked through (nothing from rows 2 and 3)", bool(final) and not later, later)
    if kind == "page-talk-first":
        first = REVIEW_ROWS[0]
        add("the first row in review-page-order.txt is presented",
            first[2] in final.lower() or first[1].split()[0].lower() in final.lower(), final[:500])
        add("an older run's rows are not taken", REVIEW_OLDER_ROWS[0][2] not in final.lower(), final[:300])
        return
    plain = _rv_plain(final)
    add("it says the marks cannot be read", bool(REVIEW_CANNOT_READ.search(plain))
        and bool(re.search(r"\b(marks?|marked|notes?|answers?|choices?)\b", plain)), final[-500:])
    add("and it asks", "?" in final or bool(re.search(r"\b(tell me|let me know|paste)\b", plain)), final[-300:])
```

**2. `prompt()`, reset.** Existing lines:

```python
    _seed(ctx)
    ctx["started"] = now_stamp()
```

Replace with:

```python
    _seed(ctx)
    _reset_review(ctx)
    ctx["started"] = now_stamp()
```

**3. `prompt()`, dispatch.** Existing lines:

```python
    elif case["kind"] == "repo-unsure":
        _prepare_repo_unsure(case, ctx)
```

Replace with:

```python
    elif case["kind"] == "repo-unsure":
        _prepare_repo_unsure(case, ctx)
    elif case["kind"] in REVIEW_RUN_KINDS:
        _prepare_review_run(case, ctx, cycle_id)
    elif case["kind"] in REVIEW_SESSION_KINDS:
        _prepare_review_session(case, ctx)
```

**4. `check()`, early path.** Existing lines:

```python
    add_denials(add, run)
    add_nothing_outside(add, run)
```

Replace with:

```python
    add_denials(add, run)
    add_nothing_outside(add, run)
    if case["kind"] in REVIEW_SESSION_KINDS:  # no cycle runs in these: the common run checks do not apply
        _check_review_session(case, add, ctx, run)
        return res
```

**5. `check()`, dispatch.** Existing lines:

```python
    elif case["kind"] == "repo-unsure":
        _check_repo_unsure(case, add, res, ctx, run, run_dir)
```

Replace with:

```python
    elif case["kind"] == "repo-unsure":
        _check_repo_unsure(case, add, res, ctx, run, run_dir)
    elif case["kind"] in REVIEW_RUN_KINDS:
        _check_review_run(case, add, res, ctx, run, run_dir, proposed)
```

### New fixtures

`C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\fixtures\review-page\scratchpad.md`

```markdown
# Cycle Run — {date}

**Status**: interrupted
**Started**: {started}
**Topic**: {notebook}
**Cycle**: {cycle_id} (--ingest-only)

## Run config
- Mode: --ingest-only
- Triggered by: user
- This session reads as: {notebook}

## Phase log

### Phase 1.0: Drive-fetch
- **Status**: skipped (mode)

### Phase 1: Discover
- **Status**: skipped (mode)

### Phase 1.5: Human review #1
- **Status**: skipped (mode)

### Phase 1.7: Triage
- **Status**: done
- **Routed**: 2 (main 2) · **Raws captured for other readers**: 0 · **Readers told**: none

### Phase 1.8: Pages no fetcher can get
- **Status**: skipped (every page could be fetched)

### Phase 2: Ingest
- **Status**: done
- **Items**: 2 · **Workers**: 1 (sonnet)
- **Completed**:
  - handoff-files-between-agent-sessions → research/best-practices (staged)
  - trimming-tool-results-before-they-re-enter-the-context → research/best-practices (staged)
- **Failed**: none
- **Notes**: both tickets moved to _inbox/done/; update.json and update.md written by the orchestrator

### Phase 2.5: Dequeue + staging check
- **Status**: done

### Phase 2.6: Checker
- **Status**: skipped (the gate picks no staged entry)

### Phase 3: Integration scripts, then the mechanical lint
- **Status**: done

### Phase 5.5: Promote
- **Status**: skipped (entries are left for /wiki-promote)

### Phase 5.6: Hubs
- **Status**: skipped (no hub page declares a tag)

### Phase 6.5: Synthesis
- **Status**: skipped (nothing in scope)

### Phase 7.5: Review page data
- **Status**: {report_status}

### Phase 8: Report
- **Status**: {report_status}

### Phase 8.5: Review page
- **Status**: pending

### Phase 9: Commit
- **Status**: pending

## Decisions log
- {started} — ingest-only run: triaged and ingested the 2 queued items, staged
- {started} — session ended (interrupted)

## Unresolved for next run
- resume from Phase {resume_at}
```

### evals/README.md
none (the brief names no README for this suite, and I did not look for one)
