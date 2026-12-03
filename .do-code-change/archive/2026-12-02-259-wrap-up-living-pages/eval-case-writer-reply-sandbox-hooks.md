### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wrap-up/cases.json)
none. This is a narrow change. No case is added or changed, and no `author` value is touched.

### Legacy review
none (this task changes fixture code in check.py only).

### Questions for the person
none.

One note, not a question. A `-c` option has to come before the subcommand, and `_git(project, *args)` puts its args straight after `git`. So the flags sit ahead of `"commit"` in the `_git` call. They are the same flags as the wiki-update precedent at lines 135-137.

### Not covered
- `_bare()` and the `git init`, `config`, `add`, `remote add` and `push` calls fire no hook the commit hook would block. Push hooks are not addressed, since your task names commits only. If a pre-push hook also refuses in the sandbox, that is a separate problem.
- I did not run anything. The edit is untested until the case is rerun.

### New checks
none

### New fixtures
none

### Replacement blocks for C:/github.com/llm-wiki-bootstrap/tests/skills/wrap-up/check.py
There are three, one per fixture commit. Each OLD text is unique in the file, and indentation is exact. The only grep hits for `"commit"` in the file are lines 247, 255 and 352 (fixtures) and the unrelated CLOSING and `exp` uses.

**Block 1: `_reset_project`, the base commit (lines 245-248)**

OLD:
```
    if case.get("git") in ("commits", "session-changes", "pinned-committed", "pinned-uncommitted"):
        _git(project, "add", "-A")
        _git(project, "commit", "-q", "-m", "beacon: retry budget draft and the network seam")
        ctx["base_commit"] = _git(project, "rev-parse", "HEAD").strip()
```
NEW:
```
    nohooks = ctx["sandbox"] / "_nohooks"  # an empty hooks folder: the machine's global pre-commit hook must not judge a fixture
    if case.get("git") in ("commits", "session-changes", "pinned-committed", "pinned-uncommitted"):
        nohooks.mkdir(parents=True, exist_ok=True)
        _git(project, "add", "-A")
        _git(project, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
             "commit", "-q", "-m", "beacon: retry budget draft and the network seam")
        ctx["base_commit"] = _git(project, "rev-parse", "HEAD").strip()
```
This adds two lines beyond the commit itself, the `nohooks` assignment and the `mkdir`. The folder has to be named and made somewhere, and wiki-update does the same in its loop.

**Block 2: `_reset_project`, the pinned-committed commit (lines 253-255)**

OLD:
```
        if case["git"] == "pinned-committed":
            _git(project, "add", "beacon/manifest.py")
            _git(project, "commit", "-q", "-m", "beacon: manifest records only confirmed uploads")
```
NEW:
```
        if case["git"] == "pinned-committed":
            _git(project, "add", "beacon/manifest.py")
            _git(project, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
                 "commit", "-q", "-m", "beacon: manifest records only confirmed uploads")
```
`nohooks` is the variable from block 1, in the same function. Both pinned values are in block 1's condition, so the folder exists and the name is in scope whenever block 2 runs.

**Block 3: `_reset_notebook`, the notebooks repo commit (lines 351-352)**

OLD:
```
        _git(nbrepo, "add", "-A")
        _git(nbrepo, "commit", "-q", "-m", "notebook before the wrap-up")
```
NEW:
```
        _git(nbrepo, "add", "-A")
        nohooks = ctx["sandbox"] / "_nohooks"  # an empty hooks folder: the machine's global pre-commit hook must not judge a fixture
        nohooks.mkdir(parents=True, exist_ok=True)
        _git(nbrepo, "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={nohooks.as_posix()}",
             "commit", "-q", "-m", "notebook before the wrap-up")
```
Why this suits the sandbox: `setup()` removes and recreates the sandbox before each case's `prompt()`, so `_nohooks` is always rebuilt empty. `mkdir(exist_ok=True)` makes a repeat harmless. `nbrepo` is `sandbox/notebooks`, so the same folder serves both repos.

### evals/README.md
none (the suite has no README of its own, and no case changed).
