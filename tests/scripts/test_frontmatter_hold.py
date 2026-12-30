#!/usr/bin/env python3
"""Checks that a staged entry whose own frontmatter does not parse is held by wiki-promote.py (task #312). Never
shipped.

    uv run python tests/scripts/test_frontmatter_hold.py    # exit 0 = every check passed

Once `wiki-promote --check` said "88 staged, 0 held" while one entry had a title with unescaped inner double
quotes: the script judged an entry by its sidecar only, so the entry was promoted and only the lint caught it. Now both
places that judge a staged entry run the lint's `check_frontmatter_loadable` too, and an ERROR holds the entry like a
bad sidecar (HELD, exit 4; `--check` exit 1). A WARNING holds nothing. No network: qmd is a stand-in.
"""
from __future__ import annotations

import ast
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # a failed check's detail quotes the script's output
SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def entry(title: str, extra: str = "") -> str:
    return (f'---\ntitle: "{title}"\ndate: 2026-10-22\ntier: 3\nconfidence: medium\ntags: [t, test, hold]\n{extra}'
            f"status: proposed\n---\n\n# Entry\n\n## TL;DR\n\nAn entry.\n\n## Related\n\n- [Old A](old-a.md)\n")


def line_about(out: str, marker: str, slug: str) -> str:
    """The one output line that carries `marker` for `slug`, or "" (none, or more than one)."""
    found = [ln for ln in out.splitlines() if marker in ln and f"{slug}.md" in ln]
    return found[0] if len(found) == 1 else ""


with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    if os.name == "nt":
        qmd = tmp / "fake-qmd.cmd"
        qmd.write_text("@echo off\r\necho Done! Embedded 0 chunks\r\n", encoding="utf-8")
    else:
        qmd = tmp / "fake-qmd"
        qmd.write_text('#!/bin/sh\necho "Done! Embedded 0 chunks"\n', encoding="utf-8")
        qmd.chmod(0o755)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "WIKI_QMD_BIN": str(qmd), "WIKI_SEARCH_MODE": "full",
           "WIKI_QMD_SLOT_DIR": str(tmp / "slots")}
    nb = tmp / "notebooks" / "t"
    wiki = nb / "wiki"
    dest = wiki / "research" / "tooling"
    dest.mkdir(parents=True)
    (dest / "old-a.md").write_text(entry("Old A").replace("status: proposed\n", ""), encoding="utf-8")
    prop = nb / "_inbox" / "proposed"
    (tmp / "linked-notebooks.json").write_text(json.dumps({"notebooks": {"t": {"root": "notebooks/t"}}}),
                                               encoding="utf-8")
    proj = tmp / "project"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps(
        {"notebook": "t", "registry": (tmp / "linked-notebooks.json").as_posix()}), encoding="utf-8")

    def stage(slug: str, text: str, sidecar: str | None = None):
        prop.mkdir(parents=True, exist_ok=True)
        (prop / f"{slug}.md").write_text(text, encoding="utf-8")
        meta = {"target_folder": "research/tooling", "title": slug, "tier": "3",
                "suggested_backlinks": [{"file": "research/tooling/old-a.md", "link_text": "Old A",
                                         "link_target": f"{slug}.md"}]}
        (prop / f"{slug}.proposed_metadata.json").write_text(sidecar or json.dumps(meta), encoding="utf-8")

    def promote(*a, stdin=None):
        return subprocess.run([sys.executable, str(SCRIPTS / "wiki-promote.py"), "--topic", "t", *a], cwd=proj,
                              capture_output=True, text=True, encoding="utf-8", env=env, timeout=120, input=stdin)

    def staged(slug: str) -> bool:
        return (prop / f"{slug}.md").is_file() and (prop / f"{slug}.proposed_metadata.json").is_file()

    def in_wiki(slug: str) -> list[str]:
        return [f.name for f in wiki.rglob("*.md")
                if f.stem == slug or f"{slug}.md" in f.read_text(encoding="utf-8")]

    quoted = 'The "best" way'
    stage("badly-titled", entry(quoted))
    stage("good", entry("Good"))
    stage("warned", entry("Warned", extra="source: a page #2\n"))
    stage("no-json", entry(quoted), sidecar="{,")

    # 1. --check names the entry and the code, and counts only the two that would be held
    p = promote("--check")
    out = p.stdout + p.stderr
    bad_line = line_about(p.stderr, "ERR", "badly-titled")
    check("--check: exit 1", p.returncode == 1, out[-600:])
    check("--check: the badly titled entry is named with frontmatter-yaml-parse",
          "the entry's frontmatter does not parse (frontmatter-yaml-parse: while parsing a block mapping)" in bad_line,
          out[-600:])
    check("--check: two of the four would be held back", "4 staged, 2 would be held back" in out, out[-600:])

    # 2. --review holds it without asking
    p = promote("--review", "--slug", "badly-titled", stdin="s\n")
    check("--review: exit 4", p.returncode == 4, (p.stdout + p.stderr)[-600:])
    check("--review: the entry is held, not asked about",
          line_about(p.stderr, "HELD", "badly-titled") != "" and "[P]romote" not in p.stdout, p.stdout[-600:])

    # 3. --auto holds it, the others go through
    p = promote("--auto")
    out = p.stdout + p.stderr
    held = line_about(p.stderr, "HELD", "badly-titled")
    check("--auto: exit 4", p.returncode == 4, out[-600:])
    check("--auto: the good entry is promoted", (dest / "good.md").is_file(), out[-600:])
    check("--auto: an entry with only a WARNING is promoted", (dest / "warned.md").is_file(), out[-600:])
    check("--auto: the held line says to correct the entry's frontmatter",
          held.endswith("correct the entry's frontmatter and re-run"), held or out[-600:])
    check("--auto: the held line does not say to fix the sidecar", held != "" and "fix the sidecar" not in held,
          held or out[-600:])
    check("--auto: the entry and its sidecar are still staged", staged("badly-titled"), out[-600:])
    check("--auto: nothing of the held entry is in the wiki", in_wiki("badly-titled") == [], in_wiki("badly-titled"))
    no_json = line_about(p.stderr, "HELD", "no-json")
    check("invalid sidecar: still held", no_json != "" and staged("no-json"), out[-600:])
    check("invalid sidecar: its line says to fix the sidecar, not the frontmatter",
          no_json.endswith("fix the sidecar and re-run") and "frontmatter" not in no_json, no_json or out[-600:])

    # 4. corrected, it goes through
    stage("badly-titled", entry('The \\"best\\" way'))
    p = promote("--check", "--slug", "badly-titled")
    check("corrected title: --check exit 0", p.returncode == 0, (p.stdout + p.stderr)[-600:])
    p = promote("--auto", "--slug", "badly-titled")
    check("corrected title: --auto promotes it", p.returncode == 0 and (dest / "badly-titled.md").is_file(),
          (p.stdout + p.stderr)[-600:])

    # 5. several errors are all named, joined by "; "
    stage("two-faults", entry(quoted, extra="source: @x\n"))
    p = promote("--check", "--slug", "two-faults")
    two = line_about(p.stderr, "ERR", "two-faults")
    check("two errors: both named, joined by '; '",
          "frontmatter-reserved-indicator: `source:` starts with `@`" in two
          and "; frontmatter-yaml-parse: " in two, two or (p.stdout + p.stderr)[-600:])

    # 5b. the order of the holds, and --reject-all
    p = promote("--check", "--slug", "no-json")
    line = line_about(p.stderr, "ERR", "no-json")
    check("--check: an entry with both faults shows the sidecar's", "sidecar is not valid JSON" in line
          and "frontmatter" not in line, line or (p.stdout + p.stderr)[-600:])
    stage("doubted", entry(quoted), sidecar=json.dumps(
        {"target_folder": "research/tooling", "unsure": {"reason": "no licence", "yes_at": None}}))
    p = promote("--auto", "--slug", "doubted")
    line = line_about(p.stderr, "HELD", "doubted")
    check("an unsure entry with bad frontmatter is held for the frontmatter, before the unsure question",
          "frontmatter does not parse" in line and "no licence" not in line, line or (p.stdout + p.stderr)[-600:])
    stage("unwanted", entry(quoted))
    p = promote("--reject-all", "--slug", "unwanted")
    check("--reject-all still rejects a badly titled entry",
          p.returncode == 0 and (nb / "_inbox" / "rejected" / "unwanted.md").is_file() and not staged("unwanted"),
          (p.returncode, (p.stdout + p.stderr)[-600:]))

    # 6. catch-all: a file that cannot be read stops the command
    stage("not-utf8", entry("x"))
    (prop / "not-utf8.md").write_bytes(b"\xff\xfe not text")
    p = promote("--check", "--slug", "not-utf8")
    check("unreadable entry: --check stops with the decode error",
          p.returncode != 0 and "UnicodeDecodeError" in p.stderr, (p.returncode, p.stderr[-300:]))

    # 7. the script says so itself
    help_text = " ".join(promote("--help").stdout.split())
    check("--help names the frontmatter", "frontmatter parses" in help_text, help_text[-600:])
    doc = ast.get_docstring(ast.parse((SCRIPTS / "wiki-promote.py").read_text(encoding="utf-8"))) or ""
    check("the docstring names the new reason", "frontmatter does not parse" in " ".join(doc.split()), doc[-900:])

    # 8. the other three callers of the error list keep their refusal texts
    unquoted = "contains `: ` unquoted — quote the value (every field is dropped otherwise)"
    body = "## TL;DR\n\nAn entry.\n\n## Related\n\n- [a](a.md)\n- [b](b.md)\n"

    def update(*a):
        return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(tmp / "notebooks"),
                               "--topic", "t", *a], cwd=proj, capture_output=True, text=True, encoding="utf-8",
                              env=env, timeout=120)

    draft = tmp / "draft.md"
    draft.write_text(body, encoding="utf-8")
    p = update("--folder", "research/tooling", "--source", str(draft), "--source-url", "https://example.com/filed",
               "--title", "Refused entry", "--tags", "a,b,c", "--tier", "3", "--confidence", "medium",
               "--ingested-by", "a: b", "--no-index", "--skip-integration", "--direct")
    check("filing: unparseable frontmatter is refused with today's text",
          p.returncode == 1 and "  Refusing to file: the frontmatter would not parse (frontmatter-unquoted-scalar: "
          f"`ingested_by:` {unquoted}). Nothing was written.\n" in p.stderr, (p.returncode, p.stderr[-600:]))
    check("filing: nothing of the refused entry is written", not list(wiki.rglob("refused-entry*.md")))

    again = tmp / "again.md"
    again.write_text(f"---\ntitle: Again\ntags: [a, b, c]\nsource: a: b\n---\n\n{body}", encoding="utf-8")
    p = update("--regate", str(again))
    check("re-gate: the frontmatter error is listed with today's text",
          p.returncode == 1 and f"  ERROR    frontmatter-unquoted-scalar: `source:` {unquoted}\n" in p.stdout
          and "regate_errors=1\n" in p.stdout, (p.returncode, p.stdout[-600:]))

    # the installer: a package copy with one broken skill and one broken agent, installed dry under a temporary home
    os.environ.update({"HOME": str(tmp / "home"), "USERPROFILE": str(tmp / "home")})
    sys.path.insert(0, str(SCRIPTS))
    import _install_tooling as it  # imported after the home is moved, so its ~ is the temporary one

    pkg = tmp / "pkg"
    for folder in ("scripts", "skills", "agents"):
        shutil.copytree(SCRIPTS.parent / folder, pkg / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for name in it.ENV_FILES:
        shutil.copy2(SCRIPTS.parent / name, pkg / name)
    broken = it.TRAVEL_SKILLS[0]
    broken_agent = it.TRAVEL_AGENTS[0]
    for md in (pkg / "skills" / broken / "SKILL.md", pkg / "agents" / broken_agent / "AGENT.md"):
        md.write_text("---\nname: x\ndescription: a: b\nmodel: @x\n---\n\nbody\n", encoding="utf-8")
    it.build_tooling_env = lambda *a, **k: "stand-in environment"
    it.install_page_browser = lambda *a, **k: "skipped"
    log = io.StringIO()
    with redirect_stdout(log), redirect_stderr(log):
        summary = it.install_tooling(pkg, dry_run=True, skills_dest=tmp / "skills", scripts_dest=tmp / "scripts")
    errors = [f"frontmatter-unquoted-scalar: `description:` {unquoted}",
              "frontmatter-reserved-indicator: `model:` starts with `@` — quote the value"]
    check("installer: the broken skill and agent are refused with today's errors",
          summary["frontmatter_failed"] == [(f"skill {broken}", errors), (f"agent {broken_agent}", errors)],
          summary["frontmatter_failed"])
    check("installer: the refusal line is today's",
          f"ERROR: skill {broken} — frontmatter does not parse; NOT installed. {'; '.join(errors)}" in log.getvalue(),
          [ln for ln in log.getvalue().splitlines() if "ERROR" in ln])
    check("installer: the broken agent has its own refusal entry",
          (f"agent {broken_agent}", errors) in summary["frontmatter_failed"], summary["frontmatter_failed"])
    check("installer: the agent's refusal line is today's",
          f"ERROR: agent {broken_agent} — frontmatter does not parse; NOT installed. {'; '.join(errors)}"
          in log.getvalue(), [ln for ln in log.getvalue().splitlines() if "ERROR" in ln])

    # 9. the one list of errors those callers and wiki-promote share
    import _entry_checks as ec

    def listed(text):
        try:
            return ec.frontmatter_errors(text)
        except Exception as e:  # a crash is a failed check, not the end of the file
            return f"raised {type(e).__name__}: {e}"

    got = listed("---\nsource: @x\n---\n")
    check("frontmatter_errors: an ERROR gives '<code>: <detail>'",
          got == ["frontmatter-reserved-indicator: `source:` starts with `@` — quote the value",
                  "frontmatter-yaml-parse: while scanning for the next token"], got)
    got = listed("---\nsource: a page #2\n---\n")
    check("frontmatter_errors: a WARNING gives nothing", got == [], got)
    got = listed("---\ntitle: Fine\n---\n\nbody\n")
    check("frontmatter_errors: clean text gives an empty list", got == [], got)

failed = [n for ok, n in results if not ok]
print("test_frontmatter_hold")  # the freeze's red witness looks for the test's name
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
