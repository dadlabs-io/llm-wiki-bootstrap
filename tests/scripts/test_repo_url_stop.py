#!/usr/bin/env python3
"""Checks for task #244 step 3: a bare GitHub repo link no longer fetches its README alone. Never shipped.

    uv run python tests/scripts/test_repo_url_stop.py    # exit 0 = every check passed

Before: `wiki-update.py` rewrote https://github.com/<owner>/<repo> to its README and filed an entry from that
alone. Now `--fetch-only` and a plain `--source` on a bare repo link stop (exit 2) and print the
`wiki-fetch-repo.py` command, before any reuse or fetch, in the place the arXiv refusal sits; a hand-made raw filed
for a repo link through `--raw-path` is refused unless it is a `type: github-repo` raw. No check touches the
network: every wiki-update run has a dead proxy.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
REPO = "https://github.com/example/demo"
DEAD = "http://127.0.0.1:9"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def load_update():
    spec = importlib.util.spec_from_file_location("wiki_update", SCRIPTS / "wiki-update.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def notebook(td: Path) -> Path:
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    return vault


def update(vault: Path, *args: str):
    env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, https_proxy=DEAD, http_proxy=DEAD, NO_PROXY="", no_proxy="")
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", *args],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def files_under(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else []


def github_repo_url_names_owner_plus_repo_for_each_bare_form():
    name = "github_repo_url_names_owner_plus_repo_for_each_bare_form"
    try:
        from _source_identity import github_repo_url
    except ImportError as exc:
        check(f"{name}: _source_identity.github_repo_url exists", False, exc)
        return
    for url in (REPO, REPO + ".git", "https://www.github.com/example/demo?tab=readme", REPO + "/",
                "http://github.com/example/demo#readme"):
        check(f"{name}: {url}", github_repo_url(url) == ("example", "demo"), github_repo_url(url))


def github_repo_url_gives_none_for_non_repo_links():
    name = "github_repo_url_gives_none_for_non_repo_links"
    try:
        from _source_identity import github_repo_url
    except ImportError as exc:
        check(f"{name}: _source_identity.github_repo_url exists", False, exc)
        return
    for url in (REPO + "/tree/main", REPO + "/issues/1", "https://github.com/orgs/example", "https://github.com/sponsors/x",
                "https://example.com/example/demo", "https://gist.github.com/u/abc123", REPO + "/blob/main/README.md"):
        check(f"{name}: {url} is no bare repo", github_repo_url(url) is None, github_repo_url(url))


def maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged():
    name = "maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged"
    wu = load_update()
    for url in (REPO + "/tree/main", REPO + "/issues/1", "https://github.com/orgs/example", "https://example.com/a"):
        check(f"{name}: {url} is fetched as a page, unchanged", wu.maybe_rewrite_url(url) == (url, False),
              wu.maybe_rewrite_url(url))


def blob_gist_links_rewrite_to_their_raw_file():
    name = "blob_gist_links_rewrite_to_their_raw_file"
    wu = load_update()
    got = wu.maybe_rewrite_url("https://github.com/u/r/blob/main/skills/a/SKILL.md")
    check(f"{name}: a blob link goes to raw.githubusercontent.com",
          got == ("https://raw.githubusercontent.com/u/r/main/skills/a/SKILL.md", True), got)
    got = wu.maybe_rewrite_url("https://gist.github.com/u/0123abcd")
    check(f"{name}: a gist goes to its raw", got == ("https://gist.githubusercontent.com/u/0123abcd/raw", True), got)


def bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw():
    name = "bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw"
    for link in (REPO, REPO + ".git", "https://www.github.com/example/demo?tab=readme", REPO + "/"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", link, "--fetch-only")
            out = p.stdout + p.stderr
            check(f"{name}: {link}: exit 2", p.returncode == 2, (p.returncode, out[-300:]))
            check(f"{name}: {link}: names wiki-fetch-repo.py with the topic and the link",
                  "wiki-fetch-repo.py" in out and "--topic nb" in out and link in out, out[-400:])
            check(f"{name}: {link}: nothing is written under raw/", files_under(vault / "nb" / "raw") == [],
                  files_under(vault / "nb" / "raw"))


def earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal():
    name = "earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        raw = vault / "nb" / "raw"
        raw.mkdir()
        (raw / "2026-11-01-demo.md").write_text(f"---\nsource_url: {REPO}\n---\n\n# Demo\n\nREADME only.\n", encoding="utf-8")
        p = update(vault, "--source", REPO, "--fetch-only")
        out = p.stdout + p.stderr
        after = files_under(raw)
    check(f"{name}: exit 2", p.returncode == 2, (p.returncode, out[-300:]))
    check(f"{name}: the earlier raw is not reused or printed as a result", "Reused:" not in out and "raw_path=" not in out, out[-300:])
    check(f"{name}: the fetcher is named and raw/ holds only the old raw", "wiki-fetch-repo.py" in out
          and after == ["2026-11-01-demo.md"], (out[-200:], after))


def plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw():
    name = "plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", REPO, "--direct", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        check(f"{name}: exit 2 naming the fetcher", p.returncode == 2 and "wiki-fetch-repo.py" in out, (p.returncode, out[-300:]))
        check(f"{name}: no entry and no raw is written", files_under(vault / "nb" / "wiki") == []
              and files_under(vault / "nb" / "raw") == [], files_under(vault / "nb"))


def readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher():
    name = "readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        raw = vault / "nb" / "raw"
        raw.mkdir()
        (raw / "old.md").write_text(f"---\nsource_url: {REPO}\n---\n\n# Demo\n\nREADME only.\n", encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/old.md", "--direct",
                   "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out
              and "--topic nb" in out and REPO in out, (p.returncode, out[-400:]))
        check(f"{name}: no entry is written", files_under(vault / "nb" / "wiki") == [], files_under(vault / "nb" / "wiki"))


def github_repo_type_raw_through_raw_path_files_the_entry():
    name = "github_repo_type_raw_through_raw_path_files_the_entry"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        raw = vault / "nb" / "raw"
        raw.mkdir()
        (raw / "repo.md").write_text(f"---\nsource_url: {REPO}\ntype: github-repo\ncommit: abc\n---\n\n# Demo\n\n"
                                     "## File: README.md\n\nA demo.\n", encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/repo.md", "--direct",
                   "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        check(f"{name}: exit 0", p.returncode == 0, (p.returncode, out[-400:]))
        check(f"{name}: the entry is written", files_under(vault / "nb" / "wiki") == ["summary.md"], files_under(vault / "nb" / "wiki"))


def hand_written_summary_for_a_bare_repo_link_with_no_raw_path_exits_2_naming_the_fetcher_writing_no_entry_or_raw():
    name = "hand_written_summary_for_a_bare_repo_link_with_no_raw_path_exits_2_naming_the_fetcher_writing_no_entry_or_raw"
    for link in (REPO, REPO + ".git", "https://www.github.com/example/demo?tab=readme"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            summary = Path(td) / "summary.md"
            summary.write_text("# Demo\n\nA hand-written summary of the repository.\n", encoding="utf-8")
            p = update(vault, "--source", str(summary), "--source-url", link, "--direct", "--no-gate", "test",
                       "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            check(f"{name}: {link}: exit 2 with the fetcher command, the topic and the link",
                  p.returncode == 2 and "wiki-fetch-repo.py" in out and "--topic nb" in out and link in out,
                  (p.returncode, out[-400:]))
            check(f"{name}: {link}: no entry and no raw is written", files_under(vault / "nb" / "wiki") == []
                  and files_under(vault / "nb" / "raw") == [], files_under(vault / "nb"))


def local_summary_with_no_raw_path_is_filed_for_a_page_blob_or_issues_source_link():
    name = "local_summary_with_no_raw_path_is_filed_for_a_page_blob_or_issues_source_link"
    for link in ("https://example.com/post", REPO + "/blob/main/README.md", REPO + "/issues/1"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            summary = Path(td) / "summary.md"
            summary.write_text("# Post\n\nA summary.\n", encoding="utf-8")
            p = update(vault, "--source", str(summary), "--source-url", link, "--direct", "--no-gate", "test",
                       "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            check(f"{name}: {link}: exit 0 and the entry is written",
                  p.returncode == 0 and files_under(vault / "nb" / "wiki") == ["summary.md"], (p.returncode, out[-300:]))


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


def github_repo_url_gives_none_for_a_scheme_that_is_not_http():
    name = "github_repo_url_gives_none_for_a_scheme_that_is_not_http"
    try:
        from _source_identity import github_repo_url
    except ImportError as exc:
        check(f"{name}: _source_identity.github_repo_url exists", False, exc)
        return
    for url in ("ftp://github.com/example/demo", "ssh://github.com/example/demo", "github.com/example/demo"):
        check(f"{name}: {url} is no bare repo", github_repo_url(url) is None, github_repo_url(url))


def local_summary_filed_with_no_raw_for_a_bare_repo_link_is_not_refused():
    name = "local_summary_filed_with_no_raw_for_a_bare_repo_link_is_not_refused"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nOur own note about the repository, with no outside raw.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--no-raw", "--direct", "--no-gate", "test",
                   "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 and the entry is written, the fetcher is not demanded",
          p.returncode == 0 and written == ["summary.md"] and "wiki-fetch-repo.py" not in out, (p.returncode, out[-400:], written))


def raw_path_naming_a_missing_file_for_a_bare_repo_link_is_refused_naming_the_fetcher():
    name = "raw_path_naming_a_missing_file_for_a_bare_repo_link_is_refused_naming_the_fetcher"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        # the script's phantom-raw warning holds a dash: ask for UTF-8 so the test can read what it prints
        env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, PYTHONIOENCODING="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            str(summary), "--source-url", REPO, "--raw-path", "raw/missing.md", "--direct", "--no-gate", "test",
                            "--no-index", "--skip-integration"], capture_output=True, text=True, encoding="utf-8", env=env,
                           timeout=120)
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 2 with the fetcher command, and no entry is written",
          p.returncode == 2 and "wiki-fetch-repo.py" in out and "--topic nb" in out and written == [], (p.returncode, out[-400:], written))


TESTS = (
    github_repo_url_gives_none_for_a_scheme_that_is_not_http,
    local_summary_filed_with_no_raw_for_a_bare_repo_link_is_not_refused,
    raw_path_naming_a_missing_file_for_a_bare_repo_link_is_refused_naming_the_fetcher,
    github_repo_url_names_owner_plus_repo_for_each_bare_form,
    github_repo_url_gives_none_for_non_repo_links,
    maybe_rewrite_url_leaves_tree_issues_orgs_plus_other_hosts_unchanged,
    blob_gist_links_rewrite_to_their_raw_file,
    bare_repo_url_forms_exit_2_from_fetch_only_naming_the_fetcher_writing_no_raw,
    earlier_readme_only_raw_does_not_reuse_or_lift_the_refusal,
    plain_source_bare_repo_url_exits_2_naming_the_fetcher_writing_no_entry_or_raw,
    readme_only_raw_filed_through_raw_path_is_refused_naming_the_fetcher,
    github_repo_type_raw_through_raw_path_files_the_entry,
    hand_written_summary_for_a_bare_repo_link_with_no_raw_path_exits_2_naming_the_fetcher_writing_no_entry_or_raw,
    local_summary_with_no_raw_path_is_filed_for_a_page_blob_or_issues_source_link,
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
