#!/usr/bin/env python3
"""Build a run's ingest review page from its data file and the user's templates.

    wiki-review-page.py --topic <notebook> --run-folder <folder> --templates <folder>

Reads <run folder>/review-page-data.txt (the words the cycle session wrote) and writes review-page.html and
review-page-order.txt beside it. It holds no wording and no row design: both are in the templates folder
(ingest-review.md names the layout, colours.md has the colour values). The script adds four fields to each row: the
entry's title, its https link, its folder and its number."""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore

from _atomic_io import atomic_write_text
from _cycle_common import entries, staged
from _entry_checks import split_frontmatter
from _wiki_config import DEFAULT_TOPIC_FALLBACK, topic_root

PLACEHOLDER = re.compile(r"%(C:[a-z0-9-]+|[A-Z][A-Z0-9_]*)%")
COLOUR_ROW = re.compile(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*`([^`]+)`\s*(?:\|\s*`([^`]+)`\s*)?\|")


def colour_values(text: str) -> dict[str, str]:
    """{placeholder name: CSS value} from colours.md: a pair under "Light and dark", one value under "Both themes"."""
    values: dict[str, str] = {}
    section = ""
    for line in text.splitlines():
        if line.startswith("#"):
            section = line.lower()
            continue
        found = COLOUR_ROW.match(line)
        if not found:
            continue
        role, first, second = found.groups()
        if "both themes" in section:
            values[f"C:{role}"] = first
        elif second is not None:
            values[f"C:{role}"] = f"light-dark({first},{second})"
    return values


def https_links_only(state: StateCore) -> None:
    """Every link that is not https://, written or bare, is left as its text: its open and close tokens are dropped."""
    for block in state.tokens:
        kept = []
        keep = False  # links do not nest, so one flag pairs each close with its open
        for token in block.children or []:
            if token.type == "link_open":
                keep = str(token.attrGet("href")).lower().startswith("https://")
                if not keep:
                    continue
                token.attrSet("target", "_blank")
                token.attrSet("rel", "noopener")
            elif token.type == "link_close" and not keep:
                continue
            kept.append(token)
        if block.children:
            block.children = kept


def report_html(text: str) -> str:
    """The run report as HTML: only the converter's own tags, raw HTML escaped, no images, https links alone. A
    backslash is kept as written, so a Windows path stays whole, except before a bar in a table cell."""
    md = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(["table", "linkify"])
    md.disable(["image", "escape"])
    md.linkify.set({"fuzzy_link": False, "fuzzy_email": False})  # a bare URL needs its scheme written
    md.validateLink = lambda url: True  # every link becomes a token, so https_links_only sees it and keeps its text
    md.core.ruler.push("https_links_only", https_links_only)
    md.add_render_rule("table_open", lambda *_: '<div class="scroll"><table>\n')
    md.add_render_rule("table_close", lambda *_: "</table></div>\n")
    return md.render(text)


class Refused(Exception):
    """A bad input: nothing is written."""


def read(path: Path) -> str:
    if not path.is_file():
        raise Refused(f"{path.name} is missing: {path}")
    return path.read_text(encoding="utf-8")


def is_string_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def check_shapes(name: str, data: dict) -> None:
    """Refuse what the page could not show properly: a bad list stops the layout's script part way, and the page saves
    nothing; a bad label or text shows as nonsense. The row's text fields may be absent or null."""
    figs = data.get("figs")
    if not (isinstance(figs, list) and all(isinstance(f, dict) and isinstance(f.get("v"), (int, float, str))
                                           and isinstance(f.get("l"), str) for f in figs)):
        raise Refused(f"{name}: `figs` is not a list of objects with a value `v` and a label `l`")
    for number, row in enumerate(data["rows"], 1):
        where = f"{name}: row {number} ({row['slug']})"
        if not is_string_list(row.get("opts")):
            raise Refused(f"{where}: `opts` is not a list of strings")
        body = row.get("body")
        if not (isinstance(body, list) and all(isinstance(p, str) or is_string_list(p) for p in body)):
            raise Refused(f"{where}: `body` is not a list of strings and lists of strings")
        for key in ("st", "pick", "line", "sub", "why"):
            if row.get(key) is not None and not isinstance(row[key], str):
                raise Refused(f"{where}: `{key}` is not a string")
    sections = data["sections"]
    if not isinstance(sections, list):
        raise Refused(f"{name}: `sections` is not a list")
    for number, section in enumerate(sections, 1):
        where = f"{name}: section {number}"
        if not isinstance(section, dict):
            raise Refused(f"{where} is not an object")
        if not isinstance(section.get("h"), str):
            raise Refused(f"{where}: `h` is not a string")
        if not is_string_list(section.get("items")):
            raise Refused(f"{where}: `items` is not a list of strings")


def read_data(path: Path) -> dict:
    """The data file as an object whose rows each name one slug, no two the same, in the shapes the page reads."""
    try:
        data = json.loads(read(path))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise Refused(f"{path.name} is not JSON: {error}") from error
    rows = data.get("rows") if isinstance(data, dict) else None
    if not (isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows)):
        raise Refused(f"{path.name}: `rows` is not a non-empty list of objects")
    seen: set[str] = set()
    for number, given in enumerate(rows, 1):
        slug = given.get("slug")
        if not isinstance(slug, str) or not slug:
            raise Refused(f"{path.name}: row {number} has no slug")
        if "/" in slug or "\\" in slug or ".." in slug:
            raise Refused(f"{path.name}: the slug {slug} holds a path")
        if slug in seen:
            raise Refused(f"{path.name}: the slug {slug} is on two rows")
        seen.add(slug)
    if data.get("sections") is None:  # absent or null: no sections
        data["sections"] = []
    check_shapes(path.name, data)
    return data


def with_entry_fields(nb: Path, rows: list[dict]) -> list[dict]:
    """The rows in table order (by folder, the data file's order within one), each with t, url, group and n."""
    rejected = [f"_inbox/rejected/{p.name}" for p in (nb / "_inbox" / "rejected").glob("*.md")]
    paths: dict[str, list[str]] = {}
    for rel in entries(nb) + staged(nb) + rejected:
        paths.setdefault(Path(rel).stem, []).append(rel)
    out = []
    for given in rows:
        found = paths.get(given["slug"], [])
        if not found:
            raise Refused(f"no entry for the slug {given['slug']} in wiki/, _inbox/proposed/ or _inbox/rejected/")
        if len(found) > 1:
            raise Refused(f"the slug {given['slug']} names more than one file: {', '.join(found)}")
        path = nb / found[0]
        front = split_frontmatter(path.read_text(encoding="utf-8"), flat=True)[0]
        url = front.get("source_url", "")
        if path.is_relative_to(nb / "wiki"):
            group = path.parent.relative_to(nb / "wiki").as_posix()
        else:
            sidecar = path.with_suffix(".proposed_metadata.json")
            meta = json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else {}
            unnamed = "rejected" if path.is_relative_to(nb / "_inbox" / "rejected") else "no folder named"
            group = meta.get("target_folder") or unnamed
        out.append({**given, "t": front["title"], "url": url if url.startswith("https://") else "", "group": group})
    out.sort(key=lambda r: r["group"])
    return [{**r, "n": n} for n, r in enumerate(out, 1)]


def build(nb: Path, run: Path, templates: Path) -> tuple[str, list[dict]]:
    """(the page, its rows in table order)."""
    data = read_data(run / "review-page-data.txt")
    front = split_frontmatter(read(templates / "ingest-review.md"), flat=True)[0]
    named = front.get("layout")
    if not named:
        raise Refused("ingest-review.md has no `layout:` in its frontmatter")
    if not (templates / named).resolve().is_relative_to(templates.resolve()):
        raise Refused(f"ingest-review.md: layout {named} points outside the templates folder")
    layout = read(templates / named)
    single_quoted = layout.replace('"', "'")  # the two markers may be written in either quote style
    for needed, sign in (("%DATA%", "%DATA%"), ("<title>", "</title>"),
                         ("saving code (collection('answers'))", "collection('answers')"),
                         ('sections part (id="secs")', "id='secs'")):
        if sign not in single_quoted:
            raise Refused(f"{named} has no {needed}")
    rows = with_entry_fields(nb, data["rows"])

    values = {name: html.escape(str(value)) for name, value in data.get("blanks", {}).items()}
    values.update(colour_values(read(templates / "colours.md")))
    if "%REPORT%" in layout:
        values["REPORT"] = report_html(read(run / f"{run.name}-run-cycle-report.md"))
    for name in PLACEHOLDER.findall(layout):
        if name == "DATA" or name in values:
            continue
        if name.startswith("C:"):
            raise Refused(f"colours.md has no value for the role {name[2:]}")
        raise Refused(f"no value for the blank %{name}% of {named}")
    # Every wiki kept inside its project is in a folder of one name, so there the title names the project's folder and
    # that name: the folder alone could be a registry notebook's. The path is made absolute before the last step is
    # taken, not after, so that a link at llm-wiki is not followed.
    title_name = f"{nb.parent.resolve().name} {nb.name}" if nb.name == DEFAULT_TOPIC_FALLBACK else nb.name
    suffix = html.escape(f" — {title_name} {run.name}")
    layout = layout.replace("</title>", f"{suffix}</title>", 1)
    # "<" as \u003c: no text in the data can close the page's <script> element
    shown = {"figs": data["figs"], "rows": rows, "sections": data["sections"]}
    values["DATA"] = json.dumps(shown, ensure_ascii=False).replace("<", "\\u003c")
    # one pass with a function: text put in is never read again, and its backslashes stay as they are
    return PLACEHOLDER.sub(lambda found: values[found.group(1)], layout), rows


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Build a run's ingest review page.")
    parser.add_argument("--topic", required=True, help="the notebook's name")
    parser.add_argument("--run-folder", required=True, type=Path)
    parser.add_argument("--templates", required=True, type=Path, help="the folder holding ingest-review.md")
    args = parser.parse_args()
    run = args.run_folder.resolve()
    try:
        page, rows = build(Path(topic_root(args.topic)), run, args.templates)
    except Refused as refusal:
        print(f"refused: {' '.join(str(refusal).split())}", file=sys.stderr)
        return 2
    order = "".join(f"{r['n']}\t{r['slug']}\t{' '.join(r['t'].split())}\n" for r in rows)
    for name, text in (("review-page.html", page), ("review-page-order.txt", order)):
        try:
            atomic_write_text(run / name, text)
        except OSError as error:
            print(f"could not write {run / name}: {error}", file=sys.stderr)
            return 1
    print(f"built {run / 'review-page.html'}: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
