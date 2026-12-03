"""Match PDFs the user saved by hand to the tickets waiting for them (task #81 P7).

A page no fetcher can get stays in its intake bucket as "save as PDF"; the user saves it from Chrome,
which names the file after the page's title. On 2026-10-05, 28 such PDFs were matched to their tickets
by a one-off script; the Drive route queued a saved PDF as a new ticket under its Drive link, losing the
article's URL and queueing the item twice. Both routes now use this: `wiki-triage.py attach-pdfs` for a
PDF saved into an intake folder, `wiki-fetch-drive-folder.py` for one saved to Drive.

Each PDF goes to its best waiting ticket (one with a source URL and no raw_path yet, in an intake bucket:
a page left as "save as PDF" was triaged, so an untriaged ticket in `_inbox/pending/` is never one) by the
words it shares with the ticket's title and URL path: three shared words, or one that is a whole segment of
the ticket's URL path (an X handle, `x.com/beamnxw/...`; a handle with `_` counts by its parts, so
`dr_cintas` matches on `cintas`, task #113) and no other ticket's. Two tickets equally good:
ambiguous, left to the user. (2026-10-06, the wiki-cycle suite: a looser "any word no other ticket has"
attached "Agent memory survey.pdf" to "Handoff files between agent sessions" on the one word "agent".)
"""
from __future__ import annotations

import importlib.util
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit

from _entry_checks import split_frontmatter

MIN_SHARED = 3
STOP = {"the", "and", "for", "with", "you", "your", "are", "how", "what", "why", "this", "that", "from", "into",
        "not", "but", "can", "its", "our", "all", "about", "medium", "com", "www", "https", "http", "html", "pdf",
        "status", "post", "posts", "part"}
_WORD_RE = re.compile(r"[a-z0-9]+")


def words(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall(text.lower()) if len(w) > 2 and w not in STOP}


def _front(text: str) -> dict:
    """The frontmatter, by the one shared parser (task #177, 2026-10-22)."""
    return split_frontmatter(text, flat=True)[0]


def waiting_tickets(nb: Path) -> list[dict]:
    """Tickets with a source URL and no raw yet, in every intake bucket."""
    inbox = nb / "_inbox"
    dirs = sorted(d for d in (inbox / "intake").iterdir() if d.is_dir()) if (inbox / "intake").is_dir() else []
    out = []
    for d in dirs:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.md")):
            if f.name.startswith(("_", "README")) or f.name == "triage-log.md":
                continue
            fm = _front(f.read_text(encoding="utf-8", errors="replace"))
            src = fm.get("source", "")
            if not src.startswith(("http://", "https://")) or fm.get("raw_path"):
                continue
            path = urlsplit(src).path
            out.append({"path": f, "source": src, "title": fm.get("title", ""),
                        "words": words(fm.get("title", "")) | words(path),
                        "segments": {s.lower() for s in path.split("/") if s} | _handle_parts(src)})
    return out


SOCIAL_HOSTS = {"x.com", "twitter.com", "instagram.com", "threads.net", "threads.com"}


def _handle_parts(url: str) -> set[str]:
    """A social post's handle split on _ (x.com/dr_cintas/... -> {'dr', 'cintas'}), so the author's name in
    Chrome's PDF name can match it (task #113). Only the handle: an article slug split the same way would make
    a common word such as 'agent' a segment of its own, the 2026-10-06 false match."""
    u = urlsplit(url)
    host = (u.hostname or "").lower().removeprefix("www.")
    first = next((s for s in u.path.split("/") if s), "").lstrip("@").lower()
    return set(first.split("_")) - {""} if host in SOCIAL_HOSTS and "_" in first else set()


def _doc_freq(tickets: list[dict]) -> Counter:
    """How many tickets each word is in."""
    return Counter(w for t in tickets for w in t["words"])


def _rank(mine: set[str], tickets: list[dict], df: Counter) -> list[tuple[int, dict]]:
    """The tickets a PDF's words reach by the shared-word rule, best first, each with its score."""
    scored = []
    for t in tickets:
        shared = mine & t["words"]
        unique = any(df[w] == 1 and len(w) >= 5 and w in t["segments"] for w in shared)
        if len(shared) >= MIN_SHARED or (unique and shared):
            scored.append((len(shared) + (1 if unique else 0), t))
    return sorted(scored, key=lambda s: -s[0])


def _assign(pdfs: list[Path], ranked: dict, taken: set):
    """Each PDF to its best ticket not yet taken, the surest pairs first; (matched, unmatched, ambiguous)."""
    matched, unmatched, ambiguous, claimed = [], [], [], set(taken)
    for pdf in sorted(pdfs, key=lambda p: -(ranked[p][0][0] if ranked[p] else 0)):
        left = [(s, t) for s, t in ranked[pdf] if t["path"] not in claimed]
        if not left:
            unmatched.append(pdf)
        elif len(left) > 1 and left[0][0] == left[1][0]:
            ambiguous.append((pdf, [t for s, t in left if s == left[0][0]]))
        else:
            matched.append((pdf, left[0][1]))
            claimed.add(left[0][1]["path"])
    return matched, unmatched, ambiguous


def match(pdfs: list[Path], tickets: list[dict]):
    """(matched [(pdf, ticket)], unmatched [pdf], ambiguous [(pdf, [tickets])]); the surest pairs first,
    each ticket taken once."""
    df = _doc_freq(tickets)
    return _assign(pdfs, {pdf: _rank(words(pdf.stem), tickets, df) for pdf in pdfs}, set())


OPENING_LINES = 40
LATER_PAGES = 30


def _fetcher():
    """The PDF fetcher script, loaded by path when a PDF is read and never at import: it reconfigures stdout and
    resolves the default vault as it loads, and the Drive caller imports this module."""
    spec = importlib.util.spec_from_file_location("wiki_fetch_pdf", Path(__file__).with_name("wiki-fetch-pdf.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Opening(NamedTuple):
    text: str | None  # None when nothing is left to read
    error: str | None  # the exception's type name when the file could not be read, else None


def opening_text(pdf: Path) -> Opening:
    """Page 1's first non-empty lines, read locally (pdftotext, else pypdf: the fetcher's own extractors, no OCR),
    less any line that recurs word for word on pages 2 to LATER_PAGES: a saved article prints its tag list at the top
    and again at the end, and tags are not the title. A file that cannot be read comes back with its error's type
    name, never raised; a missing pypdf or an unloadable fetcher script (a broken install) does raise. Writes no
    file, but loading the fetcher reconfigures this process's stdout."""
    from pypdf import PdfReader  # here, so the Drive caller that imports this module needs no pypdf to match a name
    fetch = _fetcher()
    try:
        reader = PdfReader(str(pdf))

        def by_pdftotext(n: int) -> str:
            return fetch.extract_page_pdftotext(str(pdf), n)

        def by_pypdf(n: int) -> str:
            return fetch.extract_page_pypdf(reader, n)

        text = by_pdftotext(1) if fetch.has_command("pdftotext") else ""
        page = by_pdftotext if text else by_pypdf
        first = [ln.strip() for ln in (text or page(1)).splitlines() if ln.strip()]
        later = {ln.strip() for n in range(2, min(len(reader.pages), LATER_PAGES) + 1) for ln in page(n).splitlines()}
    except Exception as exc:  # noqa: BLE001 - a file that cannot be read is listed by the caller with this type name
        return Opening(None, type(exc).__name__)
    return Opening("\n".join(ln for ln in first[:OPENING_LINES] if ln not in later) or None, None)


class Why(NamedTuple):
    """What a fallback read found for one PDF: whether its text was read, how many tickets it was compared with,
    the closest ticket and its shared words, and the error type name when the file could not be read."""
    read: bool
    seen: int
    closest: dict | None
    shared: int
    error: str | None


def match_by_text(pdfs: list[Path], tickets: list[dict], taken: set):
    """The fallback for PDFs the name pass left unmatched: their page-1 words against the tickets the name pass
    did not take, by the same rule. (matched, unmatched, ambiguous, why {pdf: Why})."""
    df = _doc_freq(tickets)
    ranked, why = {}, {}
    for pdf in pdfs:
        opening = opening_text(pdf)
        mine = words(opening.text) if opening.text else words(pdf.stem)
        ranked[pdf] = _rank(mine, tickets, df) if opening.text else []
        closest, shared = _closest(mine, tickets)
        why[pdf] = Why(bool(opening.text), len(tickets), closest, shared, opening.error)
    return (*_assign(pdfs, ranked, taken), why)


def _closest(mine: set[str], tickets: list[dict]) -> tuple[dict | None, int]:
    """The ticket sharing the most words with a PDF, even below the matching rule, and how many; the first of a tie."""
    best, most = None, 0
    for t in tickets:
        if len(mine & t["words"]) > most:
            best, most = t, len(mine & t["words"])
    return best, most


def set_raw_path(ticket: Path, raw_rel: str) -> None:
    """Record the raw in the ticket's frontmatter; its source URL stays as it is."""
    text = ticket.read_text(encoding="utf-8")
    text = re.sub(r"^raw_path:.*\n", "", text, flags=re.M)
    text = re.sub(r"\A---\s*\n", f"---\nraw_path: {raw_rel}\n", text, count=1)
    ticket.write_text(text, encoding="utf-8", newline="\n")
