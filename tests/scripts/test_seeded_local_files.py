#!/usr/bin/env python3
"""Checks for the seeded files of the global toolset's local/ folder (task #280). Never shipped.

    uv run python tests/scripts/test_seeded_local_files.py [test_name ...]    # exit 0 = every check passed

The install creates four files in the toolset's `wiki/best-practices/local/` (the colours page, the review-page layout
and one template per page) and then respects them: an edited copy is kept, an untouched one follows the gold copy the
package ships. These checks run on a temporary package (its own gold files and `shipped-versions.json`) and a temporary
toolset, through $WIKI_GLOBAL_CONFIG; the machine's own config, registry and toolset are never read or written. With
test names as arguments only those tests run.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(ROOT / "scripts"))

import _install_tooling as it  # noqa: E402
import _wiki_config as wc  # noqa: E402

results: list[tuple[bool, str]] = []

LOCAL_DIR = "wiki/best-practices/local"
SEEDED = ["colours.md", "review-page.html", "ingest-review.md", "overnight-review.md"]
SEEDED_RELS = sorted(f"{LOCAL_DIR}/{n}" for n in SEEDED)


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def _toolset_in(tmp: Path) -> Path:
    """A registry with no entry for the toolset and the machine config pointing at it; returns the toolset root."""
    vault = tmp / "vault"
    (vault / "notebooks").mkdir(parents=True)
    registry = vault / "linked-notebooks.json"
    registry.write_text(json.dumps({"notebooks": {"other": {"root": "notebooks/other"}}}), encoding="utf-8")
    cfg = tmp / "wiki-config.json"
    cfg.write_text(json.dumps({"registry": registry.as_posix()}), encoding="utf-8")
    os.environ["WIKI_GLOBAL_CONFIG"] = str(cfg)
    return wc.toolset_location()[0]


def _package(tmp: Path) -> Path:
    """A package holding only the local/ README and the four gold files (one line each)."""
    gold = tmp / "pkg" / "seed" / "best-practices-local"
    gold.mkdir(parents=True)
    (gold / "README.md").write_text("readme\n", encoding="utf-8")
    for name in SEEDED:
        (gold / name).write_text(f"gold {name}\n", encoding="utf-8")
    return tmp / "pkg"


def _gold(pkg: Path, name: str) -> Path:
    return pkg / "seed" / "best-practices-local" / name


def test_seed_writes_the_four_files_from_the_gold():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package(Path(t))
        it.seed_toolset(pkg)
        written = {n: (root / LOCAL_DIR / n) for n in SEEDED}
        check("each of the four is written, byte for byte as the gold copy",
              all(p.is_file() and p.read_bytes() == _gold(pkg, n).read_bytes() for n, p in written.items()),
              {n: p.is_file() for n, p in written.items()})
        check("status is current afterwards", it.toolset_status(pkg, root)["state"] == "current")


def test_status_lists_the_four_missing_files_as_seed():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package(Path(t))
        it.seed_toolset(pkg)
        for name in SEEDED:
            (root / LOCAL_DIR / name).unlink()
        st = it.toolset_status(pkg, root)
        check("the toolset is stale and the four are in seed", st["state"] == "stale" and sorted(st["seed"]) == SEEDED_RELS, st)
        check("they are in no other list",
              not set(SEEDED_RELS) & set(st["add"] + st["replace"] + st["remove"]), st)


def _docs_phase_from(pkg: Path, *extra: str) -> subprocess.CompletedProcess:
    """new-wiki.py --phase docs with the temporary package as the bootstrap source."""
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    cmd = [sys.executable, str(ROOT / "scripts" / "new-wiki.py"), "--phase", "docs", "--bootstrap-source", str(pkg),
           *extra]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)


def _snapshot(root: Path) -> dict:
    return {f.relative_to(root).as_posix(): f.read_bytes() for f in root.rglob("*") if f.is_file()}


def test_phase_docs_check_lists_the_four_missing_files():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package(Path(t))
        it.seed_toolset(pkg)
        for name in SEEDED:
            (root / LOCAL_DIR / name).unlink()
        before = _snapshot(root)
        p = _docs_phase_from(pkg, "--check")
        lines = [ln.split() for ln in p.stdout.splitlines()]
        named = all(any(ln[:1] == ["SEED"] and ln[-1] == rel for ln in lines) for rel in SEEDED_RELS)
        check("--check: exit 1 and the four named on SEED lines", p.returncode == 1 and named,
              (p.returncode, p.stdout[-400:]))
        check("--check: nothing written", _snapshot(root) == before)


def test_one_failed_copy_is_listed_failed_the_other_three_are_written():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package(Path(t))
        blocked = root / LOCAL_DIR / "review-page.html"
        blocked.mkdir(parents=True)  # a folder where the file belongs: the copy raises an OSError
        try:
            st = it.seed_toolset(pkg)
        except OSError as e:
            check("seed_toolset does not raise", False, repr(e))
            return
        check("exactly that file is in failed, with a reason",
              [e["path"] for e in st["failed"]] == [blocked.as_posix()] and st["failed"][0]["reason"], st["failed"])
        others = [n for n in SEEDED if n != "review-page.html"]
        check("the other three are written", all((root / LOCAL_DIR / n).is_file() for n in others))
        check("the README is written too, so the refresh ran on",
              (root / LOCAL_DIR / "README.md").is_file())


def test_dry_run_lists_the_four_files_writing_nothing():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package(Path(t))
        it.seed_toolset(pkg)
        for name in SEEDED:
            (root / LOCAL_DIR / name).unlink()
        before = _snapshot(Path(t))  # the toolset, the registry and the config: all of it
        st = it.seed_toolset(pkg, dry_run=True)
        check("seed_toolset(dry_run): seed lists the four", sorted(st["seed"]) == SEEDED_RELS, st["seed"])
        p = _docs_phase_from(pkg, "--dry-run")
        lines = [ln.strip() for ln in p.stdout.splitlines()]
        check("--dry-run: exit 0 and a `would be seeded: <file>` line for each of the four",
              p.returncode == 0 and all(f"would be seeded: {rel}" in lines for rel in SEEDED_RELS),
              (p.returncode, p.stdout[-400:]))
        check("--dry-run: the closing line counts the four", "4 would be seeded" in p.stderr, p.stderr[-400:])
        check("dry run: every file under the temp folder (toolset, registry, config) has the same name and bytes",
              _snapshot(Path(t)) == before)


TESTS = (test_seed_writes_the_four_files_from_the_gold, test_status_lists_the_four_missing_files_as_seed,
         test_phase_docs_check_lists_the_four_missing_files,
         test_one_failed_copy_is_listed_failed_the_other_three_are_written,
         test_dry_run_lists_the_four_files_writing_nothing)


def _run(fn):
    """Run one test function; every check it records is named after it, and a crash is a failed check, not the end."""
    first = len(results)
    try:
        fn()
    except Exception as e:  # a crash is a failed check named after the test, not the end of the file
        check(f"raised {type(e).__name__}: {e}", False)
    results[first:] = [(ok, f"{fn.__name__}: {name}") for ok, name in results[first:]]


wanted = set(sys.argv[1:])
for _test in TESTS:
    if not wanted or _test.__name__ in wanted:
        _run(_test)

failed = [n for ok, n in results if not ok]
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
