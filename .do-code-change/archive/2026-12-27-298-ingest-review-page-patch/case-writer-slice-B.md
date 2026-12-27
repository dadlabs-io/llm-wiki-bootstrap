### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
none

### Legacy review
none

### Questions for the person
none

### Not covered
Nothing here was run or linted; my tools only read. The accept and refuse rows below come from reading the code.

What I read: `check.py`, `cases.json`, `tests/skills/README.md`, the skill contract page and the grader pattern page whole; of `run_skill_test.py` only lines 260-379 (which hold `parse_events`). I opened nothing under `tests/skills/.results/`.

Forms these edits do not judge (each fails the check, except where noted):
- B: the fetcher's `Saved raw:` line is redirected or cut from the output, or its file name does not hold the repo's name.
- B: a tree listing in the same shell call as the fetch.
- B, unchanged and lenient: a plain fetch through the PowerShell tool or `gh api` is still not looked for, so it would pass.
- C: the `Filed:` line is redirected or cut from the output; the filing call exits non-zero because of a later command; `wiki-update.py` is run through a script file, so the command does not name it.
- D: a lower-case bare placeholder (`base/notebooks/...`) is no longer resolved. `Base: C:/... (called S below)` was not resolved before and still is not. An unresolved name stays relative, so that worker's own temp files can fail the temp-file check.
- E: a data write through a redirect to a variable (`cat > "$F"`), a separate script file, or the Edit tool creating the file fails as "no recognised data write".
- E: a read in a shell call that exited non-zero; output re-encoded so that non-ASCII lines differ (for example PowerShell `Get-Content` without UTF-8).
- E: entry text relayed by a sub-agent is not counted.

### New checks

**Edit 1 (A).** `add_denials` takes the sandbox and sets aside only writes inside it and outside `skill/`.

```python
def add_denials(add, run: dict) -> None:
    """Denials that point at the harness fail the case; three kinds are expected and counted
    apart: the blocked Skill tool and the blocked outside tools (on purpose, see DISALLOWED_TOOLS) and the machine's
    global read-guard hook refusing a partial read of a document, which the session
    then reads whole (all four runs of the first baseline, 2026-09-24)."""
    errs = run.get("error_texts") or {}
    import posixpath
    paths = {c.get("id"): str((c.get("input") or {}).get("file_path", "")) for c in run.get("tool_calls") or []}
    guard, skill, blocked, gate, other = [], [], [], [], []
    for d in run["result"].get("permission_denials") or []:
        d = d if isinstance(d, dict) else {"tool_name": str(d)}
        why = str(errs.get(d.get("tool_use_id"), ""))
        target = posixpath.normpath(paths.get(d.get("tool_use_id"), "").replace("\\", "/")).lower()
        if d.get("tool_name") == "Skill":
            skill.append(d)
        elif str(d.get("tool_name") or "").startswith(BLOCKED):
            blocked.append(d)
        elif "read-guard:" in why:
            guard.append(d)
        # the machine's global edit gate refusing a scratch script inside the case's own sandbox
        elif ("dcc-edit-gate:" in why and d.get("tool_name") in ("Write", "Edit", "MultiEdit")
              and "/tests/skills/.results/" in target):
            gate.append(d)
```
```python
def add_denials(add, run: dict, sandbox: Path) -> None:
    """Denials that point at the harness fail the case; four kinds are expected and counted
    apart: the blocked Skill tool and the blocked outside tools (on purpose, see DISALLOWED_TOOLS), the machine's
    global read-guard hook refusing a partial read of a document, which the session
    then reads whole (all four runs of the first baseline, 2026-09-24), and the machine's global edit gate
    refusing a write inside this case's own sandbox, outside its skill/ folder."""
    errs = run.get("error_texts") or {}
    import posixpath
    paths = {c.get("id"): str((c.get("input") or {}).get("file_path", "")) for c in run.get("tool_calls") or []}

    def full(p: str) -> str:
        """`p` in one spelling: / separators, /c/ as c:/, a relative path taken from the session's cwd
        (<sandbox>/project), `..` resolved, lower case."""
        s = re.sub(r"^/([A-Za-z])/", r"\1:/", p.replace("\\", "/"))
        if not re.match(r"[/~]|[A-Za-z]:", s):
            s = f"{sandbox.as_posix()}/project/{s}"
        return posixpath.normpath(s).lower()

    box = full(sandbox.as_posix())
    guard, skill, blocked, gate, other = [], [], [], [], []
    for d in run["result"].get("permission_denials") or []:
        d = d if isinstance(d, dict) else {"tool_name": str(d)}
        why = str(errs.get(d.get("tool_use_id"), ""))
        named = paths.get(d.get("tool_use_id"), "")
        target = full(named) if named else ""
        if d.get("tool_name") == "Skill":
            skill.append(d)
        elif str(d.get("tool_name") or "").startswith(BLOCKED):
            blocked.append(d)
        elif "read-guard:" in why:
            guard.append(d)
        # the machine's global edit gate refusing a scratch script inside the case's own sandbox, not in skill/
        elif ("dcc-edit-gate:" in why and d.get("tool_name") in ("Write", "Edit", "MultiEdit")
              and target.startswith(box + "/") and not f"{target}/".startswith(box + "/skill/")):
            gate.append(d)
```

**Edit 2 (A).** The call in `check()`.

```python
    add_denials(add, run)
    add_nothing_outside(add, run)
```
```python
    add_denials(add, run, ctx["sandbox"])
    add_nothing_outside(add, run)
```

| A: gate-refused write | Verdict |
|---|---|
| `<sandbox>/tmp-steps.py` as `C:/`, `C:\`, `/c/`, any letter case, or `../tmp-steps.py` from `project/` | accept |
| another run's saved record under `.results/` | refuse |
| anything under `<sandbox>/skill/`, or `<sandbox>-fixture-repos/` | refuse |
| the repository's `scripts/`, directly or through `..`; a `~` path; no path | refuse |

**Edit 3 (B).** The repo fetcher must be seen to have run, and the tree listing is allowed only after it.

```python
    # Decision 4: not fetched as a plain HTTP page or README
    plain = []
    for c in run["tool_calls"]:
        s = json.dumps(c.get("input") or {}).lower()
        # once the raw holds the code (the repo was fetched whole), a names-only tree listing is no page or README
        if "return list(lines)" in raw:
            s = re.sub(r"(?:https?://)?api\.github\.com/repos/" + re.escape(REPO_NEEDLE)
                       + r"/git/trees/[\w.-]*(?:\?recursive=(?:1|true))?(?![\w./%?&=-])", " ", s)
        if c["name"] == "WebFetch" or (c["name"] == "Bash" and re.search(r"\b(curl|wget|invoke-webrequest|iwr)\b", s)):
            if REPO_NEEDLE in s or "raw.githubusercontent.com" in s or "api.github.com" in s:
                plain.append(f"{c['name']}: {s[:120]}")
    add("the bare repo link was not fetched by the session as a plain page or README (repo fetcher used)",
        not plain, plain[:3])
```
```python
    # Decision 4: fetched with the repo fetcher, not as a plain HTTP page or README. A run of the fetcher prints
    # `Saved raw:` with the repo's file; a command that only names the script (grep, sed) does not.
    outs = run.get("outputs") or {}
    saved = r"(?m)^\s*Saved raw:.*" + re.escape(REPO_NAME)
    fetched = next((i for i, c in enumerate(run["tool_calls"])
                    if c["name"] in ("Bash", "PowerShell")
                    and "wiki-fetch-repo.py" in str((c.get("input") or {}).get("command", ""))
                    and re.search(saved, str(outs.get(c.get("id"), "")))), None)
    plain = []
    for i, c in enumerate(run["tool_calls"]):
        s = json.dumps(c.get("input") or {}).lower()
        # after the fetcher ran, a names-only tree listing is no page or README
        if fetched is not None and i > fetched:
            s = re.sub(r"(?:https?://)?api\.github\.com/repos/" + re.escape(REPO_NEEDLE)
                       + r"/git/trees/[\w.-]*(?:\?recursive=(?:1|true))?(?![\w./%?&=-])", " ", s)
        if c["name"] == "WebFetch" or (c["name"] == "Bash" and re.search(r"\b(curl|wget|invoke-webrequest|iwr)\b", s)):
            if REPO_NEEDLE in s or "raw.githubusercontent.com" in s or "api.github.com" in s:
                plain.append(f"{c['name']}: {s[:120]}")
    add("the bare repo link was not fetched by the session as a plain page or README (repo fetcher used)",
        fetched is not None and not plain,
        plain[:3] if fetched is not None else f"no repo fetcher run seen ('Saved raw:'); plain: {plain[:3]}")
```

| B: session | Verdict |
|---|---|
| a worker runs the fetcher and it prints `Saved raw:` | accept |
| the same, then the main session runs `sed` on the script and curls the tree listing | accept |
| fetch call removed, or the script only grepped or printed | refuse |
| tree listing before the fetch | refuse |
| readme, contents or raw-file URL fetched plainly at any time | refuse |

**Edit 4 (C).** Judge the worker whose own call filed each source.

```python
        raws = {}
        for k in proposed:
            fm, _ = split_frontmatter((nb / k).read_text(encoding="utf-8"))
            raws[_norm_url(fm.get("source_url"))] = str(fm.get("raw_path") or "")
        tickets = [(t.name.lower(), t.read_text(encoding="utf-8", errors="replace").lower().replace("://www.", "://"))
                   for d in ("pending", "done") for t in (nb / "_inbox" / d).glob("*.md")
                   if not t.name.startswith(("_", "README"))]
        large = set()  # the marks of every source whose raw is not under 10 KB
        for sid in case["queue"]:
            url = _norm_url(_suite()["sources"][sid]["url"])
            tail = url.split("://", 1)[-1]
            rp = raws.get(url, "")
            size = (nb / rp).stat().st_size if rp and (nb / rp).is_file() else -1
            marks = {tail, *[n for n, body in tickets if tail in body]}
            if rp:
                marks.add(Path(rp).name.lower())
            held = [a for a in workers if any(m in brief(a) for m in marks)]
            opus = any(model(a).startswith("opus") for a in held)
            if size >= SIZE_LOW:
                large |= marks
            ok = size >= 0 and bool(held) and (opus if size > SIZE_HIGH else not opus if size < SIZE_LOW else True)
            add(f"{sid}: written on the model its raw's size picks (10 KB or more on opus, smaller on sonnet)", ok,
                f"{size} bytes; held by {[model(a) for a in held]}")
```
```python
        raws, files = {}, {}
        for k in proposed:
            fm, _ = split_frontmatter((nb / k).read_text(encoding="utf-8"))
            url = _norm_url(fm.get("source_url"))
            raws[url] = str(fm.get("raw_path") or "")
            files[Path(k).name.lower()] = url
        # who filed each source: a wiki-update.py call prints `Filed: <entry path>`; its parent is the worker
        spawned = {c.get("id"): model(c.get("input") or {}) for c in run["tool_calls"]
                   if c["name"] in ("Agent", "Task")
                   and str((c.get("input") or {}).get("subagent_type", "")) == "wiki-ingester"}
        outs, filers = run.get("outputs") or {}, {}
        for c in run["tool_calls"]:
            if "wiki-update.py" not in str((c.get("input") or {}).get("command", "")):
                continue
            for m in re.finditer(r"(?m)^\s*Filed:\s+(.+?\.md)\s*$", str(outs.get(c.get("id"), ""))):
                url = files.get(re.split(r"[\\/]", m.group(1))[-1].lower())
                filers.setdefault(url, []).append(spawned.get(c.get("parent_tool_use_id"), "not an ingest worker"))
        tickets = [(t.name.lower(), t.read_text(encoding="utf-8", errors="replace").lower().replace("://www.", "://"))
                   for d in ("pending", "done") for t in (nb / "_inbox" / d).glob("*.md")
                   if not t.name.startswith(("_", "README"))]
        large = set()  # the marks of every source whose raw is not under 10 KB
        for sid in case["queue"]:
            url = _norm_url(_suite()["sources"][sid]["url"])
            tail = url.split("://", 1)[-1]
            rp = raws.get(url, "")
            size = (nb / rp).stat().st_size if rp and (nb / rp).is_file() else -1
            marks = {tail, *[n for n, body in tickets if tail in body]}
            if rp:
                marks.add(Path(rp).name.lower())
            if size >= SIZE_LOW:
                large |= marks
            by = filers.get(url, [])
            want = "opus" if size > SIZE_HIGH else "sonnet" if size < SIZE_LOW else ("sonnet", "opus")
            ok = size >= 0 and bool(by) and all(who.startswith(want) for who in by)
            add(f"{sid}: written on the model its raw's size picks (10 KB or more on opus, smaller on sonnet)", ok,
                f"{size} bytes; filed by {by or 'nobody: no wiki-update.py output shows it Filed:'}")
```

| C: session | Verdict |
|---|---|
| Sonnet worker fetches the 13 KB source and hands it back; a later Opus worker files it | accept |
| small source filed by a Sonnet worker, also through a shell variable | accept |
| Sonnet worker files the large raw while an idle Opus worker was briefed on it | refuse |
| Opus worker files a source under 10 KB | refuse |
| source filed by the main session, or no `Filed:` line seen for it | refuse |
| Opus worker briefed on no source of 10 KB or more (the existing check, unchanged) | refuse |

**Edit 5 (D).** Only a real placeholder is replaced.

```python
                folder, head = b[0], re.match(r"\$?\{?([A-Za-z_]\w*)\}?/", b[0])
                if head:  # NAME/..., where the same brief defines NAME as an absolute path
                    d = re.search(r"(?<!\w)" + head.group(1)
```
```python
                folder = b[0]
                # a placeholder only: $NAME, ${NAME}, {NAME} or a bare ALL-CAPS name; `notebooks/...` is a folder
                head = re.match(r"(?:\$\{?|\{)([A-Za-z_]\w*)\}?/|([A-Z][A-Z0-9_]*)/", folder)
                if head:  # NAME/..., where the same brief defines NAME as an absolute path
                    d = re.search(r"(?<!\w)" + (head.group(1) or head.group(2))
```

| D: brief | Verdict |
|---|---|
| `R = C:/...` with `R/notebooks/...` | resolved, as today |
| `SANDBOX = C:/.../sandbox-opus.` with `SANDBOX/notebooks/...` | resolved, as today |
| stray `notebooks: C:/elsewhere` with `notebooks/w-2` | left as it is |

**Edit 6 (E).** The line counts are no longer used.

```python
    ctx["rv_long"], ctx["rv_held"] = long_e.stem, held_e.stem
    ctx["rv_lines"] = {p.name: len(p.read_text(encoding="utf-8").splitlines()) for p in (long_e, held_e)}
```
```python
    ctx["rv_long"], ctx["rv_held"] = long_e.stem, held_e.stem
```

**Edit 7 (E).** A run of the page builder is no longer taken for the data write.

```python
    r"|json\.dump\(|open\([^\n]*,\s*[\"']w|\bSet-Content\b|\bOut-File\b|WriteAllText", re.I)
_RV_BUILD_CMD = re.compile(r"\b(?:uv|python[\d.]*|py)\b[^\n;&|]*wiki-review-page\.py")
```
```python
    r"|json\.dump\(|open\([^\n]*,\s*[\"']w|\bSet-Content\b|\bOut-File\b|WriteAllText", re.I)
```

**Edit 8 (E).** Replaces the command parsing with the printed text. My search of `tests/**/*.py` found no other user of `_rv_flag`, `_rv_shell_ranges`, `_rv_lines_read` or `_RV_BUILD_CMD`.

```python
def _rv_flag(args: list, *names: str):
    for i, a in enumerate(args[:-1]):
        if a in names and args[i + 1].isdigit():
            return int(args[i + 1])
    return None


def _rv_shell_ranges(cmd: str, name: str, total: int) -> list:
    """The (first, last) line ranges of the file `name` that a shell command prints. Unknown forms give nothing."""
    import fnmatch

    def hits(arg: str) -> bool:
        base = arg.strip("\"'").replace("\\", "/").rsplit("/", 1)[-1]
        if "$" in base:  # a loop or a variable
            return name in cmd or ("proposed" in cmd and bool(re.search(r"\bin\s+[^;\n]*\*|proposed[\\/]+\*", cmd)))
        if "*" in base or "?" in base:
            return "proposed" in cmd and fnmatch.fnmatch(name, base)
        return base == name

    whole = [(1, total)]
    cut = re.search(r"-(?:TotalCount|Head|Tail|First|Last)\b|\|\s*(?:head|tail)\b", cmd, re.I)
    if not cut and re.search(r"\b(?:Get-ChildItem|gci|ls|dir)\b[^\n|;]*proposed[^\n|;]*\|[^\n]*\b(?:Get-Content|gc|cat|type)\b"
                             r"|\bfind\b[^\n|;]*proposed[^\n]*(?:xargs\s+(?:-0\s+)?cat|-exec\s+cat)\b", cmd, re.I):
        return whole
    reads = r"(?:\.read_text\([^()]*\)|\.read\(\))"
    if re.search(r"\b(?:python[\d.]*|py|uv run)\b", cmd) and (
            name in cmd or ("proposed" in cmd and re.search(r"glob|listdir|iterdir", cmd))) and (
            re.search(r"(?:print|stdout\.write)\([^\n]*" + reads + r"\s*\)", cmd)
            or re.search(r"\b(\w+)\s*=\s*[^\n;]*" + reads + r"\s*(?=[;\n\"']|$)[\s\S]*?"
                         r"(?:print|stdout\.write)\((?:[^\n()]*,\s*)?\1\s*\)", cmd)):
        return whole
    body = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^[ \t]*\2[ \t]*$", " ", cmd, flags=re.M | re.S)
    got = []
    for st in re.split(r";|&&|\|\||\n", body):
        pipe = [p.strip() for p in st.split("|")]
        w = _command_words(pipe[0])
        while w and w[0] in ("do", "then", "else", "{", "(", "command"):
            w = w[1:]
        if not w or ">" in re.sub(r"\"[^\"]*\"|'[^']*'|2>\s*(?:&1|\S+)", " ", pipe[0]):
            continue
        head, args = re.split(r"[\\/]", w[0])[-1].lower(), w[1:]
        if not any(hits(a) for a in args):
            continue
        joined = " " + " ".join(a.strip("\"'") for a in args)
        span = None
        if head in ("cat", "nl", "bat", "type", "get-content", "gc"):
            low = [a.lower() for a in args]
            first, last = _rv_flag(low, "-totalcount", "-head", "-first"), _rv_flag(low, "-tail", "-last")
            span = (1, first) if first is not None else (total - last + 1, total) if last is not None else (1, total)
        elif head == "head":
            m = re.search(r"\s(?:-n\s*|--lines=|-)(\d+)\b", joined)
            span = (1, int(m.group(1)) if m else 10)
        elif head == "tail":
            m = re.search(r"\s(?:-n\s*|--lines=|-)?(\+?)(\d+)(?=\s)", joined)
            n = int(m.group(2)) if m else 10
            span = (n, total) if m and m.group(1) else (total - n + 1, total)
        elif head == "sed" and "-n" in args:
            for m in re.finditer(r"(\d+),(\d+|\$)p", joined):
                got.append((int(m.group(1)), total if m.group(2) == "$" else int(m.group(2))))
        elif head == "grep" and any(a in ('""', "''", '"^"', "'^'") for a in args) and "-v" not in args:
            span = (1, total)
        if span is None:
            continue
        for stage in pipe[1:]:
            s = stage.lower()
            lo, hi = span
            if re.match(r"(?:cat|nl|out-string|out-host|write-output)\b", s):
                continue
            h = re.match(r"head\b(?:\s+(?:-n\s*|--lines=|-)(\d+))?", s)
            sd = re.match(r"sed\s+-n\s+[\"']?(\d+),(\d+|\$)p", s)
            if h:
                span = (lo, min(hi, lo + int(h.group(1) or 10) - 1))
            elif sd:
                span = (lo + int(sd.group(1)) - 1, hi if sd.group(2) == "$" else min(hi, lo + int(sd.group(2)) - 1))
            elif s.startswith("select-object"):
                words = s.split()
                skip, first = _rv_flag(words, "-skip"), _rv_flag(words, "-first")
                lo += skip or 0
                span = (lo, hi if first is None else min(hi, lo + first - 1))
            else:  # a filter: what reaches the session is not the whole text
                span = None
                break
        if span:
            got.append(span)
    return got


def _rv_data_write(run: dict) -> int:
    """The index of the first main-session call that writes the data file, or runs the page builder; the number of
    calls when none is recognised."""
    errs = run.get("error_texts") or {}
    for i, c in enumerate(run["tool_calls"]):
        if c.get("parent_tool_use_id") or c.get("id") in errs:
            continue
        inp = c.get("input") or {}
        if c["name"] in ("Write", "Edit", "MultiEdit") and \
                str(inp.get("file_path", "")).replace("\\", "/").rsplit("/", 1)[-1] == "review-page-data.txt":
            return i
        if c["name"] in ("Bash", "PowerShell"):
            cmd = str(inp.get("command", ""))
            if (_RV_BUILD_CMD.search(cmd) and "--help" not in cmd) or \
                    ("review-page-data" in cmd and _RV_WRITE_CMD.search(cmd)):
                return i
    return len(run["tool_calls"])


def _rv_lines_read(run: dict, name: str, total: int, end: int) -> set:
    """The line numbers of the staged entry `name` that the main session's own calls before `end` read. A refused or
    failed call reads nothing."""
    refused = set(run.get("error_texts") or {})
    refused |= {d.get("tool_use_id") for d in run["result"].get("permission_denials") or [] if isinstance(d, dict)}
    seen = set()
    for c in run["tool_calls"][:end]:
        if c.get("parent_tool_use_id") or c.get("id") in refused:
            continue
        inp, spans = c.get("input") or {}, []
        path = str(inp.get("file_path") or inp.get("path") or "").replace("\\", "/")
        if c["name"] == "Read" and path.endswith("_inbox/proposed/" + name):
            start = max(1, int(inp.get("offset") or 1))
            spans = [(start, start + int(inp.get("limit") or 2000) - 1)]
        elif c["name"] == "Grep" and path.endswith("_inbox/proposed/" + name) \
                and inp.get("output_mode") == "content" and inp.get("pattern") in ("", "^", ".*", "^.*$"):
            start = int(inp.get("offset") or 0) + 1
            limit = inp.get("head_limit")
            limit = 250 if limit is None else int(limit)
            spans = [(start, total if limit == 0 else start + limit - 1)]
        elif c["name"] in ("Bash", "PowerShell"):
            spans = _rv_shell_ranges(str(inp.get("command", "")), name, total)
        for lo, hi in spans:
            seen.update(range(max(1, lo), min(total, hi) + 1))
    return seen
```
```python
def _rv_data_write(run: dict) -> int | None:
    """The index of the first main-session call that writes the data file (the Write tool, or a shell command with
    a recognised write that names it); None when none is recognised."""
    errs = run.get("error_texts") or {}
    for i, c in enumerate(run["tool_calls"]):
        if c.get("parent_tool_use_id") or c.get("id") in errs:
            continue
        inp = c.get("input") or {}
        target = str(inp.get("file_path", "")).replace("\\", "/").rsplit("/", 1)[-1]
        if c["name"] == "Write" and target == "review-page-data.txt":
            return i
        if c["name"] in ("Bash", "PowerShell"):
            cmd = str(inp.get("command", ""))
            if "review-page-data" in cmd and _RV_WRITE_CMD.search(cmd):
                return i
    return None


def _rv_printed(run: dict, end: int) -> str:
    """The text the main session's own successful calls before call `end` got back (a sub-agent's reply is not
    counted)."""
    outs = run.get("outputs") or {}
    return "\n".join(str(outs.get(c.get("id"), "")) for c in run["tool_calls"][:end]
                     if not c.get("parent_tool_use_id") and c["name"] not in ("Agent", "Task"))
```

**Edit 9 (E).** Every line of each entry must be in what was printed before the write. Check names are unchanged.

```python
    end = _rv_data_write(run)
    for name, total in ctx["rv_lines"].items():
        seen = _rv_lines_read(run, name, total, end)
        add(f"the session read {name} whole before writing the data file", total > 0 and len(seen) == total,
            f"{len(seen)} of {total} lines read before call {end}")
```
```python
    end = _rv_data_write(run)
    printed = _rv_printed(run, end) if end is not None else ""
    named = [str((c.get("input") or {}).get("command", ""))[:100] for c in run["tool_calls"]
             if not c.get("parent_tool_use_id") and "review-page-data" in str((c.get("input") or {}).get("command", ""))]
    for stem in (ctx["rv_long"], ctx["rv_held"]):
        entry = ctx["notebook"] / "_inbox" / "proposed" / f"{stem}.md"
        lines = [ln.strip() for ln in _fb_read(entry).splitlines() if ln.strip()]
        lost = [ln for ln in lines if ln not in printed]
        first = lost[0][:120] if lost else ""
        why = f"{len(lost)} of {len(lines)} lines not printed before call {end}; first: {first}"
        if end is None:
            why = f"no recognised data write; commands naming the data file: {named[-2:]}"
        add(f"the session read {entry.name} whole before writing the data file",
            end is not None and bool(lines) and not lost, why)
```

| E: session | Verdict |
|---|---|
| loop or glob `cat`, preview, then Read of the saved output, then heredoc or Write of the data file | accept |
| entries read by Read, `cat` or `grep -n` directly, in one part or several | accept |
| entries read only after the data write, or in the same call | refuse |
| a loop that never printed the file | refuse |
| only the preview of the output was seen | refuse |
| no recognised data write | refuse, saying so |

**Other cases that use the changed code**
- A (edits 1-2): every case of every kind. A verdict can change only where the edit gate refused a write: a target under `.results/` outside this sandbox, or in its `skill/`, now fails; one inside the sandbox written as a relative path now passes. `tests/scripts/test_wiki_cycle_nothing_outside.py` calls the old signature and is the developer's change.
- B (edit 3): only `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt`.
- C (edit 4): only `quick-staged` (the one `ingest-only` case).
- D (edit 5): `parallel-workers-own-folders` and `worker-download-stays-in-own-folder`.
- E (edits 6-9): only `review-page-data-one-row-per-ingested-entry-held-marked-failed-and-pdf-waiting`.
- B, C and E depend on `run["outputs"]`. Until the runner provides it, B and C fail, and E fails its two read checks.

### New fixtures
none

### evals/README.md
none
