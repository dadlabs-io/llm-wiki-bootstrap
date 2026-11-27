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

import http.server
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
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
                                     "## Size summary\n\nNo code files were found: the repository holds only documents.\n\n"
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


# ── fix round 6 (Mark 2026-11-26): ONE rule, whatever the route a repository link comes in by ──


class PageHandler(http.server.BaseHTTPRequestHandler):
    """Serves a README as a page from 127.0.0.1 and counts every request."""
    hits: list[str] = []

    def do_GET(self):  # noqa: N802
        PageHandler.hits.append(self.path)
        body = b"# Demo\n\nA README served as a page, standing for the raw.githubusercontent.com address.\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # silence
        pass


PAGE_SERVER = http.server.ThreadingHTTPServer(("127.0.0.1", 0), PageHandler)
threading.Thread(target=PAGE_SERVER.serve_forever, daemon=True).start()
PAGE_URL = f"http://127.0.0.1:{PAGE_SERVER.server_port}/example/demo/HEAD/README.md"


def update_local(vault: Path, *args: str):
    """update(), but 127.0.0.1 is reachable (the page server above): no proxy, nothing else is."""
    env = dict(os.environ, NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    for key in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy", "ALL_PROXY", "all_proxy"):
        env.pop(key, None)
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", *args],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def write_repo_raw(vault: Path) -> None:
    raw = vault / "nb" / "raw"
    raw.mkdir(exist_ok=True)
    (raw / "repo.md").write_text(f"---\nsource_url: {REPO}\ntype: github-repo\ncommit: abc\n---\n\n# Demo\n\n"
                                 "## Size summary\n\nNo code files were found: the repository holds only documents.\n\n"
                                 "## File: README.md\n\nA demo.\n", encoding="utf-8")


def page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing():
    name = "page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        before = len(PageHandler.hits)
        p = update_local(vault, "--source", PAGE_URL, "--source-url", REPO, "--direct", "--no-gate", "test",
                         "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        fetched = len(PageHandler.hits) - before
        written = files_under(vault)
    check(f"{name}: exit 2 with the fetcher command, the topic and the repo link",
          p.returncode == 2 and "wiki-fetch-repo.py" in out and "--topic nb" in out and REPO in out, (p.returncode, out[-400:]))
    check(f"{name}: the page is never requested", fetched == 0, fetched)
    check(f"{name}: no entry and no raw is written", written == [], written)


def page_url_source_for_a_bare_repo_link_is_refused_even_with_a_github_repo_raw_path():
    name = "page_url_source_for_a_bare_repo_link_is_refused_even_with_a_github_repo_raw_path"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        before = len(PageHandler.hits)
        p = update_local(vault, "--source", PAGE_URL, "--source-url", REPO, "--raw-path", "raw/repo.md", "--direct",
                         "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        fetched = len(PageHandler.hits) - before
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out, (p.returncode, out[-400:]))
    check(f"{name}: the page is never requested", fetched == 0, fetched)
    check(f"{name}: no entry and no second raw is written", written == ["repo.md"], written)


def fetch_only_of_a_page_url_for_a_bare_repo_source_url_is_refused_before_any_fetch():
    name = "fetch_only_of_a_page_url_for_a_bare_repo_source_url_is_refused_before_any_fetch"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        before = len(PageHandler.hits)
        p = update_local(vault, "--source", PAGE_URL, "--source-url", REPO, "--fetch-only")
        out = p.stdout + p.stderr
        fetched = len(PageHandler.hits) - before
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out and REPO in out,
          (p.returncode, out[-400:]))
    check(f"{name}: the page is never requested", fetched == 0, fetched)
    check(f"{name}: nothing is written", written == [], written)


def no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing():
    name = "no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nOur own note about the repository, with no outside raw.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--no-raw", "--direct", "--no-gate", "test",
                   "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        written = files_under(vault)
    check(f"{name}: exit 2 with the fetcher command, the topic and the repo link",
          p.returncode == 2 and "wiki-fetch-repo.py" in out and "--topic nb" in out and REPO in out, (p.returncode, out[-400:]))
    check(f"{name}: no entry and no raw is written", written == [], written)


def no_raw_with_a_github_repo_raw_path_for_a_bare_repo_source_url_is_refused():
    name = "no_raw_with_a_github_repo_raw_path_for_a_bare_repo_source_url_is_refused"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/repo.md", "--no-raw", "--direct",
                   "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out, (p.returncode, out[-400:]))
    check(f"{name}: no entry is written", written == [], written)


def no_raw_with_a_bare_repo_url_source_is_refused_before_any_fetch():
    name = "no_raw_with_a_bare_repo_url_source_is_refused_before_any_fetch"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", REPO, "--no-raw", "--direct", "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out and REPO in out,
          (p.returncode, out[-400:]))
    check(f"{name}: no fetch is attempted", "Fetching:" not in out, out[-300:])
    check(f"{name}: no entry and no raw is written", written == [], written)


def bare_repo_url_source_is_refused_even_with_a_github_repo_raw_path():
    name = "bare_repo_url_source_is_refused_even_with_a_github_repo_raw_path"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        p = update(vault, "--source", REPO, "--raw-path", "raw/repo.md", "--direct", "--no-gate", "test", "--no-index",
                   "--skip-integration")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the fetcher command", p.returncode == 2 and "wiki-fetch-repo.py" in out, (p.returncode, out[-400:]))
    check(f"{name}: no fetch is attempted, no entry and no second raw is written",
          "Fetching:" not in out and written == ["repo.md"], (out[-300:], written))


def fetch_only_of_a_local_summary_with_a_github_repo_raw_path_is_refused_for_a_bare_repo_source_url():
    name = "fetch_only_of_a_local_summary_with_a_github_repo_raw_path_is_refused_for_a_bare_repo_source_url"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/repo.md", "--fetch-only")
        out = p.stdout + p.stderr
    check(f"{name}: exit 2 with the fetcher command and no raw_path line",
          p.returncode == 2 and "wiki-fetch-repo.py" in out and "raw_path=" not in out, (p.returncode, out[-400:]))


def refused_route_for_a_bare_repo_link_already_filed_exits_2_not_the_dedup_skip():
    name = "refused_route_for_a_bare_repo_link_already_filed_exits_2_not_the_dedup_skip"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        folder = vault / "nb" / "wiki" / "research"
        folder.mkdir()
        (folder / "demo.md").write_text(f"---\ntitle: Demo\nsource_url: {REPO}\n---\n\n# Demo\n", encoding="utf-8")
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nOur own note.\n", encoding="utf-8")
        p = update(vault, "--source", str(summary), "--source-url", REPO, "--no-raw", "--direct", "--no-gate", "test",
                   "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
    check(f"{name}: exit 2 with the fetcher command, no dedup skip",
          p.returncode == 2 and "wiki-fetch-repo.py" in out and "Skip (dedup)" not in out, (p.returncode, out[-400:]))


def raw_path_that_does_not_resolve_is_refused_saying_it_was_not_found_with_where_it_looked():
    name = "raw_path_that_does_not_resolve_is_refused_saying_it_was_not_found_with_where_it_looked"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        elsewhere = Path(td) / "elsewhere"
        elsewhere.mkdir()
        summary = Path(td) / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, PYTHONIOENCODING="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            str(summary), "--source-url", REPO, "--raw-path", "notebooks/nb/raw/x-repo.md", "--direct", "--no-gate",
                            "test", "--no-index", "--skip-integration"], capture_output=True, text=True, encoding="utf-8",
                           env=env, cwd=str(elsewhere), timeout=120)
        out = p.stdout + p.stderr
        written = files_under(vault)
    check(f"{name}: exit 2, the path as given, the topic root and the cwd named, the topic-root rule stated, no entry written",
          p.returncode == 2 and "--raw-path" in out and "not found" in out and "notebooks/nb/raw/x-repo.md" in out
          and str(vault / "nb") in out and str(elsewhere) in out and "relative to the topic root" in out and "raw/<file>.md" in out
          and written == [], (p.returncode, out[-600:], written))
    check(f"{name}: it does not say a README alone is the problem", "README alone" not in out, out[-600:])


# ── fix round 9 (review round 1): the rule's link forms, what counts as a repo raw, what the refusal says ──


def source_url_written_with_a_trailing_dot_no_scheme_or_ssh_is_refused_naming_a_fetcher_command_that_runs():
    name = "source_url_written_with_a_trailing_dot_no_scheme_or_ssh_is_refused_naming_a_fetcher_command_that_runs"
    canonical = "https://github.com/example/demo"
    # the fetcher takes only an http(s) link: a form it cannot parse is printed as the canonical link
    for link, shown in (("https://github.com./example/demo", "https://github.com./example/demo"),
                        ("github.com/example/demo", canonical), ("git@github.com:example/demo.git", canonical),
                        ("git@github.com:example/demo", canonical)):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            raw = vault / "nb" / "raw"
            raw.mkdir()
            (raw / "old.md").write_text(f"---\nsource_url: {canonical}\n---\n\n# Demo\n\nREADME only.\n", encoding="utf-8")
            summary = Path(td) / "summary.md"
            summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
            p = update(vault, "--source", str(summary), "--source-url", link, "--raw-path", "raw/old.md", "--direct",
                       "--no-gate", "test", "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb" / "wiki")
        check(f"{name}: {link}: exit 2, no entry, the command names wiki-fetch-repo.py with --url {shown}",
              p.returncode == 2 and written == [] and "wiki-fetch-repo.py" in out and f"--url {shown}" in out,
              (p.returncode, out[-400:], written))


def source_with_a_trailing_dot_host_is_refused_like_the_plain_repo_link_writing_nothing():
    name = "source_with_a_trailing_dot_host_is_refused_like_the_plain_repo_link_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", "https://github.com./example/demo", "--fetch-only")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the fetcher command, nothing written", p.returncode == 2 and "wiki-fetch-repo.py" in out
          and written == [], (p.returncode, out[-400:], written))


def raw_with_a_github_repo_type_line_but_not_the_fetchers_other_marks_is_refused_through_raw_path():
    name = "raw_with_a_github_repo_type_line_but_not_the_fetchers_other_marks_is_refused_through_raw_path"
    # the fetcher writes `type: github-repo`, a `commit:` and a `## Size summary`: a hand-made raw with the type line alone
    # (or with only some of the marks) is no repo raw
    for label, text in (("the type line alone", f"---\nsource_url: {REPO}\ntype: github-repo\n---\n\n# Demo\n\nREADME only.\n"),
                        ("no size summary", f"---\nsource_url: {REPO}\ntype: github-repo\ncommit: abc\n---\n\n# Demo\n\nREADME only.\n"),
                        ("no commit", f"---\nsource_url: {REPO}\ntype: github-repo\n---\n\n# Demo\n\n## Size summary\n\nNone.\n")):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            raw = vault / "nb" / "raw"
            raw.mkdir()
            (raw / "forged.md").write_text(text, encoding="utf-8")
            summary = Path(td) / "summary.md"
            summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
            p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/forged.md", "--direct",
                       "--no-gate", "test", "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb" / "wiki")
        check(f"{name}: {label}: exit 2 naming the fetcher, no entry written",
              p.returncode == 2 and "wiki-fetch-repo.py" in out and written == [], (p.returncode, out[-300:], written))


def refused_route_for_a_good_repo_raw_says_this_route_is_refused_naming_the_working_route():
    name = "refused_route_for_a_good_repo_raw_says_this_route_is_refused_naming_the_working_route"
    for label, flags in (("--fetch-only", ("--fetch-only",)), ("--no-raw", ("--no-raw", "--direct", "--no-gate", "test"))):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            write_repo_raw(vault)
            summary = Path(td) / "summary.md"
            summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
            p = update(vault, "--source", str(summary), "--source-url", REPO, "--raw-path", "raw/repo.md", *flags)
            out = p.stdout + p.stderr
        check(f"{name}: {label}: exit 2, the text says the route is refused and not that a README alone is the problem",
              p.returncode == 2 and "this route is refused" in out and "README alone" not in out, (p.returncode, out[-500:]))
        check(f"{name}: {label}: it names the working route: a local --source, the link and this raw as --raw-path",
              "a local --source" in out and f"--source-url {REPO}" in out and "--raw-path raw/repo.md" in out, out[-500:])


TESTS = (
    source_url_written_with_a_trailing_dot_no_scheme_or_ssh_is_refused_naming_a_fetcher_command_that_runs,
    source_with_a_trailing_dot_host_is_refused_like_the_plain_repo_link_writing_nothing,
    raw_with_a_github_repo_type_line_but_not_the_fetchers_other_marks_is_refused_through_raw_path,
    refused_route_for_a_good_repo_raw_says_this_route_is_refused_naming_the_working_route,
    raw_path_that_does_not_resolve_is_refused_saying_it_was_not_found_with_where_it_looked,
    fetch_only_of_a_local_summary_with_a_github_repo_raw_path_is_refused_for_a_bare_repo_source_url,
    refused_route_for_a_bare_repo_link_already_filed_exits_2_not_the_dedup_skip,
    github_repo_url_gives_none_for_a_scheme_that_is_not_http,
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
    page_url_source_for_a_bare_repo_link_is_refused_before_any_fetch_writing_nothing,
    page_url_source_for_a_bare_repo_link_is_refused_even_with_a_github_repo_raw_path,
    fetch_only_of_a_page_url_for_a_bare_repo_source_url_is_refused_before_any_fetch,
    no_raw_summary_for_a_bare_repo_source_url_is_refused_naming_the_fetcher_writing_nothing,
    no_raw_with_a_github_repo_raw_path_for_a_bare_repo_source_url_is_refused,
    no_raw_with_a_bare_repo_url_source_is_refused_before_any_fetch,
    bare_repo_url_source_is_refused_even_with_a_github_repo_raw_path,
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
