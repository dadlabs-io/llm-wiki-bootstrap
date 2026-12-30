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
import shutil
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


# ---------- Phase B, run as a command under a temporary home, vault and target (step 3) ----------

NAME = "notes-app"


def _wiki(box: Path, in_project: bool = False) -> Path:
    """The wiki folder Phase B creates under ``box``: what qmd is to be given."""
    root = box / "work" / NAME / "llm-wiki" if in_project else box / "vault" / "notebooks" / NAME
    return root / "wiki"


def _phase_b(box: Path, extra_env: dict, *, in_project: bool = False, args: tuple = ()):
    """Run `new-wiki.py --phase B` under ``box``; (the finished process, its JSON summary or {}). qmd is whatever
    ``extra_env`` says: the machine's WIKI_QMD_* and qmd folder variables are not passed on."""
    for sub in ("home", "vault/notebooks", f"work/{NAME}"):
        (box / sub).mkdir(parents=True, exist_ok=True)
    registry, cfg = box / "vault" / "linked-notebooks.json", box / "wiki-config.json"
    registry.write_text(json.dumps({"notebooks": {}}), encoding="utf-8")
    cfg.write_text(json.dumps({"registry": registry.as_posix()}), encoding="utf-8")
    drop = ("WIKI_QMD_BIN", "WIKI_QMD_INDEX", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "QMD_CONFIG_DIR", "INDEX_PATH")
    env = {**{k: v for k, v in os.environ.items() if k not in drop},
           "HOME": str(box / "home"), "USERPROFILE": str(box / "home"), "GIT_CONFIG_NOSYSTEM": "1",
           "PYTHONIOENCODING": "utf-8", "WIKI_GLOBAL_CONFIG": str(cfg), "WIKI_TOOLING_STATE": "installed",
           **extra_env}
    where = [] if in_project else ["--vault-root", str(box / "vault" / "notebooks"), "--registry", str(registry)]
    cmd = [sys.executable, str(ROOT / "scripts" / "new-wiki.py"), "--phase", "B",
           "--target-folder", str(box / "work" / NAME), "--project-name", NAME,
           "--project-description", f"Wiki for {NAME}", "--bootstrap-source", str(ROOT), "--drive-enabled", "no",
           "--skills-install", "global", *where, *args]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env, cwd=box)
    start = p.stdout.find('{\n  "status"')
    return p, json.JSONDecoder().raw_decode(p.stdout[start:])[0] if start >= 0 else {}


def _calls(log: Path) -> list:
    """The stand-in's logged calls, without the quotes Windows puts around an argument with a space."""
    lines = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
    return [ln.replace('"', "").strip() for ln in lines]


def test_dry_run_prints_the_add_without_calling_qmd():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        exe, log = logging_qmd(box)
        p, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe)}, args=("--dry-run",))
        check("exit 0", p.returncode == 0, p.stderr[-400:])
        check("the WOULD run line names the wiki folder",
              f"WOULD run: qmd collection add {_wiki(box)}" in p.stdout.splitlines(), p.stdout[-600:])
        check("no qmd call is logged", _calls(log) == [], _calls(log))
        check("search_index: not registered, no command",
              summary.get("search_index") == {"registered": False, "reason": "dry run", "fix": None},
              summary.get("search_index"))


def test_phase_b_adds_each_kind_of_wiki_with_one_qmd_call():
    for kind, in_project in (("vault notebook", False), ("in-project wiki", True)):
        with tempfile.TemporaryDirectory() as t:
            box = Path(t).resolve()
            exe, log = logging_qmd(box)
            p, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe)}, in_project=in_project)
            check(f"{kind}: exit 0", p.returncode == 0, p.stderr[-400:])
            check(f"{kind}: one call, the add of its wiki folder, so no update or embed",
                  _calls(log) == [f"collection add {_wiki(box, in_project)}"], _calls(log))
            si = summary.get("search_index") or {}
            check(f"{kind}: registered, no command", (si.get("registered"), si.get("fix")) == (True, None), si)
            steps = summary.get("next_steps", [])
            check(f"{kind}: next_steps has no add command",
                  bool(steps) and not any("collection add" in s for s in steps), steps)


def test_successful_run_output_matches_the_values_from_before_the_add():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        exe, _ = logging_qmd(box)
        p, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe)})
        target, notebook = box / "work" / NAME, box / "vault" / "notebooks" / NAME
        toolset = (box / "vault" / "notebooks" / "global-toolset").as_posix()
        fields = ["status", "phase", "tool", "project_name", "project_type", "target_folder", "llm_wiki_root",
                  "wiki_folders", "project_folder", "research_folder", "feeds_file", "skills_install",
                  "global_tooling", "global_tooling_installed_now", "drive_enabled", "drive_subfolder",
                  "git_hooks", "needs_restart", "next_steps", "help_anytime"]
        got = [k for k in summary if k != "search_index"]
        check("the fields from before the add, in order", got == fields, got)
        check("the summary also has search_index", "search_index" in summary, list(summary))
        steps = [
            f"cd {target}",
            "Start Claude Code: `claude`",
            f"Read `{notebook / 'README.md'}` (wiki overview) + `{toolset}/how-to/llm-wiki/commands.md` "
            "(command reference, in the global toolset)",
            f"TRUSTED SOURCES: list the blogs, channels and repos you trust in `{notebook / '_config' / 'feeds.md'}` "
            "(or ask the agent to add them); `/wiki-discover` searches them for new material",
            "INGEST research: `/wiki-update <url>` ad-hoc, OR drop links into Drive (__FOR CLAUDE/<project-slug>/) "
            "and run `/wiki-cycle` to discover → ingest → lint → promote",
            "Source tiers (research): T1 peer-reviewed/primary, T2 vendor/official, T3 expert, T4 community. "
            "Both-sides-stay: never delete contradictory entries, cross-link them",
            "CAPTURE project knowledge: as you code/decide/debug, the agent files durable items (decisions, "
            "components, patterns, gotchas) to `_inbox/proposed/` (beside `wiki/`) inline; run `/wrap-up` at "
            "session-end to catch the rest",
            "Promote: `/wiki-promote --review` accepts/rejects proposed entries (research → research/, project "
            "knowledge → project/)",
            "Search: `/wiki-search \"<query>\"` (hybrid BM25 + vector + LLM rerank)",
            "Ask the agent in plain English anytime — 'what commands do I have', 'how do I X', 'show me the wiki'",
        ]
        check("next_steps as before the add", summary.get("next_steps") == steps, summary.get("next_steps"))
        registry = box / "vault" / "linked-notebooks.json"
        entry = json.loads(registry.read_text(encoding="utf-8"))["notebooks"]
        check("the registry entry as before the add",
              entry == {NAME: {"root": f"notebooks/{NAME}", "confirm_before_create": True,
                               "confirm_before_promote": True, "project_root": f"../work/{NAME}"}}, entry)
        cfg = json.loads((target / ".claude" / "wiki-config.json").read_text(encoding="utf-8"))
        cfg = {k: v for k, v in cfg.items() if k not in ("install_version", "last_phase_b")}
        claude = box / "home" / ".claude"
        check("the project config as before the add, date stamps aside", cfg == {
            "tool": "claude-code", "project_name": NAME, "notebook": NAME, "registry": registry.as_posix(),
            "project_description": f"Wiki for {NAME}", "skills_install": "global",
            "wiki_folders": {"project": "stubs", "research": "stubs"},
            "scripts_installed_at": str(claude / "wiki-scripts"), "skills_installed_at": str(claude / "skills"),
            "bootstrap_source": str(ROOT),
            "drive": {"enabled": False, "parent_folder": "__FOR CLAUDE", "subfolder": None}}, cfg)


def _check_left_done(label: str, box: Path, p, summary: dict) -> str:
    """The checks every failed add shares: the scaffold is done, the reason is warned, the command is left to run.
    Returns the reason."""
    fix = f'qmd collection add "{_wiki(box)}"'
    si = summary.get("search_index") or {}
    reason = si.get("reason") or ""
    check(f"{label}: exit 0", p.returncode == 0, p.stderr[-400:])
    registry = json.loads((box / "vault" / "linked-notebooks.json").read_text(encoding="utf-8"))
    check(f"{label}: the config and the registry entry are written",
          (box / "work" / NAME / ".claude" / "wiki-config.json").is_file() and NAME in registry["notebooks"], registry)
    check(f"{label}: not registered, the command in fix", (si.get("registered"), si.get("fix")) == (False, fix), si)
    warned = [ln for ln in p.stderr.splitlines() if ln.startswith("[new-wiki] !") and "search index" in ln]
    check(f"{label}: a warning gives the reason",
          bool(reason) and bool(warned) and reason.splitlines()[0] in warned[0], (reason, p.stderr[-600:]))
    check(f"{label}: the command is the last line of next_steps", summary.get("next_steps", [""])[-1:] == [fix],
          summary.get("next_steps"))
    return reason


def test_qmd_exit_with_another_message_leaves_the_scaffold_done():
    long = "Error: the index is locked " + "x" * 300
    for label, to_stderr in (("on stderr", True), ("on stdout only", False)):
        with tempfile.TemporaryDirectory() as t:
            box = Path(t).resolve()
            exe, _ = logging_qmd(box, output=long + "\n", code=1, to_stderr=to_stderr)
            reason = _check_left_done(label, box, *_phase_b(box, {"WIKI_QMD_BIN": str(exe)}))
            check(f"{label}: the reason is qmd's first 200 characters", reason == long[:200], reason)


def test_no_qmd_on_path_gives_the_install_command_as_reason():
    path = os.pathsep.join(d for d in os.environ.get("PATH", "").split(os.pathsep)
                           if d and not shutil.which("qmd", path=d))
    if shutil.which("qmd", path=path):
        raise RuntimeError("a qmd is still on the filtered PATH, so Phase B is not started")
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        reason = _check_left_done("no qmd", box, *_phase_b(box, {"PATH": path}))
        check("the reason names the install command", "npm i -g @tobilu/qmd" in reason, reason)


def test_missing_qmd_program_is_named_in_the_reason():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        missing = str(box / "no-such-qmd")
        reason = _check_left_done("missing file", box, *_phase_b(box, {"WIKI_QMD_BIN": missing}))
        check("the reason names the program", missing in reason, reason)


def test_already_exists_for_another_folder_is_not_registered():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        message = f"Collection '{_wiki(box)}-old' already exists.\nUse a different name with --name <name>\n"
        exe, _ = logging_qmd(box, output=message, code=1, to_stderr=True)
        reason = _check_left_done("another folder", box, *_phase_b(box, {"WIKI_QMD_BIN": str(exe)}))
        check("the reason is qmd's message", "already exists" in reason, reason)


def test_failed_run_keeps_the_other_summary_fields():
    got = []
    for code in (0, 1):
        with tempfile.TemporaryDirectory() as t:
            box = Path(t).resolve()
            exe, _ = logging_qmd(box, output="Error: no\n", code=code, to_stderr=True)
            _, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe)})
            fix = f'qmd collection add "{_wiki(box)}"'
            text = json.dumps([summary, fix])
            for form in (json.dumps(str(box))[1:-1], box.as_posix()):
                text = text.replace(form, "<box>")
            got.append(json.loads(text))
    (ok, _), (failed, fix) = got
    ok.pop("search_index", None)
    failed.pop("search_index", None)
    steps = ok.pop("next_steps", []), failed.pop("next_steps", [])
    check("the same fields and values", bool(ok) and ok == failed, (ok, failed))
    check("the same next_steps, with the command added last", bool(steps[0]) and steps[1] == steps[0] + [fix], steps)


def test_the_index_name_is_passed_to_qmd():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        exe, log = logging_qmd(box, output="Error: no\n", code=1, to_stderr=True)
        p, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe), "WIKI_QMD_INDEX": "myidx"})
        check("exit 0", p.returncode == 0, p.stderr[-400:])
        check("the logged call carries the index", _calls(log) == [f"--index myidx collection add {_wiki(box)}"],
              _calls(log))
        fix = f'qmd --index myidx collection add "{_wiki(box)}"'
        check("the command from next_steps carries the same index and folder",
              summary.get("next_steps", [""])[-1:] == [fix], summary.get("next_steps"))


def test_already_exists_for_this_wiki_folder_counts_as_registered():
    with tempfile.TemporaryDirectory() as t:
        box = Path(t).resolve()
        message = f"Collection '{_wiki(box)}' already exists.\nUse a different name with --name <name>\n"
        exe, _ = logging_qmd(box, output=message, code=1, to_stderr=True)
        p, summary = _phase_b(box, {"WIKI_QMD_BIN": str(exe)})
        check("exit 0", p.returncode == 0, p.stderr[-400:])
        si = summary.get("search_index") or {}
        check("registered, no command", (si.get("registered"), si.get("fix")) == (True, None), si)
        steps = summary.get("next_steps", [])
        check("next_steps has no add command", bool(steps) and not any("collection add" in s for s in steps), steps)


def _run(fn):
    """Run one test function; every check it records is named after it, and a crash is a failed check, not the end."""
    first = len(results)
    try:
        fn()
    except Exception as e:  # a crash is a failed check named after the test, not the end of the file
        check(f"raised {type(e).__name__}: {e}", False)
    results[first:] = [(ok, f"{fn.__name__}: {name}") for ok, name in results[first:]]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a failed check's detail can hold any character
    for _name in sys.argv[1:] or [n for n in list(globals()) if n.startswith("test_")]:
        _run(globals()[_name])
    failed = [n for ok, n in results if not ok]
    for ok, n in results:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    sys.exit(1 if failed else 0)
