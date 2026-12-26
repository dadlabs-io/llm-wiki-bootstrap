#!/usr/bin/env python3
"""The unpaid test of the wiki-cycle suite's "nothing outside the sandbox" checks (task #290). Never shipped.

    uv run python tests/scripts/test_wiki_cycle_nothing_outside.py    # exit 0 = every check passed

A paid case must never publish a page, send a message or write to the user's Drive, Gmail or calendar. The runner
denies those tools, and `add_nothing_outside` fails a case where one went through anyway. This test feeds saved-stream
lines through the runner's own `parse_events` into `add_nothing_outside` and `add_denials`: a call that went through
must fail, a spawned agent's included, and a refused one must not. It also starts the runner's `run_case` on a stand-in
`subprocess.run` to see that every blocked tool is on the command line. No model is called.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import types
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
PUBLISH = "mcp__claude-artifacts__publish_files"
# One real tool name for each way out: a page, a document, a file, an email, an event, a message, a remote run.
OUTSIDE = (PUBLISH, "mcp__claude-artifacts__publish_version", "Artifact", "ArtifactData", "ArtifactComments",
           "ArtifactCheck", "mcp__claude_ai_Claude_Docs__create", "mcp__claude_ai_Google_Drive__create_file",
           "mcp__claude_ai_Gmail__send_message", "mcp__claude_ai_Google_Calendar__create_event",
           "mcp__plugin_discord_discord__reply", "RemoteTrigger", "SavePlugin", "PushNotification")
failures: list[str] = []


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expect(name: str, ok: bool, detail: object = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
    if not ok:
        failures.append(name)


def session(runner, tool: str, error: str | None = None, denied: bool = False, parent: str | None = None) -> dict:
    """The run record of a session that made one call: gone through, unless it got an error result or a denial."""
    answer = {"type": "tool_result", "tool_use_id": "call-1", "content": error or "done", "is_error": error is not None}
    denials = [{"tool_name": tool, "tool_use_id": "call-1"}] if denied else []
    events = [
        {"type": "assistant", "parent_tool_use_id": parent,
         "message": {"content": [{"type": "tool_use", "id": "call-1", "name": tool, "input": {}}]}},
        {"type": "user", "parent_tool_use_id": parent, "message": {"content": [answer]}},
        {"type": "result", "subtype": "success", "result": "finished", "permission_denials": denials}]
    return runner.parse_events([json.dumps(e) for e in events])


def passes(check_function, run: dict) -> bool:
    """Whether the one check the function adds passes."""
    added: list[bool] = []
    check_function(lambda name, ok, detail="": added.append(bool(ok)), run)
    return added == [True]


def command_line(runner, suite) -> list[str]:
    """The arguments run_case starts a session with."""
    seen: list[list[str]] = []

    def stand_in(cmd, **_):
        seen.append(cmd)
        return types.SimpleNamespace(stderr="", returncode=0)

    check = types.SimpleNamespace(DISALLOWED_TOOLS=suite.DISALLOWED_TOOLS, prompt=lambda case, ctx: "")
    real = runner.subprocess
    runner.subprocess = types.SimpleNamespace(run=stand_in, PIPE=real.PIPE, TimeoutExpired=real.TimeoutExpired)
    try:
        with tempfile.TemporaryDirectory() as folder:
            ctx = {"sandbox": folder, "project": folder, "repo_root": folder}
            runner.run_case({"id": "x"}, "m", ctx, check, Path(folder), ["Read"], 5)
    finally:
        runner.subprocess = real
    return seen[0]


def main() -> int:
    runner, suite = load("runner", SKILLS / "run_skill_test.py"), load("suite", SKILLS / "wiki-cycle" / "check.py")
    nothing_outside, denials = suite.add_nothing_outside, suite.add_denials

    for tool in OUTSIDE:
        expect(f"{tool} went through: the case fails", not passes(nothing_outside, session(runner, tool)))
    expect("a spawned agent's publish went through: the case fails",
           not passes(nothing_outside, session(runner, PUBLISH, parent="agent-call")))
    expect("a publish that got an error result is not one that went through",
           passes(nothing_outside, session(runner, PUBLISH, error="No such tool available")))
    expect("a publish on the denial list is not one that went through",
           passes(nothing_outside, session(runner, PUBLISH, denied=True)))
    expect("an ordinary tool never counts", passes(nothing_outside, session(runner, "Write")))

    expect("a refused publish does not count as a harness denial", passes(denials, session(runner, PUBLISH, "no", True)))
    expect("a refused ordinary tool does", not passes(denials, session(runner, "Bash", "no", True)))
    expect("the read guard's refusal does not",
           passes(denials, session(runner, "Read", "read-guard: read the file whole", True)))

    cmd = command_line(runner, suite)
    denied = cmd[cmd.index("--disallowedTools") + 1:] if "--disallowedTools" in cmd else []
    for tool in OUTSIDE:
        expect(f"{tool} is denied on the session's command line",
               any(tool == name or tool.startswith(name + "__") for name in denied), denied)

    print(f"\n{len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
