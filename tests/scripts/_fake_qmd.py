"""Stand-in `qmd` programs for script tests, so no test writes to the real search index. Never shipped.

`logging_qmd` logs what it was called with. `fake_qmd_env` is for tests that run the mechanical lint: the lint asks `qmd ls` how many files the search index holds for the wiki, and since task #133 a wiki
that is not indexed makes the run "not fully checked" (exit 3). Tests about something else put this
stand-in first on PATH: it answers `ls` with the wiki as a collection of `n` files.
"""
from __future__ import annotations

import os
import stat
import tempfile
from pathlib import Path


def logging_qmd(folder: Path, *, output: str = "", code: int = 0, to_stderr: bool = False) -> tuple[Path, Path]:
    """A stand-in `qmd` in ``folder`` that logs the arguments of each call, then prints ``output`` (on stdout, or on
    stderr with ``to_stderr``) and exits ``code``; point ``$WIKI_QMD_BIN`` at it. Returns (the program, its log)."""
    log, out = folder / "qmd-calls.log", folder / "qmd-output.txt"
    out.write_text(output, encoding="utf-8")
    redirect = " 1>&2" if to_stderr else ""
    if os.name == "nt":
        exe = folder / "fake-qmd.cmd"
        # the redirect comes first: after `%*`, a last argument that is one digit would read as a file handle
        exe.write_text(f'@echo off\r\n>>"{log}" echo %*\r\ntype "{out}"{redirect}\r\nexit /b {code}\r\n',
                       encoding="utf-8")
    else:
        exe = folder / "fake-qmd"
        exe.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\ncat "{out}"{redirect}\nexit {code}\n', encoding="utf-8")
        exe.chmod(0o755)
    return exe, log


_STAND_INS: list[tempfile.TemporaryDirectory] = []  # kept until the test process ends, which removes the folders


def use_logging_qmd() -> None:
    """Point this process and every program it starts at a `logging_qmd`, for a test file whose Phase B runs would
    otherwise add their wiki to the machine's search index."""
    folder = tempfile.TemporaryDirectory()
    _STAND_INS.append(folder)
    os.environ["WIKI_QMD_BIN"] = str(logging_qmd(Path(folder.name))[0])


def fake_qmd_env(bin_dir: Path, wiki_root: Path, n: int | None = None, env: dict | None = None) -> dict:
    """An environment whose PATH starts with a `qmd` that lists ``wiki_root`` with ``n`` files
    (default: the .md files under it now)."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    root = Path(wiki_root).resolve().as_posix()
    count = n if n is not None else sum(1 for _ in Path(wiki_root).rglob("*.md"))
    line = f"qmd://{root}/ ({count} files)"
    if os.name == "nt":
        (bin_dir / "qmd.bat").write_text(f"@echo {line}\r\n", encoding="utf-8")
    else:
        sh = bin_dir / "qmd"
        sh.write_text(f"#!/bin/sh\necho '{line}'\n", encoding="utf-8")
        sh.chmod(sh.stat().st_mode | stat.S_IEXEC)
    base = dict(env if env is not None else os.environ)
    base["PATH"] = str(bin_dir) + os.pathsep + base.get("PATH", "")
    base.pop("WIKI_QMD_INDEX", None)
    return base
