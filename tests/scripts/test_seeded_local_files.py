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
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path
from unittest import mock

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
    summary = {"scripts_copied": 0, "helpers_copied": 0, "skills_installed": 0, "scripts_dest": "s",
               "skills_dest": "k", "scripts_dest_value": "s",
               "toolset": {"add": [], "replace": [], "remove": [], "seed": [], "kept": [KEPT_REL],
                           "registered": "already", "root": "r", "failed": []}}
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
        check("the untouched copy is listed in seed, and the toolset is stale",
              before["seed"] == [PAGE_REL] and before["state"] == "stale", before)
        st = it.seed_toolset(pkg)
        check("the refresh replaced it with the new gold",
              (root / PAGE_REL).read_text(encoding="utf-8") == "gold review-page.html, second version\n")
        check("it is not named as kept", st.get("kept") == [], st.get("kept"))
        after = it.toolset_status(pkg, root)
        check("the status afterwards is current, with nothing to seed", after["state"] == "current" and after["seed"] == [], after)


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
    summary = {"scripts_copied": 0, "helpers_copied": 0, "skills_installed": 0, "scripts_dest": "s",
               "skills_dest": "k", "scripts_dest_value": "s",
               "toolset": {"add": [], "replace": [], "remove": [], "registered": "already", "root": "r", "failed": [],
                           **toolset_keys}}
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
    """new-wiki.py loaded in this process, so its calls to shutil and os can be patched."""
    spec = importlib.util.spec_from_file_location("new_wiki_under_test", ROOT / "scripts" / "new-wiki.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _overwrite_local_with_a_failing(case: str) -> dict:
    """Run --overwrite-local colours.md in this process with one OS call made to fail, and report what came back and
    what is on disk. case: `bak` (the copy to colours.md.bak fails after writing part of it), `gold` (the write of the
    gold fails after truncating the user's file), `restore` (that, and putting the user's copy back fails too), `mkdir`
    (the local/ folder cannot be made; the toolset has no local/ folder yet)."""
    nw = _new_wiki_module()
    real_copy, real_mkdir = shutil.copyfile, Path.mkdir

    def fail():
        return PermissionError(13, OS_ERROR_TEXT)

    def fake_copy(src, dst, *a, **k):
        is_bak = str(dst).endswith(".bak")
        if case == "bak" and is_bak:
            Path(dst).write_bytes(b"part")
            raise fail()
        if case in ("gold", "restore") and not is_bak:
            Path(dst).write_bytes(b"")
            raise fail()
        return real_copy(src, dst, *a, **k)

    def fake_mkdir(self, *a, **k):
        if case == "mkdir" and self.as_posix().endswith(LOCAL_DIR):
            raise fail()
        return real_mkdir(self, *a, **k)

    def fake_replace(src, dst):
        raise PermissionError(13, "the user's copy cannot be put back")

    with tempfile.TemporaryDirectory() as t:
        if case == "mkdir":
            root = _toolset_in(Path(t))
            pkg = _package_with_versions(Path(t))
        else:
            root, pkg = _stale_toolset_with_an_edit(t)
        dst = root / LOCAL_DIR / "colours.md"
        bak = dst.with_name("colours.md.bak")
        before = dst.read_bytes() if dst.is_file() else None
        args = types.SimpleNamespace(overwrite_local="colours.md", dry_run=False)
        err, out = io.StringIO(), io.StringIO()
        patches = [mock.patch.object(shutil, "copyfile", fake_copy), mock.patch.object(Path, "mkdir", fake_mkdir)]
        if case == "restore":
            patches.append(mock.patch.object(os, "replace", fake_replace))
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out), contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            try:
                rc = nw._overwrite_local(args, pkg)
            except Exception as e:  # a traceback escaping is a failed check below, not a crash of the test
                rc = f"raised {type(e).__name__}: {e}"
        return {"rc": rc, "said": err.getvalue() + out.getvalue(), "before": before,
                "dst": dst.read_bytes() if dst.is_file() else None,
                "bak": bak.read_bytes() if bak.is_file() else None, "bak_path": bak.as_posix(), "dst_path": dst.as_posix()}


def test_a_failed_bak_copy_exits_1():
    r = _overwrite_local_with_a_failing("bak")
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])


def test_a_failed_bak_copy_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("bak")
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_bak_copy_leaves_no_bak_with_the_users_file_intact():
    r = _overwrite_local_with_a_failing("bak")
    check("the half-made .bak is gone", r["bak"] is None, r["bak"])
    check("the user's file is as it was", r["before"] is not None and b"my own navy" in r["before"] and r["dst"] == r["before"],
          (r["before"], r["dst"]))


def test_a_failed_gold_write_exits_1():
    r = _overwrite_local_with_a_failing("gold")
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])


def test_a_failed_gold_write_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("gold")
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_gold_write_puts_the_users_copy_back_leaving_no_bak():
    r = _overwrite_local_with_a_failing("gold")
    check("the user's bytes are back in colours.md, though the write had truncated it",
          r["before"] is not None and b"my own navy" in r["before"] and r["dst"] == r["before"], (r["before"], r["dst"]))
    check("the .bak is gone, since the copy it saved is back", r["bak"] is None, r["bak"])


def test_a_failed_put_back_exits_1():
    r = _overwrite_local_with_a_failing("restore")
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])


def test_a_failed_put_back_message_names_the_file_with_the_bak_path():
    r = _overwrite_local_with_a_failing("restore")
    check("one line names the path of colours.md and the path of the saved copy",
          any(r["dst_path"] + ":" in ln and r["bak_path"] in ln for ln in r["said"].splitlines()), r["said"][-300:])


def test_a_failed_put_back_keeps_the_bak_with_the_users_bytes():
    r = _overwrite_local_with_a_failing("restore")
    check("colours.md.bak still holds the user's edit",
          r["before"] is not None and b"my own navy" in r["before"] and r["bak"] == r["before"], (r["before"], r["bak"]))


def test_a_failed_local_folder_exits_1():
    r = _overwrite_local_with_a_failing("mkdir")
    check("exit 1, no traceback", r["rc"] == 1, r["rc"])


def test_a_failed_local_folder_message_names_the_file_with_the_os_error():
    r = _overwrite_local_with_a_failing("mkdir")
    check("one line names colours.md with the OS error", any("colours.md" in ln and OS_ERROR_TEXT in ln
          for ln in r["said"].splitlines()), r["said"][-300:])


TESTS = (test_seed_writes_the_four_files_from_the_gold,test_status_lists_the_four_missing_files_as_seed,
         test_phase_docs_check_lists_the_four_missing_files,
         test_one_failed_copy_is_listed_failed_the_other_three_are_written,
         test_dry_run_lists_the_four_files_writing_nothing,
         test_an_edited_file_is_kept_untouched, test_a_user_file_in_local_is_in_no_list,
         test_a_copy_equal_to_a_caught_up_gold_is_in_no_list, test_print_summary_prints_edited_kept,
         test_format_tooling_status_prints_edited_kept_when_current, test_phase_docs_prints_edited_kept,
         test_text_fingerprint_ignores_the_line_ending, test_an_untouched_copy_follows_a_newer_gold,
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
         test_a_failed_gold_write_puts_the_users_copy_back_leaving_no_bak,
         test_a_failed_put_back_exits_1, test_a_failed_put_back_message_names_the_file_with_the_bak_path,
         test_a_failed_put_back_keeps_the_bak_with_the_users_bytes,
         test_a_failed_local_folder_exits_1, test_a_failed_local_folder_message_names_the_file_with_the_os_error)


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
