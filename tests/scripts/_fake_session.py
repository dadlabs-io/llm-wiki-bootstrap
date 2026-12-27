"""The skill test runner's run_case with `claude` replaced, for the tests of the runner. Never shipped."""
from __future__ import annotations

import subprocess
import types
from pathlib import Path


def run_case_faked(runner, case: dict, ctx: dict, check, out_dir: Path, tools: list[str], session=None) -> tuple:
    """(the command line, the folder it started in, the run record). ``session(ctx)`` is what the session does."""
    seen = {}

    def fake_run(cmd, **kwargs):
        seen.update(cmd=cmd, cwd=kwargs["cwd"])
        if session:
            session(ctx)
        return types.SimpleNamespace(stderr="")

    real = runner.subprocess, runner.claude_exe
    runner.subprocess = types.SimpleNamespace(run=fake_run, PIPE=subprocess.PIPE,
                                              TimeoutExpired=subprocess.TimeoutExpired)
    runner.claude_exe = lambda: "claude"
    try:
        run = runner.run_case(case, "m", ctx, check, out_dir, tools, 5)
    finally:
        runner.subprocess, runner.claude_exe = real
    return seen["cmd"], seen["cwd"], run
