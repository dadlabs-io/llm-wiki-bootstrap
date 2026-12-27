"""A wiki-cycle case's sandbox without a model run, for the tests of that suite's checks. Never shipped.

The sandbox comes from the suite's own `setup()` and `prompt()` (the search index left out); a test then writes by hand
what a session would leave, correct or broken, and the suite's own `check()` judges it. The cases and the checks are the
eval-case-writer's and are only read here.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load_suite():
    spec = importlib.util.spec_from_file_location("check_wiki_cycle", REPO / "tests/skills/wiki-cycle/check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


suite = load_suite()
suite._qmd = lambda: [sys.executable, "-c", "pass"]  # the checks read no search index
root = Path()  # the sandboxes' folder, made and removed by run_tests
results: list[bool] = []
running = ""  # the test whose results are being printed


def report(ok: bool, name: str, detail: str = "") -> None:
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {running}: {name}{'' if ok else ': ' + detail}")


def session(text: str = "Done.", *calls: dict) -> dict:
    """What the runner reads from an event stream, for a session that ended well."""
    return {"result": {"subtype": "success", "result": text}, "text": text, "texts": [text],
            "tool_calls": [{"id": f"t{i}", "parent_tool_use_id": None, **c} for i, c in enumerate(calls)],
            "outputs": {}, "error_texts": {}, "denials": [], "stderr_tail": ""}


def shell(command: str) -> dict:
    return {"name": "Bash", "input": {"command": command}}


def cases() -> list[dict]:
    return json.loads((REPO / "tests/skills/wiki-cycle/cases.json").read_text(encoding="utf-8"))["cases"]


class CaseBox:
    """One case's sandbox, in the state its session would start from."""

    def __init__(self, case: dict) -> None:
        self.case = case
        self.ctx = suite.setup("box", root / f"c{cases().index(case)}", REPO)  # a short name: Windows paths
        self.ctx.update(effort=None, repo_root=REPO)
        self.furnish()
        suite.prompt(case, self.ctx)
        self.nb = self.ctx["notebook"]

    def furnish(self) -> None:
        """What the runner adds between setup() and prompt(), for the cases that need it."""

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.ctx["sandbox"]), "-c", "user.name=t", "-c", "user.email=t@example.com",
                        *args], check=True, capture_output=True)

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "wiki-cycle run")

    def restart(self) -> None:
        """Back to the state the session starts from."""
        self.git("reset", "-q", "--hard", self.ctx["fixture_commit"])
        self.git("clean", "-fdq")

    def checks(self, run: dict) -> list[dict]:
        return suite.check(self.case, dict(self.ctx["fixture_files"]), suite.snapshot(self.ctx), run, self.ctx)

    def expect_failing(self, name: str, run: dict, wanted: tuple[str, ...]) -> None:
        """Exactly the checks named in `wanted`, each by a part of its name, fail; with none named, every check passes."""
        checks = self.checks(run)
        failed = [c for c in checks if not c["ok"]]
        extra = [f"{c['name']} ({c['detail']})" for c in failed if not any(w in c["name"] for w in wanted)]
        missed = [w for w in wanted if not any(w in c["name"] for c in failed)]
        report(bool(checks) and not extra and not missed, name, f"failed unasked: {extra}; did not fail: {missed}")


def run_tests(tests: dict) -> int:
    """Every test, or those named on the command line; 0 when every result passed."""
    global root, running
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    root = Path(tempfile.mkdtemp(prefix="cycle-cases-")).resolve()
    try:
        for running in sys.argv[1:] or tests:
            before = len(results)
            tests[running]()
            if len(results) == before:  # a case it looks for is gone
                report(False, "gave a result", "it judged nothing")
    finally:
        shutil.rmtree(root, onexc=lambda f, p, _: (os.chmod(p, stat.S_IWRITE), f(p)))
    print(f"\n{sum(results)}/{len(results)} passed")
    return 0 if results and all(results) else 1
