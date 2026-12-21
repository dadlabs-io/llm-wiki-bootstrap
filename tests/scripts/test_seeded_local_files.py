#!/usr/bin/env python3
"""Checks for the seeded files of the global toolset's local/ folder. Never shipped.

    uv run python tests/scripts/test_seeded_local_files.py [test_name ...]    # exit 0 = every check passed

The install creates four files in the toolset's `wiki/best-practices/local/` (the colours page, the review-page layout
and one template per page) and then respects them: an edited copy is kept, an untouched one follows the gold copy the
package ships. These checks run on a temporary package (its own gold files and `shipped-versions.json`) and a temporary
toolset, through $WIKI_GLOBAL_CONFIG; the machine's own config, registry and toolset are never read or written. With
test names as arguments only those tests run.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import types
from functools import partialmethod
from pathlib import Path
from typing import TYPE_CHECKING
from unittest import mock

import _seeded_toolset  # the helper module beside this file (sys.path[0] when run as a script)

ROOT = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(ROOT / "scripts"))

if TYPE_CHECKING:
    # The type checker has no sys.path insert to follow, so it reads scripts/ as the `scripts` package and gets the real
    # module types; at run time the bare names below bind the same modules the scripts import one another by.
    from scripts import _atomic_io, _install_tooling as it
else:
    _atomic_io = importlib.import_module("_atomic_io")
    it = importlib.import_module("_install_tooling")
_toolset_in = _seeded_toolset.toolset_in

results: list[tuple[bool, str]] = []

LOCAL_DIR = "wiki/best-practices/local"
SEEDED = ["colours.md", "review-page.html", "ingest-review.md", "overnight-review.md"]
SEEDED_RELS = sorted(f"{LOCAL_DIR}/{n}" for n in SEEDED)


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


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
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        written = {n: (root / LOCAL_DIR / n) for n in SEEDED}
        check("each of the four is written, byte for byte as the gold copy",
              all(p.is_file() and p.read_bytes() == _gold(pkg, n).read_bytes() for n, p in written.items()),
              {n: p.is_file() for n, p in written.items()})
        check("status is current afterwards", it.toolset_status(pkg, root)["state"] == "current")


def test_status_lists_the_four_missing_files_as_seed():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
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


def _install_summary(toolset: dict, **more) -> dict:
    """The summary dict print_summary reads, around the given toolset dict: the one place its literal is written."""
    return {"scripts_copied": 0, "helpers_copied": 0, "skills_installed": 0, "scripts_dest": "s", "skills_dest": "k",
            "scripts_dest_value": "s", "toolset": toolset, **more}


def test_phase_docs_check_lists_the_four_missing_files():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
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
        pkg = _package_with_versions(Path(t))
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
        pkg = _package_with_versions(Path(t))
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


def _fp(text: str) -> str:
    """The fingerprint of a text as the package's list records it, worked out here and not by the code under test."""
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _package_with_versions(tmp: Path) -> Path:
    """_package plus the list of shipped fingerprints: for each seeded file, the one version it has."""
    pkg = _package(tmp)
    versions = {n: [_fp(_gold(pkg, n).read_text(encoding="utf-8"))] for n in SEEDED}
    (pkg / "seed" / "best-practices-local" / "shipped-versions.json").write_text(json.dumps(versions), encoding="utf-8")
    return pkg


def _move_gold(pkg: Path, name: str, text: str) -> None:
    """A new version of one gold file, its fingerprint appended to the list as the repo's own rule requires."""
    _gold(pkg, name).write_text(text, encoding="utf-8")
    listing = pkg / "seed" / "best-practices-local" / "shipped-versions.json"
    versions = json.loads(listing.read_text(encoding="utf-8"))
    versions[name].append(_fp(text))
    listing.write_text(json.dumps(versions), encoding="utf-8")


KEPT_REL = f"{LOCAL_DIR}/colours.md"


def test_an_edited_file_is_kept_untouched():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        mine = root / LOCAL_DIR / "colours.md"
        mine.write_text("my own navy\n", encoding="utf-8")
        st = it.seed_toolset(pkg)
        check("the edited file is as the user left it", mine.read_text(encoding="utf-8") == "my own navy\n")
        check("it is in kept, alone", st.get("kept") == [KEPT_REL], st.get("kept"))
        check("seed is empty and the state is current", st["seed"] == [] and st["state"] == "current", st)
        again = it.toolset_status(pkg, root)
        check("the status read again says the same", again.get("kept") == [KEPT_REL] and again["state"] == "current", again)


def test_a_user_file_in_local_is_in_no_list():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        notes = root / LOCAL_DIR / "my-notes.md"
        notes.write_text("my notes\n", encoding="utf-8")
        st = it.seed_toolset(pkg)
        check("the user's file is untouched", notes.read_text(encoding="utf-8") == "my notes\n")
        lists = [st.get(k) for k in ("add", "replace", "remove", "seed", "kept", "failed")]
        check("every list exists and none names the user's file",
              all(isinstance(x, list) for x in lists) and not any("my-notes.md" in str(x) for x in lists), lists)


def test_a_copy_equal_to_a_caught_up_gold_is_in_no_list():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        mine = root / LOCAL_DIR / "colours.md"
        mine.write_text("a tweak we rolled into the gold\n", encoding="utf-8")
        _move_gold(pkg, "colours.md", "a tweak we rolled into the gold\n")
        before = _snapshot(Path(t))
        st = it.seed_toolset(pkg)
        check("in no list: every list is empty",
              all(st.get(k) == [] for k in ("add", "replace", "remove", "seed", "kept", "failed")), st)
        check("nothing is written", _snapshot(Path(t)) == before)


def test_print_summary_prints_edited_kept():
    summary = _install_summary({"add": [], "replace": [], "remove": [], "seed": [], "kept": [KEPT_REL],
                                "registered": "already", "root": "r", "failed": []})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        it.print_summary(summary)
    check("the install summary names the edited file", "edited, kept: colours.md" in out.getvalue(), out.getvalue()[-500:])


def test_format_tooling_status_prints_edited_kept_when_current():
    status = {"state": "installed", "skills_expected": 1, "missing_skills": [], "scripts_expected": 1,
              "missing_scripts": [], "agents_expected": 1, "missing_agents": [], "skills_dest": "k",
              "stale_skills": [], "stale_scripts": [], "stale_agents": [],
              "toolset": {"state": "current", "root": "r", "add": [], "replace": [], "remove": [], "seed": [],
                          "kept": [KEPT_REL]}}
    text = it.format_tooling_status(status)
    check("the status says `edited, kept: colours.md` although the toolset is current",
          "edited, kept: colours.md" in text, text)


def test_phase_docs_prints_edited_kept():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        (root / LOCAL_DIR / "colours.md").write_text("my own navy\n", encoding="utf-8")
        checked = _docs_phase_from(pkg, "--check")
        check("--check: exit 0 and the notice", checked.returncode == 0 and "edited, kept: colours.md" in checked.stdout,
              (checked.returncode, checked.stdout[-400:]))
        refreshed = _docs_phase_from(pkg)
        check("a refresh: exit 0, the notice, and the count", refreshed.returncode == 0
              and "edited, kept: colours.md" in refreshed.stdout and "1 kept" in refreshed.stderr,
              (refreshed.returncode, refreshed.stdout[-300:], refreshed.stderr[-300:]))


def test_text_fingerprint_ignores_the_line_ending():
    with tempfile.TemporaryDirectory() as t:
        crlf, lf = Path(t) / "a.md", Path(t) / "b.md"
        crlf.write_bytes(b"one\r\ntwo\r\n")
        lf.write_bytes(b"one\ntwo\n")
        check("a file written with CRLF and with LF has one fingerprint, the one worked out here",
              it._text_fingerprint(crlf) == it._text_fingerprint(lf) == _fp("one\ntwo\n"))


PAGE_REL = f"{LOCAL_DIR}/review-page.html"


def test_an_untouched_copy_follows_a_newer_gold():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        _move_gold(pkg, "review-page.html", "gold review-page.html, second version\n")
        before = it.toolset_status(pkg, root)
        check("the untouched copy is listed in replace, not seed, and the toolset is stale",
              before["replace"] == [PAGE_REL] and before["seed"] == [] and before["state"] == "stale", before)
        st = it.seed_toolset(pkg)
        check("the refresh replaced it with the new gold",
              (root / PAGE_REL).read_text(encoding="utf-8") == "gold review-page.html, second version\n")
        check("it is not named as kept", st.get("kept") == [], st.get("kept"))
        after = it.toolset_status(pkg, root)
        check("the status afterwards is current, with nothing to replace or seed",
              after["state"] == "current" and after["replace"] == [] and after["seed"] == [], after)


def test_a_replaced_older_copy_is_reported_as_replaced_not_seeded():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        _move_gold(pkg, "review-page.html", "gold review-page.html, second version\n")
        text = _summary_with(**it.seed_toolset(pkg, dry_run=True))
        line = next((ln for ln in text.splitlines() if "global toolset:" in ln and "wrote" in ln), "")
        check("the install summary counts it as changed, not seeded", "1 changed, 0 seeded" in line, line)
        refreshed = _docs_phase_from(pkg)
        check("--phase docs says `replaced:` for it and has no `seeded:` line",
              f"  replaced: {PAGE_REL}" in refreshed.stdout and "seeded:" not in refreshed.stdout,
              refreshed.stdout[-300:])
        check("its closing count says 1 replaced, 0 seeded", "1 replaced" in refreshed.stderr and "0 seeded" in refreshed.stderr,
              refreshed.stderr[-300:])
        check("the file is the new gold", (root / PAGE_REL).read_text(encoding="utf-8")
              == "gold review-page.html, second version\n")


def test_an_edited_copy_is_kept_when_the_gold_moves():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        (root / PAGE_REL).write_text("my own layout\n", encoding="utf-8")
        _move_gold(pkg, "review-page.html", "gold review-page.html, second version\n")
        st = it.seed_toolset(pkg)
        check("the edited copy is as the user left it", (root / PAGE_REL).read_text(encoding="utf-8") == "my own layout\n")
        check("it is listed in kept, and seed is empty", st.get("kept") == [PAGE_REL] and st["seed"] == [], st)
        check("the status afterwards is current", it.toolset_status(pkg, root)["state"] == "current")


def test_seeded_gold_alone_keeps_toolset_docs_out_of_not_checked():
    with tempfile.TemporaryDirectory() as t:
        pkg = _package(Path(t))
        (_gold(pkg, "README.md")).unlink()  # a package holding nothing but the four seeded gold files
        st = it.global_tooling_status(pkg, skills_dest=Path(t) / "skills", scripts_dest=Path(t) / "scripts",
                                      agents_dest=Path(t) / "agents")
        check("`toolset docs` is not listed as not checked", "toolset docs" not in st["not_checked"], st["not_checked"])
        empty = Path(t) / "empty"
        empty.mkdir()
        st = it.global_tooling_status(empty, skills_dest=Path(t) / "skills", scripts_dest=Path(t) / "scripts",
                                      agents_dest=Path(t) / "agents")
        check("with no gold either it still is", "toolset docs" in st["not_checked"], st["not_checked"])


def _package_with_only_seeded_gold(t: str) -> Path:
    """A package with a skill and a script but no toolset doc at all: nothing but the four seeded gold files."""
    pkg = _package(Path(t))
    (_gold(pkg, "README.md")).unlink()
    skill_dir = pkg / "skills" / it.TRAVEL_SKILLS[0]
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("skill\n", encoding="utf-8")
    (pkg / "scripts").mkdir()
    (pkg / "scripts" / it.TRAVEL_SCRIPTS[0]).write_text("script\n", encoding="utf-8")
    return pkg


def test_mode_status_exits_3_for_a_package_with_only_seeded_gold():
    with tempfile.TemporaryDirectory() as t:
        _toolset_in(Path(t))
        pkg = _package_with_only_seeded_gold(t)
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        cmd = [sys.executable, str(ROOT / "scripts" / "new-wiki.py"), "--mode", "status", "--bootstrap-source", str(pkg)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
        check("exit 3 and the JSON says not-checked", p.returncode == 3 and '"status": "not-checked"' in p.stdout,
              (p.returncode, p.stdout[:200], p.stderr[-300:]))


def test_a_package_with_only_seeded_gold_reads_not_checked_overall():
    with tempfile.TemporaryDirectory() as t:
        _toolset_in(Path(t))
        pkg = _package_with_only_seeded_gold(t)
        st = it.global_tooling_status(pkg, skills_dest=Path(t) / "skills", scripts_dest=Path(t) / "scripts",
                                      agents_dest=Path(t) / "agents")
        check("the toolset itself reads not-checked", st["toolset"]["state"] == "not-checked", st["toolset"]["state"])
        check("so the global state reads not-checked as well", st["state"] == "not-checked", st["state"])
        check("and it is neither complete nor current", not st["complete"] and not st["current"],
              (st["complete"], st["current"]))


EDIT = "my own navy\n"


def _stale_toolset_with_an_edit(t: str):
    """A seeded toolset whose colours.md the user edited, and which is otherwise stale (one seeded file gone, its README
    changed): a command that touched anything but the named file would show in a snapshot."""
    root = _toolset_in(Path(t))
    pkg = _package_with_versions(Path(t))
    it.seed_toolset(pkg)
    (root / LOCAL_DIR / "colours.md").write_text(EDIT, encoding="utf-8")
    (root / LOCAL_DIR / "overnight-review.md").unlink()
    (root / LOCAL_DIR / "README.md").write_text("an old readme\n", encoding="utf-8")
    return root, pkg


def _new_wiki(*args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "new-wiki.py"), *args], capture_output=True,
                          text=True, encoding="utf-8", env=env)


def test_overwrite_local_replaces_the_edit_with_the_gold_keeping_a_bak():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md")
        want = dict(before)
        base = root.relative_to(Path(t)).as_posix() + "/" + LOCAL_DIR
        want[f"{base}/colours.md"] = _gold(pkg, "colours.md").read_bytes()
        want[f"{base}/colours.md.bak"] = before[f"{base}/colours.md"]  # the user's bytes, as they were on disk
        check("exit 0", p.returncode == 0, (p.returncode, p.stdout[-300:], p.stderr[-300:]))
        check("the gold is written, the edit saved as colours.md.bak, and no other file changed or appeared",
              _snapshot(Path(t)) == want, sorted(set(_snapshot(Path(t))) ^ set(want)))


def test_overwrite_local_of_a_missing_copy_claims_no_saved_copy():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        (root / LOCAL_DIR / "colours.md").unlink()
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md")
        said = p.stdout + p.stderr
        check("exit 0, the gold written, no .bak made", p.returncode == 0 and (root / LOCAL_DIR / "colours.md").is_file()
              and not (root / LOCAL_DIR / "colours.md.bak").exists(), (p.returncode, said[-300:]))
        check("the message names no saved, backed-up or .bak copy",
              not any(w in said.lower() for w in ("saved", "backup", "backed up", ".bak")), said[-300:])


def test_overwrite_local_refuses_a_name_outside_the_seeded_list():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for name in ("README.md", "../x", ""):
            p = _docs_phase_from(pkg, "--overwrite-local", name)
            said = p.stdout + p.stderr
            check(f"{name!r}: exit 2 naming the four valid names",
                  p.returncode == 2 and all(n in said for n in SEEDED), (p.returncode, said[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


def test_overwrite_local_refuses_when_the_bak_exists():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        (root / LOCAL_DIR / "colours.md.bak").write_text("an earlier saved copy\n", encoding="utf-8")
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md")
        said = p.stdout + p.stderr
        check("exit 2 naming colours.md.bak", p.returncode == 2 and "colours.md.bak" in said, (p.returncode, said[-300:]))
        check("nothing was written or renamed, so the earlier copy is kept", _snapshot(Path(t)) == before)


def test_overwrite_local_dry_run_changes_nothing():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md", "--dry-run")
        check("exit 0 and a line saying what it would do", p.returncode == 0 and "would" in p.stdout and "colours.md" in p.stdout,
              (p.returncode, p.stdout[-300:], p.stderr[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


def test_overwrite_local_with_check_is_refused():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md", "--check")
        said = p.stdout + p.stderr
        check("exit 2 from a refusal of its own, not from an unknown option",
              p.returncode == 2 and "--overwrite-local" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


def test_overwrite_local_outside_phase_docs_is_refused():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for label, extra in (("--mode status", ["--mode", "status"]), ("no phase or mode", [])):
            p = _new_wiki(*extra, "--bootstrap-source", str(pkg), "--overwrite-local", "colours.md")
            said = p.stdout + p.stderr
            check(f"{label}: exit 2 from a refusal of its own, not from an unknown option",
                  p.returncode == 2 and "--overwrite-local" in said and "unrecognized" not in said,
                  (p.returncode, said[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


def _listing(pkg: Path) -> Path:
    return pkg / "seed" / "best-practices-local" / "shipped-versions.json"


def _edit_listing(pkg: Path, edit) -> None:
    versions = json.loads(_listing(pkg).read_text(encoding="utf-8"))
    edit(versions)
    _listing(pkg).write_text(json.dumps(versions), encoding="utf-8")


def _write_listing(pkg: Path, text: str) -> None:
    _listing(pkg).write_text(text, encoding="utf-8")


# Every way the package's list can be broken: the label, and what turns a valid list into it. The bad entry is added
# beside the good ones, so a reader that only skips what it cannot read would still match a real older fingerprint.
BROKEN_LISTS = {
    "missing": lambda pkg: _listing(pkg).unlink(),
    "not JSON": lambda pkg: _write_listing(pkg, "{not json"),
    "a list, not an object": lambda pkg: _write_listing(pkg, "[]"),
    "a name maps to a string, not a list": lambda pkg: _edit_listing(pkg, lambda v: v.update({"ingest-review.md": _fp("x")})),
    "an entry that is not 64 hex": lambda pkg: _edit_listing(pkg, lambda v: v["review-page.html"].append("oops")),
    "an entry that is not a string": lambda pkg: _edit_listing(pkg, lambda v: v["review-page.html"].append(7)),
}


def _broken_toolset(t: str, label: str):
    """A seeded toolset where colours.md is the user's own, review-page.html is an untouched older version of a gold that
    has moved (its fingerprint listed), overnight-review.md is gone, and then the list is broken as `label` says."""
    root = _toolset_in(Path(t))
    pkg = _package_with_versions(Path(t))
    it.seed_toolset(pkg)
    (root / LOCAL_DIR / "colours.md").write_text(EDIT, encoding="utf-8")
    _move_gold(pkg, "review-page.html", "gold review-page.html, second version\n")
    (root / LOCAL_DIR / "overnight-review.md").unlink()
    BROKEN_LISTS[label](pkg)
    return root, pkg


def test_a_valid_list_has_no_problems():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        check("problems exists and is empty", it.toolset_status(pkg, root).get("problems") == [])


def test_a_package_with_no_seeded_gold_needs_no_list():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        gold = Path(t) / "pkg" / "seed" / "best-practices-local"
        gold.mkdir(parents=True)
        (gold / "README.md").write_text("readme\n", encoding="utf-8")
        st = it.toolset_status(Path(t) / "pkg", root)
        check("no list, no gold: problems exists and is empty", st.get("problems") == [], st)


def test_a_broken_list_is_named_in_problems():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            root, pkg = _broken_toolset(t, label)
            problems = it.toolset_status(pkg, root).get("problems")
            check(f"{label}: one problem, naming shipped-versions.json",
                  isinstance(problems, list) and len(problems) == 1 and "shipped-versions.json" in problems[0], problems)


def test_a_broken_list_keeps_every_copy_that_differs_from_the_gold():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            root, pkg = _broken_toolset(t, label)
            st = it.seed_toolset(pkg)
            check(f"{label}: the user's own colours.md is as they left it",
                  (root / KEPT_REL).read_text(encoding="utf-8") == EDIT)
            check(f"{label}: the older review-page.html is not replaced on a guess",
                  (root / PAGE_REL).read_text(encoding="utf-8") == "gold review-page.html\n")
            check(f"{label}: both are named as kept", sorted(st.get("kept") or []) == sorted([KEPT_REL, PAGE_REL]),
                  st.get("kept"))


def test_a_broken_list_is_listed_in_failed():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            _root, pkg = _broken_toolset(t, label)
            failed = it.seed_toolset(pkg)["failed"]
            check(f"{label}: failed names the list, with a reason",
                  [e["path"] for e in failed] == [_listing(pkg).as_posix()] and bool(failed[0]["reason"]), failed)


def test_a_broken_list_does_not_stop_a_missing_file_being_created():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            root, pkg = _broken_toolset(t, label)
            it.seed_toolset(pkg)
            check(f"{label}: the missing overnight-review.md is written from the gold",
                  (root / LOCAL_DIR / "overnight-review.md").read_bytes() == _gold(pkg, "overnight-review.md").read_bytes())


def test_phase_docs_check_exits_1_for_a_broken_list_naming_it():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            root = _toolset_in(Path(t))
            pkg = _package_with_versions(Path(t))
            it.seed_toolset(pkg)
            BROKEN_LISTS[label](pkg)
            before = _snapshot(Path(t))
            p = _docs_phase_from(pkg, "--check")
            check(f"{label}: --check exit 1 although every file equals the gold, and the list is named",
                  p.returncode == 1 and "shipped-versions.json" in p.stdout, (p.returncode, p.stdout[-400:]))
            check(f"{label}: --check wrote nothing", _snapshot(Path(t)) == before)
            check(f"{label}: the status of the toolset itself is still current",
                  it.toolset_status(pkg, root)["state"] == "current")


def test_phase_docs_refresh_exits_1_for_a_broken_list_naming_it():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            root, pkg = _broken_toolset(t, label)
            p = _docs_phase_from(pkg)
            check(f"{label}: a refresh exits 1, FAILED naming the list",
                  p.returncode == 1 and "FAILED" in p.stdout and "shipped-versions.json" in p.stdout,
                  (p.returncode, p.stdout[-400:], p.stderr[-300:]))
            check(f"{label}: the refresh still created the missing file",
                  (root / LOCAL_DIR / "overnight-review.md").is_file())


PROBLEM = "seed/best-practices-local/shipped-versions.json: missing"


def test_format_tooling_status_prints_problems_when_current():
    status = {"state": "installed", "skills_expected": 1, "missing_skills": [], "scripts_expected": 1,
              "missing_scripts": [], "agents_expected": 1, "missing_agents": [], "skills_dest": "k",
              "stale_skills": [], "stale_scripts": [], "stale_agents": [],
              "toolset": {"state": "current", "root": "r", "add": [], "replace": [], "remove": [], "seed": [],
                          "problems": [PROBLEM]}}
    text = it.format_tooling_status(status)
    check("the status names the broken list although the toolset is current", PROBLEM in text, text)


def _summary_with(**toolset_keys) -> str:
    summary = _install_summary({"add": [], "replace": [], "remove": [], "seed": [], "registered": "already", "root": "r",
                                "failed": [], **toolset_keys})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        it.print_summary(summary)
    return out.getvalue()


def test_print_summary_prints_problems():
    text = _summary_with(seed=[], kept=[], problems=[PROBLEM])
    check("the install summary names the broken list", PROBLEM in text, text[-500:])


def test_print_summary_prints_the_seed_count():
    text = _summary_with(seed=[f"{LOCAL_DIR}/colours.md", f"{LOCAL_DIR}/review-page.html"], kept=[])
    line = next((ln for ln in text.splitlines() if "global toolset:" in ln and "wrote" in ln), "")
    check("the toolset line says `2 seeded`", "2 seeded" in line, line)


# Each of these pins one rule of the list's shape, of the seeding or of --overwrite-local's output.
def _toolset_with_a_listing_entry(t: str, entry: object):
    root = _toolset_in(Path(t))
    pkg = _package_with_versions(Path(t))
    it.seed_toolset(pkg)
    _edit_listing(pkg, lambda v: v["review-page.html"].append(entry))
    return root, pkg


def test_an_entry_that_is_not_exactly_64_lowercase_hex_is_a_broken_list():
    good = _fp("gold review-page.html\n")
    for label, entry in (("uppercase", good.upper()), ("65 characters", good + "0"), ("63 characters", good[:-1])):
        with tempfile.TemporaryDirectory() as t:
            root, pkg = _toolset_with_a_listing_entry(t, entry)
            problems = it.toolset_status(pkg, root)["problems"]
            check(f"{label}: one problem, naming shipped-versions.json", len(problems) == 1 and "shipped-versions.json" in problems[0],
                  problems)


def test_a_name_mapped_to_an_empty_string_or_object_is_a_broken_list():
    for label, value in (("an empty string", ""), ("an empty object", {})):
        with tempfile.TemporaryDirectory() as t:
            root = _toolset_in(Path(t))
            pkg = _package_with_versions(Path(t))
            it.seed_toolset(pkg)
            _edit_listing(pkg, lambda v: v.update({"ingest-review.md": value}))
            problems = it.toolset_status(pkg, root)["problems"]
            check(f"{label}: one problem, naming shipped-versions.json", len(problems) == 1 and "shipped-versions.json" in problems[0],
                  problems)


def test_a_package_with_no_local_readme_still_seeds_a_fresh_toolset():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        (_gold(pkg, "README.md")).unlink()
        st = it.seed_toolset(pkg)
        check("the four are written from the gold, nothing failed",
              st["failed"] == [] and all((root / LOCAL_DIR / n).read_bytes() == _gold(pkg, n).read_bytes() for n in SEEDED),
              st["failed"])


def test_overwrite_local_writes_the_gold_into_a_toolset_with_no_local_folder():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md")
        check("exit 0, the gold written, no .bak", p.returncode == 0
              and (root / LOCAL_DIR / "colours.md").read_bytes() == _gold(pkg, "colours.md").read_bytes()
              and not (root / LOCAL_DIR / "colours.md.bak").exists(), (p.returncode, p.stdout[-300:], p.stderr[-300:]))


def test_overwrite_local_says_where_it_saved_the_edit():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md")
        said = p.stdout + p.stderr
        check("exit 0 and a line naming colours.md.bak as the saved copy",
              p.returncode == 0 and "saved as" in said and (root / LOCAL_DIR / "colours.md.bak").as_posix() in said, said[-300:])


def test_an_empty_overwrite_local_name_is_refused_with_check_or_without_phase_docs():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for label, extra in (("--phase docs --check", ["--phase", "docs", "--check"]), ("--mode status", ["--mode", "status"])):
            p = _new_wiki(*extra, "--bootstrap-source", str(pkg), "--overwrite-local", "")
            said = p.stdout + p.stderr
            check(f"{label}: exit 2 from a refusal naming --overwrite-local", p.returncode == 2 and "--overwrite-local" in said,
                  (p.returncode, said[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


# A broken list in every output: --check's last line, the refresh and dry run, deep nesting, one label, the JSON error.
def _current_toolset_with_a_broken_list(t: str, label: str):
    """A toolset equal to the gold in every file, whose package list is then broken as `label` says."""
    root = _toolset_in(Path(t))
    pkg = _package_with_versions(Path(t))
    it.seed_toolset(pkg)
    BROKEN_LISTS[label](pkg)
    return root, pkg


def test_check_with_a_broken_list_does_not_end_on_is_current():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            _root, pkg = _current_toolset_with_a_broken_list(t, label)
            p = _docs_phase_from(pkg, "--check")
            last = [ln for ln in p.stderr.splitlines() if ln.strip()][-1:]
            said = " ".join(last)
            check(f"{label}: exit 1 and the last line says the toolset has a problem",
                  p.returncode == 1 and "has a problem" in said, (p.returncode, said))
            check(f"{label}: the last line neither says `is current` nor advises a refresh",
                  "is current" not in said and "without --check" not in said, said)


def test_a_broken_list_prints_a_problem_line_whatever_the_run_mode():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            _root, pkg = _broken_toolset(t, label)
            before = _snapshot(Path(t))
            p = _docs_phase_from(pkg, "--dry-run")
            lines = [ln.strip() for ln in p.stdout.splitlines()]
            check(f"{label}: --dry-run prints a PROBLEM line naming the list",
                  any(ln.startswith("PROBLEM:") and "shipped-versions.json" in ln for ln in lines), p.stdout[-400:])
            check(f"{label}: --dry-run still exits 0 and writes nothing", p.returncode == 0 and _snapshot(Path(t)) == before,
                  (p.returncode, p.stderr[-200:]))
            p = _docs_phase_from(pkg)
            lines = [ln.strip() for ln in p.stdout.splitlines()]
            check(f"{label}: a refresh prints a PROBLEM line naming the list",
                  any(ln.startswith("PROBLEM:") and "shipped-versions.json" in ln for ln in lines), p.stdout[-400:])


def test_the_problem_line_has_one_label_in_every_output():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _current_toolset_with_a_broken_list(t, "not JSON")
        problem = it.toolset_status(pkg, root)["problems"][0]
        status = {"state": "installed", "skills_expected": 1, "missing_skills": [], "scripts_expected": 1,
                  "missing_scripts": [], "agents_expected": 1, "missing_agents": [], "skills_dest": "k",
                  "stale_skills": [], "stale_scripts": [], "stale_agents": [],
                  "toolset": {"state": "current", "root": "r", "add": [], "replace": [], "remove": [], "seed": [],
                              "problems": [problem]}}
        outputs = {"--check": _docs_phase_from(pkg, "--check").stdout, "format_tooling_status": it.format_tooling_status(status),
                   "print_summary": _summary_with(seed=[], kept=[], problems=[problem])}
        for where, text in outputs.items():
            labels = [ln.split(problem)[0].strip() for ln in text.splitlines() if problem in ln]
            check(f"{where}: the problem line is labelled `PROBLEM:`", "PROBLEM:" in labels, labels)


def test_a_deeply_nested_list_is_a_named_problem_not_a_crash():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        _write_listing(pkg, "[" * 100000 + "]" * 100000)
        try:
            st = it.toolset_status(pkg, root)
        except RecursionError as e:
            check("toolset_status does not raise", False, repr(e))
            return
        check("one problem, naming shipped-versions.json", len(st["problems"]) == 1 and "shipped-versions.json" in st["problems"][0],
              st["problems"])
        check("every differing copy is kept and the refresh puts the list in failed",
              [e["path"] for e in it.seed_toolset(pkg)["failed"]] == [_listing(pkg).as_posix()])


def test_a_list_that_is_not_json_names_the_parsers_error():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        _write_listing(pkg, "{not json")
        problem = it.toolset_status(pkg, root)["problems"][0]
        check("the problem says what the parser said and where",
              "Expecting property name enclosed in double quotes: line 1 column 2 (char 1)" in problem, problem)


def test_overwrite_local_dry_run_with_no_local_copy_claims_no_saved_copy():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md", "--dry-run")
        said = p.stdout + p.stderr
        check("exit 0 and a line saying it would write the gold colours.md",
              p.returncode == 0 and "would write" in said and "colours.md" in said, (p.returncode, said[-300:]))
        check("the line names no saved, backed-up or .bak copy",
              not any(w in said.lower() for w in ("save", "backup", "backed up", ".bak")), said[-300:])
        check("nothing was written", _snapshot(Path(t)) == before)


# Pins the destination in the dry-run line.
def test_overwrite_local_dry_run_with_no_local_copy_names_where_it_would_write():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md", "--dry-run")
        check("the line names the file it would write, in the toolset's local/ folder",
              (root / LOCAL_DIR / "colours.md").as_posix() in p.stdout, p.stdout[-300:])


def test_a_dry_run_with_a_broken_list_does_not_end_on_a_success_line():
    for label in BROKEN_LISTS:
        with tempfile.TemporaryDirectory() as t:
            _root, pkg = _broken_toolset(t, label)
            p = _docs_phase_from(pkg, "--dry-run")
            last = [ln for ln in p.stderr.splitlines() if ln.strip()][-1:]
            said = " ".join(last)
            check(f"{label}: exit 0 and the last line says the toolset has a problem, as a warning",
                  p.returncode == 0 and "has a problem (see above)" in said and "!" in said and "\u2713" not in said,
                  (p.returncode, said))


def test_the_status_line_counts_the_files_to_seed():
    def status_with(toolset: dict) -> dict:
        return {"state": "installed", "skills_expected": 1, "missing_skills": [], "scripts_expected": 1,
                "missing_scripts": [], "agents_expected": 1, "missing_agents": [], "skills_dest": "k",
                "stale_skills": [], "stale_scripts": [], "stale_agents": [], "toolset": toolset}
    base = {"state": "stale", "root": "r", "add": [], "replace": [], "remove": []}
    text = it.format_tooling_status(status_with({**base, "seed": [f"{LOCAL_DIR}/colours.md", f"{LOCAL_DIR}/review-page.html"]}))
    check("a toolset stale only through seeded files says `2 to seed`", "2 to seed" in text, text)
    text = it.format_tooling_status(status_with(base))
    check("an older status dict without `seed` still prints, counting 0", "0 to seed" in text, text)


OS_ERROR_TEXT = "the file is held open"


def _new_wiki_module():
    """new-wiki.py loaded in this process, so the atomic write it calls can be patched."""
    spec = importlib.util.spec_from_file_location("new_wiki_under_test", ROOT / "scripts" / "new-wiki.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NW = _new_wiki_module()


# The write goes through _atomic_io.atomic_write_bytes: a temp file `<target>.tmp.<pid>.<hex>` beside the target, then one
# os.replace. Each case makes one call of that path fail, by the name of the file it writes.
TEMP_WRITE_FAILS = {"bak": "colours.md.bak", "gold": "colours.md", "folder": "colours.md", "shipped-temp": "colours.shipped.md",
                    "bak-stuck-tmp": "colours.md.bak", "shipped-stuck-tmp": "colours.shipped.md",
                    "folder-stuck-tmp": "colours.md"}
REPLACE_FAILS = {"replace": "colours.md", "stuck-bak": "colours.md", "stuck-tmp": "colours.md",
                 "shipped-replace": "colours.shipped.md"}
STUCK_TEMP_CASES = ("stuck-tmp", "bak-stuck-tmp", "shipped-stuck-tmp", "folder-stuck-tmp")
NO_LOCAL_COPY_CASES = ("folder", "folder-stuck-tmp")


FLAG_OF = {NW._overwrite_local: "overwrite_local", NW._save_shipped: "save_shipped"}  # the namespace attribute each reads


def _overwrite_local_with_a_failing(case: str, run=NW._overwrite_local) -> dict:
    """Run `run` (NW._overwrite_local for --overwrite-local colours.md, or NW._save_shipped for --save-shipped; the
    FLAG_OF mapping gives the namespace attribute each reads) in this process with one call
    of the atomic write made to fail, and report what came back and what is on disk. case: `bak` (the temp write of
    colours.md.bak fails after writing part of it), `gold` (the temp write of the gold fails after writing part of it),
    `replace` (the os.replace onto colours.md fails), `stuck-bak` (that, and the .bak made for this run cannot be
    removed), `stuck-tmp` (a replace failure, and the helper's own removal of its temp file fails), `folder` (the
    toolset has no local copy of colours.md and the temp write of the gold fails), `shipped-temp` / `shipped-replace` (the
    same two failures for colours.shipped.md), and `bak-stuck-tmp`, `shipped-stuck-tmp`, `folder-stuck-tmp` (the temp
    write of the .bak, the shipped copy or the gold with no local copy fails after part of it is written, and every
    removal of a temp file is refused, so the temp file stays beside its target). `hits` lists the failing calls that
    really ran, so a pass cannot come from the fault never firing."""
    real_open, real_replace, real_unlink = open, os.replace, Path.unlink
    hits: list[str] = []

    def fail():
        return PermissionError(13, OS_ERROR_TEXT)

    def fake_open(path, mode="r", *a, **k):
        name = Path(path).name
        if "w" in mode and ".tmp." in name and name.split(".tmp.")[0] == TEMP_WRITE_FAILS.get(case):
            with real_open(path, mode) as f:
                f.write(b"part")
            hits.append("open:" + name.split(".tmp.")[0])
            raise fail()
        return real_open(path, mode, *a, **k)

    def fake_replace(src, dst):
        if Path(dst).name == REPLACE_FAILS.get(case):
            hits.append("replace:" + Path(dst).name)
            raise fail()
        return real_replace(src, dst)

    def fake_unlink(self, *a, **k):
        if (case == "stuck-bak" and self.name.endswith(".bak")) or (case in STUCK_TEMP_CASES and ".tmp." in self.name):
            hits.append("unlink:" + (self.name if self.name.endswith(".bak") else self.name.split(".tmp.")[0] + ".tmp"))
            raise PermissionError(13, "cannot be removed")
        return real_unlink(self, *a, **k)

    with tempfile.TemporaryDirectory() as t:
        if case in NO_LOCAL_COPY_CASES:
            root = _toolset_in(Path(t))
            pkg = _package_with_versions(Path(t))
        else:
            root, pkg = _stale_toolset_with_an_edit(t)
        dst = root / LOCAL_DIR / "colours.md"
        bak = dst.with_name("colours.md.bak")
        shipped = dst.with_name("colours.shipped.md")
        before = dst.read_bytes() if dst.is_file() else None
        args = types.SimpleNamespace(overwrite_local=None, save_shipped=None, dry_run=False)
        setattr(args, FLAG_OF[run], "colours.md")
        err, out = io.StringIO(), io.StringIO()
        patches =[mock.patch.object(_atomic_io, "open", fake_open, create=True), mock.patch.object(os, "replace", fake_replace),
                   mock.patch.object(Path, "unlink", fake_unlink)]
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out), contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            try:
                rc = run(args, pkg)
            except Exception as e:  # a traceback escaping is a failed check below, not a crash of the test
                rc = f"raised {type(e).__name__}: {e}"
        return {"rc": rc, "said": err.getvalue() + out.getvalue(), "before": before, "hits": hits,
                "dst": dst.read_bytes() if dst.is_file() else None,
                "bak": bak.read_bytes() if bak.is_file() else None, "bak_path": bak.as_posix(), "dst_path": dst.as_posix(),
                "shipped": shipped.read_bytes() if shipped.is_file() else None, "shipped_path": shipped.as_posix(),
                "tmps": sorted(p.as_posix() for p in dst.parent.glob("*.tmp.*")) if dst.parent.is_dir() else []}


def _users_file_is_as_it_was(r: dict) -> bool:
    """colours.md holds the bytes the test read before the call, and those are the user's edit."""
    return r["before"] is not None and b"my own navy" in r["before"] and r["dst"] == r["before"]


def test_a_failed_bak_copy_exits_1():
    r = _overwrite_local_with_a_failing("bak")
    check("the temp write of colours.md.bak was the failing call", r["hits"] == ["open:colours.md.bak"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("the user's file is byte-equal to before", _users_file_is_as_it_was(r), (r["before"], r["dst"]))


def test_a_failed_bak_copy_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("bak")
    check("the temp write of colours.md.bak was the failing call", r["hits"] == ["open:colours.md.bak"], r["hits"])
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_bak_copy_leaves_no_bak_with_the_users_file_intact():
    r = _overwrite_local_with_a_failing("bak")
    check("the temp write of colours.md.bak was the failing call", r["hits"] == ["open:colours.md.bak"], r["hits"])
    check("no .bak and no temp file is left", r["bak"] is None and r["tmps"] == [], (r["bak"], r["tmps"]))
    check("the user's file is as it was", _users_file_is_as_it_was(r), (r["before"], r["dst"]))


def test_a_failed_gold_write_exits_1():
    r = _overwrite_local_with_a_failing("gold")
    check("the temp write of the gold was the failing call", r["hits"] == ["open:colours.md"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("the user's file is byte-equal to before", _users_file_is_as_it_was(r), (r["before"], r["dst"]))


def test_a_failed_gold_write_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("gold")
    check("the temp write of the gold was the failing call", r["hits"] == ["open:colours.md"], r["hits"])
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_gold_write_leaves_the_users_file_untouched_with_no_bak():
    r = _overwrite_local_with_a_failing("gold")
    check("the temp write of the gold was the failing call", r["hits"] == ["open:colours.md"], r["hits"])
    check("the user's bytes are in colours.md, as before the call", _users_file_is_as_it_was(r), (r["before"], r["dst"]))
    check("the .bak made for this run is removed, and no temp file is left", r["bak"] is None and r["tmps"] == [],
          (r["bak"], r["tmps"]))


def test_a_failed_replace_exits_1():
    r = _overwrite_local_with_a_failing("replace")
    check("the os.replace onto colours.md was the failing call", r["hits"] == ["replace:colours.md"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("the user's file is byte-equal to before", _users_file_is_as_it_was(r), (r["before"], r["dst"]))


def test_a_failed_replace_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("replace")
    check("the os.replace onto colours.md was the failing call", r["hits"] == ["replace:colours.md"], r["hits"])
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_replace_leaves_no_bak_or_temp_file():
    r = _overwrite_local_with_a_failing("replace")
    check("the os.replace onto colours.md was the failing call", r["hits"] == ["replace:colours.md"], r["hits"])
    check("the .bak made for this run is removed, and no temp file is left", r["bak"] is None and r["tmps"] == [],
          (r["bak"], r["tmps"]))


def test_a_bak_that_cannot_be_removed_is_named_holding_the_users_bytes():
    r = _overwrite_local_with_a_failing("stuck-bak")
    check("the replace failed, then the removal of the .bak failed", r["hits"] == ["replace:colours.md", "unlink:colours.md.bak"],
          r["hits"])
    check("exit 1", r["rc"] == 1, r["rc"])
    check("one line names the path of the .bak", any(r["bak_path"] in ln for ln in r["said"].splitlines()), r["said"][-300:])
    check("colours.md.bak holds the user's edit, and colours.md is as it was",
          r["before"] is not None and b"my own navy" in r["before"] and r["bak"] == r["before"] and r["dst"] == r["before"],
          (r["before"], r["bak"], r["dst"]))


def test_a_temp_file_that_cannot_be_removed_is_named():
    r = _overwrite_local_with_a_failing("stuck-tmp")
    check("the replace failed, then the removal of the temp file failed",
          r["hits"] == ["replace:colours.md", "unlink:colours.md.tmp"], r["hits"])
    check("exit 1", r["rc"] == 1, r["rc"])
    check("one temp file is left, and one line names its path",
          len(r["tmps"]) == 1 and any(r["tmps"][0] in ln for ln in r["said"].splitlines()), (r["tmps"], r["said"][-300:]))
    check("the user's file is byte-equal to before, and no .bak is left", _users_file_is_as_it_was(r) and r["bak"] is None,
          (r["before"], r["dst"], r["bak"]))


def test_a_bak_that_cannot_be_removed_still_reports_the_write_error():
    r = _overwrite_local_with_a_failing("stuck-bak")
    check("the replace failed, then the removal of the .bak failed", r["hits"] == ["replace:colours.md", "unlink:colours.md.bak"],
          r["hits"])
    check("one line carries the write's OS error, and none the removal's",
          any(OS_ERROR_TEXT in ln for ln in r["said"].splitlines()) and "cannot be removed" not in r["said"], r["said"][-300:])


def test_a_failed_write_with_no_local_copy_leaves_an_existing_bak_alone():
    with tempfile.TemporaryDirectory() as t:
        gold = Path(t) / "gold.md"
        gold.write_bytes(b"gold")
        dst = Path(t) / "local" / "colours.md"
        dst.parent.mkdir()
        bak = dst.with_name("colours.md.bak")
        bak.write_bytes(b"an earlier saved copy")

        def failing(path, data):
            raise PermissionError(13, OS_ERROR_TEXT)

        raised = None
        with mock.patch.object(_atomic_io, "atomic_write_bytes", failing):
            try:
                it.overwrite_seeded_file(gold, dst)
            except OSError as e:
                raised = e
        check("the write's OSError reaches the caller", raised is not None and OS_ERROR_TEXT in str(raised), raised)
        check("the .bak that was there before is untouched", bak.is_file() and bak.read_bytes() == b"an earlier saved copy")
        check("no colours.md was created", not dst.exists())


def test_a_temp_file_left_by_a_failed_bak_write_is_named():
    r = _overwrite_local_with_a_failing("bak-stuck-tmp")
    check("the temp write of colours.md.bak was the failing call", r["hits"][:1] == ["open:colours.md.bak"], r["hits"])
    check("exit 1, and one temp file of colours.md.bak is left", r["rc"] == 1 and len(r["tmps"]) == 1
          and Path(r["tmps"][0]).name.startswith("colours.md.bak.tmp."), (r["rc"], r["tmps"]))
    check("one line names the path of that temp file", any(r["tmps"] and r["tmps"][0] in ln for ln in r["said"].splitlines()),
          r["said"][-300:])


def test_a_temp_file_left_by_a_failed_shipped_write_is_named():
    r = _overwrite_local_with_a_failing("shipped-stuck-tmp", NW._save_shipped)
    check("the temp write of colours.shipped.md was the failing call", r["hits"][:1] == ["open:colours.shipped.md"], r["hits"])
    check("exit 1, and one temp file of colours.shipped.md is left", r["rc"] == 1 and len(r["tmps"]) == 1
          and Path(r["tmps"][0]).name.startswith("colours.shipped.md.tmp."), (r["rc"], r["tmps"]))
    check("one line names the path of that temp file", any(r["tmps"] and r["tmps"][0] in ln for ln in r["said"].splitlines()),
          r["said"][-300:])


def test_a_stuck_temp_file_with_no_local_copy_is_named_not_claimed_as_nothing_written():
    r = _overwrite_local_with_a_failing("folder-stuck-tmp")
    check("the temp write of the gold was the failing call", r["hits"][:1] == ["open:colours.md"], r["hits"])
    check("exit 1", r["rc"] == 1, r["rc"])
    check("one temp file is left, and no colours.md exists", len(r["tmps"]) == 1 and r["dst"] is None, (r["tmps"], r["dst"]))
    check("the message does not say nothing was written", "nothing was written" not in r["said"], r["said"][-300:])
    check("one line names the path of the leftover temp file", any(r["tmps"] and r["tmps"][0] in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_replace_names_nothing_left_behind():
    r = _overwrite_local_with_a_failing("replace")
    check("the os.replace onto colours.md was the failing call", r["hits"] == ["replace:colours.md"], r["hits"])
    check("the .bak is gone and no temp file is left", r["bak"] is None and r["tmps"] == [], (r["bak"], r["tmps"]))
    check("the message names no file as left behind", "left behind" not in r["said"], r["said"][-300:])


def test_a_failed_write_says_the_users_copy_is_as_it_was_only_when_there_is_one():
    r = _overwrite_local_with_a_failing("gold")
    check("with a copy of the user's: the temp write of the gold failed, and the message says it is as it was",
          r["hits"] == ["open:colours.md"] and "your copy is as it was" in r["said"] and "nothing was written" not in r["said"],
          (r["hits"], r["said"][-300:]))
    r = _overwrite_local_with_a_failing("folder")
    check("with none: the temp write of the gold failed, and the message says nothing was written",
          r["hits"] == ["open:colours.md"] and "nothing was written" in r["said"] and "your copy is as it was" not in r["said"],
          (r["hits"], r["said"][-300:]))


def test_both_flags_with_empty_names_are_refused_as_a_pair():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "", "--save-shipped", "")
        said = p.stdout + p.stderr
        check("exit 2 from the refusal of the pair", p.returncode == 2 and "together" in said, (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_a_failed_temp_write_with_no_local_folder_exits_1_leaving_no_colours_or_temp_file():
    r = _overwrite_local_with_a_failing("folder")
    check("the temp write of the gold was the failing call", r["hits"] == ["open:colours.md"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("no colours.md exists, and no temp file is left", r["dst"] is None and r["tmps"] == [], (r["dst"], r["tmps"]))


def test_a_failed_temp_write_with_no_local_folder_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("folder")
    check("the temp write of the gold was the failing call", r["hits"] == ["open:colours.md"], r["hits"])
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_shipped_temp_write_exits_1():
    r = _overwrite_local_with_a_failing("shipped-temp", NW._save_shipped)
    check("the temp write of colours.shipped.md was the failing call", r["hits"] == ["open:colours.shipped.md"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("no colours.shipped.md and no temp file is left, and the user's file is byte-equal to before",
          r["shipped"] is None and r["tmps"] == [] and _users_file_is_as_it_was(r), (r["shipped"], r["tmps"]))


def test_a_failed_shipped_replace_exits_1():
    r = _overwrite_local_with_a_failing("shipped-replace", NW._save_shipped)
    check("the os.replace onto colours.shipped.md was the failing call", r["hits"] == ["replace:colours.shipped.md"], r["hits"])
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])
    check("no colours.shipped.md and no temp file is left, and the user's file is byte-equal to before",
          r["shipped"] is None and r["tmps"] == [] and _users_file_is_as_it_was(r), (r["shipped"], r["tmps"]))


def test_a_failed_shipped_write_message_names_the_file_with_the_os_error():
    for case in ("shipped-temp", "shipped-replace"):
        r = _overwrite_local_with_a_failing(case, NW._save_shipped)
        check(f"{case}: the fault fired", len(r["hits"]) == 1, r["hits"])
        check(f"{case}: one line names colours.shipped.md with the OS error",
              any("colours.shipped.md" in ln and OS_ERROR_TEXT in ln for ln in r["said"].splitlines()), r["said"][-300:])


# The three choices for an edited file, as the installer prints them (worked out by hand here, never by the code under test).
def _choices_for(name: str, shipped_name: str) -> list[str]:
    return [f"  {name}: you edited it, so the refresh left it as it is. Choose one:",
            f"    1. overwrite it with the shipped copy (yours is saved as {name}.bak): "
            f"new-wiki.py --phase docs --overwrite-local {name}",
            f"    2. save the shipped copy beside it as {shipped_name}: new-wiki.py --phase docs --save-shipped {name}",
            "    3. ignore it: do nothing, and your copy stays as it is"]


CHOICES_COLOURS = _choices_for("colours.md", "colours.shipped.md")
CHOICES_PAGE = _choices_for("review-page.html", "review-page.shipped.html")


def _has_block(text: str, block: list[str]) -> bool:
    """The lines of `block` come one after the other, in order, somewhere in `text`."""
    lines = text.splitlines()
    return any(lines[i:i + len(block)] == block for i in range(len(lines)))


def test_shipped_copy_name_puts_shipped_before_the_extension():
    check("colours.md is saved beside as colours.shipped.md", it.shipped_copy_name("colours.md") == "colours.shipped.md",
          it.shipped_copy_name("colours.md"))
    check("review-page.html as review-page.shipped.html", it.shipped_copy_name("review-page.html") == "review-page.shipped.html",
          it.shipped_copy_name("review-page.html"))


def test_edited_file_choices_gives_three_choices_with_a_command_per_file():
    got = it.edited_file_choices([KEPT_REL, PAGE_REL], [])
    check("the lines are the colours.md block, then the review-page.html block", got == CHOICES_COLOURS + CHOICES_PAGE, got)


def test_edited_file_choices_is_empty_when_nothing_is_kept():
    check("no kept file, no lines", it.edited_file_choices([], []) == [], it.edited_file_choices([], []))


def test_edited_file_choices_is_empty_when_the_list_has_a_problem():
    check("a broken list (kept is only a guess): no lines", it.edited_file_choices([KEPT_REL], [PROBLEM]) == [],
          it.edited_file_choices([KEPT_REL], [PROBLEM]))


def test_print_summary_prints_the_choices_under_the_edited_files():
    text = _summary_with(seed=[], kept=[KEPT_REL, PAGE_REL])  # an older toolset dict: no `problems` key
    lines = text.splitlines()
    check("each edited file keeps its `edited, kept` line, before the choices",
          "  edited, kept: colours.md" in lines and "  edited, kept: review-page.html" in lines
          and lines.index("  edited, kept: colours.md") < lines.index(CHOICES_COLOURS[0])
          and lines.index("  edited, kept: review-page.html") < lines.index(CHOICES_PAGE[0]), text[-900:])
    check("the three choices of each file are printed, in order", _has_block(text, CHOICES_COLOURS) and _has_block(text, CHOICES_PAGE),
          text[-900:])


def test_print_summary_prints_no_choices_when_the_list_has_a_problem():
    text = _summary_with(seed=[], kept=[KEPT_REL], problems=[PROBLEM])
    check("the edited file and the problem are still named", "edited, kept: colours.md" in text and PROBLEM in text, text[-500:])
    check("no choice and no command is printed", "--overwrite-local" not in text and "--save-shipped" not in text
          and "Choose one" not in text, text[-900:])


def test_phase_docs_prints_the_choices_for_an_edited_file():
    for label, extra in (("--check", ["--check"]), ("--dry-run", ["--dry-run"]), ("a refresh", [])):
        with tempfile.TemporaryDirectory() as t:
            root = _toolset_in(Path(t))
            pkg = _package_with_versions(Path(t))
            it.seed_toolset(pkg)
            (root / LOCAL_DIR / "colours.md").write_text(EDIT, encoding="utf-8")
            before = _snapshot(Path(t))
            p = _docs_phase_from(pkg, *extra)
            check(f"{label}: exit 0, as without the choices", p.returncode == 0, (p.returncode, p.stderr[-300:]))
            check(f"{label}: the edited file is named and the three choices follow",
                  "edited, kept: colours.md" in p.stdout and _has_block(p.stdout, CHOICES_COLOURS), p.stdout[-900:])
            check(f"{label}: every file under the temp folder has the same name and bytes", _snapshot(Path(t)) == before)


def test_phase_docs_prints_no_choices_when_the_list_has_a_problem():
    for label, extra, code in (("--check", ["--check"], 1), ("--dry-run", ["--dry-run"], 0), ("a refresh", [], 1)):
        with tempfile.TemporaryDirectory() as t:
            _root, pkg = _broken_toolset(t, "not JSON")
            p = _docs_phase_from(pkg, *extra)
            check(f"{label}: the edited file and the problem are named, so the run had both",
                  "edited, kept: colours.md" in p.stdout and "PROBLEM:" in p.stdout, p.stdout[-600:])
            check(f"{label}: no choice and no command is printed", "--overwrite-local" not in p.stdout
                  and "--save-shipped" not in p.stdout and "Choose one" not in p.stdout, p.stdout[-900:])
            check(f"{label}: the exit code is the one a broken list already gave ({code})", p.returncode == code, p.returncode)


def _install_summary_with_an_edited_file(t: str, **more) -> dict:
    """What install_tooling returns after a real refresh of a sandbox toolset whose colours.md the user edited."""
    root = _toolset_in(Path(t))
    pkg = _package_with_versions(Path(t))
    it.seed_toolset(pkg)
    (root / LOCAL_DIR / "colours.md").write_text(EDIT, encoding="utf-8")
    return _install_summary(it.seed_toolset(pkg), **more)


def _check_the_choices_are_printed(who: str, code: int, want: int, out: str, err: str) -> None:
    check(f"{who}: the exit code is the caller's own ({want})", code == want, (code, err[-300:]))
    check(f"{who}: the edited file is named", "  edited, kept: colours.md" in out.splitlines(), out[-900:])
    check(f"{who}: the three choices follow, with their commands", _has_block(out, CHOICES_COLOURS), out[-900:])


def test_phase_tooling_prints_the_choices_for_an_edited_file():
    with tempfile.TemporaryDirectory() as t:
        summary = _install_summary_with_an_edited_file(t)
        args = mock.Mock(tool="claude-code", dry_run=False, bootstrap_source=str(ROOT))
        out, err = io.StringIO(), io.StringIO()
        with (mock.patch.object(NW, "_install_tooling", return_value=summary),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            code = NW.phase_tooling(args)
        _check_the_choices_are_printed("--mode tooling", code, 0, out.getvalue(), err.getvalue())


def test_install_if_missing_prints_the_choices_for_an_edited_file():
    with tempfile.TemporaryDirectory() as t:
        # a refused skill stops phase_b right after the summary, so no project is scaffolded
        summary = _install_summary_with_an_edited_file(t, frontmatter_failed=[("skill x", ["bad frontmatter"])])
        args = types.SimpleNamespace(target_folder=str(Path(t) / "proj"), bootstrap_source=str(ROOT), project_name="proj",
                                     tool="claude-code", project_folder="stubs", research_folder="stubs",
                                     install_global_if_missing=True, dry_run=False)
        for name in ("skills_install", "vault_root", "registry", "llm_wiki_root"):
            setattr(args, name, None)
        out, err = io.StringIO(), io.StringIO()
        with (mock.patch.dict(os.environ, {"WIKI_TOOLING_DRY_RUN": "0"}),
              mock.patch.object(NW, "global_tooling_status", return_value={"state": "missing", "complete": False}),
              mock.patch.object(NW, "format_tooling_status", return_value=""),
              mock.patch.object(NW, "_install_tooling", return_value=summary),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            code = NW.phase_b(args)
        _check_the_choices_are_printed("--install-global-if-missing", code, 1, out.getvalue(), err.getvalue())
        check("--install-global-if-missing: it stopped at the refused skill, so the install ran and no project was made",
              "refused" in err.getvalue() and not (Path(t) / "proj").exists(), err.getvalue()[-300:])


def test_wiki_upgrade_prints_the_choices_for_an_edited_file():
    spec = importlib.util.spec_from_file_location("wiki_upgrade_under_test", ROOT / "scripts" / "wiki-upgrade.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory() as t:
        summary = _install_summary_with_an_edited_file(t)
        out, err = io.StringIO(), io.StringIO()
        with (mock.patch.object(mod, "install_tooling", return_value=summary),
              mock.patch.object(mod, "derive_bootstrap_source", return_value=ROOT),
              mock.patch.object(sys, "argv", ["wiki-upgrade.py"]),
              contextlib.redirect_stdout(out), contextlib.redirect_stderr(err)):
            code = mod.main()
        _check_the_choices_are_printed("wiki-upgrade.py", code, 0, out.getvalue(), err.getvalue())


class _StdinThatMayNotBeRead:
    """A stdin that raises on any read and records it in ``reads``: the install must never ask a question, and a read
    that the code under test catches and swallows still shows there."""

    def __init__(self):
        self.reads: list[str] = []

    def _refuse(self, name: str, *_args):
        self.reads.append(name)
        raise AssertionError(f"the install read stdin ({name})")

    read = partialmethod(_refuse, "read")
    readline = partialmethod(_refuse, "readline")
    readlines = partialmethod(_refuse, "readlines")
    fileno = partialmethod(_refuse, "fileno")
    __iter__ = partialmethod(_refuse, "__iter__")
    __next__ = partialmethod(_refuse, "__next__")


def test_the_install_never_reads_stdin():
    with tempfile.TemporaryDirectory() as t:
        root = _toolset_in(Path(t))
        pkg = _package_with_versions(Path(t))
        it.seed_toolset(pkg)
        (root / LOCAL_DIR / "colours.md").write_text(EDIT, encoding="utf-8")
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        cmd = [sys.executable, str(ROOT / "scripts" / "new-wiki.py"), "--phase", "docs", "--bootstrap-source", str(pkg)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env, stdin=subprocess.DEVNULL)
        check("a refresh with stdin closed and an edited file: exit 0, no traceback", p.returncode == 0
              and "Traceback" not in p.stderr, (p.returncode, p.stderr[-300:]))
        check("a refresh with stdin closed: the three choices are printed", _has_block(p.stdout, CHOICES_COLOURS), p.stdout[-900:])
        stdin = _StdinThatMayNotBeRead()
        with mock.patch.object(sys, "stdin", stdin):
            it.seed_toolset(pkg)  # a second refresh, over the edited file
            text = _summary_with(seed=[], kept=[KEPT_REL])
        check("print_summary with a stdin that raises on any read: the choices are printed",
              _has_block(text, CHOICES_COLOURS), text[-900:])
        check("print_summary made no read of stdin, not even one it caught", stdin.reads == [], stdin.reads)


def _save_shipped_via_cli(pkg: Path, *extra: str) -> subprocess.CompletedProcess:
    return _docs_phase_from(pkg, "--save-shipped", *extra)


def test_save_shipped_writes_the_gold_beside_the_edit():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _save_shipped_via_cli(pkg, "colours.md")
        want = dict(before)
        want[root.relative_to(Path(t)).as_posix() + "/" + LOCAL_DIR + "/colours.shipped.md"] = _gold(pkg, "colours.md").read_bytes()
        check("exit 0", p.returncode == 0, (p.returncode, p.stdout[-300:], p.stderr[-300:]))
        check("the gold is beside the user's file as colours.shipped.md, and no other file changed or appeared",
              _snapshot(Path(t)) == want, sorted(set(_snapshot(Path(t))) ^ set(want)))


def test_save_shipped_keeps_the_extension_of_an_html_file():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        p = _save_shipped_via_cli(pkg, "review-page.html")
        beside = root / LOCAL_DIR / "review-page.shipped.html"
        check("exit 0 and review-page.shipped.html holds the gold", p.returncode == 0 and beside.is_file()
              and beside.read_bytes() == _gold(pkg, "review-page.html").read_bytes(), (p.returncode, p.stderr[-300:]))


def test_save_shipped_refuses_when_the_shipped_copy_exists():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        (root / LOCAL_DIR / "colours.shipped.md").write_text("my merge of an earlier shipped copy\n", encoding="utf-8")
        before = _snapshot(Path(t))
        p = _save_shipped_via_cli(pkg, "colours.md")
        said = p.stdout + p.stderr
        check("exit 2 naming colours.shipped.md and saying to move it aside",
              p.returncode == 2 and "colours.shipped.md" in said and "move it aside" in said, (p.returncode, said[-300:]))
        check("nothing was written or renamed, so the earlier copy is kept", _snapshot(Path(t)) == before)


def test_save_shipped_refuses_when_there_is_no_local_copy():
    with tempfile.TemporaryDirectory() as t:
        root, pkg = _stale_toolset_with_an_edit(t)
        (root / LOCAL_DIR / "colours.md").unlink()
        before = _snapshot(Path(t))
        p = _save_shipped_via_cli(pkg, "colours.md")
        said = p.stdout + p.stderr
        check("exit 2 naming colours.md, from a refusal of its own", p.returncode == 2 and "colours.md" in said
              and "--save-shipped" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_save_shipped_refuses_a_name_outside_the_seeded_list():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for name in ("README.md", "../x", ""):
            p = _save_shipped_via_cli(pkg, name)
            said = p.stdout + p.stderr
            check(f"{name!r}: exit 2 naming the four valid names",
                  p.returncode == 2 and all(n in said for n in SEEDED), (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_save_shipped_with_overwrite_local_is_refused():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _docs_phase_from(pkg, "--overwrite-local", "colours.md", "--save-shipped", "colours.md")
        said = p.stdout + p.stderr
        check("exit 2 from a refusal naming both options", p.returncode == 2 and "--overwrite-local" in said
              and "--save-shipped" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        check("nothing was written or renamed", _snapshot(Path(t)) == before)


def test_save_shipped_with_check_is_refused():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _save_shipped_via_cli(pkg, "colours.md", "--check")
        said = p.stdout + p.stderr
        check("exit 2 from a refusal of its own, not from an unknown option",
              p.returncode == 2 and "--save-shipped" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_save_shipped_outside_phase_docs_is_refused():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for label, extra in (("--mode status", ["--mode", "status"]), ("no phase or mode", [])):
            p = _new_wiki(*extra, "--bootstrap-source", str(pkg), "--save-shipped", "colours.md")
            said = p.stdout + p.stderr
            check(f"{label}: exit 2 from a refusal of its own, not from an unknown option",
                  p.returncode == 2 and "--save-shipped" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_an_empty_save_shipped_name_is_refused_with_check_or_without_phase_docs():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        for label, extra in (("--phase docs --check", ["--phase", "docs", "--check"]), ("--mode status", ["--mode", "status"])):
            p = _new_wiki(*extra, "--bootstrap-source", str(pkg), "--save-shipped", "")
            said = p.stdout + p.stderr
            check(f"{label}: exit 2 from a refusal naming --save-shipped, not from an unknown option",
                  p.returncode == 2 and "--save-shipped" in said and "unrecognized" not in said, (p.returncode, said[-300:]))
        p = _new_wiki("--phase", "docs", "--bootstrap-source", str(pkg), "--save-shipped", "")
        said = p.stdout + p.stderr
        check("--phase docs alone: exit 2 naming the four valid names, so the empty name itself is refused",
              p.returncode == 2 and all(n in said for n in SEEDED), (p.returncode, said[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


def test_save_shipped_dry_run_changes_nothing():
    with tempfile.TemporaryDirectory() as t:
        _root, pkg = _stale_toolset_with_an_edit(t)
        before = _snapshot(Path(t))
        p = _save_shipped_via_cli(pkg, "colours.md", "--dry-run")
        check("exit 0 and a line saying it would write colours.shipped.md",
              p.returncode == 0 and "would" in p.stdout and "colours.shipped.md" in p.stdout, (p.returncode, p.stdout[-300:]))
        check("nothing was written", _snapshot(Path(t)) == before)


TESTS = (test_seed_writes_the_four_files_from_the_gold,test_status_lists_the_four_missing_files_as_seed,
         test_phase_docs_check_lists_the_four_missing_files,
         test_one_failed_copy_is_listed_failed_the_other_three_are_written,
         test_dry_run_lists_the_four_files_writing_nothing,
         test_an_edited_file_is_kept_untouched, test_a_user_file_in_local_is_in_no_list,
         test_a_copy_equal_to_a_caught_up_gold_is_in_no_list, test_print_summary_prints_edited_kept,
         test_format_tooling_status_prints_edited_kept_when_current, test_phase_docs_prints_edited_kept,
         test_text_fingerprint_ignores_the_line_ending, test_an_untouched_copy_follows_a_newer_gold,
         test_a_replaced_older_copy_is_reported_as_replaced_not_seeded,
         test_seeded_gold_alone_keeps_toolset_docs_out_of_not_checked,
         test_a_package_with_only_seeded_gold_reads_not_checked_overall,
         test_mode_status_exits_3_for_a_package_with_only_seeded_gold,
         test_an_edited_copy_is_kept_when_the_gold_moves,
         test_overwrite_local_replaces_the_edit_with_the_gold_keeping_a_bak,
         test_overwrite_local_refuses_a_name_outside_the_seeded_list,
         test_overwrite_local_of_a_missing_copy_claims_no_saved_copy,
         test_overwrite_local_refuses_when_the_bak_exists, test_overwrite_local_dry_run_changes_nothing,
         test_overwrite_local_with_check_is_refused, test_overwrite_local_outside_phase_docs_is_refused,
         test_a_valid_list_has_no_problems, test_a_package_with_no_seeded_gold_needs_no_list,
         test_a_broken_list_is_named_in_problems, test_a_broken_list_keeps_every_copy_that_differs_from_the_gold,
         test_a_broken_list_is_listed_in_failed, test_a_broken_list_does_not_stop_a_missing_file_being_created,
         test_phase_docs_check_exits_1_for_a_broken_list_naming_it,
         test_phase_docs_refresh_exits_1_for_a_broken_list_naming_it,
         test_format_tooling_status_prints_problems_when_current, test_print_summary_prints_problems,
         test_print_summary_prints_the_seed_count,
         test_an_entry_that_is_not_exactly_64_lowercase_hex_is_a_broken_list,
         test_a_name_mapped_to_an_empty_string_or_object_is_a_broken_list,
         test_a_package_with_no_local_readme_still_seeds_a_fresh_toolset,
         test_overwrite_local_writes_the_gold_into_a_toolset_with_no_local_folder,
         test_overwrite_local_says_where_it_saved_the_edit,
         test_an_empty_overwrite_local_name_is_refused_with_check_or_without_phase_docs,
         test_check_with_a_broken_list_does_not_end_on_is_current,
         test_a_broken_list_prints_a_problem_line_whatever_the_run_mode,
         test_the_problem_line_has_one_label_in_every_output, test_a_deeply_nested_list_is_a_named_problem_not_a_crash,
         test_a_list_that_is_not_json_names_the_parsers_error,
         test_overwrite_local_dry_run_with_no_local_copy_claims_no_saved_copy,
         test_overwrite_local_dry_run_with_no_local_copy_names_where_it_would_write,
         test_a_dry_run_with_a_broken_list_does_not_end_on_a_success_line,
         test_the_status_line_counts_the_files_to_seed,
         test_a_failed_bak_copy_exits_1, test_a_failed_bak_copy_message_names_the_file_with_the_os_error,
         test_a_failed_bak_copy_leaves_no_bak_with_the_users_file_intact,
         test_a_failed_gold_write_exits_1, test_a_failed_gold_write_message_names_the_file_with_the_os_error,
         test_a_failed_gold_write_leaves_the_users_file_untouched_with_no_bak,
         test_a_failed_replace_exits_1, test_a_failed_replace_message_names_the_file_with_the_os_error,
         test_a_failed_replace_leaves_no_bak_or_temp_file,
         test_a_bak_that_cannot_be_removed_is_named_holding_the_users_bytes,
         test_a_temp_file_that_cannot_be_removed_is_named,
         test_a_bak_that_cannot_be_removed_still_reports_the_write_error,
         test_a_failed_write_with_no_local_copy_leaves_an_existing_bak_alone,
         test_a_temp_file_left_by_a_failed_bak_write_is_named, test_a_temp_file_left_by_a_failed_shipped_write_is_named,
         test_a_stuck_temp_file_with_no_local_copy_is_named_not_claimed_as_nothing_written,
         test_a_failed_replace_names_nothing_left_behind,
         test_a_failed_write_says_the_users_copy_is_as_it_was_only_when_there_is_one,
         test_both_flags_with_empty_names_are_refused_as_a_pair,
         test_a_failed_temp_write_with_no_local_folder_exits_1_leaving_no_colours_or_temp_file,
         test_a_failed_temp_write_with_no_local_folder_names_the_file_with_the_os_error,
         test_a_failed_shipped_temp_write_exits_1, test_a_failed_shipped_replace_exits_1,
         test_a_failed_shipped_write_message_names_the_file_with_the_os_error,
         test_shipped_copy_name_puts_shipped_before_the_extension,
         test_edited_file_choices_gives_three_choices_with_a_command_per_file,
         test_edited_file_choices_is_empty_when_nothing_is_kept,
         test_edited_file_choices_is_empty_when_the_list_has_a_problem,
         test_print_summary_prints_the_choices_under_the_edited_files,
         test_print_summary_prints_no_choices_when_the_list_has_a_problem,
         test_phase_docs_prints_the_choices_for_an_edited_file,
         test_phase_docs_prints_no_choices_when_the_list_has_a_problem,
         test_phase_tooling_prints_the_choices_for_an_edited_file,
         test_install_if_missing_prints_the_choices_for_an_edited_file,
         test_wiki_upgrade_prints_the_choices_for_an_edited_file, test_the_install_never_reads_stdin,
         test_save_shipped_writes_the_gold_beside_the_edit, test_save_shipped_keeps_the_extension_of_an_html_file,
         test_save_shipped_refuses_when_the_shipped_copy_exists, test_save_shipped_refuses_when_there_is_no_local_copy,
         test_save_shipped_refuses_a_name_outside_the_seeded_list, test_save_shipped_with_overwrite_local_is_refused,
         test_save_shipped_with_check_is_refused, test_save_shipped_outside_phase_docs_is_refused,
         test_an_empty_save_shipped_name_is_refused_with_check_or_without_phase_docs,
         test_save_shipped_dry_run_changes_nothing)


def _run(fn):
    """Run one test function; every check it records is named after it, and a crash is a failed check, not the end."""
    first = len(results)
    try:
        with _seeded_toolset.config_restored():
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
