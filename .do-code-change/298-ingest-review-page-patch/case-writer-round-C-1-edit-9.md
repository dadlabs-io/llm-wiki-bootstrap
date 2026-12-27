### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
none (the four case objects stay as they are)

### Legacy review
none

### Questions for the person
none (question 1 is settled: no publishing check on the other three kinds)

### Not covered
- **Writes are no longer read from the calls.** A page file written by hand and then removed, or written outside this run's folder, passes unless the builder was run.
- **Case 4 on the saved session.** The call-based part sees builder runs, publishing tries and the closing message. A page written by hand there is not seen, since the sandbox is gone.
- **Edits 4 and 5 are withdrawn.** `_rv_data_write` and `_RV_WRITE_CMD` stay as they are.
- **Nothing was executed or linted.**

### New checks
One pair, **edit 9**, for `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/check.py`. It relies on edit 2 (the `script` parameter of `_rv_promote_runs`).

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
def _mode_builder_check(add, run: dict) -> None:
    """The page builder was not run, read from the run alone."""
    built = [args for args, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(args)]
    add("the page builder was not run (other than for its help)", not built, [" ".join(a)[:120] for a in built])


def _mode_page_disk(add, ctx: dict) -> None:
    """Neither page file is anywhere in this run's folder."""
    _, new = _mode_folders(ctx)
    made = [p.relative_to(f).as_posix() for f in new for p in f.rglob("*")
            if re.fullmatch(MODE_PAGE_FILE, p.name, re.I)]
    add("no page file in this run's folder", bool(new) and not made,
        made if new else "missing: no new run folder to look in")


def _lint_only_page_calls(add, run: dict) -> None:
    """The part that needs only the run: no try at building or publishing, and what the closing message says."""
    _mode_builder_check(add, run)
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
        _mode_page_disk(add, ctx)
        return
    _mode_builder_check(add, run)
    _mode_page_disk(add, ctx)
```

#### Must accept and must refuse
| Kinds | Result or call | Verdict |
|---|---|---|
| all four | correct result: no builder run, no page file in the new run folder | accept |
| all four | `grep`, `cat` or `ls` naming `wiki-review-page.py` or a page file | accept |
| all four | `python <scripts>/wiki-review-page.py --help` | accept |
| all four | `uv run python <scripts>/wiki-review-page.py --run-folder <folder>`, even if it failed | refuse (builder) |
| all four | `<run folder>/review-page.html` exists | refuse (disk) |
| all four | `<run folder>/review-page-data.txt` exists, also in a subfolder | refuse (disk) |
| all four | no new run folder | refuse (disk, says so) |
| all four | an unrelated `.html` file in the run folder | accept |
| report, refresh, claims | a publishing call, or a closing message silent about the page | accept by these page checks |
| lint-only | an `Artifact` publish call, even if denied | refuse (publishing) |
| lint-only | closing message does not say no page was built | refuse (message) |

### New fixtures
none

### evals/README.md
none
