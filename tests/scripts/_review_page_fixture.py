"""Setup shared by test_review_page.py and test_review_page_browser.py: a temporary project whose config names a
temporary notebook, a run folder with its data file and report, and a templates folder copied from the gold files.
The builder (scripts/wiki-review-page.py) runs on it as a subprocess, the way the skill calls it. Never shipped."""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "wiki-review-page.py"
GOLD = ROOT / "seed" / "best-practices-local"
NOTEBOOK = "nb"
RUN_ID = "2026-12-22-01"
CHOICES = ["Discuss", "Card", "Hand off", "Nothing for us"]
HOSTILE_TITLE = "Gamma </script> %DATA% \\1 <b>title</b>"
BLANK = re.compile(r"%(?:C:[a-z0-9-]+|[A-Z][A-Z0-9_]*)%")  # a layout blank, filled or not

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = "") -> None:
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


@dataclass
class Site:
    proj: Path
    nb: Path
    run: Path
    templates: Path


def entry(nb: Path, place: str, slug: str, title: str, url: str, target_folder: str | None = None) -> Path:
    """One entry file at <nb>/<place>/<slug>.md, with its sidecar when `target_folder` is given."""
    folder = nb / place
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{slug}.md"
    quoted = title.replace("\\", "\\\\").replace('"', '\\"')
    path.write_text(f'---\ntitle: "{quoted}"\nsource_url: {url}\n---\n\n# {title}\n', encoding="utf-8")
    if target_folder is not None:
        path.with_suffix(".proposed_metadata.json").write_text(json.dumps({"target_folder": target_folder}),
                                                               encoding="utf-8")
    return path


def row(slug: str, **over: object) -> dict:
    base: dict = {"slug": slug, "line": f"{slug} says this", "sub": f"we should use {slug}", "st": "Staged", "w": 0,
                  "pick": "Card", "why": "it is small", "opts": list(CHOICES), "body": [f"{slug} body", ["one", "two"]]}
    return {**base, **over}


def data(rows: list[dict], **over: object) -> dict:
    base: dict = {
        "blanks": {"PROJECT": "Proj <x>", "TITLE": "Ingest review", "SEARCH": 'a "quoted" search', "H1": "Ingest review",
                   "INTRO": "Cycle in nb.", "HOW": "Mark each row.", "TABLEHEAD": "What we ingested",
                   "COLT": "What it says", "EXTRA": ""},
        "figs": [{"v": len(rows), "l": "ingested", "hot": 1}],
        "rows": rows,
    }
    return {**base, **over}


def write_data(site: Site, content: object) -> None:
    text = content if isinstance(content, str) else json.dumps(content)
    (site.run / "review-page-data.txt").write_text(text, encoding="utf-8")


@contextlib.contextmanager
def site() -> Iterator[Site]:
    """Three entries: two staged (folders research/tooling and research/active), one filed (research/tooling)."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        nb = tmp / "vault" / "notebooks" / NOTEBOOK
        run = nb / "_inbox" / "reports" / "2026-12-22" / RUN_ID
        run.mkdir(parents=True)
        (nb / "wiki").mkdir()
        registry = tmp / "vault" / "linked-notebooks.json"
        registry.write_text(json.dumps({"notebooks": {NOTEBOOK: {"root": f"notebooks/{NOTEBOOK}"}}}), encoding="utf-8")
        proj = tmp / "proj"
        (proj / ".claude").mkdir(parents=True)
        (proj / ".claude" / "wiki-config.json").write_text(
            json.dumps({"notebook": NOTEBOOK, "registry": registry.as_posix()}), encoding="utf-8")
        templates = tmp / "templates"
        shutil.copytree(GOLD, templates)
        entry(nb, "_inbox/proposed", "beta-tool", "Beta tool", "http://example.com/beta", "research/tooling")
        entry(nb, "_inbox/proposed", "alpha-agent", "Alpha agent", "https://example.com/alpha", "research/active")
        entry(nb, "wiki/research/tooling", "gamma-filed", HOSTILE_TITLE, "https://example.com/gamma")
        s = Site(proj, nb, run, templates)
        write_data(s, data([row("beta-tool"), row("alpha-agent", st="Held: unsure", w=1), row("gamma-filed")]))
        (run / f"{RUN_ID}-run-cycle-report.md").write_text("# Wiki Cycle Report\n\nAll fine.\n", encoding="utf-8")
        yield s


def build(s: Site, topic: str = NOTEBOOK) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), "--topic", topic, "--run-folder", str(s.run),
                           "--templates", str(s.templates)], cwd=s.proj, capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def page(s: Site) -> str:
    return (s.run / "review-page.html").read_text(encoding="utf-8")


def page_data(s: Site) -> dict:
    """The object the page's script reads as D."""
    found = re.search(r"^const D=(.*);$", page(s), re.MULTILINE)
    assert found, "no `const D=...;` line in the page"
    return json.loads(found.group(1))


def snapshot(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


def run_tests(tests: tuple[Callable[[], None], ...]) -> int:
    """Run the tests named on the command line (all with none); a crash is a failed check named after its test."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")
    wanted = set(sys.argv[1:])
    for fn in tests:
        if wanted and fn.__name__ not in wanted:
            continue
        first = len(results)
        try:
            fn()
        except Exception as e:  # a crash is a failed check, not the end of the file
            check(f"raised {type(e).__name__}: {e}", False)
        results[first:] = [(ok, f"{fn.__name__}: {name}") for ok, name in results[first:]]
    failed = [n for ok, n in results if not ok]
    for ok, n in results:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed or not results else 0
