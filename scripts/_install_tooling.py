#!/usr/bin/env python3
"""_install_tooling.py — shared global tooling-install logic for the LLM-wiki
framework.

Single source of truth for: the script + skill manifests, bootstrap-source
discovery, and the copy/install loop (built on the install-skill.py per-skill
primitive). Imported by BOTH:

  - wiki-upgrade.py   — the standalone "refresh global tooling from master" command
  - new-wiki.py       — project bootstrap (also lays down the global tooling)

Keeping this here means the manifests and the install loop are defined ONCE.
This module is claude-code-focused for the global install; Cursor's rule-based
install stays in new-wiki.py (_phase_tooling_cursor) but reuses these manifests.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import traceback
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import TypedDict

# ---------- Global install targets (claude-code) ----------
CC_GLOBAL_DIR = Path.home() / ".claude"
CC_GLOBAL_SKILLS_DIR = CC_GLOBAL_DIR / "skills"
CC_GLOBAL_WIKI_SCRIPTS_DIR = CC_GLOBAL_DIR / "wiki-scripts"
CC_GLOBAL_AGENTS_DIR = CC_GLOBAL_DIR / "agents"
CC_GLOBAL_CONFIG_PATH = CC_GLOBAL_DIR / "wiki-config.json"
CC_GLOBAL_SETTINGS_PATH = CC_GLOBAL_DIR / "settings.json"

# The SessionStart hook that loads a wiki project's resume files (2026-09-14).
SESSION_HOOK_SCRIPT = "wiki-session-start.py"
SESSION_HOOK_MATCHER = "startup|clear"
SESSION_HOOK_TIMEOUT = 30  # seconds

# The read guard (2026-09-18): refuses a partial read of a document before it runs
# and, at the end of each turn, blocks a stop while a document read in this turn
# has lines not read. One script, three events.
READ_GUARD_SCRIPT = "read-guard.py"
READ_GUARD_EVENTS = {"PreToolUse": "Read|Bash|PowerShell", "Stop": None, "SubagentStop": None}
READ_GUARD_TIMEOUT = 30  # seconds

# The agent guard (2026-10-14, task #145): holds a named subagent (wiki-ingester) to the commands
# its job needs, by the `agent_type` Claude Code sends with a subagent's tool calls.
AGENT_GUARD_SCRIPT = "agent-guard.py"
AGENT_GUARD_EVENTS = {"PreToolUse": "Bash|PowerShell"}
AGENT_GUARD_TIMEOUT = 15  # seconds

# ---------- Manifests (single source of truth) ----------
# User-invokable scripts that travel to every install.
TRAVEL_SCRIPTS = [
    "new-wiki.py",
    "agent-guard.py",  # PreToolUse hook: an ingest worker may not write to git or reach the network on its own (task #145, 2026-10-14)
    "read-guard.py",  # PreToolUse/Stop/SubagentStop hook: documents are read whole (2026-09-18)
    "wiki-feeds.py",  # /wiki-discover reads trusted sources by feed: new items only, seen state per notebook (task #97, 2026-10-11)
    "wiki-fetch-drive-folder.py",
    "wiki-fetch-gmail.py",  # the cycle's email step: a Gmail label's links as reviewed candidates (2026-10-03)
    "wiki-fetch-page.py",  # JavaScript-rendered pages in headless Chromium on this machine; replaced the container's node fetcher (2026-10-05)
    "wiki-fetch-pdf.py",
    "wiki-fetch-repo.py",  # a whole GitHub repo's prose as one raw, at a recorded commit (task #107, 2026-10-12)
    "wiki-fetch-tweet.js",  # X posts (node, no login); the skills always ran it from here, the list missed it (found 2026-10-05)
    "wiki-fetch-youtube.py",
    "wiki-index.py",
    "wiki-index-per-folder.py",
    "wiki-lint-mechanical.py",
    "wiki-fix-links.py",
    "wiki-dequeue.py",
    "wiki-list-add.py",
    "wiki-list-process.py",
    "wiki-list-render.py",
    "wiki-map-compile.py",
    "wiki-promote.py",
    "wiki-raw-parts.py",  # splits a raw too big for one reader into heading-aligned parts with a coverage-checked index (task #163 A, 2026-10-17)
    "wiki-qmd-query.py",  # full qmd search behind three GPU slots (two before qmd 2.8.3), no keyword fallback, per-call wait/run log (2026-09-13); keyword-only on a machine with no GPU (search_mode, 2026-10-02)
    "wiki-reciprocate-backlinks.py",
    "wiki-rollback.py",
    "wiki-search-rerank.py",  # truth-status bucket sort over qmd JSON (search spec surface 1); shipped 2026-09-08
    "wiki-session-start.py",  # SessionStart hook: prints the project's resume files, silent elsewhere (2026-09-14)
    "wiki-transcribe.py",  # local Whisper speech-to-text for media without captions: reels, podcasts (2026-10-05)
    "wiki-tasks.py",  # the task cards in wiki/tasks/ (+ tasks/ORDER.md), behind /task-list (cards-only since 2026-10-12)
    "wiki-cycle-scope.py",  # what /wiki-cycle's semantic lint, claims and checker read (2026-09-24)
    "wiki-review-page.py",  # /wiki-cycle's ingest review page, built from the run's data file and the toolset's local/ templates (task #290)
    "wiki-link-gaps.py",  # /wiki-lint --full's link-gap pass: a review sheet of Related-link candidates, apply ticked ones (task #201, 2026-10-23)
    "wiki-claims-corroborate.py",  # /wiki-claims: score claims by independent agreeing sources, tier-weighted (2026-10-13, task #110)
    "wiki-triage.py",  # intake buckets + routing pending tickets, behind /wiki-triage (2026-09-24)
    "wiki-update.py",
    "wiki-upgrade.py",
    "wiki-verify.py",
]

# Skill directories that travel to every install.
TRAVEL_SKILLS = [
    "new-wiki", "wrap-up", "task-list",
    "wiki", "wiki-update", "wiki-search", "wiki-cycle",
    "wiki-discover", "wiki-list", "wiki-triage", "wiki-claims", "wiki-refresh",
    "wiki-report", "wiki-lint", "wiki-promote",
    "wiki-rollback", "wiki-verify",
    "dream",  # rereads the project's journals for what they teach, a sweep or a topic (2026-10-15, task #148)
    # the skill-suggestions loop, moved from agent-builder's library 2026-09-30 (each carries its own scripts/)
    "writing-skill-suggestions", "improving-skills-from-suggestions",
]

# Agent definitions that travel to every claude-code install (→ ~/.claude/agents/).
# Each entry is a folder under the package's agents/ dir containing AGENT.md
# (installed renamed to <name>.md) plus sidecar files (<name>-reading-list.json,
# <name>-config.json — copied as-is if present). evals/ stays gold-only.
TRAVEL_AGENTS = [
    "wiki-ingester",
    "wiki-checker",  # read-only second reader of a staged entry against its raw (2026-09-24, task #42 C3)
]

# Helper scripts copied alongside TRAVEL_SCRIPTS in a tooling install (not
# user-invoked; imported/called by the tooling). Copied only if present.
TOOLING_HELPER_SCRIPTS = ["install-skill.py", "_atomic_io.py", "_wiki_config.py", "_entry_checks.py", "_install_tooling.py",
                          "_markdown.py", "_raw_dedup.py", "_pdf_match.py", "_task_cards.py", "_source_identity.py", "_feeds.py",
                          "_run_state.py", "_cycle_common.py", "_repo_raw.py", "_tier_rubric.py"]

# Shared helper modules imported by the travel scripts — MUST ship anywhere the
# scripts run (both global tooling install and per-project Phase B).
SHARED_HELPER_SCRIPTS = ["_atomic_io.py", "_wiki_config.py", "_entry_checks.py", "_install_tooling.py", "_markdown.py",
                         "_raw_dedup.py", "_pdf_match.py", "_task_cards.py", "_source_identity.py", "_feeds.py",
                         "_run_state.py", "_cycle_common.py", "_repo_raw.py", "_tier_rubric.py"]

# The scripts' own uv environment (task #71, 2026-10-04): these three files, at the package root, are copied
# beside the scripts and `uv sync --locked` builds `.venv` there. Every script then runs as
# `uv run --project <scripts dir> python <scripts dir>/<x>.py`; the hooks call that environment's python by path.
ENV_FILES = ["pyproject.toml", "uv.lock", ".python-version"]
UV_INSTALL_HINT = {
    "win32": 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
    "other": "curl -LsSf https://astral.sh/uv/install.sh | sh",
}


sys.path.insert(0, str(Path(__file__).resolve().parent))
from _wiki_config import (  # noqa: E402
    TOOLSET_FRAMEWORK_DOCS, TOOLSET_LOCAL_DIR, TOOLSET_NAME, TOOLSET_OLD_FRAMEWORK_DOCS, fill_placeholders,
    toolset_location)

# ---------- The global toolset (task #25, 2026-10-04) ----------
# One notebook holds every global tooling doc once: the llm-wiki pack's usage pages at how-to/llm-wiki/
# (agent-builder's installer writes its own packs beside it), the how-to root marker, and the six
# framework-contract docs at wiki/best-practices/framework/, and the README that starts wiki/best-practices/local/
# (the user's own files there are never touched). No project wiki carries a copy.
# A global install creates, registers and refreshes it; `new-wiki.py --phase docs` refreshes only it.
TOOLSET_PACK = Path("how-to") / "llm-wiki"

# The four files the install creates in the toolset's local/ folder and then respects: their gold copies
# are in seed/best-practices-local/. They are not in toolset_files(), which the install replaces on every refresh.
SEEDED_FILE_NAMES = ("colours.md", "review-page.html", "ingest-review.md", "overnight-review.md")


def toolset_files(pkg: Path) -> dict:
    """{path inside the toolset: source file in the package} for every file this pack keeps there."""
    pkg = Path(pkg)
    files = {Path("README.md"): pkg / "seed" / "global-toolset-README.md",
             Path("how-to") / "_FRAMEWORK_MANAGED.md": pkg / "seed" / "how-to" / "_FRAMEWORK_MANAGED.md"}
    for page in sorted((pkg / "wiki-seed").glob("*.md")):
        files[TOOLSET_PACK / page.name] = page
    for kind, main_file in (("skills", "SKILL.md"), ("agents", "AGENT.md")):
        for art in sorted((pkg / kind).iterdir()) if (pkg / kind).is_dir() else []:
            if (art / main_file).is_file():
                for page in sorted((art / "wiki-seed").glob("*.md")):
                    files[TOOLSET_PACK / kind / page.name] = page
    for doc in sorted((pkg / "framework-docs").glob("*.md")):
        files[TOOLSET_FRAMEWORK_DOCS / doc.name] = doc
    files[TOOLSET_LOCAL_DIR / "README.md"] = pkg / "seed" / "best-practices-local" / "README.md"
    return files


def toolset_seeded_files(pkg: Path) -> dict:
    """{path in the toolset: gold source in the package} for each seeded file the package has. Created when
    missing; a copy that is still an older shipped version is replaced (see toolset_status), an edited one never."""
    gold = Path(pkg) / "seed" / "best-practices-local"
    return {TOOLSET_LOCAL_DIR / name: gold / name for name in SEEDED_FILE_NAMES if (gold / name).is_file()}


def _text_fingerprint(path: Path) -> str:
    """sha256 of the file's bytes with CRLF replaced by LF: git converts line endings on checkout in either repo,
    so the same text must give one value on either (the raw-bytes ``_sha256`` cannot)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _same_text(a: Path, b: Path) -> bool:
    """The one rule for "equal ignoring line endings": two files with one _text_fingerprint."""
    return _text_fingerprint(a) == _text_fingerprint(b)


def shipped_copy_name(name: str) -> str:
    """The name the shipped copy of an edited seeded file is saved under, beside it: colours.md -> colours.shipped.md."""
    return f"{Path(name).stem}.shipped{Path(name).suffix}"


def _complete_toolset(toolset: dict) -> dict:
    """The toolset dict with the keys an older one lacks (``seed``, ``kept``, ``problems``) empty, so a caller reads
    every list of ToolsetStatus by key. The one place an older dict is tolerated."""
    return {"seed": [], "kept": [], "problems": [], **toolset}


def edited_kept_lines(kept: list) -> list:
    """One `edited, kept: <file>` line for each edited seeded file."""
    return [f"  edited, kept: {Path(rel).name}" for rel in kept]


def problem_lines(problems: list) -> list:
    """One `PROBLEM:` line for each problem with the package's shipped-versions.json."""
    return [f"  PROBLEM: {problem}" for problem in problems]


def edited_file_notes(toolset: dict) -> list:
    """The lines a toolset dict prints about the seeded files: an `edited, kept:` line for each edited file, then the
    three choices of each, then a `PROBLEM:` line for each problem with the package's list. The status view, which
    offers no choices, joins edited_kept_lines and problem_lines itself."""
    toolset = _complete_toolset(toolset)
    return (edited_kept_lines(toolset["kept"]) + edited_file_choices(toolset["kept"], toolset["problems"])
            + problem_lines(toolset["problems"]))


def edited_file_choices(kept: list, problems: list) -> list:
    """The lines that offer, for each edited seeded file in ``kept``, its three choices with the command of each. Printed,
    never asked: the install reads no input. Nothing is offered while ``problems`` is non-empty, since ``kept`` is then
    only a guess (a broken shipped-versions.json matches no older version)."""
    if problems:
        return []
    lines = []
    for rel in kept:
        name = Path(rel).name
        lines += [f"  {name}: you edited it, so the refresh left it as it is. Choose one:",
                  f"    1. overwrite it with the shipped copy (yours is saved as {name}.bak): "
                  f"new-wiki.py --phase docs --overwrite-local {name}",
                  f"    2. save the shipped copy beside it as {shipped_copy_name(name)}: "
                  f"new-wiki.py --phase docs --save-shipped {name}",
                  "    3. ignore it: do nothing, and your copy stays as it is"]
    return lines


def overwrite_seeded_file(gold: Path, dst: Path) -> None:
    """Write the gold copy over ``dst``, the user's file saved as <dst>.bak first when there is one. Each write is one
    atomic_write_bytes (a temp file beside the target, then one os.replace), so ``dst`` is never left truncated: when a
    write raises OSError ``dst`` is as it was, and the .bak made for this call is removed again (it would only duplicate
    the untouched file). The caller checks for anything a failed cleanup left behind."""
    from _atomic_io import atomic_write_bytes  # beside this file, on sys.path from the insert at the top

    dst = Path(dst)
    new = Path(gold).read_bytes()
    bak = dst.with_name(dst.name + ".bak")
    saved = dst.is_file()
    if saved:
        atomic_write_bytes(bak, dst.read_bytes())
    try:
        atomic_write_bytes(dst, new)
    except OSError:
        if saved:
            try:
                bak.unlink()
            except OSError:
                pass  # the caller names it: the .bak still holds the user's bytes
        raise


def save_shipped_copy(gold: Path, dst: Path) -> None:
    """Write the gold copy beside ``dst`` as <stem>.shipped<ext>, through one atomic_write_bytes; ``dst`` is not read or
    changed. The caller refuses when the shipped copy exists."""
    from _atomic_io import atomic_write_bytes  # as in overwrite_seeded_file

    dst = Path(dst)
    atomic_write_bytes(dst.with_name(shipped_copy_name(dst.name)), Path(gold).read_bytes())


SHIPPED_VERSIONS_REL = Path("seed") / "best-practices-local" / "shipped-versions.json"
_FINGERPRINT = re.compile(r"[0-9a-f]{64}")


def _shipped_versions(pkg: Path) -> tuple[dict[str, list[str]], str | None]:
    """(versions, problem) from seed/best-practices-local/shipped-versions.json: versions is {file name: [fingerprints
    of every version shipped]}, problem is None. A missing, unreadable, invalid or wrong-shape list (not an object of
    file name -> list of 64-hex strings) gives ({}, <what is wrong>): nothing matches, so every differing copy is kept."""
    where = SHIPPED_VERSIONS_REL.as_posix()
    try:
        data = json.loads((Path(pkg) / SHIPPED_VERSIONS_REL).read_text(encoding="utf-8"))
    except OSError as e:
        return {}, f"{where}: cannot be read ({type(e).__name__})"
    except (ValueError, RecursionError) as e:  # RecursionError: a list nested thousands deep
        return {}, f"{where}: is not valid JSON ({e})"
    if not (isinstance(data, dict) and all(isinstance(v, list) and all(isinstance(f, str) and _FINGERPRINT.fullmatch(f)
                                                                       for f in v) for v in data.values())):
        return {}, f"{where}: has the wrong shape (an object of file name -> list of 64-hex fingerprints)"
    return data, None


def undocumented_artifacts(pkg: Path) -> list:
    """Every shipped skill or agent with no wiki-seed page: it would be installed undocumented."""
    out = []
    for kind, main_file in (("skill", "SKILL.md"), ("agent", "AGENT.md")):
        folder = Path(pkg) / f"{kind}s"
        for art in sorted(folder.iterdir()) if folder.is_dir() else []:
            if (art / main_file).is_file() and not any((art / "wiki-seed").glob("*.md")):
                out.append(f"{kind} {art.name}")
    return out


class ToolsetStatus(TypedDict):
    """What toolset_status returns: every key is always there."""
    root: str
    state: str
    add: list[str]
    replace: list[str]
    remove: list[str]
    seed: list[str]
    kept: list[str]
    problems: list[str]


class FailedOp(TypedDict):
    """One file operation of a refresh that raised OSError (or the package's broken shipped-versions.json)."""
    path: str
    reason: str


class ToolsetRefresh(ToolsetStatus, total=False):
    """What seed_toolset returns: the status it acted on, plus ``registered`` and, on a real run, ``failed``."""
    registered: str
    failed: list[FailedOp]


def toolset_status(pkg: Path, root: Path) -> ToolsetStatus:
    """What a refresh of the toolset at ``root`` would do: files to add, to replace (content differs, or a seeded file
    that is still an older shipped version), and pages that no longer ship (to remove: this pack's skill, agent and
    top-level pages, and the old framework docs' folder). Beside them, for the seeded files of local/: ``seed`` (to
    create), ``kept`` (the user's edited copies, left as they are and only named) and ``problems`` (a broken
    shipped-versions.json). Read-only."""
    root = Path(root)
    files = {rel: src for rel, src in toolset_files(pkg).items() if src.is_file()}  # what the package has
    add, replace = [], []
    for rel, src in files.items():
        dst = root / rel
        if not dst.is_file():
            add.append(rel.as_posix())
        elif not _same_text(dst, src):
            replace.append(rel.as_posix())  # line endings ignored: git converts them on checkout in either repo
    seed, kept = [], []
    seeded = toolset_seeded_files(pkg)
    shipped, problem = _shipped_versions(pkg) if seeded else ({}, None)  # no seeded gold, no list needed
    for rel, src in seeded.items():
        if not (root / rel).is_file():
            seed.append(rel.as_posix())
            continue
        if _same_text(root / rel, src):
            continue
        if _text_fingerprint(root / rel) in shipped.get(rel.name, []):
            replace.append(rel.as_posix())  # an older version we shipped, untouched: the gold replaces it
        else:
            kept.append(rel.as_posix())  # the user's own version: never written, only named
    remove = []
    for sub in ("", "skills", "agents"):  # "": the pack's own top-level pages (task #180, 2026-10-22)
        folder = root / TOOLSET_PACK / sub
        remove += [(TOOLSET_PACK / sub / p.name).as_posix() for p in sorted(folder.glob("*.md"))
                   if TOOLSET_PACK / sub / p.name not in files] if folder.is_dir() else []
    old_docs = root / TOOLSET_OLD_FRAMEWORK_DOCS  # the docs' place before task 243: every .md left there goes
    if old_docs.is_dir():
        remove += [(TOOLSET_OLD_FRAMEWORK_DOCS / p.name).as_posix() for p in sorted(old_docs.glob("*.md"))]
    state = "missing" if not root.is_dir() else ("stale" if add or replace or remove or seed else "current")
    if not files:  # nothing to compare against is not "current" (task #133)
        state = "not-checked"
    return {"root": root.as_posix(), "state": state, "add": add, "replace": replace, "remove": remove,
            "seed": seed, "kept": kept, "problems": [problem] if problem else []}


def _register_toolset(reg_path: Path, root: Path, dry_run: bool) -> str:
    """Add the toolset's entry to the registry (root relative to it, like every entry). Read-modify-write."""
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    notebooks = data.setdefault("notebooks", {}) if "notebooks" in data else data
    try:
        value = Path(os.path.relpath(root, reg_path.parent)).as_posix()
    except ValueError:  # another drive on Windows
        value = root.as_posix()
    notebooks[TOOLSET_NAME] = {"root": value}
    if not dry_run:
        from _atomic_io import atomic_write_text
        atomic_write_text(reg_path, json.dumps(data, indent=2) + "\n")  # ASCII escapes, as the file is kept
    return value


def _guarded(op, path, failed: list[FailedOp]) -> bool:
    """Run one file operation; an OSError is recorded in ``failed`` as {path, reason} and False returned,
    so one held or unwritable file never stops the rest of a refresh (task 243)."""
    try:
        op()
        return True
    except OSError as e:
        failed.append({"path": Path(path).as_posix(), "reason": f"{type(e).__name__}: {e}"})
        return False


def seed_toolset(pkg: Path, dry_run: bool = False, config_path=None) -> ToolsetRefresh:
    """Create (and register) the global toolset if it is not there yet, then make this pack's files in it
    match the package: add, replace, and remove the pages of skills or agents that no longer ship, and the
    framework docs' old copy (its emptied folder too); create the seeded review-page files of local/ when missing
    (or replace one that is still an older shipped version), leaving an edited one as it is. Another pack's folder under how-to/ is never touched.
    Returns the status it acted on, with ``registered`` and, on a real run, ``failed``: the {path, reason} of
    every file operation that raised OSError, and the broken shipped-versions.json when the package's list has a
    problem (the rest of the refresh still ran; ``failed`` never feeds state)."""
    root, reg_path, registered = toolset_location(config_path)
    status = toolset_status(pkg, root)
    status["registered"] = "already" if registered else "no registry"
    if reg_path and not registered:
        status["registered"] = ("would add " if dry_run else "added ") + _register_toolset(reg_path, root, dry_run)
    if dry_run:
        return status
    files = {**toolset_files(pkg), **toolset_seeded_files(pkg)}  # the gold of a seeded file is replaced like any other
    failed: list[FailedOp] = []
    for rel in status["add"] + status["replace"] + status["seed"]:
        dst = root / rel
        if _guarded(partial(dst.parent.mkdir, parents=True, exist_ok=True), dst, failed):
            _guarded(partial(shutil.copyfile, files[Path(rel)], dst), dst, failed)
    for rel in status["remove"]:
        _guarded((root / rel).unlink, root / rel, failed)
    old_docs = root / TOOLSET_OLD_FRAMEWORK_DOCS  # only an emptied folder goes, never a parent
    if old_docs.is_dir() and not any(old_docs.iterdir()):
        _guarded(old_docs.rmdir, old_docs, failed)
    for problem in status["problems"]:  # a broken checkout is a failure of the refresh, though the rest of it ran
        failed.append({"path": (Path(pkg) / SHIPPED_VERSIONS_REL).as_posix(), "reason": problem})
    status["failed"] = failed
    return status


def uv_install_command() -> str:
    """The official one-line uv installer for this platform (https://docs.astral.sh/uv/)."""
    return UV_INSTALL_HINT["win32" if sys.platform == "win32" else "other"]


def find_uv():
    """The uv executable's path, or None. Also looks in uv's default install folder, which a shell opened
    before uv was installed does not yet have on PATH."""
    found = shutil.which("uv")
    if found:
        return found
    for folder in (Path.home() / ".local" / "bin", Path.home() / ".cargo" / "bin"):
        exe = folder / ("uv.exe" if sys.platform == "win32" else "uv")
        if exe.is_file():
            return str(exe)
    return None


def env_python(scripts_dir) -> Path:
    """The python of the environment built beside the scripts."""
    venv = Path(scripts_dir) / ".venv"
    return venv / "Scripts" / "python.exe" if sys.platform == "win32" else venv / "bin" / "python"


def env_extras() -> list[str]:
    """The environment's optional extras for this machine: `gpu` (CUDA libraries for local Whisper, ~1 GB)
    only where an NVIDIA GPU answers `nvidia-smi`; nowhere else is the download wasted (2026-10-05)."""
    smi = shutil.which("nvidia-smi")
    if not smi:
        return []
    try:
        ok = subprocess.run([smi, "-L"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    return ["gpu"] if ok else []


def _extra_args(extras) -> list[str]:
    return [a for e in extras for a in ("--extra", e)]


class UvMissing(FileNotFoundError):
    """uv is not installed: the scripts' environment cannot be built. A FileNotFoundError, so every caller
    that already reports a missing source before anything is written reports this the same way."""


def build_tooling_env(pkg: Path, scripts_dest: Path, dry_run: bool = False, extras=None) -> str:
    """Copy ENV_FILES from the package root beside the scripts and build the environment there with
    `uv sync --locked` (plus this machine's extras, env_extras()). Raises UvMissing when uv is absent,
    RuntimeError when the sync fails. Returns the line the summary prints."""
    pkg, scripts_dest = Path(pkg), Path(scripts_dest)
    extras = env_extras() if extras is None else list(extras)
    with_extras = f" --extra {' --extra '.join(extras)}" if extras else ""
    missing = [n for n in ENV_FILES if not (pkg / n).is_file()]
    if missing:
        raise FileNotFoundError(f"environment files missing from the package root {pkg}: {', '.join(missing)}")
    uv = find_uv()
    if not uv:
        raise UvMissing(f"uv is not installed, so the scripts' environment cannot be built. "
                        f"Install it ({uv_install_command()}), open a new terminal, and run the install again.")
    if dry_run:
        for n in ENV_FILES:
            print(f"  WOULD copy {pkg / n} -> {scripts_dest / n}")
        print(f"  WOULD run {uv} sync --locked{with_extras} --project {scripts_dest.as_posix()}")
        return f"would be built with uv sync --locked{with_extras} → {env_python(scripts_dest).as_posix()}"
    scripts_dest.mkdir(parents=True, exist_ok=True)
    for n in ENV_FILES:
        shutil.copy2(pkg / n, scripts_dest / n)
    result = subprocess.run([uv, "sync", "--locked", "--quiet", *_extra_args(extras), "--project", str(scripts_dest)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError(f"uv sync --locked failed in {scripts_dest} (exit {result.returncode}): "
                           f"{(result.stderr or result.stdout).strip()}")
    return f"built with uv sync --locked{with_extras} → {env_python(scripts_dest).as_posix()}"


def install_page_browser(scripts_dest: Path, dry_run: bool = False) -> str:
    """Playwright's Chromium for wiki-fetch-page.py (2026-10-05; the fetcher used to live in a Docker
    container). Idempotent: an installed browser is not downloaded again. A failure is reported, never
    raised: only the page fetcher needs it, and it names the same command when Chromium is missing."""
    uv = find_uv()
    cmd = [uv or "uv", "run", "--project", str(scripts_dest), "python", "-m", "playwright", "install", "chromium"]
    if dry_run:
        print(f"  WOULD run {' '.join(cmd)}")
        return "would install Chromium for the page fetcher"
    if not uv:
        return "skipped: uv not found"
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        return f"FAILED ({e}); run: {' '.join(cmd)}"
    if r.returncode != 0:
        tail = " ".join((r.stderr or r.stdout).split())[-200:]
        return f"FAILED (exit {r.returncode}: {tail}); run: {' '.join(cmd)}"
    return "Chromium for the page fetcher: installed"


def tooling_env_status(pkg: Path, scripts_dest: Path, extras=None) -> str:
    """current | stale | missing | uv-missing: whether the environment beside the scripts exists, carries the
    package's ENV_FILES, and matches its lock with this machine's extras (`uv sync --locked --check`). Read-only."""
    extras = env_extras() if extras is None else list(extras)
    pkg, scripts_dest = Path(pkg), Path(scripts_dest)
    if not env_python(scripts_dest).is_file() or not all((scripts_dest / n).is_file() for n in ENV_FILES):
        return "missing"
    if any((pkg / n).is_file() and (pkg / n).read_bytes() != (scripts_dest / n).read_bytes() for n in ENV_FILES):
        return "stale"
    uv = find_uv()
    if not uv:
        return "uv-missing"
    check = subprocess.run([uv, "sync", "--locked", "--check", "--quiet", *_extra_args(extras),
                            "--project", str(scripts_dest)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    return "current" if check.returncode == 0 else "stale"


def scripts_run(scripts_dest: Path) -> str:
    """"ok", or why not: the installed scripts' own python imports the two modules every script uses, from
    the scripts folder. A file compare says the copies match; only a run says they work (task #133)."""
    py = env_python(scripts_dest)
    if not py.is_file():
        return f"no python at {py}"
    try:
        p = subprocess.run([str(py), "-c", "import _wiki_config, _entry_checks"], cwd=str(scripts_dest),
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"could not run: {e}"
    return "ok" if p.returncode == 0 else (p.stderr.strip().splitlines() or ["exit %d" % p.returncode])[-1][:200]


def run_command(scripts_dir, script_name: str) -> str:
    """How a session runs one of the scripts: through uv, in the scripts' own environment."""
    d = Path(scripts_dir).as_posix().rstrip("/")
    return f"uv run --project {d} python {d}/{script_name}"


def _log(msg):
    print(f"[install-tooling] {msg}")


def is_bootstrap_source(folder: Path) -> bool:
    """The llm-wiki-bootstrap repo root: its installer script beside the /new-wiki skill."""
    return (folder / "scripts" / "new-wiki.py").is_file() and (folder / "skills" / "new-wiki" / "SKILL.md").is_file()


def derive_bootstrap_source(explicit=None):
    """Find the workflows-core / llm-wiki-bootstrap source. Order: explicit arg,
    ~/.claude/wiki-config.json `bootstrap_source`, walk up from this script,
    walk up — looking for `scripts/new-wiki.py` beside `skills/new-wiki/SKILL.md` (the repo root,
    since `bootstrap/` was removed 2026-10-01)."""
    if explicit:
        return Path(explicit).resolve()
    try:
        if CC_GLOBAL_CONFIG_PATH.exists():
            cfg = json.loads(CC_GLOBAL_CONFIG_PATH.read_text(encoding="utf-8"))
            if cfg.get("bootstrap_source"):
                return Path(cfg["bootstrap_source"]).resolve()
    except (json.JSONDecodeError, OSError):
        pass
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if is_bootstrap_source(parent):
            return parent.resolve()
    cwd_root = Path.cwd()
    for parent in [cwd_root, *cwd_root.parents]:
        if is_bootstrap_source(parent):
            return parent.resolve()
    return None


def _load_frontmatter_checker(scripts_src: Path):
    """Import check_frontmatter_loadable() from the PACKAGE's _entry_checks.py
    (not whatever older copy may already sit in ~/.claude/wiki-scripts). Falls
    back to a permissive no-op with a warning if the import fails — the gate
    must never make the install impossible."""
    path = scripts_src / "_entry_checks.py"
    if path.is_file():
        spec = importlib.util.spec_from_file_location("_entry_checks_pkg", path)
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
                fn = getattr(mod, "check_frontmatter_loadable", None)
                if fn:
                    return fn
            except Exception as e:  # noqa: BLE001
                _log(f"WARN: could not import check_frontmatter_loadable() ({e}); frontmatter gate disabled")
    else:
        _log("WARN: _entry_checks.py missing from package; frontmatter gate disabled")
    return lambda text: []


def _load_gpu_check(scripts_src: Path):
    """gpu_backend() from the PACKAGE's wiki-qmd-query.py (the copy just installed). If it
    cannot be imported, the check reports no GPU: keyword never loads a model, so it is the
    safe side for a machine whose state is unknown."""
    path = scripts_src / "wiki-qmd-query.py"
    try:
        spec = importlib.util.spec_from_file_location("_wiki_qmd_query_pkg", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.gpu_backend
    except Exception as e:  # noqa: BLE001 - the search mode must never make the install impossible
        return lambda: (None, f"GPU check unavailable: {e}")


def load_install_skill_fn(scripts_src: Path):
    """Import install_skill() from the package's install-skill.py. Falls back to
    a subprocess shim if the import fails for any reason."""
    install_path = scripts_src / "install-skill.py"
    if install_path.is_file():
        spec = importlib.util.spec_from_file_location("_install_skill_mod", install_path)
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
                if hasattr(mod, "install_skill"):
                    return mod.install_skill
            except Exception as e:  # noqa: BLE001
                _log(f"WARN: could not import install_skill() ({e}); using subprocess fallback")

    def _subprocess_install(skill, tool, skills_src, skills_dest, scripts_dir, dry_run, toolset_dir=None):
        cmd = [
            sys.executable, str(install_path),
            "--skill", skill, "--tool", tool,
            "--skills-src", str(skills_src), "--skills-dest", str(skills_dest),
            "--scripts-dir", str(scripts_dir),
        ]
        if toolset_dir:
            cmd += ["--toolset-dir", str(toolset_dir)]
        if dry_run:
            cmd.append("--dry-run")
        return subprocess.run(cmd).returncode

    return _subprocess_install


# Exec form (command + args), never a shell line: on Windows a shell-form hook can
# pass through cmd.exe, which turns a `>` into a redirect (claude-code #76774, the
# stray zero-byte files). The -c guard keeps "script gone -> exit 0, print nothing",
# so a removed install never breaks a session start.
_SESSION_HOOK_GUARD = ("import os, runpy, sys; p = sys.argv[1]; "
                       "os.path.isfile(p) and runpy.run_path(p, run_name='__main__')")


def hook_entry(scripts_dir, script_name: str, timeout: int, python: str = None) -> dict:
    """A hooks entry: the python of the scripts' own uv environment, named by its full path, running the
    script through the -c guard. Never `uv run` here: with the scripts folder gone, `uv run --project`
    exits 2, and a PreToolUse hook that exits 2 blocks every tool call (measured 2026-10-04)."""
    py = Path(python or env_python(scripts_dir)).as_posix()
    script = f"{str(scripts_dir).rstrip('/')}/{script_name}"
    return {"type": "command", "command": py, "args": ["-c", _SESSION_HOOK_GUARD, script], "timeout": timeout}


def session_hook_entry(scripts_dir, python: str = None) -> dict:
    """The hooks.SessionStart entry for the wiki resume hook."""
    return hook_entry(scripts_dir, SESSION_HOOK_SCRIPT, SESSION_HOOK_TIMEOUT, python)


def _runs_script(h, script_name: str) -> bool:
    return isinstance(h, dict) and any(script_name in str(x)
                                       for x in [h.get("command", ""), *(h.get("args") or [])])


def install_session_hook(entry: dict, settings_path: Path = None, dry_run: bool = False) -> str:
    """Add the wiki resume hook under hooks.SessionStart in settings.json (see install_hooks)."""
    return install_hooks({"SessionStart": SESSION_HOOK_MATCHER}, entry, SESSION_HOOK_SCRIPT,
                         settings_path, dry_run)


def install_hooks(events: dict, entry: dict, script_name: str, settings_path: Path = None,
                  dry_run: bool = False) -> str:
    """Register one script's hook entry under each event in `events` ({event: matcher
    or None}) in settings.json, or bring existing ones up to date, leaving every
    other hook and setting as it is. Backs the file up (<name>.bak-wiki) before
    changing it; writes nothing when already current.
    Returns added | updated | unchanged | would be … | skipped: …"""
    path = Path(settings_path) if settings_path else CC_GLOBAL_SETTINGS_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as e:
        return f"skipped: {path} is not readable JSON ({e}); add the {script_name} hook by hand"
    hooks = data.setdefault("hooks", {}) if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return f"skipped: unexpected hooks layout in {path}; add the {script_name} hook by hand"
    changes = []
    for event, matcher in events.items():
        groups = hooks.setdefault(event, [])
        if not isinstance(groups, list):
            return f"skipped: unexpected hooks layout in {path}; add the {script_name} hook by hand"
        found = False
        for group in groups:
            if not isinstance(group, dict):
                continue
            for h in group.get("hooks") or []:
                if _runs_script(h, script_name):
                    found = True
                    if h != entry or group.get("matcher") != matcher:
                        h.clear()
                        h.update(entry)
                        if matcher is None:
                            group.pop("matcher", None)
                        else:
                            group["matcher"] = matcher
                        changes.append("updated")
        if not found:
            groups.append({"hooks": [entry]} if matcher is None else {"matcher": matcher, "hooks": [entry]})
            changes.append("added")
    if not changes:
        return "unchanged"
    status = "added" if all(c == "added" for c in changes) else "updated"
    if dry_run:
        return f"would be {status}"
    if path.is_file():
        shutil.copy2(path, path.with_name(path.name + ".bak-wiki"))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp-wiki")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)
    return status


def configure_search_mode(gpu_fn, config_path: Path = None, dry_run: bool = False) -> str:
    """Set this machine's search mode (`search_mode` in ~/.claude/wiki-config.json) from the
    GPU check, the first time; after that, never change it, only say when it no longer fits
    (task #63, 2026-10-02). `gpu_fn()` returns (backend|None, detail): wiki-qmd-query.py's
    gpu_backend(). Returns the line the summary prints."""
    path = Path(config_path) if config_path else CC_GLOBAL_CONFIG_PATH
    try:
        current = json.loads(path.read_text(encoding="utf-8")).get("search_mode") if path.is_file() else None
    except (json.JSONDecodeError, OSError, AttributeError):
        current = None
    backend, detail = gpu_fn()
    switch = f"{run_command(CC_GLOBAL_WIKI_SCRIPTS_DIR, 'wiki-qmd-query.py')} --set-mode"
    if current is None:
        mode = "full" if backend else "keyword"
        if not dry_run:
            cfg = {}
            if path.is_file():
                try:
                    cfg = json.loads(path.read_text(encoding="utf-8"))
                except (json.JSONDecodeError, OSError):
                    cfg = {}
            cfg["search_mode"] = mode
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(path.name + ".tmp-wiki")
            tmp.write_text(json.dumps(cfg, indent=2, sort_keys=True), encoding="utf-8")
            tmp.replace(path)
        verb = "would be set" if dry_run else "set"
        if backend:
            return f"{verb}: full (GPU: {backend})"
        return (f"{verb}: keyword — no CUDA or Metal GPU ({detail}), so search is keyword-only and no model "
                f"loads; once the machine has a GPU: {switch} full")
    if current == "keyword" and backend:
        return f"keyword (unchanged) — a GPU is available now ({backend}); to use it: {switch} full"
    if current == "full" and not backend:
        return (f"full (unchanged) — WARNING: the GPU check fails now ({detail}); searches will stop until it "
                f"is fixed, or on a machine with no GPU: {switch} keyword")
    return f"{current} (unchanged)"


class InstallIncomplete(Exception):
    """An install that stopped partway: what was done, where it stopped, and the original error with its
    traceback, so the caller can say so and keep a record (report_incomplete). 2026-10-01: a crash after
    the scripts and before any skill left only a traceback, and nothing said the skills were the old ones."""

    def __init__(self, progress: dict, error: BaseException, traceback_text: str):
        self.progress, self.error, self.traceback_text = progress, error, traceback_text
        self.stopped_at = progress.get("step", "?")
        super().__init__(f"install stopped at {self.stopped_at}: {type(error).__name__}: {error}")


def install_tooling(bootstrap_source: Path, dry_run: bool = False,
                    skills_dest: Path = None, scripts_dest: Path = None) -> dict:
    """Global claude-code tooling install: copy TRAVEL_SCRIPTS (+ helpers) to
    the scripts dir and install each TRAVEL_SKILLS dir via the install-skill
    primitive. Idempotent. Returns a summary dict (caller prints).

    A missing source raises FileNotFoundError before anything is written. Any
    error after that raises InstallIncomplete (what was done, where it stopped,
    the traceback); callers pass it to report_incomplete()."""
    progress = {"step": "start", "dry_run": dry_run, "scripts": [], "skills": [], "agents": []}
    if not find_uv():  # checked before anything is written: without uv the scripts' environment cannot be built
        raise UvMissing(f"uv is not installed, so the scripts' environment cannot be built; nothing was installed. "
                        f"Install it ({uv_install_command()}), open a new terminal, and run the install again.")
    try:
        return _install_tooling_steps(bootstrap_source, dry_run, skills_dest, scripts_dest, progress)
    except Exception as e:  # noqa: BLE001 - every failure after the start is reported the same way
        if progress["step"] == "start":
            raise
        raise InstallIncomplete(progress, e, traceback.format_exc()) from e


def _install_tooling_steps(bootstrap_source, dry_run, skills_dest, scripts_dest, progress: dict) -> dict:
    bootstrap = Path(bootstrap_source)
    pkg = bootstrap
    scripts_src = pkg / "scripts"
    skills_src = pkg / "skills"
    if not scripts_src.is_dir() or not skills_src.is_dir():
        raise FileNotFoundError(f"package scripts/ or skills/ missing under {pkg}")
    env_missing = [n for n in ENV_FILES if not (pkg / n).is_file()]
    if env_missing:  # the scripts' environment is part of the source: refuse before anything is written
        raise FileNotFoundError(f"environment files missing from the package root {pkg}: {', '.join(env_missing)}")

    skills_dest = Path(skills_dest) if skills_dest else CC_GLOBAL_SKILLS_DIR
    scripts_dest = Path(scripts_dest) if scripts_dest else CC_GLOBAL_WIKI_SCRIPTS_DIR
    scripts_dest_value = scripts_dest.expanduser().resolve().as_posix()
    toolset_value = toolset_location()[0].as_posix()  # {{TOOLSET_DIR}} in every installed skill and agent

    # 1) Copy scripts (TRAVEL_SCRIPTS + helpers)
    progress["step"] = "scripts"
    if not dry_run:
        scripts_dest.mkdir(parents=True, exist_ok=True)
    script_names = list(TRAVEL_SCRIPTS)
    for helper in TOOLING_HELPER_SCRIPTS:
        if (scripts_src / helper).is_file():
            script_names.append(helper)
    travel_copied = helpers_copied = 0
    scripts_missing = []
    for name in script_names:
        s = scripts_src / name
        if not s.is_file():
            scripts_missing.append(name)
            continue
        progress["step"] = f"script {name}"
        if dry_run:
            print(f"  WOULD copy {s} -> {scripts_dest / name}")
        else:
            shutil.copy2(s, scripts_dest / name)
        progress["scripts"].append(name)
        if name in TOOLING_HELPER_SCRIPTS:
            helpers_copied += 1
        else:
            travel_copied += 1

    # 1b) The scripts' own uv environment, built beside them (task #71)
    progress["step"] = "the scripts' environment"
    tooling_env = build_tooling_env(pkg, scripts_dest, dry_run=dry_run)
    progress["env"] = True
    page_browser = install_page_browser(scripts_dest, dry_run=dry_run)

    # 2) Install each skill via the install-skill primitive
    #    Gate (2026-09-08): a SKILL.md / AGENT.md whose frontmatter does not
    #    parse is REFUSED — Claude Code's loader drops every field of an
    #    unparseable block, so the artifact would install with no description
    #    and never trigger by description. Installing it silently is worse
    #    than not installing it; the previous copy stays in place.
    check_loadable = _load_frontmatter_checker(scripts_src)
    frontmatter_failed = []  # (artifact, [detail, ...])

    def _frontmatter_ok(label: str, md_path: Path) -> bool:
        try:
            text = md_path.read_text(encoding="utf-8")
        except OSError as e:
            frontmatter_failed.append((label, [f"unreadable: {e}"]))
            return False
        errors = [f"{code}: {detail}" for sev, code, detail in check_loadable(text) if sev == "ERROR"]
        if errors:
            frontmatter_failed.append((label, errors))
            _log(f"ERROR: {label} — frontmatter does not parse; NOT installed. " + "; ".join(errors))
            return False
        return True

    install_fn = load_install_skill_fn(scripts_src)
    skills_installed = 0
    skills_failed = []
    for skill in TRAVEL_SKILLS:
        progress["step"] = f"skill {skill}"
        if not _frontmatter_ok(f"skill {skill}", skills_src / skill / "SKILL.md"):
            skills_failed.append(skill)
            continue
        rc = install_fn(skill=skill, tool="claude-code", skills_src=skills_src,
                        skills_dest=skills_dest, scripts_dir=scripts_dest, dry_run=dry_run,
                        toolset_dir=toolset_value)
        if rc == 0:
            skills_installed += 1
            progress["skills"].append(skill)
        else:
            skills_failed.append(skill)

    # 3) Install agents (TRAVEL_AGENTS) → ~/.claude/agents/
    #    AGENT.md → <name>.md; sidecars (<name>-*.json) copied; evals/ not installed. Both get their
    #    {{WIKI_SCRIPTS_DIR}} / {{TOOLSET_DIR}} filled in, as a skill does.
    agents_src = pkg / "agents"
    agents_dest = CC_GLOBAL_AGENTS_DIR
    agents_installed = 0
    agents_failed = []
    for agent in TRAVEL_AGENTS:
        progress["step"] = f"agent {agent}"
        src_dir = agents_src / agent
        agent_md = src_dir / "AGENT.md"
        if not agent_md.is_file():
            agents_failed.append(agent)
            continue
        if not _frontmatter_ok(f"agent {agent}", agent_md):
            agents_failed.append(agent)
            continue
        sidecars = sorted(p for p in src_dir.glob(f"{agent}-*.json") if p.is_file())
        if dry_run:
            print(f"  WOULD copy {agent_md} -> {agents_dest / (agent + '.md')}")
            for sc in sidecars:
                print(f"  WOULD copy {sc} -> {agents_dest / sc.name}")
        else:
            agents_dest.mkdir(parents=True, exist_ok=True)
            for src_file, dst_name in [(agent_md, f"{agent}.md")] + [(sc, sc.name) for sc in sidecars]:
                (agents_dest / dst_name).write_text(
                    fill_placeholders(src_file.read_text(encoding="utf-8"), scripts_dest_value, toolset_value),
                    encoding="utf-8", newline="")
                progress.setdefault("agent_files", []).append(agents_dest / dst_name)
        agents_installed += 1
        progress["agents"].append(agent)

    # 4) The SessionStart resume hook → ~/.claude/settings.json. Global installs
    #    only: the hook runs for every session on the machine, so it must point
    #    at the global scripts, never at one project's bundled copy.
    session_hook = read_guard = agent_guard = "skipped: not the global scripts folder"
    if os.path.normcase(str(scripts_dest.expanduser().resolve())) == \
            os.path.normcase(str(CC_GLOBAL_WIKI_SCRIPTS_DIR.expanduser().resolve())):
        progress["step"] = "the SessionStart hook"
        session_hook = install_session_hook(session_hook_entry(scripts_dest_value), dry_run=dry_run)
        # 5) The read guard, same rules: global scripts only
        progress["step"] = "the read-guard hooks"
        read_guard = install_hooks(READ_GUARD_EVENTS,
                                   hook_entry(scripts_dest_value, READ_GUARD_SCRIPT, READ_GUARD_TIMEOUT),
                                   READ_GUARD_SCRIPT, dry_run=dry_run)
        progress["step"] = "the agent-guard hook"
        agent_guard = install_hooks(AGENT_GUARD_EVENTS,
                                    hook_entry(scripts_dest_value, AGENT_GUARD_SCRIPT, AGENT_GUARD_TIMEOUT),
                                    AGENT_GUARD_SCRIPT, dry_run=dry_run)
        # 6) This machine's search mode (task #63), from the package's own GPU check
        progress["step"] = "the search mode"
        search_mode = configure_search_mode(_load_gpu_check(scripts_src), dry_run=dry_run)
        # 7) The global toolset's docs (task #25): the pack pages and the framework-contract docs, once
        progress["step"] = "the global toolset"
        toolset = seed_toolset(pkg, dry_run=dry_run)
    else:
        search_mode = "skipped: not the global scripts folder"
        toolset = None

    # 7b) What retired skills, scripts and agents left installed (task #180): removed here, not only by an uninstall
    progress["step"] = "retired artifacts"
    pruned = prune_retired(scripts_dest, skills_dest, agents_dest, script_names, dry_run=dry_run)

    # 8) The install manifest (task #123): every file this install wrote, so an uninstall removes exactly those
    progress["step"] = "the install manifest"
    manifest = None
    if not dry_run:
        written = [scripts_dest / n for n in progress["scripts"]] + [scripts_dest / n for n in ENV_FILES]
        for skill in progress["skills"]:
            written += sorted(p for p in (skills_dest / skill).rglob("*") if p.is_file())
        written += progress.get("agent_files", [])
        hooks = ([{"settings": CC_GLOBAL_SETTINGS_PATH.as_posix(), "scripts": [SESSION_HOOK_SCRIPT, READ_GUARD_SCRIPT, AGENT_GUARD_SCRIPT]}]
                 if toolset is not None else [])
        manifest = write_manifest(scripts_dest, written, [scripts_dest / ".venv"], hooks, bootstrap)

    return {
        "manifest": manifest,
        "pruned": pruned,
        "tooling_env": tooling_env,
        "page_browser": page_browser,
        "session_hook": session_hook,
        "read_guard": read_guard,
        "agent_guard": agent_guard,
        "search_mode": search_mode,
        "toolset": toolset,
        "toolset_value": toolset_value,
        "undocumented": undocumented_artifacts(pkg),
        "bootstrap": str(bootstrap),
        "scripts_copied": travel_copied,
        "helpers_copied": helpers_copied,
        "skills_installed": skills_installed,
        "skills_failed": skills_failed,
        "scripts_missing": scripts_missing,
        "agents_installed": agents_installed,
        "agents_failed": agents_failed,
        "frontmatter_failed": frontmatter_failed,
        "scripts_dest": str(scripts_dest),
        "skills_dest": str(skills_dest),
        "agents_dest": str(agents_dest),
        "scripts_dest_value": scripts_dest_value,
        "dry_run": dry_run,
    }


# ---------- The install manifest and the uninstall (task #123, 2026-10-14) ----------
# claude-flow's leftovers sat in ~/.claude for five months because nothing knew what it had installed (removed
# 2026-10-13). An install records every file it wrote, with a hash of the content it wrote; an uninstall removes
# exactly those, leaves a file someone edited since (and says so), and never touches a notebook, the global
# toolset, or the shared settings beyond the hook entries the install added.
MANIFEST_NAME = "install-manifest.json"
LEFT_ON_UNINSTALL = ["the global toolset notebook (notebook content, kept in its own git repository)",
                     f"{CC_GLOBAL_CONFIG_PATH.as_posix()} (shared settings: registry, bootstrap_source, search_mode)",
                     "Playwright's Chromium in the user's ms-playwright cache (other tools may use it)"]


def _sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_manifest(scripts_dest: Path, written, dirs, hooks, bootstrap) -> Path:
    """Record what this install wrote, beside the scripts. A file the previous manifest listed that this install
    did not write again (a skill since retired) stays listed while it is unchanged, so it is still removed later."""
    scripts_dest = Path(scripts_dest)
    path = scripts_dest / MANIFEST_NAME
    files = {}
    for f in written:
        f = Path(f)
        if f.is_file():
            files[f.resolve().as_posix()] = _sha256(f)
    try:
        old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        old = {}
    for entry in old.get("files", []):
        p = Path(entry.get("path", ""))
        if entry.get("path") not in files and p.is_file() and _sha256(p) == entry.get("sha256"):
            files[entry["path"]] = entry["sha256"]
    data = {"written": datetime.now().astimezone().isoformat(timespec="seconds"), "bootstrap": str(bootstrap),
            "files": [{"path": p, "sha256": h} for p, h in sorted(files.items())],
            "dirs": [Path(d).resolve().as_posix() for d in dirs],
            "hooks": hooks, "left_on_uninstall": LEFT_ON_UNINSTALL}
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def _retired(p: Path, scripts_dest: Path, skills_dest: Path, agents_dest: Path, script_names) -> bool:
    """Whether an installed file belongs to a skill, script or agent that no longer ships. A file in no folder
    this install writes is never called retired."""
    p, sk, sc, ag = (Path(x).resolve() for x in (p, skills_dest, scripts_dest, agents_dest))
    if sk in p.parents:
        return p.relative_to(sk).parts[0] not in TRAVEL_SKILLS
    if p.parent == sc:
        return p.name not in set(script_names) | set(ENV_FILES) | {MANIFEST_NAME}
    if p.parent == ag:
        return not any(p.name == f"{a}.md" or (p.name.startswith(f"{a}-") and p.suffix == ".json") for a in TRAVEL_AGENTS)
    return False


def prune_retired(scripts_dest: Path, skills_dest: Path, agents_dest: Path, script_names, dry_run: bool = False) -> dict:
    """Remove what the previous manifest lists for a skill, script or agent that no longer ships, when unchanged
    since install (task #180, 2026-10-22: until then only an uninstall did, so every retirement was a hand delete).
    An edited file is left and named. A shipped skill that failed this install's gate is still shipped, so its
    earlier copy stays. Then the folders those files were in, when now empty, deepest first; never a root."""
    out = {"removed": [], "edited_left": [], "dry_run": dry_run}
    path = Path(scripts_dest) / MANIFEST_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        return out
    parents = set()
    for entry in data.get("files", []):
        p = Path(entry.get("path", ""))
        if not p.is_file() or not _retired(p, scripts_dest, skills_dest, agents_dest, script_names):
            continue
        if _sha256(p) != entry.get("sha256"):
            out["edited_left"].append(p.as_posix())
            continue
        out["removed"].append(p.as_posix())
        parents.update(q for q in p.parents if Path(skills_dest).resolve() in q.parents)
        if not dry_run:
            p.unlink()
    if not dry_run:
        for folder in sorted(parents, key=lambda q: len(q.parts), reverse=True):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    return out


def remove_hooks(settings_path: Path, scripts: list, dry_run: bool = False) -> int:
    """Take out of settings.json every hook entry that runs one of ``scripts`` (and any event group left empty);
    every other hook and setting stays. Backs the file up first. Returns the number of entries removed."""
    path = Path(settings_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        return 0
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return 0
    removed = 0
    for event in list(hooks):
        groups = hooks[event] if isinstance(hooks[event], list) else []
        for group in list(groups):
            if not isinstance(group, dict):
                continue
            keep = [h for h in group.get("hooks") or [] if not any(_runs_script(h, s) for s in scripts)]
            removed += len(group.get("hooks") or []) - len(keep)
            if keep:
                group["hooks"] = keep
            else:
                groups.remove(group)
        if not groups:
            del hooks[event]
    if removed and not dry_run:
        shutil.copy2(path, path.with_name(path.name + ".bak-wiki"))
        tmp = path.with_name(path.name + ".tmp-wiki")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(path)
    return removed


def uninstall_tooling(scripts_dest: Path = None, dry_run: bool = False) -> dict:
    """Remove what the manifest beside the scripts lists, and nothing else. Returns what was removed, what was left
    because it changed since install, what was already gone, and what an uninstall never touches. Raises
    FileNotFoundError when there is no manifest: without one, nothing is known to be ours."""
    scripts_dest = Path(scripts_dest) if scripts_dest else CC_GLOBAL_WIKI_SCRIPTS_DIR
    path = scripts_dest / MANIFEST_NAME
    if not path.is_file():
        raise FileNotFoundError(f"no {MANIFEST_NAME} in {scripts_dest}: nothing is known to be this install's, so "
                                "nothing is removed (an install from before 2026-10-14 writes one when refreshed)")
    data = json.loads(path.read_text(encoding="utf-8"))
    out = {"removed": [], "edited_left": [], "gone": [], "dirs_removed": [], "hooks_removed": 0,
           "left": data.get("left_on_uninstall", []), "dry_run": dry_run}
    parents = set()
    for entry in data.get("files", []):
        p = Path(entry["path"])
        if not p.is_file():
            out["gone"].append(p.as_posix())
        elif _sha256(p) != entry.get("sha256"):
            out["edited_left"].append(p.as_posix())
        else:
            out["removed"].append(p.as_posix())
            parents.add(p.parent)
            if not dry_run:
                p.unlink()
    for d in data.get("dirs", []):
        d = Path(d)
        if d.is_dir():
            out["dirs_removed"].append(d.as_posix())
            if not dry_run:
                shutil.rmtree(d, ignore_errors=True)
    for h in data.get("hooks", []):
        out["hooks_removed"] += remove_hooks(Path(h["settings"]), h.get("scripts", []), dry_run)
    if not dry_run:
        path.unlink()
        # only the folders the removed files were in (a skill's folder and its subfolders, the scripts folder), when
        # now empty, deepest first; never a folder above them and never a shared root
        keep = {CC_GLOBAL_DIR.resolve(), CC_GLOBAL_SKILLS_DIR.resolve(), CC_GLOBAL_AGENTS_DIR.resolve()}
        for folder in sorted(parents | {scripts_dest}, key=lambda q: len(q.parts), reverse=True):
            if folder.resolve() not in keep and folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    return out


# --- The opt-in git pre-commit hook (task #141, Mark 2026-10-14) ---
# tools/git-hooks/install.sh is the one implementation (task #135): it copies the hooks to ~/.git-hooks and sets the
# global core.hooksPath, so every commit on the machine is checked for secrets (gitleaks) and the user's private words.
# /new-wiki offers it when it is not on; these helpers find what it needs, run it, and report its state.
GIT_HOOKS_DIR = Path.home() / ".git-hooks"
GITLEAKS_CANDIDATES = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    / "Gitleaks.Gitleaks_Microsoft.Winget.Source_8wekyb3d8bbwe" / "gitleaks.exe",
    Path("/opt/homebrew/bin/gitleaks"), Path("/usr/local/bin/gitleaks"),
]


def find_gitleaks():
    """gitleaks on PATH, else where winget or brew put it; None when it is not installed."""
    found = shutil.which("gitleaks")
    if found:
        return found
    return next((str(c) for c in GITLEAKS_CANDIDATES if c.is_file()), None)


def gitleaks_install_command():
    """The package-manager command that installs gitleaks here, or None when there is none to run."""
    if sys.platform == "win32" and shutil.which("winget"):
        return ["winget", "install", "--id", "Gitleaks.Gitleaks", "-e", "--silent",
                "--accept-source-agreements", "--accept-package-agreements"]
    if sys.platform == "darwin" and shutil.which("brew"):
        return ["brew", "install", "gitleaks"]
    return None


def find_sh():
    """A POSIX sh to run install.sh: on PATH, else the one beside Git for Windows' git."""
    found = shutil.which("sh")
    if found:
        return found
    try:
        exec_path = subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return None
    if exec_path:
        for root in Path(exec_path).parents:
            if (root / "bin" / "sh.exe").is_file():
                return str(root / "bin" / "sh.exe")
    return None


def _global_hooks_path() -> str:
    try:
        return subprocess.run(["git", "config", "--global", "core.hooksPath"], capture_output=True,
                              text=True).stdout.strip()
    except OSError:
        return ""


def _runnable(recorded: str) -> bool:
    """install.sh records gitleaks as its sh sees it: on Windows that can be /c/Users/.../gitleaks, no .exe."""
    import re
    m = re.match(r"^/([a-zA-Z])/(.*)$", recorded) if sys.platform == "win32" else None
    p = Path(f"{m.group(1)}:/{m.group(2)}") if m else Path(recorded)
    return p.is_file() or (sys.platform == "win32" and p.with_name(p.name + ".exe").is_file())


def git_hooks_status(hooks_dir: Path = None) -> dict:
    """on: git's global core.hooksPath is the hooks folder and its pre-commit is there, with gitleaks found;
    on-no-gitleaks: on, but the gitleaks it recorded is gone, so the hook blocks every commit as NOT checked;
    off: anything else (another hooksPath is named in `hooks_path`)."""
    forced = os.environ.get("WIKI_GIT_HOOKS_STATE")  # tests: pin the state, never read the machine's
    if forced in ("on", "off", "on-no-gitleaks"):
        return {"state": forced, "hooks_path": None, "gitleaks": None, "pinned": True}
    hooks_dir = Path(hooks_dir) if hooks_dir else GIT_HOOKS_DIR
    configured = _global_hooks_path()
    expanded = Path(os.path.expanduser(configured)) if configured else None
    on = bool(expanded) and (hooks_dir / "pre-commit").is_file() and expanded.resolve() == hooks_dir.resolve()
    state = "off"
    if on:
        conf = hooks_dir / "hooks.conf"
        recorded = ""
        if conf.is_file():
            for line in conf.read_text(encoding="utf-8").splitlines():
                if line.startswith("GITLEAKS="):
                    recorded = line.split("=", 1)[1].strip().strip('"')
        state = "on" if recorded and _runnable(recorded) else "on-no-gitleaks"
    return {"state": state, "hooks_path": configured or None, "gitleaks": find_gitleaks()}


def install_git_hooks(pkg: Path, dry_run: bool = False) -> dict:
    """Install the git hooks from <pkg>/tools/git-hooks: gitleaks first (installed with winget or brew when
    missing), then install.sh. Nothing is installed when gitleaks cannot be had: a hook that cannot check
    secrets would read as protection it does not give. Returns installed, what happened, and the fix if not."""
    script = Path(pkg) / "tools" / "git-hooks" / "install.sh"
    if not script.is_file():
        return {"installed": False, "reason": f"{script} not found", "fix": None}
    if os.environ.get("WIKI_GIT_HOOKS_DRY_RUN") == "1":  # tests: never touch the machine's git config
        dry_run = True
    gitleaks = find_gitleaks()
    note = ""
    if not gitleaks:
        cmd = gitleaks_install_command()
        if cmd is None:
            return {"installed": False, "reason": "gitleaks is not installed and no winget or brew to install it",
                    "fix": "install gitleaks (https://github.com/gitleaks/gitleaks#installing), then "
                           f"sh {script.as_posix()}"}
        if dry_run:
            return {"installed": False, "reason": "dry run", "fix": None,
                    "would_run": [" ".join(cmd), f"sh {script.as_posix()}"]}
        p = subprocess.run(cmd, capture_output=True, text=True)
        gitleaks = find_gitleaks()
        if not gitleaks:
            return {"installed": False, "reason": f"`{' '.join(cmd[:3])} ...` did not install gitleaks "
                                                  f"(exit {p.returncode}): {(p.stderr or p.stdout).strip()[-300:]}",
                    "fix": f"{' '.join(cmd)}, then sh {script.as_posix()}"}
        note = f"gitleaks installed with {cmd[0]}; "
    sh = find_sh()
    if not sh:
        return {"installed": False, "reason": "no sh found to run install.sh (Git for Windows ships one)",
                "fix": f"sh {script.as_posix()}"}
    if dry_run:
        return {"installed": False, "reason": "dry run", "fix": None, "would_run": [f"sh {script.as_posix()}"]}
    env = {**os.environ}
    if gitleaks and shutil.which("gitleaks") is None:  # let install.sh find the one we found
        env["PATH"] = str(Path(gitleaks).parent) + os.pathsep + env.get("PATH", "")
    p = subprocess.run([sh, str(script)], capture_output=True, text=True, env=env)
    if p.returncode != 0:
        return {"installed": False, "reason": f"install.sh exit {p.returncode}: {(p.stderr or p.stdout).strip()[-300:]}",
                "fix": f"sh {script.as_posix()}"}
    return {"installed": True, "reason": note + p.stdout.strip().splitlines()[-1] if p.stdout.strip() else note,
            "fix": None}


def remove_git_hooks(pkg: Path, dry_run: bool = False) -> str:
    """Turn the git hooks off (install.sh --remove: unset core.hooksPath; ~/.git-hooks and the private-words
    list stay). Returns what happened."""
    if git_hooks_status()["state"] == "off":
        return "git hooks: not on, nothing to remove"
    if os.environ.get("WIKI_GIT_HOOKS_DRY_RUN") == "1":  # tests: never touch the machine's git config
        dry_run = True
    script = Path(pkg) / "tools" / "git-hooks" / "install.sh"
    sh = find_sh()
    if dry_run:
        return f"git hooks: would run sh {script.as_posix()} --remove"
    if not (script.is_file() and sh):
        return f"git hooks: LEFT ON (no install.sh or sh); run git config --global --unset core.hooksPath"
    p = subprocess.run([sh, str(script), "--remove"], capture_output=True, text=True)
    return "git hooks: " + ((p.stdout or p.stderr).strip() or f"exit {p.returncode}")


def global_tooling_status(bootstrap_source: Path, skills_dest: Path = None,
                          scripts_dest: Path = None, agents_dest: Path = None) -> dict:
    """What the global claude-code tooling looks like right now, against the
    manifests: which skills / scripts / agents are installed, missing, or
    stale (the installed copy differs from the package copy). Read-only.

    Used by /new-wiki before it asks the global-vs-bundled question (so the
    question is driven by the machine's state, not asked blind) and by Phase B
    as the guard that refuses to point a project at an empty global folder.

    A skill or agent is compared with its {{WIKI_SCRIPTS_DIR}} and {{TOOLSET_DIR}}
    placeholders filled the way the install writes them; scripts are byte copies.
    ``toolset`` is the global toolset's docs (toolset_status); stale docs make the
    whole state stale, a missing toolset makes it partial.
    """
    bootstrap = Path(bootstrap_source)
    pkg = bootstrap
    skills_src, scripts_src, agents_src = pkg / "skills", pkg / "scripts", pkg / "agents"
    skills_dest = Path(skills_dest) if skills_dest else CC_GLOBAL_SKILLS_DIR
    scripts_dest = Path(scripts_dest) if scripts_dest else CC_GLOBAL_WIKI_SCRIPTS_DIR
    agents_dest = Path(agents_dest) if agents_dest else CC_GLOBAL_AGENTS_DIR
    scripts_value = scripts_dest.expanduser().resolve().as_posix()
    toolset_value = toolset_location()[0].as_posix()

    def _read(path: Path):
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None

    missing_skills, stale_skills = [], []
    for skill in TRAVEL_SKILLS:
        src_md = skills_src / skill / "SKILL.md"
        dst_md = skills_dest / skill / "SKILL.md"
        if not dst_md.is_file():
            missing_skills.append(skill)
            continue
        src_text, dst_text = _read(src_md), _read(dst_md)
        if src_text is None:
            continue  # package copy missing — the install would warn, not this check
        if dst_text is None or fill_placeholders(src_text, scripts_value, toolset_value) != dst_text:
            stale_skills.append(skill)

    missing_scripts, stale_scripts = [], []
    script_names = [n for n in TRAVEL_SCRIPTS + TOOLING_HELPER_SCRIPTS if (scripts_src / n).is_file()]
    for name in script_names:
        src, dst = scripts_src / name, scripts_dest / name
        if not dst.is_file():
            missing_scripts.append(name)
        elif src.read_bytes() != dst.read_bytes():
            stale_scripts.append(name)

    missing_agents, stale_agents = [], []
    for agent in TRAVEL_AGENTS:
        src, dst = agents_src / agent / "AGENT.md", agents_dest / f"{agent}.md"
        if not src.is_file():
            continue
        if not dst.is_file():
            missing_agents.append(agent)
        elif fill_placeholders(_read(src) or "", scripts_value, toolset_value) != _read(dst):
            stale_agents.append(agent)

    # The scripts' uv environment (task #71): missing or uv-missing counts as missing, stale as stale.
    env = tooling_env_status(pkg, scripts_dest)
    toolset = toolset_status(pkg, Path(toolset_value))
    # One real run, not only a file compare (task #133): the installed scripts import in their environment.
    runs = scripts_run(scripts_dest) if env == "current" else None
    # Nothing to compare against never reads as installed (task #133): a package with no skills, no
    # scripts or no toolset pages means the source is wrong, not that the machine is current.
    not_checked = [what for what, n in (
        ("skills", sum((skills_src / s / "SKILL.md").is_file() for s in TRAVEL_SKILLS)),
        ("scripts", len(script_names)),
        ("toolset docs", sum(src.is_file() for src in toolset_files(pkg).values()) + len(toolset_seeded_files(pkg)))) if not n]

    missing = (bool(missing_skills or missing_scripts or missing_agents) or env in ("missing", "uv-missing")
               or toolset["state"] == "missing" or (runs is not None and runs != "ok"))
    stale = bool(stale_skills or stale_scripts or stale_agents) or env == "stale" or toolset["state"] == "stale"
    unchecked = bool(not_checked) or toolset["state"] == "not-checked"  # the toolset's own verdict counts, as `not_checked` does
    if unchecked:
        state = "not-checked"
    elif len(missing_skills) == len(TRAVEL_SKILLS):
        state = "missing"
    elif missing:
        state = "partial"
    elif stale:
        state = "stale"
    else:
        state = "installed"
    pinned = None
    forced = os.environ.get("WIKI_TOOLING_STATE")  # tests: pin the state, never read the machine's
    if forced in ("installed", "stale", "partial", "missing"):
        state, not_checked, unchecked, pinned = forced, [], False, True
        missing, stale = forced in ("partial", "missing"), forced == "stale"
    return {
        "bootstrap": str(bootstrap),
        "skills_dest": str(skills_dest),
        "scripts_dest": str(scripts_dest),
        "agents_dest": str(agents_dest),
        "skills_expected": len(TRAVEL_SKILLS),
        "scripts_expected": len(script_names),  # travel scripts + the helpers they import
        "agents_expected": len(TRAVEL_AGENTS),
        "missing_skills": missing_skills,
        "stale_skills": stale_skills,
        "missing_scripts": missing_scripts,
        "stale_scripts": stale_scripts,
        "missing_agents": missing_agents,
        "stale_agents": stale_agents,
        "env": env,
        "runs": runs,
        "toolset": toolset,
        "not_checked": not_checked,
        "complete": not missing and not unchecked,
        "current": not missing and not stale and not unchecked,
        # one word for the skill's question: installed | stale | partial | missing
        "state": state,
        **({"pinned": True} if pinned else {}),
    }


def format_tooling_status(status: dict) -> str:
    """A few lines a person can read: what is installed, what is missing, what is stale."""
    lines = [f"Global tooling: {status['state']} - "
             f"{status['skills_expected'] - len(status['missing_skills'])}/{status['skills_expected']} skills, "
             f"{status['scripts_expected'] - len(status['missing_scripts'])}/{status['scripts_expected']} scripts, "
             f"{status['agents_expected'] - len(status['missing_agents'])}/{status['agents_expected']} agents "
             f"at {status['skills_dest']}"]
    ts = _complete_toolset(status["toolset"]) if status.get("toolset") else None
    if ts and ts["state"] != "current":
        lines.append(f"  global toolset docs: {ts['state']} at {ts['root']} ({len(ts['add'])} to add, "
                     f"{len(ts['replace'])} to replace, {len(ts['remove'])} to remove, "
                     f"{len(ts['seed'])} to seed)")
    if ts:  # the user's edit and a broken package are named whatever the state
        lines += edited_kept_lines(ts["kept"]) + problem_lines(ts["problems"])
    if status.get("not_checked"):
        lines.append(f"  NOT checked: the package at {status['bootstrap']} has no {', '.join(status['not_checked'])}")
    if status.get("runs") not in (None, "ok"):
        lines.append(f"  the installed scripts do not run: {status['runs']}")
    if status.get("env") and status["env"] != "current":
        lines.append(f"  environment: {status['env']}" + (f" (install uv: {uv_install_command()})"
                                                           if status["env"] == "uv-missing" else ""))
    for key, label in (("missing_skills", "missing skills"), ("missing_scripts", "missing scripts"),
                       ("missing_agents", "missing agents"), ("stale_skills", "stale skills"),
                       ("stale_scripts", "stale scripts"), ("stale_agents", "stale agents")):
        if status[key]:
            lines.append(f"  {label}: {', '.join(status[key])}")
    return "\n".join(lines)


INSTALL_LOG_DIR = Path.home() / ".cache" / "llm-wiki" / "install-errors"


def report_incomplete(exc: InstallIncomplete, command=None, log_dir=None):
    """Say that an install stopped partway, and keep a record a later session can read.

    Writes the log FIRST (the command, the source, where it stopped, what was and was not done, the full
    traceback, how to finish), then prints one closing line naming it. The printing cannot itself fail on
    encoding: the error that stopped the install may have been exactly that. Folder: $WIKI_INSTALL_LOG_DIR,
    else ~/.cache/llm-wiki/install-errors/. Returns the log's path (None if it could not be written)."""
    p = exc.progress
    dry = p.get("dry_run")
    now = datetime.now().astimezone()
    skills_left = [s for s in TRAVEL_SKILLS if s not in p["skills"]]
    agents_left = [a for a in TRAVEL_AGENTS if a not in p["agents"]]
    error = f"{type(exc.error).__name__}: {exc.error}"
    body = "\n".join([
        "llm-wiki install incomplete" + (" (dry run: nothing was written)" if dry else ""),
        f"when: {now.isoformat(timespec='seconds')}",
        f"command: {' '.join(str(c) for c in (command or sys.argv))}",
        f"python: {sys.executable}",
        f"stopped at: {exc.stopped_at}",
        f"error: {error}",
        "",
        f"done: {len(p['scripts'])} scripts; skills {len(p['skills'])} of {len(TRAVEL_SKILLS)}: "
        f"{', '.join(p['skills']) or 'none'}; agents {len(p['agents'])} of {len(TRAVEL_AGENTS)}: "
        f"{', '.join(p['agents']) or 'none'}",
        f"not done: skills {', '.join(skills_left) or 'none'}; agents {', '.join(agents_left) or 'none'}; "
        "the hooks, if it stopped before them",
        "",
        "to finish: fix the cause above, then re-run `install-wiki.ps1 -RefreshOnly` (or `install-wiki.sh "
        "--refresh-only`, or `wiki-upgrade.py`); `new-wiki.py --mode status` then shows what is current.",
        "",
        "traceback:",
        exc.traceback_text.rstrip(),
        "",
    ])
    log = None
    try:
        folder = Path(log_dir or os.environ.get("WIKI_INSTALL_LOG_DIR") or INSTALL_LOG_DIR)
        folder.mkdir(parents=True, exist_ok=True)
        log = folder / f"install-{now.strftime('%Y%m%d-%H%M%S')}.log"
        log.write_text(body, encoding="utf-8")
    except OSError:
        log = None
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    done = (f"{len(p['scripts'])} scripts, {len(p['skills'])} of {len(TRAVEL_SKILLS)} skills, "
            f"{len(p['agents'])} of {len(TRAVEL_AGENTS)} agents {'would have been ' if dry else ''}installed")
    where = (f"full error and what is left: {log}" if log
             else "the log could not be written; the traceback was:\n" + exc.traceback_text)
    line = f"\u26a0\ufe0f INSTALL INCOMPLETE: stopped at {exc.stopped_at} ({error}); {done}; {where}"
    print()
    try:
        print(line)
    except UnicodeEncodeError:
        print(line.encode("ascii", "replace").decode("ascii"))
    sys.stdout.flush()
    return log


def print_summary(summary: dict):
    dry = summary.get("dry_run")
    if summary.get("scripts_missing"):
        _log(f"WARN: scripts not found in package (skipped): {summary['scripts_missing']}")
    if summary.get("skills_failed"):
        _log(f"WARN: skills that failed to install: {summary['skills_failed']}")
    if summary.get("agents_failed"):
        _log(f"WARN: agents that failed to install (missing AGENT.md or unparseable frontmatter): {summary['agents_failed']}")
    if summary.get("frontmatter_failed"):
        _log("ERROR: refused to install artifacts whose frontmatter does not parse "
             "(the loader would drop every field — quote any value containing `: `):")
        for label, errors in summary["frontmatter_failed"]:
            _log(f"  - {label}: " + "; ".join(errors))
    print()
    print("=" * 60)
    print("Global tooling install summary")
    print("=" * 60)
    verb = "would be copied" if dry else "copied"
    print(f"  scripts {verb}:   {summary['scripts_copied']}  (+ {summary['helpers_copied']} helpers)  → {summary['scripts_dest']}")
    verb_s = "would be installed" if dry else "installed"
    print(f"  skills {verb_s}: {summary['skills_installed']}  → {summary['skills_dest']}")
    print(f"  agents {verb_s}: {summary.get('agents_installed', 0)}  → {summary.get('agents_dest', '')}")
    print(f"  environment:      {summary.get('tooling_env', '')}")
    if summary.get("page_browser"):
        print(f"  page browser:     {summary['page_browser']}")
    print(f"  session hook:     {summary.get('session_hook', '')}  → {CC_GLOBAL_SETTINGS_PATH} (SessionStart)")
    print(f"  read guard:       {summary.get('read_guard', '')}  → {CC_GLOBAL_SETTINGS_PATH} (PreToolUse, Stop, SubagentStop)")
    print(f"  agent guard:      {summary.get('agent_guard', '')}  → {CC_GLOBAL_SETTINGS_PATH} (PreToolUse, Bash|PowerShell)")
    print(f"  search mode:      {summary.get('search_mode', '')}  → {CC_GLOBAL_CONFIG_PATH}")
    ts = _complete_toolset(summary["toolset"]) if summary.get("toolset") else None
    if ts:
        verb_t = "would write" if dry else "wrote"
        print(f"  global toolset:   {verb_t} {len(ts['add'])} new, {len(ts['replace'])} changed, "
              f"{len(ts['seed'])} seeded, removed {len(ts['remove'])}; registry: {ts['registered']}  → {ts['root']}")
        for line in edited_file_notes(ts):
            print(line)
        if ts.get("failed"):
            print(f"  global toolset:   INCOMPLETE, {len(ts['failed'])} file operation(s) failed:")
            for entry in ts["failed"]:
                print(f"    FAILED {entry['path']}: {entry['reason']}")
    else:
        print("  global toolset:   skipped: not the global scripts folder")
    pr = summary.get("pruned") or {}
    verb_r = "would remove" if dry else "removed"
    print(f"  retired:          {verb_r} {len(pr.get('removed', []))} files of skills, scripts or agents that no "
          f"longer ship" + (f"; {len(pr['edited_left'])} edited since install, left" if pr.get("edited_left") else ""))
    for p in pr.get("removed", []) + [f"{p} (edited, left)" for p in pr.get("edited_left", [])]:
        print(f"    - {p}")
    if summary.get("undocumented"):
        _log("WARN: shipped without a usage page (add <artifact>/wiki-seed/<name>.md): "
             + ", ".join(summary["undocumented"]))
    print(f"  placeholder {{{{WIKI_SCRIPTS_DIR}}}} → {summary['scripts_dest_value']}")
    print(f"  placeholder {{{{TOOLSET_DIR}}}}      → {summary.get('toolset_value', '')}")
    print()
    print("  Restart Claude Code if these dirs are new so it picks up the")
    print("  new skills + scripts.")
    print("=" * 60)
