#!/usr/bin/env python3
"""Checks for the gold copies of the toolset's seeded files. Never shipped.

    uv run python tests/scripts/test_seeded_gold_files.py [test_name ...]    # exit 0 = every check passed

`seed/best-practices-local/` holds the gold copy of the four files the install creates in the toolset's `local/`
folder (`colours.md`, `review-page.html`, `ingest-review.md`, `overnight-review.md`) and `shipped-versions.json`, the
fingerprint of every version of each one we have shipped. These checks read the real files and hold what a later edit
would break quietly: a literal colour in the layout, a placeholder with no role, a page template that names no layout,
and a gold change shipped without its fingerprint (the message then prints the fingerprint to add). With test names
as arguments only those tests run.
"""
from __future__ import annotations

import importlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import _seeded_toolset  # the helper module beside this file (sys.path[0] when run as a script)

ROOT = Path(__file__).resolve().parents[2]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(ROOT / "scripts"))

if TYPE_CHECKING:
    # The type checker has no sys.path insert to follow, so it reads scripts/ as the `scripts` package and gets the real
    # module types; at run time the bare names below bind the same modules the scripts import one another by.
    from scripts import _entry_checks as ec, _install_tooling as it
else:
    ec = importlib.import_module("_entry_checks")
    it = importlib.import_module("_install_tooling")

results: list[tuple[bool, str]] = []

GOLD_REL = Path("seed") / "best-practices-local"
SEEDED = ["colours.md", "review-page.html", "ingest-review.md", "overnight-review.md"]
PAGE_TEMPLATES = ["ingest-review.md", "overnight-review.md"]
MARKDOWN = ["colours.md", *PAGE_TEMPLATES]


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def _read(pkg: Path, name: str) -> str:
    return (Path(pkg) / GOLD_REL / name).read_text(encoding="utf-8")


# --- the colour scan -----------------------------------------------------------------------------------------------

# The CSS colour keywords. `transparent` and `currentColor` are not colours a user picks, so they are not here.
NAMED_COLOURS = frozenset("""aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet
brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod
darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen
darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue
firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew
hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan
lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray
lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid
mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream
mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise
palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown
salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan
teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen""".split())
COLOUR_FUNCTION = re.compile(r"\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix)\(", re.IGNORECASE)
HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b")
PLACEHOLDER = re.compile(r"%C:([a-z0-9-]+)%")


def literal_colours(page: str) -> list[str]:
    """Every colour written out in the page's <style> block: a hex, a colour function, a colour keyword. A role
    placeholder, var(...), transparent and currentColor are not."""
    style = re.search(r"<style>(.*?)</style>", page, re.DOTALL)
    if not style:
        return ["no <style> block"]
    css = style.group(1)
    found = HEX_COLOUR.findall(css) + [m.group(0) for m in COLOUR_FUNCTION.finditer(css)]
    for value in re.findall(r":([^;{}]*)", PLACEHOLDER.sub("", css)):
        found += [w for w in re.findall(r"[a-z]+", value.lower()) if w in NAMED_COLOURS]
    return found


# --- the colours page ----------------------------------------------------------------------------------------------

ROW = re.compile(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*`([^`]+)`\s*(?:\|\s*`([^`]+)`\s*)?\|", re.MULTILINE)


def colour_roles(colours_md: str) -> dict:
    """{role: (light, dark)} for the roles under 'Light and dark', {role: (value,)} for those under 'Both themes'."""
    roles: dict = {}
    section = ""
    for line in colours_md.splitlines():
        if line.startswith("#"):
            section = line.lower()
            continue
        m = ROW.match(line)
        if not m:
            continue
        role, first, second = m.groups()
        if "both themes" in section:
            roles[role] = (first,)
        elif second is not None:
            roles[role] = (first, second)
    return roles


# The values v1 of the review page uses (the page Mark approved in both themes), written out here by hand.
LIGHT_DARK = {
    "bg": ("#ffffff", "#0f1221"), "ink": ("#1a1f36", "#e9ecf1"), "ink2": ("#3b4260", "#c9cfdb"),
    "mut": ("#5a6179", "#9aa4b2"), "line": ("rgb(26 31 54/.14)", "rgb(255 255 255/.12)"),
    "card": ("#f6f7fb", "rgb(255 255 255/.04)"), "prim": ("#1a1f36", "#2c3557"), "acc": ("#0e7490", "#61dafb"),
    "acc-ink": ("#ffffff", "#0f1221"), "acc-soft": ("#e0f4fa", "rgb(97 218 251/.14)"),
    "acc-txt": ("#0b5a70", "#61dafb"), "pill": ("#e9ecf4", "rgb(255 255 255/.08)"),
}
BOTH_THEMES = {"band": ("#1a1f36",), "band-ink": ("#e9ecf1",), "band-ink2": ("#c9cfdb",), "band-mut": ("#9aa4b2",),
               "band-acc": ("#61dafb",), "prim-ink": ("#e9ecf1",)}


# --- the fingerprints ----------------------------------------------------------------------------------------------

def fingerprint_problems(pkg: Path) -> list[str]:
    """One line per gold file whose current fingerprint is not in shipped-versions.json, saying what to append."""
    listing = json.loads((Path(pkg) / GOLD_REL / "shipped-versions.json").read_text(encoding="utf-8"))
    out = []
    for name in SEEDED:
        mine = it._text_fingerprint(Path(pkg) / GOLD_REL / name)
        if mine not in listing.get(name, []):
            out.append(f'{name} changed: append "{mine}" to its list in shipped-versions.json')
    return out


# --- the tests -----------------------------------------------------------------------------------------------------

def test_the_layout_holds_no_literal_colour():
    found = literal_colours(_read(ROOT, "review-page.html"))
    check("review-page.html: no hex, colour function or colour keyword in its CSS", found == [], found[:8])
    page = _read(ROOT, "review-page.html")
    check("review-page.html: its one <style> block is its only CSS (no style= attribute, no second block)",
          page.count("<style>") == 1 and not re.search(r"\sstyle\s*=", page), page.count("<style>"))


def test_the_colour_scan_names_every_kind_of_literal():
    for sample in ("a{color:#fff}", "a{color:#ffff}", "a{color:#12345678}", "a{color:rgb(1 2 3)}", "a{color:RGBA(1 2 3/.5)}",
                   "a{color:hsl(1 2% 3%)}", "a{color:oklch(1 2 3)}", "a{color:red}", "a{border:1px solid Tomato}",
                   "a{background:linear-gradient(white,#000)}"):
        check(f"{sample}: found", literal_colours(f"<style>{sample}</style>") != [], sample)
    clean = "a{color:%C:bg%;background:transparent;border:1px solid currentColor;outline:3px solid var(--acc)}"
    check("a placeholder, transparent, currentColor and var() are not literals",
          literal_colours(f"<style>{clean}</style>") == [], literal_colours(f"<style>{clean}</style>"))
    check("a page with no <style> block is a finding, not a clean pass", literal_colours("<p>x</p>") != [])
    missed_functions = [f for f in ("rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch", "color", "color-mix")
                        if literal_colours(f"<style>a{{color:{f}(1 2 3)}}</style>") == []]
    check("every colour function is found", missed_functions == [], missed_functions)
    missed_names = [n for n in sorted(NAMED_COLOURS) if literal_colours(f"<style>a{{color:{n}}}</style>") == []]
    check("every colour keyword in the list is found", missed_names == [], missed_names[:5])


def test_the_layout_placeholders_are_exactly_the_colour_roles():
    used = set(PLACEHOLDER.findall(_read(ROOT, "review-page.html")))
    roles = set(colour_roles(_read(ROOT, "colours.md")))
    check("review-page.html uses at least one colour placeholder", bool(used), used)
    check("every placeholder in the layout is a role of colours.md", used <= roles, sorted(used - roles))
    check("every role of colours.md is used by the layout", roles <= used, sorted(roles - used))
    check("no `%C:` is left that the placeholder form does not match",
          "%C:" not in PLACEHOLDER.sub("", _read(ROOT, "review-page.html")))


def test_the_colours_page_gives_each_role_its_v1_value():
    roles = colour_roles(_read(ROOT, "colours.md"))
    want = {**LIGHT_DARK, **BOTH_THEMES}
    check("the roles are exactly v1's, with v1's light and dark values or one both-themes value", roles == want,
          {k: (roles.get(k), want.get(k)) for k in set(roles) | set(want) if roles.get(k) != want.get(k)})


def test_each_page_template_names_a_layout_that_ships():
    for name in PAGE_TEMPLATES:
        text = _read(ROOT, name)
        fm, body = ec.split_frontmatter(text)
        layout = fm.get("layout")
        check(f"{name}: layout is review-page.html", layout == "review-page.html", layout)
        check(f"{name}: that layout is a file of the package and a seeded name",
              (ROOT / GOLD_REL / str(layout)).is_file() and layout in it.SEEDED_FILE_NAMES, layout)
        rule = next((ln for ln in body.splitlines() if ln.strip()), "")
        check(f"{name}: the first line of the body is the build rule, naming the layout and colours.md",
              "review-page.html" in rule and "colours.md" in rule, rule)
        by_script = name == "ingest-review.md"  # the overnight page is filled by hand
        check(f"{name}: the build rule says who fills the layout",
              ("wiki-review-page.py" in rule, "copy the layout" in rule) == (by_script, not by_script), rule)


def test_the_three_markdown_files_have_loadable_frontmatter():
    for name in MARKDOWN:
        text = _read(ROOT, name)
        fm, _body = ec.split_frontmatter(text)
        check(f"{name}: has a frontmatter block with a title, and the lint's loadability check finds nothing",
              text.startswith("---") and bool(fm.get("title")) and ec.check_frontmatter_loadable(text) == [],
              (fm, ec.check_frontmatter_loadable(text)))


def test_shipped_versions_lists_the_four_seeded_names_with_valid_fingerprints():
    listing = json.loads((ROOT / GOLD_REL / "shipped-versions.json").read_text(encoding="utf-8"))
    check("exactly the four seeded names, not the README", sorted(listing) == sorted(SEEDED), sorted(listing))
    ok = all(isinstance(v, list) and v and len(set(v)) == len(v) and all(re.fullmatch(r"[0-9a-f]{64}", f) for f in v)
             for v in listing.values())
    check("each list is non-empty, free of duplicates and made of 64 lowercase hex", ok, listing)
    newest = {n: it._text_fingerprint(ROOT / GOLD_REL / n) for n in SEEDED}
    check("each list ends with the fingerprint of its gold file as it is now", all(v[-1] == newest[n] for n, v in listing.items()),
          {n: v[-1] for n, v in listing.items() if v[-1] != newest[n]})


def test_every_gold_file_fingerprint_is_in_the_list():
    problems = fingerprint_problems(ROOT)
    check("each gold file's current fingerprint is in its list", problems == [], problems)


def test_a_gold_change_without_its_fingerprint_prints_the_one_to_add():
    with tempfile.TemporaryDirectory() as t:
        gold = Path(t) / "pkg" / GOLD_REL
        shutil.copytree(ROOT / GOLD_REL, gold)
        with (gold / "colours.md").open("a", encoding="utf-8", newline="\n") as f:
            f.write("a tweak nobody listed\n")
        problems = fingerprint_problems(Path(t) / "pkg")
        want = it._text_fingerprint(gold / "colours.md")
        check("one problem, for colours.md alone, printing the fingerprint to add and the file to add it to",
              len(problems) == 1 and problems[0].startswith("colours.md") and want in problems[0]
              and "shipped-versions.json" in problems[0], problems)


def test_a_fresh_toolset_is_seeded_cleanly_from_the_shipped_gold():
    with tempfile.TemporaryDirectory() as t:
        root = _seeded_toolset.toolset_in(Path(t))
        before = it.toolset_status(ROOT, root)
        st = it.seed_toolset(ROOT)
        local = root / "wiki" / "best-practices" / "local"
        check("the real package reports no problem with its list and wants all four files seeded",
              before["problems"] == [] and sorted(before["seed"]) == sorted(f"wiki/best-practices/local/{n}" for n in SEEDED),
              before)
        check("the refresh fails nowhere and writes each of the four as the gold copy",
              st["failed"] == [] and all((local / n).read_bytes() == (ROOT / GOLD_REL / n).read_bytes() for n in SEEDED),
              st["failed"])
        after = it.toolset_status(ROOT, root)
        check("afterwards the toolset is current with nothing seeded, kept or wrong",
              after["state"] == "current" and after["seed"] == [] and after["kept"] == [] and after["problems"] == [], after)


def test_the_ingest_template_describes_a_discussion_page():
    text = _read(ROOT, "ingest-review.md")
    blanks = set(re.findall(r"%([A-Z][A-Z0-9_]*)%", _read(ROOT, "review-page.html"))) - {"DATA", "REPORT"}
    filled = set(re.findall(r"^\|\s*`%([A-Z][A-Z0-9_]*)%`", text, re.MULTILINE))
    check("every blank of the layout the session fills has its row", blanks <= filled, sorted(blanks - filled))
    check("the choices are the four about meaning", '`["Discuss", "Card", "Hand off", "Nothing for us"]`' in text)
    named = set(re.findall(r"`([a-z]+)`", text))
    missing = {"slug", "line", "sub", "st", "w", "pick", "why", "opts", "body", "figs", "rows"} - named
    check("every field the session writes is named", not missing, sorted(missing))
    check("the approval wording is gone", "Decide each item" not in text and "need a decision" not in text)
    check("it says the page is for a discussion that goes through every row",
          re.search(r"for\s+a\s+discussion\s+afterwards", text) is not None and "go through every row" in text)


def test_the_ingest_template_names_the_two_sections():
    text = _read(ROOT, "ingest-review.md")
    check("both sections are named", "`Waiting on you`" in text and "`Possible duplicates`" in text)
    bullet = re.search(r"^- `sections`:.*\n((?:  .*\n)+)", text, re.MULTILINE)
    under = re.findall(r"^  - `([^`]+)`", bullet.group(1), re.MULTILINE) if bullet else []
    check("they go in the data's sections", under == ["Waiting on you", "Possible duplicates"], under)
    check("%EXTRA% is left empty", re.search(r"^\|\s*`%EXTRA%`\s*\|\s*leave empty\b", text, re.MULTILINE) is not None)


def test_the_overnight_template_leaves_the_report_empty():
    text = _read(ROOT, "overnight-review.md")
    check("%REPORT% has its row, left empty",
          re.search(r"^\|\s*`%REPORT%`\s*\|\s*leave empty\b", text, re.MULTILINE) is not None)


def test_the_overnight_template_says_how_its_marks_save():
    text = " ".join(_read(ROOT, "overnight-review.md").split())
    check("it says to declare db, so that the marks save",
          "and declare `{db:{}}`, which lets the page save the marks." in text)
    check("it says to use a new artifact for each run", "When you publish it, use a new artifact for each run" in text)


TESTS = (test_the_overnight_template_says_how_its_marks_save, test_the_overnight_template_leaves_the_report_empty, test_the_ingest_template_describes_a_discussion_page,test_the_ingest_template_names_the_two_sections,
         test_the_layout_holds_no_literal_colour,test_the_colour_scan_names_every_kind_of_literal,
         test_the_layout_placeholders_are_exactly_the_colour_roles, test_the_colours_page_gives_each_role_its_v1_value,
         test_each_page_template_names_a_layout_that_ships, test_the_three_markdown_files_have_loadable_frontmatter,
         test_shipped_versions_lists_the_four_seeded_names_with_valid_fingerprints,
         test_every_gold_file_fingerprint_is_in_the_list,
         test_a_gold_change_without_its_fingerprint_prints_the_one_to_add,
         test_a_fresh_toolset_is_seeded_cleanly_from_the_shipped_gold)


def _run(fn):
    """Run one test function; every check it records is named after it, and a crash is a failed check, not the end."""
    first = len(results)
    try:
        with _seeded_toolset.config_restored():
            fn()
    except Exception as e:  # a crash is a failed check named after the test, not the end of the file
        check(f"raised {type(e).__name__}: {e}", False)
    results[first:] = [(ok, f"{fn.__name__}: {name}") for ok, name in results[first:]]


wanted = set(sys.argv[1:])
for _test in TESTS:
    if not wanted or _test.__name__ in wanted:
        _run(_test)

failed = [n for ok, n in results if not ok]
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
