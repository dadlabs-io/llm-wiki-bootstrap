#!/usr/bin/env python3
"""Checks for task #244 step 5: the trim of a repo raw after filing keeps what the entry rests on and links the rest.
Never shipped.

    uv run python tests/scripts/test_repo_raw.py    # exit 0 = every check passed

`trim_repo_raw(raw, entry_text, keep)` (scripts/_repo_raw.py) cuts a raw made by wiki-fetch-repo.py down to the README,
every doc file the entry names or `>`-quotes, the files the writer marks and the header, and turns every other file,
code included, into one permanent link at the commit. Each raw below is made by the real fetcher from a local git repo.
"""
from __future__ import annotations

import contextlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
URL = "https://github.com/example/demo-code"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def make_raw(td: Path, files: dict) -> tuple[Path, str]:
    """Run the real fetcher on a local git repo holding `files`: (the raw's path, the commit)."""
    repo = td / "demo-code"
    for rel, text in files.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    nohooks = td / "nohooks"
    nohooks.mkdir()

    def git(*a):
        return subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", *a], capture_output=True,
                              text=True, encoding="utf-8")

    git("init", "-q")
    git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    commit = git("rev-parse", "HEAD").stdout.strip()
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb", "--url", URL,
                    "--clone-from", str(repo), "--ingested-by", "test"], capture_output=True, text=True, encoding="utf-8",
                   timeout=180, check=True)
    return next((vault / "nb" / "raw").glob("*.md")), commit


def trim(raw: Path, entry: str, keep: list[str], *, wiki: Path | None = None, cited: str | None = None):
    """(the function's result, what it printed). The entry is a file `current.md` in the notebook's wiki/ that cites the
    raw by `raw_path:`, as an entry does once it is filed; `wiki` and `cited` change where it sits and what it cites."""
    from _repo_raw import trim_repo_raw
    wiki = wiki or (raw.parent.parent if raw.parent.name == "raw" else raw.parent) / "wiki"
    wiki.mkdir(parents=True, exist_ok=True)
    current = wiki / "current.md"
    current.write_text(f"---\ntitle: current\nraw_path: {cited or 'raw/' + raw.name}\n---\n\n{entry}", encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        got = trim_repo_raw(raw, entry, keep, current)
    return got, out.getvalue()


def body_head(text: str) -> str:
    """The header and size summary: after the frontmatter, before the first section."""
    return text.split("\n---\n", 1)[1].split("\n## File: ", 1)[0]


# Filtered on purpose: it skips the decoy line `## File: not-a-file.md` the fixture README holds, so a test compares real
# sections only. The test that keeps the decoy line in the README reads the heading lines unfiltered.
def sections(text: str) -> list[str]:
    return [l for l in text.splitlines() if l.startswith(("## File: ", "## Code: ")) and l != "## File: not-a-file.md"]


FILES_A = {
    "README.md": "# Demo\n\nA demo.\n\n## File: not-a-file.md\n\nlooks like a section\n",
    "docs/guide.md": "# Guide\n\nIt's the best way to start the pack.\n",
    "docs/other.md": "# Other\n\nOther notes.\n",
    "docs/my guide.md": "# Spaced\n\nA spaced name.\n",
    "CHANGELOG.md": "## 1.0\n\nFirst release.\n",
    "src/app.py": "def main():\n    return 'the quick brown fox jumps'\n",
    "src/big.py": "def big():\n    pass\n",
}


def trimmed_files_a() -> tuple[str, str, tuple[int, int] | None, str]:
    """FILES_A through the real fetcher, then trimmed for an entry that names docs/guide.md and `>`-quotes src/app.py, with
    CHANGELOG.md and src/big.py marked: (the raw before, the raw after, the result, the commit)."""
    entry = '# T\n\nSee docs/guide.md for the start.\n\n> "the quick brown fox jumps"\n'
    with tempfile.TemporaryDirectory() as td:
        raw, commit = make_raw(Path(td), FILES_A)
        before = raw.read_text(encoding="utf-8")
        got, _ = trim(raw, entry, ["CHANGELOG.md", "src/big.py"])
        after = raw.read_text(encoding="utf-8")
    return before, after, got, commit


def trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest():
    name = "trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest"
    try:
        _before, after, got, _commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    check(f"{name}: kept 4 sections, linked 3", got == (4, 3), got)
    check(f"{name}: the README, the named doc and the two marked files are whole",
          sections(after) == ["## File: README.md", "## File: CHANGELOG.md", "## File: docs/guide.md", "## Code: src/big.py"]
          and "best way to start the pack" in after and "First release." in after and "def big():" in after, sections(after))


def trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme():
    name = "trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme"
    try:
        _before, after, _got, _commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    check(f"{name}: the README keeps a line that only looks like a section heading, in the README",
          "\n## File: README.md\n\n# Demo\n\nA demo.\n\n## File: not-a-file.md\n\nlooks like a section" in after, after[-900:])


def trim_drops_the_unnamed_docs_plus_the_quoted_code_file():
    name = "trim_drops_the_unnamed_docs_plus_the_quoted_code_file"
    try:
        _before, after, _got, _commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    check(f"{name}: the other doc and the quoted code file are gone (a code quote keeps nothing)",
          "Other notes." not in after and "the quick brown fox" not in after and "A spaced name." not in after, after[-900:])


def trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted():
    name = "trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted"
    try:
        _before, after, _got, commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    base = f"https://github.com/example/demo-code/blob/{commit}"
    check(f"{name}: each is one permanent link line under Not kept, a space URL-quoted",
          f"## Not kept (permanent links at {commit[:12]})" in after and f"- docs/other.md — {base}/docs/other.md (" in after
          and f"- docs/my guide.md — {base}/docs/my%20guide.md (" in after
          and f"- src/app.py — {base}/src/app.py (" in after, after[-700:])


def trim_leaves_the_header_size_summary_url_plus_commit_byte_identical():
    name = "trim_leaves_the_header_size_summary_url_plus_commit_byte_identical"
    try:
        before, after, _got, commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    check(f"{name}: header, size summary, URL and commit are byte-identical", body_head(after) == body_head(before)
          and f"source_url: {URL}\n" in after and f"commit: {commit}\n" in after, body_head(after)[:200])


def trim_adds_trimmed_plus_kept_files_to_the_frontmatter():
    name = "trim_adds_trimmed_plus_kept_files_to_the_frontmatter"
    try:
        _before, after, _got, _commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    check(f"{name}: trimmed: and kept_files: are in the frontmatter",
          "\ntrimmed: " in after.split("\n---\n")[0] and "\nkept_files: 4" in after.split("\n---\n")[0], after[:500])


def trim_keeps_a_doc_section_that_a_curly_quoted_entity_quote_maps_to():
    name = "trim_keeps_a_doc_section_that_a_curly_quoted_entity_quote_maps_to"
    entry = "# T\n\n> “It&#x27;s the best way to start”\n"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        try:
            got, _ = trim(raw, entry, [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: docs/guide.md stays beside the README, the rest is linked",
          sections(after) == ["## File: README.md", "## File: docs/guide.md"] and got == (2, 5), (got, sections(after)))


def trim_path_match_is_word_bounded_so_a_root_guide_is_linked_for_docs_guide():
    name = "trim_path_match_is_word_bounded_so_a_root_guide_is_linked_for_docs_guide"
    files = {"README.md": "# Demo\n", "guide.md": "# Root guide\n\nThe root guide text.\n",
             "docs/guide.md": "# Docs guide\n\nThe docs guide text.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            trim(raw, "# T\n\nSee docs/guide.md for details.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: docs/guide.md is kept and guide.md is a link line",
          sections(after) == ["## File: README.md", "## File: docs/guide.md"] and "- guide.md — https://github.com" in after
          and "The root guide text." not in after, sections(after))


def trim_of_a_repo_with_no_readme_keeps_the_quoted_doc_plus_the_no_readme_line():
    name = "trim_of_a_repo_with_no_readme_keeps_the_quoted_doc_plus_the_no_readme_line"
    files = {"docs/guide.md": "# Guide\n\nInstall the pack, then run the first skill.\n", "src/app.py": "x = 1\n",
             "src/lib.py": "y = 2\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\n> Install the pack, then run the first skill.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the quoted doc is the one section, the rest are links, the header still says no README",
          sections(after) == ["## File: docs/guide.md"] and got == (1, 2) and "No README in this repository." in after
          and "- src/app.py — https://github.com" in after, (got, sections(after)))


def trim_of_a_docs_only_repo_keeps_named_docs_plus_the_no_code_line():
    name = "trim_of_a_docs_only_repo_keeps_named_docs_plus_the_no_code_line"
    files = {"README.md": "# Docs\n", "docs/guide.md": "# Guide\n\nRead it.\n", "docs/other.md": "# Other\n\nMore.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\nThe guide is docs/guide.md.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the README and the named doc are kept (a path before a full stop counts), the other doc is a link",
          sections(after) == ["## File: README.md", "## File: docs/guide.md"] and got == (2, 1), (got, sections(after)))
    check(f"{name}: the size summary's no-code line is intact",
          "No code files were found: the repository holds only documents." in after, after[:900])


def trim_leaves_a_raw_without_github_repo_type_untouched_with_the_reason_printed():
    name = "trim_leaves_a_raw_without_github_repo_type_untouched_with_the_reason_printed"
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "page.md"
        raw.write_text(f"---\nsource_url: {URL}\n---\n\n# Page\n\n## File: a.md\n\ntext\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: nothing is trimmed, the file is byte-identical, the reason names github-repo",
              got is None and raw.read_bytes() == before and "github-repo" in printed, (got, printed))


def trim_twice_leaves_the_second_call_untouched():
    name = "trim_twice_leaves_the_second_call_untouched"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        try:
            first, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        once = raw.read_bytes()
        second, printed = trim(raw, "# T\n\nSee docs/guide.md.\n", ["src/big.py"])
        check(f"{name}: the second call changes nothing and says the raw is already trimmed",
              first is not None and second is None and raw.read_bytes() == once and "trimmed" in printed, (first, second, printed))


def trim_leaves_a_raw_another_entry_cites_untouched():
    name = "trim_leaves_a_raw_another_entry_cites_untouched"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        wiki = raw.parent.parent / "wiki"
        (wiki / "b.md").write_text(f"---\ntitle: b\nraw_path: raw/{raw.name}\n---\n\n# b\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: another entry cites the raw beside the current one, so it is untouched and the reason says so",
              got is None and raw.read_bytes() == before and "cites" in printed, (got, printed))


def trim_leaves_a_raw_outside_a_raw_folder_untouched_with_the_reason_printed():
    name = "trim_leaves_a_raw_outside_a_raw_folder_untouched_with_the_reason_printed"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        topic = raw.parent.parent
        loose = topic / "notes" / raw.name
        loose.parent.mkdir()
        raw.rename(loose)
        (topic / "wiki" / "b.md").write_text(f"---\ntitle: b\nraw_path: notes/{raw.name}\n---\n\n# b\n", encoding="utf-8")
        before = loose.read_bytes()
        try:
            got, printed = trim(loose, "# T\n", [], wiki=topic / "wiki")
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: another entry cites it, the folder is not raw/, so it is untouched and the reason names raw/",
              got is None and loose.read_bytes() == before and "raw/ folder" in printed, (got, printed))


def trim_leaves_a_raw_untouched_when_the_current_entry_does_not_cite_it():
    name = "trim_leaves_a_raw_untouched_when_the_current_entry_does_not_cite_it"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        (raw.parent.parent / "wiki" / "b.md").write_text(f"---\ntitle: b\nraw_path: raw/{raw.name}\n---\n\n# b\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n", [], cited="raw/another.md")
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: the current entry cites another raw, so it is untouched and the reason says it does not cite it",
              got is None and raw.read_bytes() == before and "does not cite" in printed, (got, printed))


def trim_leaves_a_raw_untouched_when_the_entry_is_of_another_topic():
    name = "trim_leaves_a_raw_untouched_when_the_entry_is_of_another_topic"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n", [], wiki=raw.parent.parent.parent / "other" / "wiki", cited=str(raw))
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: an entry of topic other cites this topic's raw by its full path, so it is untouched with the reason",
              got is None and raw.read_bytes() == before and "does not cite" in printed, (got, printed))


def trim_with_a_keep_path_that_is_no_section_raises_value_error_writing_nothing():
    name = "trim_with_a_keep_path_that_is_no_section_raises_value_error_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        before = raw.read_bytes()
        try:
            trim(raw, "# T\n", ["nope.py"])
            raised = False
        except ValueError:
            raised = True
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: ValueError, and the raw is byte-identical", raised and raw.read_bytes() == before, raised)


def trim_does_not_keep_a_code_file_the_entry_names_without_quoting():
    name = "trim_does_not_keep_a_code_file_the_entry_names_without_quoting"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        try:
            trim(raw, "# T\n\nThe code lives in src/app.py and src/big.py.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: no code section is kept, both are link lines",
          not any(s.startswith("## Code: ") for s in sections(after)) and "- src/app.py — https://github.com" in after
          and "- src/big.py — https://github.com" in after, sections(after))


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


def trim_does_not_treat_a_code_section_named_readme_as_the_readme():
    name = "trim_does_not_treat_a_code_section_named_readme_as_the_readme"
    # readme.py is the larger of two code files in the same tier, so it is the first section of the raw
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), {"readme.py": "print('readme')\n" + "# padding\n" * 20, "src/lib.py": "x = 1\n"})
        try:
            got, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: a repo with code only keeps no section, both files are links", sections(after) == [] and got == (0, 2),
          (got, sections(after)))


def trim_keeps_only_the_first_root_readme_file():
    name = "trim_keeps_only_the_first_root_readme_file"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), {"README.md": "# Main\n\nThe main readme.\n", "README.rst": "Second\n======\n\nThe second readme.\n"})
        try:
            got, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: README.md is kept, README.rst is one link line", sections(after) == ["## File: README.md"] and got == (1, 1)
          and "- README.rst — https://github.com" in after, (got, sections(after)))


def trim_links_a_first_doc_whose_folder_name_starts_with_readme():
    name = "trim_links_a_first_doc_whose_folder_name_starts_with_readme"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), {"readme-docs/guide.md": "# Docs\n\nNot the README.\n", "src/app.py": "x = 1\n"})
        try:
            got, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: only a file in the root can be the README, so this one is a link", sections(after) == [] and got == (0, 2),
          (got, sections(after)))


def trim_of_a_repo_with_no_readme_links_its_first_doc_when_the_entry_names_nothing():
    name = "trim_of_a_repo_with_no_readme_links_its_first_doc_when_the_entry_names_nothing"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), {"guide.md": "# Guide\n\nInstall it.\n", "src/app.py": "x = 1\n"})
        try:
            got, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the first doc is no README, so it is a link", sections(after) == [] and got == (0, 2), (got, sections(after)))


def trim_keeps_a_doc_whose_path_holds_a_plus_sign_when_the_entry_names_it():
    name = "trim_keeps_a_doc_whose_path_holds_a_plus_sign_when_the_entry_names_it"
    files = {"README.md": "# Demo\n", "docs/a+b.md": "# Plus\n\nA plus path.\n", "docs/other.md": "# Other\n\nOther notes.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\nSee docs/a+b.md for it.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the path is matched as written, not as a pattern", sections(after) == ["## File: README.md", "## File: docs/a+b.md"]
          and got == (2, 1), (got, sections(after)))


def trim_does_not_name_a_doc_by_a_longer_path_that_starts_with_it():
    name = "trim_does_not_name_a_doc_by_a_longer_path_that_starts_with_it"
    files = {"README.md": "# Demo\n", "docs/guide.md": "# Guide\n\nThe guide text.\n", "docs/other.md": "# Other\n\nOther notes.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\nSee docs/guide.md.bak and docs/guide.mdx for old copies.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: docs/guide.md is not named by docs/guide.md.bak or docs/guide.mdx, so it is a link",
          sections(after) == ["## File: README.md"] and got == (1, 2), (got, sections(after)))


def trim_writes_no_not_kept_section_when_every_file_is_kept():
    name = "trim_writes_no_not_kept_section_when_every_file_is_kept"
    files = {"README.md": "# Demo\n", "docs/guide.md": "# Guide\n\nThe guide text.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\nSee docs/guide.md.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: both files kept, nothing linked, no Not kept heading", got == (2, 0) and "## Not kept" not in after, (got, after[-300:]))


def trim_keeps_the_docs_of_every_quote_of_the_entry_not_only_the_first():
    name = "trim_keeps_the_docs_of_every_quote_of_the_entry_not_only_the_first"
    files = {"README.md": "# Demo\n", "docs/a.md": "# A\n\nAlpha beta gamma delta epsilon.\n",
             "docs/b.md": "# B\n\nOmega psi chi phi upsilon.\n", "docs/c.md": "# C\n\nUnrelated text here.\n"}
    entry = "# T\n\n> Alpha beta gamma delta epsilon\n\nSome prose between the quotes.\n\n> Omega psi chi phi upsilon\n"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, entry, [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the docs of both quotes are kept, the third doc is a link",
          sections(after) == ["## File: README.md", "## File: docs/a.md", "## File: docs/b.md"] and got == (3, 1),
          (got, sections(after)))


# ── a heading line inside a section's text can never be taken as a later section's heading ──


def trim_leaves_a_raw_untouched_when_a_readme_holds_a_later_files_heading_line():
    name = "trim_leaves_a_raw_untouched_when_a_readme_holds_a_later_files_heading_line"
    files = {"README.md": "# Demo\n\nThe raw format has lines like:\n\n## File: docs/guide.md\n\nand then the text.\n",
             "docs/guide.md": "# Guide\n\nThe guide text.\n", "docs/other.md": "# Other\n\nOther notes.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n\nSee docs/guide.md for the start.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: the heading line occurs twice, so the split is ambiguous: nothing is trimmed, the file is "
              "byte-identical and the reason names the ambiguity and the path",
              got is None and raw.read_bytes() == before and "ambiguous" in printed and "docs/guide.md" in printed, (got, printed))


def trim_leaves_a_raw_untouched_when_a_file_holds_its_own_heading_line():
    name = "trim_leaves_a_raw_untouched_when_a_file_holds_its_own_heading_line"
    files = {"README.md": "# Demo\n", "docs/guide.md": "# Guide\n\n## File: docs/guide.md\n\nA guide quoting itself.\n",
             "docs/other.md": "# Other\n\nOther notes.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n\nSee docs/guide.md for the start.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: taking the last occurrence would cut the guide in two, so the raw is left untouched with the reason",
              got is None and raw.read_bytes() == before and "ambiguous" in printed, (got, printed))


def trim_keeps_a_readme_whole_that_quotes_a_code_file_list_when_the_repo_has_no_code():
    name = "trim_keeps_a_readme_whole_that_quotes_a_code_file_list_when_the_repo_has_no_code"
    files = {"README.md": "# Demo\n\nThe raw lists code like:\n\nCode files, in the order below:\n\n- `x`\n\n## Code: x\n\nEnd of readme.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the header has no code list, so a list quoted in the README is not read as one: the README is whole, "
          "nothing is linked", got == (1, 0) and "End of readme." in after and "## Not kept" not in after, (got, after[-300:]))


def trim_splits_a_raw_whose_readme_holds_the_heading_line_of_a_file_after_the_next_one():
    name = "trim_splits_a_raw_whose_readme_holds_the_heading_line_of_a_file_after_the_next_one"
    files = {"README.md": "# Demo\n\nThe format:\n\n## File: docs/other.md\n\nEnd of readme.\n",
             "docs/guide.md": "# Guide\n\nThe guide text.\n", "docs/other.md": "# Other\n\nOther notes.\n"}
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, "# T\n\nSee docs/guide.md and docs/other.md.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the README line sits before the guide's heading, so the guide's and the other file's own headings are "
          "the only ones after it: all three sections are whole",
          got == (3, 0) and "End of readme.\n\n## File: docs/guide.md\n\n# Guide\n\nThe guide text.\n\n## File: docs/other.md\n\n# Other\n\nOther notes."
          in after, (got, after[-400:]))


def trim_raises_value_error_for_a_raw_whose_sections_are_not_in_the_listed_order():
    name = "trim_raises_value_error_for_a_raw_whose_sections_are_not_in_the_listed_order"
    with tempfile.TemporaryDirectory() as td:
        raw_dir = Path(td) / "nb" / "raw"
        raw_dir.mkdir(parents=True)
        raw = raw_dir / "r.md"
        raw.write_text("---\ntype: github-repo\nrepo: example/demo-code\ncommit: abc\n---\n# t\n\nFiles, in the order below:\n\n"
                       "- `a.md`\n- `b.md`\n\n## Size summary\n\nNo code files were found: the repository holds only documents.\n\n"
                       "## File: b.md\n\nB text.\n\n## File: a.md\n\nA text.\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            trim(raw, "# T\n", [])
            raised = False
        except ValueError:
            raised = True
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: a heading found only before the previous one is not a section after it, and nothing is written",
              raised and raw.read_bytes() == before, raised)


# ── test gaps, what counts as a repo raw, a header list cut short ──


def trim_leaves_a_raw_a_staged_entry_cites_untouched():
    name = "trim_leaves_a_raw_a_staged_entry_cites_untouched"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        staged = raw.parent.parent / "_inbox" / "proposed"
        staged.mkdir(parents=True)
        (staged / "waiting.md").write_text(f"---\ntitle: waiting\nraw_path: raw/{raw.name}\n---\n\n# waiting\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: a staged entry cites the raw beside the current one, so it is untouched and the reason names it",
              got is None and raw.read_bytes() == before and "another entry cites" in printed and "waiting.md" in printed,
              (got, printed))


def trim_keeps_the_readme_section_whole_up_to_the_next_kept_heading_its_decoy_heading_line_included():
    name = "trim_keeps_the_readme_section_whole_up_to_the_next_kept_heading_its_decoy_heading_line_included"
    try:
        _before, after, _got, _commit = trimmed_files_a()
    except ImportError as exc:
        check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
        return
    headings = [l for l in after.splitlines() if l.startswith(("## File: ", "## Code: "))]
    check(f"{name}: the heading lines of the raw, the README's own decoy line among them, in order",
          headings == ["## File: README.md", "## File: not-a-file.md", "## File: CHANGELOG.md", "## File: docs/guide.md",
                       "## Code: src/big.py"], headings)
    check(f"{name}: the README section runs whole from its heading to the next real one",
          "\n## File: README.md\n\n# Demo\n\nA demo.\n\n## File: not-a-file.md\n\nlooks like a section\n\n## File: CHANGELOG.md\n"
          in after, after[-900:])


def trim_keeps_a_doc_whose_raw_text_holds_an_entity_for_an_apostrophe_when_the_entry_quotes_it_plainly():
    name = "trim_keeps_a_doc_whose_raw_text_holds_an_entity_for_an_apostrophe_when_the_entry_quotes_it_plainly"
    files = {"README.md": "# Demo\n", "docs/guide.md": "# Guide\n\nIt&#x27;s the best way to start the pack.\n",
             "docs/other.md": "# Other\n\nOther notes.\n"}
    entry = "# T\n\n> \"It's the best way to start the pack\"\n"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), files)
        try:
            got, _ = trim(raw, entry, [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        after = raw.read_text(encoding="utf-8")
    check(f"{name}: the raw's entity and the entry's plain apostrophe are one key, so docs/guide.md stays and the other doc is linked",
          sections(after) == ["## File: README.md", "## File: docs/guide.md"] and got == (2, 1), (got, sections(after)))


def trim_leaves_a_raw_with_only_a_github_repo_type_line_untouched_with_the_reason_printed():
    name = "trim_leaves_a_raw_with_only_a_github_repo_type_line_untouched_with_the_reason_printed"
    with tempfile.TemporaryDirectory() as td:
        raw_dir = Path(td) / "nb" / "raw"
        raw_dir.mkdir(parents=True)
        raw = raw_dir / "r.md"
        # the fetcher also writes a `commit:` line and a `## Size summary`; a hand-made raw with the type line alone is no repo raw
        raw.write_text("---\ntype: github-repo\nrepo: example/demo-code\n---\n# t\n\nFiles, in the order below:\n\n"
                       "- `a.md`\n- `b.md`\n\n## File: a.md\n\nA text.\n\n## File: b.md\n\nB text.\n", encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n\nSee a.md.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: nothing is trimmed, the file is byte-identical, the reason names github-repo",
              got is None and raw.read_bytes() == before and "github-repo" in printed, (got, printed))


def trim_leaves_a_raw_untouched_when_its_header_lists_fewer_files_than_it_counts():
    name = "trim_leaves_a_raw_untouched_when_its_header_lists_fewer_files_than_it_counts"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        text = raw.read_text(encoding="utf-8")
        # a path holding a line break ends the header's list there: the list is cut short while its section heading stays
        cut = text.replace("- `docs/my guide.md`\n", "- `docs/my\nguide.md`\n")
        raw.write_text(cut, encoding="utf-8")
        before = raw.read_bytes()
        try:
            got, printed = trim(raw, "# T\n\nSee docs/guide.md.\n", [])
        except ImportError as exc:
            check(f"{name}: scripts/_repo_raw.trim_repo_raw exists", False, exc)
            return
        check(f"{name}: the break was made (the list is cut)", cut != text and "- `docs/my\nguide.md`\n" in cut)
        check(f"{name}: the header counts more files than it lists, so the raw is left whole with the reason named",
              got is None and raw.read_bytes() == before and "ambiguous" in printed, (got, printed))


def raw_repo_gives_the_repo_line_plus_the_source_url_repo_as_a_pair_never_a_sentence():
    name = "raw_repo_gives_the_repo_line_plus_the_source_url_repo_as_a_pair_never_a_sentence"
    from _repo_raw import raw_repo
    with tempfile.TemporaryDirectory() as td:
        raw, _commit = make_raw(Path(td), {"README.md": "# Demo\n"})
        same = raw_repo(raw)
        text = raw.read_text(encoding="utf-8")
        raw.write_text(text.replace("source_url: https://github.com/example/demo-code",
                                    "source_url: https://github.com/Other/Thing", 1), encoding="utf-8")
        differ = raw_repo(raw)
        plain = Path(td) / "plain.md"
        plain.write_text("# not a repo raw\n", encoding="utf-8")
        none = raw_repo(plain)
    check(f"{name}: a raw whose two lines agree gives the pair and the repo they agree on",
          tuple(same or ()) == ("example/demo-code", "example/demo-code") and getattr(same, "agreed", None) == "example/demo-code", same)
    check(f"{name}: a raw whose two lines differ gives each repo, lower case, and agrees on none",
          tuple(differ or ()) == ("example/demo-code", "other/thing") and getattr(differ, "agreed", "x") is None, differ)
    check(f"{name}: a file that is no repo raw gives None", none is None, none)


def repo_raw_helper_ships_with_the_scripts():
    import importlib.util
    spec = importlib.util.spec_from_file_location("install_tooling_for_repo_raw", SCRIPTS / "_install_tooling.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    check("repo_raw_helper_ships_with_the_scripts: the installer ships _repo_raw.py with the scripts",
          "_repo_raw.py" in mod.TOOLING_HELPER_SCRIPTS and "_repo_raw.py" in mod.SHARED_HELPER_SCRIPTS)


def raw_with_the_size_summary_heading_inside_a_line_or_followed_by_words_is_no_repo_raw():
    name = "raw_with_the_size_summary_heading_inside_a_line_or_followed_by_words_is_no_repo_raw"
    from _repo_raw import is_github_repo_raw
    head = "---\nsource_url: https://github.com/example/demo\ntype: github-repo\ncommit: abc\n---\n\n# Demo\n\n"
    with tempfile.TemporaryDirectory() as td:
        cases = {"inside a line": (head + "see the ## Size summary below\n", False),
                 "followed by words": (head + "## Size summary of the repo\n", False),
                 "as its own line": (head + "## Size summary\n", True)}
        for label, (text, want) in cases.items():
            f = Path(td) / "r.md"
            f.write_text(text, encoding="utf-8")
            check(f"{name}: the heading {label} gives {want}", is_github_repo_raw(f) is want, is_github_repo_raw(f))


def raw_marks_are_read_after_trimming_white_space_plus_an_empty_commit_is_no_mark():
    name = "raw_marks_are_read_after_trimming_white_space_plus_an_empty_commit_is_no_mark"
    from _repo_raw import is_github_repo_raw
    tail = "---\n\n# Demo\n\n## Size summary\n"
    cases = {"a type with a trailing space": ("source_url: https://github.com/example/demo\ntype: \"github-repo \"\ncommit: abc\n", True),
             "a commit of spaces only": ("source_url: https://github.com/example/demo\ntype: github-repo\ncommit: \"  \"\n", False),
             "an empty commit": ("source_url: https://github.com/example/demo\ntype: github-repo\ncommit:\n", False),
             "a commit missing": ("source_url: https://github.com/example/demo\ntype: github-repo\n", False)}
    with tempfile.TemporaryDirectory() as td:
        for label, (fm, want) in cases.items():
            f = Path(td) / "r.md"
            f.write_text("---\n" + fm + tail, encoding="utf-8")
            check(f"{name}: {label} gives {want}", is_github_repo_raw(f) is want, is_github_repo_raw(f))


def raw_naming_its_repo_in_one_line_agrees_on_it_while_a_raw_naming_none_agrees_on_none():
    name = "raw_naming_its_repo_in_one_line_agrees_on_it_while_a_raw_naming_none_agrees_on_none"
    from _repo_raw import RawRepo, raw_repo
    tail = "commit: abc\n---\n\n# Demo\n\n## Size summary\n"
    cases = {"the repo line only": ("repo: a/b\nsource_url: https://example.org/x\ntype: github-repo\n", "a/b"),
             "the source_url only": ("source_url: https://github.com/c/d\ntype: github-repo\n", "c/d"),
             "neither": ("source_url: https://example.org/x\ntype: github-repo\n", None)}
    with tempfile.TemporaryDirectory() as td:
        for label, (fm, want) in cases.items():
            f = Path(td) / "r.md"
            f.write_text("---\n" + fm + tail, encoding="utf-8")
            got = raw_repo(f)
            check(f"{name}: {label} agrees on {want!r}", got is not None and got.agreed == want, got)
    check(f"{name}: a pair with no repository at all agrees on None, not on an empty string", RawRepo("", "").agreed is None, RawRepo("", "").agreed)


def trim_leaves_a_raw_untouched_when_its_header_counts_code_files_other_than_it_lists():
    name = "trim_leaves_a_raw_untouched_when_its_header_counts_code_files_other_than_it_lists"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        text = raw.read_text(encoding="utf-8")
        cut = re.sub(r"\*\*Code\*\*: \d+", "**Code**: 99", text, count=1)
        raw.write_text(cut, encoding="utf-8")
        before = raw.read_bytes()
        got, printed = trim(raw, "# T\n\nSee docs/guide.md.\n", [])
        after = raw.read_bytes()
    check(f"{name}: the count was changed", cut != text)
    check(f"{name}: the raw is left whole with the reason named", got is None and after == before and "ambiguous" in printed, (got, printed))


def trim_leaves_a_raw_untouched_when_its_header_counts_fewer_files_than_it_lists():
    name = "trim_leaves_a_raw_untouched_when_its_header_counts_fewer_files_than_it_lists"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        text = raw.read_text(encoding="utf-8")
        cut = re.sub(r"\*\*Files\*\*: \d+", "**Files**: 1", text, count=1)
        raw.write_text(cut, encoding="utf-8")
        before = raw.read_bytes()
        got, printed = trim(raw, "# T\n\nSee docs/guide.md.\n", [])
        after = raw.read_bytes()
    check(f"{name}: the count was changed", cut != text)
    check(f"{name}: the raw is left whole with the reason named", got is None and after == before and "ambiguous" in printed, (got, printed))


def trim_reads_the_file_count_from_the_header_only_never_from_a_readme_line():
    name = "trim_reads_the_file_count_from_the_header_only_never_from_a_readme_line"
    with tempfile.TemporaryDirectory() as td:
        raw, _ = make_raw(Path(td), FILES_A)
        text = raw.read_text(encoding="utf-8")
        # the header's own count is gone; the README holds a line that looks like one
        edited = text.replace("**Files**:", "**Fi-les**:", 1).replace("\n## File: README.md\n\n", "\n## File: README.md\n\n**Files**: 9\n\n", 1)
        raw.write_text(edited, encoding="utf-8")
        got, printed = trim(raw, "# T\n\nSee docs/guide.md.\n", [])
    check(f"{name}: the edit was made", edited != text and "**Files**: 9" in edited)
    check(f"{name}: a header with no count is not checked, so the raw is trimmed", got is not None, (got, printed))


TESTS = (
    raw_repo_gives_the_repo_line_plus_the_source_url_repo_as_a_pair_never_a_sentence,
    trim_leaves_a_raw_a_staged_entry_cites_untouched,
    trim_keeps_the_readme_section_whole_up_to_the_next_kept_heading_its_decoy_heading_line_included,
    trim_keeps_a_doc_whose_raw_text_holds_an_entity_for_an_apostrophe_when_the_entry_quotes_it_plainly,
    trim_leaves_a_raw_with_only_a_github_repo_type_line_untouched_with_the_reason_printed,
    trim_leaves_a_raw_untouched_when_its_header_lists_fewer_files_than_it_counts,
    trim_does_not_treat_a_code_section_named_readme_as_the_readme,
    trim_keeps_only_the_first_root_readme_file,
    trim_links_a_first_doc_whose_folder_name_starts_with_readme,
    trim_of_a_repo_with_no_readme_links_its_first_doc_when_the_entry_names_nothing,
    trim_keeps_a_doc_whose_path_holds_a_plus_sign_when_the_entry_names_it,
    trim_does_not_name_a_doc_by_a_longer_path_that_starts_with_it,
    trim_writes_no_not_kept_section_when_every_file_is_kept,
    trim_keeps_the_docs_of_every_quote_of_the_entry_not_only_the_first,
    repo_raw_helper_ships_with_the_scripts,
    trim_keeps_readme_named_docs_plus_marked_files_linking_the_rest,
    trim_keeps_a_readme_line_that_only_looks_like_a_section_heading_inside_the_readme,
    trim_drops_the_unnamed_docs_plus_the_quoted_code_file,
    trim_links_each_dropped_file_under_not_kept_with_a_space_url_quoted,
    trim_leaves_the_header_size_summary_url_plus_commit_byte_identical,
    trim_adds_trimmed_plus_kept_files_to_the_frontmatter,
    trim_keeps_a_doc_section_that_a_curly_quoted_entity_quote_maps_to,
    trim_path_match_is_word_bounded_so_a_root_guide_is_linked_for_docs_guide,
    trim_of_a_repo_with_no_readme_keeps_the_quoted_doc_plus_the_no_readme_line,
    trim_of_a_docs_only_repo_keeps_named_docs_plus_the_no_code_line,
    trim_leaves_a_raw_without_github_repo_type_untouched_with_the_reason_printed,
    trim_twice_leaves_the_second_call_untouched,
    trim_leaves_a_raw_another_entry_cites_untouched,
    trim_leaves_a_raw_outside_a_raw_folder_untouched_with_the_reason_printed,
    trim_leaves_a_raw_untouched_when_the_current_entry_does_not_cite_it,
    trim_leaves_a_raw_untouched_when_the_entry_is_of_another_topic,
    trim_with_a_keep_path_that_is_no_section_raises_value_error_writing_nothing,
    trim_does_not_keep_a_code_file_the_entry_names_without_quoting,
    trim_leaves_a_raw_untouched_when_a_readme_holds_a_later_files_heading_line,
    trim_leaves_a_raw_untouched_when_a_file_holds_its_own_heading_line,
    trim_keeps_a_readme_whole_that_quotes_a_code_file_list_when_the_repo_has_no_code,
    trim_splits_a_raw_whose_readme_holds_the_heading_line_of_a_file_after_the_next_one,
    trim_raises_value_error_for_a_raw_whose_sections_are_not_in_the_listed_order,
    raw_with_the_size_summary_heading_inside_a_line_or_followed_by_words_is_no_repo_raw,
    raw_marks_are_read_after_trimming_white_space_plus_an_empty_commit_is_no_mark,
    raw_naming_its_repo_in_one_line_agrees_on_it_while_a_raw_naming_none_agrees_on_none,
    trim_leaves_a_raw_untouched_when_its_header_counts_code_files_other_than_it_lists,
    trim_leaves_a_raw_untouched_when_its_header_counts_fewer_files_than_it_lists,
    trim_reads_the_file_count_from_the_header_only_never_from_a_readme_line,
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
