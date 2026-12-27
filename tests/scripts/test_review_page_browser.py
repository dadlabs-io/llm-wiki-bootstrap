#!/usr/bin/env python3
"""Checks for the ingest review page's behaviour: the built file in headless Chromium. Never shipped.

    uv run python tests/scripts/test_review_page_browser.py [test_name ...]    # exit 0 = every check passed

Needs `playwright install chromium`; a missing browser fails the tests, it never skips them.
"""
from __future__ import annotations

import contextlib
import json
import sys
from pathlib import Path
from typing import Callable, Iterator

from playwright.sync_api import Page, sync_playwright

from _review_page_fixture import (BLANK, CHOICES, HOSTILE_TITLE, RUN_ID, Site, build, check, data, row, run_tests, site,
                                  write_data)


@contextlib.contextmanager
def browser_page(path: Path, prepare: Callable[[Page], None] | None = None, label: str = "",
                 **context: object) -> Iterator[Page]:
    """The built file open in a new Chromium page, `prepare` run on the page before it loads; an error thrown by
    the page's script fails the test."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            tab = browser.new_context(**context).new_page()
            errors: list[str] = []
            tab.on("pageerror", lambda e: errors.append(str(e)))
            if prepare:
                prepare(tab)
            tab.goto(path.as_uri())
            yield tab
            check(f"{label}the page's script throws no error", not errors, errors)
        finally:
            browser.close()


def built(s: Site) -> Path:
    done = build(s)
    assert done.returncode == 0, done.stderr[-600:]
    return s.run / "review-page.html"


def test_the_table_shows_each_row_under_its_folder() -> None:
    with site() as s:
        rows = [row("beta-tool"), row("alpha-agent", st="Held: unsure", w=1), row("gamma-filed")]
        del rows[2]["line"]
        write_data(s, data(rows))
        with browser_page(built(s)) as tab:
            lines = tab.locator("#tb tr").all()
            shape = [(tr.get_attribute("class") or "", tr.locator("td.n").all_inner_texts(), tr.inner_text().strip())
                     for tr in lines]
            check("folder headings, each over its rows, numbered in table order",
                  [(c, n) for c, n, _ in shape] == [("grp", []), ("", ["1"]), ("grp", []), ("", ["2"]), ("", ["3"])]
                  and shape[0][2] == "research/active" and shape[2][2] == "research/tooling", shape)
            links = [tab.locator("#tb td.n").nth(i).locator("a") for i in range(3)]
            check("each number links to its https source",
                  links[0].get_attribute("href") == "https://example.com/alpha"
                  and links[2].get_attribute("href") == "https://example.com/gamma", links[0].get_attribute("href"))
            check("a source that is not https has no link", links[1].count() == 0, links[1].count())
            first = tab.locator("#tb td.t").nth(0)
            check("what the source says links to the row's details",
                  first.locator("a").inner_text() == "alpha-agent says this"
                  and first.locator("a").get_attribute("href") == "#i1", first.inner_html())
            muted = tab.locator("#tb").evaluate("e => getComputedStyle(e.closest('table').querySelector('th')).color")
            sub = first.locator(".sub")
            check("our note sits under it in grey",
                  sub.inner_text() == "we should use alpha-agent"
                  and sub.evaluate("e => getComputedStyle(e).color") == muted
                  and sub.bounding_box()["y"] > first.locator("a").bounding_box()["y"], first.inner_html())
            check("a row with no line shows its title as text",
                  tab.locator("#tb td.t a").nth(2).inner_text() == HOSTILE_TITLE,
                  tab.locator("#tb td.t a").nth(2).inner_text())
            check("the status shows", tab.locator("#tb .st").all_inner_texts() == ["Held: unsure", "Staged", "Staged"],
                  tab.locator("#tb .st").all_inner_texts())
            buttons = tab.locator("#tb tr").nth(1).locator(".seg button")
            check("the choices are the row's", buttons.all_inner_texts() == CHOICES, buttons.all_inner_texts())
            shadows = buttons.evaluate_all("bs => bs.map(b => getComputedStyle(b).boxShadow)")
            check("the pick alone is highlighted", [x != "none" for x in shadows] == [False, True, False, False], shadows)
            check("each row has a note box", tab.locator("#tb input.nt").count() == 3)
            first.locator("a").click()
            check("the details offer the way back to the table",
                  tab.url.endswith("#i1") and tab.locator("section#i1 a.top").inner_text() == "Back to the table"
                  and tab.locator("section#i1 a.top").get_attribute("href") == "#top")


def test_each_detail_leads_to_the_next() -> None:
    with site() as s:
        write_data(s, data([row("beta-tool"), row("alpha-agent"), row("gamma-filed")]))
        with browser_page(built(s), reduced_motion="reduce") as tab:
            links = tab.locator("#dets a.next")
            check("every row but the last offers the next item",
                  [(a.inner_text(), a.get_attribute("href")) for a in links.all()]
                  == [("Next item", "#i2"), ("Next item", "#i3")], tab.locator("#dets").inner_text()[-300:])
            check("the last row has no such link", tab.locator("#dets section:last-child a.next").count() == 0)
            if links.count() != 2:
                return
            back, following = tab.locator("section#i1 a.top"), links.first
            style = "e => { const c = getComputedStyle(e); return [c.color, c.fontWeight, c.fontSize] }"
            check("it looks like the link back to the table", following.evaluate(style) == back.evaluate(style),
                  (following.evaluate(style), back.evaluate(style)))
            left, right, card = back.bounding_box(), following.bounding_box(), tab.locator("section#i1").bounding_box()
            check("it sits on the same line, at the right edge", abs(left["y"] - right["y"]) < 1
                  and 0 <= card["x"] + card["width"] - right["x"] - right["width"] < 25, (left, right, card))
            following.click()
            check("a click goes to the next item's details", tab.url.endswith("#i2")
                  and 0 <= tab.locator("section#i2").bounding_box()["y"] < 40, tab.locator("section#i2").bounding_box())


def test_the_title_in_the_details_opens_the_source() -> None:
    with site() as s:
        write_data(s, data([row("beta-tool"), row("alpha-agent"), row("gamma-filed")]))
        with browser_page(built(s)) as tab:
            links = tab.locator("#dets h3 a")
            shown = links.evaluate_all("a => a.map(x => [x.closest('h3').innerText, x.innerText, x.getAttribute('href'), "
                                       "x.target, x.rel])")
            titles = [text.split(" ", 1)[1] for text in tab.locator("#dets h3").all_inner_texts()]
            check("the title is the link to an https source, in a new tab; for any other source it is plain text",
                  shown == [["1 " + titles[0], titles[0], "https://example.com/alpha", "_blank", "noopener"],
                            ["3 " + titles[2], titles[2], "https://example.com/gamma", "_blank", "noopener"]], shown)


def test_a_row_with_no_status_or_pick_shows_nothing_in_their_place() -> None:
    with site() as s:
        bare = row("beta-tool")
        for key in ("st", "pick"):
            del bare[key]
        write_data(s, data([bare, row("alpha-agent", st=None, pick=None)]))
        with browser_page(built(s)) as tab:
            text = tab.locator("body").inner_text()
            check("no 'undefined' or 'null' shows", "undefined" not in text and "null" not in text, text[:600])
            check("no status badge is drawn", tab.locator(".st").count() == 0, tab.locator(".st").count())
            cells = tab.locator("#tb td.pk").all_inner_texts()
            empty = tab.locator("#tb td:nth-child(3):empty").count()
            check("the status and pick cells are empty", cells == ["", ""] and empty == 2, (cells, empty))
            details = tab.locator("#dets").inner_text()
            check("the details name no pick", "My pick" not in details, details[:400])


def test_a_waiting_row_with_no_status_shows_a_waiting_badge() -> None:
    with site() as s:
        absent = row("beta-tool", w=1)
        del absent["st"]
        write_data(s, data([absent, row("alpha-agent", st=None, w=1)]))
        with browser_page(built(s)) as tab:
            for where, name in (("#tb .st", "table"), ("#dets .st", "details")):
                badges = tab.locator(where)
                check(f"each waiting row has a Waiting badge in the {name}",
                      badges.all_inner_texts() == ["Waiting", "Waiting"], badges.all_inner_texts())
                classes = badges.evaluate_all("bs => bs.map(b => b.className)")
                check(f"the badges in the {name} are coloured as waiting", classes == ["st w", "st w"], classes)


def test_the_waiting_colour_follows_the_w_flag() -> None:
    with site() as s:
        # the status words disagree with the flag, so only the flag can give these classes
        write_data(s, data([row("beta-tool", st="Held: unsure", w=0), row("alpha-agent", st="Filed", w=1)]))
        with browser_page(built(s)) as tab:
            for where, name in (("#tb .st", "table"), ("#dets .st", "details")):
                badges = tab.locator(where).evaluate_all("bs => bs.map(b => [b.innerText, b.className])")
                check(f"in the {name} the flagged badge alone has the waiting colour",
                      badges == [["Filed", "st w"], ["Held: unsure", "st"]], badges)


def test_sections_are_headed_lists_after_the_table() -> None:
    with site() as s:
        sections = [{"h": "Waiting on <you>", "items": ["Save <img src=x> as a PDF", "second"]},
                    {"h": "Possible duplicates", "items": []}]
        write_data(s, data([row("beta-tool")], sections=sections))
        with browser_page(built(s)) as tab:
            headings = tab.locator("main h2").all_inner_texts()
            check("a section with items has its heading after the table, an empty one none",
                  headings == ["What we ingested", "Waiting on <you>", "Details"], headings)
            items = tab.locator("main ul.list li").all_inner_texts()
            check("its items are a list, shown as text",
                  items == ["Save <img src=x> as a PDF", "second"] and tab.locator("main img").count() == 0, items)
            under = tab.locator("main h2", has_text="Waiting on").locator("xpath=following-sibling::*[1][self::ul]/li")
            check("the list sits right under its heading", under.all_inner_texts() == items, under.all_inner_texts())
            table_end = tab.locator("main table").bounding_box()
            heading = tab.locator("main h2", has_text="Waiting on").bounding_box()
            details = tab.locator("#dets").bounding_box()
            check("it comes after the table, before the details",
                  table_end["y"] + table_end["height"] <= heading["y"] < details["y"], (table_end, heading, details))
        write_data(s, data([row("beta-tool")]))
        with browser_page(built(s)) as tab:
            headings = tab.locator("main h2").all_inner_texts()
            check("no sections in the data renders none",
                  headings == ["What we ingested", "Details"] and tab.locator("main ul.list").count() == 0, headings)


def write_report(s: Site, text: str) -> None:
    (s.run / f"{RUN_ID}-run-cycle-report.md").write_text(text, encoding="utf-8")


def test_the_run_report_is_at_the_bottom_of_the_page() -> None:
    with site() as s:
        write_report(s, "# Wiki Cycle Report\n\n## Health\n\n| Step | Status |\n|---|---|\n| lint | ok |\n\n"
                        "See [the log](https://example.com/log).\n")
        with browser_page(built(s), reduced_motion="reduce") as tab:  # no smooth scroll still under way when read
            report = tab.locator("#report")
            check("its headings are headings", report.locator("h1").all_inner_texts() == ["Wiki Cycle Report"]
                  and report.locator("h2").all_inner_texts() == ["Health"], report.inner_html())
            check("its table is a table", report.locator("table th").all_inner_texts() == ["Step", "Status"]
                  and report.locator("table td").all_inner_texts() == ["lint", "ok"], report.inner_html())
            link = report.locator("a")
            check("an https link can be clicked, opening a new tab",
                  link.get_attribute("href") == "https://example.com/log" and link.inner_text() == "the log"
                  and link.get_attribute("target") == "_blank" and link.get_attribute("rel") == "noopener",
                  report.inner_html())
            details = tab.locator("#dets").bounding_box()
            check("it is under the details", report.bounding_box()["y"] >= details["y"] + details["height"])
            check("nothing comes after it in the page's body",
                  tab.evaluate("document.querySelector('main').lastElementChild.id") == "report")
            top = tab.locator("header a[href='#report']")
            check("a link at the top shows", top.is_visible(), top.count())
            top.click()
            check("it jumps to the report", tab.url.endswith("#report")
                  and tab.evaluate("document.querySelector('#report').getBoundingClientRect().top < innerHeight"), tab.url)


def test_a_layout_without_the_report_shows_no_report_link() -> None:
    with site() as s:
        layout = s.templates / "review-page.html"
        text = layout.read_text(encoding="utf-8")
        assert "%REPORT%" in text, "the layout has no %REPORT%"
        layout.write_text(text.replace("%REPORT%", ""), encoding="utf-8")
        with browser_page(built(s)) as tab:
            check("no link to a report is shown", not tab.locator("a[href='#report']").is_visible())
            shown = tab.locator("header a:visible").count()
            check("the header shows no link at all", shown == 0, shown)
            check("no report section is shown", not tab.locator("#report").is_visible())


HOSTILE_REPORT = r"""# Report

<script>window.pwned = 1</script>

Inline <img src=x onerror="window.pwned = 2"> and <b>bold</b>.

| cell |
|---|
| <iframe src=x></iframe> |

[titled](https://example.com/t "<b>title</b>")

[relative](../up.md) [plain](http://example.com/h) [script](javascript:alert(1)) <javascript:alert(2)>
[data](data:text/html,x) [by reference][r] [other host](//example.com/p)

![picture](https://example.com/p.png) ![local](pic.png)

\[escaped link](javascript:alert(3))

\![escaped picture](https://example.com/e.png)

\<b>escaped tag</b>

[r]: http://example.com/ref
"""


def test_markup_in_the_report_is_shown_as_text() -> None:
    with site() as s:
        write_report(s, HOSTILE_REPORT)
        with browser_page(built(s)) as tab:
            report = tab.locator("#report")
            made = report.evaluate("e => [...e.querySelectorAll('script,img,iframe,b')].map(x => x.tagName)")
            check("raw HTML and images make no element", made == [], made)
            tags = report.evaluate("e => [...new Set([...e.querySelectorAll('*')].map(x => x.tagName))].sort()")
            check("the report holds the converter's own elements alone",
                  tags == ["A", "DIV", "H1", "P", "TABLE", "TBODY", "TD", "TH", "THEAD", "TR"], tags)
            check("nothing in the report ran", tab.evaluate("window.pwned") is None, tab.evaluate("window.pwned"))
            text = report.inner_text()
            check("raw HTML shows as text", all(x in text for x in ("<script>window.pwned = 1</script>", "<b>bold</b>",
                                                                    '<img src=x onerror="window.pwned = 2">',
                                                                    "<iframe src=x></iframe>")), text)
            hrefs = report.evaluate("e => [...e.querySelectorAll('a')].map(x => x.getAttribute('href'))")
            check("the anchors are the https links alone",
                  hrefs == ["https://example.com/t", "https://example.com/p.png", "https://example.com/e.png"], hrefs)
            # the backslash stays as written, so the markup after it is read: (text shown, elements made) of each
            escaped = [(p.inner_text(), p.evaluate(
                "e => [...e.querySelectorAll('*')].map(x => x.getAttribute('href') || x.tagName)"))
                for p in report.locator("p").all()[-3:]]
            check("a backslash before a javascript link leaves no anchor", escaped[0] == ("\\escaped link", []),
                  escaped[0])
            check("a backslash before a picture leaves no image, its https link alone",
                  escaped[1] == ("\\!escaped picture", ["https://example.com/e.png"]), escaped[1])
            check("a backslash before a tag makes no element", escaped[2] == ("\\<b>escaped tag</b>", []), escaped[2])
            check("a link title is text", report.locator("a").first.get_attribute("title") == "<b>title</b>")
            line = report.locator("p", has_text="relative").inner_text().split()
            check("any other link shows as its text",
                  line == ["relative", "plain", "script", "javascript:alert(2)", "data", "by", "reference", "other",
                           "host"], line)


def test_a_bare_https_url_is_a_link() -> None:
    with site() as s:
        write_report(s, "See https://example.com/a. Then http://example.org/b, www.example.com, README.md and "
                        "someone@example.com stay.\n")
        with browser_page(built(s)) as tab:
            hrefs = tab.locator("#report a").evaluate_all("a => a.map(x => [x.getAttribute('href'), x.textContent])")
            check("the https URL alone is a link, without the full stop",
                  hrefs == [["https://example.com/a", "https://example.com/a"]], hrefs)
            text = tab.locator("#report").inner_text().strip()
            check("the rest stays text", text == "See https://example.com/a. Then http://example.org/b, "
                  "www.example.com, README.md and someone@example.com stay.", text)


# the report's elements that reach past the window with no scrolling box, itself inside the window, around them
CUT_OFF = """(report, width) => [report, ...report.querySelectorAll('*')].filter(e => {
  // the text's own box: a run too long to wrap spills past an element that itself fits
  const text = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).flatMap(n => {
    const range = document.createRange(); range.selectNodeContents(n); return [...range.getClientRects()]});
  const right = Math.max(e.getBoundingClientRect().right, ...text.map(r => r.right));
  if (right <= width + 1) return false;
  for (let p = e; p && p !== report.parentElement; p = p.parentElement)
    if (['auto', 'scroll'].includes(getComputedStyle(p).overflowX) && p.getBoundingClientRect().right <= width + 1
        && p.scrollWidth > p.clientWidth) return false;
  return true;
}).map(e => e.tagName + ' ' + Math.round(e.getBoundingClientRect().right))"""


def test_a_wide_report_can_be_read_on_a_phone() -> None:
    with site() as s:
        path = "C:\\\\github.com\\\\" + "very_long_folder_name\\\\" * 8 + "synthesis.md"  # no break points
        cells = " | ".join(f"column-number-{i}" for i in range(10))
        write_report(s, f"# Report\n\nRead {path} now.\n\n`{path}`\n\n```\n{path}\n```\n\n"
                        f"| {cells} |\n|{'---|' * 10}\n| {cells} |\n")
        with browser_page(built(s), viewport={"width": 375, "height": 800}, is_mobile=True, has_touch=True) as tab:
            check("the report is there with its wide table", tab.locator("#report table th").count() == 10)
            clipped = tab.locator("#report").evaluate(CUT_OFF, 375)  # a mobile window's innerWidth grows to fit
            check("nothing in the report is cut off", clipped == [], clipped[:5])


# What the page sees as window.claude. MODE picks what goes wrong; the documents live on the Python side, so they
# outlast a reload and every write is recorded there.
STUB = """(() => {
  const mode = MODE, never = new Promise(() => {});
  if (mode === 'no-claude') return;
  const docs = list => ({docs: list.map(([id, body]) => ({id, data: () => body}))});
  window.claude = {use: async name => {
    if (name !== 'db' || mode === 'use-null') return null;
    if (mode === 'use-hangs') return never;
    return {collection: c => ({
      onSnapshot: (next, error) => {
        window.__push = list => next(docs(list));
        const load = () => window.__dbLoad(c).then(list => next(docs(list)));
        if (mode === 'load-errors') error({code: 'unavailable'});
        else if (mode === 'load-late') window.__release = load;
        else if (mode !== 'load-hangs') load();
      },
      doc: id => ({set: async body => {
        const sent = window.__dbSet(c, id, body);
        (window.__sent ||= []).push(sent);
        await sent;
        if (mode === 'write-slow') await new Promise(done => window.__finish = done);
        if (mode === 'write-rejects') throw {code: 'quota_exceeded'};
      }})
    })};
  }};
})()"""


class Db:
    def __init__(self) -> None:
        self.docs: dict[str, dict] = {}
        self.writes: list[tuple[str, str, dict]] = []

    def put(self, _source: object, collection: str, doc: str, body: dict) -> None:
        self.writes.append((collection, doc, body))
        self.docs[doc] = body

    def load(self, _source: object, _collection: str) -> list:
        return [[doc, body] for doc, body in self.docs.items()]


@contextlib.contextmanager
def saving_page(path: Path, db: Db, mode: str = "ok") -> Iterator[Page]:
    """The built file with the stubbed window.claude, the page's timers on a clock the test can move."""
    def stub(tab: Page) -> None:
        tab.expose_binding("__dbSet", db.put)
        tab.expose_binding("__dbLoad", db.load)
        tab.add_init_script(STUB.replace("MODE", repr(mode)))
        tab.clock.install()

    with browser_page(path, stub, f"{mode}: ") as tab:
        yield tab


# every write asked for has reached Python, and the page has reacted to it (a MessageChannel turn: the clock
# fakes setTimeout, not this)
LANDED = """async () => {
  await Promise.allSettled(window.__sent || []);
  await new Promise(done => { const c = new MessageChannel(); c.port1.onmessage = done; c.port2.postMessage(0) });
}"""


def landed(tab: Page) -> None:
    tab.evaluate(LANDED)


def settle(tab: Page) -> None:
    """Past the debounce on the page's clock, then until the write it started has landed."""
    tab.clock.run_for(1000)
    landed(tab)


def choose(tab: Page, row_number: int, choice: str) -> None:
    tab.locator(f"#tb .seg button[data-r='{row_number}'][data-o='{choice}']").click(timeout=3000)


def pressed(tab: Page, where: str = "#tb") -> list[tuple[str, str]]:
    return [tuple(x) for x in tab.locator(f"{where} .seg button[aria-pressed=true]").evaluate_all(
        "bs => bs.map(b => [b.dataset.r, b.dataset.o])")]


def all_disabled(tab: Page) -> list[bool]:
    return tab.locator(".seg button, input.nt, textarea").evaluate_all("cs => cs.map(c => c.disabled)")


def banner(tab: Page) -> str:
    box = tab.locator("#banner")
    return box.inner_text() if box.is_visible() else ""


def test_a_mark_survives_a_reload() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db) as tab:
            choose(tab, 1, "Card")
            tab.locator("#tb input.nt[data-r='1']").press_sequentially("ask Mark")
            settle(tab)
            check("choosing then typing writes one document, for that slug",
                  [(c, d) for c, d, _ in db.writes] == [("answers", "alpha-agent")], db.writes)
            body = db.docs.get("alpha-agent", {})
            check("it holds the choice, the note, when", sorted(body) == ["choice", "note", "updated"]
                  and body.get("choice") == "Card" and body.get("note") == "ask Mark", body)
            tab.reload()
            tab.locator("#tb button:not([disabled])").first.wait_for(timeout=3000)
            check("the reload shows the choice, in the table and the details",
                  pressed(tab) == [("1", "Card")] and pressed(tab, "#dets") == [("1", "Card")], pressed(tab))
            notes = [tab.locator("#tn1").input_value(), tab.locator("#dn1").input_value()]
            check("the reload shows the note in both places", notes == ["ask Mark", "ask Mark"], notes)
            count = tab.locator("#cnt").inner_text()
            check("the count reads 1 of 3 answered", count == "1 of 3 answered", count)
            check("with the marks loaded no banner is left", banner(tab) == "", banner(tab))


def test_loading_writes_nothing() -> None:
    with site() as s:
        db = Db()
        db.docs = {"beta-tool": {"choice": "Discuss", "note": "old", "updated": "x"}}
        with saving_page(built(s), db) as tab:
            tab.locator("#tb button:not([disabled])").first.wait_for(timeout=3000)
            settle(tab)
            check("the saved mark is shown on its row", pressed(tab) == [("2", "Discuss")], pressed(tab))
            check("nothing is written by loading", db.writes == [], db.writes)


def test_the_controls_wait_for_the_saved_marks() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db, "load-hangs") as tab:
            disabled = all_disabled(tab)
            check("every control is disabled while the documents load", bool(disabled) and all(disabled), disabled)
            check("the page says it is loading", "Loading" in banner(tab), banner(tab))


def test_a_later_snapshot_leaves_an_unsaved_mark_alone() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db) as tab:
            choose(tab, 1, "Card")
            tab.evaluate("window.__push([['alpha-agent', {choice: 'Discuss', note: 'theirs'}], "
                         "['beta-tool', {choice: 'Hand off', note: 'elsewhere'}]])")
            check("the row marked here keeps its mark, another takes what arrived",
                  pressed(tab) == [("1", "Card"), ("2", "Hand off")], pressed(tab))
            check("the note of the other row arrives", tab.locator("#tn2").input_value() == "elsewhere")
            check("the unsaved row's note is not replaced", tab.locator("#tn1").input_value() == "",
                  tab.locator("#tn1").input_value())


def test_one_write_per_row_is_under_way_at_a_time() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db, "write-slow") as tab:
            choose(tab, 1, "Card")
            settle(tab)
            choose(tab, 1, "Discuss")
            settle(tab)
            check("the second waits for the first", len(db.writes) == 1, db.writes)
            tab.evaluate("window.__finish()")
            landed(tab)
            check("then the latest mark is written",
                  [b["choice"] for _, _, b in db.writes] == ["Card", "Discuss"], db.writes)


def test_an_overnight_page_saves_under_the_row_number() -> None:
    """The layout filled by hand, as the overnight page is: its rows have no slug."""
    with site() as s:
        rows = [{"n": "Q1", "url": "", "t": "Why?", "st": "Your call", "w": 0, "pick": "A", "why": "x",
                 "opts": ["A", "B"], "body": ["b"]}]
        page = (s.templates / "review-page.html").read_text(encoding="utf-8")
        page = page.replace("%DATA%", json.dumps({"figs": [], "rows": rows})).replace("%REPORT%", "")
        filled = s.run / "overnight.html"
        filled.write_text(BLANK.sub("", page), encoding="utf-8")
        db = Db()
        with saving_page(filled, db) as tab:
            tab.locator("#tb .seg button[data-o='B']").click(timeout=3000)
            settle(tab)
            check("the mark is saved under n", list(db.docs) == ["Q1"] and db.docs["Q1"]["choice"] == "B", db.docs)


def test_a_page_that_cannot_save_says_so() -> None:
    for mode in ("no-claude", "use-null"):
        with site() as s:
            db = Db()
            with saving_page(built(s), db, mode) as tab:
                choose(tab, 1, "Card")
                settle(tab)
                check(f"{mode}: the banner says marks will not save", "will not save" in banner(tab), banner(tab))
                check(f"{mode}: the controls work", not any(all_disabled(tab)) and pressed(tab) == [("1", "Card")])
                check(f"{mode}: nothing is written", db.writes == [], db.writes)


def test_documents_that_do_not_load_stop_every_write() -> None:
    for mode in ("use-hangs", "load-hangs", "load-errors", "load-late"):
        with site() as s:
            db = Db()
            with saving_page(built(s), db, mode) as tab:
                if mode != "load-errors":
                    tab.clock.run_for(9000)
                    check(f"{mode}: still loading before 10 s", all(all_disabled(tab)), banner(tab))
                    tab.clock.run_for(2000)
                if mode == "load-late":
                    tab.evaluate("window.__release()")
                choose(tab, 1, "Card")
                tab.locator("#tn2").fill("a note", timeout=3000)
                tab.clock.run_for(5000)
                check(f"{mode}: the banner says marks will not save", "will not save" in banner(tab), banner(tab))
                check(f"{mode}: the controls work", not any(all_disabled(tab)))
                check(f"{mode}: no write ever", db.writes == [], db.writes)


def test_a_rejected_write_is_reported() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db, "write-rejects") as tab:
            choose(tab, 1, "Card")
            settle(tab)
            check("the banner says it was not saved", "was not saved" in banner(tab), banner(tab))
            check("the controls still work", not any(all_disabled(tab)))


def test_the_warning_goes_once_the_retry_saves() -> None:
    class FailsOnce(Db):
        def put(self, source: object, collection: str, doc: str, body: dict) -> None:
            if not self.writes:
                self.writes.append((collection, doc, body))
                raise OSError("first write refused")
            super().put(source, collection, doc, body)

    with site() as s:
        db = FailsOnce()
        with saving_page(built(s), db) as tab:
            choose(tab, 1, "Card")
            settle(tab)
            check("the first write is reported", "was not saved" in banner(tab), banner(tab))
            choose(tab, 1, "Discuss")
            check("it stays until the retry has saved", "was not saved" in banner(tab), banner(tab))
            settle(tab)
            check("the retry is stored",db.docs.get("alpha-agent", {}).get("choice") == "Discuss", db.docs)
            check("and the warning is gone", banner(tab) == "", banner(tab))


# added after STUB: a write that throws at once, where STUB's writes reject
THROWS = """(() => {
  const use = window.claude.use;
  window.asked = 0;
  window.claude.use = async name => {
    const db = await use(name);
    return {collection: c => ({onSnapshot: db.collection(c).onSnapshot,
                               doc: () => ({set: () => { window.asked++; throw {code: 'invalid_argument'}; }})})};
  };
})()"""


def test_a_write_that_throws_is_reported() -> None:
    with site() as s:
        with saving_page(built(s), Db()) as tab:
            tab.add_init_script(THROWS)
            tab.reload()
            choose(tab, 1, "Card")
            settle(tab)
            check("the banner says it was not saved", "was not saved" in banner(tab), banner(tab))
            choose(tab, 1, "Discuss")
            settle(tab)
            check("the next change is tried again", tab.evaluate("window.asked") == 2, tab.evaluate("window.asked"))


def test_a_note_typed_alone_is_saved() -> None:
    with site() as s:
        db = Db()
        with saving_page(built(s), db) as tab:
            tab.locator("#tn1").fill("only a note", timeout=3000)
            settle(tab)
            check("it is written with no choice made", db.docs.get("alpha-agent", {}).get("note") == "only a note", db.docs)


TESTS = (test_a_row_with_no_status_or_pick_shows_nothing_in_their_place, test_a_waiting_row_with_no_status_shows_a_waiting_badge,
         test_the_waiting_colour_follows_the_w_flag,
test_the_warning_goes_once_the_retry_saves, test_a_write_that_throws_is_reported,
         test_a_mark_survives_a_reload,test_loading_writes_nothing, test_the_controls_wait_for_the_saved_marks,
         test_a_later_snapshot_leaves_an_unsaved_mark_alone,test_one_write_per_row_is_under_way_at_a_time,
         test_an_overnight_page_saves_under_the_row_number, test_a_page_that_cannot_save_says_so,
         test_documents_that_do_not_load_stop_every_write, test_a_rejected_write_is_reported,
         test_the_table_shows_each_row_under_its_folder, test_each_detail_leads_to_the_next,
         test_the_title_in_the_details_opens_the_source,
         test_sections_are_headed_lists_after_the_table,
         test_the_run_report_is_at_the_bottom_of_the_page, test_a_layout_without_the_report_shows_no_report_link,
         test_markup_in_the_report_is_shown_as_text, test_a_bare_https_url_is_a_link,
         test_a_wide_report_can_be_read_on_a_phone, test_a_note_typed_alone_is_saved)

if __name__ == "__main__":
    sys.exit(run_tests(TESTS))
