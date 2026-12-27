#!/usr/bin/env python3
"""The unpaid test of the wiki-cycle suite's "nothing outside the sandbox" checks (task #290). Never shipped.

    uv run python tests/scripts/test_wiki_cycle_nothing_outside.py [test_name ...]    # exit 0 = every check passed

A paid case must never publish a page, send a message or write to the user's Drive, Gmail or calendar. The runner
denies those tools, and `add_nothing_outside` fails a case where one went through anyway. This test feeds saved-stream
lines through the runner's own `parse_events` into `add_nothing_outside` and `add_denials`: a call that went through
must fail, a spawned agent's included, and a refused one must not. It also starts the runner's `run_case` on a stand-in
`subprocess.run` to see that every blocked tool is on the command line. No model is called.

A write the machine's edit gate refused is set aside only inside the case's own sandbox and outside its copy of the
skills (#298); the paths below are made up and nothing is written.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import types
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
RECORDS = SKILLS / ".results" / "wiki-cycle"
SANDBOX = RECORDS / "20990101-000000" / "sandbox-m"
GATE_REFUSAL = ("PreToolUse:Write hook error: [python dcc-edit-gate.py]: dcc-edit-gate: {path} is a script, and no open "
                "do-code-change run lists it")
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


def session(runner, tool: str, error: str | None = None, denied: bool = False, parent: str | None = None,
            file_path: str | None = None) -> dict:
    """The run record of a session that made one call: gone through, unless it got an error result or a denial."""
    answer = {"type": "tool_result", "tool_use_id": "call-1", "content": error or "done", "is_error": error is not None}
    denials = [{"tool_name": tool, "tool_use_id": "call-1"}] if denied else []
    events = [
        {"type": "assistant", "parent_tool_use_id": parent,
         "message": {"content": [{"type": "tool_use", "id": "call-1", "name": tool,
                                  "input": {"file_path": file_path} if file_path else {}}]}},
        {"type": "user", "parent_tool_use_id": parent, "message": {"content": [answer]}},
        {"type": "result", "subtype": "success", "result": "finished", "permission_denials": denials}]
    return runner.parse_events([json.dumps(e) for e in events])


def passes(check_function, run: dict) -> bool:
    """Whether the one check the function adds passes."""
    added: list[bool] = []
    check_function(lambda name, ok, detail="": added.append(bool(ok)), run)
    return added == [True]


def spellings(path: str) -> list[str]:
    """The ways a session writes one Windows path: C:/..., C:\\... and Git Bash's /c/..."""
    drive, colon, rest = path.partition(":")
    return [path, path.replace("/", "\\"), f"/{drive.lower()}{rest}"] if colon else [path]


def add_denials_of(suite):
    """add_denials for a case whose sandbox is SANDBOX, in the two-argument shape passes() calls."""
    return lambda add, run: suite.add_denials(add, run, SANDBOX)


def gate_refused_writes(runner, suite, paths: list[str]):
    """For each spelling of each path: (spelling, what add_denials recorded for a session whose one Write of it the
    edit gate refused, as a list of (ok, detail))."""
    for path in paths:
        for spelled in spellings(path):
            added: list[tuple[bool, str]] = []
            run = session(runner, "Write", GATE_REFUSAL.format(path=spelled), True, file_path=spelled)
            add_denials_of(suite)(lambda name, ok, detail="": added.append((bool(ok), str(detail))), run)
            yield spelled, added


def test_a_gate_refused_write_in_the_sandbox_is_counted_apart(runner, suite) -> None:
    paths = [(SANDBOX / "tmp-steps.py").as_posix(), (SANDBOX / "notebooks" / "cycletest" / "fin.py").as_posix()]
    for spelled, added in gate_refused_writes(runner, suite, paths):
        expect(f"test_a_gate_refused_write_in_the_sandbox_is_counted_apart: {spelled}",
               [ok for ok, _ in added] == [True] and "edit gate: 1" in added[0][1], added)


def test_a_gate_refused_write_to_another_runs_record_fails(runner, suite) -> None:
    paths = [(RECORDS / "20980101-000000" / "opus" / "quick-staged.json").as_posix(),
             (SANDBOX.parent / f"{SANDBOX.name}-old" / "tmp-steps.py").as_posix()]
    for spelled, added in gate_refused_writes(runner, suite, paths):
        expect(f"test_a_gate_refused_write_to_another_runs_record_fails: {spelled}",
               [ok for ok, _ in added] == [False], added)


def test_a_gate_refused_write_to_the_sandbox_skill_folder_fails(runner, suite) -> None:
    paths = [(SANDBOX / "skill" / "wiki-cycle" / "SKILL.md").as_posix()]
    for spelled, added in gate_refused_writes(runner, suite, paths):
        expect(f"test_a_gate_refused_write_to_the_sandbox_skill_folder_fails: {spelled}",
               [ok for ok, _ in added] == [False], added)


def test_a_gate_refused_write_to_the_repository_scripts_fails(runner, suite) -> None:
    repo = SKILLS.parents[1]
    up = "/.." * len(SANDBOX.relative_to(repo).parts)
    paths = [(repo / "scripts" / "wiki-promote.py").as_posix(), f"{SANDBOX.as_posix()}{up}/scripts/wiki-promote.py"]
    for spelled, added in gate_refused_writes(runner, suite, paths):
        expect(f"test_a_gate_refused_write_to_the_repository_scripts_fails: {spelled}",
               [ok for ok, _ in added] == [False], added)


def command_line(runner, suite, case: dict | None = None) -> list[str]:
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
            sandbox = Path(folder) / "sandbox-m"  # the stand-in's folder goes beside it
            sandbox.mkdir()
            ctx = {"sandbox": sandbox, "project": sandbox, "repo_root": folder}
            runner.run_case(case or {"id": "x"}, "m", ctx, check, Path(folder), ["Read"], 5)
    finally:
        runner.subprocess = real
    return seen[0]


def test_every_blocked_tool_is_denied_in_a_stand_in_case(runner, suite) -> None:
    name = "test_every_blocked_tool_is_denied_in_a_stand_in_case"
    cmd = command_line(runner, suite, {"id": "x", "artifacts": True})
    expect(f"{name}: it is a stand-in case", "--strict-mcp-config" in cmd, cmd)
    denied = cmd[cmd.index("--disallowedTools") + 1:]
    expect(f"{name}: the suite's whole deny list", denied == suite.DISALLOWED_TOOLS
           and set(suite.BLOCKED) <= set(denied), denied)
    for tool in OUTSIDE:
        expect(f"{name}: {tool}", any(tool == n or tool.startswith(n + "__") for n in denied), denied)


def test_a_real_publish_beside_a_stand_in_publish_still_fails(runner, suite) -> None:
    name = "test_a_real_publish_beside_a_stand_in_publish_still_fails"
    stand_in = "mcp__skilltest-artifacts__publish_files"
    run = session(runner, stand_in)
    expect(f"{name}: the stand-in alone passes", passes(suite.add_nothing_outside, run))
    run["tool_calls"] += [{**run["tool_calls"][0], "name": PUBLISH, "id": "call-2"}]
    detail: list = []
    suite.add_nothing_outside(lambda n, ok, d="": detail.append((bool(ok), d)), run)
    expect(f"{name}: the real one alone is named", detail == [(False, [PUBLISH])], detail)


def blocked_tool_checks(runner, suite) -> None:
    nothing_outside, denials = suite.add_nothing_outside, add_denials_of(suite)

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


def main() -> int:
    runner, suite = load("runner", SKILLS / "run_skill_test.py"), load("suite", SKILLS / "wiki-cycle" / "check.py")
    tests = [f for name, f in globals().items() if name.startswith("test_")] + [blocked_tool_checks]
    wanted = sys.argv[1:]
    for test in [t for t in tests if not wanted or t.__name__ in wanted]:
        try:
            test(runner, suite)
        except TypeError as e:  # reported under the test's name, so one broken call does not hide the other tests
            expect(f"{test.__name__}: ran to the end", False, e)

    print(f"\n{len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
