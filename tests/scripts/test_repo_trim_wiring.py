#!/usr/bin/env python3
"""Checks for task #244 steps 6 and 7: filing and promotion trim the repo raw their entry came from. Never shipped.

    uv run python tests/scripts/test_repo_trim_wiring.py    # exit 0 = every check passed

A direct filing (`wiki-update.py --direct`) trims the raw right after the entry is written; a staged filing leaves the
raw whole (the wiki-checker reads it before promotion) and records `--keep-raw-file` marks in the sidecar as
`keep_raw_files`; the promotion (`wiki-promote.py`) trims. Each raw is made by the real fetcher from a local git repo.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
URL = "https://github.com/example/demo-code"
FILES_W = {
    "README.md": "# Demo\n\nA demo.\n",
    "docs/guide.md": "# Guide\n\nRun the first skill.\n",
    "docs/other.md": "# Other\n\nOther notes.\n",
    "src/app.py": "def main():\n    return 1\n",
    "src/big.py": "def big():\n    pass\n",
}

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def make_notebook(td: Path, files: dict) -> tuple[Path, Path]:
    """A notebook `nb` holding the raw the real fetcher makes from a local git repo of `files`: (vault, raw)."""
    repo = td / "demo-code"
    for rel, text in files.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    nohooks = td / "nohooks"
    nohooks.mkdir()

    def git(*a):
        return subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", *a], capture_output=True,
                              text=True, encoding="utf-8")

    git("init", "-q")
    git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb", "--url", URL,
                    "--clone-from", str(repo), "--ingested-by", "test"], capture_output=True, text=True, encoding="utf-8",
                   timeout=180, check=True)
    return vault, next((vault / "nb" / "raw").glob("*.md"))


def file_entry(vault: Path, raw: Path, mode: str, *extra: str, entry: str = "# Demo\n\nSee docs/guide.md for the start.\n"):
    summary = vault.parent / "summary.md"
    summary.write_text(entry, encoding="utf-8")
    env = dict(os.environ, HTTPS_PROXY="http://127.0.0.1:9", HTTP_PROXY="http://127.0.0.1:9")
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb",
                           "--source", str(summary), "--source-url", URL, "--raw-path", f"raw/{raw.name}", mode,
                           "--no-gate", "test", "--no-index", "--skip-integration", "--tier", "2", "--confidence", "medium", *extra],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def direct_filing_of_a_repo_raw_leaves_it_trimmed_printing_the_count():
    name = "direct_filing_of_a_repo_raw_leaves_it_trimmed_printing_the_count"
    with tempfile.TemporaryDirectory() as td:
        vault, raw = make_notebook(Path(td), FILES_W)
        p = file_entry(vault, raw, "--direct", "--keep-raw-file", "src/big.py")
        after = raw.read_text(encoding="utf-8")
        written = sorted((vault / "nb" / "wiki").rglob("*.md"))
    out = p.stdout + p.stderr
    check(f"{name}: exit 0 and the entry is written", p.returncode == 0 and len(written) == 1, (p.returncode, out[-400:]))
    check(f"{name}: it prints how many files were kept and linked", "raw trimmed: kept 3 files, 2 linked" in out, out[-400:])
    check(f"{name}: the README, the named doc and the marked file are in the raw, the others are links",
          "## File: docs/guide.md" in after and "## Code: src/big.py" in after and "Other notes." not in after
          and "def main():" not in after and "\ntrimmed: " in after, after[-500:])


def staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar():
    name = "staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar"
    with tempfile.TemporaryDirectory() as td:
        vault, raw = make_notebook(Path(td), FILES_W)
        before = raw.read_bytes()
        p = file_entry(vault, raw, "--staged", "--keep-raw-file", "src/big.py", "--keep-raw-file", "docs/other.md")
        sidecars = sorted((vault / "nb" / "_inbox" / "proposed").glob("*.proposed_metadata.json"))
        meta = json.loads(sidecars[0].read_text(encoding="utf-8")) if sidecars else {}
        same = raw.read_bytes() == before
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the raw is byte-identical until promotion", same)
    check(f"{name}: the sidecar holds the marks", meta.get("keep_raw_files") == ["src/big.py", "docs/other.md"], meta)


def keep_raw_file_naming_no_section_is_refused_before_anything_is_written():
    name = "keep_raw_file_naming_no_section_is_refused_before_anything_is_written"
    for bad in ("nope.py", "../../x"):
        with tempfile.TemporaryDirectory() as td:
            vault, raw = make_notebook(Path(td), FILES_W)
            before = raw.read_bytes()
            p = file_entry(vault, raw, "--direct", "--keep-raw-file", bad)
            written = sorted((vault / "nb" / "wiki").rglob("*.md"))
            same = raw.read_bytes() == before
        out = p.stdout + p.stderr
        check(f"{name}: {bad}: exit 1 saying Refusing to file", p.returncode == 1 and "Refusing to file" in out, (p.returncode, out[-300:]))
        check(f"{name}: {bad}: no entry is written and the raw is untouched", not written and same, written)


def direct_filing_of_a_non_repo_raw_prints_no_trim_line_leaving_the_raw_whole():
    name = "direct_filing_of_a_non_repo_raw_prints_no_trim_line_leaving_the_raw_whole"
    with tempfile.TemporaryDirectory() as td:
        vault = Path(td) / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        raw = vault / "nb" / "raw" / "page.md"
        raw.parent.mkdir()
        raw.write_text("---\nsource_url: https://example.com/a\n---\n\n# Page\n\nSome page text here.\n", encoding="utf-8")
        before = raw.read_bytes()
        summary = Path(td) / "summary.md"
        summary.write_text("# Page\n\nA summary.\n", encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            str(summary), "--source-url", "https://example.com/a", "--raw-path", "raw/page.md", "--direct",
                            "--no-gate", "test", "--no-index", "--skip-integration"], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        same = raw.read_bytes() == before
    out = p.stdout + p.stderr
    check(f"{name}: exit 0, no trim line, the raw is byte-identical", p.returncode == 0 and "raw trimmed" not in out and same,
          (p.returncode, out[-300:]))


# ── step 7: the promotion trims the raw the entry was staged from ──


def promote(td: Path, vault: Path, *args: str):
    """wiki-promote.py on the notebook, with a stand-in for the search index (a real qmd run is a GPU job)."""
    log = td / "qmd-calls.log"
    if os.name == "nt":
        qmd = td / "fake-qmd.cmd"
        qmd.write_text(f'@echo off\r\necho %*>>"{log}"\r\necho Done! Embedded 0 chunks\r\n', encoding="utf-8")
    else:
        qmd = td / "fake-qmd"
        qmd.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\necho "Done! Embedded 0 chunks"\n', encoding="utf-8")
        qmd.chmod(0o755)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "WIKI_QMD_BIN": str(qmd), "WIKI_SEARCH_MODE": "full",
           "WIKI_QMD_SLOT_DIR": str(td / "slots")}
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-promote.py"), "--topic", "nb", "--vault",
                           str(vault / "nb" / "wiki"), *args], capture_output=True, text=True, encoding="utf-8", env=env,
                          timeout=180)


def staged_notebook(td: Path):
    vault, raw = make_notebook(td, FILES_W)
    p = file_entry(vault, raw, "--staged", "--keep-raw-file", "src/big.py", "--folder", "research/tooling")
    return vault, raw, p


def promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files():
    name = "promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files"
    # docs/usage.md is named nowhere in the entry: only its `>` quote (four words or more) keeps it
    files = {**FILES_W, "docs/usage.md": "# Usage\n\nRun the usage example before anything else.\n"}
    entry = ("# Demo\n\nSee docs/guide.md for the start.\n\n> Run the usage example before anything else\n")
    with tempfile.TemporaryDirectory() as td:
        vault, raw = make_notebook(Path(td), files)
        staged = file_entry(vault, raw, "--staged", "--keep-raw-file", "src/big.py", "--folder", "research/tooling", entry=entry)
        before = raw.read_text(encoding="utf-8")
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
        after = raw.read_text(encoding="utf-8")
        promoted = (vault / "nb" / "wiki" / "research" / "tooling" / "summary.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: the staging worked, the raw was whole before", staged.returncode == 0 and "Other notes." in before
          and "def main():" in before, (staged.returncode, (staged.stdout + staged.stderr)[-300:]))
    check(f"{name}: exit 0, the entry is promoted", p.returncode == 0 and promoted, (p.returncode, out[-500:]))
    check(f"{name}: the raw keeps the README, the named doc, the quoted doc and the sidecar's marked file, links the rest",
          "## File: README.md" in after and "## File: docs/guide.md" in after and "## File: docs/usage.md" in after
          and "Run the usage example before anything else." in after and "## Code: src/big.py" in after
          and "Other notes." not in after and "def main():" not in after and "\ntrimmed: " in after, after[-500:])


def promotion_whose_trim_fails_still_promotes_naming_the_warning():
    name = "promotion_whose_trim_fails_still_promotes_naming_the_warning"
    with tempfile.TemporaryDirectory() as td:
        vault, raw, staged = staged_notebook(Path(td))
        # a raw whose header lists a file whose section is gone: the trim cannot split it
        whole = raw.read_text(encoding="utf-8")
        had_heading = "\n## File: docs/other.md\n" in whole
        raw.write_text(whole.replace("\n## File: docs/other.md\n", "\n## Gone: docs/other.md\n"), encoding="utf-8")
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
        promoted = (vault / "nb" / "wiki" / "research" / "tooling" / "summary.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: the section heading to break was in the raw", had_heading)
    check(f"{name}: exit 0 and the entry is promoted", p.returncode == 0 and promoted, (p.returncode, out[-500:]))
    check(f"{name}: a warning says the raw was not trimmed", "not trimmed" in out, out[-500:])


def dry_run_promotion_does_not_trim():
    name = "dry_run_promotion_does_not_trim"
    with tempfile.TemporaryDirectory() as td:
        vault, raw, staged = staged_notebook(Path(td))
        before = raw.read_bytes()
        p = promote(Path(td), vault, "--auto", "--slug", "summary", "--dry-run")
        same = raw.read_bytes() == before
    check(f"{name}: exit 0 and the raw is byte-identical", p.returncode == 0 and same, (p.returncode, (p.stdout + p.stderr)[-300:]))


def rejected_entry_leaves_the_raw_whole():
    name = "rejected_entry_leaves_the_raw_whole"
    with tempfile.TemporaryDirectory() as td:
        vault, raw, staged = staged_notebook(Path(td))
        before = raw.read_bytes()
        p = promote(Path(td), vault, "--reject-all")
        same = raw.read_bytes() == before
    check(f"{name}: exit 0 and the raw is byte-identical", p.returncode == 0 and same, (p.returncode, (p.stdout + p.stderr)[-300:]))


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


PAGE_RAW = "---\nsource_url: https://example.com/a\n---\n\n# Page\n\nSome page text here.\n"


def direct_filing_of_a_non_repo_raw_prints_nothing_about_a_trim():
    name = "direct_filing_of_a_non_repo_raw_prints_nothing_about_a_trim"
    with tempfile.TemporaryDirectory() as td:
        vault = Path(td) / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        raw = vault / "nb" / "raw" / "page.md"
        raw.parent.mkdir()
        raw.write_text(PAGE_RAW, encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Page\n\nA summary.\n", encoding="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            str(summary), "--source-url", "https://example.com/a", "--raw-path", "raw/page.md", "--direct",
                            "--no-gate", "test", "--no-index", "--skip-integration"], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
    out = p.stdout + p.stderr
    check(f"{name}: exit 0 and no line says anything about a trim, not even a refusal", p.returncode == 0 and "trim" not in out,
          (p.returncode, out[-300:]))


def direct_filing_of_a_repo_raw_with_a_missing_section_files_the_entry_warning_it_was_not_trimmed():
    name = "direct_filing_of_a_repo_raw_with_a_missing_section_files_the_entry_warning_it_was_not_trimmed"
    with tempfile.TemporaryDirectory() as td:
        vault, raw = make_notebook(Path(td), FILES_W)
        # the header lists docs/other.md but its section is gone: the trim cannot split the raw
        whole = raw.read_text(encoding="utf-8")
        had_heading = "\n## File: docs/other.md\n" in whole
        raw.write_text(whole.replace("\n## File: docs/other.md\n", "\n## Gone: docs/other.md\n"), encoding="utf-8")
        p = file_entry(vault, raw, "--direct")
        written = sorted((vault / "nb" / "wiki").rglob("*.md"))
    out = p.stdout + p.stderr
    check(f"{name}: the section heading to break was in the raw", had_heading)
    check(f"{name}: exit 0 and the entry is written", p.returncode == 0 and len(written) == 1, (p.returncode, out[-400:]))
    check(f"{name}: a warning says the raw was not trimmed", "the raw was not trimmed" in out, out[-400:])


def promotion_of_a_non_repo_raw_prints_nothing_about_a_trim():
    name = "promotion_of_a_non_repo_raw_prints_nothing_about_a_trim"
    with tempfile.TemporaryDirectory() as td:
        vault = Path(td) / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        raw = vault / "nb" / "raw" / "page.md"
        raw.parent.mkdir()
        raw.write_text(PAGE_RAW, encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Page\n\nA summary.\n", encoding="utf-8")
        staged = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                                 str(summary), "--source-url", "https://example.com/a", "--raw-path", "raw/page.md", "--staged",
                                 "--folder", "research/tooling", "--no-gate", "test", "--no-index", "--skip-integration"],
                                capture_output=True, text=True, encoding="utf-8", timeout=120)
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
        promoted = (vault / "nb" / "wiki" / "research" / "tooling" / "summary.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: the staging worked, the entry is promoted", staged.returncode == 0 and p.returncode == 0 and promoted,
          (staged.returncode, p.returncode, out[-400:]))
    check(f"{name}: no line says anything about a trim, not even a refusal", "trim" not in out, out[-400:])


# ── a raw that is gone at promotion ──


def promotion_of_a_repo_entry_whose_raw_is_gone_still_promotes_warning_the_raw_was_not_trimmed():
    name = "promotion_of_a_repo_entry_whose_raw_is_gone_still_promotes_warning_the_raw_was_not_trimmed"
    with tempfile.TemporaryDirectory() as td:
        vault, raw, staged = staged_notebook(Path(td))
        raw.unlink()
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
        promoted = (vault / "nb" / "wiki" / "research" / "tooling" / "summary.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: exit 0 and the entry is promoted", staged.returncode == 0 and p.returncode == 0 and promoted,
          (staged.returncode, p.returncode, out[-500:]))
    check(f"{name}: a warning says the raw was not trimmed because its file was not found",
          f"the raw was not trimmed ({raw} not found)" in out, out[-500:])


def promotion_of_a_page_entry_whose_raw_is_gone_prints_nothing_about_a_trim():
    name = "promotion_of_a_page_entry_whose_raw_is_gone_prints_nothing_about_a_trim"
    with tempfile.TemporaryDirectory() as td:
        vault = Path(td) / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        raw = vault / "nb" / "raw" / "page.md"
        raw.parent.mkdir()
        raw.write_text(PAGE_RAW, encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Page\n\nA summary.\n", encoding="utf-8")
        staged = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                                 str(summary), "--source-url", "https://example.com/a", "--raw-path", "raw/page.md", "--staged",
                                 "--folder", "research/tooling", "--no-gate", "test", "--no-index", "--skip-integration"],
                                capture_output=True, text=True, encoding="utf-8", timeout=120)
        raw.unlink()
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
        promoted = (vault / "nb" / "wiki" / "research" / "tooling" / "summary.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: the staging worked, the entry is promoted", staged.returncode == 0 and p.returncode == 0 and promoted,
          (staged.returncode, p.returncode, out[-400:]))
    check(f"{name}: no line says anything about a trim: the entry is no repo entry", "trim" not in out, out[-400:])


def promotion_warning_for_a_gone_repo_raw_goes_to_stderr_with_nothing_on_stdout():
    name = "promotion_warning_for_a_gone_repo_raw_goes_to_stderr_with_nothing_on_stdout"
    with tempfile.TemporaryDirectory() as td:
        vault, raw, staged = staged_notebook(Path(td))
        raw.unlink()
        p = promote(Path(td), vault, "--auto", "--slug", "summary")
    check(f"{name}: exit 0", staged.returncode == 0 and p.returncode == 0, (staged.returncode, p.returncode, (p.stdout + p.stderr)[-400:]))
    check(f"{name}: the warning is on stderr, marked as a warning", "! summary.md: the raw was not trimmed" in p.stderr, p.stderr[-400:])
    check(f"{name}: stdout carries no such line", "the raw was not trimmed" not in p.stdout, p.stdout[-400:])


TESTS = (
    promotion_of_a_repo_entry_whose_raw_is_gone_still_promotes_warning_the_raw_was_not_trimmed,
    promotion_of_a_page_entry_whose_raw_is_gone_prints_nothing_about_a_trim,
    direct_filing_of_a_non_repo_raw_prints_nothing_about_a_trim,
    direct_filing_of_a_repo_raw_with_a_missing_section_files_the_entry_warning_it_was_not_trimmed,
    promotion_of_a_non_repo_raw_prints_nothing_about_a_trim,
    promotion_trims_the_raw_it_was_staged_from_keeping_named_quoted_marked_files,
    promotion_whose_trim_fails_still_promotes_naming_the_warning,
    dry_run_promotion_does_not_trim,
    rejected_entry_leaves_the_raw_whole,
    direct_filing_of_a_repo_raw_leaves_it_trimmed_printing_the_count,
    staged_filing_leaves_the_raw_byte_identical_recording_keep_raw_files_in_the_sidecar,
    keep_raw_file_naming_no_section_is_refused_before_anything_is_written,
    direct_filing_of_a_non_repo_raw_prints_no_trim_line_leaving_the_raw_whole,
    promotion_warning_for_a_gone_repo_raw_goes_to_stderr_with_nothing_on_stdout,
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
