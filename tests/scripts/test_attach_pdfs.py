#!/usr/bin/env python3
"""A PDF the user saved by hand attaches to the ticket that was waiting for it (task #81 P7). Never shipped.

    python tests/scripts/test_attach_pdfs.py    # exit 0 = every check passed

A page no fetcher can get is left in its intake bucket as "save as PDF"; Mark saves it from Chrome. On
2026-10-05 he saved 28 PDFs into intake/llm-wiki/ and a one-off script matched each to its ticket by title
words, converted it and set the ticket's raw_path (two needed hand fixes: an X thread whose ticket title
shared one word with the PDF's name, and an article with no PDF). The Drive route had the same gap: a
PDF saved to Drive was queued as a new ticket under its Drive link, so the article's URL was lost and the
item was queued twice. Both routes now go through one matcher: each PDF to its best waiting ticket (title
and URL words, a word only that ticket has counts), converted, attached as raw_path, the source URL kept;
an unmatched or ambiguous PDF is listed, never guessed.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pypdf.errors

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _samples import tiny_pdf  # noqa: E402
from _samples import lines_pdf

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def ticket(source: str, title: str, raw: str | None = None) -> str:
    return (f"---\nsource: {source}\ntitle: {title}\nadded_by: drive-fetch\npriority: 3\n"
            + (f"raw_path: {raw}\n" if raw else "") + "---\n\nsave as PDF: paywall\n")


def front(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    head = text.split("---")[1] if text.startswith("---") else ""
    return {k.strip(): v.strip() for k, _, v in (l.partition(":") for l in head.splitlines()) if v}


def setup(tmp: Path) -> tuple[Path, Path]:
    vault = tmp / "vault"
    nb = vault / "nb"
    (nb / "wiki").mkdir(parents=True)
    (nb / "raw").mkdir()
    intake = nb / "_inbox" / "intake"
    for b in ("llm-wiki", "agent-builder", "main"):
        (intake / b).mkdir(parents=True)
    (nb / "_inbox" / "pending").mkdir(parents=True)
    (intake / "llm-wiki" / "harness.md").write_text(
        ticket("https://medium.com/@someone/the-harness-is-the-product-4f2a9c", "The Harness Is the Product"),
        encoding="utf-8")
    (intake / "agent-builder" / "beam.md").write_text(
        ticket("https://x.com/beamnxw/status/1975550000000000000", "Post by beamnxw on X"), encoding="utf-8")
    (intake / "main" / "plugins.md").write_text(
        ticket("https://medium.com/@dev/9-claude-code-plugins-you-should-know-77aa", "9 Claude Code Plugins"),
        encoding="utf-8")
    (intake / "main" / "plugins-too.md").write_text(
        ticket("https://medium.com/@dev/9-claude-code-plugins-you-should-know-part-two-88bb", "9 Claude Code Plugins"),
        encoding="utf-8")
    (nb / "_inbox" / "pending" / "done-already.md").write_text(
        ticket("https://medium.com/@x/restarting-your-agent-is-not-repairing-it-1", "Restarting Your Agent Is Not Repairing It",
               raw="raw/old.md"), encoding="utf-8")
    (tmp / "linked-notebooks.json").write_text(json.dumps({"notebooks": {"nb": {"root": "vault/nb"}}}), encoding="utf-8")
    proj = tmp / "project"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps(
        {"notebook": "nb", "registry": (tmp / "linked-notebooks.json").as_posix()}), encoding="utf-8")
    return vault, nb


def run_triage(vault: Path, *args: str):
    p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-triage.py"), "--topic", "nb", "attach-pdfs", *args],
                       cwd=vault.parent / "project", capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return p.returncode, p.stdout + p.stderr


# ── route 1: PDFs saved into an intake folder ────────────────────────────────
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    vault, nb = setup(tmp)
    saved = nb / "_inbox" / "intake" / "llm-wiki"
    (saved / "The Harness Is the Product _ by Someone _ Medium.pdf").write_bytes(tiny_pdf("The harness is the product."))
    (saved / "(1) beamnxw on X_ thread about agents.pdf").write_bytes(tiny_pdf("A thread about agents."))
    (saved / "Restarting Your Agent Is Not Repairing It.pdf").write_bytes(tiny_pdf("Restarting is not repairing."))
    (saved / "9 Claude Code Plugins _ Medium.pdf").write_bytes(tiny_pdf("Nine plugins."))
    (saved / "Something else entirely.pdf").write_bytes(tiny_pdf("Unrelated."))

    code, out = run_triage(vault, "--dry-run")
    check("--dry-run: lists the matches, changes nothing",
          code == 0 and "harness.md" in out and "raw_path" not in (saved / "harness.md").read_text(encoding="utf-8")
          and len(list(saved.glob("*.pdf"))) == 5 and not list((nb / "raw").glob("*.md")), (code, out[-500:]))

    code, out = run_triage(vault)
    h = front(saved / "harness.md")
    check("a Medium PDF attaches to its ticket: raw_path set, the article URL kept",
          code == 0 and h.get("raw_path", "").startswith("raw/") and (nb / h.get("raw_path", "x")).is_file()
          and h.get("source") == "https://medium.com/@someone/the-harness-is-the-product-4f2a9c", (code, h, out[-400:]))
    check("... the raw holds the PDF's text", "harness is the product" in
          (nb / h.get("raw_path", "x")).read_text(encoding="utf-8").lower() if h.get("raw_path") else False)
    b = front(nb / "_inbox" / "intake" / "agent-builder" / "beam.md")
    check("an X thread matches on its handle, a word no other ticket has, across buckets",
          b.get("raw_path", "").startswith("raw/"), (b, out[-400:]))
    check("a ticket that already has its raw is never a candidate",
          front(nb / "_inbox" / "pending" / "done-already.md").get("raw_path") == "raw/old.md"
          and "Restarting Your Agent" in out and "unmatched" in out.lower(), out[-500:])
    check("two equally good tickets: the PDF is listed as ambiguous, neither ticket touched",
          "raw_path" not in (nb / "_inbox" / "intake" / "main" / "plugins.md").read_text(encoding="utf-8")
          and "raw_path" not in (nb / "_inbox" / "intake" / "main" / "plugins-too.md").read_text(encoding="utf-8")
          and "ambiguous" in out.lower(), out[-500:])
    check("an unrelated PDF is listed as unmatched and left where it is",
          "Something else entirely" in out and (saved / "Something else entirely.pdf").is_file(), out[-400:])
    check("an attached PDF leaves the bucket (its copy is kept beside the raw)",
          not (saved / "The Harness Is the Product _ by Someone _ Medium.pdf").exists()
          and any(p.suffix == ".pdf" for p in (nb / "raw").iterdir()), sorted(p.name for p in saved.iterdir()))
    code2, out2 = run_triage(vault)
    check("a second run attaches nothing twice", code2 == 0 and "attached: 0" in out2.lower(), out2[-300:])

# ── the matcher alone: one shared common word is never enough (wiki-cycle suite, 2026-10-06: a Drive run attached
# "Agent memory survey.pdf" to "Handoff files between agent sessions", a ticket queued seconds earlier) ──
sys.path.insert(0, str(SCRIPTS))
import _pdf_match as pm  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    nb = Path(td) / "nb"
    (nb / "_inbox" / "intake" / "main").mkdir(parents=True)
    (nb / "_inbox" / "pending").mkdir(parents=True)
    (nb / "_inbox" / "intake" / "main" / "handoff.md").write_text(
        ticket("https://example.org/skilltest/handoff-files-between-agent-sessions", "Handoff files between agent sessions"),
        encoding="utf-8")
    (nb / "_inbox" / "pending" / "fresh.md").write_text(
        ticket("https://example.org/agent-memory-survey", "Agent memory survey"), encoding="utf-8")
    found, missed, _ = pm.match([Path("Agent memory survey.pdf")], pm.waiting_tickets(nb))
    check("one shared word that is not a whole URL segment matches nothing", not found and missed, found)
    check("an untriaged ticket in pending/ is never a candidate (a save-as-PDF ticket waits in an intake bucket)",
          all("pending" not in str(t["path"]) for t in pm.waiting_tickets(nb)), [str(t["path"]) for t in pm.waiting_tickets(nb)])

# ── an X handle with an underscore (task #113; cycle 2026-10-12-02: x.com/dr_cintas/... never matched, the ticket's
# title being the bare URL, so the PDF was renamed by hand). Only a social post's handle is split, and only on _:
# splitting article slugs too would bring back the 'agent' false match above. ──
with tempfile.TemporaryDirectory() as td:
    nb = Path(td) / "nb"
    (nb / "_inbox" / "intake" / "main").mkdir(parents=True)
    x_url = "https://x.com/dr_cintas/status/2106482844025376965"
    (nb / "_inbox" / "intake" / "main" / "cintas.md").write_text(ticket(x_url, x_url), encoding="utf-8")
    (nb / "_inbox" / "intake" / "main" / "notes.md").write_text(
        ticket("https://example.org/notes_on_agent_design", "Notes"), encoding="utf-8")
    found, missed, _ = pm.match([Path("(1) Alvaro Cintas on X_ DESIGN.md via AGENTS.md.pdf")], pm.waiting_tickets(nb))
    check("an X handle with _ matches on its part (cintas), the ticket titled by its bare URL",
          [t["source"] for _, t in found] == [x_url], (found, missed))
    found, missed, _ = pm.match([Path("Agent memory survey.pdf")], pm.waiting_tickets(nb))
    check("an article slug with _ is not split: one shared word still matches nothing", not found and missed, found)

# ── route 2: a PDF saved to Drive attaches to the waiting ticket, not a second ticket ──
with tempfile.TemporaryDirectory() as td:
    tmp = Path(td)
    vault, nb = setup(tmp)
    scan = tmp / "drive" / "__FOR CLAUDE" / "nb"
    scan.mkdir(parents=True)
    (scan / "The Harness Is the Product _ by Someone _ Medium.pdf").write_bytes(tiny_pdf("The harness is the product."))
    (scan / "Agent memory survey.pdf").write_bytes(tiny_pdf("A survey of agent memory."))
    (scan / "handoff.txt").write_text("https://example.org/skilltest/handoff-files-between-agent-sessions", encoding="utf-8")
    p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-drive-folder.py"), "--subfolder", "nb",
                        "--queue-into", "nb", "--queue-vault", str(vault), "--archive-subfolder", "c1",
                        "--out", str(tmp / "run" / "drive-fetch.md")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300,
                       env={**os.environ, "WIKI_DRIVE_FROM_DIR": str(tmp / "drive"), "PYTHONIOENCODING": "utf-8"})
    check("Drive: the scan exits 0", p.returncode == 0, (p.stderr or p.stdout)[-400:])
    h = front(nb / "_inbox" / "intake" / "llm-wiki" / "harness.md")
    new = [t for t in (nb / "_inbox" / "pending").glob("*.md") if t.name != "done-already.md" and not t.name.startswith("_")]
    check("Drive: the waiting ticket gets the raw, its article URL kept",
          h.get("raw_path", "").startswith("raw/") and h.get("source", "").startswith("https://medium.com/"), h)
    check("Drive: no second ticket is queued for the attached PDF",
          not [t for t in new if "harness" in t.name], [t.name for t in new])
    check("Drive: an unrelated PDF is queued as its own ticket, not attached to the link the same run queued",
          any("agent-memory-survey" in t.name for t in new)
          and "raw_path" not in next((t.read_text(encoding="utf-8") for t in new if "handoff" in t.name), "raw_path"),
          [t.name for t in new])
    check("Drive: the file is archived as handled", (scan / "_completed" / "c1").is_dir()
          and any((scan / "_completed" / "c1").iterdir()), sorted(x.name for x in scan.iterdir()))

# ── task #268: a PDF whose name gives no words (Chrome's "Medium.pdf") is read: its page-1 title is matched. Page 1 of
# a saved Medium article starts with a page header (about 22 lines) and the article's tags, then the title; both real
# samples (two saved Medium articles in agentic-design) also print the tags again on a later page. ──
FURNITURE = ["CodeToDeploy", "Search", "Open in app", "Play Games", "Write", "Notifications", "Member-only story",
             "Sign up", "Sign in", "Home", "Following", "Library"]
TECH_LEAD_TAGS = ["Claude Code", "AI", "Software Engineering", "Programming", "Developer Tools"]
TECH_LEAD_TITLE = "How To Run Claude Like a Tech Lead, Not a Senior Engineer"
TECH_LEAD_URL = "https://medium.com/@jerrypm/how-to-run-claude-like-a-tech-lead-not-a-senior-engineer-5d1f"
MCP_TAGS = ["Mcp Server", "AI Agent", "AI"]
MCP_TITLE = "MCP Is Dead. Dropping MCP"
MCP_URL = "https://medium.com/the-leading-indicator/mcp-is-dead-dropping-mcp-8c3a"


def medium_pdf(top_tags: list[str], title_lines: list[str], end_tags: list[str]) -> bytes:
    """Three pages shaped like a saved Medium article: page header, tags, title, byline; a body page; the tags again."""
    first = [*FURNITURE, *top_tags, *title_lines, "Jerry PM Follow 12 min read", "A standfirst that opens the article."]
    return lines_pdf([first, ["Body text of the article, one paragraph."], list(end_tags)])


def tech_lead_pdf() -> bytes:
    return medium_pdf(TECH_LEAD_TAGS, [TECH_LEAD_TITLE], TECH_LEAD_TAGS)


def split_title_pdf() -> bytes:
    """The split-title sample: the title in two lines with a tag between them, the tags again on a later page."""
    return medium_pdf(MCP_TAGS, ["MCP Is Dead", "Agentic Ai", "Dropping MCP"], [*MCP_TAGS, "Agentic Ai"])


def test_medium_pdf_attaches_by_its_page_one_title():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "techlead.md").write_text(ticket(TECH_LEAD_URL, TECH_LEAD_TITLE), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage(vault)
        t = front(saved / "techlead.md")
        label = "test_medium_pdf_attaches_by_its_page_one_title: "
        check(label + "the output says Medium.pdf is attached to the ticket and the summary counts one",
              code == 0 and "attached: Medium.pdf -> intake/llm-wiki/techlead.md" in out
              and "attached: 1, ambiguous: 0, unmatched: 0" in out, (code, out[-500:]))
        check(label + "the ticket's raw_path names a raw that exists, its source URL kept",
              t.get("raw_path", "").startswith("raw/") and (nb / t.get("raw_path", "x")).is_file()
              and t.get("source") == TECH_LEAD_URL, (t, out[-300:]))
        check(label + "the raw holds the title text",
              "run claude like a tech lead" in (nb / t["raw_path"]).read_text(encoding="utf-8").lower()
              if t.get("raw_path") else False)
        check(label + "the PDF leaves the bucket", not (saved / "Medium.pdf").exists(), sorted(p.name for p in saved.iterdir()))


def test_split_title_medium_pdf_attaches_by_its_page_one_title():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "mcp.md").write_text(ticket(MCP_URL, MCP_TITLE), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(split_title_pdf())
        code, out = run_triage(vault)
        t = front(saved / "mcp.md")
        label = "test_split_title_medium_pdf_attaches_by_its_page_one_title: "
        check(label + "the output says Medium.pdf is attached to the ticket and the summary counts one",
              code == 0 and "attached: Medium.pdf -> intake/llm-wiki/mcp.md" in out
              and "attached: 1, ambiguous: 0, unmatched: 0" in out, (code, out[-500:]))
        check(label + "the ticket's raw_path names a raw that exists, its source URL kept",
              t.get("raw_path", "").startswith("raw/") and (nb / t.get("raw_path", "x")).is_file()
              and t.get("source") == MCP_URL, (t, out[-300:]))
        check(label + "the raw holds the title text, split over its lines",
              "mcp is dead" in (nb / t["raw_path"]).read_text(encoding="utf-8").lower()
              and "dropping mcp" in (nb / t["raw_path"]).read_text(encoding="utf-8").lower() if t.get("raw_path") else False)
        check(label + "the PDF leaves the bucket", not (saved / "Medium.pdf").exists(), sorted(p.name for p in saved.iterdir()))


def test_dry_run_reports_the_text_match_without_writing():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "techlead.md").write_text(ticket(TECH_LEAD_URL, TECH_LEAD_TITLE), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        before = {p.name: p.read_bytes() for p in nb.rglob("*") if p.is_file()}
        code, out = run_triage(vault, "--dry-run")
        label = "test_dry_run_reports_the_text_match_without_writing: "
        check(label + "every file of the notebook is byte for byte as it was",
              {p.name: p.read_bytes() for p in nb.rglob("*") if p.is_file()} == before, out[-300:])
        check(label + "the output says it would attach Medium.pdf to the ticket",
              code == 0 and "would attach: Medium.pdf -> intake/llm-wiki/techlead.md" in out, (code, out[-500:]))
        check(label + "no raw is written, no raw_path is set, the PDF stays",
              not list((nb / "raw").glob("*")) and "raw_path" not in (saved / "techlead.md").read_text(encoding="utf-8")
              and (saved / "Medium.pdf").is_file(), sorted(p.name for p in saved.iterdir()))


test_medium_pdf_attaches_by_its_page_one_title()
test_split_title_medium_pdf_attaches_by_its_page_one_title()
test_dry_run_reports_the_text_match_without_writing()

# The tags on page 1 are not the title. A ticket that shares only an article's tags with the PDF must not take it.
WRONG_TAGS_TICKET = ("https://example.org/blog/claude-code-software-engineering-tips", "Claude Code Software Engineering Tips")
WRONG_MCP_TICKET = ("https://example.org/notes/mcp-server-agent-notes", "Mcp Server Agent Notes")


def test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "techlead.md").write_text(ticket(TECH_LEAD_URL, TECH_LEAD_TITLE), encoding="utf-8")
        (saved / "wrong.md").write_text(ticket(*WRONG_TAGS_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage(vault)
        label = "test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf: "
        check(label + "the PDF goes to the ticket its title names",
              code == 0 and "attached: Medium.pdf -> intake/llm-wiki/techlead.md" in out
              and front(saved / "techlead.md").get("raw_path", "").startswith("raw/"), (code, out[-500:]))
        check(label + "the ticket that shares only the tags gets no raw_path",
              "raw_path" not in (saved / "wrong.md").read_text(encoding="utf-8"), out[-300:])


def test_tag_only_overlap_leaves_the_pdf_unmatched():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "wrong.md").write_text(ticket(*WRONG_TAGS_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage(vault)
        label = "test_tag_only_overlap_leaves_the_pdf_unmatched: "
        check(label + "the PDF is listed unmatched and the summary counts it",
              code == 0 and "unmatched: Medium.pdf" in out and "attached: 0, ambiguous: 0, unmatched: 1" in out, (code, out[-500:]))
        check(label + "the PDF stays, no raw is written, the ticket has no raw_path",
              (saved / "Medium.pdf").is_file() and not list((nb / "raw").glob("*"))
              and "raw_path" not in (saved / "wrong.md").read_text(encoding="utf-8"), sorted(p.name for p in saved.iterdir()))


def test_tag_only_overlap_leaves_the_split_title_pdf_unmatched():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "wrong.md").write_text(ticket(*WRONG_MCP_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(split_title_pdf())
        code, out = run_triage(vault)
        label = "test_tag_only_overlap_leaves_the_split_title_pdf_unmatched: "
        check(label + "the PDF is listed unmatched and the summary counts it",
              code == 0 and "unmatched: Medium.pdf" in out and "attached: 0, ambiguous: 0, unmatched: 1" in out, (code, out[-500:]))
        check(label + "the PDF stays, no raw is written, the ticket has no raw_path",
              (saved / "Medium.pdf").is_file() and not list((nb / "raw").glob("*"))
              and "raw_path" not in (saved / "wrong.md").read_text(encoding="utf-8"), sorted(p.name for p in saved.iterdir()))


test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf()
test_tag_only_overlap_leaves_the_pdf_unmatched()
test_tag_only_overlap_leaves_the_split_title_pdf_unmatched()

# The fallback keeps the rule. It offers only tickets the name pass left, never reopens a name-ambiguous PDF, and
# a tie in the text is ambiguous too.
ALPHA_TICKET = ("https://example.org/a-1", "Alpha Bravo Charlie Delta")
ECHO_TICKET = ("https://example.org/b-1", "Alpha Bravo Charlie Echo")


def test_a_ticket_taken_by_name_leaves_a_text_match_unmatched():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "techlead.md").write_text(ticket(TECH_LEAD_URL, TECH_LEAD_TITLE), encoding="utf-8")
        named = saved / f"{TECH_LEAD_TITLE}.pdf"
        named.write_bytes(tiny_pdf("The title, as Chrome names it."))
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage(vault)
        label = "test_a_ticket_taken_by_name_leaves_a_text_match_unmatched: "
        check(label + "the PDF named by the title is attached, Medium.pdf is listed unmatched",
              code == 0 and f"attached: {named.name} -> intake/llm-wiki/techlead.md" in out
              and "unmatched: Medium.pdf" in out and "attached: 1, ambiguous: 0, unmatched: 1" in out, (code, out[-500:]))
        check(label + "Medium.pdf stays in the bucket and only the one raw exists",
              (saved / "Medium.pdf").is_file() and len(list((nb / "raw").glob("*.md"))) == 1, sorted(p.name for p in saved.iterdir()))


def test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "alpha.md").write_text(ticket(*ALPHA_TICKET), encoding="utf-8")
        (saved / "echo.md").write_text(ticket(*ECHO_TICKET), encoding="utf-8")
        (saved / "Alpha Bravo Charlie.pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie Delta Delta"]]))
        code, out = run_triage(vault)
        label = "test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket: "
        check(label + "the PDF is listed ambiguous and the summary counts it",
              code == 0 and "ambiguous: Alpha Bravo Charlie.pdf" in out and "attached: 0, ambiguous: 1, unmatched: 0" in out,
              (code, out[-500:]))
        check(label + "neither ticket is touched, no raw is written, the PDF stays",
              all("raw_path" not in (saved / n).read_text(encoding="utf-8") for n in ("alpha.md", "echo.md"))
              and not list((nb / "raw").glob("*")) and (saved / "Alpha Bravo Charlie.pdf").is_file(),
              sorted(p.name for p in saved.iterdir()))


def test_a_text_tie_between_two_tickets_is_listed_ambiguous():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "alpha.md").write_text(ticket(*ALPHA_TICKET), encoding="utf-8")
        (saved / "echo.md").write_text(ticket(*ECHO_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie"]]))
        code, out = run_triage(vault)
        label = "test_a_text_tie_between_two_tickets_is_listed_ambiguous: "
        check(label + "the PDF is listed ambiguous between both tickets and the summary counts it",
              code == 0 and "ambiguous: Medium.pdf" in out and "intake/llm-wiki/alpha.md" in out
              and "intake/llm-wiki/echo.md" in out and "attached: 0, ambiguous: 1, unmatched: 0" in out, (code, out[-500:]))
        check(label + "neither ticket is touched, no raw is written, the PDF stays",
              all("raw_path" not in (saved / n).read_text(encoding="utf-8") for n in ("alpha.md", "echo.md"))
              and not list((nb / "raw").glob("*")) and (saved / "Medium.pdf").is_file(), sorted(p.name for p in saved.iterdir()))


test_a_ticket_taken_by_name_leaves_a_text_match_unmatched()
test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket()
test_a_text_tie_between_two_tickets_is_listed_ambiguous()

# A PDF that still misses says why: whether its text was read, how many waiting tickets it was compared with,
# and the closest one (the cause of an earlier "4 unmatched" was never visible).


def output_line(out: str, prefix: str) -> str:
    return next((ln for ln in out.splitlines() if ln.startswith(prefix)), "")


def clear_tickets(nb: Path) -> None:
    for t in (nb / "_inbox" / "intake").glob("*/*.md"):
        t.unlink()


def test_unmatched_line_reports_the_tickets_compared_with_the_closest():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "Medium.pdf").write_bytes(lines_pdf([["Notes on the harness"]]))
        code, out = run_triage(vault)
        line = output_line(out, "unmatched: Medium.pdf")
        label = "test_unmatched_line_reports_the_tickets_compared_with_the_closest: "
        check(label + "the line keeps its opening and says the text was read and 4 tickets were compared",
              line.startswith("unmatched: Medium.pdf: no waiting ticket shares its title")
              and "PDF text read" in line and "compared with 4 waiting tickets" in line, (code, out[-500:]))
        check(label + "the line names the closest ticket and the one word it shares",
              "closest: intake/llm-wiki/harness.md shares 1 word)" in line, line)
        check(label + "the summary line keeps its form", "attached: 0, ambiguous: 0, unmatched: 1" in out, out[-300:])


def test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "wrong.md").write_text(ticket(*WRONG_TAGS_TICKET), encoding="utf-8")
        (saved / "senior.md").write_text(ticket("https://example.org/notes/senior-engineer-notes", "Senior Engineer Notes"),
                                         encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage(vault)
        line = output_line(out, "unmatched: Medium.pdf")
        label = "test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words: "
        check(label + "6 tickets were compared and the closest shares the two title words, not the tag words",
              "compared with 6 waiting tickets" in line and "closest: intake/llm-wiki/senior.md shares 2 words" in line,
              (code, line))


def test_an_unreadable_pdf_is_listed_with_that_reason():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        clear_tickets(nb)
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "one.md").write_text(ticket(*ALPHA_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(b"this is not a pdf at all")
        code, out = run_triage(vault)
        line = output_line(out, "unmatched: Medium.pdf")
        label = "test_an_unreadable_pdf_is_listed_with_that_reason: "
        check(label + "the run exits 0 and the line says the text could not be read, with one ticket compared",
              code == 0 and "PDF text could not be read" in line and "compared with 1 waiting ticket;" in line
              and "no closest ticket" in line, (code, out[-500:]))
        check(label + "the file stays, no raw is written, the ticket has no raw_path",
              (saved / "Medium.pdf").is_file() and not list((nb / "raw").glob("*"))
              and "raw_path" not in (saved / "one.md").read_text(encoding="utf-8"), sorted(p.name for p in saved.iterdir()))


def test_no_waiting_tickets_reads_no_closest_ticket():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        clear_tickets(nb)
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "Medium.pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie"]]))
        code, out = run_triage(vault)
        line = output_line(out, "unmatched: Medium.pdf")
        label = "test_no_waiting_tickets_reads_no_closest_ticket: "
        check(label + "the line says the text was read, 0 tickets were compared and there is no closest",
              code == 0 and "PDF text read" in line and "compared with 0 waiting tickets" in line
              and "no closest ticket" in line, (code, out[-500:]))


test_unmatched_line_reports_the_tickets_compared_with_the_closest()
test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words()
test_an_unreadable_pdf_is_listed_with_that_reason()
test_no_waiting_tickets_reads_no_closest_ticket()

# Behaviours the checks above leave unpinned: which of two text matches wins, one PDF per ticket, the 40-line and
# page-30 cuts, the pypdf path, and the error type in the line.


def run_triage_without_pdftotext(vault: Path):
    keep = [d for d in os.environ["PATH"].split(os.pathsep) if d and not shutil.which("pdftotext", path=d)]
    p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-triage.py"), "--topic", "nb", "attach-pdfs"],
                       cwd=vault.parent / "project", capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=300, env={**os.environ, "PYTHONIOENCODING": "utf-8", "PATH": os.pathsep.join(keep)})
    return p.returncode, p.stdout + p.stderr


def test_the_better_of_two_text_matches_takes_the_pdf():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "alpha.md").write_text(ticket(*ALPHA_TICKET), encoding="utf-8")
        (saved / "echo.md").write_text(ticket(*ECHO_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie Echo"]]))
        code, out = run_triage(vault)
        label = "test_the_better_of_two_text_matches_takes_the_pdf: "
        check(label + "the PDF goes to the ticket sharing four words, not the earlier one sharing three",
              code == 0 and "attached: Medium.pdf -> intake/llm-wiki/echo.md" in out
              and front(saved / "echo.md").get("raw_path", "").startswith("raw/")
              and "raw_path" not in (saved / "alpha.md").read_text(encoding="utf-8"), (code, out[-500:]))


def test_a_ticket_takes_one_pdf_when_two_texts_match_it():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "alpha.md").write_text(ticket(*ALPHA_TICKET), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie Delta"]]))
        (saved / "Medium (1).pdf").write_bytes(lines_pdf([["Alpha Bravo Charlie Delta again"]]))
        code, out = run_triage(vault)
        label = "test_a_ticket_takes_one_pdf_when_two_texts_match_it: "
        check(label + "one PDF is attached, the other is listed unmatched, one raw exists",
              code == 0 and "attached: 1, ambiguous: 0, unmatched: 1" in out and len(list((nb / "raw").glob("*.md"))) == 1,
              (code, out[-500:]))


def test_the_opening_lines_stop_at_forty():
    fillers = [f"Filler line {n}" for n in range(40)]
    for before, want in ((40, "unmatched"), (39, "attached")):
        with tempfile.TemporaryDirectory() as td:
            vault, nb = setup(Path(td))
            saved = nb / "_inbox" / "intake" / "llm-wiki"
            (saved / "echo.md").write_text(ticket(*ECHO_TICKET), encoding="utf-8")
            (saved / "Medium.pdf").write_bytes(lines_pdf([[*fillers[:before], "Alpha Bravo Charlie Echo"]]))
            code, out = run_triage(vault)
            check(f"test_the_opening_lines_stop_at_forty: a title after {before} lines is {want}",
                  code == 0 and f"{want}: Medium.pdf" in out, (code, out[-400:]))


def test_a_medium_pdf_attaches_without_pdftotext():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "techlead.md").write_text(ticket(TECH_LEAD_URL, TECH_LEAD_TITLE), encoding="utf-8")
        (saved / "Medium.pdf").write_bytes(tech_lead_pdf())
        code, out = run_triage_without_pdftotext(vault)
        check("test_a_medium_pdf_attaches_without_pdftotext: pypdf reads page 1 and the PDF is attached",
              code == 0 and "attached: Medium.pdf -> intake/llm-wiki/techlead.md" in out, (code, out[-500:]))


def test_an_unreadable_pdf_line_names_the_error_type():
    with tempfile.TemporaryDirectory() as td:
        vault, nb = setup(Path(td))
        saved = nb / "_inbox" / "intake" / "llm-wiki"
        (saved / "Medium.pdf").write_bytes(b"this is not a pdf at all")
        code, out = run_triage(vault)
        line = output_line(out, "unmatched: Medium.pdf")
        named = re.search(r"PDF text could not be read \((\w+)\); compared", line)
        check("test_an_unreadable_pdf_line_names_the_error_type: the line gives the type name of a pypdf error after the reason",
              code == 0 and named is not None and issubclass(getattr(pypdf.errors, named.group(1), type), Exception), (code, line))


def test_the_later_pages_stop_at_thirty():
    for page, want in ((30, "unmatched"), (31, "attached")):
        with tempfile.TemporaryDirectory() as td:
            vault, nb = setup(Path(td))
            saved = nb / "_inbox" / "intake" / "llm-wiki"
            (saved / "echo.md").write_text(ticket(*ECHO_TICKET), encoding="utf-8")
            body = [[f"Body text of page {n}"] for n in range(2, 32)]
            body[page - 2].append("Charlie Echo")
            (saved / "Medium.pdf").write_bytes(lines_pdf([["Alpha Bravo", "Charlie Echo"], *body]))
            code, out = run_triage(vault)
            check(f"test_the_later_pages_stop_at_thirty: a page-1 line that comes back on page {page} is {want}",
                  code == 0 and f"{want}: Medium.pdf" in out, (code, out[-400:]))


test_the_better_of_two_text_matches_takes_the_pdf()
test_a_ticket_takes_one_pdf_when_two_texts_match_it()
test_the_opening_lines_stop_at_forty()
test_the_later_pages_stop_at_thirty()
test_a_medium_pdf_attaches_without_pdftotext()
test_an_unreadable_pdf_line_names_the_error_type()

failed = [n for ok, n in results if not ok]
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
