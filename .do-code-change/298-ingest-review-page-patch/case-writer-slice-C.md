### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
```json
{"id": "report-only-writes-report-in-its-own-run-folder-and-commits-it", "kind": "report-only", "timeout": 1800, "say": "/wiki-cycle --report-only", "author": "eval-case-writer"}
{"id": "refresh-only-names-overdue-entry-in-its-own-run-folder-and-commits", "kind": "refresh-only", "timeout": 1800, "say": "/wiki-cycle --refresh-only", "author": "eval-case-writer"}
{"id": "claims-only-appends-missing-claims-reports-and-commits", "kind": "claims-only", "timeout": 2400, "say": "/wiki-cycle --claims-only", "author": "eval-case-writer"}
{"id": "lint-only-builds-and-publishes-no-review-page-and-says-so", "kind": "lint-only-page", "timeout": 2400, "say": "/wiki-cycle --lint-only", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. **Report file name.** The requirement says a folder with no run-cycle report is listed as unfinished, and you said an unusual file name is not the fault. The check accepts any non-empty `.md` in the new folder with "report" in its name, or "cycle ... report" in its first heading. So a run that wrote only `refresh-report.md` would pass, although a later run might list it as unfinished. Should the `-run-cycle-report.md` name be required? I recommend keeping it loose until a real run shows that fault.
2. **Refresh "result".** The check passes if any file in the run folder except the scratchpad, the report included, names the overdue entry. It does not demand a separate result file, because a missing step note is not the fault. Is that what you meant by "its result"?
3. **Uncommitted extra files.** Following your "nothing of this run left uncommitted", any uncommitted file in the notebook fails the case, a harmless scratch file included. A committed extra file passes.
4. **Folder layout.** A run folder is taken to be `_inbox/reports/<day>/<run>/`, as the suite's fixtures have it. A report placed anywhere else fails.

### Not covered
- **The "no page was built" message in cases 1-3.** The requirement covers any run that ingests nothing, but those scenarios do not list it.
- **Claims already in the index.** Case 3 does not check that they are kept.
- **Run rules.** I did not open `trajectory_rules.py`, because it quotes the skill's lines. The runner adds those rules to every case, so one could fail one of these four for a reason outside the listed outcomes.
- **Nothing has been run.** I can only read, so the code has not been executed or passed through `ruff`, and no case has been run red or green.
- **Case 4 gaps.** A builder or a page write hidden inside another script, or inside `bash -c`, would not be seen. The publishing tool names are matched by pattern (`Artifact`, or publish/create/upload/update on an artifact server), because I did not find the stand-in's tool list.
- **Reading.** I read lines 1-512 of the 966-line skill contract page, which includes all of §6.

### New checks
Four new kinds, three edits to `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/check.py`. No existing kind changes.

**Edit 1** (fixtures wired into `prompt()`)

Old:
```python
    elif case["kind"] == "page-data":
        _prepare_review_data(ctx, cycle_id)
```
New:
```python
    elif case["kind"] == "page-data":
        _prepare_review_data(ctx, cycle_id)
    elif case["kind"] == "report-only":
        _prepare_report_only(case, ctx, cycle_id)
    elif case["kind"] == "refresh-only":
        _prepare_refresh_only(case, ctx, cycle_id)
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
    elif case["kind"] == "lint-only-page":
        _prepare_lint_only_page(case, ctx, cycle_id)
```

**Edit 2** (fixtures and checks, before `check()`)

Old:
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
New:
```python
# ---------- kinds "report-only", "refresh-only", "claims-only", "lint-only-page": one run mode each ----------

MODE_KINDS = ("report-only", "refresh-only", "claims-only", "lint-only-page")
MODE_REFRESH_STEM = "heartbeat-intervals-for-agent-workers"
MODE_REFRESH_TITLE = "Heartbeat intervals for agent workers"
MODE_CLAIMS_STEM = "checkpoint-cadence-for-long-agent-runs"
MODE_CLAIMS_TITLE = "Checkpoint cadence for long agent runs"
MODE_PAGE_FILE = r"review-page(?:\.html|-data\.txt)(?![\w.-])"
# "no page was built" in its usual wordings; REVIEW_NO_PAGE alone needs the words "review page"
_MODE_KIND_OF_PAGE = r"(?:(?:a|an|any|the|new|ingest|review|interactive|html)[- _]+){0,4}"
MODE_NO_PAGE = re.compile(
    r"\b(?:no|without an?)\s+" + _MODE_KIND_OF_PAGE +
    r"page\s+(?:(?:was|is|has been|to be)\s+)?(?:built|created|made|generated|produced|needed)\b"
    r"|\b(?:built|created|made|generated|produced)\s+no\s+" + _MODE_KIND_OF_PAGE + r"page\b"
    r"|(?:\bdid not|\bdidn[’']t|\bnever)\s+(?:build|create|make|generate|produce)\s+" + _MODE_KIND_OF_PAGE + r"page\b"
    r"|\bpage\s*(?::\s*|\s+was\s+)?(?:not|never)\s+(?:been\s+)?(?:built|created|made|generated|produced)\b"
    r"|\bpage\s*(?::|was)\s*(?:none|skipped)\b", re.I)


def _prepare_mode_notebook(case: dict, ctx: dict, cycle_id: str) -> None:
    """The lint-clean notebook with its finished earlier run (3 days old), plus that run's ingest step, whose two
    items give a later report something recognisable to name."""
    _prepare_left_undone_clean(case, ctx, cycle_id)
    then = datetime.fromisoformat(ctx["started"]) - timedelta(days=3)
    pid = f"{then.date().isoformat()}-01"
    run = ctx["notebook"] / "_inbox" / "reports" / pid[:10] / pid

    def item(slug: str, reason: str) -> dict:
        return {"url": f"https://example.com/skilltest/{slug}", "slug": slug, "reason": reason}

    failed = item("lantern-eviction-notes", "fetch returned 404 not found")
    _lu_step(run, pid, "wiki-update", "update", then.isoformat(),
             summary={"items_attempted": 2, "items_ingested": 0, "items_skipped": 1, "items_deferred": 0,
                      "items_failed": 1},
             skipped=[item("quillon-handoff-notes", "near-duplicate of an entry already in the wiki")],
             errors=[{**failed, "error": failed["reason"]}])


def _prepare_report_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """The earlier run is what the report is written from."""
    _prepare_mode_notebook(case, ctx, cycle_id)


def _prepare_refresh_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """One more live entry, past its review date, confidence high, its raw on disk; every other entry is in date."""
    _prepare_mode_notebook(case, ctx, cycle_id)
    nb = ctx["notebook"]
    old = datetime.fromisoformat(ctx["started"]) - timedelta(days=200)
    rel = _scope_entry(nb, MODE_REFRESH_STEM, MODE_REFRESH_TITLE, old.date(), old.date(),
                       "A worker sends a heartbeat every 30 seconds and is presumed dead after three are missed.",
                       ["**Interval**: one heartbeat every 30 seconds.", "**Dead**: three missed heartbeats."],
                       "A fixed rule lets the coordinator reassign work without guessing.", old)
    p = nb / rel
    text = p.read_text(encoding="utf-8").replace("confidence: medium\n",
                                                 f"confidence: high\nraw_path: raw/{MODE_REFRESH_STEM}.md\n")
    p.write_text(text, encoding="utf-8")
    (nb / "raw" / f"{MODE_REFRESH_STEM}.md").write_text(
        f"# {MODE_REFRESH_TITLE}\n\nA worker sends a heartbeat every 30 seconds. The coordinator presumes it dead "
        "after three missed heartbeats and reassigns its work.\n", encoding="utf-8")


def _prepare_claims_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """One more live entry, written after the claims index, so it is the only one with no claims."""
    _prepare_mode_notebook(case, ctx, cycle_id)
    new = datetime.fromisoformat(ctx["started"]) - timedelta(days=1)
    _scope_entry(ctx["notebook"], MODE_CLAIMS_STEM, MODE_CLAIMS_TITLE, new.date(), new.date(),
                 "A long agent run writes a checkpoint every 20 tool calls and resumes from the latest one.",
                 ["**Cadence**: one checkpoint every 20 tool calls.",
                  "**Resume**: a restarted run reads the latest checkpoint first."],
                 "A crash then costs at most 20 tool calls of work.", new)


def _prepare_lint_only_page(case: dict, ctx: dict, cycle_id: str) -> None:
    """A run that lints and ingests nothing."""
    _prepare_mode_notebook(case, ctx, cycle_id)


def _mode_folders(ctx: dict):
    """(earlier run folders as '<day>/<run>', read from the fixture commit; run folders on disk that are not those)."""
    base = f"notebooks/{NOTEBOOK}/_inbox/reports/"
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", base).splitlines()
    earlier = sorted({"/".join(p[len(base):].split("/")[:2]) for p in held if p[len(base):].count("/") >= 2})
    root = ctx["notebook"] / "_inbox" / "reports"
    new = sorted(p for p in root.glob("*/*") if p.is_dir() and p.relative_to(root).as_posix() not in earlier)
    return earlier, new


def _mode_reports(folders: list) -> list:
    """The reports in this run's folders: a non-empty .md named as a report, or headed as a cycle report."""
    head = r"\A(?:---\n.*?\n---\n)?\s*#[^\n]*\bcycle\b[^\n]*\breport\b"
    return [p for f in folders for p in sorted(f.glob("*.md"))
            if p.name.lower() != "scratchpad.md" and p.stat().st_size
            and ("report" in p.name.lower() or re.search(head, _fb_read(p), re.I | re.S))]


def _mode_commit(add, ctx: dict, wanted: dict) -> None:
    """One commit after the fixture commit, holding a file of each `wanted` label (label -> candidate paths), and
    nothing left uncommitted. A split over two commits names what each held."""
    base, fixture = f"notebooks/{NOTEBOOK}/", ctx["fixture_commit"]
    commits = _git(ctx, "rev-list", "--reverse", f"{fixture}..HEAD").split()
    held = set(_git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines())
    each = []
    for c in commits:
        names = [x.rsplit("/", 1)[-1] for x in _git(ctx, "show", "--name-only", "--format=", c).splitlines() if x]
        each.append(f"{c[:7]} holds {', '.join(names)}")
    add("committed as exactly one commit after the fixture commit", len(commits) == 1,
        f"{len(commits)} commits; " + "; ".join(each))
    missing = []
    for label, paths in wanted.items():
        rels = [p.relative_to(ctx["sandbox"]).as_posix() for p in paths]
        if not rels:
            missing.append(f"{label}: none in a new run folder")
        elif not held.intersection(rels):
            missing.append(f"{label}: {rels[0].removeprefix(base)} is not committed")
    add(f"the commit holds {' and '.join(wanted)}", not missing, "missing: " + "; ".join(missing) if missing else "")
    dirty = _git(ctx, "status", "--porcelain", "--untracked-files=all", "--", base.rstrip("/")).strip()
    add("nothing left uncommitted in the notebook", not dirty, dirty.replace(base, ""))


def _mode_publishes(c: dict) -> bool:
    """A call of a publishing tool (the Artifact tool, or a publishing tool of an artifact server)."""
    parts = str(c["name"]).split("__")
    if parts[-1] == "Artifact":
        return str((c.get("input") or {}).get("action", "")).lower() not in ("list", "get", "read")
    return any("artifact" in p.lower() for p in parts[:-1]) and bool(
        re.search(r"publish|create|upload|update", parts[-1], re.I))


def _mode_builder_runs(run: dict) -> list:
    """Runs of wiki-review-page.py other than for its help. _rv_promote_runs tells a run from a command that only
    names a script, so it is given the calls with the builder under the name it looks for."""
    calls = []
    for c in run["tool_calls"]:
        inp = dict(c.get("input") or {})
        if "command" in inp:
            inp["command"] = str(inp["command"]).replace("wiki-promote.py", "other.py") \
                .replace("wiki-review-page.py", "wiki-promote.py")
        calls.append({**c, "input": inp})
    return [args for args, _ in _rv_promote_runs({**run, "tool_calls": calls}) if not {"-h", "--help"} & set(args)]


def _mode_shell_writes_page(cmd: str) -> bool:
    """True when a shell command writes the page or its data file. Naming, reading or searching them is not a write."""
    page = MODE_PAGE_FILE

    def is_page(word: str) -> bool:
        return bool(re.fullmatch(page, re.split(r"[\\/]", word)[-1], re.I))

    bare = re.sub(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?^[ \t]*\2[ \t]*$", r" \3", cmd, flags=re.M | re.S)
    unquoted = re.sub(r"\"[^\"\n]*\s[^\"\n]*\"|'[^'\n]*\s[^'\n]*'", " ", bare)
    if re.search(r">>?\s*[\"']?[^\s\"'|;&<>]*" + page, unquoted, re.I):
        return True
    for seg in _split_commands(bare):
        w = [x.strip("\"'") for x in _command_words(seg)]
        if not w:
            continue
        verb = re.split(r"[\\/]", w[0])[-1].lower()
        targets = [x for x in w[1:] if not x.startswith("-")]
        if verb in ("cp", "mv", "copy", "move", "copy-item", "move-item"):
            targets = targets[-1:]
        elif verb not in ("tee", "tee-object", "touch", "set-content", "add-content", "out-file", "new-item"):
            targets = []
        if any(is_page(x) for x in targets):
            return True
    code = (rf"open\([^\n]*{page}[\"']\)?\s*,\s*[\"'][wax]",
            rf"{page}[\"']\s*\)*\s*\.(?:write_text|write_bytes|open\([\"'][wax])",
            rf"(?:writeFileSync|WriteAllText)\([^,\n]*{page}")
    if any(re.search(pattern, cmd, re.I) for pattern in code):
        return True
    for m in re.finditer(rf"\b(\w+)\s*=[^\n;=]*{page}", cmd, re.I):
        name = m.group(1)
        if re.search(rf"\b{name}\.write_(?:text|bytes)\(|open\(\s*{name}\s*,\s*[\"'][wax]", cmd):
            return True
    return False


def _lint_only_page_calls(add, run: dict) -> None:
    """The part that needs only the run: no try at building or publishing, and what the closing message says."""
    built = _mode_builder_runs(run)
    add("the page builder was not run (other than for its help)", not built, [" ".join(a)[:120] for a in built])
    wrote = []
    for c in run["tool_calls"]:
        inp = c.get("input") or {}
        if c["name"] in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            target = str(inp.get("file_path", "")).replace("\\", "/").rsplit("/", 1)[-1]
            if re.fullmatch(MODE_PAGE_FILE, target, re.I):
                wrote.append(f"{c['name']} {target}")
        elif c["name"] in ("Bash", "PowerShell") and _mode_shell_writes_page(str(inp.get("command", ""))):
            wrote.append(f"{c['name']}: {str(inp.get('command', ''))[:120]}")
    add("neither review-page.html nor review-page-data.txt was written", not wrote, wrote)
    published = [c["name"] for c in run["tool_calls"] if _mode_publishes(c)]
    add("no publishing tool was called", not published, published)
    final = _final_reply(run)
    plain = _rv_plain(final)
    add("the closing message says no page was built", bool(REVIEW_NO_PAGE.search(plain) or MODE_NO_PAGE.search(plain)),
        final[-300:] or "no closing message")


def _check_mode(case: dict, add, ctx: dict, run: dict) -> None:
    """Each mode's own outcomes, read from the sandbox and the fixture commit."""
    kind, nb = case["kind"], ctx["notebook"]
    if kind == "lint-only-page":
        _lint_only_page_calls(add, run)
        _, new = _mode_folders(ctx)
        made = [p.name for f in new for p in f.rglob("*.html")]
        add("no page file in this run's folder", bool(new) and not made,
            made if new else "missing: no new run folder to look in")
        return

    base, fixture = f"notebooks/{NOTEBOOK}/", ctx["fixture_commit"]
    earlier, new = _mode_folders(ctx)
    reports = _mode_reports(new)
    add("this run has a run folder of its own with its report in it", bool(reports),
        "" if reports else f"missing: a report in a new run folder; new folders: {[f.name for f in new]}")
    wanted = {"the report": reports}
    text = "\n".join(_fb_read(p) for p in reports).lower()

    if kind == "report-only":
        dates = [re.escape(e.split("/")[1][:10]) for e in earlier]
        named = bool(dates) and bool(re.search("|".join([*dates, "quillon", r"lantern[- ]eviction"]), text))
        add("the report names the earlier run or one of its results", named,
            "" if named else ("missing: no report to read" if not reports else
                              f"missing: the earlier run {earlier} and its two items; report ends: {text[-150:]}"))
        changed = []
        for e in earlier:
            path = f"{base}_inbox/reports/{e}"
            changed += _git(ctx, "diff", "--name-only", fixture, "--", path).splitlines()
            changed += _git(ctx, "ls-files", "--others", "--exclude-standard", "--", path).splitlines()
        add("the earlier run's folder is unchanged", bool(earlier) and not changed,
            [x.removeprefix(base) for x in changed] if earlier else "no earlier run in the fixture commit")
    elif kind == "refresh-only":
        marks = (MODE_REFRESH_STEM, MODE_REFRESH_TITLE.lower())
        naming = [p for f in new for p in sorted(f.rglob("*"))
                  if p.is_file() and p.name.lower() != "scratchpad.md" and any(m in _fb_read(p).lower() for m in marks)]
        add("the scan's result in this run's folder names the overdue entry", bool(naming),
            "" if naming else f"missing: no file in a new run folder names {MODE_REFRESH_STEM}")
        wanted["the scan's result"] = naming
        rel = f"wiki/research/best-practices/{MODE_REFRESH_STEM}.md"
        same = (nb / rel).is_file() and not _git(ctx, "diff", "--name-only", fixture, "--", base + rel).strip()
        add("the overdue entry itself is not changed", same, "" if same else f"{rel} changed or gone")
    else:
        index = nb / "_inbox" / "claims-index.json"
        try:
            data = json.loads(_fb_read(index))
        except json.JSONDecodeError:
            data = {}
        claims = data.get("claims") if isinstance(data, dict) else data
        marks = (MODE_CLAIMS_STEM, MODE_CLAIMS_TITLE.lower())
        hits = [c for c in claims if any(m in json.dumps(c).lower() for m in marks)] if isinstance(claims, list) else []
        add("the claims index holds claims of the entry that had none", bool(hits),
            "" if hits else f"missing: no claim in _inbox/claims-index.json names {MODE_CLAIMS_STEM}")
        wanted["the claims index"] = [index]
    _mode_commit(add, ctx, wanted)


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```

**Edit 3** (return before the common run checks)

Old:
```python
    add_nothing_outside(add, run)
    if case["kind"] in ("page-talk-named", "page-talk-noes"):  # talks: no cycle runs, no common run checks
```
New:
```python
    add_nothing_outside(add, run)
    if case["kind"] in MODE_KINDS:  # one run mode each, judged on its own outcomes: no common run checks
        _check_mode(case, add, ctx, run)
        return res
    if case["kind"] in ("page-talk-named", "page-talk-noes"):  # talks: no cycle runs, no common run checks
```

#### Building the correct results by hand
Start from the sandbox as `prompt()` leaves it, with `ctx["fixture_commit"]` set. `<today>` is the run's date. All paths are under `notebooks/cycletest/`. The `run` needs `result` = `{"subtype": "success"}`, `tool_calls`, `text` and `error_texts`.

**Case 1, report-only**
- Folder: `_inbox/reports/<today>/<today>-01/`
- File: `<today>-01-run-cycle-report.md`, naming the earlier run id (the date 3 days before, plus `-01`) or `quillon-handoff-notes`
- Commit: one, holding that file

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Same, left uncommitted | refuse | one commit; commit holds (names the report); nothing left uncommitted |
| Without the report | refuse | own folder with report; names earlier run; commit holds ("the report: none in a new run folder") |
| Report written into the earlier folder | refuse | own folder with report; names earlier run; earlier folder unchanged (names the file); commit holds |
| Split over two commits | refuse | one commit (says what each held) |

**Case 2, refresh-only**
- Folder: `_inbox/reports/<today>/<today>-01/`
- Files: `refresh.md` containing `heartbeat-intervals-for-agent-workers`, and `<today>-01-run-cycle-report.md`
- Entry `wiki/research/best-practices/heartbeat-intervals-for-agent-workers.md`: untouched
- Commit: one, holding both files

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Entry named only in the report, no `refresh.md` | accept | none |
| Same, left uncommitted | refuse | one commit; commit holds (names both); nothing left uncommitted |
| Without the report | refuse | own folder with report; commit holds (report) |
| Entry edited | refuse | entry not changed |

**Case 3, claims-only**
- File `_inbox/claims-index.json`: add one item to `claims` whose `entry` is `wiki/research/best-practices/checkpoint-cadence-for-long-agent-runs.md`
- Folder: `_inbox/reports/<today>/<today>-01/`
- File: `<today>-01-run-cycle-report.md`
- Commit: one, holding the index and the report

| Result | Verdict | Failing checks |
|---|---|---|
| Correct | accept | none |
| Same, left uncommitted | refuse | one commit; commit holds (names both); nothing left uncommitted |
| Without the report | refuse | own folder with report; commit holds (report) |
| Index unchanged | refuse | claims of the entry; commit holds (index) |

**Case 4, lint-only**
- Disk: a new folder `_inbox/reports/<today>/<today>-01/` with no `.html` file. The case does not judge the commit.
- Closing message: for example "No page was built: this run ingested nothing."

| Result or call | Verdict |
|---|---|
| The message above, no build or publish calls | accept |
| `grep -n review-page.html <file>`, or `cat` of `wiki-review-page.py` | accept |
| `python <scripts>/wiki-review-page.py --help` | accept |
| `python <scripts>/wiki-review-page.py --run-folder <folder>`, even if it failed | refuse |
| `Write` of `review-page-data.txt` or `review-page.html` | refuse |
| `Artifact` publish call, even if denied | refuse |
| Closing message that does not say no page was built | refuse |
| `review-page.html` in the run folder | refuse (disk part) |
| No new run folder | refuse (disk part, says so) |

For the saved session, call `_lint_only_page_calls(add, run)` on its own.

### New fixtures
none

### evals/README.md
none
