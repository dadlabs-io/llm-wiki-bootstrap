#!/usr/bin/env python3
"""Checks for task #244 step 4: the quote check's pieces and its raw normalisation are shared functions. Never shipped.

    uv run python tests/scripts/test_quote_pieces.py    # exit 0 = every check passed

The trim of a repo raw (step 5) must decide which section of the raw a `>` quote of an entry sits in, by the same
words the quote check searches for. `quote_pieces(body)` gives, per quoted span, each piece with its normalised key;
`raw_key(text)` is the normalisation `check_quotes` applies to the raw. `test_quote_check.py` pins `check_quotes`.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def keys_of(body: str) -> list[str]:
    from _entry_checks import quote_pieces
    return [key for span in quote_pieces(body) for _piece, key in span]


def quote_pieces_gives_one_key_per_piece_between_ellipses():
    name = "quote_pieces_gives_one_key_per_piece_between_ellipses"
    try:
        got = keys_of('# T\n\n> "Install the whole pack ... then run the first skill, please" and more\n')
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: a quoted span with a `...` is two keys, lower-cased and run together",
          got == ["installthewholepack", "thenrunthefirstskillplease"], got)


def quote_pieces_takes_an_unquoted_block_whole_minus_its_attribution():
    name = "quote_pieces_takes_an_unquoted_block_whole_minus_its_attribution"
    try:
        got = keys_of("# T\n\n> Install the pack then run it — Jane Doe\n")
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: the text before the ` — attribution` is the one key", got == ["installthepackthenrunit"], got)


def quote_pieces_gives_nothing_for_a_body_with_no_quote_lines():
    name = "quote_pieces_gives_nothing_for_a_body_with_no_quote_lines"
    try:
        none = keys_of("# T\n\nPlain prose with no quote lines at all.\n")
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: a body with no `>` line has no pieces", none == [], none)


def quote_pieces_skips_a_block_under_four_words():
    name = "quote_pieces_skips_a_block_under_four_words"
    try:
        short = keys_of('# T\n\n> "too short here"\n\n> Three words only\n')
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: a block shorter than four words is skipped, as in the check", short == [], short)


def raw_key_finds_a_curly_quoted_entity_piece_in_the_plain_raw():
    name = "raw_key_finds_a_curly_quoted_entity_piece_in_the_plain_raw"
    try:
        from _entry_checks import raw_key
        got = keys_of("# T\n\n> “It&#x27;s the best way to start”\n")
    except ImportError as exc:
        check(f"{name}: _entry_checks.raw_key exists", False, exc)
        return
    raw = "Some text.\n\nIt's the best way to start, they say.\n"
    check(f"{name}: the piece key is found in the raw's key (curly quotes and an entity against straight text)",
          len(got) == 1 and got[0] in raw_key(raw), (got, raw_key(raw)))


def raw_key_lowercases_the_text_joining_its_words():
    name = "raw_key_lowercases_the_text_joining_its_words"
    try:
        from _entry_checks import raw_key
    except ImportError as exc:
        check(f"{name}: _entry_checks.raw_key exists", False, exc)
        return
    check(f"{name}: raw_key lower-cases and runs the words together", raw_key("Hello, World &amp; Co") == "helloworldco",
          raw_key("Hello, World &amp; Co"))


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


def quote_pieces_skips_a_piece_whose_words_are_mostly_fillers():
    name = "quote_pieces_skips_a_piece_whose_words_are_mostly_fillers"
    try:
        got = keys_of('# T\n\n> "um uh hmm the quick brown"\n')
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: three real words are under the four-word line once the fillers are not counted", got == [], got)


def quote_pieces_key_leaves_out_a_markdown_link_target():
    name = "quote_pieces_key_leaves_out_a_markdown_link_target"
    try:
        got = keys_of('# T\n\n> "see [the guide](https://example.com/g) for the whole start"\n')
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: the key holds the link text and not the address", got == ["seetheguideforthewholestart"], got)


def quote_pieces_gives_nothing_for_a_quote_inside_the_backlinks_block():
    name = "quote_pieces_gives_nothing_for_a_quote_inside_the_backlinks_block"
    try:
        got = keys_of('# T\n\nProse.\n\n<!-- BACKLINKS-AUTO START -->\n> "a quoted line the raw never held"\n<!-- BACKLINKS-AUTO END -->\n')
    except ImportError as exc:
        check(f"{name}: _entry_checks.quote_pieces exists", False, exc)
        return
    check(f"{name}: the auto-managed block is not the entry's own quote", got == [], got)


def check_quotes_finds_a_piece_in_a_transcription_written_with_an_entity():
    name = "check_quotes_finds_a_piece_in_a_transcription_written_with_an_entity"
    try:
        from _entry_checks import check_quotes
    except ImportError as exc:
        check(f"{name}: _entry_checks.check_quotes exists", False, exc)
        return
    raw = "# Slides\n\nOwn text here.\n\n## Transcribed from slide1.png by worker, 2026-01-01\n\nIt&#x27;s the best way to start\n"
    got = check_quotes('# T\n\n> "It\'s the best way to start"\n', raw)
    check(f"{name}: one warning, that the piece rests on a transcription of an image",
          len(got) == 1 and "transcription of an image" in got[0], got)


def check_quotes_searches_each_quote_block_from_the_start_of_the_raw():
    name = "check_quotes_searches_each_quote_block_from_the_start_of_the_raw"
    try:
        from _entry_checks import check_quotes
    except ImportError as exc:
        check(f"{name}: _entry_checks.check_quotes exists", False, exc)
        return
    raw = "alpha beta gamma delta\n\nLater: gamma delta epsilon zeta\n"
    body = '# T\n\n> "gamma delta epsilon zeta"\n\nProse between.\n\n> "alpha beta gamma delta"\n'
    got = check_quotes(body, raw)
    check(f"{name}: a second quote that sits earlier in the raw than the first is no out-of-order warning", got == [], got)


TESTS = (
    quote_pieces_skips_a_piece_whose_words_are_mostly_fillers,
    quote_pieces_key_leaves_out_a_markdown_link_target,
    quote_pieces_gives_nothing_for_a_quote_inside_the_backlinks_block,
    check_quotes_finds_a_piece_in_a_transcription_written_with_an_entity,
    check_quotes_searches_each_quote_block_from_the_start_of_the_raw,
    quote_pieces_gives_one_key_per_piece_between_ellipses,
    quote_pieces_takes_an_unquoted_block_whole_minus_its_attribution,
    quote_pieces_gives_nothing_for_a_body_with_no_quote_lines,
    quote_pieces_skips_a_block_under_four_words,
    raw_key_finds_a_curly_quoted_entity_piece_in_the_plain_raw,
    raw_key_lowercases_the_text_joining_its_words,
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
