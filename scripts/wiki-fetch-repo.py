#!/usr/bin/env python3
"""
Fetch a whole GitHub repository's prose as one verbatim raw under <topic>/raw/. Sibling to
wiki-fetch-pdf.py and wiki-fetch-page.py: fetch verbatim -> save to raw/ -> the caller writes the
curated entry on top.

Every GitHub repo link goes through this fetcher (task #244). It clones the repo at its current
commit and writes the README first, then every prose file (Markdown, reStructuredText, plain text: the docs,
each SKILL.md, the changelog) under `## File: <path>`, then a capped, fixed-rule set of the repo's main code
files, whole, under `## Code: <path>` (read through git's objects: nothing is checked out and nothing is
run), so every quote can be checked against the raw and the writer reads the code the README describes.
Binaries, vendored and build folders, tests, minified or generated files and other languages' copies of the
docs are left out. The header records the commit and the file lists, so a later snapshot can be filed with
`--revises`.

Task #107 (improver pass 2026-10-12-mixed P4): the Chubby Skills ingest (task #95, 2026-10-11) and
the MarkItDown one (2026-10-05) each built this raw by hand.

Usage:
    wiki-fetch-repo.py --topic <topic> --url https://github.com/<owner>/<repo> --ingested-by claude-code
    [--max-kb 1500]       # refuse a bigger raw (exit 4) and list the files by size; 0 = no cap
    [--max-code-kb 300]   # the code files taken, whole files only; 0 = no cap
Exit: 0 saved; 2 bad input (not a repo URL, no notebook, no prose and no code); 3 git failed (clone, ls-tree, cat-file or
a file read); 4 over --max-kb.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _atomic_io import atomic_write_text  # noqa: E402
from _source_identity import GITHUB_NAME, github_repo_url  # noqa: E402
from _tier_rubric import print_tier_rubric  # noqa: E402
from _wiki_config import default_vault as _default_vault, resolve_vault_topic as _resolve_vault_topic  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROSE_SUFFIXES = {".md", ".mdx", ".markdown", ".rst", ".adoc"}  # not .txt: requirements and constraints files
# vendored, build and CI folders, and test fixtures (microsoft/markitdown's real fetch, 2026-10-12, carried six
# expected-output files from tests/test_files/)
SKIP_DIRS = {".git", ".github", "node_modules", "vendor", "third_party", "third-party", "dist", "build",
             "site-packages", ".venv", "venv", "__pycache__", ".tox", ".next", "target",
             "test", "tests", "testdata", "test_files", "fixtures", "__snapshots__"}
# boilerplate every repo carries, which says nothing about this one
SKIP_NAMES = {"license.md", "code_of_conduct.md", "security.md", "support.md", "thirdpartynotices.md",
              "third_party_notices.md", "notice.md", "pull_request_template.md"}
# a path segment or README suffix naming another language's copy (zh, zh-CN, ja, pt-BR, ...); English stays
LOCALE = r"(?:zh|ja|ko|fr|de|es|pt|ru|it|vi|tr|ar|id|th|pl|uk|nl|fa|he|hi|cs|sv|da|fi|no|hu|ro|el|bn)(?:[-_][A-Za-z]{2,4})?"
LOCALE_DIR_RE = re.compile(rf"^{LOCALE}$", re.I)
LOCALE_FILE_RE = re.compile(rf"[._-]{LOCALE}\.[A-Za-z]+$", re.I)
# Main code (task #244): a fixed rule, no judgement at fetch time. A candidate has a code suffix, or is a manifest at
# the repo root; tests stay out as for prose (SKIP_DIRS); minified and generated files are left out.
CODE_SUFFIXES = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".kt", ".rb", ".php", ".c",
                 ".h", ".cc", ".cpp", ".hpp", ".cs", ".swift", ".scala", ".sh", ".bash", ".ps1", ".lua", ".ex", ".exs",
                 ".clj", ".sql", ".r", ".jl", ".zig", ".dart"}
MANIFESTS = {"package.json", "pyproject.toml", "setup.py", "setup.cfg", "cargo.toml", "go.mod", "pom.xml",
             "build.gradle", "build.gradle.kts", "gemfile", "composer.json", "makefile", "dockerfile", "requirements.txt"}
ENTRY_STEMS = {"main", "__main__", "index", "app", "cli", "server", "cmd"}
GENERATED_NAME_ENDS = (".d.ts", ".map", ".lock")        # the file name ends with one of these
GENERATED_STEM_ENDS = (".min", "_pb2", "_pb2_grpc")     # the name without its last suffix ends with one of these
DEFAULT_MAX_CODE_KB = 300   # the code taken by default, in KB of 1024 bytes
LEFT_OUT_LISTED = 100       # the size summary lists this many left-out files, then counts the rest
# a path or URL holding one cannot sit on one line of the raw's header or frontmatter: the C0 and C1 controls, DEL and
# the two Unicode line and paragraph separators, which with them are every character str.splitlines() breaks a line on
CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f-\x9f  ]")
UNSAFE_PATH = "control character in the path"


def slugify(text: str, max_len: int = 60) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:max_len].rstrip("-") or "repo"


def unique_path(target: Path) -> Path:
    if not target.exists():
        return target
    n = 2
    while True:
        cand = target.with_name(f"{target.stem}-{n}{target.suffix}")
        if not cand.exists():
            return cand
        n += 1


def prose_files(paths: list[str]) -> list[Path]:
    """The repo's prose files, the root README first, then the rest by path."""
    picked = []
    for path in paths:
        rel = p = Path(path)
        dirs = rel.parts[:-1]
        if any(d in SKIP_DIRS or LOCALE_DIR_RE.match(d) for d in dirs):
            continue
        if p.suffix.lower() not in PROSE_SUFFIXES or p.name.lower() in SKIP_NAMES:
            continue
        if LOCALE_FILE_RE.search(p.name):
            continue
        picked.append(rel)
    readme = [r for r in picked if len(r.parts) == 1 and r.name.lower().startswith("readme")]
    rest = sorted((r for r in picked if r not in readme), key=lambda r: r.as_posix().lower())
    return sorted(readme, key=lambda r: r.name.lower()) + rest


def code_tier(path: str) -> int | None:
    """None when the file is not a code candidate, else its tier: 0 a root manifest, 1 an entry-point name within two
    levels, 2 any other file within two levels, 3 deeper."""
    p = PurePosixPath(path)
    name = p.name.lower()
    if any(d in SKIP_DIRS or LOCALE_DIR_RE.match(d) for d in p.parts[:-1]):
        return None
    if name.endswith(GENERATED_NAME_ENDS) or PurePosixPath(name).stem.endswith(GENERATED_STEM_ENDS):
        return None
    root_manifest = len(p.parts) == 1 and name in MANIFESTS
    if p.suffix.lower() not in CODE_SUFFIXES and not root_manifest:
        return None
    if root_manifest:
        return 0
    if len(p.parts) <= 2:
        return 1 if PurePosixPath(name).stem in ENTRY_STEMS else 2
    return 3


def select_code(entries: list[tuple[str, int, str]]) -> list[tuple[str, int, str]]:
    """The code candidates among (path, size, oid) entries, in reading order: by tier, then the largest first, then path."""
    tiered = [(code_tier(path), -size, path.lower(), (path, size, oid)) for path, size, oid in entries]
    return [entry for tier, _neg, _key, entry in sorted((t for t in tiered if t[0] is not None), key=lambda t: t[:3])]


def read_code(dest: Path, ordered: list[tuple[str, int, str]], cap_bytes: float
              ) -> tuple[list[tuple[str, str, int]], list[tuple[str, int, str]]]:
    """Walk the candidates in order and take (path, text, size) for each whole file that still fits under `cap_bytes`
    (0 = no cap): a file over the cap is skipped and the walk goes on, so a smaller later file may fit. A file that is not
    strict UTF-8 or holds a NUL byte is left out and counts for nothing. Every blob comes through one `git cat-file
    --batch` process, asked for one at a time and only when it fits, so what is read is bounded by the cap.
    Returns (taken, left out as (path, size, "over cap" | "binary"))."""
    taken: list[tuple[str, str, int]] = []
    left_out: list[tuple[str, int, str]] = []
    used = 0
    proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=dest, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    try:
        for path, size, oid in ordered:
            if cap_bytes and used + size > cap_bytes:
                left_out.append((path, size, "over cap"))
                continue
            proc.stdin.write(f"{oid}\n".encode("ascii"))
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob":
                raise RuntimeError(f"git cat-file gave no blob for {path}: {b' '.join(header).decode('utf-8', 'replace')}")
            data = proc.stdout.read(int(header[2]))
            proc.stdout.read(1)  # the newline that ends each object
            try:
                text = None if b"\0" in data else data.decode("utf-8")
            except UnicodeDecodeError:
                text = None
            if text is None:
                left_out.append((path, size, "binary"))
                continue
            taken.append((path, text.replace("\r\n", "\n").rstrip(), len(data)))
            used += len(data)
    finally:
        proc.stdin.close()
        proc.wait()
    return taken, left_out


def escape_controls(path: str) -> str:
    """The path with each control character written as `\\xNN` (`\\uNNNN` past U+00FF), so it can be shown on one line."""
    return CONTROL_CHARS.sub(lambda m: ("\\x%02x" if ord(m.group()) < 0x100 else "\\u%04x") % ord(m.group()), path)


def size_summary(candidates: list[tuple[str, int, str]], left_out: list[tuple[str, int, str]]) -> list[str]:
    """The raw's `## Size summary`: files and KB per extension over every candidate, taken or not, then the left-out
    files (the 100 largest, then a count of the rest; a control character in a path is shown escaped, so no path can end a
    line or make a heading). A repo with no candidate says it holds only documents."""
    lines = ["## Size summary", ""]
    if not candidates:
        lines.append("No code files were found: the repository holds only documents.")
    else:
        per_ext: dict[str, list[int]] = {}
        for path, size, _ in candidates:
            per_ext.setdefault(PurePosixPath(path).suffix.lower() or "(none)", []).append(size)
        lines += ["| extension | files in repo | KB |", "|---|---|---|"]
        lines += [f"| {ext} | {len(sizes)} | {sum(sizes) / 1024:.1f} |" for ext, sizes in sorted(per_ext.items())]
    if left_out:
        ranked = sorted(left_out, key=lambda x: (-x[1], x[0].lower()))
        lines += ["", "Left out of the raw (path · KB · reason):", ""]
        lines += [f"- `{escape_controls(path)}` · {size / 1024:.1f} KB · {reason}" for path, size, reason in ranked[:LEFT_OUT_LISTED]]
        if len(ranked) > LEFT_OUT_LISTED:
            lines.append(f"…and {len(ranked) - LEFT_OUT_LISTED} more ({sum(x[1] for x in ranked[LEFT_OUT_LISTED:]) / 1024:.1f} KB)")
    return lines


def fence_for(text: str) -> str:
    """A fence one backtick longer than the longest backtick run in the text, at least three."""
    return "`" * max(3, max((len(run) for run in re.findall(r"`+", text)), default=0) + 1)


def git(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def fetch_repo(vault_root, topic, url, ingested_by, max_kb, clone_from=None, max_code_kb=DEFAULT_MAX_CODE_KB) -> int:
    if CONTROL_CHARS.search(url.strip()):
        print("ERROR: the URL holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)",
              file=sys.stderr)
        return 2
    repo_id = github_repo_url(url)
    if not repo_id:
        print(f"ERROR: not a GitHub repository URL: {url} (expected https://github.com/<owner>/<repo>)",
              file=sys.stderr)
        return 2
    owner, name = repo_id
    if not (GITHUB_NAME.fullmatch(owner) and GITHUB_NAME.fullmatch(name)):
        print("ERROR: the owner or name is outside what GitHub allows (letters, digits, . _ - and not only dots)",
              file=sys.stderr)
        return 2
    topic_root = Path(vault_root) / topic
    if not topic_root.is_dir():
        print(f"ERROR: topic '{topic}' not found at {topic_root}", file=sys.stderr)
        return 2
    raw_dir = topic_root / "raw"

    with tempfile.TemporaryDirectory(prefix="wiki-fetch-repo-") as td:
        dest = Path(td) / "repo"   # a fixed folder name: nothing of the URL names a path
        src = clone_from or f"https://github.com/{owner}/{name}.git"
        print(f"  Cloning: {src} (current commit only)")
        # no checkout: every file is read from git's objects, so a path Windows reserves (CON, AUX, NUL) cannot fail
        # the clone there (kadoa-org/congress-trading-monitor's public/data/ticker/CON.json, 2026-10-22)
        c = git("clone", "--depth", "1", "--no-checkout", "--quiet", str(src), str(dest))
        if c.returncode != 0:
            print(f"ERROR: git clone failed: {c.stderr.strip()[-400:]}", file=sys.stderr)
            return 3
        commit = git("rev-parse", "HEAD", cwd=dest).stdout.strip()
        branch = git("rev-parse", "--abbrev-ref", "HEAD", cwd=dest).stdout.strip()
        # read as bytes: text mode would turn a carriage return inside a path into a line feed
        listed = subprocess.run(["git", "ls-tree", "-r", "-l", "-z", "HEAD"], cwd=dest, capture_output=True)
        if listed.returncode != 0:
            print(f"ERROR: git ls-tree failed: {listed.stderr.decode('utf-8', 'replace').strip()[-400:]}", file=sys.stderr)
            return 3
        entries: list[tuple[str, int, str]] = []   # (path, size in bytes, object id) of every file
        for record in listed.stdout.decode("utf-8", errors="replace").split("\0"):
            meta, _, path = record.partition("\t")
            fields = meta.split()
            if len(fields) == 4 and fields[1] == "blob":
                entries.append((path, int(fields[3]), fields[2]))
        # a path with a line break, tab or carriage return cannot sit on one line of the header's lists (a break would end
        # the list and fold the next file into the section before it): it is left out and listed, with the reason, when the
        # rules would have taken it
        unsafe = [e for e in entries if CONTROL_CHARS.search(e[0])]
        entries = [e for e in entries if not CONTROL_CHARS.search(e[0])]
        files = prose_files([path for path, _, _ in entries])
        candidates = select_code(entries)
        skipped = [(path, size, UNSAFE_PATH) for path, size, oid in unsafe if prose_files([path]) or select_code([(path, size, oid)])]
        if not files and not candidates:
            print("ERROR: the repository has no prose files (no README, docs or SKILL.md) and no code files",
                  file=sys.stderr)
            return 2
        texts = []
        for f in files:
            shown = subprocess.run(["git", "show", f"HEAD:{f.as_posix()}"], cwd=dest, capture_output=True)
            if shown.returncode != 0:
                print(f"ERROR: git show failed for {f.as_posix()}: "
                      f"{shown.stderr.decode('utf-8', 'replace').strip()[-300:]}", file=sys.stderr)
                return 3
            texts.append((f, shown.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n").rstrip()))
        try:
            code, left_out = read_code(dest, candidates, max_code_kb * 1024 if max_code_kb else 0)
        except RuntimeError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 3
    code_kb = sum(size for _, _, size in code) / 1024

    size_kb = sum(len(t.encode("utf-8")) for _, t in texts) / 1024
    if max_kb and size_kb > max_kb:
        print(f"Refusing: the prose comes to {size_kb:,.0f} KB, over --max-kb {max_kb:g}. Files by size:",
              file=sys.stderr)
        for f, t in sorted(texts, key=lambda x: -len(x[1])):
            print(f"  {len(t.encode('utf-8')) / 1024:8.1f} KB  {f.as_posix()}", file=sys.stderr)
        print("Raise --max-kb (0 = no cap) if the whole repo is the source, or fetch the files that matter.",
              file=sys.stderr)
        return 4

    now = datetime.now().astimezone()
    title = f"{owner}/{name}"
    fm = ["---", f'title: "{title}"', f"source_url: {url.strip()}", "type: github-repo", f"repo: {title}",
          f"commit: {commit}", f"branch: {branch}", f"files: {len(texts)}", f"code_files: {len(code)}",
          f"code_kb: {code_kb:.1f}",
          f"fetched: {now.isoformat(timespec='seconds')}", f"ingested_by: {ingested_by}", "---", ""]
    body = [f"# {title} at {commit[:12]}", "",
            f"**Source**: <{url.strip()}> · **Commit**: `{commit}` · **Files**: {len(texts)} ({size_kb:,.0f} KB)"
            f" · **Code**: {len(code)} ({code_kb:,.1f} KB)", ""]
    if not (files and len(files[0].parts) == 1 and files[0].name.lower().startswith("readme")):
        body += ["No README in this repository.", ""]
    body += ["Files, in the order below:", ""]
    body += [f"- `{f.as_posix()}`" for f, _ in texts]
    if code:
        body += ["", "Code files, in the order below:", ""]
        body += [f"- `{path}`" for path, _, _ in code]
    body += [""] + size_summary(candidates, left_out + skipped)
    for f, t in texts:
        body += ["", f"## File: {f.as_posix()}", "", t]
    for path, text, _ in code:
        fence = fence_for(text)
        body += ["", f"## Code: {path}", "", f"{fence}{PurePosixPath(path).suffix.lstrip('.').lower()}", text, fence]
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw_path = unique_path(raw_dir / f"{now.strftime('%Y-%m-%d')}-{slugify(owner + '-' + name)}-repo.md")
    atomic_write_text(raw_path, "\n".join(fm + body) + "\n")
    print(f"Saved raw: {raw_path} ({len(texts)} files, {size_kb:,.0f} KB, commit {commit[:12]})")
    print()
    print(f"raw_path={raw_path}")
    print(f"source_url={url.strip()}")
    print(f"suggested_title={title}")
    # a fresh clone is never a duplicate of a raw (this fetcher has no dedup and writes a new file), so the rubric always
    # follows; the session then has it in front of it whether or not it runs --check-duplicate (task #244)
    print_tier_rubric()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch a whole GitHub repo's prose into one raw under raw/")
    ap.add_argument("--topic", required=True, help="Topic (notebook) name")
    ap.add_argument("--url", required=True, help="https://github.com/<owner>/<repo>")
    ap.add_argument("--vault", default=None, help=f"Vault root (default: {_default_vault()})")
    ap.add_argument("--ingested-by", default="cli", help="Who initiated this fetch")
    ap.add_argument("--max-kb", type=float, default=1500, help="Refuse a raw bigger than this (0 = no cap)")
    ap.add_argument("--max-code-kb", type=float, default=DEFAULT_MAX_CODE_KB,
                    help="Take whole code files up to this many KB (0 = no cap); a file over it is left out")
    ap.add_argument("--clone-from", default=None, help=argparse.SUPPRESS)  # tests: a local repo plays GitHub
    args = ap.parse_args()
    args.vault, args.topic = _resolve_vault_topic(args.topic, args.vault)
    return fetch_repo(args.vault, args.topic, args.url, args.ingested_by, args.max_kb, args.clone_from,
                      args.max_code_kb)


if __name__ == "__main__":
    sys.exit(main())
