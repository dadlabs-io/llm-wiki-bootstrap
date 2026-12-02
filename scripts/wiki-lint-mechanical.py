#!/usr/bin/env python3
"""
Lint a topic wiki — Karpathy-style health check.

Walks the wiki and reports:
  1. Broken internal links (markdown links to .md files that don't exist)
  2. Orphan pages (wiki entries with no inbound links from other wiki entries);
     a page declaring `standalone: "<reason>"` is listed apart instead
  3. Stale "pending" mentions — references to items as pending/not-built
     when the underlying state has changed (queue items now in done/, etc.)
  4. Missing frontmatter fields (no source_url, no ingested_by, etc.)
  5. Files outside the canonical structure (e.g. .md at unexpected paths)

Output: a markdown report printed to stdout AND saved at <topic>/_inbox/reports/lint-report.md
so you can open it in Obsidian.

Usage:
    python3 wiki-lint.py --topic agentic-design
    python3 wiki-lint.py --topic agentic-design --vault /custom/path
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# Atomic-write helper (icarus §8).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _atomic_io import atomic_write_text  # noqa: E402


# Path-resolution helpers live in the shared _wiki_config module (single
# source of truth for the multi-wiki config schema). Re-exported under the
# historical private names so the rest of this script is unchanged.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _wiki_config import default_vault as _default_vault, default_topic as _default_topic, wiki_dir as _wiki_dir, in_sessions as _in_sessions, in_tasks as _in_tasks, project_root as _project_root, now_stamp, qmd_command, search_mode  # noqa: E402
import _task_cards  # noqa: E402
# Body-level rubric checks — shared with wiki-update.py's pre-write gate so the
# lint backlog view and the gate enforce ONE rule set (_entry_checks.py, 2026-09-02).
from _entry_checks import check_entry_body, is_exempt, check_frontmatter_loadable, split_frontmatter, is_superseded, read_raw_text  # noqa: E402
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_VAULT = _default_vault()

# Markdown link pattern: [text](path) — captures the path
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")

# Frontmatter capture
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

# Phrases that suggest "pending / not yet done" in OUR OWN notes — used for
# staleness detection (#46, 2026-09-24). Workflow phrases are ours wherever they
# appear. Build phrases count only in our own entries (tier self): in a research
# entry "she has not yet built X" or "the TODO list" is the source talking.
# Frontmatter, `>` quotes, code and link targets are never read (on 2026-09-24,
# 33 of agentic-design's 34 hits were link targets, tags and sources' words).
WORKFLOW_PENDING_RE = re.compile(
    r"pending ingestion|awaiting playwright|awaiting fetch|todo[- ]after[- ]ingest", re.IGNORECASE)
OWN_PENDING_RE = re.compile(r"(?i:not yet built)|\bTODO\s*:")   # the marker, not prose about TODO lists


def prose_lines(content, keep_code=False):
    """(line_no, line, text) for each body line that is our own prose: frontmatter,
    fenced code and `>` quotes are skipped; ``text`` has link targets removed, and
    inline code too unless ``keep_code`` (``line`` is the line as written)."""
    lines = content.splitlines()
    m = FRONTMATTER_RE.match(content)
    start = content[:m.end()].count("\n") if m else 0
    in_fence = False
    for i in range(start, len(lines)):
        line = lines[i]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or line.lstrip().startswith(">"):
            continue
        text = line if keep_code else re.sub(r"`[^`\n]*`", "", line)   # inline code
        text = re.sub(r"\]\([^)]*\)", "]", text)          # link targets
        yield i + 1, line, text


def stale_pending_lines(content, own):
    """(line_no, text) for each body line carrying a stale-pending phrase.
    ``own`` = the entry is ours (tier self), so build phrases count too."""
    return [(n, line.strip()[:120]) for n, line, text in prose_lines(content)
            if WORKFLOW_PENDING_RE.search(text) or (own and OWN_PENDING_RE.search(text))]


# Renamed terms (task #132): `<notebook>/_config/renamed-terms.md` is a table, one row
# per old name (| Old name | New name | Since | Note |), so several old names can map
# to one new one. The lint flags an old name left in our own pages.
RENAMED_TERMS_FILE = Path("_config") / "renamed-terms.md"


def load_renamed_terms(topic_root):
    """[(old, new)] from the notebook's renamed-terms table; None when there is no table."""
    path = Path(topic_root) / RENAMED_TERMS_FILE
    if not path.is_file():
        return None
    pairs = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0] or not cells[1]:
            continue
        if re.fullmatch(r":?-{3,}:?", cells[0]) or cells[0].lower() == "old name":
            continue                                       # separator / header row
        pairs.append((cells[0], cells[1]))
    return pairs


def renamed_term_hits(content, terms):
    """(line_no, old, new, line) for each old name left in our own prose. Whole word,
    any case; a hyphen or word character on either side means a longer name. Inline
    code is read: a backticked file or command name is the usual place an old name lingers."""
    out = []
    for old, new in terms:
        pat = re.compile(r"(?<![\w-])" + re.escape(old) + r"(?![\w-])", re.IGNORECASE)
        for n, line, text in prose_lines(content, keep_code=True):
            if pat.search(text):
                out.append((n, old, new, line.strip()[:120]))
    return sorted(out)


def renamed_terms_in_scope(rel, tier_value):
    """Our own pages (tier self, or anything under project/), except decision
    entries, which record the names in use when they were made."""
    if rel.parts[:2] == ("project", "decisions"):
        return False
    return rel.parts[0] == "project" or tier_value.strip("\"'") == "self"


def resolve_successor(f, value, wiki_root):
    """The file a `superseded_by` names: a path relative to the entry, or a bare
    slug (with or without `.md`) found anywhere in the wiki. None when nothing matches."""
    value = value.strip().strip("\"'")
    cand = value if value.endswith(".md") else value + ".md"
    hit = resolve_link(f, cand)
    if hit is not None and hit.is_file():
        return hit
    if "/" not in cand:
        found = sorted(Path(wiki_root).rglob(cand))
        if found:
            return found[0].resolve()
    return None


# Design pages behind their notes (task #171, 2026-10-18): investment-agent filed a month of
# decisions and change records while its architecture pages were never revised, because every
# step only added notes and promote only appended backlinks. A design page is one under these
# folders not marked another kind, or any page marked `kind: living`; a note is one under the note folders.
DESIGN_FOLDERS = {("project", "architecture"), ("project", "components")}
NOTE_FOLDERS = {("project", "decisions"), ("project", "code-changes"), ("project", "troubleshooting")}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def is_design_page(rel, fm):
    """A living page: `kind: living` anywhere, or a page in a design folder not marked another kind
    (authoring principle 13, 2026-10-19)."""
    kind = fm.get("kind", "").strip().lower()
    if kind:
        return kind == "living"
    return tuple(rel.parts[:2]) in DESIGN_FOLDERS


def is_note(rel):
    return tuple(rel.parts[:2]) in NOTE_FOLDERS


def day(value):
    m = DATE_RE.match((value or "").strip())
    return m.group(0) if m else None


def parse_frontmatter(content):
    """(frontmatter with lower-cased keys, body), by the one shared parser (task #177, 2026-10-22)."""
    fm, body = split_frontmatter(content, flat=True)
    # the body starts after the blank lines below the closing ---, as this script's own regex always had it
    return {k.lower(): v for k, v in fm.items()}, re.sub(r"\A\s*\n", "", body)


def collect_md_files(wiki_root):
    """Yield Path of every .md file under wiki_root."""
    for path in sorted(wiki_root.rglob("*.md")):
        if path.name in {"_INDEX.md", "_MAP.md"}:
            continue  # skip auto-generated index/map files
        rel = path.relative_to(wiki_root)
        if "_inbox" in rel.parts or _in_sessions(rel) or _in_tasks(rel):
            continue  # _inbox = scratch/reports; sessions/ = non-curated working/episodic memory; tasks/ = cards
        yield path


def scan_installed_frontmatter():
    """Loadability check over the skill/agent files Claude Code actually loads.
    Returns ([(display_path, code, detail)], files_scanned)."""
    issues, scanned = [], 0
    home = Path.home() / ".claude"
    candidates = sorted((home / "skills").glob("*/SKILL.md")) + sorted((home / "agents").glob("*.md"))
    for p in candidates:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        scanned += 1
        rel = p.relative_to(home).as_posix()
        for sev, code, detail in check_frontmatter_loadable(text):
            issues.append((f"~/.claude/{rel}", f"{sev} {code}", detail))
    return issues, scanned


def reindex_command():
    """What re-indexes this wiki on this machine: a keyword machine (no GPU, task #63) runs
    `qmd update` only, since `qmd embed` loads a model and would run on the CPU."""
    return "qmd update" if search_mode() == "keyword" else "qmd update && qmd embed"


def qmd_index_coverage(wiki_root):
    """Compare qmd's indexed file count for this wiki against `.md` files on disk.
    Returns {"state": ok|missing|not-a-collection|error, ...}."""
    import subprocess
    # The shared launcher (task #181, 2026-10-22; this check had its own, which tried the shim, then the sh script
    # through Git Bash, and ignored $WIKI_QMD_BIN). $WIKI_QMD_INDEX names the qmd index in use (the skill tests keep a
    # sandbox notebook in its own), as wiki-qmd-query.py reads it.
    qmd = qmd_command(os.environ.get("WIKI_QMD_INDEX"))
    if not qmd:
        return {"state": "missing"}
    try:
        proc = subprocess.run([*qmd, "ls"], capture_output=True, text=True, timeout=30,
                              encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"state": "error", "detail": str(e)[:200]}
    if proc.returncode != 0:
        return {"state": "error", "detail": (proc.stderr or proc.stdout).strip()[:200]}
    want = Path(wiki_root).resolve().as_posix().rstrip("/").lower()
    for line in proc.stdout.splitlines():
        m = re.search(r"qmd://(.+?)/?\s+\((\d+) files\)", line)
        if not m:
            continue
        have = m.group(1).replace("\\", "/").rstrip("/").lower()
        if have == want:
            on_disk = sum(1 for _ in Path(wiki_root).rglob("*.md"))
            return {"state": "ok", "indexed": int(m.group(2)), "on_disk": on_disk}
    return {"state": "not-a-collection"}


def extract_links(content):
    """Yield (link_text, target) for every markdown link in content.
    Skips external (http/https) and anchor-only (#) links.
    """
    for m in LINK_RE.finditer(content):
        text = m.group(1)
        target = m.group(2).strip()
        # Skip external
        if target.startswith(("http://", "https://", "mailto:", "ftp://")):
            continue
        # Skip pure anchors
        if target.startswith("#"):
            continue
        # Strip anchor fragment from path
        if "#" in target:
            target = target.split("#", 1)[0]
        if not target:
            continue
        yield text, target


def resolve_link(file_path, target):
    """Resolve a markdown link target to an absolute path. Returns Path or None."""
    try:
        return (file_path.parent / target).resolve()
    except (ValueError, OSError):
        return None


# Backlink blocks against the links (task #240): the check reads links by its own rule, written
# apart from wiki-reciprocate-backlinks.py's, so a bug in that script cannot hide itself.
BACKLINK_START = "<!-- BACKLINKS-AUTO START -->"
BACKLINK_END = "<!-- BACKLINKS-AUTO END -->"
# A marker counts only on a line holding nothing but the marker, spaces or tabs around it allowed (the rebuild reads the
# same rule); a marker quoted mid-line, or on a line that also holds inline code, is prose.
BACKLINK_START_LINE_RE = re.compile(rf"^[ \t]*{re.escape(BACKLINK_START)}[ \t]*$", re.MULTILINE)
BACKLINK_END_LINE_RE = re.compile(rf"^[ \t]*{re.escape(BACKLINK_END)}[ \t]*$", re.MULTILINE)
BACKLINK_BLOCK_RE = re.compile(BACKLINK_START_LINE_RE.pattern + r".*?" + BACKLINK_END_LINE_RE.pattern,
                               re.MULTILINE | re.DOTALL)
BACKLINK_LINK_RE = re.compile(r"\]\(([^()\s#]+\.md)(?:#[^()\s]*)?\)")


def backlink_split(text):
    """(prose, fenced): ``text`` without fenced code (a line starting ``` or ~~~, up to the next such line or the end),
    each inline code span replaced by ``x`` (so a line holding one is never a marker line), and the lines of a fence that
    is never closed ("" when every fence closes). Lines are split at newlines only, as the rebuild splits them."""
    lines = text.split("\n")
    kept, in_fence, opened = [], False, 0
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            if in_fence:
                opened = i
        elif not in_fence:
            kept.append(re.sub(r"`[^`\n]*`", "x", line))
    return "\n".join(kept), "\n".join(lines[opened:]) if in_fence else ""


def backlink_prose(text):
    return backlink_split(text)[0]


def backlink_start_unclosed(prose):
    """Whether ``prose`` (fences already removed) has a START line with no END line after it: an END pairs with the
    START before it, so ``END ... START`` leaves that START open."""
    open_starts = 0
    for line in prose.split("\n"):
        if BACKLINK_START_LINE_RE.search(line):
            open_starts += 1
        elif BACKLINK_END_LINE_RE.search(line):
            open_starts = max(open_starts - 1, 0)
    return open_starts > 0


def backlink_targets(text, page):
    """The resolved path of every page ``text`` (written in ``page``) links to."""
    out = set()
    for m in BACKLINK_LINK_RE.finditer(backlink_prose(text)):
        try:
            out.add((page.parent / m.group(1)).resolve())
        except (OSError, ValueError):
            continue   # a target that cannot be resolved (bad characters) is no page
    return out


def backlink_blocks_out_of_step(wiki_root, entries):
    """[{file, extra, missing, unclosed[, in_fence]}] for each entry whose BACKLINKS-AUTO block does not list exactly
    the entries that link to it, by file. ``extra`` = listed but not linking here, ``missing`` = linking but not listed
    (a page with no block lists nobody). A block with a START and no END is ``unclosed``; a block after a code fence
    that is never closed carries ``in_fence: True``; neither row lists pages, since the page itself needs a hand fix."""
    wiki_resolved = Path(wiki_root).resolve()
    rel_of = {f.resolve(): f.relative_to(wiki_root).as_posix() for f in entries}
    linkers = {r: set() for r in rel_of}
    listed = {}
    unclosed = set()
    in_fence = set()
    for f in entries:
        text, fenced = backlink_split(f.read_text(encoding="utf-8", errors="replace"))   # a marker quoted in code is no block
        block = BACKLINK_BLOCK_RE.search(text)
        if backlink_start_unclosed(text):
            unclosed.add(f.resolve())   # a START with no END: its lines are not the page's own links either
        elif BACKLINK_START_LINE_RE.search(fenced):
            in_fence.add(f.resolve())   # a block the rebuild appended after a fence nobody closed: renders as code
        prose = BACKLINK_BLOCK_RE.sub("", text)
        stray = BACKLINK_START_LINE_RE.search(prose)
        if stray:
            prose = prose[:stray.start()]
        for target in backlink_targets(prose, f):
            if target in linkers and target != f.resolve():
                linkers[target].add(f.resolve())
        listed[f.resolve()] = backlink_targets(block.group(0), f) if block else set()

    def name(path):
        try:
            return path.relative_to(wiki_resolved).as_posix()
        except ValueError:
            return path.as_posix()

    rows = []
    for me, rel in sorted(rel_of.items(), key=lambda kv: kv[1]):
        if me in unclosed:
            rows.append({"file": rel, "extra": [], "missing": [], "unclosed": True})
            continue
        if me in in_fence:
            rows.append({"file": rel, "extra": [], "missing": [], "unclosed": False, "in_fence": True})
            continue
        extra = sorted(name(p) for p in listed[me] - linkers[me])
        missing = sorted(name(p) for p in linkers[me] - listed[me])
        if extra or missing:
            rows.append({"file": rel, "extra": extra, "missing": missing, "unclosed": False})
    return rows


DESCRIBES_COMMIT_RE = re.compile(r"^(.+)@([0-9a-fA-F]{7,40})$")


def _git(repo, *args):
    """Run git in ``repo`` → (returncode, stdout). Never raises."""
    import subprocess
    try:
        p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return p.returncode, p.stdout.strip()


def check_describes(value, rel, fm, repo):
    """The content trigger of frontmatter spec v9 for one entry's ``describes``.

    Returns (kind, detail) — kind is ``changed`` (the code moved on since the entry
    was read: re-read it), ``invalid`` (the field itself is wrong), ``unchecked``
    (no repo to compare against) or None (clean). ``repo`` is (path|None, reason)
    from _wiki_config.project_root. A pinned commit is compared with the working
    tree, so an uncommitted edit counts; a bare path counts commits after the end
    of the ``last_reviewed`` day (else ``date``) — the day it was read is trusted."""
    if rel.parts[0] != "project":
        return "invalid", "`describes` is only for a `project/` entry about code"
    m = DESCRIBES_COMMIT_RE.match(value)
    path, commit = (m.group(1), m.group(2)) if m else (value, None)
    path = path.strip()
    if not path or Path(path).is_absolute() or re.match(r"^[A-Za-z]:", path):
        return "invalid", f"`{value}` must be a path relative to the project's repo"
    root, reason = repo
    if root is None:
        return "unchecked", reason
    root = Path(root)
    target = (root / path).resolve()
    if target != root and root not in target.parents:
        return "invalid", f"`{path}` points outside the project's repo ({root})"
    if _git(root, "rev-parse", "--show-toplevel")[0] != 0:
        return "unchecked", f"{root} is not a git repo ({reason})"
    if not target.exists():
        return "invalid", f"`{path}` does not exist in {root}: moved or deleted? Re-read the entry and fix the path"
    pathspec = path.rstrip("/") or "."
    uncommitted = _git(root, "diff", "--quiet", "HEAD", "--", pathspec)[0] != 0
    if commit:
        if _git(root, "cat-file", "-e", f"{commit}^{{commit}}")[0] != 0:
            return "invalid", f"commit `{commit}` is not in {root}"
        code, diff = _git(root, "diff", "--stat", commit, "--", pathspec)
        if code != 0:
            return "unchecked", f"git diff failed in {root}"
        if not diff:
            return None, ""
        _c, log = _git(root, "log", "--oneline", f"{commit}..HEAD", "--", pathspec)
        n = len(log.splitlines()) if log else 0
        return "changed", (f"`{pathspec}` changed since `{commit}` ({n} commit{'s' if n != 1 else ''}"
                           f"{', plus uncommitted edits' if uncommitted else ''})")
    since = (fm.get("last_reviewed") or fm.get("date") or "").strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", since):
        return "invalid", "no commit pinned and no `last_reviewed` / `date` to compare against; pin one: `<path>@<commit>`"
    _c, log = _git(root, "log", "--oneline", f"--since={since} 23:59:59", "--", pathspec)
    if not (log or uncommitted):
        return None, ""
    n = len(log.splitlines()) if log else 0
    return "changed", (f"`{pathspec}` has {n} commit{'s' if n != 1 else ''} after {since}"
                       f"{' plus uncommitted edits' if uncommitted else ''}")


def emit_cycle_artifacts(run_folder, cycle_id, summary, broken_links, orphans, standalone, wiki_root, report_path,
                         not_checked=(), backlink_blocks=()):
    """/wiki-cycle Step 3's pair, lint-mechanical.json + .md (cycle-step-return-format):
    the contract's counters in `summary`, the findings in sibling arrays. Until
    2026-09-24 the script had no --cycle-id / --run-folder and the orchestrator wrote
    this file by hand (finding 9 of the 2026-09-23 live cycle)."""
    run_folder = Path(run_folder)
    run_folder.mkdir(parents=True, exist_ok=True)
    rel = lambda f: f.relative_to(wiki_root).as_posix()  # noqa: E731
    payload = {
        "skill": "wiki-lint",
        "cycle_id": cycle_id,
        "step": "lint-mechanical",
        "timestamp": now_stamp(),
        "status": "partial" if not_checked else "completed",
        "not_checked": list(not_checked),
        "summary": summary,
        "queued": [],
        "skipped": [],
        "deferred": [],
        "notes": f"Full report: {report_path}",
        "errors": [],
        "broken_links": [{"file": rel(f), "target": target, "link_text": text}
                         for f, text, target, _reason in broken_links],
        "orphans": [rel(f) for f in orphans],
        "standalone": [{"file": rel(f), "reason": reason} for f, reason in standalone],
        "backlink_blocks": list(backlink_blocks),
    }
    atomic_write_text(run_folder / "lint-mechanical.json", json.dumps(payload, indent=2, ensure_ascii=False))
    counts = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in summary.items())
    md = [f"# lint-mechanical — {cycle_id}", "",
          f"**Status**: {payload['status']}  ",
          f"**Timestamp**: {payload['timestamp']}  ",
          f"**Summary**: {counts}", "",
          "## Queued", "", "_(none — the mechanical lint reports, it produces no items)_", "",
          "## Skipped", "", "_(none)_", "",
          "## Deferred", "", "_(none)_", "",
          "## Notes", "",
          f"Every finding is in the full report, `{report_path.name}` (`{report_path}`); "
          "the JSON carries the broken links, orphans and standalone pages as arrays.", "",
          "## Errors", "", "_(none)_", ""]
    atomic_write_text(run_folder / "lint-mechanical.md", "\n".join(md))


def _iso_date(value: str) -> bool:
    """A YYYY-MM-DD calendar date (the frontmatter spec's ISO date)."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _verify_record(topic_root: Path, slug: str) -> bool:
    """Whether /wiki-verify verified this entry: its _signals/<slug>.json says so and names who."""
    try:
        sc = json.loads((topic_root / "_signals" / f"{slug}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(sc, dict) and sc.get("verified") == "verified" and bool(sc.get("verified_by"))


def lint(vault_root, topic, strict=False, cycle_id=None, run_folder=None):
    # Registry-aware: resolve the wiki via _wiki_config.wiki_dir (honors the
    # linked-notebooks registry, incl. notebooks rooted at .../<name>/llm-wiki).
    # An explicit vault_root forces the legacy <vault>/<topic>/wiki join.
    wiki_root = Path(_wiki_dir(topic, vault=vault_root))
    topic_root = wiki_root.parent
    if not wiki_root.exists():
        print(f"ERROR: wiki/ folder not found at {wiki_root}", file=sys.stderr)
        return 1

    files = list(collect_md_files(wiki_root))

    # The task stack (task #89): cards are not entries, so they get the task check, not the entry rules
    on_cards = _task_cards.is_on(_task_cards.tasks_dir_of(wiki_root))
    task_problems = _task_cards.Stack(_task_cards.tasks_dir_of(wiki_root)).check() if on_cards else []

    # Pass 1: build a map of all wiki files (resolved absolute paths)
    file_map = {p.resolve(): p for p in files}
    file_set = set(file_map.keys())

    # Pass 2: for each file, parse links and check
    broken_links = []  # (file, link_text, target, reason)
    incoming_count = {p.resolve(): 0 for p in files}
    outgoing_links = {p.resolve(): [] for p in files}
    stale_pending = []  # (file, line_number, line_text)
    missing_frontmatter = []  # (file, missing_fields)
    missing_tier = []  # (file,) — entries without a tier: field
    invalid_tier = []  # (file, value) — entries with a tier value outside the allowed set
    missing_confidence = []  # (file,) — entries without a confidence: field
    invalid_confidence = []  # (file, value) — entries with invalid confidence value
    unquoted_yaml = []  # (file, field, value) — frontmatter values with YAML-breaking chars that aren't quoted
    missing_raw_path = []  # (file,) — entries with no raw_path field
    phantom_raw_path = []  # (file, raw_path_value) — raw_path doesn't resolve to a real file
    self_authored_count = 0  # informational — tier self with raw_path omitted, or the older "(none ...)" marker

    REQUIRED_FM_FIELDS = ["title", "date"]  # source_url + ingested_by may be intentionally absent
    VALID_TIERS = {"1", "2", "3", "4", "self"}
    VALID_CONFIDENCE = {"high", "medium", "low"}

    # Icarus schema (frontmatter §1 of icarus-integration-plan).
    # Optional fields, but when present must obey the enum + write-time invariants.
    VALID_VERIFIED = {"unverified", "verified", "temporal", "contradicted", "rolled_back"}
    VALID_TYPE = {"decision", "observation", "attempt", "rollback", "review"}

    # Icarus validation tracking
    invalid_verified = []         # (file, value)
    invalid_type = []             # (file, value)
    missing_contradicted_by = []  # (file,) — verified='contradicted' but no contradicted_by
    missing_revises_on_rollback = []  # (file,) — type='rollback' but no revises
    missing_review_of_on_review = []  # (file,) — type='review' but no review_of
    broken_icarus_ref = []        # (file, field, ref_value) — revises/review_of/contradicted_by/synthesis_of[i] points at non-existent file

    # Spec-enforcement additions (2026-08-13, cycle 2026-08-04-01 retrofit).
    # Root finding of that cycle's semantic lint: "everything the lint script
    # checks is clean; everything it doesn't check has decayed" (168 out-of-enum
    # ingested_by, 26+67 missing lifecycle fields, 52 lint-invisible wikilinks).
    # These close the gap between wiki-frontmatter-best-practices.md and what is
    # actually enforced. All WARN by default; --strict fails only on
    # invalid_ingested_by (a true spec violation) — the presence checks stay
    # warn-only until their backlogs are backfilled.
    VALID_INGESTED_BY = {"claude-code", "clawd", "cli", "human"}
    invalid_ingested_by = []  # (file, value) — out-of-enum ingested_by
    missing_tags = []         # (file,) — no tags: field at all (spec wants >=3; presence is the mechanical check)
    missing_lifecycle = []    # (file, [fields]) — last_reviewed / review_after absent → invisible to /wiki-refresh
    live_wikilinks = []       # (file, count, sample) — [[wikilink]] outside code spans/fences, invisible to the link checker
    # The spec's own "Lint enforcement" promises, unmet until 2026-10-22 (task #177 row 5); warn-only like the rest here
    bad_dates = []            # (file, field, value) — date / last_reviewed / review_after not a YYYY-MM-DD calendar date
    bad_source_url = []       # (file, value) — not http(s):// or internal://
    missing_source = []       # (file, [fields]) — no source_url and/or ingested_by (both required by the spec)
    self_certified = []       # (file,) — verified: verified with no /wiki-verify record in _signals/<slug>.json

    # Body checks (2026-09-02): the mechanical half of the eval rubric —
    # TL;DR present, Related section with >=2 wiki links, >=3 tags, stub
    # marking, numeric claims outside blockquotes. Same code as the
    # wiki-update.py pre-write gate (_entry_checks.py). Here they are the
    # BACKLOG VIEW over existing entries: warn-only (strict does not fail on
    # them until the backlog is backfilled — flipping is one line in the exit
    # block). New entries are hard-gated at write time instead.
    body_issues = []          # (file, [errors], [warnings])

    # Code drift (2026-09-17): `describes`, frontmatter spec v9's content
    # trigger. A prompt to re-read, never a failure (warn-only, even --strict).
    describes_repo = _project_root(topic, topic_root)
    describes_changed = []    # (file, value, detail)
    describes_invalid = []    # (file, value, detail)
    describes_unchecked = []  # (file, value, detail)

    # Standalone pages (2026-09-24, #54): `standalone: "<reason>"` in a page's own
    # frontmatter keeps it off the orphan list (HOME, a hub). No built-in list.
    standalone_decl = {}      # resolved path -> declared value

    # Renamed terms and retirement links (2026-10-14, task #132). Warn-only.
    renamed_terms = load_renamed_terms(topic_root)
    renamed_hits = []         # (file, line_no, old, new, line)
    supersede_bad_target = []  # (file, value, detail) — superseded_by names no entry
    supersede_no_backlink = []  # (file, successor) — the successor never names the retired entry

    # Design pages behind their notes (task #171). Warn-only.
    design_since = {}         # resolved design page -> the day it was last revised (last_reviewed, else date)
    note_day = {}             # resolved note -> its date

    # Hubs behind their tag (task #204): a page's `hub_tag: <tag>` collects every entry carrying that tag. Warn-only.
    hub_pages = {}            # hub file -> its tag
    tagged = {}               # tag -> live entries carrying it

    for f in files:
        try:
            content = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as e:
            broken_links.append((f, "<file read>", str(e), "unreadable"))
            continue

        fm, body = parse_frontmatter(content)
        if "standalone" in fm:
            standalone_decl[f.resolve()] = fm["standalone"].strip()

        # Check required frontmatter
        missing = [k for k in REQUIRED_FM_FIELDS if k not in fm]
        if missing:
            missing_frontmatter.append((f, missing))

        # Code drift: `describes` (a retired entry is out of scope, as for the body checks)
        describes_value = fm.get("describes", "").strip()
        if describes_value and not is_superseded(split_frontmatter(content)[0]):
            kind, detail = check_describes(describes_value, f.relative_to(wiki_root), fm, describes_repo)
            if kind:
                {"changed": describes_changed, "invalid": describes_invalid,
                 "unchecked": describes_unchecked}[kind].append((f, describes_value, detail))

        # Check tier (separate from required FM because we want to track it explicitly)
        tier_value = fm.get("tier", "").strip()

        # Retirement links: a superseded_by names a real entry, and that entry names this one back
        sup = fm.get("superseded_by", "").strip()
        if sup:
            succ = None if sup.startswith("(") else resolve_successor(f, sup, wiki_root)
            if sup.startswith("("):
                supersede_bad_target.append((f, sup, "not a path: name the successor, or drop the field "
                                                      "(it retires the entry)"))
            elif succ is None:
                supersede_bad_target.append((f, sup, "no such entry"))
            elif f.stem not in succ.read_text(encoding="utf-8", errors="replace"):
                supersede_no_backlink.append((f, succ))

        rel_f = f.relative_to(wiki_root)
        full_fm = split_frontmatter(content)[0]
        if fm.get("hub_tag", "").strip():
            hub_pages[f] = fm["hub_tag"].strip().lower()
        if not is_superseded(full_fm):
            tags = full_fm.get("tags")
            for tag in (tags if isinstance(tags, list) else []):
                tagged.setdefault(str(tag).strip().lower(), []).append(f)
        if not is_superseded(split_frontmatter(content)[0]):
            if is_design_page(rel_f, fm):
                since = day(fm.get("last_reviewed")) or day(fm.get("date"))
                if since:
                    design_since[f.resolve()] = since
            elif is_note(rel_f) and day(fm.get("date")):
                note_day[f.resolve()] = day(fm.get("date"))
        if renamed_terms and renamed_terms_in_scope(rel_f, tier_value) \
                and not is_superseded(split_frontmatter(content)[0]):
            for n, old, new, line in renamed_term_hits(content, renamed_terms):
                renamed_hits.append((f, n, old, new, line))
        if not tier_value:
            missing_tier.append(f)
        elif tier_value not in VALID_TIERS:
            invalid_tier.append((f, tier_value))

        # Check confidence
        conf_value = fm.get("confidence", "").strip()
        if not conf_value:
            missing_confidence.append(f)
        elif conf_value not in VALID_CONFIDENCE:
            invalid_confidence.append((f, conf_value))

        # Spec enforcement (2026-08-13): ingested_by enum
        ib_value = fm.get("ingested_by", "").strip()
        if ib_value and ib_value not in VALID_INGESTED_BY:
            invalid_ingested_by.append((f, ib_value))
        for date_field in ("date", "last_reviewed", "review_after"):
            dv = fm.get(date_field, "").strip()
            if dv and not _iso_date(dv):
                bad_dates.append((f, date_field, dv))
        su = fm.get("source_url", "").strip()
        if su and not su.startswith(("http://", "https://", "internal://")):
            bad_source_url.append((f, su))
        absent = [k for k in ("source_url", "ingested_by") if not fm.get(k, "").strip()]
        if absent and not is_exempt(f, fm, wiki_root=wiki_root):  # README, HOME and hubs are out of the spec's scope
            missing_source.append((f, absent))
        if fm.get("verified", "").strip() == "verified" and not _verify_record(topic_root, f.stem):
            self_certified.append(f)

        # Spec enforcement: tags presence (>=3 items is the spec; presence is the mechanical half)
        if "tags" not in fm:
            missing_tags.append(f)

        # Body checks (see body_issues above). System/hub pages and
        # framework-contract docs are exempt.
        if not is_exempt(f, fm, wiki_root=wiki_root):
            _tags_raw = fm.get("tags")
            _tags = None
            if _tags_raw is not None:
                _tags = [t.strip().strip("\"'") for t in _tags_raw.strip().strip("[]").split(",") if t.strip()]
            # Quotes are checked against the raw when it resolves to text (2026-09-23).
            _rp = fm.get("raw_path", "").strip()
            _raw_file = None
            if _rp and not _rp.startswith("("):
                _raw_file = next((c for c in (topic_root / _rp, wiki_root / _rp) if c.exists()), None)
            _chk = check_entry_body(body, tags=_tags, tier=tier_value or None,
                                    raw_text=read_raw_text(_raw_file) if _raw_file else None, kind=fm.get("kind"))
            if _chk["errors"] or _chk["warnings"]:
                body_issues.append((f, _chk["errors"], _chk["warnings"]))

        # Spec enforcement: lifecycle fields — without both, /wiki-refresh can never surface the entry
        lifecycle_gap = [k for k in ("last_reviewed", "review_after") if k not in fm]
        if lifecycle_gap:
            missing_lifecycle.append((f, lifecycle_gap))

        # Spec enforcement: live [[wikilink]] syntax. The markdown link checker
        # above cannot see these, so "0 broken links" was silently incomplete for
        # any file using them. Fenced blocks and inline code spans are stripped
        # first — a backticked/quoted [[...]] is a syntax MENTION, not a link, and
        # must NOT be flagged (10 such files existed when this check was added).
        body_no_code = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        body_no_code = re.sub(r"`[^`\n]*`", "", body_no_code)
        # Blockquote lines are verbatim SOURCE text in this wiki (principle 5/8)
        # — a [[...]] inside one is the source's own syntax, not our live link.
        body_no_code = "\n".join(l for l in body_no_code.splitlines()
                                 if not l.lstrip().startswith(">"))
        wl_matches = [m for m in re.findall(r"\[\[([^\[\]\n]+)\]\]", body_no_code)
                      if m.strip() and not m.startswith(" ")]
        if wl_matches:
            live_wikilinks.append((f, len(wl_matches), wl_matches[0][:60]))

        # Check raw_path — load-bearing for the no-deletion rule
        # (see wiki/best-practices/memory-architecture-best-practices.md Principle 2 carve-out).
        # Resolution attempts: as-is from CWD, then topic_root, then wiki_root.
        # "(none — self-authored)" or other parenthetical markers are explicit no-raw flags and skip the check.
        raw_path_value = fm.get("raw_path", "").strip()
        if not raw_path_value:
            if tier_value.strip("\"'") == "self":
                self_authored_count += 1  # the spec: a self-authored entry omits raw_path (v8, 2026-09-15)
            else:
                missing_raw_path.append(f)
        elif raw_path_value.startswith("("):
            # Explicit no-raw marker (e.g., "(none — self-authored)")
            self_authored_count += 1
        else:
            candidates = [
                Path(raw_path_value),
                topic_root / raw_path_value,
                wiki_root / raw_path_value,
            ]
            if not any(c.exists() for c in candidates):
                phantom_raw_path.append((f, raw_path_value))

        # Frontmatter LOADABILITY — does the YAML block parse at all? Checked on
        # the RAW text via the shared checker (2026-09-08). The previous check
        # here inspected the PARSED title, after parse_frontmatter() had already
        # stripped the quotes, so a correctly quoted `title: "A: B"` was flagged
        # and an unquoted `description: x: y` in a skill never was.
        for sev, code, detail in check_frontmatter_loadable(content):
            unquoted_yaml.append((f, f"{sev} {code}", detail))

        # Check icarus schema fields (optional, but invariants apply when present)
        verified_value = fm.get("verified", "").strip()
        if verified_value and verified_value not in VALID_VERIFIED:
            invalid_verified.append((f, verified_value))

        type_value = fm.get("type", "").strip()
        if type_value and type_value not in VALID_TYPE:
            invalid_type.append((f, type_value))

        contradicted_by = fm.get("contradicted_by", "").strip()
        revises = fm.get("revises", "").strip()
        review_of = fm.get("review_of", "").strip()

        # Invariant: verified='contradicted' requires contradicted_by
        if verified_value == "contradicted" and not contradicted_by:
            missing_contradicted_by.append(f)
        # Invariant: type='rollback' requires revises
        if type_value == "rollback" and not revises:
            missing_revises_on_rollback.append(f)
        # Invariant: type='review' requires review_of
        if type_value == "review" and not review_of:
            missing_review_of_on_review.append(f)

        # Reference integrity: revises / review_of / contradicted_by must resolve to existing files
        for ref_field, ref_value in (("revises", revises), ("review_of", review_of), ("contradicted_by", contradicted_by)):
            if not ref_value:
                continue
            # Resolve relative to the entry's folder (same as markdown link semantics)
            ref_resolved = resolve_link(f, ref_value)
            if ref_resolved is None or not ref_resolved.exists():
                broken_icarus_ref.append((f, ref_field, ref_value))

        # synthesis_of: list of slugs (project entry distilling research entries).
        # YAML inline-list parsed as "[a.md, b.md, c.md]" or block-list across lines.
        # Our parse_frontmatter() returns the raw value as a string; detect both forms.
        synthesis_of_raw = fm.get("synthesis_of", "").strip()
        synthesis_refs = []
        if synthesis_of_raw:
            # Inline form: [item1, item2, ...]
            if synthesis_of_raw.startswith("[") and synthesis_of_raw.endswith("]"):
                inner = synthesis_of_raw[1:-1]
                synthesis_refs = [s.strip().strip("\"' ") for s in inner.split(",") if s.strip()]
            else:
                # Single value treated as one ref
                synthesis_refs = [synthesis_of_raw.strip("\"' ")]
        for ref_value in synthesis_refs:
            if not ref_value:
                continue
            ref_resolved = resolve_link(f, ref_value)
            if ref_resolved is None or not ref_resolved.exists():
                broken_icarus_ref.append((f, "synthesis_of", ref_value))

        # Check links. Fenced blocks and inline code spans are stripped first
        # (2026-09-02): a `[Title](slug.md)` inside backticks is a syntax
        # MENTION — e.g. a troubleshooting entry documenting the link form —
        # not a link, and was being reported as broken. Same rule the
        # wikilink check above already applies.
        content_no_code = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        content_no_code = re.sub(r"`[^`\n]*`", "", content_no_code)
        for link_text, target in extract_links(content_no_code):
            # Only check links that look like .md or directory paths
            if not (target.endswith(".md") or target.endswith("/") or "/" in target):
                continue
            resolved = resolve_link(f, target)
            if resolved is None:
                broken_links.append((f, link_text, target, "could not resolve path"))
                continue
            if resolved not in file_set:
                # Check if it's a non-md file that exists (e.g., README.md outside wiki)
                if not resolved.exists():
                    broken_links.append((f, link_text, target, "file not found"))
                continue
            # Track for inbound counting
            incoming_count[resolved] += 1
            outgoing_links[f.resolve()].append(resolved)

        # Check stale pending mentions (our own notes only, see stale_pending_lines)
        for line_no, line in stale_pending_lines(content, own=tier_value.strip("\"'") == "self"):
            stale_pending.append((f, line_no, line))

    # Pass 3: orphans — files with zero inbound links. A retired entry
    # (`superseded_by`) is expected to lose its links to its successor. A page
    # that declares `standalone: "<reason>"` is listed apart with its reason; a
    # declaration with no reason (blank, true, yes) is not honoured.
    orphans = []              # [file]
    standalone = []           # (file, reason)
    standalone_no_reason = {}  # file -> the declared value
    for f in files:
        if incoming_count[f.resolve()] or is_superseded(
                split_frontmatter(f.read_text(encoding="utf-8", errors="replace"))[0]):
            continue
        declared = standalone_decl.get(f.resolve())
        if declared is None or declared.lower() in {"false", "no"}:
            orphans.append(f)
        elif declared.lower() in {"", "true", "yes"}:
            orphans.append(f)
            standalone_no_reason[f] = declared
        else:
            standalone.append((f, declared))

    # Pass 4: design pages behind their notes — a note linked either way, dated after the page's last revision
    design_behind = []        # (file, since, [(note_file, note_day)] newest first)
    for d_res, since in design_since.items():
        linked = set(outgoing_links[d_res]) | {n for n in note_day if d_res in outgoing_links.get(n, ())}
        newer = sorted(((file_map[n], note_day[n]) for n in linked if n in note_day and note_day[n] > since),
                       key=lambda t: (t[1], t[0].name), reverse=True)
        if newer:
            design_behind.append((file_map[d_res], since, newer))
    design_behind.sort(key=lambda t: (-len(t[2]), t[0].relative_to(wiki_root).as_posix()))

    # Pass 5: backlink blocks against the links (task #240). Warn-only.
    backlink_blocks = backlink_blocks_out_of_step(wiki_root, [f for f in files if not f.name.startswith(".")])

    # Render report
    installed_fm_issues, installed_fm_scanned = scan_installed_frontmatter()
    qmd_status = qmd_index_coverage(wiki_root)

    # A check that inspected nothing never reads clean (task #133, from the Ruflo deep dive): each part of
    # the run that checked zero items is named at the top, and the run exits 3.
    not_checked = []
    if not files:
        not_checked.append(f"0 entries scanned under {wiki_root}: every section below is empty because nothing "
                           "was read, not because the wiki is clean")
    if qmd_status["state"] == "missing":
        not_checked.append("search index: `qmd` is not on PATH")
    elif qmd_status["state"] == "not-a-collection":
        not_checked.append("search index: this wiki is not a qmd collection, so search finds nothing here")
    elif qmd_status["state"] == "error":
        not_checked.append(f"search index: qmd could not be asked ({qmd_status['detail']})")
    elif qmd_status["indexed"] == 0:
        not_checked.append("search index: EMPTY, 0 files indexed")
    if not installed_fm_scanned:
        not_checked.append("installed skills: none found under ~/.claude, so their frontmatter was not checked")

    out = []
    out.append(f"# Wiki Lint Report — {topic}")
    out.append("")
    if not_checked:
        out.append("**⚠️ NOT FULLY CHECKED** (exit 3):")
        out += [f"- {reason}" for reason in not_checked]
        out.append("")
    out.append(f"**Generated**: {datetime.now().astimezone().isoformat(timespec='minutes')}")
    out.append(f"**Files scanned**: {len(files)}")
    out.append(f"**Broken links**: {len(broken_links)}")
    out.append(f"**Orphan pages**: {len(orphans)}")
    out.append(f"**Standalone pages**: {len(standalone)}")
    out.append(f"**Stale 'pending' mentions**: {len(stale_pending)}")
    out.append(f"**Missing frontmatter fields**: {len(missing_frontmatter)}")
    out.append(f"**Missing tier**: {len(missing_tier)}")
    out.append(f"**Invalid tier values**: {len(invalid_tier)}")
    out.append(f"**Missing confidence**: {len(missing_confidence)}")
    out.append(f"**Invalid confidence**: {len(invalid_confidence)}")
    out.append(f"**Unquoted YAML values**: {len(unquoted_yaml)}")
    out.append(f"**Missing `raw_path`**: {len(missing_raw_path)}")
    out.append(f"**Phantom `raw_path` (file or folder does not exist)**: {len(phantom_raw_path)}")
    out.append(f"**Self-authored (no raw)**: {self_authored_count}")
    icarus_total = (len(invalid_verified) + len(invalid_type) + len(missing_contradicted_by)
                    + len(missing_revises_on_rollback) + len(missing_review_of_on_review)
                    + len(broken_icarus_ref))
    out.append(f"**Icarus schema issues**: {icarus_total}"
               + (f" (invalid_verified={len(invalid_verified)}, invalid_type={len(invalid_type)}, "
                  f"missing_contradicted_by={len(missing_contradicted_by)}, "
                  f"missing_revises_on_rollback={len(missing_revises_on_rollback)}, "
                  f"missing_review_of_on_review={len(missing_review_of_on_review)}, "
                  f"broken_icarus_ref={len(broken_icarus_ref)})" if icarus_total else ""))
    spec_total = (len(invalid_ingested_by) + len(missing_tags)
                  + len(missing_lifecycle) + len(live_wikilinks)
                  + len(bad_dates) + len(bad_source_url) + len(missing_source) + len(self_certified))
    out.append(f"**Spec enforcement (added 2026-08-13)**: "
               f"invalid `ingested_by`={len(invalid_ingested_by)}, "
               f"missing `tags`={len(missing_tags)}, "
               f"missing lifecycle fields={len(missing_lifecycle)}, "
               f"files with live wikilinks={len(live_wikilinks)}, "
               f"dates not ISO={len(bad_dates)}, source_url form={len(bad_source_url)}, "
               f"missing source_url/ingested_by={len(missing_source)}, self-certified={len(self_certified)}")
    body_err_files = sum(1 for _f, e, _w in body_issues if e)
    body_warn_files = sum(1 for _f, e, w in body_issues if w and not e)
    out.append(f"**Body checks (added 2026-09-02)**: "
               f"entries failing a hard rule={body_err_files}, warnings-only={body_warn_files}")
    out.append(f"**Code drift (`describes`)**: changed={len(describes_changed)}, "
               f"invalid={len(describes_invalid)}, not checked={len(describes_unchecked)}")
    out.append(f"**Design pages behind their notes**: {len(design_behind)}")
    out.append(f"**Renamed terms left**: {len(renamed_hits)}"
               + ("" if renamed_terms else " (no renamed-terms table)" if renamed_terms is None
                  else " (the renamed-terms table has no rows)"))
    out.append(f"**Retirement links (`superseded_by`)**: no such entry={len(supersede_bad_target)}, "
               f"successor does not name it back={len(supersede_no_backlink)}")
    hub_missing = []          # (hub, tag, entries it does not link)
    for hub, tag in sorted(hub_pages.items()):
        try:
            hub_text = hub.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        linked = {p for _, t in extract_links(hub_text) for p in [resolve_link(hub, t)] if p}
        missing_here = [e for e in tagged.get(tag, []) if e != hub and e.resolve() not in linked]
        hub_missing.append((hub, tag, missing_here))
    out.append(f"**Hubs behind their tag**: {sum(len(m) for _, _, m in hub_missing)}"
               + ("" if hub_pages else " (no page declares `hub_tag`)"))
    out.append(f"**Backlink blocks out of step**: {len(backlink_blocks)} page(s) "
               f"(extra {sum(len(r['extra']) for r in backlink_blocks)}, "
               f"missing {sum(len(r['missing']) for r in backlink_blocks)})")
    if on_cards:
        out.append(f"**Task cards (`tasks/`)**: {len(task_problems)} rule breach(es)")
    out.append("")
    out.append("---")
    out.append("")

    if on_cards:
        out.append("## 🗂️ Task cards")
        out.append("")
        out.append("_None — the seven task rules hold._" if not task_problems
                   else "Fix each by hand or with `wiki-tasks.py`; `wiki-tasks.py check` re-runs this.")
        out += [f"- {p}" for p in task_problems]
        out.append("")

    # Section: broken links
    out.append("## 🔗 Broken Links")
    out.append("")
    if not broken_links:
        out.append("_None — all internal links resolve._")
    else:
        for f, link_text, target, reason in broken_links:
            rel = f.relative_to(wiki_root)
            out.append(f"- **{rel.as_posix()}** → `{target}` ({reason})")
            if link_text:
                out.append(f"  link text: \"{link_text[:80]}\"")
    out.append("")

    # Section: orphans
    out.append("## 🏝️ Orphan Pages (no inbound links)")
    out.append("")
    if not orphans:
        out.append("_None — every page has an inbound link or declares itself standalone._")
    else:
        out.append("These pages are not linked from any other wiki entry. Either:")
        out.append("- Add a backlink from a related entry, OR")
        out.append("- If the page stands alone by design (a landing page, a hub), declare it in its own frontmatter: "
                   "`standalone: \"<reason>\"` (frontmatter spec). A declaration needs the reason.")
        out.append("")
        for f in orphans:
            rel = f.relative_to(wiki_root)
            if f in standalone_no_reason:
                out.append(f"- `{rel.as_posix()}` — its `standalone:` carries no reason "
                           f"(`{standalone_no_reason[f] or '(blank)'}`), so it is not honoured: give the reason")
            else:
                out.append(f"- `{rel.as_posix()}`")
    out.append("")

    # Section: standalone pages (2026-09-24, #54)
    out.append("## 🧭 Standalone Pages (declared, no inbound link needed)")
    out.append("")
    if not standalone:
        out.append("_None — no page without inbound links declares `standalone:`._")
    else:
        out.append("Each page's frontmatter carries `standalone: \"<reason>\"`, so it is not an orphan. "
                   "Check the reason still holds.")
        out.append("")
        for f, reason in standalone:
            out.append(f"- `{f.relative_to(wiki_root).as_posix()}` — {reason}")
    out.append("")

    # Section: stale pending
    out.append("## ⏳ Stale 'Pending' Mentions")
    out.append("")
    out.append("These lines mention pending/awaiting/not-built state. Verify they're still accurate — if the underlying state changed (item ingested, feature built), update the text.")
    out.append("")
    if not stale_pending:
        out.append("_None found._")
    else:
        for f, line_no, line in stale_pending:
            rel = f.relative_to(wiki_root)
            out.append(f"- `{rel.as_posix()}:{line_no}` — {line}")
    out.append("")

    # Section: missing frontmatter
    out.append("## 📋 Missing Frontmatter Fields")
    out.append("")
    if not missing_frontmatter:
        out.append("_All files have required frontmatter (title, date)._")
    else:
        for f, missing in missing_frontmatter:
            rel = f.relative_to(wiki_root)
            out.append(f"- `{rel.as_posix()}` — missing: {', '.join(missing)}")
    out.append("")

    # Section: source quality tiers
    out.append("## 🎯 Source Quality Tiers")
    out.append("")
    if not missing_tier and not invalid_tier:
        out.append("_All entries have a valid tier (1=primary, 2=vendor, 3=expert, 4=community, self=our own)._")
    else:
        if missing_tier:
            out.append(f"**Missing tier ({len(missing_tier)} files):** add `tier: 1|2|3|4|self` to frontmatter.")
            for f in missing_tier:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if invalid_tier:
            out.append(f"**Invalid tier values ({len(invalid_tier)} files):** must be one of `1, 2, 3, 4, self`.")
            for f, value in invalid_tier:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — got `{value}`")
            out.append("")
    out.append("")

    # Section: confidence
    out.append("## 🔍 Entry Confidence")
    out.append("")
    if not missing_confidence and not invalid_confidence:
        out.append("_All entries have valid confidence (high/medium/low)._")
    else:
        if missing_confidence:
            out.append(f"**Missing confidence ({len(missing_confidence)} files):** add `confidence: high|medium|low` to frontmatter.")
            for f in missing_confidence:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if invalid_confidence:
            out.append(f"**Invalid confidence ({len(invalid_confidence)} files):** must be `high`, `medium`, or `low`.")
            for f, value in invalid_confidence:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — got `{value}`")
            out.append("")
    out.append("")

    # Section: frontmatter loadability (formerly "unquoted YAML values")
    out.append("## ⚠️ Frontmatter Loadability (unquoted YAML)")
    out.append("")
    if not unquoted_yaml:
        out.append("_Every entry's frontmatter block parses as YAML._")
    else:
        out.append(f"**{len(unquoted_yaml)} finding(s)** — an unparseable frontmatter block makes a YAML loader drop EVERY field, not just the bad one. Quote any value containing `: ` or ` #` (double quotes, escape inner `\"`).")
        out.append("")
        for f, code, detail in unquoted_yaml:
            rel = f.relative_to(wiki_root)
            out.append(f"- `{rel.as_posix()}` — {code}: {detail}")
    out.append("")

    # Section: installed skills / agents — same loadability check over the
    # copies Claude Code actually loads (~/.claude/skills/*/SKILL.md and
    # ~/.claude/agents/*.md). Not wiki entries, but the 2026-09-06 finding was
    # exactly here: three shipped artifacts silently listed by H1 for months.
    out.append("## 🧩 Installed Skill / Agent Frontmatter Loadability")
    out.append("")
    if not installed_fm_issues and installed_fm_scanned:
        out.append(f"_All {installed_fm_scanned} installed SKILL.md / agent files parse._")
    elif not installed_fm_scanned:
        out.append("_No installed skills/agents found under ~/.claude — skipped._")
    else:
        out.append(f"**{len(installed_fm_issues)} finding(s)** across {installed_fm_scanned} installed files. A skill in this state only runs when typed by name; it never triggers by description. Fix the source in the bootstrap package and re-run the installer (`install-wiki.ps1 -RefreshOnly`).")
        out.append("")
        for p, code, detail in installed_fm_issues:
            out.append(f"- `{p}` — {code}: {detail}")
    out.append("")

    # Section: search index coverage — indexed file count vs files on disk.
    # Taskesen (agentic-design research/orchestration, 2026-09-06): encoding or
    # pattern problems make an indexer skip whole documents SILENTLY; the only
    # cheap detector is a count. A check that finds zero items must fail loudly.
    out.append("## 🔎 Search Index Coverage (qmd)")
    out.append("")
    if qmd_status["state"] == "missing":
        out.append("_`qmd` not on PATH — skipped. `/wiki-search` will not work on this machine._")
    elif qmd_status["state"] == "not-a-collection":
        out.append(f"_This wiki is NOT a qmd collection — `/wiki-search` returns nothing here. Register it: `qmd collection add \"{wiki_root}\"` (then `{reindex_command()}`)._")
    elif qmd_status["state"] == "error":
        out.append(f"_Could not query qmd: {qmd_status['detail']}_")
    else:
        indexed, on_disk = qmd_status["indexed"], qmd_status["on_disk"]
        if indexed == 0:
            out.append(f"**Index is EMPTY** — 0 files indexed vs {on_disk} on disk. Run `{reindex_command()}`.")
        elif indexed == on_disk:
            out.append(f"_{indexed} files indexed = {on_disk} `.md` files on disk._")
        else:
            out.append(f"**Mismatch**: {indexed} files indexed vs {on_disk} `.md` files on disk (Δ {on_disk - indexed:+d}). Usually staleness (`qmd update`), but a persistent gap after an update means files are being skipped — check encodings and the collection pattern.")
    out.append("")

    # Section: raw_path integrity
    out.append("## 📁 `raw_path` Integrity (load-bearing for no-deletion rule)")
    out.append("")
    out.append("Every wiki entry is a paged-in view of an immutable raw source. `raw_path` must point to a real file in `<topic>/raw/` — or a folder there, for an entry over several files such as a code-change summary (`raw/code-changes/<date>-<change>/`) — or be left out on a self-authored entry (`tier: self`), where the older explicit marker `(none — self-authored)` means the same (frontmatter spec). If `raw_path` is missing or phantom, the entry's information cannot be re-derived if the wiki entry is ever deleted, compacted, or migrated. See `wiki/best-practices/memory-architecture-best-practices.md` Principle 2 carve-out.")
    out.append("")
    out.append(f"_Stats_: {self_authored_count} self-authored (no raw), {len(missing_raw_path)} missing field, {len(phantom_raw_path)} phantom (file not found).")
    out.append("")
    if not missing_raw_path and not phantom_raw_path:
        out.append("_All non-self-authored entries have a valid `raw_path` resolving to an existing file or folder._")
    else:
        if missing_raw_path:
            out.append(f"### Missing `raw_path` field ({len(missing_raw_path)} entries)")
            out.append("")
            out.append("Entries that are not self-authored (`tier` other than `self`) and have no `raw_path`. Add the path to the preserved raw source; an entry that is really our own synthesis should carry `tier: self`.")
            out.append("")
            for f in missing_raw_path:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if phantom_raw_path:
            out.append(f"### Phantom `raw_path` ({len(phantom_raw_path)} entries)")
            out.append("")
            out.append("Entries with `raw_path` pointing to a non-existent file. Either re-fetch the source into `raw/` or correct the path. **Do not delete these entries** — they are the only surviving copy of their information.")
            out.append("")
            for f, value in phantom_raw_path:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` → `{value}`")
            out.append("")
    out.append("")

    # Section: icarus schema (truth-status + lineage)
    out.append("## 🧬 Icarus Schema (truth-status + lineage)")
    out.append("")
    out.append("Fields adopted from icarus-memory-infra (MIT schema lift). See the icarus integration plan (llm-wiki-bootstrap notebook, `project/decisions/icarus-integration-plan-2026-05-21.md`) §1 and §7. These checks WARN by default; pass `--strict` to fail the run on any of these (CI mode).")
    out.append("")
    if icarus_total == 0:
        out.append("_All icarus-schema fields valid (or absent)._")
    else:
        if invalid_verified:
            out.append(f"### Invalid `verified` values ({len(invalid_verified)})")
            out.append("")
            out.append("Must be one of `unverified | verified | contradicted | rolled_back` (or omit the field entirely).")
            out.append("")
            for f, v in invalid_verified:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — got `{v}`")
            out.append("")
        if invalid_type:
            out.append(f"### Invalid `type` values ({len(invalid_type)})")
            out.append("")
            out.append("Must be one of `decision | observation | attempt | rollback | review` (or omit).")
            out.append("")
            for f, v in invalid_type:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — got `{v}`")
            out.append("")
        if missing_contradicted_by:
            out.append(f"### `verified='contradicted'` missing `contradicted_by` ({len(missing_contradicted_by)})")
            out.append("")
            out.append("If you mark an entry as contradicted, you must point at the newer entry that contradicts it (so retrieval can present both sides).")
            out.append("")
            for f in missing_contradicted_by:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if missing_revises_on_rollback:
            out.append(f"### `type='rollback'` missing `revises` ({len(missing_revises_on_rollback)})")
            out.append("")
            out.append("A rollback entry must point at the verified ancestor it restores via `revises:`.")
            out.append("")
            for f in missing_revises_on_rollback:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if missing_review_of_on_review:
            out.append(f"### `type='review'` missing `review_of` ({len(missing_review_of_on_review)})")
            out.append("")
            out.append("A review entry must point at the audited target via `review_of:`.")
            out.append("")
            for f in missing_review_of_on_review:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            out.append("")
        if broken_icarus_ref:
            out.append(f"### Broken icarus-ref ({len(broken_icarus_ref)})")
            out.append("")
            out.append("`revises`, `review_of`, and `contradicted_by` must each point at an existing wiki entry.")
            out.append("")
            for f, field, value in broken_icarus_ref:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — `{field}: {value}` (file not found)")
            out.append("")
    out.append("")

    # Section: spec enforcement (2026-08-13 retrofit)
    out.append("## 📐 Spec Enforcement (frontmatter spec vs reality)")
    out.append("")
    out.append("Added 2026-08-13 (cycle 2026-08-04-01 retrofit) after that cycle's semantic lint found the spec's unenforced fields had silently decayed at scale while every enforced field stayed clean. `invalid_ingested_by` fails `--strict`; the presence checks warn only (backfill their backlogs first — see that cycle's refresh report).")
    out.append("")
    if spec_total == 0:
        out.append("_All spec-enforcement checks clean._")
    else:
        if invalid_ingested_by:
            out.append(f"### Invalid `ingested_by` ({len(invalid_ingested_by)})")
            out.append("")
            out.append("Must be one of `claude-code | clawd | cli | human`. Cycle provenance belongs in `cycle_id:` / `origin:`, not here.")
            out.append("")
            for f, v in invalid_ingested_by:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — got `{v}`")
            out.append("")
        if missing_tags:
            out.append(f"### Missing `tags` ({len(missing_tags)})")
            out.append("")
            out.append("Spec requires >=3 tags; these entries have no `tags:` field at all.")
            out.append("")
            for f in missing_tags[:30]:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}`")
            if len(missing_tags) > 30:
                out.append(f"- … and {len(missing_tags) - 30} more")
            out.append("")
        if missing_lifecycle:
            out.append(f"### Missing lifecycle fields ({len(missing_lifecycle)})")
            out.append("")
            out.append("Entries missing `last_reviewed` and/or `review_after` are structurally invisible to `/wiki-refresh` — they can never be flagged as stale. Backfill with `last_reviewed: <today>` + tier-cadence `review_after` (t1=1mo, t2/t3=2mo, t4 and self=3mo — frontmatter spec, review cadence).")
            out.append("")
            for f, gap in missing_lifecycle[:30]:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — missing {', '.join(gap)}")
            if len(missing_lifecycle) > 30:
                out.append(f"- … and {len(missing_lifecycle) - 30} more")
            out.append("")
        if live_wikilinks:
            out.append(f"### Live `[[wikilink]]` syntax ({len(live_wikilinks)} files)")
            out.append("")
            out.append("These links are invisible to the broken-link checker above — a \"0 broken links\" result does not cover them. Convert to bare-slug markdown links (`[text](slug.md)`) and run `wiki-fix-links.py`. Backticked/fenced `[[…]]` (syntax mentions) are already excluded; if a listed match is still a prose mention rather than a link, leave it and flag here as false-positive.")
            out.append("")
            for f, n, sample in live_wikilinks:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — {n} match(es), first: `[[{sample}]]`")
            out.append("")
        # 2026-10-22 (task #177 row 5): the rest of the spec's "Lint enforcement" list
        for heading, why, rows in (
                ("Dates not in ISO form", "`date`, `last_reviewed` and `review_after` are `YYYY-MM-DD` calendar dates "
                 "(frontmatter spec, required fields); `/wiki-refresh` compares them as dates.",
                 [f"`{f.relative_to(wiki_root).as_posix()}` — `{fld}: {v}`" for f, fld, v in bad_dates]),
                ("`source_url` not http(s):// or internal://", "The spec's source_url conventions: a full "
                 "`https://...` URL, or `internal://<kind>/<date>-<slug>` for our own pages.",
                 [f"`{f.relative_to(wiki_root).as_posix()}` — got `{v}`" for f, v in bad_source_url]),
                ("Missing `source_url` / `ingested_by`", "Both are required fields in the frontmatter spec.",
                 [f"`{f.relative_to(wiki_root).as_posix()}` — missing {', '.join(m)}" for f, m in missing_source]),
                ("`verified: verified` with no verify record", "No self-certification (spec, write-time invariant "
                 "1): only `/wiki-verify` sets it, and it records who and when in `_signals/<slug>.json`. Run "
                 "`/wiki-verify <slug>`, or take the field out.",
                 [f"`{f.relative_to(wiki_root).as_posix()}`" for f in self_certified])):
            if rows:
                out.append(f"### {heading} ({len(rows)})")
                out.append("")
                out.append(why)
                out.append("")
                out.extend(f"- {r}" for r in rows[:30])
                if len(rows) > 30:
                    out.append(f"- … and {len(rows) - 30} more")
                out.append("")
    out.append("")

    # Section: body checks (2026-09-02)
    out.append("## 📝 Body Checks (mechanical half of the eval rubric)")
    out.append("")
    out.append("Added 2026-09-02. The eval rubric's structural rules (TL;DR present, `## Related` with >=2 wiki links, >=3 tags, entries under 30 lines tagged `stub`, numbers quoted + attributed rather than paraphrased) were prose-only and self-scored by the agent that wrote the entry. They are now checked by `_entry_checks.py` — the same code `wiki-update.py` runs as a hard pre-write gate on every NEW entry. This section is the backlog view over EXISTING entries: warn-only, tier-`self` entries get warnings instead of errors for the Related rule. Fix by editing the entry, not by relaxing the rule; a genuinely exempt page belongs in `_entry_checks.SYSTEM_STEMS` or carries `framework-contract: true`.")
    out.append("")
    if not body_issues:
        out.append("_All entries pass the body checks._")
    else:
        hard = [(f, e, w) for f, e, w in body_issues if e]
        soft = [(f, e, w) for f, e, w in body_issues if not e]
        if hard:
            out.append(f"### Failing a hard rule ({len(hard)} entries)")
            out.append("")
            out.append("These would be REFUSED by `wiki-update.py` if filed today.")
            out.append("")
            for f, e, w in hard[:60]:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — " + "; ".join(e))
            if len(hard) > 60:
                out.append(f"- … and {len(hard) - 60} more")
            out.append("")
        if soft:
            out.append(f"### Warnings only ({len(soft)} entries)")
            out.append("")
            for f, e, w in soft[:40]:
                rel = f.relative_to(wiki_root)
                out.append(f"- `{rel.as_posix()}` — " + "; ".join(w))
            if len(soft) > 40:
                out.append(f"- … and {len(soft) - 40} more")
            out.append("")
    out.append("")

    # Section: code drift (2026-09-17)
    out.append("## 🔄 Code Drift (`describes`)")
    out.append("")
    out.append("A `project/` entry about code names it in `describes: <path>[@<commit>]` (the frontmatter spec), resolved against the project's repo: the registry entry's `project_root`, or the folder above an in-project `llm-wiki/`. \"Changed\" means the code moved on since the entry was read: re-read the entry, correct it if needed, then bump `last_reviewed` and pin the current commit. It does not mean the entry is wrong; a rename or a move fires it too. Warn-only, even with `--strict`.")
    out.append("")
    if not (describes_changed or describes_invalid or describes_unchecked):
        out.append("_No drift: every `describes` target is unchanged (or no entry carries the field)._")
        out.append("")
    for title, rows, note in (
            ("Code changed — re-read the entry", describes_changed, None),
            ("Invalid `describes`", describes_invalid, "The field itself is wrong: fix the path or the commit, or remove the field."),
            ("Not checked", describes_unchecked, "No repo to compare against: add `project_root` to this notebook's registry entry, or remove the field.")):
        if not rows:
            continue
        out.append(f"### {title} ({len(rows)})")
        out.append("")
        if note:
            out.append(note)
            out.append("")
        for f, value, detail in rows:
            rel = f.relative_to(wiki_root)
            out.append(f"- `{rel.as_posix()}` — `{value}`: {detail}")
        out.append("")
    out.append("")

    # Section: design pages behind their notes (2026-10-18, task #171)
    out.append("## 🧭 Design Pages Behind Their Notes")
    out.append("")
    out.append("A design page (under `project/architecture/` or `project/components/`, or any page marked "
               "`kind: living`; a design-folder page marked another kind is skipped) that a decision, change or troubleshooting note links to, or that links to one, "
               "where the note is dated after the page's `last_reviewed` (else its `date`). The note may have changed "
               "what the page describes: read each note, rewrite the parts of the page it makes untrue, then set the "
               "page's `last_reviewed` to today. A backlink line is not a revision. Warn-only.")
    out.append("")
    if not design_behind:
        out.append("_None: every design page is as new as the notes linked to it._")
    for f, since, newer in design_behind:
        n = len(newer)
        out.append(f"- `{f.relative_to(wiki_root).as_posix()}` — {n} newer note{'s' if n != 1 else ''} since {since}: "
                   + ", ".join(f"`{nf.relative_to(wiki_root).as_posix()}` ({nd})" for nf, nd in newer[:5])
                   + (f", and {n - 5} more" if n > 5 else ""))
    out.append("")

    # Section: renamed terms (2026-10-14, task #132)
    out.append("## 🏷️ Renamed Terms Left")
    out.append("")
    out.append(f"Old names from the notebook's `{RENAMED_TERMS_FILE.as_posix()}` table (one row per old name: "
               "`| Old name | New name | Since | Note |`) still used in our own pages (`tier: self` or under "
               "`project/`, decision entries excepted); fenced code, `>` quotes, link targets and frontmatter are not read (inline code is). "
               "Use the new name. Warn-only.")
    out.append("")
    if renamed_terms is None:
        out.append(f"_Not checked: this notebook has no `{RENAMED_TERMS_FILE.as_posix()}`._")
    elif not renamed_terms:
        out.append(f"_Not checked: `{RENAMED_TERMS_FILE.as_posix()}` has no rows._")
    elif not renamed_hits:
        out.append(f"_None: no page uses any of the {len(renamed_terms)} old name(s)._")
    else:
        for f, n, old, new, line in renamed_hits:
            out.append(f"- `{f.relative_to(wiki_root).as_posix()}:{n}` — \"{old}\" → use \"{new}\": {line}")
    out.append("")

    # Section: retirement links (2026-10-14, task #132)
    out.append("## 🪦 Retirement Links (`superseded_by`)")
    out.append("")
    out.append("A retired entry's `superseded_by` must name a real entry, and that successor must name the retired one "
               "back (a link or its slug), so either page leads to the other (the frontmatter spec, \"On retirement\"). "
               "Warn-only.")
    out.append("")
    if not (supersede_bad_target or supersede_no_backlink):
        out.append("_None: every `superseded_by` names a real entry that names it back (or no entry is retired)._")
    for f, value, detail in supersede_bad_target:
        out.append(f"- `{f.relative_to(wiki_root).as_posix()}` — `superseded_by: {value}`: {detail}")
    for f, succ in supersede_no_backlink:
        out.append(f"- `{f.relative_to(wiki_root).as_posix()}` — its successor "
                   f"`{succ.relative_to(wiki_root.resolve()).as_posix()}` does not name it back: add a link to it")
    out.append("")

    # Section: hubs behind their tag (2026-10-23, task #204)
    out.append("## 🧭 Hubs Behind Their Tag (`hub_tag`)")
    out.append("")
    out.append("A hub page names the tag it collects (`hub_tag: <tag>`, the frontmatter spec); every live entry carrying "
               "that tag, in any folder, belongs on it. Add one line per entry listed here, written from its TL;DR. "
               "Warn-only.")
    out.append("")
    if not hub_pages:
        out.append("_Not checked: no page declares `hub_tag`._")
    elif not any(m for _, _, m in hub_missing):
        out.append("_None: every hub links every entry carrying its tag._")
    for hub, tag, missing_here in hub_missing:
        if missing_here:
            out.append(f"- `{hub.relative_to(wiki_root).as_posix()}` (`{tag}`) is missing "
                       f"{len(missing_here)}: " + ", ".join(f"`{e.relative_to(wiki_root).as_posix()}`"
                                                             for e in missing_here))
    out.append("")

    # Section: backlink blocks out of step (task #240)
    out.append("## 🔗 Backlink Blocks Out of Step")
    out.append("")
    out.append("A page's `BACKLINKS-AUTO` block should list exactly the entries that link to it. `extra` = the block "
               "lists a page that does not link here; `missing` = a page links here and the block leaves it out "
               "(a page with no block lists nobody). In a `/wiki-cycle` run the rebuild comes just before this lint, "
               "so a page listed with extra or missing pages means the rebuild went wrong; run on its own, such a "
               "page is one whose block is behind its links: run `wiki-reciprocate-backlinks.py`, and if it stays "
               "listed, look at the script. A block not closed, or inside an unclosed code fence, needs a hand fix "
               "to the page (the rebuild leaves such a page alone). Warn-only.")
    out.append("")
    if not backlink_blocks:
        out.append("_None: every backlink block lists exactly the pages that link to it._")
    for row in backlink_blocks:
        parts = []
        if row["unclosed"]:
            parts.append("block not closed (a `BACKLINKS-AUTO START` with no `END`): fix it by hand")
        if row.get("in_fence"):
            parts.append("block inside an unclosed code fence: close the fence by hand")
        if row["extra"]:
            parts.append("extra " + ", ".join(f"`{p}`" for p in row["extra"]))
        if row["missing"]:
            parts.append("missing " + ", ".join(f"`{p}`" for p in row["missing"]))
        out.append(f"- `{row['file']}` — " + "; ".join(parts))
    out.append("")

    # Save report
    report_path = topic_root / "_inbox" / "reports" / "lint-report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_text = "\n".join(out)
    atomic_write_text(report_path, report_text)
    # Print to stdout
    print(report_text)
    print()
    print(f"Report saved to: {report_path}")

    if cycle_id and run_folder:
        emit_cycle_artifacts(run_folder, cycle_id, {
            "files_scanned": len(files),
            "broken_links": len(broken_links),
            "orphans": len(orphans),
            "standalone": len(standalone),
            "stale_pending": len(stale_pending),
            "missing_frontmatter": len(missing_frontmatter),
            "missing_tier": len(missing_tier),
            "invalid_tier": len(invalid_tier),
            "missing_confidence": len(missing_confidence),
            "invalid_confidence": len(invalid_confidence),
            "unquoted_yaml": len(unquoted_yaml),
            "task_problems": len(task_problems),
            "design_behind": len(design_behind),
            "renamed_terms_left": len(renamed_hits),
            "supersede_bad_target": len(supersede_bad_target),
            "supersede_no_backlink": len(supersede_no_backlink),
            "hub_entries_missing": sum(len(m) for _, _, m in hub_missing),
            "backlink_blocks_out_of_step": len(backlink_blocks),
        }, broken_links, orphans, standalone, wiki_root, report_path,
                             not_checked=not_checked, backlink_blocks=backlink_blocks)
        print(f"Cycle step files: {Path(run_folder) / 'lint-mechanical.json'} (+ .md)")

    # Exit code: strict mode fails on broken links, any icarus invariant
    # violation, or an out-of-enum ingested_by (2026-08-13). The presence checks
    # (tags/lifecycle/wikilinks) stay warn-only in strict mode until their
    # backlogs are backfilled — flipping them is a one-line change here.
    # Non-strict (default) returns 0 — report is informational — unless part of the run checked
    # nothing: then 3 (task #133), in either mode, after a strict failure's 1.
    if strict:
        if broken_links or icarus_total > 0 or invalid_ingested_by or task_problems:
            return 1
    if not_checked:
        print(f"NOT FULLY CHECKED: {len(not_checked)} part(s) checked nothing (see the top of the report)",
              file=sys.stderr)
        return 3
    return 0


def main():
    parser = argparse.ArgumentParser(description="Lint a topic wiki for broken links, orphans, stale claims, and icarus-schema invariants")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--vault", default=None,
                        help="Vault override (legacy <vault>/<topic>/wiki). Default: resolve "
                             "the wiki via the registry (_wiki_config.wiki_dir).")
    parser.add_argument(
        "--strict", action="store_true",
        help="Fail (exit 1) if there are broken links or icarus-schema violations. "
             "Use in CI. Default: always exit 0 (report-only mode).",
    )
    parser.add_argument("--cycle-id", default=None,
                        help="/wiki-cycle's cycle id; with --run-folder, also write lint-mechanical.json + .md there")
    parser.add_argument("--run-folder", default=None, help="the cycle's run folder (see --cycle-id)")
    args = parser.parse_args()
    return lint(args.vault, args.topic, strict=args.strict, cycle_id=args.cycle_id, run_folder=args.run_folder)


if __name__ == "__main__":
    sys.exit(main())
