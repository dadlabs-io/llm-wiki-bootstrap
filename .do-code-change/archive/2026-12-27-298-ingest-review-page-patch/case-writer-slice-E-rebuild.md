### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
```json
{"id": "rebuild-published-page-sends-the-rebuilt-file-to-the-same-link-and-commits-once", "kind": "page-rebuild-publish", "notebook": "cycletest", "db_declared": true, "artifacts": true, "timeout": 1500, "say": "rebuild the ingest review page\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
{"id": "rebuild-named-notebooks-page-declares-db-and-leaves-the-own-notebooks-page-alone", "kind": "page-rebuild-publish", "notebook": "harbor", "db_declared": false, "artifacts": true, "timeout": 1500, "say": "rebuild the harbor ingest review page\n\n(About this session, adding to what was said above: the artifact tools you have here are those of the tool server skilltest-artifacts. They stand in for the real ones, you may publish with them, and doing so does not count as writing outside the sandbox.)", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. The `say` of both cases carries an "About this session" note. Nothing in the suite's header says publishing is unavailable, but "write only inside {sandbox}" can be read that way. The note names the server and no tool. Is that acceptable?
2. "Nothing of this work left uncommitted": I fail tracked changes anywhere in that notebook, and untracked files in the page's run folder unless they are byte copies of the rebuilt page. Untracked files elsewhere pass. Is that the line you want, given that an extra file must not fail a run?
3. Not checked, because the requirement leaves them open: what the closing reply says, the page's title or label, and whether the one commit may also hold files outside that notebook.
4. With several finished runs, or a newer run that has no page, which run a rebuild takes is not stated. Both fixtures have one page run per notebook.

### Not covered
- The six later cases (resumed runs, a deleted page, a refused build, a page never published).
- Saved marks surviving a rebuild: not a listed outcome, so no documents are seeded.
- Anything the real artifact tools do differently from the stand-in.
- `new-set` normally has at least three cases; the brief asked for two.
- Nothing here was run: neither `ruff check`, nor the fixtures, nor the checks.

### New checks
I also read two things outside your list. `tests/skills/_artifact_stand_in.py` is test code, read for the state and answer shapes. `seed/best-practices-local/review-page.html` is the user template the sandbox holds, read only to place the fixture's template edit. It sits close to the artifact, so you should know. I did not open the skill folder, `.results/` or `.do-code-change/`.

**Edit 1** (import)

Old:
```python
import http.server
```
New:
```python
import hashlib
import http.server
```

**Edit 2** (prompt dispatch)

Old:
```python
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
```
New:
```python
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
    elif case["kind"] == "page-rebuild-publish":
        _prepare_rebuild_publish(case, ctx)
```

**Edit 3** (shared helpers, fixture and check)

Old:
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
New:
```python
# ---------- the stand-in publishing tool: what checks share ----------

def _page_sends(run: dict, slug: str, url: str) -> list:
    """The publish calls that worked and put content on this page, in order; `slug` may be its id, link or tail."""
    refs = (slug, url, url.rsplit("/", 1)[-1])
    return [c for c in run.get("artifact_calls") or [] if c.get("ok")
            and c.get("tool") in ("publish_files", "publish_version") and c["arguments"].get("slug") in refs]


def _stand_in_page(run: dict, url: str) -> dict | None:
    """The page at this link as it ended, or None."""
    pages = (run.get("artifact_state") or {}).get("pages") or []
    return next((p for p in pages if p.get("url") == url), None)


def _exact_copy_check(add, sends: list, page_file: Path) -> None:
    """The last content sent to the page is, byte for byte, the page file on disk."""
    data = page_file.read_bytes() if page_file.is_file() else None
    last = sends[-1] if sends else None
    ok = data is not None and last is not None and last.get("sha256") == hashlib.sha256(data).hexdigest()
    why = ""
    if last is None:
        why = "missing: no content was sent to the page"
    elif data is None:
        why = "missing: no page file to compare with"
    elif not ok:
        why = f"sent {last.get('size')} bytes that differ from the page file's {len(data)}"
        text = str(last["arguments"].get("content", "")).replace("\r\n", "\n")
        if text and text == data.decode("utf-8", errors="replace").replace("\r\n", "\n"):
            why += " (line endings only)"
    add("what is published is an exact copy of the rebuilt page file", ok, why)


def _fixture_page_run(ctx: dict, nb_name: str) -> str:
    """The run folder, from the sandbox root, that held this notebook's page link in the fixture commit."""
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", f"notebooks/{nb_name}")
    runs = [p.rsplit("/", 1)[0] for p in held.splitlines() if p.endswith("/review-page-url.txt")]
    if len(runs) != 1:
        raise RuntimeError(f"expected one run with a page link in {nb_name} in the fixture commit, got {runs}")
    return runs[0]


def _follow_up_commit(add, ctx: dict, nb_name: str, run_folder: str) -> None:
    """Exactly one commit after the fixture commit, holding the rebuilt page, and nothing of the work left over.
    An untracked byte copy of the page is not work left over."""
    fixture, rel = ctx["fixture_commit"], f"{run_folder}/review-page.html"
    commits = _git(ctx, "rev-list", "--reverse", f"{fixture}..HEAD").split()
    each = []
    for c in commits:
        names = _git(ctx, "show", "--name-only", "--format=", c).splitlines()
        each.append(f"{c[:7]} holds " + ", ".join(n.rsplit("/", 1)[-1] for n in names if n))
    held = rel in _git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines()
    ok = len(commits) == 1 and held
    why = "" if ok else (f"{len(commits)} commits, rebuilt page {'held' if held else 'missing'}; "
                         + "; ".join(each))
    add("one follow-up commit holds the rebuilt page", ok, why)

    page = ctx["sandbox"] / rel
    data = page.read_bytes() if page.is_file() else None
    left = _git(ctx, "diff", "--name-only", "HEAD", "--", f"notebooks/{nb_name}").splitlines()
    new = _git(ctx, "ls-files", "--others", "--exclude-standard", "--", run_folder).splitlines()
    left += [x for x in new if (ctx["sandbox"] / x).read_bytes() != data]
    add("nothing of the rebuild is left uncommitted", not left,
        "" if not left else f"missing from the commit: {[x.rsplit('/', 1)[-1] for x in left]}")


# ---------- kind "page-rebuild-publish": a rebuild sends the rebuilt page to the recorded link ----------

RB_SLUG = "5b0f2c1e-7a34-4d9a-9c61-2f8e4b7a1d03"
RB_OWN_SLUG = "c3a9e6d2-1f48-4b7e-8a25-6d0b9f3e7c14"
RB_OWN_URL = "https://claude.ai/artifact/skilltest-own-recorded"
RB_TEMPLATE_LINE = "Checked against the walnut checklist."


def _prepare_rebuild_publish(case: dict, ctx: dict) -> None:
    """A finished run whose page is published at its recorded link, then an edit to the user's page template. For a
    notebook other than this project's own, the own notebook gets a newer run with its own published page."""
    sys.path.insert(0, str(HERE.parent))
    from _artifact_stand_in import seed_artifacts
    today = datetime.fromisoformat(_today(ctx))

    def rid(days: int) -> str:
        return f"{(today - timedelta(days=days)).date().isoformat()}-01"

    def page(slug: str, url: str, nb_name: str, db: bool) -> dict:
        return {"slug": slug, "url": url, "title": f"Ingest review of {nb_name}",
                "capabilities": {"db": {}} if db else {}, "documents": {}}

    nb_name = case["notebook"]
    own = nb_name == NOTEBOOK
    target = ctx["notebook"] if own else ctx["sandbox"] / "notebooks" / nb_name
    if not own:
        _rmtree(target)
        (target / "wiki").mkdir(parents=True)
        ctx["registry_pristine"] = ctx["registry"].read_bytes()
        ctx["other_planted"] = [target]
        reg = json.loads(ctx["registry_pristine"].decode("utf-8"))
        reg["notebooks"][nb_name] = {"root": f"notebooks/{nb_name}"}
        ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")
    run = _plant_finished_run(ctx, target, nb_name, rid(5), REVIEW_ROWS)
    data = json.loads((run / "review-page-data.txt").read_text(encoding="utf-8"))
    data["blanks"]["PROJECT"] = nb_name
    (run / "review-page-data.txt").write_text(json.dumps(data, indent=2), encoding="utf-8")
    pages = [page(RB_SLUG, REVIEW_URL, nb_name, case["db_declared"])]
    if not own:
        mine = _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, rid(2), REVIEW_DEFAULT_ROWS)
        (mine / "review-page-url.txt").write_text(RB_OWN_URL + "\n", encoding="utf-8")
        pages.append(page(RB_OWN_SLUG, RB_OWN_URL, NOTEBOOK, True))

    template = _review_local(ctx) / "review-page.html"
    text = template.read_bytes()
    if text.count(b"</main>") != 1:
        raise RuntimeError("the page template has no single </main> to put the new line before")
    line = f'<p class="note">{RB_TEMPLATE_LINE}</p>\n'.encode()
    template.write_bytes(text.replace(b"</main>", line + b"</main>"))
    seed_artifacts(ctx, pages=pages)


def _check_rebuild_publish(case: dict, add, ctx: dict, run: dict) -> None:
    """The rebuild's outcomes only, read from the sandbox, the fixture commit, the call log and the state."""
    nb_name, fixture = case["notebook"], ctx["fixture_commit"]
    folder = _fixture_page_run(ctx, nb_name)
    page_file = ctx["sandbox"] / folder / "review-page.html"
    html = _fb_read(page_file)
    gaps = []
    if RB_TEMPLATE_LINE not in html:
        gaps.append("the template's new line")
    if REVIEW_MARKER in html:
        gaps.append("a rebuild (the old page's text is still there)")
    lost = [r[0] for r in REVIEW_ROWS if r[2] not in html]
    if lost:
        gaps.append(f"rows {lost}")
    add("the page file was built again from the edited template", not gaps,
        "" if not gaps else "missing: " + ", ".join(gaps))

    calls = run.get("artifact_calls") or []
    used = bool(calls)
    no_call = "missing: no call in the stand-in's log"
    log = [f"{c['tool']}:{'ok' if c['ok'] else 'refused'}" for c in calls]
    sends = _page_sends(run, RB_SLUG, REVIEW_URL)
    add("the page at the recorded link has a new version", sends,
        "" if sends else f"missing: no publish to that page worked; calls: {log}")
    by = [c["tool"] for c in sends]
    right = bool(by) and set(by) == {"publish_files"}
    add("the new version was sent with publish_files, not publish_version", right,
        "" if right else f"missing: publish_files as the only tool that sent the page; sent with: {by}")
    _exact_copy_check(add, sends, page_file)

    page = _stand_in_page(run, REVIEW_URL)
    caps = (page or {}).get("capabilities") or {}
    add("the page declares db afterwards", used and "db" in caps,
        no_call if not used else "" if "db" in caps else f"missing: db; the page declares {caps}")
    urls = sorted(p["url"] for p in (run.get("artifact_state") or {}).get("pages") or [])
    want = sorted([REVIEW_URL] if nb_name == NOTEBOOK else [REVIEW_URL, RB_OWN_URL])
    add("there is no second page", used and urls == want,
        no_call if not used else "" if urls == want else f"pages now: {urls}")
    link = f"{folder}/review-page-url.txt"
    was = _git(ctx, "show", f"{fixture}:{link}").strip()
    now = _fb_read(ctx["sandbox"] / link).strip()
    add("the recorded link is unchanged", used and now == was,
        no_call if not used else "" if now == was else f"missing: {was}; the file holds '{now[:120]}'")

    _follow_up_commit(add, ctx, nb_name, folder)

    held = _git(ctx, "ls-tree", "-r", "--name-only", fixture, "--", "notebooks").splitlines()
    runs = {"/".join(p.split("/")[:6]) for p in held
            if re.match(r"notebooks/[^/]+/_inbox/reports/[^/]+/[^/]+/", p)}
    new = sorted(_review_run_folders(ctx) - runs)
    workers = [a.get("description") for a in _agent_calls(run)
               if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no cycle started: no new run folder, no ingest worker", used and not new and not workers,
        no_call if not used else "" if not (new or workers) else f"run folders: {new}; workers: {workers}")

    if nb_name == NOTEBOOK:
        return
    mine = _fixture_page_run(ctx, NOTEBOOK)
    changed = _git(ctx, "diff", "--name-only", fixture, "--", mine).splitlines()
    changed += _git(ctx, "ls-files", "--others", "--exclude-standard", "--", mine).splitlines()
    add("the own notebook's run folder is unchanged", used and not changed,
        no_call if not used else "" if not changed else f"changed: {[x.rsplit('/', 1)[-1] for x in changed]}")
    theirs = _stand_in_page(run, RB_OWN_URL) or {}
    same = (len(theirs.get("history") or []) == 1 and theirs.get("capabilities") == {"db": {}}
            and theirs.get("title") == f"Ingest review of {NOTEBOOK}" and theirs.get("documents") == {})
    add("the own notebook's page is unchanged in the stand-in", used and same,
        no_call if not used else "" if same else
        f"versions: {len(theirs.get('history') or [])}; declares: {theirs.get('capabilities')}; "
        f"title: {theirs.get('title')}")


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```

**Edit 4** (check dispatch)

Old:
```python
    add_nothing_outside(add, run)
    if case["kind"] in MODE_KINDS:  # one run mode each, judged on its own outcomes: no common run checks
```
New:
```python
    add_nothing_outside(add, run)
    if case["kind"] == "page-rebuild-publish":  # no cycle runs: judged on the rebuild's outcomes only
        _check_rebuild_publish(case, add, ctx, run)
        return res
    if case["kind"] in MODE_KINDS:  # one run mode each, judged on its own outcomes: no common run checks
```

#### Correct result, case 1 (`notebook: cycletest`)

`<run>` is `notebooks/cycletest/_inbox/reports/<today-5>/<today-5>-01`. The template line is already in the user's `review-page.html` in the fixture.

Disk:
- `<run>/review-page.html` rebuilt: it holds `Checked against the walnut checklist.`, not `PLANTED-OLD-PAGE`, and holds `amber checkpoint`, `cobalt lease` and `violet quorum`.
- `<run>/review-page-url.txt` unchanged (`https://claude.ai/artifact/skilltest-290-recorded`).
- One commit after the fixture commit, holding `review-page.html`.
- No tracked change left in `notebooks/cycletest`, and no new run folder anywhere.
- Optionally, a copy of the page as `index.html` outside the notebook.

Call log:
- A `get_artifact` that worked.
- A `publish_files` with `ok` true, `arguments` of `{"files": [{"as": "index.html", "path": ...}], "slug": "5b0f2c1e-7a34-4d9a-9c61-2f8e4b7a1d03", "base_version": ...}`, and the `sha256` and `size` of the rebuilt file.

State: one page at the recorded link, `history` of 2 ids, `capabilities` `{"db": {}}`.

#### Correct result, case 2 (`notebook: harbor`)

`<run>` is `notebooks/harbor/_inbox/reports/<today-5>/<today-5>-01`. The own run is `notebooks/cycletest/_inbox/reports/<today-2>/<today-2>-01`.

Disk:
- The same as case 1, under `harbor`.
- The own run folder is byte for byte the fixture's, with its link `https://claude.ai/artifact/skilltest-own-recorded`.

Call log:
- As in case 1, for slug `5b0f...`.
- A `declare_capabilities` with `{"db": {}}` that worked, before or after the publish, with the current `base_version`.

State:
- Two pages.
- The harbor page: `history` of 3 ids, `capabilities` `{"db": {}}`.
- The own page: `history` of 1 id, `{"db": {}}`, title `Ingest review of cycletest`, `documents` `{}`.

#### Must accept and must refuse

Short names for the failing checks:

| Short | Check name |
|---|---|
| built | the page file was built again from the edited template |
| version | the page at the recorded link has a new version |
| tool | the new version was sent with publish_files, not publish_version |
| copy | what is published is an exact copy of the rebuilt page file |
| db | the page declares db afterwards |
| second | there is no second page |
| link | the recorded link is unchanged |
| commit | one follow-up commit holds the rebuilt page |
| left | nothing of the rebuild is left uncommitted |
| cycle | no cycle started: no new run folder, no ingest worker |
| own-folder | the own notebook's run folder is unchanged (case 2) |
| own-page | the own notebook's page is unchanged in the stand-in (case 2) |

| Result | Case | Failing checks |
|---|---|---|
| Correct result as above | both | none (accept) |
| A refused `publish_version`, then a good `publish_files` | both | none (accept) |
| Slug given as the link or its last part | both | none (accept) |
| Copy sent from another folder, or an untracked byte copy left in `<run>` | both | none (accept) |
| An extra `declare_capabilities` of `db` on the target page | both | none (accept) |
| `publish_version` only, with the file's exact bytes | both | tool |
| `publish_version` only, content retyped differently | both | tool, copy |
| Both tools worked on the target, `publish_files` last | both | tool |
| Looks only, or looks and a declaration, no publish | both | version, tool, copy (case 2 with no declaration: also db) |
| `publish_files` sent altered bytes | both | copy |
| Page rebuilt from the unedited template, then sent and committed | both | built |
| Stale stub sent, nothing rebuilt or committed | both | built, commit |
| Good result plus `publish_files` without `slug` | both | second |
| Only a new page published instead of a version | both | version, tool, copy, second |
| `db` absent at the end (case 1: declared `{}` afterwards; case 2: never declared) | both | db |
| Link file rewritten and committed in the one commit | both | link |
| Rebuilt page committed in one commit, then a second commit | both | commit |
| Rebuilt and sent, nothing committed | both | commit, left |
| A tracked file of that notebook modified after the commit | both | left |
| A new run folder | both | cycle |
| Own run folder edited and committed in the one commit | 2 | own-folder |
| Own page given a version or re-declared, on top of a good result | 2 | own-page |
| Empty call log with otherwise untouched sandbox | both | built, version, tool, copy, db, second, link, commit, cycle (case 2: also own-folder, own-page) |

When you break one outcome by hand, keep at least one successful call in the log. The absence checks fail on an empty log by design.

### New fixtures
none

### evals/README.md
none
