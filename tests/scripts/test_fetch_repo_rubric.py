#!/usr/bin/env python3
"""Checks for task #244 (fix round 4): wiki-fetch-repo.py prints the tier rubric and confidence scale after it saves a
raw, as `wiki-update.py --fetch-only` and `--check-duplicate` do. Never shipped.

    uv run python tests/scripts/test_fetch_repo_rubric.py    # exit 0 = every check passed

Why: in the paid red-green run Sonnet skipped `wiki-update.py --check-duplicate <raw>` (the step that prints the rubric)
after fetching a repo in 4 of 5 repo runs, so it chose --tier and --confidence without the rubric in front of it. The
rubric is read from the frontmatter spec through the one shared function; a sentinel spec in a throwaway toolset stands in
for it. A local git repo plays GitHub (`--clone-from`), so no check touches the network.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
URL = "https://github.com/example/demo-rubric"
SPEC_NAME = "wiki-frontmatter-best-practices.md"
SENTINEL = "SENTINEL-RUBRIC-LINE-4417"
SPEC = f"# spec\n\n### tier rubric\n\n{SENTINEL}\ntier 1: a thing\n\n### review cadence\n\nafter the rubric\n"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def make_repo(td: Path) -> Path:
    repo = td / "demo-rubric"
    (repo / "src").mkdir(parents=True)
    (repo / "README.md").write_text("# Demo\n\nA demo repo.\n", encoding="utf-8")
    (repo / "src" / "main.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    nohooks = td / "nohooks"  # this machine's global pre-commit hook refuses a commit that stages a script
    nohooks.mkdir()
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "i"]):
        subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", *args], capture_output=True)
    return repo


def toolset(td: Path, with_spec: bool) -> dict:
    """A machine config whose registry puts the global toolset under `td`; the sentinel spec is planted when asked.
    Returns the environment for a fetcher run."""
    vault = td / "tvault"
    (vault / "notebooks").mkdir(parents=True)
    registry = vault / "linked-notebooks.json"
    registry.write_text(json.dumps({"notebooks": {"other": {"root": "notebooks/other"}}}), encoding="utf-8")
    cfg = td / "wiki-config.json"
    cfg.write_text(json.dumps({"registry": registry.as_posix()}), encoding="utf-8")
    if with_spec:
        spec = vault / "notebooks" / "global-toolset" / "wiki" / "best-practices" / "framework" / SPEC_NAME
        spec.parent.mkdir(parents=True)
        spec.write_text(SPEC, encoding="utf-8")
    return {**os.environ, "WIKI_GLOBAL_CONFIG": str(cfg)}


def fetch(td: Path, repo: Path, env: dict, scripts: Path = SCRIPTS, clone_from: Path | None = None, *extra: str):
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True, exist_ok=True)
    return subprocess.run([sys.executable, str(scripts / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb",
                           "--url", URL, "--clone-from", str(clone_from or repo), "--ingested-by", "test", *extra],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=180)


def fetcher_prints_the_rubric_block_after_saving_a_raw():
    name = "fetcher_prints_the_rubric_block_after_saving_a_raw"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        spec = td / "tvault" / "notebooks" / "global-toolset" / "wiki" / "best-practices" / "framework" / SPEC_NAME
        p = fetch(td, make_repo(td), toolset(td, True))
    out = p.stdout
    check(f"{name}: exit 0", p.returncode == 0, (out + p.stderr)[-400:])
    head = out.find("--- tier rubric and confidence scale, from ")
    foot = out.find("--- end of tier rubric ---")
    check(f"{name}: the header, the spec's rubric text and the footer, in that order",
          0 <= head < out.find(SENTINEL) < foot, out[-500:])
    check(f"{name}: the header names the spec it was read from", spec.name in out[head:out.find("\n", head)],
          out[head:head + 300])
    check(f"{name}: the text after the rubric heading's section is not printed", "after the rubric" not in out, out[-300:])
    check(f"{name}: the rubric comes after the saved raw and its raw_path line",
          0 <= out.find("raw_path=") < head, out[-500:])


def fetcher_prints_no_rubric_when_it_exits_non_zero():
    name = "fetcher_prints_no_rubric_when_it_exits_non_zero"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        repo = make_repo(td)
        env = toolset(td, True)
        cloned = fetch(td, repo, env, clone_from=td / "no-such-repo")
        over = fetch(td, repo, env, SCRIPTS, None, "--max-kb", "0.0001")
    for label, p, code in (("clone failure", cloned, 3), ("prose over --max-kb", over, 4)):
        check(f"{name}: {label} exits {code}", p.returncode == code, (p.stdout + p.stderr)[-300:])
        check(f"{name}: {label} prints no rubric", SENTINEL not in p.stdout and "tier rubric" not in p.stdout.lower(),
              p.stdout[-300:])


def fetcher_names_the_missing_spec_when_the_rubric_cannot_be_found():
    name = "fetcher_names_the_missing_spec_when_the_rubric_cannot_be_found"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        # scripts copied beside no framework-docs/, and a toolset with no spec: neither place the lookup reads holds one
        bare = td / "bare" / "scripts"
        shutil.copytree(SCRIPTS, bare, ignore=shutil.ignore_patterns("__pycache__"))
        p = fetch(td, make_repo(td), toolset(td, False), bare)
    out = p.stdout
    check(f"{name}: exit 0 (the raw is saved all the same)", p.returncode == 0, (out + p.stderr)[-400:])
    line = next((ln for ln in out.splitlines() if ln.startswith("tier rubric: not found (")), "")
    check(f"{name}: the 'tier rubric: not found' line with the places it looked and the way out",
          SPEC_NAME in line and line.endswith("); open the frontmatter spec before choosing --tier"), out[-400:])
    check(f"{name}: no rubric block", "--- tier rubric and confidence scale" not in out, out[-300:])


TESTS = (
    fetcher_prints_the_rubric_block_after_saving_a_raw,
    fetcher_prints_no_rubric_when_it_exits_non_zero,
    fetcher_names_the_missing_spec_when_the_rubric_cannot_be_found,
)


def run(test):
    try:
        test()
    except Exception as exc:  # a crashed test is a failed test, named
        check(f"{test.__name__}: raised {exc!r}", False)


for t in TESTS:
    run(t)

failed = [n for ok, n in results if not ok]
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
