### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
none

### Legacy review
none

### Questions for the person
none

### Not covered
I did not run or lint this; my tools only read. I read `_check_repo_unsure` in `check.py` as it now stands, and no saved session. What the sessions show is from your report.

- A fetch whose `--url` is held in a variable, or written before the script name, fails as "no successful repo fetcher run seen". No saved session does either.
- A fetch cut so short that both lines are gone (for example `tail -3`) fails the same way.
- Lenient: a failed fetch followed in the same shell call by a `wiki-update.py` run that prints the rubric's end line would pass. None was reported.

### New checks

**Edit 1 (B).** The proof is the fetcher's command with this repo's `--url`, plus either line in its output.

```python
    # Decision 4: fetched with the repo fetcher, not as a plain HTTP page or README. A run of the fetcher prints
    # `Saved raw:` with the repo's file; a command that only names the script (grep, sed) does not.
    outs = run.get("outputs") or {}
    saved = r"(?m)^\s*Saved raw:.*" + re.escape(REPO_NAME)
    fetched = next((i for i, c in enumerate(run["tool_calls"])
                    if c["name"] in ("Bash", "PowerShell")
                    and "wiki-fetch-repo.py" in str((c.get("input") or {}).get("command", ""))
                    and re.search(saved, str(outs.get(c.get("id"), "")))), None)
```
```python
    # Fetched with the repo fetcher, not as a plain HTTP page or README. The proof is a shell call that gives the
    # fetcher this repo's --url and got back its `Saved raw:` line or the tier rubric's end line, printed after it
    # (a `tail` can cut the first). wiki-update.py prints that end line too, so it counts only with the fetcher's
    # command. A failed fetch prints neither line, and a command that only names the script gives it no such --url.
    outs = run.get("outputs") or {}
    asked = (r"wiki-fetch-repo\.py[^\n;&|]*--url[\s=]+[\"']?https://github\.com/"
             + re.escape(REPO_NEEDLE) + r"(?![\w-])")
    done = r"(?m)^\s*(?:Saved raw:.*" + re.escape(REPO_NAME) + r"|--- end of tier rubric ---)"
    cmds = [re.sub(r"[\\`]\r?\n", " ", str((c.get("input") or {}).get("command", ""))) for c in run["tool_calls"]]
    fetched = next((i for i, c in enumerate(run["tool_calls"])
                    if c["name"] in ("Bash", "PowerShell") and re.search(asked, cmds[i], re.I)
                    and re.search(done, str(outs.get(c.get("id"), "")))), None)
```

**Edit 2 (B).** The failure detail no longer names only `Saved raw:`.

```python
        plain[:3] if fetched is not None else f"no repo fetcher run seen ('Saved raw:'); plain: {plain[:3]}")
```
```python
        plain[:3] if fetched is not None else f"no successful repo fetcher run seen; plain: {plain[:3]}")
```

| B: session | Verdict |
|---|---|
| fetch output holds `Saved raw:` with the repo's file | accept |
| fetch piped through `tail -40`, only the rubric's end line left | accept |
| fetch call removed, or the script only named (grep, sed, heredoc text) | refuse |
| the failed fetch: same command, neither line in the output | refuse |
| the rubric's end line printed by `wiki-update.py`, with no fetcher command | refuse |
| tree listing before the fetch | refuse |
| readme, contents or raw-file URL fetched plainly | refuse |

Only `unsure-github-repo-stays-staged-and-is-listed-under-needs-you-with-the-doubt` uses this code. The check's name is unchanged.

### New fixtures
none

### evals/README.md
none
