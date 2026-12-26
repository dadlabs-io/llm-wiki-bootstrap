#!/usr/bin/env python3
"""Checks for scripts/wiki-review-page.py, the ingest review page's builder. Never shipped.

    uv run python tests/scripts/test_review_page.py [test_name ...]    # exit 0 = every check passed

Each test runs the script as a subprocess on a temporary notebook (see _review_page_fixture.py) and reads its exit
code and its output files. The page's behaviour in a browser is test_review_page_browser.py's.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path
from typing import Callable

if sys.platform == "win32":
    import _winapi

from _review_page_fixture import (BLANK, NOTEBOOK, RUN_ID, Site, build, check, data, entry, page, page_data, row, run_tests,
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
        check("no %...% blank is left outside the data", not BLANK.search(outside_data), BLANK.findall(outside_data)[:5])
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


def test_a_staged_entry_with_no_folder_is_not_called_rejected() -> None:
    with site() as s:
        entry(s.nb, "_inbox/proposed", "no-sidecar", "No sidecar", "https://example.com/n")
        entry(s.nb, "_inbox/proposed", "empty-folder", "Empty folder", "https://example.com/e", "")
        write_data(s, data([row("no-sidecar"), row("empty-folder")]))
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-600:]))
        groups = [(r["slug"], r["group"]) for r in page_data(s)["rows"]] if done.returncode == 0 else []
        check("both sit under their own heading, never under rejected",
              groups == [("no-sidecar", "no folder named"), ("empty-folder", "no folder named")], groups)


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
        ("no rows", lambda s: write_data(s, no_rows), [*name, "`rows`"]),
        ("empty rows", rows_of(), [*name, "`rows`"]),
        ("rows not a list", lambda s: write_data(s, {**no_rows, "rows": {"a": 1}}), [*name, "`rows`"]),
        ("a row that is not an object", rows_of("beta-tool"), [*name, "`rows`"]),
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


def changed(key: str, value: object = None, *, drop: bool = False) -> Callable[[Site], None]:
    """A data file whose second row has `key` set to `value`, or has no `key`."""
    bad = row("alpha-agent", **{key: value})
    if drop:
        del bad[key]
    return rows_of(row("beta-tool"), bad)


def test_a_row_field_of_the_wrong_shape_is_refused() -> None:
    name = "review-page-data.txt"
    refused([(label, changed(key, value), [name, "row 2", f"`{key}`"]) for label, key, value in (
        ("opts not a list", "opts", "Card"),
        ("an option that is not a string", "opts", ["Card", 1]),
        ("body a string", "body", "one paragraph"),
        ("a paragraph that is not a string", "body", [1]),
        ("a bullet that is not a string", "body", [["one", None]]),
        ("st not a string", "st", 3),
        ("pick not a string", "pick", ["Card"]),
        ("line not a string", "line", ["a"]),
        ("sub not a string", "sub", 1),
        ("why not a string", "why", {}),
    )] + [(f"no {key}", changed(key, drop=True), [name, "row 2", f"`{key}`"]) for key in ("opts", "body")])


def sections_of(sections: object) -> Callable[[Site], None]:
    return lambda s: write_data(s, data([row("beta-tool")], sections=sections))


def test_a_section_of_the_wrong_shape_is_refused() -> None:
    name = "review-page-data.txt"
    refused([(label, sections_of(sections), [name, *named]) for label, sections, named in (
        ("sections not a list", {"h": "A", "items": []}, ["`sections`"]),
        ("sections an empty object", {}, ["`sections`"]),
        ("a section that is not an object", ["A"], ["section 1"]),
        ("no items", [{"h": "A"}], ["section 1", "`items`"]),
        ("items not a list", [{"h": "A", "items": "one"}], ["section 1", "`items`"]),
        ("an item that is not a string", [{"h": "A", "items": [{}]}], ["section 1", "`items`"]),
        ("no heading", [{"h": "A", "items": []}, {"items": []}], ["section 2", "`h`"]),
    )])


def figs_of(figs: object) -> Callable[[Site], None]:
    return lambda s: write_data(s, data([row("beta-tool")], figs=figs))


def test_a_figure_of_the_wrong_shape_is_refused() -> None:
    no_figs = data([row("beta-tool")])
    del no_figs["figs"]
    name = ["review-page-data.txt", "`figs`"]
    refused([("no figs", lambda s: write_data(s, no_figs), name)] + [(label, figs_of(figs), name) for label, figs in (
        ("figs not a list", {"v": 1, "l": "a"}),
        ("figs an empty object", {}),
        ("a figure that is not an object", [1]),
        ("a figure with no value", [{"l": "a"}]),
        ("a figure with no label", [{"v": 1}]),
    )])


def test_a_row_without_its_optional_fields_builds() -> None:
    optional = ("st", "pick", "line", "sub", "why")
    with site() as s:
        bare = row("beta-tool")
        for key in optional:
            del bare[key]
        write_data(s, data([bare, row("alpha-agent", **dict.fromkeys(optional))], sections=None))
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        sections = page_data(s)["sections"] if done.returncode == 0 else None
        check("null sections are no sections", sections == [], sections)


def test_a_figure_value_written_as_text_builds() -> None:
    with site() as s:
        write_data(s, data([row("beta-tool")], figs=[{"v": "about 3", "l": "ingested"}]))
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))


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


def test_a_layout_without_the_saving_code_or_the_sections_part_is_refused() -> None:
    refused([
        ("no saving code", edit("review-page.html", "collection('answers')", "collection('other')"),
         ["review-page.html", "collection('answers')"]),
        ("no sections part", edit("review-page.html", 'id="secs"', 'id="other"'), ["review-page.html", 'id="secs"']),
    ])


def test_a_layout_marker_in_the_other_quote_style_builds() -> None:
    for old, new in (("collection('answers')", 'collection("answers")'), ('id="secs"', "id='secs'")):
        with site() as s:
            edit("review-page.html", old, new)(s)
            done = build(s)
            check(f"a layout written {new} builds", done.returncode == 0, (done.returncode, done.stderr[-300:]))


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


def test_a_colour_pair_is_light_then_dark() -> None:
    with site() as s:
        colours = (s.templates / "colours.md").read_text(encoding="utf-8")
        layout = (s.templates / "review-page.html").read_text(encoding="utf-8")
        pairs = [m for m in re.findall(r"^\| `([a-z0-9-]+)` \| `([^`]+)` \| `([^`]+)`", colours, re.MULTILINE)
                 if f"%C:{m[0]}%" in layout and m[1] != m[2]]
        assert pairs, "no light and dark pair the layout uses"
        role, light, dark = pairs[0]
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        check("the light value comes first", f"light-dark({light},{dark})" in page(s), (role, light, dark))
        edit("colours.md", f"| `{role}` | `{light}` | `{dark}`", f"| `{role}` | `{light}` |")(s)
        done = build(s)
        check("a pair with one value is no value", done.returncode == 2 and role in done.stderr,
              (done.returncode, done.stderr[-300:]))


def test_a_refusal_says_what_is_wrong() -> None:
    no_slug = row("beta-tool")
    no_slug["slug"] = ""
    refused([
        ("an empty slug", rows_of(no_slug), ["row 1 has no slug"]),
        ("a colour role missing", edit("colours.md", "| `acc-soft` |", "| acc-soft |"),
         ["colours.md has no value for the role acc-soft"]),
    ])


def test_a_title_with_a_tab_stays_one_field_of_the_order_file() -> None:
    with site() as s:
        entry(s.nb, "wiki/research/tooling", "delta-tabbed", "Delta", "https://example.com/d")
        path = s.nb / "wiki" / "research" / "tooling" / "delta-tabbed.md"
        path.write_text(path.read_text(encoding="utf-8").replace('title: "Delta"', 'title: "Delta\tparts"'),
                        encoding="utf-8")
        write_data(s, data([row("delta-tabbed")]))
        done = build(s)
        order = (s.run / "review-page-order.txt").read_text(encoding="utf-8") if done.returncode == 0 else ""
        check("the tab becomes a space", order == "1\tdelta-tabbed\tDelta parts\n", (order, done.stderr[-300:]))


def test_a_dropped_link_leaves_no_closing_tag() -> None:
    with site() as s:
        (s.run / f"{RUN_ID}-run-cycle-report.md").write_text(
            "[one](http://example.com/a) and [two](https://example.com/b) and [three](../up.md)\n", encoding="utf-8")
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        report = page(s).split('id="report"', 1)[-1].split("</main>", 1)[0]
        counts = (len(re.findall(r"<a[ >]", report)), report.count("</a>"))
        check("one link opens and one closes", counts == (1, 1), (counts, report[:300]))


def test_a_windows_path_in_the_report_keeps_its_backslash() -> None:
    lines = [r"Moved C:\notes\_inbox today.", "", "| Folder | Bar |", "| --- | --- |", r"| C:\notes\_inbox | a\|b |",
             "", r"Run `C:\notes\_inbox` once."]
    with site() as s:
        (s.run / f"{RUN_ID}-run-cycle-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        report = page(s).split('id="report"', 1)[-1].split("</main>", 1)[0]
        check("plain text keeps it", r"<p>Moved C:\notes\_inbox today.</p>" in report, report[:400])
        check("a table cell keeps it", r"<td>C:\notes\_inbox</td>" in report, report[:400])
        check("a code span holds one backslash", r"<code>C:\notes\_inbox</code>" in report, report[:400])
        check("a bar written with a backslash in a cell is a bar", "<td>a|b</td>" in report, report[:400])


def build_in_project_wiki(s: Site, project: str) -> str:
    """Turn a copy of the site's notebook into a wiki kept inside `project` (<project>/llm-wiki, no registry), build
    it and return the page's <title>."""
    proj = s.proj.parent / project
    nb = proj / "llm-wiki"
    shutil.copytree(s.nb, nb)
    (proj / ".claude").mkdir()
    config = {"llm_wiki_root": nb.as_posix(), "vault_root": proj.as_posix(), "wiki_topic": "llm-wiki"}
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps(config), encoding="utf-8")
    there = Site(proj, nb, nb / s.run.relative_to(s.nb), s.templates)
    done = build(there, "llm-wiki")
    assert done.returncode == 0, done.stderr[-600:]
    return re.findall(r"<title>(.*)</title>", page(there))[0]


def test_an_in_project_wiki_is_titled_by_its_project_folder() -> None:
    with site() as s:
        titles = [build_in_project_wiki(s, "alpha-proj"), build_in_project_wiki(s, "beta-proj")]
        check("the same run id gives each project its own title ending",
              titles == [f"Ingest review — alpha-proj llm-wiki {RUN_ID}", f"Ingest review — beta-proj llm-wiki {RUN_ID}"], titles)


def test_a_relative_vault_root_still_names_the_project_folder() -> None:
    with site() as s:
        build_in_project_wiki(s, "alpha-proj")
        proj = s.proj.parent / "alpha-proj"
        config = {"vault_root": ".", "wiki_topic": "llm-wiki"}
        (proj / ".claude" / "wiki-config.json").write_text(json.dumps(config), encoding="utf-8")
        there = Site(proj, proj / "llm-wiki", proj / "llm-wiki" / s.run.relative_to(s.nb), s.templates)
        done = build(there, "llm-wiki")
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        titles = re.findall(r"<title>(.*)</title>", page(there))
        check("the title names the project folder", titles == [f"Ingest review — alpha-proj llm-wiki {RUN_ID}"], titles)


def test_an_in_project_wiki_is_titled_apart_from_a_registry_notebook_of_its_name() -> None:
    with site() as s:
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        titles = [*re.findall(r"<title>(.*)</title>", page(s)), build_in_project_wiki(s, NOTEBOOK)]
        check("only the in-project one says llm-wiki",
              titles == [f"Ingest review — {NOTEBOOK} {RUN_ID}", f"Ingest review — {NOTEBOOK} llm-wiki {RUN_ID}"], titles)


def link_folder(link: Path, target: Path) -> None:
    """A junction on Windows, which needs no admin rights there; a symlink elsewhere."""
    if sys.platform == "win32":
        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def test_a_linked_llm_wiki_is_titled_by_the_folder_holding_the_link() -> None:
    with site() as s:
        build_in_project_wiki(s, "alpha-proj")
        proj = s.proj.parent / "alpha-proj"
        link = proj / "llm-wiki"
        target = s.proj.parent / "stored" / "shared-wiki"
        shutil.move(link, target)
        link_folder(link, target)
        there = Site(proj, link, link / s.run.relative_to(s.nb), s.templates)
        done = build(there, "llm-wiki")
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        titles = re.findall(r"<title>(.*)</title>", page(there))
        check("the link is not followed", titles == [f"Ingest review — alpha-proj llm-wiki {RUN_ID}"], titles)


def test_a_project_root_key_does_not_change_the_title_suffix() -> None:
    with site() as s:
        registry = s.proj.parent / "vault" / "linked-notebooks.json"
        entry_of = {"root": f"notebooks/{NOTEBOOK}", "project_root": "elsewhere"}
        registry.write_text(json.dumps({"notebooks": {NOTEBOOK: entry_of}}), encoding="utf-8")
        done = build(s)
        check("exit 0", done.returncode == 0, (done.returncode, done.stderr[-300:]))
        titles = re.findall(r"<title>(.*)</title>", page(s))
        check("its project_root does not name it", titles == [f"Ingest review — {NOTEBOOK} {RUN_ID}"], titles)


TESTS = (test_an_in_project_wiki_is_titled_by_its_project_folder, test_a_relative_vault_root_still_names_the_project_folder,
         test_an_in_project_wiki_is_titled_apart_from_a_registry_notebook_of_its_name,
         test_a_linked_llm_wiki_is_titled_by_the_folder_holding_the_link,
         test_a_project_root_key_does_not_change_the_title_suffix,
         test_three_rows_build_a_page, test_a_rejected_entry_still_builds, test_a_bad_data_file_is_refused,
         test_a_bad_slug_is_refused, test_a_slug_matching_two_files_is_refused, test_a_missing_template_is_refused,
         test_a_bad_layout_line_is_refused, test_a_layout_with_the_report_blank_needs_the_report_file, test_a_page_that_cannot_be_filled_is_refused, test_a_failed_write_exits_one, test_a_colour_pair_is_light_then_dark,
         test_a_refusal_says_what_is_wrong, test_a_title_with_a_tab_stays_one_field_of_the_order_file,
         test_a_dropped_link_leaves_no_closing_tag, test_a_staged_entry_with_no_folder_is_not_called_rejected,
         test_a_row_field_of_the_wrong_shape_is_refused, test_a_section_of_the_wrong_shape_is_refused,
         test_a_figure_of_the_wrong_shape_is_refused, test_a_layout_without_the_saving_code_or_the_sections_part_is_refused,
         test_a_row_without_its_optional_fields_builds, test_a_layout_marker_in_the_other_quote_style_builds, test_a_figure_value_written_as_text_builds,
         test_a_windows_path_in_the_report_keeps_its_backslash)

if __name__ == "__main__":
    sys.exit(run_tests(TESTS))
