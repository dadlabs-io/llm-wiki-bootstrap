"""Trim a GitHub repo raw after its entry is filed (task #244).

A repo raw made by wiki-fetch-repo.py holds the README, the repo's prose and its main code, so the writer, the quote
check and the wiki-checker can read all of it. What is kept for good is the README, every other doc file the entry
names or `>`-quotes, any file the writer marks, the header, the size summary, the URL and the commit; every other file,
code included, becomes one line with a permanent GitHub link at that commit (Mark's rule).

`trim_repo_raw(raw, entry_text, keep, entry_path)` does it in place. Sections are found by walking the header's two file
lists in order and locating each exact heading after the previous one, never by scanning for `## ` lines: a README may
hold a line that looks like a heading. A listed heading's own line inside another section's text cannot be told from the
real one, so a raw where a listed heading line occurs twice, or whose header's file count differs from the list it reads,
is left whole, with the reason printed. `is_github_repo_raw(path)` is the one test of "a raw the repo fetcher made", used by
wiki-update.py, wiki-promote.py and the trim.
"""
from __future__ import annotations

import re
import urllib.parse
from pathlib import Path
from typing import NamedTuple

from _atomic_io import atomic_write_text
from _entry_checks import FRONTMATTER_BLOCK, quote_pieces, raw_key, split_frontmatter
from _raw_dedup import citing_entries
from _source_identity import github_repo_link
from _wiki_config import now_stamp

PATH_CHARS = r"A-Za-z0-9_./-"


def _fetcher_frontmatter(path) -> dict | None:
    """The frontmatter of a raw wiki-fetch-repo.py wrote, else None: `type: github-repo` and a `commit:` in its frontmatter
    and its `## Size summary` heading, all three marks the fetcher puts there. A hand-made raw with the type line alone is
    no repo raw."""
    p = Path(path)
    if not p.is_file():
        return None
    fm, body = split_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
    if (str(fm.get("type") or "").strip() == "github-repo" and str(fm.get("commit") or "").strip()
            and re.search(r"^## Size summary$", body, re.M)):
        return fm
    return None


def is_github_repo_raw(path) -> bool:
    """True for a raw wiki-fetch-repo.py wrote (it carries the fetcher's three marks, see `_fetcher_frontmatter`)."""
    return _fetcher_frontmatter(path) is not None


class RawRepo(NamedTuple):
    """The repositories a repo raw names, lower case, each "" when the raw does not name one."""
    repo: str     # the `repo:` line
    linked: str   # the repository of the link its `source_url` holds

    @property
    def agreed(self) -> str | None:
        """`owner/name` the raw is of: the one line or both when they agree; None when they name different repositories
        or none."""
        if self.repo and self.linked and self.repo != self.linked:
            return None
        return self.repo or self.linked or None


def raw_repo(path) -> RawRepo | None:
    """The repositories a repo raw names (its `repo:` line and the repo link its `source_url` holds), or None when the file is
    no repo raw. A caller compares `.agreed` with a link and, when the two lines differ, names both."""
    fm = _fetcher_frontmatter(path)
    if fm is None:
        return None
    link = github_repo_link(fm.get("source_url"))
    return RawRepo(str(fm.get("repo") or "").strip().lower(), "/".join(link).lower() if link else "")


def _listed(body: str, heading: str) -> list[str]:
    """The paths under a header list ("Files, in the order below:"), one `- \\`path\\`` line each."""
    m = re.search(rf"^{re.escape(heading)}\n\n((?:- `[^\n]+`\n)+)", body, re.M)
    return re.findall(r"^- `([^\n]+)`$", m.group(1), re.M) if m else []


class AmbiguousRaw(ValueError):
    """The sections of a raw cannot be told apart: a listed heading line occurs more than once after the section before it, or
    the header's file count differs from the list it reads."""


def split_sections(body: str) -> list[tuple[str, str, int, int]]:
    """(kind, path, start, end) of every `## File:` and `## Code:` section of a raw's body (after its frontmatter), in the
    order the header lists them. A section's text may hold any line, a listed heading's exact line included, so a heading
    is trusted only when its line occurs once from the end of the previous (trusted) heading on: the real heading is
    there, so a single occurrence is it, and by induction from the first section every boundary is the writer's own. The
    lists are read from the header only, above the first `## ` line. Raises AmbiguousRaw (a ValueError) when a listed
    heading line occurs more than once from there or when the header's `**Files**: n` / `**Code**: m` count differs from
    the list it reads, and ValueError when a listed heading is not found after the one before it."""
    head = body[:body.find("\n## ") if "\n## " in body else len(body)]   # the lists sit above the first `## ` line
    listed = [("File", p) for p in _listed(head, "Files, in the order below:")]
    listed += [("Code", p) for p in _listed(head, "Code files, in the order below:")]
    # the header says how many files it lists: a count that differs from the list it reads means the list was cut (a path
    # with a line break ends it), and a file whose heading is then not in the list would be taken for part of the section
    # before it
    for label, kind in (("Files", "File"), ("Code", "Code")):
        counted = re.search(rf"\*\*{label}\*\*: (\d+)", head)
        have = sum(1 for k, _p in listed if k == kind)
        if counted and int(counted.group(1)) != have:
            raise AmbiguousRaw(f"the header counts {counted.group(1)} {label.lower()} but lists {have}, "
                               "so the sections cannot be told apart")
    found: list[tuple[str, str, int]] = []
    pos = 0
    for kind, path in listed:
        heading = f"\n## {kind}: {path}\n"
        at = body.find(heading, pos)
        if at < 0:
            raise ValueError(f"the raw has no section '## {kind}: {path}' after the one before it")
        if body.find(heading, at + 1) >= 0:
            raise AmbiguousRaw(f"the line '## {kind}: {path}' occurs more than once after the section before it, "
                               "so the sections cannot be told apart")
        found.append((kind, path, at + 1))
        pos = at + len(heading)
    return [(kind, path, start, found[i + 1][2] if i + 1 < len(found) else len(body))
            for i, (kind, path, start) in enumerate(found)]


def section_paths(raw_text: str) -> list[str]:
    """The paths a repo raw holds as sections (docs and code), for a caller that checks a path before anything is written."""
    m = FRONTMATTER_BLOCK.match(raw_text)
    return [path for _k, path, _s, _e in split_sections(raw_text[m.end():] if m else raw_text)]


def _names_path(entry_text: str, path: str) -> bool:
    """The entry names the file's full relative path as a whole path: the characters around it are not path characters
    (a full stop that ends a sentence is not one), so root `guide.md` is not named by `docs/guide.md`."""
    return bool(re.search(rf"(?<![{PATH_CHARS}]){re.escape(path)}(?![A-Za-z0-9_/-]|\.[A-Za-z0-9_/-])", entry_text))


def trim_repo_raw(raw: Path, entry_text: str, keep: list[str], entry_path: Path) -> tuple[int, int] | None:
    """Trim the repo raw in place; (sections kept, files linked), or None when the raw is left alone (the reason is
    printed): it is no raw the repo fetcher made (`is_github_repo_raw`), it is already trimmed, it is not directly in a raw/
    folder, `entry_path` (the current entry) is not among the entries that cite it, another entry cites it too, or its
    sections cannot be told apart (a listed heading line occurs more than once, or the header's file count differs from the
    list it reads: AmbiguousRaw). Raises ValueError,
    writing nothing, when `keep` names a path that is no section of the raw."""
    raw = Path(raw)
    text = raw.read_text(encoding="utf-8")
    fm, _ = split_frontmatter(text)
    if not is_github_repo_raw(raw):
        print(f"raw not trimmed: {raw.name} is not a type: github-repo raw the repo fetcher made (type, commit and size summary)")
        return None
    if fm.get("trimmed"):
        print(f"raw not trimmed: {raw.name} is already trimmed")
        return None
    # Fail closed: the trim is for a raw that sits directly in a raw/ folder, that the current entry cites and that no other
    # entry cites. Every other case leaves it whole. (The citers are matched by the raw's stem, so a look-alike name in
    # the same topic can only make the trim refuse, never trim.)
    raw_dir = raw.resolve().parent
    if raw_dir.name != "raw":
        print(f"raw not trimmed: {raw.name} is not directly in a raw/ folder")
        return None
    citers = citing_entries(raw_dir.parent).get(raw.name.rsplit(".", 1)[0], [])
    me = Path(entry_path).resolve()
    if me not in {c.resolve() for c in citers}:
        print(f"raw not trimmed: {Path(entry_path).name} does not cite {raw.name} in its topic")
        return None
    others = [c for c in citers if c.resolve() != me]
    if others:
        print(f"raw not trimmed: another entry cites {raw.name} ({', '.join(c.name for c in others)})")
        return None
    m = FRONTMATTER_BLOCK.match(text)
    head_end = m.end() if m else 0
    body = text[head_end:]
    try:
        sections = split_sections(body)
    except AmbiguousRaw as e:
        print(f"raw not trimmed: {raw.name} is ambiguous ({e}); it is left whole")
        return None
    unknown = sorted(set(keep) - {path for _k, path, _s, _e in sections})
    if unknown:
        raise ValueError(f"--keep-raw-file names no section of {raw.name}: {', '.join(unknown)}")

    keys = [key for span in quote_pieces(entry_text) for _piece, key in span]
    commit = str(fm.get("commit") or "").strip()
    repo = str(fm.get("repo") or "").strip()
    out = [body[:sections[0][2]]] if sections else [body]
    not_kept: list[str] = []
    kept = 0
    for i, (kind, path, start, end) in enumerate(sections):
        section = body[start:end]
        is_readme = kind == "File" and i == 0 and "/" not in path and path.lower().startswith("readme")
        wanted = is_readme or path in keep or (kind == "File" and (
            _names_path(entry_text, path) or any(key in raw_key(section) for key in keys)))
        if wanted:
            out.append(section)
            kept += 1
        else:
            url = f"https://github.com/{repo}/blob/{commit}/{urllib.parse.quote(path, safe='/')}"
            not_kept.append(f"- {path} — {url} ({len(section.encode('utf-8')) / 1024:.1f} KB)")
    new_body = "".join(out).rstrip("\n") + "\n"
    if not_kept:
        new_body += f"\n## Not kept (permanent links at {commit[:12]})\n\n" + "\n".join(not_kept) + "\n"
    stamp = f"trimmed: {now_stamp()}\nkept_files: {kept}\n"
    new_fm = text[:head_end].rstrip("\n")
    new_fm = new_fm[:new_fm.rfind("---")] + stamp + "---\n" if m else stamp
    atomic_write_text(raw, new_fm + ("\n" if m and not new_body.startswith("\n") else "") + new_body)
    return kept, len(not_kept)
