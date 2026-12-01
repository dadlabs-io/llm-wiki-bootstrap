#!/usr/bin/env python3
"""Checks for task #255: one shared answer to "is this link clean?" (`_source_identity.link_problem`), called by every
writer that puts a link into a file. A link is clean and written as given, or refused with one plain sentence; nothing is
tidied. Never shipped.

    uv run python tests/scripts/test_link_problem.py    # exit 0 = every check passed

Every wiki-update run has a dead proxy: no check touches the network. Control characters are written as escapes here, never
as the invisible characters themselves.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from _source_identity import CONTROL_CHARS, UNREADABLE_LINK, link_problem  # noqa: E402

DEAD = "http://127.0.0.1:9"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

results: list[tuple[bool, str]] = []

# the sentence after the label, as the repo fetcher has always printed it
CONTROL_SENTENCE = "holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"
# the sentence wiki-update.py has always printed for a link on github.com it cannot read
UNREADABLE_SENTENCE = ("a link on github.com is written in a form this script cannot read as a repository link or a page. "
                       "Give the repository's own https://github.com/<owner>/<name> link, or the page's own https link.")
# one of each kind: a line break, a carriage return, a tab, a plain space, NUL, DEL, a C1 control, the two Unicode separators
BREAKS = ["\n", "\r", "\t", " ", "\x00", "\x7f", "\x85", "\u2028", "\u2029"]


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def none_empty_or_non_string_link_gives_none():
    for value in (None, "", 5, b"https://github.com/o/r", ["https://x.org"]):
        check(f"{value!r}: None, no exception", link_problem(value) is None)


def control_character_in_the_middle_or_at_either_end_gets_the_sentence_naming_the_label():
    for c in BREAKS:
        for where, link in (("middle", f"https://example.com/a{c}b"), ("first", f"{c}https://example.com/a"),
                            ("last", f"https://example.com/a{c}")):
            got = link_problem(link, "--source-url")
            check(f"U+{ord(c):04X} {where}: the sentence with the label", got == f"--source-url {CONTROL_SENTENCE}", got)
    check("no label given: the label is 'the link'", link_problem("https://example.com/a\n") == f"the link {CONTROL_SENTENCE}")


def control_chars_class_holds_every_code_point_a_line_split_breaks_on():
    held = [*range(0x00, 0x20), 0x7F, *range(0x80, 0xA0), 0x2028, 0x2029]
    for cp in range(0x3000):   # every character str.splitlines() breaks a line on is in the class
        if len(("a" + chr(cp) + "b").splitlines()) > 1:
            check(f"control_chars_class_holds_every_code_point_a_line_split_breaks_on: splitlines breaks on U+{cp:04X}, class holds it",
                  CONTROL_CHARS.search(chr(cp)) is not None)
    for cp in held:
        check(f"control_chars_class_holds_every_code_point_a_line_split_breaks_on: U+{cp:04X}", CONTROL_CHARS.search(chr(cp)) is not None)


def plain_space_in_a_web_link_gets_the_control_character_sentence():
    got = link_problem("https://example.com/a b", "--url")
    check("a web link with a space: the sentence", got == f"--url {CONTROL_SENTENCE}", got)


def file_link_with_a_space_is_clean_but_a_control_character_in_it_is_refused():
    check("file:///home/a b/x.pdf is clean", link_problem("file:///home/a b/x.pdf") is None)
    got = link_problem("file:///home/a b/x\u2028.pdf", "--source")
    check("the same with U+2028 in the path: the sentence", got == f"--source {CONTROL_SENTENCE}", got)
    got = link_problem("file:///home/a/x\n.pdf")
    check("a line break in a file link: the sentence", got == f"the link {CONTROL_SENTENCE}", got)


def backslash_in_a_github_link_gets_the_unreadable_sentence():
    for link in (r"https://github.com\o\r", r"github.com\o\r"):
        check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def github_link_with_the_wrong_slashes_after_its_scheme_gets_the_unreadable_sentence():
    for link in ("https:github.com/o/r", "https:/github.com/o/r", "https:///github.com/o/r/blob/main/x.md"):
        check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def github_link_with_a_leading_slash_without_a_scheme_gets_the_unreadable_sentence():
    link = "/github.com/o/r/blob/main/x.md"
    check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def github_link_with_an_upper_case_scheme_gets_the_unreadable_sentence():
    link = "HTTPS://github.com/o/r/blob/main/x.md"
    check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def github_link_with_a_dot_segment_gets_the_unreadable_sentence():
    for link in ("https://github.com/./o/r", "https://github.com/o/../r", "https://github.com/o/r/./"):
        check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def github_link_with_an_empty_segment_gets_the_unreadable_sentence():
    for link in ("https://github.com/o/r/blob//main/x.md", "https://github.com//o/r/blob/main/x.md", "https://github.com//",
                 "https://github.com/o/r//", "https://github.com/o/r//x", "https://github.com/orgs/x//"):
        check(f"{link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def mailto_address_at_github_gets_the_unreadable_sentence():
    check("mailto:x@github.com: unreadable", link_problem("mailto:x@github.com") == UNREADABLE_SENTENCE, link_problem("mailto:x@github.com"))


def unreadable_sentence_constant_is_the_text_wiki_update_always_printed():
    check("unreadable_sentence_constant_is_the_text_wiki_update_always_printed: UNREADABLE_LINK equals the old sentence",UNREADABLE_LINK == UNREADABLE_SENTENCE, UNREADABLE_LINK)
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", "https:github.com/o/r")
    check("unreadable_sentence_constant_is_the_text_wiki_update_always_printed: wiki-update prints it after Refusing",
          f"Refusing: {UNREADABLE_LINK}" in p.stderr and p.returncode == 2, (p.returncode, p.stderr[-300:]))


def clean_links_give_none():
    for link in ("https://github.com/o/r/blob/main/x.md", "https://github.com/o/r/issues/", "https://github.com/o/r/",
                 "https://github.com/", "https://github.com", "https://github.com/orgs/x",
                 "https://www.github.com/o/r/blob/main/x.md", "https://example.com?ref=a@github.com//x",
                 "https://example.com#a@github.com//x", "https://gist.github.com/o/abc", "https://github.com.example.org/o/r",
                 "https://github.community/t5", "https://example.com/a?b=c", "git@github.com:o/r.git",
                 "https://github.com/o/r/compare/a...b", "https://github.com:443/o/r", "https://github.com./o/r",
                 "github.com/o/r", "//github.com/o/r", "https://github.com/o/r?tab=readme",
                 "https://user@github.com/o/r/blob/x", "https://github.com/o/r#readme"):
        check(f"{link}: clean", link_problem(link) is None, link_problem(link))


def drive_letter_path_is_not_a_github_link():
    for link in ("C:/github.com/x/y.md", "C:\\github.com\\x\\y.md"):
        check(f"{link}: None", link_problem(link) is None, link_problem(link))


def update(vault: Path, *args: str, cwd: Path | None = None):
    env = dict(os.environ, HTTPS_PROXY=DEAD, HTTP_PROXY=DEAD, https_proxy=DEAD, http_proxy=DEAD, NO_PROXY="", no_proxy="",
               PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--vault", str(vault), "--topic", "nb", *args,
                           "--direct", "--no-gate", "test", "--no-index", "--skip-integration"],
                          capture_output=True, text=True, encoding="utf-8", env=env, cwd=cwd, timeout=120)


def notebook(td: Path) -> Path:
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    return vault


def files_under(folder: Path) -> list[str]:
    return sorted(p.name for p in folder.rglob("*") if p.is_file()) if folder.is_dir() else []


def file_summary(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    summary = folder / "summary.md"
    summary.write_text("# Demo\n\nA summary of a page.\n", encoding="utf-8")
    return summary


def control_character_in_source_url_is_refused_writing_nothing():
    name = "control_character_in_source_url_is_refused_writing_nothing"
    for c in ("\u2028", "\n", "\x85", "\u2029"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", f"https://example.com/a{c}title: x")
            written = files_under(vault / "nb")
        check(f"{name}: U+{ord(c):04X}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, written))
        check(f"{name}: U+{ord(c):04X}: stderr says Refusing with the --source-url sentence",
              f"Refusing: --source-url {CONTROL_SENTENCE}" in p.stderr, p.stderr[-300:])


def odd_github_source_url_is_refused_with_the_unreadable_sentence_printing_no_link_text():
    name = "odd_github_source_url_is_refused_with_the_unreadable_sentence_printing_no_link_text"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", "https:github.com/zowner/zrepo")
        written = files_under(vault / "nb")
    out = p.stdout + p.stderr
    check(f"{name}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, written))
    check(f"{name}: the unreadable sentence, printed once as it always was", f"Refusing: {UNREADABLE_SENTENCE}" in p.stderr, p.stderr[-300:])
    rest = out.replace(UNREADABLE_SENTENCE, "")
    check(f"{name}: the sentence is printed once", out.count(UNREADABLE_SENTENCE) == 1, out[-300:])
    check(f"{name}: nothing but the sentence names the link, a command or a traceback",
          "github" not in rest and "zowner" not in out and "zrepo" not in out and "wiki-fetch-repo" not in out and "Traceback" not in out,
          out[-300:])


def source_that_is_no_file_with_a_space_or_control_character_is_refused_writing_nothing():
    name = "source_that_is_no_file_with_a_space_or_control_character_is_refused_writing_nothing"
    for source in ("no such file.md", "no-such-file\u2028.md"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = update(vault, "--source", source, cwd=Path(td))
            written = files_under(vault / "nb")
        check(f"{name}: {source!r}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, written))
        check(f"{name}: {source!r}: stderr says Refusing with the --source sentence", f"Refusing: --source {CONTROL_SENTENCE}" in p.stderr,
              p.stderr[-300:])


def web_link_with_a_space_as_source_url_is_refused_writing_nothing():
    name = "web_link_with_a_space_as_source_url_is_refused_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", "https://example.com/a b")
        written = files_under(vault / "nb")
    check(f"{name}: exit 2 and nothing written", p.returncode == 2 and written == [], (p.returncode, written))
    check(f"{name}: stderr says Refusing with the --source-url sentence", f"Refusing: --source-url {CONTROL_SENTENCE}" in p.stderr, p.stderr[-300:])


def clean_page_link_is_filed_exactly_as_given():
    name = "clean_page_link_is_filed_exactly_as_given"
    link = "https://example.com/page?x=1&y=2"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", link)
        entries = [e for e in (vault / "nb" / "wiki").glob("*.md")]
        text = entries[0].read_text(encoding="utf-8") if entries else ""
    check(f"{name}: exit 0 and one entry", p.returncode == 0 and len(entries) == 1, (p.returncode, p.stderr[-300:]))
    check(f"{name}: the entry's source_url line is the link as given", f"source_url: {link}\n" in text, text[:300])


def existing_local_source_file_whose_path_the_rule_would_refuse_is_filed_not_refused():
    name = "existing_local_source_file_whose_path_the_rule_would_refuse_is_filed_not_refused"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        summary = file_summary(Path(td) / "a b" / "github.com" / "o")
        p = update(vault, "--source", str(summary), "--source-url", "https://example.com/local-file")
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: the rule would refuse this path as a link", link_problem(str(summary)) is not None, str(summary))
    check(f"{name}: exit 0 and an entry, no refusal", p.returncode == 0 and written == ["summary.md"] and "Refusing" not in p.stderr,
          (p.returncode, p.stderr[-300:], written))


def link_matching_an_existing_entry_still_prints_the_dedup_skip():
    name = "link_matching_an_existing_entry_still_prints_the_dedup_skip"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        summary = file_summary(Path(td) / "src")
        first = update(vault, "--source", str(summary), "--source-url", "https://example.com/known")
        second = update(vault, "--source", str(file_summary(Path(td) / "other")), "--source-url", "https://example.com/known\n")
    check(f"{name}: the first filing worked", first.returncode == 0, (first.returncode, first.stderr[-300:]))
    check(f"{name}: a repeat with a trailing line break prints the dedup skip, exit 0",
          second.returncode == 0 and "Skip (dedup)" in second.stdout and "Refusing" not in second.stderr,
          (second.returncode, second.stdout[-300:], second.stderr[-300:]))


def empty_source_url_is_filed_as_without_one():
    name = "empty_source_url_is_filed_as_without_one"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", "")
        written = files_under(vault / "nb" / "wiki")
        text = (vault / "nb" / "wiki" / "summary.md").read_text(encoding="utf-8") if written == ["summary.md"] else ""
    check(f"{name}: the entry's source_url is the local file's, as with no --source-url", "source_url: file://" in text, text[:300])
    check(f"{name}: exit 0, an entry, no refusal", p.returncode == 0 and written == ["summary.md"] and "Refusing" not in p.stderr,
          (p.returncode, p.stderr[-300:], written))


def repo_fetcher_refusal_for_a_control_character_equals_the_old_literal():
    name = "repo_fetcher_refusal_for_a_control_character_equals_the_old_literal"
    old = "ERROR: the URL holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"
    for c in ("\u2028", "\n", "\x85"):
        with tempfile.TemporaryDirectory() as td:
            vault = notebook(Path(td))
            p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--topic", "nb", "--vault", str(vault),
                                "--url", f"https://github.com/o/r{c}x"], capture_output=True, text=True, encoding="utf-8",
                               env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=120)
            written = files_under(vault / "nb")
        check(f"{name}: U+{ord(c):04X}: exit 2, nothing written", p.returncode == 2 and written == [], (p.returncode, written))
        check(f"{name}: U+{ord(c):04X}: stderr is exactly the old sentence", p.stderr.strip() == old, p.stderr[-300:])


def host_that_only_starts_with_github_com_is_no_github_link():
    for link in ("https://github.com.example.org/a//b", "https://github.community//x", "https://github.company/a/./b"):
        check(f"host_that_only_starts_with_github_com_is_no_github_link: {link}: clean", link_problem(link) is None, link_problem(link))


def colon_then_slash_after_the_github_host_gets_the_unreadable_sentence():
    link = "git@github.com:/o/r.git"
    check(f"colon_then_slash_after_the_github_host_gets_the_unreadable_sentence: {link}: unreadable",
          link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def double_slash_repo_link_prints_the_unreadable_sentence_exactly_as_before():
    name = "double_slash_repo_link_prints_the_unreadable_sentence_exactly_as_before"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", "https://github.com//zowner/zrepo")
        written = files_under(vault / "nb")
    check(f"{name}: exit 2, nothing written", p.returncode == 2 and written == [], (p.returncode, written))
    check(f"{name}: stderr has Refusing and the old sentence", f"Refusing: {UNREADABLE_SENTENCE}" in p.stderr, p.stderr[-300:])


def github_owner_colon_name_link_gets_the_unreadable_sentence():
    for link in ("https://github.com/o:r", "github.com/o:r"):
        check(f"github_owner_colon_name_link_gets_the_unreadable_sentence: {link}: unreadable", link_problem(link) == UNREADABLE_SENTENCE, link_problem(link))


def known_github_page_links_stay_clean_beside_the_pair_rule():
    for link in ("https://github.com/o/r", "https://github.com/o/r.git", "https://github.com/someone",
                 "https://github.com/orgs/o/people", "https://github.com/o/r/pull/5", "git@github.com:o/r.git"):
        check(f"known_github_page_links_stay_clean_beside_the_pair_rule: {link}: clean", link_problem(link) is None, link_problem(link))


def odd_two_segment_github_link_matching_an_existing_entry_prints_the_dedup_skip():
    name = "odd_two_segment_github_link_matching_an_existing_entry_prints_the_dedup_skip"
    link = "https://github.com//zowner/zrepo"
    with tempfile.TemporaryDirectory() as td:
        vault = notebook(Path(td))
        (vault / "nb" / "wiki" / "known.md").write_text(f"---\ntitle: Known\nsource_url: {link}\n---\n\n# Known\n", encoding="utf-8")
        p = update(vault, "--source", str(file_summary(Path(td) / "src")), "--source-url", link)
        written = files_under(vault / "nb" / "wiki")
    check(f"{name}: exit 0 with the dedup skip, no refusal, nothing new written",
          p.returncode == 0 and "Skip (dedup)" in p.stdout and "Refusing" not in p.stderr and written == ["known.md"],
          (p.returncode, p.stdout[-200:], p.stderr[-200:], written))


def link_refusal_of_a_source_holding_a_null_character_gets_the_sentence_instead_of_raising():
    import importlib.util
    name = "link_refusal_of_a_source_holding_a_null_character_gets_the_sentence_instead_of_raising"
    spec = importlib.util.spec_from_file_location("wiki_update_link_refusal", SCRIPTS / "wiki-update.py")
    wu = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wu)
    got = wu.link_refusal("a" + chr(0) + "b", None)
    check(f"{name}: the --source sentence", got == f"--source {CONTROL_SENTENCE}", got)
    home_vars = ("USERPROFILE", "HOME", "HOMEDRIVE", "HOMEPATH")
    saved = {k: os.environ.pop(k) for k in home_vars if k in os.environ}   # no home folder: `~` cannot be expanded
    try:
        for odd_name in ("https://x.org/a?b<c>|d*", "~/x.md", "~nosuchuser/x.md", "C:/no/such/" + chr(0) + "file"):
            try:
                wu.link_refusal(odd_name, None)
                raised = None
            except Exception as e:  # the point of the test: asking whether a --source is a file never raises
                raised = repr(e)
            check(f"{name}: {odd_name!r} does not raise", raised is None, raised)
    finally:
        os.environ.update(saved)


TESTS = (
    none_empty_or_non_string_link_gives_none,
    control_character_in_the_middle_or_at_either_end_gets_the_sentence_naming_the_label,
    control_chars_class_holds_every_code_point_a_line_split_breaks_on,
    plain_space_in_a_web_link_gets_the_control_character_sentence,
    file_link_with_a_space_is_clean_but_a_control_character_in_it_is_refused,
    backslash_in_a_github_link_gets_the_unreadable_sentence,
    github_link_with_the_wrong_slashes_after_its_scheme_gets_the_unreadable_sentence,
    github_link_with_an_upper_case_scheme_gets_the_unreadable_sentence,
    github_link_with_a_dot_segment_gets_the_unreadable_sentence,
    github_link_with_an_empty_segment_gets_the_unreadable_sentence,
    mailto_address_at_github_gets_the_unreadable_sentence,
    unreadable_sentence_constant_is_the_text_wiki_update_always_printed,
    clean_links_give_none,
    drive_letter_path_is_not_a_github_link,
    control_character_in_source_url_is_refused_writing_nothing,
    odd_github_source_url_is_refused_with_the_unreadable_sentence_printing_no_link_text,
    source_that_is_no_file_with_a_space_or_control_character_is_refused_writing_nothing,
    web_link_with_a_space_as_source_url_is_refused_writing_nothing,
    clean_page_link_is_filed_exactly_as_given,
    existing_local_source_file_whose_path_the_rule_would_refuse_is_filed_not_refused,
    link_matching_an_existing_entry_still_prints_the_dedup_skip,
    empty_source_url_is_filed_as_without_one,
    repo_fetcher_refusal_for_a_control_character_equals_the_old_literal,
    github_link_with_a_leading_slash_without_a_scheme_gets_the_unreadable_sentence,
    host_that_only_starts_with_github_com_is_no_github_link,
    colon_then_slash_after_the_github_host_gets_the_unreadable_sentence,
    double_slash_repo_link_prints_the_unreadable_sentence_exactly_as_before,
    github_owner_colon_name_link_gets_the_unreadable_sentence,
    known_github_page_links_stay_clean_beside_the_pair_rule,
    odd_two_segment_github_link_matching_an_existing_entry_prints_the_dedup_skip,
    link_refusal_of_a_source_holding_a_null_character_gets_the_sentence_instead_of_raising,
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
