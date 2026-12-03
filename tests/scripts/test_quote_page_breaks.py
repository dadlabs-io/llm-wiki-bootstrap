#!/usr/bin/env python3
"""Checks for task #266: the quote check tolerates a PDF page break inside a quoted sentence. Never shipped.

    uv run python tests/scripts/test_quote_page_breaks.py    # exit 0 = every check passed

The PDF fetcher writes `## Page N (method)` between pages, often with the printed page number on a line beside it. A
correct quote of a sentence that spans the break must not be reported as "worded differently". The raws below are written
in the fetcher's own form (blank lines, an indented number, then the heading).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

results: list[tuple[bool, str]] = []

SENTENCE = "the committee agreed that the budget should rise sharply over the next three years"


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def warnings_for(quoted: str, raw: str) -> list[str]:
    from _entry_checks import check_quotes
    return check_quotes(f'# T\n\n> "{quoted}"\n', raw)


# ── step 1: the page number sits before the heading ──


def check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading():
    name = "check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n   12\n\n\n"
           "## Page 13 (pdftotext)\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: the whole sentence across the break is not reported", got == [], got)


def check_quotes_still_warns_for_a_wrong_word_across_a_page_break():
    name = "check_quotes_still_warns_for_a_wrong_word_across_a_page_break"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n   12\n\n\n"
           "## Page 13 (pdftotext)\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE.replace("sharply", "slowly"), raw)
    check(f"{name}: one word changed after the break is still one `worded differently` warning",
          len(got) == 1 and "worded differently" in got[0], got)


def check_entry_body_keeps_a_page_break_misquote_a_warning():
    name = "check_entry_body_keeps_a_page_break_misquote_a_warning"
    from _entry_checks import check_entry_body
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n   12\n\n\n"
           "## Page 13 (pdftotext)\n\nsharply over the next three years and then stabilise.\n")
    body = f'## TL;DR\nx\n\n> "{SENTENCE.replace("sharply", "slowly")}"\n'
    got = check_entry_body(body, tags=["a", "b", "c"], raw_text=raw)
    quote_warnings = [w for w in got["warnings"] if "worded differently" in w]
    quote_errors = [e for e in got["errors"] if "quoted fragment" in e]
    check(f"{name}: the misquote is a warning and never an error", len(quote_warnings) == 1 and quote_errors == [],
          (got["warnings"], got["errors"]))


# ── step 2: the page number sits after the heading, on both sides, or nowhere ──


def check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading():
    name = "check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n\n"
           "## Page 13 (pdftotext)\n\n13\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: the whole sentence across the break is not reported", got == [], got)


def check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides():
    name = "check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n  213\n\n\n"
           "## Page 13 (pdftotext)\n\n13\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: the printed number before and the page number after both go", got == [], got)


def drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines():
    name = "drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines"
    from _entry_checks import drop_page_breaks
    for blanks in (0, 1, 3):
        text = "first half\n\n## Page 13 (pdftotext)\n" + "\n" * blanks + "12\n\nsecond half"
        got = drop_page_breaks(text).split()
        check(f"{name}: {blanks} blank line(s) between the heading and its number", got == ["first", "half", "second", "half"], got)


def check_quotes_is_clean_for_a_quote_across_a_page_break_with_no_number_beside_the_heading():
    name = "check_quotes_is_clean_for_a_quote_across_a_page_break_with_no_number_beside_the_heading"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n\n"
           "## Page 13 (pdftotext)\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: a heading with prose on both sides goes alone", got == [], got)


def drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines():
    name = "drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines"
    from _entry_checks import drop_page_breaks
    for blanks in (0, 1, 3):
        text = "first half\n\n12\n" + "\n" * blanks + "## Page 13 (pdftotext)\n\nsecond half"
        got = drop_page_breaks(text).split()
        check(f"{name}: {blanks} blank line(s) between the number and the heading", got == ["first", "half", "second", "half"], got)


def drop_page_breaks_keeps_the_text_when_the_heading_is_the_first_line():
    name = "drop_page_breaks_keeps_the_text_when_the_heading_is_the_first_line"
    from _entry_checks import drop_page_breaks
    got = drop_page_breaks("## Page 1 (pdftotext)\n\nonly text\n\n7").split()
    check(f"{name}: no line above the heading, so the last line (a number) is not taken for one", got == ["only", "text", "7"], got)


def drop_page_breaks_keeps_the_text_when_the_heading_is_the_last_line():
    name = "drop_page_breaks_keeps_the_text_when_the_heading_is_the_last_line"
    from _entry_checks import drop_page_breaks
    got = drop_page_breaks("7\n\nonly text\n\n## Page 2 (pdftotext)").split()
    check(f"{name}: no line below the heading, no crash, the text kept", got == ["7", "only", "text"], got)


def check_quotes_is_clean_for_a_quote_across_a_page_break_with_crlf_line_ends():
    name = "check_quotes_is_clean_for_a_quote_across_a_page_break_with_crlf_line_ends"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n  213\n\n\n"
           "## Page 13 (pdftotext)\n\n13\n\nsharply over the next three years and then stabilise.\n").replace("\n", "\r\n")
    from _entry_checks import drop_page_breaks
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: the same two-sided raw with CRLF line ends", got == [], got)
    kept = drop_page_breaks(raw).split()
    check(f"{name}: the drop itself takes the heading and both numbers out of the CRLF raw",
          "(pdftotext)" not in kept and "213" not in kept and "13" not in kept, kept)


# ── step 3: the drop is narrow ──


def check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading():
    name = "check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading"
    raw = "rose by\n\n12\n\nthen fell sharply today"
    kept = warnings_for("rose by 12 then fell sharply today", raw)
    skipped = warnings_for("rose by then fell sharply today", raw)
    check(f"{name}: the lone 12 stays in the key, so the quote that carries it is clean", kept == [], kept)
    check(f"{name}: a quote that skips the lone 12 is one warning", len(skipped) == 1 and "worded differently" in skipped[0], skipped)


def check_quotes_still_warns_across_a_draft_page_heading():
    name = "check_quotes_still_warns_across_a_draft_page_heading"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n3\n\n"
           "## Page 3 (draft)\n\n3\n\nsharply over the next three years and then stabilise.\n")
    got = warnings_for(SENTENCE, raw)
    check(f"{name}: a heading with another method word is not a fetcher heading, so the quote skipping it warns",
          len(got) == 1 and "worded differently" in got[0], got)


def check_quotes_still_warns_when_the_page_number_has_other_characters():
    name = "check_quotes_still_warns_when_the_page_number_has_other_characters"
    for line in ("12a", "- 12 -", "iv", "12 percent", "3.5"):
        for side in ("before", "after"):
            heading = "## Page 13 (pdftotext)"
            middle = f"{line}\n\n{heading}\n\n" if side == "before" else f"{heading}\n\n{line}\n\n"
            raw = "the committee agreed that the budget should rise\n\n" + middle + "sharply over the next three years and then stabilise.\n"
            got = warnings_for(SENTENCE, raw)
            check(f"{name}: `{line}` {side} the heading is kept", len(got) == 1 and "worded differently" in got[0], got)


def check_quotes_still_warns_for_a_quote_that_carries_the_heading_words():
    name = "check_quotes_still_warns_for_a_quote_that_carries_the_heading_words"
    raw = ("Page one opens here.\n\nthe committee agreed that the budget should rise\n\n   12\n\n\n"
           "## Page 13 (pdftotext)\n\nsharply over the next three years and then stabilise.\n")
    quoted = "the committee agreed that the budget should rise Page 13 pdftotext sharply over the next three years"
    got = warnings_for(quoted, raw)
    check(f"{name}: the quote side is not stripped, so the heading's words in a quote are one warning",
          len(got) == 1 and "worded differently" in got[0], got)


def drop_page_breaks_keeps_a_line_that_is_not_the_fetchers_exact_heading():
    name = "drop_page_breaks_keeps_a_line_that_is_not_the_fetchers_exact_heading"
    from _entry_checks import drop_page_breaks
    for heading in ("## Page  (pdftotext)", "## Page 3 (pdftotext) extra", "text ## Page 3 (pdftotext)",
                    "### Page 3 (pdftotext)", "## Page 3 (PDFTOTEXT)", "## Page x (pdftotext)"):
        text = f"first half\n\n12\n\n{heading}\n\n13\n\nsecond half"
        got = drop_page_breaks(text)
        check(f"{name}: {heading!r} with a number each side is left as it was", got == text, got)


def drop_page_breaks_drops_a_heading_of_each_method_padded_with_spaces_or_a_tab():
    name = "drop_page_breaks_drops_a_heading_of_each_method_padded_with_spaces_or_a_tab"
    from _entry_checks import drop_page_breaks
    for heading in ("## Page 4 (pdftotext)", "## Page 4 (pypdf)", "## Page 4 (ocr)", "  ## Page 4 (ocr)  ", "\t## Page 4 (pypdf)"):
        got = drop_page_breaks(f"first half\n\n{heading}\n\nsecond half").split()
        check(f"{name}: {heading!r}", got == ["first", "half", "second", "half"], got)


def drop_page_breaks_returns_a_text_with_no_heading_unchanged():
    name = "drop_page_breaks_returns_a_text_with_no_heading_unchanged"
    from _entry_checks import drop_page_breaks
    for text in ("a\n\n12\n\nb", "a\n\n12\n\nb\n", "a\r\n\r\n12\r\n\r\nb\r\n", "", "plain prose only\n", "12",
                 "## Page 3 (draft)\n\n3\n\nx\n", "Page 3 of 40\n\n12\n\n\nx\n\n", "# Title\n\n## Page 3\n\nbody\n   \n"):
        got = drop_page_breaks(text)
        check(f"{name}: {text!r}", got == text, got)


# ── step 4: the transcription split and the raw file are untouched ──

TRANSCRIBED_THEN_PAGE_RAW = ("Own text.\n\n## Transcribed from s1.png by w, 2026-10-06\n\nSlide words here too.\n\n12\n\n"
                             "## Page 5 (pdftotext)\n\nThe next page's own text goes on.")


def check_quotes_still_ends_a_transcription_at_a_page_heading():
    name = "check_quotes_still_ends_a_transcription_at_a_page_heading"
    got = warnings_for("Slide words here too", TRANSCRIBED_THEN_PAGE_RAW)
    check(f"{name}: a quote from the transcribed slide is the one transcription-of-an-image warning",
          len(got) == 1 and "transcription of an image" in got[0], got)
    after = warnings_for("The next page's own text goes on", TRANSCRIBED_THEN_PAGE_RAW)
    check(f"{name}: a quote from the text after the page heading is own text, so the transcription ended there",
          after == [], after)


def check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription():
    name = "check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription"
    got = warnings_for("The next page's own text goes on", TRANSCRIBED_THEN_PAGE_RAW)
    check(f"{name}: the next page's own text is own text, not a transcription warning", got == [], got)


def read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged():
    name = "read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged"
    import hashlib
    import tempfile
    from _entry_checks import check_entry_body, read_raw_text
    content = ("---\ntype: pdf\n---\n\nPage one text here.\n\n   1\n\n\n## Page 2 (pdftotext)\n\nPage two text here.\n\n   2\n\n\n"
               "## Page 3 (pypdf)\n\n3\n\nPage three text here.\n")
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "paper.md"
        path.write_bytes(content.encode("utf-8"))
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        text = read_raw_text(path)
        result = check_entry_body('## TL;DR\nx\n\n> "Page two text here. Page three text here."\n',
                                  tags=["a", "b", "c"], raw_text=text)
        after = hashlib.sha256(path.read_bytes()).hexdigest()
    quote_warnings = [w for w in result["warnings"] if "quoted fragment" in w]
    check(f"{name}: the text read back is the file's text, headings and numbers in place", text == content, text)
    check(f"{name}: the body check over the text read back finds the quote across the page break",
          quote_warnings == [], quote_warnings)
    check(f"{name}: the file's bytes are the same after the read and the body check", before == after, (before, after))


TESTS = (
    check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_before_the_heading,
    check_quotes_still_ends_a_transcription_at_a_page_heading,
    check_quotes_is_clean_for_a_quote_in_the_text_after_a_page_heading_that_ends_a_transcription,
    read_raw_text_returns_a_pdf_raw_with_its_page_headings_unchanged,
    check_quotes_still_warns_when_the_lone_number_is_not_beside_a_heading,
    check_quotes_still_warns_across_a_draft_page_heading,
    check_quotes_still_warns_when_the_page_number_has_other_characters,
    check_quotes_still_warns_for_a_quote_that_carries_the_heading_words,
    drop_page_breaks_keeps_a_line_that_is_not_the_fetchers_exact_heading,
    drop_page_breaks_drops_a_heading_of_each_method_padded_with_spaces_or_a_tab,
    drop_page_breaks_returns_a_text_with_no_heading_unchanged,
    check_quotes_is_clean_for_a_quote_across_a_page_break_with_no_number_beside_the_heading,
    drop_page_breaks_drops_the_number_before_the_heading_with_none_one_or_three_blank_lines,
    drop_page_breaks_keeps_the_text_when_the_heading_is_the_first_line,
    drop_page_breaks_keeps_the_text_when_the_heading_is_the_last_line,
    check_quotes_is_clean_for_a_quote_across_a_page_break_with_crlf_line_ends,
    check_quotes_is_clean_for_a_quote_across_a_page_break_with_the_number_after_the_heading,
    check_quotes_is_clean_for_a_quote_across_a_page_break_with_a_number_on_both_sides,
    drop_page_breaks_drops_the_number_after_the_heading_with_none_one_or_three_blank_lines,
    check_quotes_still_warns_for_a_wrong_word_across_a_page_break,
    check_entry_body_keeps_a_page_break_misquote_a_warning,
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
