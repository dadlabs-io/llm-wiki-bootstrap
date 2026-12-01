#!/usr/bin/env python3
"""Checks for task #255, steps 3 and 4: the PDF, page and YouTube fetchers refuse an unclean link before they fetch or write
anything (exit 2, one plain sentence), and the Gmail fetcher skips an email candidate whose link is unclean, loudly, and carries
on. A clean link reaches the fetch as given. Never shipped.

    uv run python tests/scripts/test_fetcher_link_checks.py    # exit 0 = every check passed

No check touches the network: each fetch is a recording fake. Control characters are written as escapes, never as the invisible
characters themselves.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

results: list[tuple[bool, str]] = []

# the sentence after the label, as the repo fetcher has always printed it
CONTROL_SENTENCE = "holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"
# the sentence wiki-update.py has always printed for a link on github.com it cannot read
UNREADABLE_SENTENCE = ("a link on github.com is written in a form this script cannot read as a repository link or a page. "
                       "Give the repository's own https://github.com/<owner>/<name> link, or the page's own https link.")


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pdf = load("wiki_fetch_pdf_links", "wiki-fetch-pdf.py")
page = load("wiki_fetch_page_links", "wiki-fetch-page.py")
youtube = load("wiki_fetch_youtube_links", "wiki-fetch-youtube.py")


def captured(call):
    """(what `call` returned, its stdout, its stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = call()
    return code, out.getvalue(), err.getvalue()


def notebook(td: Path, topic: str) -> Path:
    (td / topic / "wiki").mkdir(parents=True)
    return td


# one unclean link of each kind: a Unicode line separator, a plain space, a line break, a github.com link spelled oddly
BAD_LINKS = (("https://example.com/a\u2028b.pdf", CONTROL_SENTENCE), ("https://example.com/a\u0085b.pdf", CONTROL_SENTENCE), ("https://example.com/a\u2029b.pdf", CONTROL_SENTENCE), ("https://example.com/a b.pdf", CONTROL_SENTENCE),
             ("https://example.com/a\nb.pdf", CONTROL_SENTENCE), ("https://github.com//o/r/x.pdf", None))


def pdf_url_that_is_unclean_is_refused_before_any_download_or_folder():
    name = "pdf_url_that_is_unclean_is_refused_before_any_download_or_folder"
    real = pdf.download_pdf
    for link, sentence in BAD_LINKS:
        calls: list = []
        pdf.download_pdf = lambda url, temp_dir, calls=calls: calls.append(url)
        try:
            with tempfile.TemporaryDirectory() as td:
                vault = notebook(Path(td), "nb")
                before = sorted(vault.rglob("*"))
                code, out, err = captured(lambda: pdf.fetch_pdf(str(vault), "nb", link, "t", "auto", 0.5))
                made_raw = sorted(vault.rglob("*")) != before
        finally:
            pdf.download_pdf = real
        want = f"ERROR: --source {sentence}" if sentence else f"ERROR: {UNREADABLE_SENTENCE}"
        check(f"{name}: {link!r}: returns 2", code == 2, (code, err[-300:]))
        check(f"{name}: {link!r}: stderr is the sentence", want in err, err[-300:])
        check(f"{name}: {link!r}: no download, nothing created under the notebook", calls == [] and not made_raw, (calls, made_raw))


def pdf_url_that_is_clean_reaches_the_download_as_given():
    name = "pdf_url_that_is_clean_reaches_the_download_as_given"
    real = pdf.download_pdf
    calls: list = []

    def fake(url, temp_dir):
        calls.append(url)
        raise RuntimeError("no network in a test")
    pdf.download_pdf = fake
    link = "https://example.com/papers/a.pdf?x=1"
    try:
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td), "nb")
            code, out, err = captured(lambda: pdf.fetch_pdf(str(vault), "nb", link, "t", "auto", 0.5))
    finally:
        pdf.download_pdf = real
    check(f"{name}: the fake saw the link as given, once", calls == [link], calls)
    check(f"{name}: the run went on to the download (exit 1, not 2)", code == 1 and "ERROR downloading PDF" in err, (code, err[-300:]))


def local_pdf_path_holding_a_space_is_not_refused():
    name = "local_pdf_path_holding_a_space_is_not_refused"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td), "nb")
        code, out, err = captured(lambda: pdf.fetch_pdf(str(vault), "nb", str(Path(td) / "a b.pdf"), "t", "auto", 0.5))
    check(f"{name}: no refusal for the space", "control character" not in err and code != 2, (code, err[-300:]))


def missing_local_pdf_still_exits_1():
    name = "missing_local_pdf_still_exits_1"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td), "nb")
        code, out, err = captured(lambda: pdf.fetch_pdf(str(vault), "nb", str(Path(td) / "missing.pdf"), "t", "auto", 0.5))
    check(f"{name}: exit 1 with PDF not found", code == 1 and "PDF not found" in err, (code, err[-300:]))


def page_url_that_is_unclean_is_refused_before_the_fetch_slot():
    name = "page_url_that_is_unclean_is_refused_before_the_fetch_slot"
    real = page.acquire_fetch_slot
    for link, sentence in (("https://example.com/a\u2028b", CONTROL_SENTENCE), ("https://example.com/a\u0085b", CONTROL_SENTENCE), ("https://example.com/a\u2029b", CONTROL_SENTENCE), ("https://example.com/a b", CONTROL_SENTENCE),
                           ("https://example.com/a\nb", CONTROL_SENTENCE),
                           ("https://github.com//o/r/x", None)):
        calls: list = []
        page.acquire_fetch_slot = lambda *a, calls=calls, **k: calls.append(a)
        try:
            with tempfile.TemporaryDirectory() as td:
                vault = notebook(Path(td), "t")
                code, out, err = captured(lambda: page.main(["--topic", "t", "--vault", str(vault), "--url", link]))
                made_raw = (vault / "t" / "raw").exists()
        finally:
            page.acquire_fetch_slot = real
        want = f"error: --url {sentence}" if sentence else f"error: {UNREADABLE_SENTENCE}"
        check(f"{name}: {link!r}: exit 2 with the sentence", code == 2 and want in err, (code, err[-300:]))
        check(f"{name}: {link!r}: no slot asked for, no Fetching line, no raw folder",
              calls == [] and "Fetching" not in err and not made_raw, (calls, err[-200:], made_raw))


def page_url_that_is_clean_reaches_the_fetch_slot():
    name = "page_url_that_is_clean_reaches_the_fetch_slot"
    real_slot, real_render = page.acquire_fetch_slot, page.render
    calls: list = []

    class Slot:
        def release(self):
            pass

    def fake_render(url, timeout_ms):
        calls.append(url)
        raise RuntimeError("no browser in a test")
    page.acquire_fetch_slot, page.render = (lambda *a, **k: Slot()), fake_render
    link = "https://example.com/a?b=c"
    try:
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td), "t")
            code, out, err = captured(lambda: page.main(["--topic", "t", "--vault", str(vault), "--url", link]))
    finally:
        page.acquire_fetch_slot, page.render = real_slot, real_render
    check(f"{name}: the render step saw the link as given, once, and the run went on to it (exit 1, not 2)",
          calls == [link] and code == 1 and "could not fetch the page" in err, (calls, code, err[-300:]))


def youtube_url_that_is_unclean_is_refused_before_any_transcript_or_folder():
    name = "youtube_url_that_is_unclean_is_refused_before_any_transcript_or_folder"
    real = youtube.download_transcript
    for link, sentence in (("https://www.youtube.com/watch?v=abc\u2028def", CONTROL_SENTENCE), ("https://www.youtube.com/watch?v=abc\u0085def", CONTROL_SENTENCE), ("https://www.youtube.com/watch?v=abc\u2029def", CONTROL_SENTENCE), 
                           ("https://www.youtube.com/watch?v=abc def", CONTROL_SENTENCE),
                           ("https://www.youtube.com/watch?v=abc\ndef", CONTROL_SENTENCE), ("https://github.com//o/r", None)):
        calls: list = []
        youtube.download_transcript = lambda url, calls=calls: calls.append(url)
        try:
            with tempfile.TemporaryDirectory() as td:
                vault = notebook(Path(td), "nb")
                before = sorted(vault.rglob("*"))
                code, out, err = captured(lambda: youtube.fetch_to_raw(str(vault), "nb", link, "t"))
                made_raw = sorted(vault.rglob("*")) != before
        finally:
            youtube.download_transcript = real
        want = f"ERROR: --url {sentence}" if sentence else f"ERROR: {UNREADABLE_SENTENCE}"
        check(f"{name}: {link!r}: returns 2 with the sentence", code == 2 and want in err, (code, err[-300:]))
        check(f"{name}: {link!r}: no transcript fetch, nothing created under the notebook", calls == [] and not made_raw, (calls, made_raw))


def youtube_url_that_is_clean_reaches_the_transcript_fetch_as_given():
    name = "youtube_url_that_is_clean_reaches_the_transcript_fetch_as_given"
    real = youtube.download_transcript
    calls: list = []
    youtube.download_transcript = lambda url: calls.append(url)   # None: the fetch found nothing
    link = "https://www.youtube.com/watch?v=Uv0nAf_7tyU"
    try:
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td), "nb")
            code, out, err = captured(lambda: youtube.fetch_to_raw(str(vault), "nb", link, "t"))
    finally:
        youtube.download_transcript = real
    check(f"{name}: the fake saw the link as given, once, and the run ended with exit 1", calls == [link] and code == 1, (calls, code))


def gmail_queue(td: Path, candidates: list[dict], approve: str):
    """Run `wiki-fetch-gmail.py queue` as a process over a hand-written step file: `candidates` are (kind, url) pairs, each
    judged `recommend`; returns (process, notebook, run folder)."""
    nb = td / "notebooks" / "t"
    (nb / "wiki").mkdir(parents=True)
    (nb / "_inbox" / "pending").mkdir(parents=True)
    (td / "linked-notebooks.json").write_text(json.dumps({"notebooks": {"t": {"root": "notebooks/t"}}}), encoding="utf-8")
    proj = td / "project"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps(
        {"notebook": "t", "registry": (td / "linked-notebooks.json").as_posix()}), encoding="utf-8")
    run = nb / "_inbox" / "reports" / "2026-11-30" / "2026-11-30-01"
    (run / "email").mkdir(parents=True)
    cands, emails, review = [], [], {}
    for n, (kind, url) in enumerate(candidates, start=1):
        eid = f"e{n}"
        (run / "email" / f"{eid}.md").write_text(f"# Mail {n}\n\nfrom: a\nconverted: text\n---\n\nBody of mail {n}.\n", encoding="utf-8")
        emails.append({"id": eid, "subject": f"Mail {n}", "sender": "a@example.org", "date": "2026-11-30", "words": 400,
                       "web_url": None, "full_text": kind == "email", "file": f"email/{eid}.md"})
        cands.append({"n": n, "kind": kind, "email": eid, "url": url, "title": f"Title {n}", "words": 400, "also_in": []})
        review[str(n)] = {"decision": "recommend", "reason": "test"}
    step = {"skill": "wiki-fetch-gmail", "cycle_id": "2026-11-30-01", "step": "email-fetch", "timestamp": "2026-11-30T00:00:00+00:00",
            "status": "completed", "summary": {"emails_seen": len(emails), "links_found": 0, "candidates": len(cands),
                                               "full_text_emails": len(cands), "known": 0, "junk_dropped": 0,
                                               "redirects_followed": 0, "queued": 0, "archived": 0},
            "queued": [], "skipped": [], "deferred": [], "notes": "", "errors": [], "label": "x", "done_label": "y",
            "source": "dir", "reviewed": False, "archived_ids": [], "emails": emails, "candidates": cands}
    (run / "email-fetch.json").write_text(json.dumps(step), encoding="utf-8")
    (run / "email-review.json").write_text(json.dumps(review), encoding="utf-8")
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / "wiki-fetch-gmail.py"), "queue", "--topic", "t", "--run-folder", str(run),
                        "--approve", approve], cwd=proj, capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=120)
    return p, nb, run


def queued_sources(nb: Path) -> list[str]:
    return sorted(line.split(":", 1)[1].strip() for t in (nb / "_inbox" / "pending").glob("*.md") if not t.name.startswith("_")
                  for line in t.read_text(encoding="utf-8").splitlines() if line.startswith("source:"))


def gmail_email_candidate_with_an_unclean_link_is_skipped_loudly_while_the_clean_one_after_it_is_queued():
    name = "gmail_email_candidate_with_an_unclean_link_is_skipped_loudly_while_the_clean_one_after_it_is_queued"
    good = "https://example.org/clean-newsletter"
    for c in ("\u2028", "\u0085", "\u2029", "\n"):
        bad = f"https://example.org/zzbad{c}title: x"
        check_one(name, c, bad, good)


def check_one(name, c, bad, good):
    label = f"{name}: U+{ord(c):04X}"
    with tempfile.TemporaryDirectory() as td:
        p, nb, run = gmail_queue(Path(td), [("email", bad), ("email", good)], "recommended")
        step = json.loads((run / "email-fetch.json").read_text(encoding="utf-8"))
        raws = sorted(f.name for f in (nb / "raw").glob("*")) if (nb / "raw").is_dir() else []
        sources = queued_sources(nb)
    check(f"{label}: exit 1 and the step is partial", p.returncode == 1 and step["status"] == "partial", (p.returncode, step["status"], p.stderr[-300:]))
    check(f"{label}: only the clean candidate is queued", sources == [good] and [r["url"] for r in step["queued"]] == [good], (sources, step["queued"]))
    check(f"{label}: only the second mail's raw is copied, none for the bad candidate", raws == ["2026-11-30-mail-2.md"], raws)
    check(f"{label}: the bad one is deferred with the sentence as its reason",
          [(r["url"], r["reason"]) for r in step["deferred"]] == [(bad, f"the link {CONTROL_SENTENCE}")], step["deferred"])
    check(f"{label}: stderr names candidate 1 and the sentence, not the link",
          "candidate 1" in p.stderr and CONTROL_SENTENCE in p.stderr and "zzbad" not in p.stderr, p.stderr[-300:])


def gmail_unapproved_email_candidate_with_an_unclean_link_is_skipped_as_not_approved():
    name = "gmail_unapproved_email_candidate_with_an_unclean_link_is_skipped_as_not_approved"
    with tempfile.TemporaryDirectory() as td:
        p, nb, run = gmail_queue(Path(td), [("email", "https://example.org/zzbad\u2028x"), ("email", "https://example.org/ok")], "2")
        step = json.loads((run / "email-fetch.json").read_text(encoding="utf-8"))
    check(f"{name}: a bad email candidate that is not approved is skipped as not approved, exit 0, completed",
          p.returncode == 0 and step["status"] == "completed" and step["deferred"] == []
          and any(r["reason"].startswith("not approved") for r in step["skipped"]), (p.returncode, step["status"], step["deferred"], step["skipped"]))


def gmail_link_kind_candidate_gets_no_link_sentence_from_the_queue_step():
    name = "gmail_link_kind_candidate_gets_no_link_sentence_from_the_queue_step"
    with tempfile.TemporaryDirectory() as td:
        p, nb, run = gmail_queue(Path(td), [("link", "https://example.org/a b")], "all")
        step = json.loads((run / "email-fetch.json").read_text(encoding="utf-8"))
    check(f"{name}: a link-kind candidate with a space in its link has no link sentence in deferred or on stderr",
          not any(CONTROL_SENTENCE in r["reason"] for r in step["deferred"]) and "candidate 1" not in p.stderr, (step["deferred"], p.stderr[-300:]))


def gmail_clean_batch_still_ends_completed_with_exit_0():
    name = "gmail_clean_batch_still_ends_completed_with_exit_0"
    with tempfile.TemporaryDirectory() as td:
        p, nb, run = gmail_queue(Path(td), [("email", "https://example.org/one"), ("email", "https://example.org/two")], "all")
        step = json.loads((run / "email-fetch.json").read_text(encoding="utf-8"))
        sources = queued_sources(nb)
    check(f"{name}: exit 0, completed, both queued", p.returncode == 0 and step["status"] == "completed"
          and sources == ["https://example.org/one", "https://example.org/two"], (p.returncode, step["status"], sources, p.stderr[-300:]))


TESTS = (
    pdf_url_that_is_unclean_is_refused_before_any_download_or_folder,
    pdf_url_that_is_clean_reaches_the_download_as_given,
    local_pdf_path_holding_a_space_is_not_refused,
    missing_local_pdf_still_exits_1,
    page_url_that_is_unclean_is_refused_before_the_fetch_slot,
    page_url_that_is_clean_reaches_the_fetch_slot,
    youtube_url_that_is_unclean_is_refused_before_any_transcript_or_folder,
    youtube_url_that_is_clean_reaches_the_transcript_fetch_as_given,
    gmail_email_candidate_with_an_unclean_link_is_skipped_loudly_while_the_clean_one_after_it_is_queued,
    gmail_unapproved_email_candidate_with_an_unclean_link_is_skipped_as_not_approved,
    gmail_link_kind_candidate_gets_no_link_sentence_from_the_queue_step,
    gmail_clean_batch_still_ends_completed_with_exit_0,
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
