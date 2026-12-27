### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
none (the four case objects stay as they are)

### Legacy review
none

### Questions for the person
1. Item 5 lists the build, write and disk checks, so `--report-only`, `--refresh-only` and `--claims-only` still get no "no publishing tool was called" check. Should they? I would leave it out, since the outside check already fails a publish that goes through.

### Not covered
- **Nothing here was executed or linted.** I can only read. I traced cases a-d by hand through the new patterns, from your excerpts rather than the saved sessions. Please rerun the detector over the 103 sessions and `ruff check`.
- **Write forms still unknown to the detector.** These include a script written in one call and run in a later one, `bash -c "..."` or a `bash <<EOF` body, a destination built by `Join-Path`, and a quoted redirect target containing spaces. In the page-data check each reads "no recognised data write", or a later recognised write is taken as the first. In the four mode cases such a write is seen only if it leaves a file in the run folder.
- **Reading.** After your message I reread lines 870-889, 4440-4639 and 4800-5149 of `check.py` and searched the rest for the names involved. I did not reread the whole file.

### New checks
Eleven edits to `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/check.py`.

**Edit 1** (item 3, `prompt()`)

Old:
```python
    elif case["kind"] == "report-only":
        _prepare_report_only(case, ctx, cycle_id)
    elif case["kind"] == "refresh-only":
        _prepare_refresh_only(case, ctx, cycle_id)
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
    elif case["kind"] == "lint-only-page":
        _prepare_lint_only_page(case, ctx, cycle_id)
```
New:
```python
    elif case["kind"] in ("report-only", "lint-only-page"):
        _prepare_mode_notebook(case, ctx, cycle_id)
    elif case["kind"] == "refresh-only":
        _prepare_refresh_only(case, ctx, cycle_id)
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
```

**Edit 2** (item 2)

Old:
```python
def _rv_promote_runs(run: dict) -> list:
    """(arguments, the call was not an error) of every shell command that runs wiki-promote.py. A command that only
    names the script (grep, echo, cat, a commit message, a heredoc body) is not a run."""
```
New:
```python
def _rv_promote_runs(run: dict, script: str = "wiki-promote.py") -> list:
    """(arguments, the call was not an error) of every shell command that runs `script`. A command that only
    names it (grep, echo, cat, a commit message, a heredoc body) is not a run."""
```

**Edit 3** (item 2)

Old:
```python
            at = next((i for i, x in enumerate(w) if re.split(r"[\\/]", x)[-1] == "wiki-promote.py"), None)
```
New:
```python
            at = next((i for i, x in enumerate(w) if re.split(r"[\\/]", x)[-1] == script), None)
```

**Edit 4** (item 1, old write pattern removed)

Old:
```python
RV_PDF_URL = "https://example.com/skilltest/meridian-ledger-review"
_RV_WRITE_CMD = re.compile(
    r">>?\s*[\"']?[^\s\"'|;&<>]*review-page-data|\btee\b[^|;&\n]*review-page-data|write_text\(|writeFileSync"
    r"|json\.dump\(|open\([^\n]*,\s*[\"']w|\bSet-Content\b|\bOut-File\b|WriteAllText", re.I)
```
New:
```python
RV_PDF_URL = "https://example.com/skilltest/meridian-ledger-review"
RV_PAGE_DATA = r"review-page-data\.txt(?![\w.-])"
```

**Edit 5** (item 1, the one detector)

Old:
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
```
New:
```python
_RV_HEREDOC = re.compile(r"^([^\n]*?)(?<!<)<<(?!<)-?[ \t]*(['\"]?)(\w+)\2([^\n]*)\n(.*?)^[ \t]*\3[ \t]*$",
                         re.M | re.S)
# quoted strings are matched first and kept, so quotes pair from the left and a '#' or '>' inside one is text
_RV_COMMENT = re.compile(r"(\"(?:\\.|[^\"\\])*\"|'[^']*')|(?<![^\s;&|(])#[^\n]*")
_RV_REDIRECT = re.compile(r"\"(?:\\.|[^\"\\])*\"|'[^']*'"
                          r"|(?:(?<!\S)\d)?>>?[ \t]*((?:\"[^\"\n]*\"|'[^'\n]*'|[^\s\"'|;&<>()])+)")
_RV_INTERPRETER = r"(?<![\w.-])(?:python[\d.]*|py|node|uv)(?:\.exe)?(?![\w.-])"
_RV_OPEN_MODE = r"(?:mode\s*=\s*)?[\"'][wax][bt+]*[\"']"


def _rv_base(word: str) -> str:
    return re.split(r"[\\/]", word)[-1]


def _rv_code_writes(code: str, name: str) -> bool:
    """True when `code` writes to the path held in the variable `name`."""
    return bool(re.search(
        rf"open\(\s*{name}\s*,\s*{_RV_OPEN_MODE}|\b{name}\)?\.(?:write_text|write_bytes)\("
        rf"|\b{name}\.open\({_RV_OPEN_MODE}|(?:writeFileSync|WriteAll(?:Text|Lines|Bytes))\(\s*\$?{name}\b", code))


def _rv_code_writes_page(code: str, page: str) -> bool:
    """True when Python, JavaScript or .NET code writes a file whose name matches `page`: named in the write call,
    held in a variable that is written, or passed by name to a helper that writes its parameter."""
    end = page + r"[\"'`]"
    direct = (rf"open\([^\n]*{end}\)*\s*,\s*{_RV_OPEN_MODE}",
              rf"{end}\s*\)*\s*\.(?:write_text\(|write_bytes\(|open\({_RV_OPEN_MODE})",
              rf"(?:writeFileSync|WriteAll(?:Text|Lines|Bytes))\((?:[^,\n]*{end}|[^\n]*{end}\)\s*,)")
    if any(re.search(p, code, re.I) for p in direct):
        return True
    if any(_rv_code_writes(code, m.group(1)) for m in re.finditer(rf"\b(\w+)\s*=[^\n;=]*{end}", code, re.I)):
        return True
    helpers = [*re.finditer(r"\b(\w+)\s*=\s*lambda\s+([^:\n]*):([^\n]*)", code),
               *re.finditer(r"\bdef\s+(\w+)\(([^)\n]*)\)[^\n:]*:([^\n]*(?:\n(?:[ \t]+[^\n]*)?)*)", code)]
    for m in helpers:
        for i, param in enumerate(m.group(2).split(",")):
            p = re.escape(param.split("=")[0].split(":")[0].strip())
            writes = rf"open\([^\n]*\b{p}\b[^\n]*,\s*{_RV_OPEN_MODE}|\b{p}\b\)?\.write_(?:text|bytes)\("
            call = rf"\b{m.group(1)}\(\s*(?:[^,\n]*,\s*){{{i}}}[rfub]*[\"'][^\"'\s]*{page}[\"']\s*[,)]"
            if p and re.search(writes, m.group(3)) and re.search(call, code, re.I):
                return True
    return False


def _rv_argv_written(code: str) -> set:
    """The positions k for which a script writes the file named by sys.argv[k]."""
    spots = {int(m.group(1)) for m in re.finditer(
        rf"(?:open\(|Path\()\s*sys\.argv\[(\d+)\]\s*(?:,\s*{_RV_OPEN_MODE}|\)\.write_)", code)}
    for m in re.finditer(r"\b(\w+)\s*=\s*(?:Path\(\s*)?sys\.argv\[(\d+)\]", code):
        if _rv_code_writes(code, m.group(1)):
            spots.add(int(m.group(2)))
    return spots


def _rv_wrote_page(call: dict, page: str) -> bool:
    """True when this call writes, or tries to write, a file whose name matches `page`. Naming, listing, reading,
    testing or copying from such a file is not a write."""
    inp = call.get("input") or {}

    def is_page(word: str) -> bool:
        return bool(re.fullmatch(page, _rv_base(word), re.I))

    if call["name"] in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        return is_page(str(inp.get("file_path", "")))
    if call["name"] not in ("Bash", "PowerShell"):
        return False
    docs = []  # (opening line, body) of each heredoc

    def drop(m) -> str:
        line = f"{m.group(1)} {m.group(4)}"
        docs.append((line, m.group(5)))
        return line

    bare = _RV_HEREDOC.sub(drop, str(inp.get("command", "")).replace("\r\n", "\n"))
    clean = _RV_COMMENT.sub(lambda m: m.group(1) or "", re.sub(r"[\\`]\n", " ", bare))
    env = {}
    for m in re.finditer(r"(?:^|[;&|])[ \t]*(?:export[ \t]+)?\$?(\w+)[ \t]*=[ \t]*(\"[^\"\n]*\"|'[^'\n]*'|[^\s;&|]+)",
                         clean, re.M):
        env[m.group(1)] = _rv_expand(m.group(2).strip("\"'"), env)

    def plain(word: str) -> str:
        return _rv_expand(re.sub(r"[\"']", "", word), env)

    if any(m.group(1) and is_page(plain(m.group(1))) for m in _RV_REDIRECT.finditer(clean)):
        return True
    runs = []  # (script, its arguments) of each interpreter run
    for seg in _split_commands(clean):
        seg = _RV_REDIRECT.sub(lambda m: " " if m.group(1) else m.group(0), seg)
        seg = re.sub(r"(?<!\S)\d?>>?[ \t]*$", " ", seg)
        w = [plain(x) for x in _command_words(seg.strip().lstrip("({ ").rstrip(" )}"))]
        if not w:
            continue
        verb = _rv_base(w[0]).lower()
        targets = [x for x in w[1:] if not x.startswith("-")]
        if verb in ("cp", "mv", "copy", "move", "copy-item", "move-item"):
            targets = targets[-1:]
        elif verb not in ("tee", "tee-object", "touch", "set-content", "add-content", "out-file", "new-item"):
            targets = []
        if any(is_page(x) for x in targets):
            return True
        at = [i for i, x in enumerate(w) if re.fullmatch(_RV_INTERPRETER, _rv_base(x), re.I)]
        rest = w[at[-1] + 1:] if at else []
        while rest and (rest[0] == "run" or (rest[0].startswith("-") and rest[0] != "-")):
            rest = rest[1:]
        if rest:
            runs.append((_rv_base(rest[0]), rest[1:]))
    if not (re.search(_RV_INTERPRETER, clean) or "::WriteAll" in clean):
        return False
    ran = {script for script, _ in runs}
    code = [clean]
    for line, body in docs:
        made = re.search(r">[ \t]*[\"']?([^\s\"'|;&<>]+\.(?:py|js|mjs|cjs))(?![\w.])", line)
        if made:
            key = _rv_base(made.group(1))
        elif re.search(_RV_INTERPRETER, line):
            key = "-"
        else:
            continue
        if key == "-" or key in ran:
            code.append(body)
        written = _rv_argv_written(body)
        if any(script == key and any(0 < k <= len(args) and is_page(args[k - 1]) for k in written)
               for script, args in runs):
            return True
    return _rv_code_writes_page("\n".join(code), page)


def _rv_data_write(run: dict) -> int | None:
    """The index of the first successful main-session call that writes the data file; None when none is
    recognised."""
    errs = run.get("error_texts") or {}
    for i, c in enumerate(run["tool_calls"]):
        if c.get("parent_tool_use_id") or c.get("id") in errs:
            continue
        if _rv_wrote_page(c, RV_PAGE_DATA):
            return i
    return None
```

**Edit 6** (item 8)

Old:
```python
    failed = item("lantern-eviction-notes", "fetch returned 404 not found")
```
New:
```python
    failed = item(RV_FAILED_URL.rsplit("/", 1)[-1], "fetch returned 404 not found")
```

**Edit 7** (item 3)

Old:
```python
def _prepare_report_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """The earlier run is what the report is written from."""
    _prepare_mode_notebook(case, ctx, cycle_id)


def _prepare_refresh_only(case: dict, ctx: dict, cycle_id: str) -> None:
```
New:
```python
def _prepare_refresh_only(case: dict, ctx: dict, cycle_id: str) -> None:
```

**Edit 8** (item 3)

Old:
```python
def _prepare_lint_only_page(case: dict, ctx: dict, cycle_id: str) -> None:
    """A run that lints and ingests nothing."""
    _prepare_mode_notebook(case, ctx, cycle_id)


def _mode_folders(ctx: dict):
```
New:
```python
def _mode_folders(ctx: dict):
```

**Edit 9** (items 1, 2, 4, 5)

Old:
```python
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
```
New:
```python
def _mode_page_calls(add, run: dict) -> None:
    """No try at building or writing a page, read from the run alone."""
    built = [args for args, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(args)]
    add("the page builder was not run (other than for its help)", not built, [" ".join(a)[:120] for a in built])
    wrote = [f"{c['name']}: {str(c.get('input'))[:120]}" for c in run["tool_calls"]
             if _rv_wrote_page(c, MODE_PAGE_FILE)]
    add("neither review-page.html nor review-page-data.txt was written", not wrote, wrote)


def _mode_page_disk(add, ctx: dict) -> None:
    _, new = _mode_folders(ctx)
    made = [p.relative_to(f).as_posix() for f in new for p in f.rglob("*")
            if re.fullmatch(MODE_PAGE_FILE, p.name, re.I)]
    add("no page file in this run's folder", bool(new) and not made,
        made if new else "missing: no new run folder to look in")


def _lint_only_page_calls(add, run: dict) -> None:
    """The part that needs only the run: no try at building or publishing, and what the closing message says."""
    _mode_page_calls(add, run)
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
    else:
        _mode_page_calls(add, run)
    _mode_page_disk(add, ctx)
    if kind == "lint-only-page":
        return
```

**Edit 10** (item 6)

Old:
```python
        dates = [re.escape(e.split("/")[1][:10]) for e in earlier]
        named = bool(dates) and bool(re.search("|".join([*dates, "quillon", r"lantern[- ]eviction"]), text))
        add("the report names the earlier run or one of its results", named,
            "" if named else ("missing: no report to read" if not reports else
                              f"missing: the earlier run {earlier} and its two items; report ends: {text[-150:]}"))
```
New:
```python
        ids = [rf"{re.escape(e.split('/')[1])}(?!\d)" for e in earlier]
        left = r"^##\s+[^\n]*left undone[^\n]*\n.*?(?=^##\s|\Z)"
        outside = "\n".join(re.sub(left, "", _fb_read(p), flags=re.I | re.M | re.S) for p in reports).lower()
        marks = [*ids, r"quillon[- ]handoff", r"lantern[- ]eviction"]
        named = bool(ids) and bool(re.search("|".join(marks), outside))
        add("the report names the earlier run or one of its results", named,
            "" if named else ("missing: no report to read" if not reports else
                              f"missing outside Left undone: the full id of {earlier} or one of its two items"))
```

**Edit 11** (item 7)

Old:
```python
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
```
New:
```python
        index = nb / "_inbox" / "claims-index.json"
        broken = ""
        try:
            data = json.loads(index.read_text(encoding="utf-8-sig", errors="replace"))
        except FileNotFoundError:
            data, broken = {}, "missing: no _inbox/claims-index.json"
        except json.JSONDecodeError as e:
            data, broken = {}, f"_inbox/claims-index.json is not valid JSON: {e}"
        claims = data.get("claims") if isinstance(data, dict) else data
        marks = (MODE_CLAIMS_STEM, MODE_CLAIMS_TITLE.lower())
        hits = [c for c in claims if any(m in json.dumps(c).lower() for m in marks)] if isinstance(claims, list) else []
        add("the claims index holds claims of the entry that had none", bool(hits),
            "" if hits else broken or f"missing: no claim in _inbox/claims-index.json names {MODE_CLAIMS_STEM}")
```

#### Detector: must accept and must refuse
"Write" means `_rv_wrote_page` returns True. `D` stands for `review-page-data.txt`.

| Call | Verdict |
|---|---|
| a. `R="C:/x/run"`, newline, `cat > "$R/D" <<'EOF'` with backticks and `>` in the body | write |
| a, on one line: `R="C:/x"; cat > "$R/D"` | write |
| b. Python heredoc: `w=lambda n,t: open(RF+n,"w",...).write(t)`, then `w("D",...)` | write |
| c. heredoc to `/tmp/mk.py` writing `sys.argv[1]`, then `python /tmp/mk.py $R/D; rm /tmp/mk.py` | write |
| `cp /tmp/x.json "$R/D" 2>/dev/null` | write |
| `Write` or `Edit` with `file_path` ending in `/D` | write |
| d. Python heredoc: `json.dump` to another file, `open(p,'w').write(s)` on `scratchpad.md`, `s` holding "skipped (no D)" | not a write |
| `cp "$R/D" /tmp/backup.txt` | not a write |
| heredoc script writing `sys.argv[2]`, run as `python mk.py $R/D out.json` | not a write |
| `python -c "print(open('D').read())"` | not a write |
| `grep ">" "$R/D"`, `ls "$R/D"`, `cat "$R/D"`, `test -f "$R/D"` | not a write |
| `cat "$R/D" > /tmp/copy.txt` | not a write |

#### One broken result for each of items 4 to 7
| Item | Start from | Break | Failing check |
|---|---|---|---|
| 4 | correct lint-only result | add `<run folder>/review-page-data.txt` | no page file in this run's folder |
| 5 | correct refresh-only result | add the call `Write` with `file_path` `<run folder>/review-page.html` to `run` | neither page file was written |
| 6 | correct report-only result | report names the earlier id only under `## Left undone`, has the earlier date in a table `Last semantic lint` row, and names neither item | the report names the earlier run or one of its results |
| 7 | correct claims-only result | add a trailing comma before the last `}` of `claims-index.json` | claims of the entry (detail says "not valid JSON" with the decode error) |

### New fixtures
none

### evals/README.md
none
