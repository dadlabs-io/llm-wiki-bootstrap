#!/usr/bin/env python3
"""Checks for scripts/wiki-review-page.py, the ingest review page's builder. Never shipped.

    uv run python tests/scripts/test_review_page.py [test_name ...]    # exit 0 = every check passed

Each test runs the script as a subprocess on a temporary notebook (see _review_page_fixture.py) and reads its exit
code and its output files. The page's behaviour in a browser is test_review_page_browser.py's.
"""
from __future__ import annotations

import re
import shutil
import sys
from typing import Callable

from _review_page_fixture import (NOTEBOOK, RUN_ID, Site, build, check, data, entry, page, page_data, row, run_tests,
                                  site, snapshot, write_data)


def test_three_rows_build_a_page() -> None:
    with site() as s:
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-600:]))
        html = page(s)
        rows = page_data(s)["rows"]
        check("rows are numbered 1..N after a stable sort by folder",
              [(r["n"], r["slug"], r["group"]) for r in rows]
              == [(1, "alpha-agent", "research/active"), (2, "beta-tool", "research/tooling"),
                  (3, "gamma-filed", "research/tooling")], [(r["n"], r["slug"], r["group"]) for r in rows])
        check("each row's title is the entry's",
              [r["t"] for r in rows] == ["Alpha agent", "Beta tool", "Gamma </script> %DATA% \\1 <b>title</b>"],
              [r["t"] for r in rows])
        check("an https source_url is the link; any other is empty",
              [r["url"] for r in rows] == ["https://example.com/alpha", "", "https://example.com/gamma"],
              [r["url"] for r in rows])
        check("the session's row fields pass through untouched",
              rows[0]["line"] == "alpha-agent says this" and rows[0]["sub"] == "we should use alpha-agent"
              and rows[0]["st"] == "Held: unsure" and rows[0]["pick"] == "Card"
              and rows[0]["body"] == ["alpha-agent body", ["one", "two"]], rows[0])
        order = (s.run / "review-page-order.txt").read_text(encoding="utf-8").splitlines()
        check("review-page-order.txt lists n, slug, title in table order",
              order == ["1\talpha-agent\tAlpha agent", "2\tbeta-tool\tBeta tool",
                        "3\tgamma-filed\tGamma </script> %DATA% \\1 <b>title</b>"], order)
        outside_data = re.sub(r"^const D=.*;$", "", html, flags=re.MULTILINE)
        check("no %...% blank is left outside the data", not re.search(r"%(?:C:[a-z0-9-]+|[A-Z][A-Z0-9_]*)%", outside_data),
              re.findall(r"%(?:C:[a-z0-9-]+|[A-Z][A-Z0-9_]*)%", outside_data)[:5])
        check("no 'Sample content' line remains", "Sample content" not in html)
        check("the <title> ends with the notebook and the run id",
              f"<title>Ingest review — {NOTEBOOK} {RUN_ID}</title>" in html, re.findall(r"<title>.*</title>", html))
        check("blanks are HTML-escaped", "Proj &lt;x&gt;" in html and 'content="a &quot;quoted&quot; search"' in html)
        check("a title holding </script> cannot close the script", html.count("</script>") == 2, html.count("</script>"))


def test_a_rejected_entry_still_builds() -> None:
    with site() as s:
        entry(s.nb, "_inbox/rejected", "kept-sidecar", "Kept sidecar", "https://example.com/k", "research/long-term")
        entry(s.nb, "_inbox/rejected", "no-sidecar", "No sidecar", "https://example.com/n")
        write_data(s, data([row("kept-sidecar"), row("no-sidecar")]))
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-600:]))
        rows = page_data(s)["rows"] if done.returncode == 0 else []
        check("with a sidecar its target folder is the group; without one the group is rejected",
              [(r["slug"], r["group"]) for r in rows]
              == [("no-sidecar", "rejected"), ("kept-sidecar", "research/long-term")], rows)


def refused(cases: list[tuple[str, Callable[[Site], None], list[str]]]) -> None:
    """Each case spoils a fresh site; the build must refuse it in one line naming the cause, writing nothing."""
    for label, spoil, named in cases:
        with site() as s:
            spoil(s)
            before = snapshot(s.run)
            done = build(s)
            lines = done.stderr.strip().splitlines()
            check(f"{label}: exit 2 with one line naming {named}",
                  done.returncode == 2 and len(lines) == 1 and all(n in lines[0] for n in named),
                  (done.returncode, done.stderr[-300:]))
            check(f"{label}: the run folder is unchanged", snapshot(s.run) == before, sorted(snapshot(s.run)))


def rows_of(*rows: object) -> Callable[[Site], None]:
    return lambda s: write_data(s, data(list(rows)))


def test_a_bad_data_file_is_refused() -> None:
    no_rows = data([row("beta-tool")])
    del no_rows["rows"]
    name = ["review-page-data.txt"]
    refused([
        ("missing", lambda s: (s.run / "review-page-data.txt").unlink(), name),
        ("not JSON", lambda s: write_data(s, "{nope"), name),
        ("not UTF-8", lambda s: (s.run / "review-page-data.txt").write_bytes("{}".encode("utf-16")) and None, name),
        ("not an object", lambda s: write_data(s, []), name),
        ("no rows", lambda s: write_data(s, no_rows), [*name, "rows"]),
        ("empty rows", rows_of(), [*name, "rows"]),
        ("rows not a list", lambda s: write_data(s, {**no_rows, "rows": {"a": 1}}), [*name, "rows"]),
        ("a row that is not an object", rows_of("beta-tool"), [*name, "rows"]),
    ])


def test_a_bad_slug_is_refused() -> None:
    no_slug = row("beta-tool")
    del no_slug["slug"]
    refused([
        ("a row with no slug", rows_of(no_slug), ["slug"]),
        ("a repeated slug", rows_of(row("beta-tool"), row("beta-tool")), ["slug", "beta-tool"]),
        ("a slug with a slash", rows_of(row("research/beta-tool")), ["slug", "research/beta-tool", "path"]),
        ("a slug with a backslash", rows_of(row("a\\beta-tool")), ["slug", "a\\beta-tool", "path"]),
        ("a slug with ..", rows_of(row("..beta-tool")), ["slug", "..beta-tool", "path"]),
        ("a slug with no entry", rows_of(row("no-such-entry")), ["no-such-entry"]),
    ])


def test_a_slug_matching_two_files_is_refused() -> None:
    refused([("two files of one name", lambda s: entry(s.nb, "wiki/research/active", "beta-tool", "Again", "") and None,
              ["_inbox/proposed/beta-tool.md", "wiki/research/active/beta-tool.md"])])


def relayout(layout_line: str) -> Callable[[Site], None]:
    def spoil(s: Site) -> None:
        template = s.templates / "ingest-review.md"
        shutil.copy(s.templates / "review-page.html", s.templates.parent / "outside.html")
        text = template.read_text(encoding="utf-8")
        template.write_text(text.replace("layout: review-page.html\n", layout_line), encoding="utf-8")
    return spoil


def test_a_missing_template_is_refused() -> None:
    def unlink(name: str) -> Callable[[Site], None]:
        return lambda s: (s.templates / name).unlink()

    refused([
        ("no ingest-review.md", unlink("ingest-review.md"), ["ingest-review.md"]),
        ("no colours.md", unlink("colours.md"), ["colours.md"]),
        ("no layout file", unlink("review-page.html"), ["review-page.html"]),
    ])


def test_a_bad_layout_line_is_refused() -> None:
    refused([
        ("no layout: line", relayout(""), ["layout"]),
        ("a layout outside the folder", relayout("layout: ../outside.html\n"), ["layout", "outside.html"]),
    ])


def edit(name: str, old: str, new: str) -> Callable[[Site], None]:
    def spoil(s: Site) -> None:
        path = s.templates / name
        text = path.read_text(encoding="utf-8")
        assert old in text, f"{old!r} is not in {name}"
        path.write_text(text.replace(old, new), encoding="utf-8")
    return spoil


def test_a_page_that_cannot_be_filled_is_refused() -> None:
    no_how = data([row("beta-tool")])
    del no_how["blanks"]["HOW"]
    refused([
        ("a colour role missing", edit("colours.md", "| `acc-soft` |", "| acc-soft |"), ["acc-soft"]),
        ("a blank with no value", lambda s: write_data(s, no_how), ["%HOW%"]),
        ("a layout without %DATA%", edit("review-page.html", "%DATA%", "{}"), ["%DATA%"]),
        ("a layout without a title", edit("review-page.html", "<title>%TITLE%</title>", ""), ["<title>"]),
    ])


def test_a_layout_with_the_report_blank_needs_the_report_file() -> None:
    report = f"{RUN_ID}-run-cycle-report.md"
    refused([("no report file", lambda s: (s.run / report).unlink(), [report])])
    with site() as s:
        layout = s.templates / "review-page.html"
        text = layout.read_text(encoding="utf-8")
        assert "%REPORT%" in text, "the layout has no %REPORT%"
        layout.write_text(text.replace("%REPORT%", ""), encoding="utf-8")
        (s.run / report).unlink()
        done = build(s)
        check("without the blank no report file is needed", done.returncode == 0, (done.returncode, done.stderr[-300:]))


def test_a_failed_write_exits_one() -> None:
    with site() as s:
        (s.run / "review-page.html").mkdir()
        done = build(s)
        lines = done.stderr.strip().splitlines()
        check("exit 1 with one line naming the file",
              done.returncode == 1 and len(lines) == 1 and "review-page.html" in lines[0],
              (done.returncode, done.stderr[-300:]))


TESTS = (test_three_rows_build_a_page, test_a_rejected_entry_still_builds, test_a_bad_data_file_is_refused,
         test_a_bad_slug_is_refused, test_a_slug_matching_two_files_is_refused, test_a_missing_template_is_refused,
         test_a_bad_layout_line_is_refused, test_a_layout_with_the_report_blank_needs_the_report_file, test_a_page_that_cannot_be_filled_is_refused, test_a_failed_write_exits_one)

if __name__ == "__main__":
    sys.exit(run_tests(TESTS))
