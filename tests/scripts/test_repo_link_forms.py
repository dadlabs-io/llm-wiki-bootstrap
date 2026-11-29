#!/usr/bin/env python3
"""Checks for task #244: the one repo-link rule of `wiki-update.py` reads a link in every form it is written in, prints a
fetcher command built from the parsed owner and name alone, stores and compares the canonical link, and files only from
a raw of the same repository. Never shipped.

    uv run python tests/scripts/test_repo_link_forms.py    # exit 0 = every check passed

Every wiki-update run has a dead proxy: no check touches the network.
"""
from __future__ import annotations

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
COMMAND = f"  wiki-fetch-repo.py --topic nb --url {REPO} --ingested-by <who>"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def notebook(td: Path) -> Path:
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    return vault


def update(vault: Path, *args: str):
    env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, https_proxy=DEAD, http_proxy=DEAD, NO_PROXY="", no_proxy="",
               PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", *args],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def files_under(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else []


def file_summary(td: Path) -> Path:
    summary = td / "summary.md"
    summary.write_text("# Demo\n\nA summary of the repository.\n", encoding="utf-8")
    return summary


def write_repo_raw(vault: Path, repo: str = "example/demo", source_url: str = REPO) -> None:
    """A raw with the three marks the fetcher puts on its raws, for `repo` (a `repo:` line when it is not empty)."""
    raw = vault / "nb" / "raw"
    raw.mkdir(exist_ok=True)
    repo_line = f"repo: {repo}\n" if repo else ""
    (raw / "repo.md").write_text(f"---\nsource_url: {source_url}\ntype: github-repo\n{repo_line}commit: abc\n---\n\n# Demo\n\n"
                                 "## Size summary\n\nNo code files were found: the repository holds only documents.\n\n"
                                 "## File: README.md\n\nA demo.\n", encoding="utf-8")


def file_with_link(vault: Path, td: Path, link: str, *extra: str):
    """Filing from a local summary with `link` as --source-url and the raw made by write_repo_raw(): the one route in."""
    return update(vault, "--source", str(file_summary(td)), "--source-url", link, "--raw-path", "raw/repo.md", "--direct",
                  "--no-gate", "test", "--no-index", "--skip-integration", *extra)


def commands_in(out: str) -> list[str]:
    return [line for line in out.splitlines() if "wiki-fetch-repo.py --topic" in line]


# ── the printed fetcher command holds the canonical link and nothing else of the input ──


def printed_fetcher_command_is_the_canonical_link_whatever_shell_text_the_query_or_fragment_holds():
    name = "printed_fetcher_command_is_the_canonical_link_whatever_shell_text_the_query_or_fragment_holds"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td))), "--source-url", REPO + "?a=;curl${IFS}x|sh;#`id`", "--direct",
                   "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
    check(f"{name}: exit 2", p.returncode == 2, (p.returncode, out[-400:]))
    check(f"{name}: the one command line is exactly the canonical command", commands_in(out) == [COMMAND], commands_in(out))
    check(f"{name}: no text of the query or the fragment is printed anywhere",
          "curl" not in out and "IFS" not in out and "`" not in out and "id`" not in out, out[-500:])


def printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link():
    name = "printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td))), "--source-url", REPO + "?a=1\ncurl x | sh\n", "--direct",
                   "--no-gate", "test", "--no-index", "--skip-integration")
        out = p.stdout + p.stderr
    check(f"{name}: exit 2", p.returncode == 2, (p.returncode, out[-400:]))
    check(f"{name}: the one command line is exactly the canonical command", commands_in(out) == [COMMAND], commands_in(out))
    check(f"{name}: the text after the line break is printed nowhere", "curl" not in out, out[-500:])


def owner_or_name_outside_the_github_alphabet_gets_a_refusal_with_no_command():
    name = "owner_or_name_outside_the_github_alphabet_gets_a_refusal_with_no_command"
    for link in ("https://github.com/exam;ple/demo", "https://github.com/example/de$(id)mo", "https://github.com/example/de`id`mo"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", str(file_summary(Path(td))), "--source-url", link, "--direct", "--no-gate", "test",
                       "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        check(f"{name}: {link}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, written))
        bad = link.rsplit("github.com/", 1)[1].split("/")
        check(f"{name}: {link}: it says it refuses, and prints no fetcher command and no part of the owner or name",
              "Refusing" in out and not commands_in(out) and not any(part in out for part in bad), out[-400:])


def refused_route_prints_the_raw_path_as_the_script_resolved_it_not_as_typed():
    name = "refused_route_prints_the_raw_path_as_the_script_resolved_it_not_as_typed"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        p = update(vault, "--source", str(file_summary(Path(td))), "--source-url", REPO, "--raw-path", "raw/../raw/repo.md",
                   "--no-raw", "--direct", "--no-gate", "test")
        out = p.stdout + p.stderr
    check(f"{name}: exit 2 naming the working route with the resolved raw path",
          p.returncode == 2 and "--raw-path raw/repo.md" in out and ".." not in out, (p.returncode, out[-500:]))


# ── a repo link written another way is stored and compared as the canonical link ──


def trailing_dot_repo_link_is_found_as_a_duplicate_of_the_plain_link():
    name = "trailing_dot_repo_link_is_found_as_a_duplicate_of_the_plain_link"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        folder = vault / "nb" / "wiki" / "research"
        folder.mkdir()
        (folder / "demo.md").write_text(f"---\ntitle: Demo\nsource_url: {REPO}\n---\n\n# Demo\n", encoding="utf-8")
        p = file_with_link(vault, Path(td), "https://github.com./example/demo")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 with the dedup skip naming the entry already there",
          p.returncode == 0 and "Skip (dedup)" in out and "demo.md" in out, (p.returncode, out[-400:]))
    check(f"{name}: no second entry is written", written == ["demo.md"], written)


def entry_filed_under_a_trailing_dot_link_is_found_by_the_plain_link():
    name = "entry_filed_under_a_trailing_dot_link_is_found_by_the_plain_link"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault)
        folder = vault / "nb" / "wiki" / "research"
        folder.mkdir()
        (folder / "demo.md").write_text("---\ntitle: Demo\nsource_url: https://github.com./example/demo\n---\n\n# Demo\n",
                                        encoding="utf-8")
        p = file_with_link(vault, Path(td), REPO)
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 with the dedup skip", p.returncode == 0 and "Skip (dedup)" in out, (p.returncode, out[-400:]))
    check(f"{name}: no second entry is written", written == ["demo.md"], written)


def repo_link_written_another_way_is_stored_in_the_entry_as_the_canonical_link():
    name = "repo_link_written_another_way_is_stored_in_the_entry_as_the_canonical_link"
    for link in ("https://github.com./example/demo", "github.com/example/demo.git", "git@github.com:example/demo.git",
                 "https://www.github.com/example/demo/?tab=readme"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            write_repo_raw(vault)
            p = file_with_link(vault, Path(td), link)
            entry = vault / "nb" / "wiki" / "summary.md"
            text = entry.read_text(encoding="utf-8") if entry.is_file() else ""
        check(f"{name}: {link}: filed (exit 0)", p.returncode == 0, (p.returncode, (p.stdout + p.stderr)[-300:]))
        check(f"{name}: {link}: the entry's source_url line is the canonical link", f"\nsource_url: {REPO}\n" in text, text[:300])


def host_with_two_trailing_dots_is_no_repo_host():
    name = "host_with_two_trailing_dots_is_no_repo_host"
    from _source_identity import github_repo_link, github_repo_url
    check(f"{name}: github_repo_url", github_repo_url("https://github.com../example/demo") is None,
          github_repo_url("https://github.com../example/demo"))
    check(f"{name}: github_repo_link with no scheme", github_repo_link("github.com../example/demo") is None,
          github_repo_link("github.com../example/demo"))


def source_key_of_a_link_with_a_trailing_dot_host_equals_the_plain_link_key():
    name = "source_key_of_a_link_with_a_trailing_dot_host_equals_the_plain_link_key"
    from _source_identity import source_key
    check(f"{name}: github", source_key("https://github.com./example/demo") == source_key(REPO), source_key("https://github.com./example/demo"))
    check(f"{name}: another host", source_key("https://example.com./a/b") == source_key("https://example.com/a/b"),
          source_key("https://example.com./a/b"))


# ── the other forms of a repo link, one test each ──


def refused_with_the_canonical_command(name: str, links: tuple) -> None:
    for link in links:
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", str(file_summary(Path(td))), "--source-url", link, "--direct", "--no-gate", "test",
                       "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        check(f"{name}: {link}: exit 2 with the canonical fetcher command, nothing written",
              p.returncode == 2 and commands_in(out) == [COMMAND] and written == [], (p.returncode, out[-300:], written))


def ssh_scheme_repo_link_with_or_without_the_git_user_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("ssh_scheme_repo_link_with_or_without_the_git_user_is_refused_naming_the_canonical_command",
                                       ("ssh://git@github.com/example/demo.git", "ssh://github.com/example/demo"))


def git_plus_ssh_repo_link_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("git_plus_ssh_repo_link_is_refused_naming_the_canonical_command",
                                       ("git+ssh://git@github.com/example/demo.git",))


def git_plus_https_repo_link_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("git_plus_https_repo_link_is_refused_naming_the_canonical_command",
                                       ("git+https://github.com/example/demo",))


def scheme_relative_repo_link_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("scheme_relative_repo_link_is_refused_naming_the_canonical_command",
                                       ("//github.com/example/demo",))


def schemeless_repo_link_with_a_port_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("schemeless_repo_link_with_a_port_is_refused_naming_the_canonical_command",
                                       ("github.com:443/example/demo",))


def git_scheme_repo_link_is_refused_naming_the_canonical_command():
    refused_with_the_canonical_command("git_scheme_repo_link_is_refused_naming_the_canonical_command",
                                       ("git://github.com/example/demo.git",))


# ── a raw of another repository is no raw for this link ──


def raw_of_another_repo_is_refused_naming_both_repos_writing_no_entry():
    name = "raw_of_another_repo_is_refused_naming_both_repos_writing_no_entry"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault, repo="other/thing", source_url="https://github.com/other/thing")
        p = file_with_link(vault, Path(td), REPO)
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 2 naming the raw's repo and the link's repo", p.returncode == 2 and "other/thing" in out
          and "example/demo" in out, (p.returncode, out[-500:]))
    check(f"{name}: no entry is written", written == [], written)


def raw_naming_no_repo_is_refused_writing_no_entry():
    name = "raw_naming_no_repo_is_refused_writing_no_entry"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault, repo="", source_url="https://example.com/not-a-repo-link")
        p = file_with_link(vault, Path(td), REPO)
        out = p.stdout + p.stderr
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 2 saying the raw names no repository", p.returncode == 2 and "no repository" in out, (p.returncode, out[-500:]))
    check(f"{name}: no entry is written", written == [], written)


def raw_whose_repo_differs_only_in_letter_case_is_accepted():
    name = "raw_whose_repo_differs_only_in_letter_case_is_accepted"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault, repo="Example/Demo")
        p = file_with_link(vault, Path(td), REPO)
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 and the entry is written", p.returncode == 0 and written == ["summary.md"],
          (p.returncode, (p.stdout + p.stderr)[-300:], written))


def raw_with_no_repo_line_is_taken_for_the_repo_its_source_url_names():
    name = "raw_with_no_repo_line_is_taken_for_the_repo_its_source_url_names"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault, repo="")
        p = file_with_link(vault, Path(td), REPO)
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 and the entry is written", p.returncode == 0 and written == ["summary.md"],
          (p.returncode, (p.stdout + p.stderr)[-300:], written))


# ── a link whose host is github.com is read as a repo link or refused, never passed on unread ──


def run_link(td: Path, vault: Path, route: str, link: str):
    """`link` as --source-url beside a local summary (route "source-url"), or as --source itself (route "source")."""
    tail = ("--direct", "--no-gate", "test", "--no-index", "--skip-integration")
    if route == "source-url":
        return update(vault, "--source", str(file_summary(td)), "--source-url", link, *tail)
    return update(vault, "--source", link, *tail)


def command_for(repo_url: str) -> str:
    return f"  wiki-fetch-repo.py --topic nb --url {repo_url} --ingested-by <who>"


def arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed():
    name = "arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed"
    for source in ("https://arxiv.org/abs/2401.12345?x=$(touch pwn)#frag;rm", "https://arxiv.org/abs/2401.12345v2?x=1\ncurl x | sh\n"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", source, "--direct", "--no-gate", "test", "--no-index", "--skip-integration")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        paper = "https://arxiv.org/pdf/2401.12345" + ("v2" if "v2" in source else "")
        runs = [line for line in out.splitlines() if "wiki-fetch-pdf.py --topic" in line]
        check(f"{name}: {source!r}: exit 2, nothing written", p.returncode == 2 and written == [], (p.returncode, written))
        check(f"{name}: {source!r}: the one command line holds the rebuilt paper link",
              runs == [f"  wiki-fetch-pdf.py --topic nb --source {paper} --ingested-by <who>"], runs)
        check(f"{name}: {source!r}: no text of the query, the fragment or a later line is printed",
              not any(t in out for t in ("pwn", "frag", "curl", "touch")), out[-400:])


def scp_link_with_an_all_digit_owner_is_refused_naming_its_canonical_command():
    name = "scp_link_with_an_all_digit_owner_is_refused_naming_its_canonical_command"
    from _source_identity import github_repo_link
    check(f"{name}: github_repo_link reads the digits as the owner", github_repo_link("git@github.com:1234/tool.git") == ("1234", "tool"),
          github_repo_link("git@github.com:1234/tool.git"))
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = run_link(Path(td), vault, "source-url", "git@github.com:1234/tool.git")
        out = p.stdout + p.stderr
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 with the canonical command, nothing written",
          p.returncode == 2 and commands_in(out) == [command_for("https://github.com/1234/tool")] and written == [], (p.returncode, out[-300:], written))


def repo_link_with_an_empty_port_is_refused_naming_the_canonical_command_by_either_route():
    name = "repo_link_with_an_empty_port_is_refused_naming_the_canonical_command_by_either_route"
    for route in ("source-url", "source"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = run_link(Path(td), vault, route, "https://github.com:/example/demo")
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        check(f"{name}: {route}: exit 2 with the canonical command, nothing written",
              p.returncode == 2 and commands_in(out) == [COMMAND] and written == [], (p.returncode, out[-300:], written))
        check(f"{name}: {route}: no traceback", "Traceback" not in out, out[-300:])


def github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text():
    name = "github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text"
    for route, link in (("source-url", "https://github.com//example/demo"), ("source", "https://github.com//example/demo"),
                        ("source-url", "git@github.com:/example/demo.git"), ("source-url", "ssh://git@github.com:22//example/demo.git"),
                        ("source-url", "https://github.com/example/de mo")):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = run_link(Path(td), vault, route, link)
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        check(f"{name}: {route} {link}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, out[-300:], written))
        check(f"{name}: {route} {link}: it says it refuses, prints no command, no traceback and none of the link's text",
              "Refusing" in out and not commands_in(out) and "Traceback" not in out and "example" not in out and "demo" not in out
              and "de mo" not in out, out[-400:])


def github_page_links_that_are_no_repo_link_are_still_filed_as_pages():
    name = "github_page_links_that_are_no_repo_link_are_still_filed_as_pages"
    for link in ("https://github.com/example/demo/pull/5", "https://github.com/example/demo/releases/tag/v1", "https://github.com/example",
                 "https://github.com/orgs/example/people", "https://github.com/sponsors/example", "https://gist.github.com/example/abc123",
                 "https://github.com.example.org/o/r"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = run_link(Path(td), vault, "source-url", link)
            written = files_under(vault / "nb" / "wiki")
        check(f"{name}: {link}: filed (exit 0) with an entry", p.returncode == 0 and written == ["summary.md"],
              (p.returncode, (p.stdout + p.stderr)[-300:], written))


def local_summary_inside_a_folder_named_github_com_is_still_filed():
    name = "local_summary_inside_a_folder_named_github_com_is_still_filed"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        folder = Path(td) / "github.com" / "example"
        folder.mkdir(parents=True)
        summary = folder / "summary.md"
        summary.write_text("# Demo\n\nA summary.\n", encoding="utf-8")
        p = update(vault, "--source", summary.as_posix(), "--direct", "--no-gate", "test", "--no-index", "--skip-integration")
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: filed (exit 0) with an entry", p.returncode == 0 and written == ["summary.md"],
          (p.returncode, (p.stdout + p.stderr)[-300:], written))


def owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command():
    name = "owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command"
    for link in ("https://github.com/example/..", "https://github.com/../demo", "https://github.com/example/."):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = run_link(Path(td), vault, "source-url", link)
            out = p.stdout + p.stderr
            written = files_under(vault / "nb")
        check(f"{name}: {link}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, out[-300:], written))
        check(f"{name}: {link}: it says it refuses and prints no fetcher command", "Refusing" in out and not commands_in(out), out[-300:])


def raw_whose_repo_line_differs_from_its_source_url_repo_is_refused_naming_both():
    name = "raw_whose_repo_line_differs_from_its_source_url_repo_is_refused_naming_both"
    for repo, source_url in (("example/demo", "https://github.com/other/thing"), ("other/thing", REPO)):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            write_repo_raw(vault, repo=repo, source_url=source_url)
            p = file_with_link(vault, Path(td), REPO)
            out = p.stdout + p.stderr
            written = files_under(vault / "nb" / "wiki")
        check(f"{name}: repo: {repo}, source_url: {source_url}: exit 2 naming both repositories, no entry",
              p.returncode == 2 and "example/demo" in out and "other/thing" in out and written == [], (p.returncode, out[-400:], written))


def raw_whose_repo_line_matches_its_source_url_repo_in_another_spelling_is_accepted():
    name = "raw_whose_repo_line_matches_its_source_url_repo_in_another_spelling_is_accepted"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        write_repo_raw(vault, repo="Example/Demo", source_url="https://www.github.com/example/demo.git")
        p = file_with_link(vault, Path(td), REPO)
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 and the entry is written", p.returncode == 0 and written == ["summary.md"],
          (p.returncode, (p.stdout + p.stderr)[-300:], written))


def repo_link_written_with_www_a_dot_host_case_a_colon_path_or_white_space_is_read_as_a_repo_link():
    name = "repo_link_written_with_www_a_dot_host_case_a_colon_path_or_white_space_is_read_as_a_repo_link"
    from _source_identity import github_repo_link
    cases = {
        "git@www.github.com:1234/tool.git": ("1234", "tool"),   # the ssh address with www: its colon is the path separator
        "git@github.com.:1234/tool.git": ("1234", "tool"),      # with the host's trailing dot
        "GIT@GITHUB.COM:1234/tool.git": ("1234", "tool"),       # in capitals
        "www.github.com/o/r": ("o", "r"),
        "github.com./o/r": ("o", "r"),
        "github.com:o/r": ("o", "r"),                           # a colon in place of the first slash
        "GitHub.com/o/r": ("o", "r"),
        "  github.com/o/r\n": ("o", "r"),
        "github.com:/o/r": None,                                # a colon with no port, then a double slash: no owner
    }
    for link, want in cases.items():
        got = github_repo_link(link)
        check(f"{name}: {link!r} gives {want}", got == want, got)


def github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not():
    name = "github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not"
    from _source_identity import unreadable_github_link
    cases = {
        "https://www.github.com//o/r": True,
        "https://github.com.//o/r": True,
        "https://GitHub.com//o/r": True,
        "https://github.com//1234/tool": True,          # a number that is no port: the first segment of the pair
        "https://github.com:abc//x": True,              # a colon part that is no port
        "git@github.com:1234//tool": True,              # no scheme: the number is an owner, not a port
        "https://github.community/t5": False,           # another host that starts with the same letters
        "https://github.com/someone?tab=a/b": False,    # a query holding a slash does not make a second segment
        "https://github.com//ORGS/x": False,            # a reserved owner, written in capitals
    }
    for link, want in cases.items():
        got = unreadable_github_link(link)
        check(f"{name}: {link!r} gives {want}", got is want, got)


def source_key_keeps_a_host_with_two_trailing_dots_apart_from_the_plain_host():
    name = "source_key_keeps_a_host_with_two_trailing_dots_apart_from_the_plain_host"
    from _source_identity import source_key
    plain = source_key("https://github.com/o/r")
    check(f"{name}: one trailing dot is the plain host", source_key("https://github.com./o/r") == plain, source_key("https://github.com./o/r"))
    check(f"{name}: two trailing dots are another host", source_key("https://github.com../o/r") != plain, source_key("https://github.com../o/r"))


def entry_filed_for_a_mixed_case_link_keeps_the_link_as_written_filing_from_the_same_repo_raw():
    name = "entry_filed_for_a_mixed_case_link_keeps_the_link_as_written_filing_from_the_same_repo_raw"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        write_repo_raw(vault)
        p = file_with_link(vault, td, "https://github.com/Example/Demo")
        entries = [f.read_text(encoding="utf-8") for f in (vault / "nb" / "wiki").rglob("*.md")]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the entry's source_url keeps the capitals of the link", any("source_url: https://github.com/Example/Demo" in e for e in entries),
          [e[:200] for e in entries])


def mixed_case_link_with_a_raw_of_the_same_repo_on_a_refused_route_says_the_route_is_refused():
    name = "mixed_case_link_with_a_raw_of_the_same_repo_on_a_refused_route_says_the_route_is_refused"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        write_repo_raw(vault)
        p = update(vault, "--source", str(file_summary(td)), "--source-url", "https://github.com/Example/Demo", "--raw-path",
                   "raw/repo.md", "--fetch-only")
    check(f"{name}: exit 2", p.returncode == 2, p.returncode)
    check(f"{name}: the message says the route is refused, not that the raw is of another repository",
          "this route is refused even though raw/repo.md is a raw" in p.stderr and " is of " not in p.stderr, p.stderr[-400:])


def raw_of_another_repository_is_refused_naming_what_it_is_of_the_link_plus_the_fetcher_command():
    name = "raw_of_another_repository_is_refused_naming_what_it_is_of_the_link_plus_the_fetcher_command"
    variants = {
        "both lines agree": ("other/thing", "https://github.com/other/thing",
                             "the raw raw/repo.md is of other/thing, but the link https://github.com/example/demo names example/demo."),
        "the repo line only": ("other/thing", "https://example.org/page",
                               "the raw raw/repo.md is of other/thing, but the link"),
        "the lines differ": ("a/b", "https://github.com/c/d", "is of a/b (repo:) and c/d (source_url), but the link"),
    }
    for label, (repo, source_url, expected) in variants.items():
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            vault = notebook(td)
            write_repo_raw(vault, repo, source_url)
            typed = str(vault / "nb" / "raw" / "repo.md")   # typed as a full path: printed as the script resolved it
            p = update(vault, "--source", str(file_summary(td)), "--source-url", REPO, "--raw-path", typed, "--direct",
                       "--no-gate", "test", "--no-index", "--skip-integration")
        check(f"{name}: {label}: exit 2 with the raw named by what it is of, as the script resolved the path",
              p.returncode == 2 and expected in p.stderr, (p.returncode, p.stderr[-400:]))
        check(f"{name}: {label}: the fetcher command for the link's repository follows", COMMAND in p.stderr, p.stderr[-400:])


def good_raw_outside_the_topic_root_is_named_by_its_full_path_in_the_refusal():
    name = "good_raw_outside_the_topic_root_is_named_by_its_full_path_in_the_refusal"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        write_repo_raw(vault)
        outside = td / "elsewhere" / "other-raw.md"
        outside.parent.mkdir()
        outside.write_text((vault / "nb" / "raw" / "repo.md").read_text(encoding="utf-8"), encoding="utf-8")
        p = update(vault, "--source", str(file_summary(td)), "--source-url", REPO, "--raw-path", str(outside), "--fetch-only")
        full = str(outside.resolve())
    check(f"{name}: exit 2 naming the whole path", p.returncode == 2 and f"even though {full} is a raw" in p.stderr, (p.returncode, p.stderr[-400:]))


def relative_raw_path_found_in_the_current_folder_outside_the_topic_root_is_named_by_its_full_path():
    name = "relative_raw_path_found_in_the_current_folder_outside_the_topic_root_is_named_by_its_full_path"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        write_repo_raw(vault)
        here = td / "elsewhere"
        here.mkdir()
        (here / "other-raw.md").write_text((vault / "nb" / "raw" / "repo.md").read_text(encoding="utf-8"), encoding="utf-8")
        env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, https_proxy=DEAD, http_proxy=DEAD, NO_PROXY="", no_proxy="",
                   PYTHONIOENCODING="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            str(file_summary(td)), "--source-url", REPO, "--raw-path", "other-raw.md", "--fetch-only"],
                           capture_output=True, text=True, encoding="utf-8", env=env, cwd=here, timeout=120)
        full = str((here / "other-raw.md").resolve())
    check(f"{name}: exit 2 naming the whole path, not the relative name as typed",
          p.returncode == 2 and f"even though {full} is a raw" in p.stderr and "even though other-raw.md is a raw" not in p.stderr,
          (p.returncode, p.stderr[-400:]))


def topic_root_written_with_a_dot_dot_still_names_the_raw_relative_to_it():
    name = "topic_root_written_with_a_dot_dot_still_names_the_raw_relative_to_it"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        write_repo_raw(vault)
        (td / "x").mkdir()
        p = update(td / "x" / ".." / "vault", "--source", str(file_summary(td)), "--source-url", REPO, "--raw-path", "raw/repo.md",
                   "--fetch-only")
    check(f"{name}: exit 2 and the raw is named by its path under the topic root",
          p.returncode == 2 and "even though raw/repo.md is a raw" in p.stderr, (p.returncode, p.stderr[-400:]))


def local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused():
    name = "local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        vault = notebook(td)
        cwd = td / "cwd"
        local = cwd / "github.com" / "example" / "demo"
        local.parent.mkdir(parents=True)
        local.write_text("# Notes\n\nNotes kept in a folder that is named like a host.\n", encoding="utf-8")
        env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, https_proxy=DEAD, http_proxy=DEAD, NO_PROXY="", no_proxy="",
                   PYTHONIOENCODING="utf-8")
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", "--source",
                            "github.com/example/demo", "--source-url", "https://example.org/notes", "--direct", "--no-gate", "test",
                            "--no-index", "--skip-integration"], capture_output=True, text=True, encoding="utf-8", env=env, cwd=cwd,
                           timeout=120)
    check(f"{name}: exit 0, nothing refused (a --source may be a local path)", p.returncode == 0 and "Refusing" not in p.stderr,
          (p.returncode, (p.stdout + p.stderr)[-400:]))


def source_url_decides_the_refused_link_when_source_plus_source_url_are_both_repo_links():
    name = "source_url_decides_the_refused_link_when_source_plus_source_url_are_both_repo_links"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", "https://github.com/aa/bb", "--source-url", "https://github.com/cc/dd", "--fetch-only")
    check(f"{name}: exit 2 and the message names the --source-url link", p.returncode == 2
          and "https://github.com/cc/dd is a GitHub repository" in p.stderr, (p.returncode, p.stderr[-300:]))


TESTS = (
    arxiv_refusal_prints_the_paper_link_rebuilt_not_the_source_as_typed,
    scp_link_with_an_all_digit_owner_is_refused_naming_its_canonical_command,
    repo_link_with_an_empty_port_is_refused_naming_the_canonical_command_by_either_route,
    github_link_that_cannot_be_read_as_a_repo_link_is_refused_printing_no_command_or_link_text,
    github_page_links_that_are_no_repo_link_are_still_filed_as_pages,
    local_summary_inside_a_folder_named_github_com_is_still_filed,
    owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command,
    raw_whose_repo_line_differs_from_its_source_url_repo_is_refused_naming_both,
    raw_whose_repo_line_matches_its_source_url_repo_in_another_spelling_is_accepted,
    printed_fetcher_command_is_the_canonical_link_whatever_shell_text_the_query_or_fragment_holds,
    printed_fetcher_command_is_the_canonical_link_for_a_line_break_in_the_link,
    owner_or_name_outside_the_github_alphabet_gets_a_refusal_with_no_command,
    refused_route_prints_the_raw_path_as_the_script_resolved_it_not_as_typed,
    trailing_dot_repo_link_is_found_as_a_duplicate_of_the_plain_link,
    entry_filed_under_a_trailing_dot_link_is_found_by_the_plain_link,
    repo_link_written_another_way_is_stored_in_the_entry_as_the_canonical_link,
    host_with_two_trailing_dots_is_no_repo_host,
    source_key_of_a_link_with_a_trailing_dot_host_equals_the_plain_link_key,
    ssh_scheme_repo_link_with_or_without_the_git_user_is_refused_naming_the_canonical_command,
    git_plus_ssh_repo_link_is_refused_naming_the_canonical_command,
    git_plus_https_repo_link_is_refused_naming_the_canonical_command,
    scheme_relative_repo_link_is_refused_naming_the_canonical_command,
    schemeless_repo_link_with_a_port_is_refused_naming_the_canonical_command,
    git_scheme_repo_link_is_refused_naming_the_canonical_command,
    raw_of_another_repo_is_refused_naming_both_repos_writing_no_entry,
    raw_naming_no_repo_is_refused_writing_no_entry,
    raw_whose_repo_differs_only_in_letter_case_is_accepted,
    raw_with_no_repo_line_is_taken_for_the_repo_its_source_url_names,
    repo_link_written_with_www_a_dot_host_case_a_colon_path_or_white_space_is_read_as_a_repo_link,
    github_host_links_in_odd_forms_are_unreadable_while_other_hosts_plus_known_pages_are_not,
    source_key_keeps_a_host_with_two_trailing_dots_apart_from_the_plain_host,
    entry_filed_for_a_mixed_case_link_keeps_the_link_as_written_filing_from_the_same_repo_raw,
    mixed_case_link_with_a_raw_of_the_same_repo_on_a_refused_route_says_the_route_is_refused,
    raw_of_another_repository_is_refused_naming_what_it_is_of_the_link_plus_the_fetcher_command,
    good_raw_outside_the_topic_root_is_named_by_its_full_path_in_the_refusal,
    relative_raw_path_found_in_the_current_folder_outside_the_topic_root_is_named_by_its_full_path,
    topic_root_written_with_a_dot_dot_still_names_the_raw_relative_to_it,
    local_source_path_that_reads_like_a_scheme_less_repo_link_is_filed_not_refused,
    source_url_decides_the_refused_link_when_source_plus_source_url_are_both_repo_links,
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
