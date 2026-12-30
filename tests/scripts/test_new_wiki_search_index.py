#!/usr/bin/env python3
"""Checks for task #313: a new wiki is added to the search index, and no test ever writes to the real one.
Never shipped.

    uv run python tests/scripts/test_new_wiki_search_index.py [test name ...]    # exit 0 = every check passed

The new-wiki suite's `setup()`, `prompt()` and `teardown()` are called in a subprocess under a temporary home and
temp folder (the suite file reads the home folder at import), so the machine's own index is never touched.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from _fake_qmd import logging_qmd

ROOT = Path(__file__).resolve().parents[2]

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def test_logging_qmd_logs_the_arguments_it_was_called_with():
    with tempfile.TemporaryDirectory() as t:
        exe, log = logging_qmd(Path(t))
        subprocess.run([str(exe), "collection", "add", "one"], capture_output=True)
        subprocess.run([str(exe), "--index", "x", "update"], capture_output=True)
        lines = [ln.strip() for ln in log.read_text(encoding="utf-8").splitlines()] if log.is_file() else []
        check("the log holds one line per call, its arguments in order",
              lines == ["collection add one", "--index x update"], lines)


def test_logging_qmd_answers_as_it_was_told():
    with tempfile.TemporaryDirectory() as t:
        exe, _ = logging_qmd(Path(t), output="Collection 'x' already exists (a & b > c)\n", code=1)
        p = subprocess.run([str(exe), "collection", "add", "one"], capture_output=True, text=True, encoding="utf-8")
        got = (p.returncode, p.stdout.strip())
        check("the told exit code, the told output on stdout",
              got == (1, "Collection 'x' already exists (a & b > c)"), got)


SUITE = ROOT / "tests" / "skills" / "new-wiki" / "check.py"

# run in the subprocess, before the test's own lines: it loads the suite only once the home and temp folders are proven
# to be the temporary ones, since what follows plants and deletes files there
PRELUDE = """
import importlib.util, json, sys, tempfile
from pathlib import Path
box, root = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
home = Path.home().resolve()
if home != box / "home" or Path(tempfile.gettempdir()).resolve() != box / "temp":
    raise SystemExit(f"not under the temporary folders: {home}, {tempfile.gettempdir()}")
spec = importlib.util.spec_from_file_location("new_wiki_check", sys.argv[3])
suite = importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)


def set_up(model):
    return suite.setup(model, box / "stamp-1" / ("sandbox-" + model), root)


# the suite's index files, then neighbours it must leave alone, all typed out under the temporary home
OWN = [".cache/qmd/skilltest-new-wiki-sonnet.sqlite", ".cache/qmd/skilltest-new-wiki-sonnet.sqlite-wal",
       ".cache/qmd/skilltest-new-wiki-sonnet.sqlite-shm", ".config/qmd/skilltest-new-wiki-sonnet.yml"]
OTHERS = [".cache/qmd/index.sqlite", ".cache/qmd/skilltest-new-wiki-opus.sqlite",
          ".cache/qmd/skilltest-new-wiki-sonnet-2.sqlite", ".config/qmd/index.yml"]


def plant():
    for rel in OWN + OTHERS:
        (home / rel).parent.mkdir(parents=True, exist_ok=True)
        (home / rel).write_text("planted", encoding="utf-8")


def left():
    return sorted(p.relative_to(home).as_posix() for d in (".cache/qmd", ".config/qmd")
                  for p in (home / d).glob("*"))
"""


def _drive(body: str):
    """Run `body` against the new-wiki suite under a temporary home and temp folder; what it prints last, as JSON."""
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        home, temp = box / "home", box / "temp"
        (home / ".claude").mkdir(parents=True)
        temp.mkdir()
        registry = box / "linked-notebooks.json"
        registry.write_text(json.dumps({"notebooks": {}}), encoding="utf-8")
        cfg = box / "wiki-config.json"
        cfg.write_text(json.dumps({"registry": registry.as_posix()}), encoding="utf-8")
        env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "TMPDIR": str(temp), "TEMP": str(temp),
               "TMP": str(temp), "WIKI_GLOBAL_CONFIG": str(cfg), "PYTHONIOENCODING": "utf-8"}
        p = subprocess.run([sys.executable, "-c", PRELUDE + body, str(box), str(ROOT), str(SUITE)],
                           capture_output=True, text=True, encoding="utf-8", env=env)
        if p.returncode != 0:
            raise RuntimeError(f"the suite run failed: {p.stderr[-600:]}")
        return json.loads(p.stdout.splitlines()[-1])


def test_setup_names_one_search_index_per_model():
    got = _drive('print(json.dumps([set_up(m)["env"].get("WIKI_QMD_INDEX") for m in ("sonnet", "opus")]))')
    check("WIKI_QMD_INDEX in the session's environment, named by model with no run stamp",
          got == ["skilltest-new-wiki-sonnet", "skilltest-new-wiki-opus"], got)


def test_case_reset_removes_only_its_own_index_files():
    got = _drive('ctx = set_up("sonnet")\nplant()\nsuite.prompt({"say": "new wiki", "kind": "ask"}, ctx)\n'
                 'print(json.dumps([left(), sorted(OTHERS)]))')
    check("prompt() leaves the neighbours, none of the suite index's four files", got[0] == got[1], got[0])


def test_teardown_removes_only_its_own_index_files():
    got = _drive('ctx = set_up("sonnet")\nplant()\nsuite.teardown(ctx)\nprint(json.dumps([left(), sorted(OTHERS)]))')
    check("teardown() leaves the neighbours, none of the suite index's four files", got[0] == got[1], got[0])


def _run(fn):
    """Run one test function; every check it records is named after it, and a crash is a failed check, not the end."""
    first = len(results)
    try:
        fn()
    except Exception as e:  # a crash is a failed check named after the test, not the end of the file
        check(f"raised {type(e).__name__}: {e}", False)
    results[first:] = [(ok, f"{fn.__name__}: {name}") for ok, name in results[first:]]


if __name__ == "__main__":
    for _name in sys.argv[1:] or [n for n in list(globals()) if n.startswith("test_")]:
        _run(globals()[_name])
    failed = [n for ok, n in results if not ok]
    for ok, n in results:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    sys.exit(1 if failed else 0)
