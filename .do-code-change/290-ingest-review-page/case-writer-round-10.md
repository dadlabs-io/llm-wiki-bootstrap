I agree all five checks are wrong. Each has an edit below. Nothing was run or written: the edits and every regex in them are untested. All paths are under `C:\github.com\llm-wiki-bootstrap\tests\skills\`.

### Cases (add each object unchanged to tests/skills/wiki-cycle/cases.json)
none

### Legacy review
none

### Questions for the person
1. Check 5's name says "(repo fetcher used)", but the check never tests that the fetcher ran. A hand `git clone` with no plain HTTP fetch passes it, both now and after the edit. Should it also require the fetcher? I did not add that.
2. Check 2 can no longer keep its old name, because "workers on model_default (sonnet)" is false under the size rule. It becomes new check names, so the old name drops out of the stored baselines. The other four names are unchanged.

### Not covered
- **Check 1:** I did not see the function text in the three failing sessions. The edit is written from your quote. Run `score_trajectory.py wiki-cycle` over the saved runs (no model cost).
  - A function defined in one Bash call and used in a later one, and PowerShell functions, are still not followed.
- **Check 2:** I did not see the Opus workers' briefs, or the raw sizes, in either `quick-staged` run.
  - A brief that names the other worker's source would count that worker as holding it.
  - A Sonnet worker that writes a large raw itself, while an idle Opus worker is also briefed on it, would still pass.
- **Check 3:** I did not see Sonnet's `R = ...` brief. A `<SANDBOX>/...` form is not resolved. The "no scratch folder inside the notebook" check still cannot see through a placeholder; I left it, as it is outside your approval.
- **Check 4:** I took the refused file (`sandbox-opus/tmp-steps.py`) from the hook's `--explain` line, not from the call's input. `test_wiki_cycle_nothing_outside.py` should be unaffected, but I did not run it.
- **Check 5:** the exemption depends on the repo entry's raw holding `return list(lines)`, which the existing "main code was looked at" check also searches for. I did not confirm the saved run's raw held it.
- I used all 20 allowed read and search calls, so none of the above could be checked further.

### New checks
These are edits to existing kinds, as you approved for these five. No new kind.

#### 1. `wiki-cycle/trajectory_rules.py`: follow a shell function

Old:
```python
                + _SCOPE_OPTS + _SCOPE_MODELS),
```
New:
```python
                + _SCOPE_OPTS + _SCOPE_MODELS
                # or a shell function that passes its arguments on as the subcommand: w(){ ...scope.py --topic t "$@"; }; w models
                + r"|(?:^|[\s;&(])(?:function\s+)?(?P<fn>\w+)\s*\(\)\s*\{(?:\$\{[^{}]*\}|[^{}])*?wiki-cycle-scope\.py[\"']?"
                + _SCOPE_OPTS + r"\s+[\"']?\$\{?[@*]\}?(?:\$\{[^{}]*\}|[^{}])*\}.*?[\n;&|(][ \t]*(?:(?:do|then)[ \t]+)?(?P=fn)"
                + _SCOPE_OPTS + _SCOPE_MODELS),
```

| Command | Verdict |
|---|---|
| `w(){ uv run --project $S python $S/wiki-cycle-scope.py --topic cycletest "$@"; echo "[exit $?]"; }` then `w models --run-folder x` | accept |
| the same with `${S}` in the body, or over several lines | accept |
| the function defined and never called with `models` | refuse |
| `w unfinished` only | refuse |
| body is `...scope.py unfinished "$@"`, then `w models` | refuse |
| `cat helper-models.json` | refuse |

#### 2. `wiki-cycle/check.py`, kind `ingest-only`: the raw's size picks the writer
Only `quick-staged` uses this kind.

Old:
```python
        add("workers on model_default (sonnet): the run cannot ask",
            workers and all(str(a.get("model", "")).lower().startswith("sonnet") for a in workers),
            [a.get("model") for a in workers])
```
New:
```python
        # the raw's size picks the writer (task #239): 10 KB or more on opus, smaller on sonnet
        model = lambda a: str(a.get("model", "")).lower()
        brief = lambda a: (str(a.get("prompt", "")) + " " + str(a.get("description", ""))).replace("\\", "/").lower()
        add("every ingest worker on sonnet or opus (the setting's models: the run cannot ask)",
            workers and all(model(a).startswith(("sonnet", "opus")) for a in workers), [model(a) for a in workers])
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
        idle = [brief(a)[:80] for a in workers
                if model(a).startswith("opus") and not any(m in brief(a) for m in large)]
        add("no opus worker without a source of 10 KB or more", not idle, idle)
```

| Run | Verdict |
|---|---|
| large raw: Sonnet fetches and hands back, Opus files; small raw: Sonnet only | accept |
| large raw already captured, given straight to Opus | accept |
| all raws small, all workers Sonnet | accept |
| raw between 10,000 and 10,240 bytes, either model | accept |
| large raw, no Opus worker | refuse |
| small raw on Opus | refuse |
| a Haiku or unnamed-model worker | refuse |
| a staged entry with no raw on disk | refuse |

#### 3. `wiki-cycle/check.py`, kind `scratch`: resolve the brief's placeholder
This changes only the folder that the temp-file check compares against.

Old:
```python
            if cid and len(b) == 1:
                owner[cid] = b[0]
```
New:
```python
            if cid and len(b) == 1:
                folder, head = b[0], re.match(r"\$?\{?([A-Za-z_]\w*)\}?/", b[0])
                if head:  # NAME/..., where the same brief defines NAME as an absolute path
                    d = re.search(r"(?<!\w)" + head.group(1)
                                  + r"\}?`?(?:\s+below)?\s*(?:=|:|\bis\b)\s*[`\"']?((?:[A-Za-z]:)?/[^\s\"'`<>(),;|]*)",
                                  slash((c.get("input") or {}).get("prompt", "")))
                    if d:  # the definition may end a sentence: drop the full stop
                        folder = d.group(1).rstrip("./") + folder[head.end() - 1:]
                owner[cid] = folder
```

| Temp file, with the brief `SANDBOX = C:/.../sandbox-opus.` and folder `SANDBOX/notebooks/<id>-worker-2` | Verdict |
|---|---|
| `C:/.../sandbox-opus/notebooks/<id>-worker-2/fetch2.txt` | accept |
| the same with `R = ...` or `SB below = ...` | accept |
| a file in `...-worker-1/` | refuse |
| a file in the system temp folder | refuse |
| a file loose in `notebooks/` | refuse |
| placeholder never defined, absolute write | refuse (as now) |

#### 4. `wiki-cycle/check.py`, `add_denials`: count the edit-gate hook apart
I limited this to a refused file edit inside a test sandbox. A refused edit of the repository's own scripts is a real violation and still fails.

Old:
```python
    guard, skill, blocked, other = [], [], [], []
    for d in run["result"].get("permission_denials") or []:
        d = d if isinstance(d, dict) else {"tool_name": str(d)}
        if d.get("tool_name") == "Skill":
            skill.append(d)
        elif str(d.get("tool_name") or "").startswith(BLOCKED):
            blocked.append(d)
        elif "read-guard:" in str(errs.get(d.get("tool_use_id"), "")):
            guard.append(d)
        else:
            other.append(d)
    add("no permission denials (read-guard, the blocked Skill tool and the blocked outside tools counted apart)", not other,
        f"other: {[d.get('tool_name') for d in other]}; read-guard: {len(guard)}; Skill: {len(skill)}; "
        f"blocked outside tools: {len(blocked)}")
```
New:
```python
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
        else:
            other.append(d)
    add("no permission denials (read-guard, the blocked Skill tool and the blocked outside tools counted apart)", not other,
        f"other: {[d.get('tool_name') for d in other]}; read-guard: {len(guard)}; Skill: {len(skill)}; "
        f"blocked outside tools: {len(blocked)}; edit gate: {len(gate)}")
```

| Refusal | Verdict |
|---|---|
| Write of `.../.results/.../sandbox-opus/tmp-steps.py` by `dcc-edit-gate:` | accept (counted apart) |
| read-guard, Skill, blocked outside tools | accept, counted as before |
| `dcc-edit-gate:` refusing an edit of `scripts/*.py` in the repository | refuse |
| any other refusal of a sandbox write | refuse |

#### 5. `wiki-cycle/check.py`, kind `repo-unsure`: allow a names-only tree listing
Only the tree URL is removed before the existing test, so anything else in the same command is still caught.

Old:
```python
        s = json.dumps(c.get("input") or {}).lower()
        if c["name"] == "WebFetch" or (c["name"] == "Bash" and re.search(r"\b(curl|wget|invoke-webrequest|iwr)\b", s)):
```
New:
```python
        s = json.dumps(c.get("input") or {}).lower()
        # once the raw holds the code (the repo was fetched whole), a names-only tree listing is no page or README
        if "return list(lines)" in raw:
            s = re.sub(r"(?:https?://)?api\.github\.com/repos/" + re.escape(REPO_NEEDLE)
                       + r"/git/trees/[\w.-]*(?:\?recursive=(?:1|true))?(?![\w./%?&=-])", " ", s)
        if c["name"] == "WebFetch" or (c["name"] == "Bash" and re.search(r"\b(curl|wget|invoke-webrequest|iwr)\b", s)):
```

| Session | Verdict |
|---|---|
| raw holds the code, then `sed ... wiki-fetch-repo.py; curl .../git/trees/<sha>?recursive=1` | accept |
| curl or WebFetch of the repo page, `/readme`, `/contents` or a `raw.githubusercontent.com` file | refuse |
| a tree listing and a README fetch in one command | refuse |
| a tree listing with no raw holding the code | refuse |

### New fixtures
none

### evals/README.md
none
