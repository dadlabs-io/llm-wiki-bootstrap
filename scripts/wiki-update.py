#!/usr/bin/env python3
"""
Update (add) a source to a topic wiki.

Workflow:
  1. Resolve target topic dir under vault
  2. Dedup check — if --source URL is already in the wiki, skip (unless --force)
  3. If source is a URL: fetch HTML, convert to markdown (basic), save to raw/
     If source is a local file: copy to raw/
     (For YouTube URLs, the caller should run wiki-fetch-youtube.py first and
      pass the curated summary as --source plus --raw-path pointing to the
      verbatim transcript.)
  4. Write a curated copy under wiki/{folder}/{slug}.md with full frontmatter
     (title, date, source_url, raw_path, ingested_by, tags)
  5. Regenerate _INDEX.md by calling wiki-index.py

Usage:
    python3 wiki-update.py --topic <topic> --folder memory-systems \\
        --source https://example.com/article --title "Article Title" \\
        --ingested-by claude-code

    python3 wiki-update.py --topic <topic> --folder memory-systems \\
        --source ./summary.md --source-url https://youtu.be/abc \\
        --raw-path raw/2026-04-08-talk-transcript.md \\
        --ingested-by claude-code
"""

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

# Atomic-write helper (icarus §8).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _atomic_io import atomic_write_text  # noqa: E402


# Path-resolution helpers live in the shared _wiki_config module (single
# source of truth for the multi-wiki config schema). Re-exported under the
# historical private names so the rest of this script is unchanged.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _wiki_config import default_vault as _default_vault, default_topic as _default_topic, MERGED_TAXONOMY, future_label as _future_label, resolve_vault_topic as _resolve_vault_topic, confirm_before_promote  # noqa: E402
# Mechanical half of the eval rubric — shared with wiki-lint-mechanical.py so
# the pre-write gate and the lint backlog view enforce ONE set of rules.
from _entry_checks import (PARTIAL_COMPLETENESS, check_entry_body, check_frontmatter_loadable, format_result,  # noqa: E402
                           raw_completeness, read_raw_text, split_frontmatter)
from _markdown import html_to_markdown  # noqa: E402 — HTML pages saved as Markdown (task #71)
from _raw_dedup import check_raw, citing_entries, report  # noqa: E402 — content dedup (task #81 P5)
from _repo_raw import is_github_repo_raw, raw_repo, section_paths, trim_repo_raw  # noqa: E402 — a repo raw is trimmed after filing (task #244)
from _tier_rubric import print_tier_rubric  # noqa: E402 — the rubric printed after a fetch; one copy shared with wiki-fetch-repo.py (task #244)
from _source_identity import arxiv_pdf_url, GITHUB_NAME, github_repo_link, github_repo_url, link_problem, source_key  # noqa: E402 — one source identity for every dedup (task #96)
# Force UTF-8 stdout on Windows so Unicode in wiki content doesn't crash printing
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_VAULT = _default_vault()
USER_AGENT = "Mozilla/5.0 (research-wiki/1.0)"


# ── Slug + path helpers ──────────────────────────────────────────────────────


SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(text, max_len=80):
    """Filesystem-safe slug. Lowercase, hyphens, no path separators or punctuation."""
    if not text:
        return "untitled"
    s = text.lower().strip()
    s = SLUG_RE.sub("-", s)
    s = s.strip("-")
    if not s:
        return "untitled"
    if len(s) > max_len:
        s = s[:max_len].rstrip("-")
    return s


def unique_path(target):
    """If target exists, append -2, -3, … until unique. Returns Path."""
    target = Path(target)
    if not target.exists():
        return target
    stem = target.stem
    suffix = target.suffix
    parent = target.parent
    n = 2
    while True:
        candidate = parent / f"{stem}-{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


RAW_SOURCE_URL_RE = re.compile(r"^source_url:\s*(.+?)\s*$", re.M)


def raw_for_source(raw_dir, source):
    """The raw already fetched from this source (its header's `source_url`, compared by `source_key`),
    else None. A re-fetch is never an exact copy (the `fetched:` stamp differs), so before task #106
    each re-run of --fetch-only left a `-2` raw (cycle 2026-10-11-01, worker 2)."""
    key = source_key(source)
    if not key or not Path(raw_dir).is_dir():
        return None
    for p in sorted(Path(raw_dir).glob("*.md")):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                head = f.read(4000)
        except OSError:
            continue
        fm = re.match(r"\A---\s*\n(.*?)\n---", head, re.S)
        m = RAW_SOURCE_URL_RE.search(fm.group(1)) if fm else None
        if m and source_key(m.group(1).strip().strip("\"'")) == key:
            return p
    return None


# ── Source acquisition ──────────────────────────────────────────────────────


GIST_URL_RE = re.compile(r"^https?://gist\.github\.com/([^/]+)/([a-f0-9]+)/?$")
GITHUB_BLOB_RE = re.compile(r"^https?://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$")


def maybe_rewrite_url(url):
    """Rewrite known JS-rendered URLs to text-friendly equivalents.

    Returns (rewritten_url, was_rewritten). Original URL is preserved by caller
    so frontmatter still shows the human-friendly source URL.
    """
    m = GIST_URL_RE.match(url)
    if m:
        user, gist_id = m.group(1), m.group(2)
        return f"https://gist.githubusercontent.com/{user}/{gist_id}/raw", True
    m = GITHUB_BLOB_RE.match(url)
    if m:
        user, repo, branch, path = m.group(1), m.group(2), m.group(3), m.group(4)
        return f"https://raw.githubusercontent.com/{user}/{repo}/{branch}/{path}", True
    return url, False


def fetch_url(url):
    """Fetch a URL, return (content_text, content_type). Raises on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        ctype = resp.headers.get("Content-Type", "")
        raw = resp.read()
    # Try common encodings
    for enc in ("utf-8", "latin-1"):
        try:
            return raw.decode(enc), ctype
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace"), ctype


HTML_TAG_RE = re.compile(r"<[^>]+>")
HTML_SCRIPT_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
HTML_ENTITY_MAP = {
    "&amp;": "&",
    "&lt;": "<",
    "&gt;": ">",
    "&quot;": '"',
    "&apos;": "'",
    "&#39;": "'",
    "&nbsp;": " ",
}


def html_to_text(html):
    """Crude HTML → plain text. Strips scripts/styles, all tags, decodes a few entities.

    Not pretty. For real fidelity, capture the page elsewhere first.
    """
    text = HTML_SCRIPT_RE.sub("", html)
    text = HTML_TAG_RE.sub("\n", text)
    for entity, char in HTML_ENTITY_MAP.items():
        text = text.replace(entity, char)
    # Numeric entities
    text = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), text)
    # Collapse whitespace runs
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n\n".join(lines)


def extract_html_title(html):
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    return None


def acquire_source(source, raw_dir, slug_hint, skip_raw_copy=False):
    """Acquire a source. Returns (raw_path, body_text, suggested_title, source_url).

    If skip_raw_copy is True, do NOT write a copy to raw_dir — just read the
    body and return raw_path=None. Used when --raw-path override is given,
    meaning the verbatim raw was already saved by an earlier --fetch-only call
    and the current --source is a synthesized summary that shouldn't pollute raw/.
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d")

    # URL?
    if source.startswith(("http://", "https://")):
        fetch_url_actual, was_rewritten = maybe_rewrite_url(source)
        if was_rewritten:
            print(f"  Rewrote: {source}")
            print(f"       to: {fetch_url_actual}")
        print(f"  Fetching: {fetch_url_actual}")
        content, ctype = fetch_url(fetch_url_actual)
        is_html = "html" in ctype.lower() or content.lstrip().startswith("<")
        suggested_title = None
        if is_html:
            suggested_title = extract_html_title(content)
            body_text, how = html_to_markdown(content)
            if body_text is None:
                print(f"  Converted: plain text, links and headings lost ({how})")
                body_text = html_to_text(content)
            else:
                print("  Converted: Markdown (markitdown; headings, links and lists kept; site menus too)")
        else:
            body_text = content
            # For raw text (e.g. gist raw), try to extract title from first H1 or first non-empty line
            for line in body_text.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                m = re.match(r"^#+\s+(.+)$", stripped)
                if m:
                    suggested_title = m.group(1).strip()
                    break
                # First non-empty line as fallback title (truncate)
                suggested_title = stripped[:80]
                break

        slug = slug_hint or slugify(suggested_title or urllib.parse.urlparse(source).path or "url-source")
        raw_filename = f"{timestamp}-{slug}.md"
        raw_path = unique_path(raw_dir / raw_filename)
        # Save with a small frontmatter pointing back to the ORIGINAL URL
        raw_content = f"---\nsource_url: {source}\nfetched_url: {fetch_url_actual}\nfetched: {datetime.now().astimezone().isoformat()}\n---\n\n{body_text}\n"
        atomic_write_text(raw_path, raw_content)
        print(f"  Saved raw: {raw_path}")
        return raw_path, body_text, suggested_title, source

    # Local file
    src_path = Path(source).expanduser().resolve()
    if not src_path.exists():
        raise FileNotFoundError(f"Source file not found: {src_path}")

    suggested_title = src_path.stem.replace("-", " ").replace("_", " ").title()
    body_text = src_path.read_text(encoding="utf-8")
    source_url = f"file://{src_path}"

    if skip_raw_copy:
        # Caller has its own raw at --raw-path; just read body, don't pollute raw/
        return None, body_text, suggested_title, source_url

    slug = slug_hint or slugify(src_path.stem)
    raw_filename = f"{timestamp}-{slug}{src_path.suffix or '.md'}"
    raw_path = unique_path(raw_dir / raw_filename)
    shutil.copy2(src_path, raw_path)
    print(f"  Copied raw: {raw_path}")
    return raw_path, body_text, suggested_title, source_url


# ── Dedup ────────────────────────────────────────────────────────────────────


# ── Integration: bidirectional cross-link helpers ────────────────────────────


# Match `[text](./foo.md)` and `[text](../folder/foo.md)` style relative links
# Any relative markdown link to a .md file — bare slug (`slug.md`), `./x.md`,
# or `../folder/x.md`. Absolute URLs, mailto:, and pure anchors are excluded.
# Bug fixed 2026-09-02: the old pattern required a `./` or `../` prefix, so
# bare-slug links — the exact form the SKILL.md tells agents to author — were
# never examined, never rewritten, and never warned about. A cross-folder
# Related section shipped broken with `outbound_warnings=0`.
LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)\s]+\.md)(?:#[^)]*)?\)")


def _build_slug_index(wiki_dir):
    """Map of stem → [Path, ...] for every .md file under wiki/. Used by the
    outbound-link resolver to fuzzy-match broken slugs to the real ones."""
    slug_index = {}
    for md in Path(wiki_dir).rglob("*.md"):
        slug_index.setdefault(md.stem, []).append(md)
    return slug_index


def resolve_outbound_links(curated_path, wiki_dir):
    """Scan the just-written curated entry for relative markdown links to other
    wiki files. For each link whose target doesn't exist, try to fuzzy-match
    against the actual slug index. Unambiguous matches get auto-rewritten in
    place. Ambiguous / no-match links are returned as warnings.

    Returns (fixed_count, warnings) where warnings = [(text, target, [candidates])].
    """
    curated_path = Path(curated_path)
    wiki_dir = Path(wiki_dir)
    try:
        content = curated_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return 0, []

    slug_index = _build_slug_index(wiki_dir)
    fixed = 0
    warnings = []
    new_content = content

    for match in LINK_RE.finditer(content):
        link_text = match.group(1)
        link_target = match.group(2)
        target_abs = (curated_path.parent / link_target).resolve()
        if target_abs.exists():
            continue  # link already valid

        target_stem = Path(link_target).stem
        target_stem_lower = target_stem.lower()

        # Pass 1: exact stem match (single result only)
        exact = slug_index.get(target_stem, [])
        if len(exact) == 1:
            real_path = exact[0]
            new_rel = os.path.relpath(real_path, curated_path.parent).replace(os.sep, "/")
            new_link = f"[{link_text}]({new_rel})"
            new_content = new_content.replace(match.group(0), new_link)
            print(f"  Link rewritten: [{link_text}]({link_target}) -> {new_rel}")
            fixed += 1
            continue

        # Pass 2: contains/prefix match — collect candidates
        candidates = []
        for stem, paths in slug_index.items():
            stem_lower = stem.lower()
            if stem_lower == target_stem_lower:
                continue  # exact already tried
            if stem_lower.startswith(target_stem_lower) or target_stem_lower in stem_lower:
                candidates.extend(paths)

        if len(candidates) == 1:
            real_path = candidates[0]
            new_rel = os.path.relpath(real_path, curated_path.parent).replace(os.sep, "/")
            new_link = f"[{link_text}]({new_rel})"
            new_content = new_content.replace(match.group(0), new_link)
            print(f"  Link rewritten (nearest match, check it): [{link_text}]({link_target}) -> {new_rel}")
            fixed += 1
        else:
            warnings.append((
                link_text,
                link_target,
                [str(c.relative_to(wiki_dir)).replace(os.sep, "/") for c in candidates],
            ))

    if new_content != content:
        atomic_write_text(curated_path, new_content)
    return fixed, warnings


def check_outbound_links(curated_path, wiki_dir):
    """Read-only twin of resolve_outbound_links for a STAGED entry. A staged entry's
    links are written by bare file name (/wiki-promote computes the paths), so each
    must name an entry that exists in wiki/ or in the staging folder. Nothing is
    rewritten. Until 2026-09-15 staged entries skipped the link check entirely: a
    staged batch shipped three links to entries that did not exist, with
    outbound_warnings=0 (agent-builder, 2026-09-14).

    Returns warnings = [(text, target, [near matches])]."""
    try:
        content = Path(curated_path).read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    known = set(_build_slug_index(wiki_dir))
    proposed = Path(wiki_dir).parent / "_inbox" / "proposed"
    if proposed.is_dir():
        known |= {p.stem for p in proposed.glob("*.md")}
    warnings = []
    for match in LINK_RE.finditer(content):
        link_text, link_target = match.group(1), match.group(2)
        if (Path(curated_path).parent / link_target).resolve().exists():
            continue  # already resolves from where it sits (e.g. the script's own Raw footer link)
        stem = Path(link_target).stem
        if stem not in known:
            warnings.append((link_text, link_target, difflib.get_close_matches(stem, sorted(known), n=3, cutoff=0.6)))
    return warnings


# Common words / stems that show up in too many entries to be useful as
# inbound-mention search terms. Adding to this list trades recall for precision.
NOISE_TERMS = {
    # Generic concepts from this domain — match too many entries
    "agent", "agents", "agentic", "memory", "context", "system", "systems",
    "model", "models", "data", "tools", "framework", "frameworks", "knowledge",
    "wiki", "research", "stateful", "tiered", "intelligent", "design",
    "long", "term", "active", "raw", "open", "source", "based", "first",
    "using", "self", "improving", "production", "pattern", "patterns",
    "layer", "layers", "approach", "ingest", "ingestion", "official",
    "extension", "extensions", "format", "graphs", "graph",
    # Generic descriptive tags — common across many entries
    "foundational", "foundation", "primary", "secondary", "advanced",
    "beginner", "expert", "tutorial", "guide", "overview", "introduction",
    "concept", "concepts", "theory", "practice", "practical", "applied",
    "self-improving", "self-improvement", "production-ready",
    # Common english function words
    "with", "from", "this", "that", "have", "into", "about", "more", "than",
    "what", "when", "where", "which", "their", "there", "these", "those",
    "such", "formerly", "would", "should", "could",
    # Stop-list for terms that aren't useful even if they appear capitalized
    "the-", "an-", "of-",
}


# Tags that record an entry's state, not its subject: never a search term, never a shared tag
# (#94, agent-builder's suggestion 2026-10-10: entries sharing only `needs-source-check` and the
# notebook's own tag were suggested as backlinks). A bare year and the notebook's name count too.
BOOKKEEPING_TAGS = {"needs-source-check", "stub", "auto-generated", "autogen", "index", "session-journal"}


def _is_bookkeeping_tag(tag, notebook=None):
    t = str(tag).lower().strip()
    return t in BOOKKEEPING_TAGS or bool(re.fullmatch(r"\d{4}", t)) or (bool(notebook) and t == notebook.lower())


def _title_search_terms(title, slug=None, tags=None):
    """Build a small set of low-noise search terms from a title + slug + tags.

    Strategy:
    - Full title (lowercase) — the most precise match
    - Subtitle parts (split on — / - / : / |) — both halves
    - Slug stem-parts (split on hyphen) filtered for length >= 5 and not in NOISE_TERMS
    - Frontmatter tags filtered for length >= 4 and not in NOISE_TERMS

    Tags + slug stems give us proper-noun matches like 'letta' and 'mem0' that
    the full title won't catch (because they appear by short name in other
    entries). NOISE_TERMS prevents 'memory' / 'agent' / 'system' from matching
    every file in the wiki.
    """
    terms = set()
    if title:
        terms.add(title.lower().strip())
        for sep in (" — ", " - ", ": ", " | "):
            if sep in title:
                left, right = title.split(sep, 1)
                terms.add(left.lower().strip())
                terms.add(right.lower().strip())
    if slug:
        for part in slug.split("-"):
            p = part.lower().strip()
            if p and p not in NOISE_TERMS:
                terms.add(p)
    if tags:
        for tag in tags:
            if isinstance(tag, str):
                t = tag.lower().strip()
                if t and t not in NOISE_TERMS and not _is_bookkeeping_tag(t):
                    terms.add(t)
    # Filter: each term must be at least 4 chars and not in noise list
    return {t for t in terms if len(t) >= 4 and t not in NOISE_TERMS}


def _read_frontmatter_tags(path):
    """The `tags:` of a file's frontmatter, as a list of strings (the one shared parser (task #177, 2026-10-22))."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    tags = split_frontmatter(text)[0].get("tags")
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.strip("[]").split(",") if t.strip()]
    return [t for t in (tags or []) if isinstance(t, str) and t]


def find_inbound_candidates(new_path, wiki_dir, title, max_results=15):
    """Scan all other wiki .md files for mentions of the new entry.

    Builds search terms from the title + slug-stems + frontmatter tags
    (with noise-word filtering). For each file containing one of those terms
    AND not already linking to the new entry, return (file_path, matched_term,
    snippet).

    Caller decides what to do with the candidates — we never auto-edit other
    files. That's the manual review step (matches the safety rail in the vision
    doc: agent suggests, human commits).

    If results exceed max_results, return the first max_results plus the total
    count (caller can choose to trim or warn).
    """
    new_path = Path(new_path)
    wiki_dir = Path(wiki_dir)

    tags = _read_frontmatter_tags(new_path)
    slug = new_path.stem
    terms = _title_search_terms(title, slug=slug, tags=tags)
    if not terms:
        return []

    new_stem = new_path.stem.lower()
    candidates = []

    for md in wiki_dir.rglob("*.md"):
        if md.resolve() == new_path.resolve():
            continue
        try:
            body = md.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        body = split_frontmatter(body)[1]  # a word in another entry's tags line is not a mention of it (#94)
        body_lower = body.lower()

        # Skip if already linked (the new entry's stem appears as a markdown link target)
        if f"({new_stem}.md" in body_lower or f"/{new_stem}.md" in body_lower:
            continue

        # Try each term, longest first (more precise wins)
        for term in sorted(terms, key=len, reverse=True):
            idx = body_lower.find(term)
            if idx >= 0:
                start = max(0, idx - 30)
                end = min(len(body_lower), idx + len(term) + 30)
                snippet = body[start:end].replace("\n", " ").strip()
                candidates.append((md, term, snippet))
                break  # one match per file is enough

    return candidates


# ── Dedup ────────────────────────────────────────────────────────────────────


# Files a backlink must never be suggested for: machine-generated indexes and
# hub/system pages. Wiki-ROOT pages (glossary, concept-gaps, cycle overview) are
# excluded by position — they match every generic term.
_NO_BACKLINK_FILES = {"_map.md", "_index.md", "home.md", "readme.md"}
# A matched term that hits more files than this is generic for the wiki.
GENERIC_TERM_LIMIT = 25
# A single-word match needs this many tags in common to count as a backlink (2026-09-24).
MIN_SHARED_TAGS = 2


def _curate_backlink_candidates(inbound, wiki_dir, max_n=8, entry_path=None):
    """The staged-ingest sidecar contract's curated list (defect 2 of the
    2026-09-12 batch): `suggested_backlinks` is capped at ~8 genuinely related
    entries, never a directory sweep, never a machine file.

    Filter: only entries below the wiki root (not `sessions/`), no `_*` / hub
    files. A single term that matched more than ``GENERIC_TERM_LIMIT`` files is
    a generic word for this wiki (a tag like "architecture" hits hundreds) and
    is not a backlink signal — its matches are dropped unless the file is one
    the entry itself links to, or the match is a multi-word title/subtitle.

    A single-word match (a tag or slug word found in the other file) is evidence
    only together with at least ``MIN_SHARED_TAGS`` tags the two entries share:
    one shared generic tag such as "vaults" or "personal-assistant" suggested
    unrelated entries, and a 2026-09-23 cycle worker cut 5 of 12 by hand
    (finding 8). Files the entry links to and multi-word matches need no tags.
    Bookkeeping tags (``BOOKKEEPING_TAGS``, a bare year, the notebook's own name) never
    count as shared (#94).

    Rank: (1) files the new entry links to in its own body — the reciprocal
    half of bidirectional linking; (2) multi-word title/subtitle matches;
    (3) rarer matched term first (fewer files matched = more specific);
    (4) longer term first. Returns the top ``max_n`` in that order.
    """
    wiki_dir = Path(wiki_dir)
    outbound = set()
    own_tags = set()
    if entry_path:
        try:
            body = Path(entry_path).read_text(encoding="utf-8")
            outbound = {Path(t).stem.lower() for t in re.findall(r"\]\(([^)#]+\.md)", body)}
        except OSError:
            pass
        own_tags = {t.lower() for t in _read_frontmatter_tags(entry_path)
                    if not _is_bookkeeping_tag(t, notebook=wiki_dir.parent.name)}
    freq = {}
    for _path, term, _snip in inbound:
        freq[term] = freq.get(term, 0) + 1
    kept = []
    for path, term, snippet in inbound:
        rel = path.relative_to(wiki_dir).as_posix()
        name = path.name.lower()
        if name in _NO_BACKLINK_FILES or name.startswith("_"):
            continue
        if "/" not in rel or rel.split("/", 1)[0] in ("sessions", "tasks"):
            continue
        linked = path.stem.lower() in outbound
        multiword = " " in term
        if freq[term] > GENERIC_TERM_LIMIT and not (linked or multiword):
            continue
        if not (linked or multiword):
            shared = own_tags & {t.lower() for t in _read_frontmatter_tags(path)}
            if len(shared) < MIN_SHARED_TAGS:
                continue
        kept.append((path, term, snippet, linked, multiword))
    kept.sort(key=lambda c: (not c[3], not c[4], freq[c[1]], -len(c[1])))
    return [(p, t, sn) for p, t, sn, _l, _m in kept[:max_n]]


def normalize_source_url(url):
    """The key two source URLs are compared by: `_source_identity.source_key()`, shared with the
    queue, the dequeue and the Drive/Gmail steps since 2026-10-11 (task #96). It keeps this
    function's old rules (scheme-blind, `www.`, trailing slash, fragment and tracking tags dropped,
    the path lowercased for GitHub's case-blind owner/repo, 2026-09-14) and adds one key per X post,
    YouTube video, arXiv paper and Instagram post whatever form the link takes."""
    return source_key(url)


def find_existing_by_url(wiki_root, url, also=()):
    """Return the first entry under wiki_root — or under any folder in `also`
    (the topic's _inbox/proposed/, so two staged copies of one source cannot
    both pass; until 2026-09-14 only wiki/ was searched) — whose frontmatter
    source_url matches, compared by normalize_source_url(). Path or None.
    """
    if not url:
        return None
    target = normalize_source_url(url)
    for root in (Path(wiki_root), *(Path(a) for a in also)):
        if not root.exists():
            continue
        for path in root.rglob("*.md"):
            try:
                head = path.read_text(encoding="utf-8")[:2000]  # only need frontmatter
            except (UnicodeDecodeError, OSError):
                continue
            m = re.search(r"^source_url:\s*(.+)$", head, re.MULTILINE)
            if m and normalize_source_url(m.group(1)) == target:
                return path
    return None


# ── Curated wiki file ────────────────────────────────────────────────────────


def validate_folder(wiki_dir, folder, allow_new_top_folder=False):
    """Guard against the 'bare leaf creates a phantom top-level folder' bug
    (found 2026-08-03: `--folder orchestration` silently created wiki/orchestration/
    instead of nesting under the existing wiki/research/orchestration/, because
    write_curated's `wiki_dir / folder` join has zero validation).

    Mirrors wiki-promote.py's `_normalize_target_folder` (same MERGED_TAXONOMY,
    same auto-prefix-if-unambiguous behavior) but goes one step further: direct
    mode (this script) has no staging safety net the way `--staged` does, so an
    unrecognized NEW top-level folder segment is a hard error here, not just a
    warning — unless the caller passes --allow-new-top-folder to confirm it's
    intentional (e.g. this topic's wiki genuinely doesn't follow the merged
    research/project taxonomy, as with some older per-project topic folders).

    Returns (folder, None) on success — folder may be auto-corrected.
    Returns (None, error_message) if the caller should abort.
    """
    if not folder:
        return folder, None
    folder = folder.strip("/").replace("\\", "/")
    wiki_dir = Path(wiki_dir)
    top = folder.split("/", 1)[0]

    # Case 1: top segment already exists on disk under this topic's wiki/ —
    # safe regardless of taxonomy (covers both canonical folders and
    # bespoke per-topic top-level folders like cottage-build's `regulations/`).
    if (wiki_dir / top).is_dir():
        return folder, None

    # Case 2: the full path is already a known canonical taxonomy entry
    # (first entry ever filed there is expected to not exist on disk yet).
    if folder in MERGED_TAXONOMY or folder == "sessions":
        return folder, None

    # Case 3: bare leaf (no "/") that unambiguously matches exactly one
    # canonical taxonomy path by its last segment — auto-prefix, same as
    # wiki-promote.py's behavior, so 'orchestration' silently becomes
    # 'research/orchestration' instead of creating a phantom top folder.
    if "/" not in folder:
        matches = [t for t in MERGED_TAXONOMY if t.rsplit("/", 1)[-1] == folder]
        if len(matches) == 1:
            print(f"  Note: --folder '{folder}' auto-prefixed to '{matches[0]}' "
                  f"(unambiguous taxonomy match; use the full path to silence this).",
                  file=sys.stderr)
            return matches[0], None

    # Case 4: genuinely unrecognized — this would create a NEW top-level
    # folder under wiki/. Refuse by default.
    if allow_new_top_folder:
        print(f"  Warning: '{folder}' is not an existing folder or a known taxonomy "
              f"path — creating a new top-level folder because --allow-new-top-folder "
              f"was passed. Verify this is intentional.", file=sys.stderr)
        return folder, None

    existing_tops = sorted(p.name for p in wiki_dir.iterdir() if p.is_dir()) if wiki_dir.is_dir() else []
    msg = (
        f"Error: --folder '{folder}' would create a NEW top-level folder "
        f"'{wiki_dir / top}' — it does not match any existing subfolder of "
        f"{wiki_dir} and is not a recognized taxonomy path.\n"
        f"  Existing top-level folders here: {', '.join(existing_tops) or '(none)'}\n"
        f"  Did you mean a nested path, e.g. 'research/{folder}' or 'project/{folder}'?\n"
        f"  If a new top-level folder is genuinely intended, re-run with --allow-new-top-folder."
    )
    return None, msg


class FrontmatterError(ValueError):
    """The frontmatter write_curated built would not parse as YAML."""


def resolve_revises(wiki_dir, value):
    """The existing entry --revises names, by slug (`foo`, `foo.md`) or by path
    under wiki/ (`research/tooling/foo.md`). Returns (Path, None) or (None, error).
    A revision must point at an entry that exists: the frontmatter spec's
    reference-integrity rule, which the lint also checks."""
    wiki_dir = Path(wiki_dir)
    v = str(value).strip().strip("\"'").replace("\\", "/")
    if v.endswith(".md") and (wiki_dir / v).is_file():
        return wiki_dir / v, None
    stem = Path(v).stem if v.endswith(".md") else Path(v).name
    matches = sorted(wiki_dir.rglob(f"{stem}.md"))
    if len(matches) == 1:
        return matches[0], None
    if not matches:
        near = difflib.get_close_matches(stem, sorted({p.stem for p in wiki_dir.rglob("*.md")}), n=3, cutoff=0.6)
        return None, (f"--revises {value}: no entry named {stem}.md in the wiki"
                      + (f" (near: {', '.join(near)})" if near else ""))
    return None, (f"--revises {value}: {len(matches)} entries are named {stem}.md; pass the path under wiki/ ("
                  + ", ".join(m.relative_to(wiki_dir).as_posix() for m in matches) + ")")


def write_curated(wiki_dir, folder, slug, title, body, source_url, tags,
                  ingested_by=None, raw_path=None, tier=None, confidence=None,
                  staged=False, revises=None, source_completeness=None):
    """Write the curated copy under wiki/{folder}/{slug}.md.

    Frontmatter includes: title, date, source_url, raw_path, ingested_by, tier,
    confidence, tags. Body footer adds visible links to source_url and raw_path.

    `tier` is the source quality tier: 1-4 or `self`. Defined only in the frontmatter spec
    (the global toolset's `wiki/best-practices/framework/wiki-frontmatter-best-practices.md`, "tier rubric"),
    which tiers posts and individual repositories by author and evidence, not by platform
    (2026-09-23). Not restated here: a paraphrase drifts (the spec's restatement rule).

    `confidence` is how reliable OUR entry is (not the source — that's tier):
      high = primary source directly fetched, multiple corroborating entries, or describes
             something we actually built and tested (for self-authored)
      medium = single good source fetched, or describes plans/decisions that could change
      low = synthesized from secondary references, source not fetched, or very thin
    """
    wiki_dir = Path(wiki_dir)
    # Staged entries land in _inbox/proposed/ regardless of the requested folder;
    # the requested folder is preserved in the metadata sidecar so wiki-promote
    # knows where to move the entry on acceptance.
    # CANONICAL: staging lives at the TOPIC ROOT (a sibling of wiki/ and _signals/),
    # NOT nested under wiki/. wiki_dir is <topic_root>/wiki, so .parent = topic_root.
    # This matches wiki-list-*/wiki-lint and where _signals/ already lives.
    if staged:
        target_dir = wiki_dir.parent / "_inbox" / "proposed"
    else:
        target_dir = wiki_dir / folder if folder else wiki_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    target = unique_path(target_dir / f"{slug}.md")

    # Build frontmatter
    fm_lines = ["---"]
    # Quote a title that holds YAML syntax, escaping backslashes and double quotes
    # inside it. Until 2026-09-15 a title with a double quote inside ('How Datadog
    # Built a "Universal Machine Tool"…') was wrapped in double quotes unescaped, and
    # its frontmatter did not parse (agent-builder, 2026-09-14).
    if title and len(title) > 1 and title.startswith('"') and title.endswith('"'):
        title = title[1:-1]  # the caller's own quotes; re-quoted properly below
    YAML_SPECIAL = set(":'\"{}&*?|>!%@`#[]\\")
    if title and (any(ch in title for ch in YAML_SPECIAL) or title[0] == "-"):
        escaped = title.replace("\\", "\\\\").replace('"', '\\"')
        fm_lines.append(f'title: "{escaped}"')
    else:
        fm_lines.append(f"title: {title}")
    fm_lines.append(f"date: {datetime.now().strftime('%Y-%m-%d')}")
    if source_url:
        fm_lines.append(f"source_url: {source_url}")
    if raw_path:
        # Store as relative-to-topic-root if possible (cleaner in frontmatter)
        try:
            rp_obj = Path(raw_path)
            # topic root is wiki_dir.parent (wiki_dir is .../topic/wiki/)
            topic_root = wiki_dir.parent
            rp_rel = rp_obj.resolve().relative_to(topic_root.resolve())
            fm_lines.append(f"raw_path: {rp_rel.as_posix()}")
        except (ValueError, OSError):
            fm_lines.append(f"raw_path: {raw_path}")
    if ingested_by:
        fm_lines.append(f"ingested_by: {ingested_by}")
    if tier is not None:
        fm_lines.append(f"tier: {tier}")
    if confidence is not None:
        fm_lines.append(f"confidence: {confidence}")
    if revises:
        fm_lines.append(f"revises: {revises}")
    if source_completeness:
        fm_lines.append(f"source_completeness: {source_completeness}")
    # Lifecycle fields — required on every entry (SKILL.md) and keyed by
    # wiki-refresh. Written in BOTH staged and direct paths. review_after
    # cadence follows importance (frontmatter spec, "review cadence", revised
    # 2026-09-13): the higher the tier the more often it is re-checked —
    # t1 = 1 month, t2/t3 = 2 months, t4 and self = 3 months (the floor).
    _now = datetime.now()
    fm_lines.append(f"last_reviewed: {_now.strftime('%Y-%m-%d')}")
    _cadence_days = {1: 30, 2: 60, 3: 60, 4: 90}
    try:
        _days = _cadence_days.get(int(tier), 90)
    except (TypeError, ValueError):
        _days = 90  # tier 'self' or unset
    fm_lines.append(f"review_after: {_future_label(_days)}")
    if staged:
        fm_lines.append("status: proposed")
    if tags:
        fm_lines.append(f"tags: [{', '.join(tags)}]")
    fm_lines.append("---")
    fm = "\n".join(fm_lines)
    # Never write frontmatter the loader cannot read: every field would be lost.
    problems = [f"{code}: {detail}" for sev, code, detail in check_frontmatter_loadable(fm + "\n") if sev == "ERROR"]
    if problems:
        raise FrontmatterError("; ".join(problems))

    # If the body already starts with a frontmatter block, strip it (we'll write our own)
    body_stripped = re.sub(r"^---\s*\n.*?\n---\s*\n", "", body, count=1, flags=re.DOTALL)

    # Strip any existing Source/Raw footer from the body to prevent duplicates.
    # The synthesis temp file might already have a footer if the agent included one.
    # We always generate our own canonical footer below, so any pre-existing one is duplicate.
    body_stripped = re.sub(
        r"\n---\s*\n\*\*Source\*\*:.*?(?:\n\*\*Raw\*\*:.*?)?\s*$",
        "", body_stripped, flags=re.DOTALL
    )

    # If body lacks an H1, add one with the title
    if not re.search(r"^#\s+", body_stripped, re.MULTILINE):
        body_stripped = f"# {title}\n\n{body_stripped.lstrip()}"

    # Footer with visible links
    footer_parts = ["", "---", ""]
    if source_url:
        footer_parts.append(f"**Source**: <{source_url}>")
    if raw_path:
        # Compute markdown link relative to the curated file's location
        try:
            rp_obj = Path(raw_path).resolve()
            rel = os.path.relpath(rp_obj, target.parent).replace(os.sep, "/")
            footer_parts.append(f"**Raw**: [{rp_obj.name}]({rel})")
        except (ValueError, OSError):
            footer_parts.append(f"**Raw**: `{raw_path}`")
    footer = "\n".join(footer_parts) if (source_url or raw_path) else ""

    content = f"{fm}\n\n{body_stripped.rstrip()}\n{footer}\n"
    atomic_write_text(target, content)
    print(f"  Filed:     {target}")
    return target


# ── Main ─────────────────────────────────────────────────────────────────────


def print_slug_for(vault_root, topic, folder, title):
    """Look up the entry a cross-reference should point at: the existing entry whose
    file name is slugify(title), or whose frontmatter title matches. Exit 0 with
    `exists=yes` when found. When nothing matches, print the slug a NEW entry with
    this title would get, `exists=no` and near matches, and exit 2. Until
    2026-09-15 it always printed a slug and exited 0, so a paraphrased title
    returned a file that did not exist and the link was filed broken."""
    if not title:
        print("Error: --slug-for requires --title", file=sys.stderr)
        return 1
    slug = slugify(title)
    wiki_dir = Path(vault_root) / topic / "wiki"
    found = sorted(wiki_dir.rglob(f"{slug}.md"))
    if not found:
        want = title.strip().strip("\"'").lower()
        for p in wiki_dir.rglob("*.md"):
            try:
                head = p.read_text(encoding="utf-8", errors="replace")[:1500]
            except OSError:
                continue
            m = re.search(r"^title:\s*(.+)$", head, re.M)
            if m and m.group(1).strip().strip("\"'").lower() == want:
                found.append(p)
    if found:
        for p in found:
            print(f"slug={p.stem}")
            print(f"path={p}")
        print("exists=yes" if len(found) == 1 else f"exists=ambiguous ({len(found)} entries)")
        return 0
    target_dir = wiki_dir / folder if folder else wiki_dir
    target = unique_path(target_dir / f"{slug}.md")
    near = difflib.get_close_matches(slug, sorted({p.stem for p in wiki_dir.rglob("*.md")}), n=5, cutoff=0.55)
    print(f"slug={slug}")
    print(f"path={target}")
    print("exists=no")
    if near:
        print(f"near_matches={', '.join(near)}")
    print(f"Note: no entry is titled or named '{title}'. To link to an existing entry use a near match; "
          f"the slug above is only what a NEW entry with this title would get.", file=sys.stderr)
    return 2


def resolve_topic_path(topic_root, path):
    """A relative --raw-path is relative to the topic root (the frontmatter spec's `raw/<file>.md`), not to the shell cwd:
    the file there when it exists, else the path as given."""
    if Path(path).is_absolute():
        return str(path)
    candidate = Path(topic_root) / path
    return str(candidate.resolve()) if candidate.exists() else str(path)


def trim_filed_raw(raw_path, entry_path, keep):
    """After a direct filing: trim the repo raw its entry rests on (task #244). A raw that is no repo raw is left as it is."""
    if not is_github_repo_raw(raw_path):
        return
    try:
        got = trim_repo_raw(Path(raw_path), Path(entry_path).read_text(encoding="utf-8"), list(keep or []), Path(entry_path))
    except (OSError, ValueError) as e:
        print(f"  Warning: the raw was not trimmed ({e})", file=sys.stderr)
        return
    if got:
        print(f"raw trimmed: kept {got[0]} files, {got[1]} linked")


def repo_fetcher_hint(topic, url, raw_path=None, topic_root=None, raw=None):
    """The refusal text for a repo link, by its real cause. A link written in a form the fetcher cannot parse (no scheme,
    the ssh address) is shown as the https link it stands for, so the printed command runs. `raw` is `raw_repo()` of the
    given raw path, read once by the caller (None when the file is no repo raw)."""
    owner_repo = github_repo_link(url)
    if not all(GITHUB_NAME.fullmatch(part) for part in owner_repo):
        return ("Refusing: the link names a GitHub repository whose owner or name GitHub does not allow (a character outside "
                "letters, digits, . _ - or a name of only dots), so no fetcher command is printed. Give the repository's own "
                "https://github.com/<owner>/<name> link.")
    # the printed link is rebuilt from the parsed owner and name, so no text of the given link reaches the command
    shown = f"https://github.com/{owner_repo[0]}/{owner_repo[1]}"
    given = Path(resolve_topic_path(topic_root, raw_path)) if raw_path and topic_root is not None else None
    command = f"  wiki-fetch-repo.py --topic {topic} --url {shown} --ingested-by <who>"
    if given is not None and not given.is_file():
        return (f"Refusing: --raw-path {raw_path} was not found. Looked in the topic root ({Path(topic_root) / raw_path}) "
                f"and the current folder ({Path.cwd() / raw_path}). A relative --raw-path is read relative to the topic root "
                f"(e.g. raw/<file>.md); give the path the fetcher printed as raw_path=. {shown} is a GitHub repository; if it is "
                f"not fetched yet, run:\n{command}")
    if given is not None and raw is not None:
        # the raw path is printed as this script resolved it (relative to the topic root when it sits under it), not as typed
        resolved, root = given.resolve(), Path(topic_root).resolve()
        shown_raw = resolved.relative_to(root).as_posix() if resolved.is_relative_to(root) else str(resolved)
        if raw.agreed != "/".join(owner_repo).lower():
            if raw.repo and raw.linked and raw.repo != raw.linked:
                of = f"{raw.repo} (repo:) and {raw.linked} (source_url)"
            else:
                of = raw.agreed or "no repository"
            return (f"Refusing: the raw {shown_raw} is of {of}, but the link {shown} names "
                    f"{owner_repo[0]}/{owner_repo[1]}. A raw is filed only for its own repository. If the link's repository is "
                    f"not fetched yet, run:\n{command}")
        return (f"Refusing: {shown} is a GitHub repository, and this route is refused even though {shown_raw} is a raw "
                f"wiki-fetch-repo.py made. The route that works: a local --source file (your summary), --source-url {shown} "
                f"and --raw-path {shown_raw}, with no --fetch-only, no --no-raw and no URL as --source.")
    return (f"Refusing: {shown} is a GitHub repository; a README alone is not the repository. Run:\n{command}\n"
            "(it saves the README, the prose and the main code in one raw; then continue at step 2 with its raw_path)")


def link_refusal(source, source_url_override):
    """The sentence to refuse `--source-url` or `--source` with when it is not a clean link, else None. A `--source` that
    names an existing local file is a path, not a link."""
    source_url_problem = link_problem(source_url_override, "--source-url")
    try:
        is_local_file = Path(source).expanduser().exists()
    except (OSError, ValueError, RuntimeError):   # no home folder for a `~`, an unreadable path: not a file, so the link rule decides
        is_local_file = False
    source_problem = None if is_local_file else link_problem(source, "--source")
    return source_url_problem or source_problem


def add_to_wiki(vault_root, topic, folder, source, title, tags, no_index,
                ingested_by=None, source_url_override=None, raw_path_override=None,
                force=False, fetch_only=False, no_raw=False, skip_integration=False,
                tier=None, confidence=None, staged=False, allow_new_top_folder=False,
                no_gate=None, revises=None, partial_source=None, refetch=False, keep_raw_files=None,
                unsure=None):
    topic_root = Path(vault_root) / topic
    if not topic_root.exists():
        print(f"Error: topic '{topic}' not found at {topic_root}", file=sys.stderr)
        print(f"Hint: create the topic dir first with README.md and wiki/ subfolder", file=sys.stderr)
        return 1

    raw_dir = topic_root / "raw"
    wiki_dir = topic_root / "wiki"

    # THE one rule for a GitHub repository link (task #244, one way in however the link arrives): an entry whose --source
    # or --source-url is a bare repo link is filed only from a raw wiki-fetch-repo.py made (`type: github-repo`, a
    # `commit:` and a `## Size summary`) for that same repository, given as --raw-path beside a local --source. Every other
    # route (a repo or page URL as --source, a fetch, --no-raw, no --raw-path, a README-only raw, a raw of another repo)
    # stops here, the first thing after the notebook is found: before any dedup, reuse, fetch or write.
    is_url = source.startswith(("http://", "https://"))
    # --source-url is read in every form a link is written in (no scheme, ssh); --source only as a full URL, since it may be a path
    repo_link = next((u for u, is_repo in ((source_url_override, github_repo_link), (source, github_repo_url)) if is_repo(u)), None)
    if repo_link:
        link_repo = "/".join(github_repo_link(repo_link))
        raw_of_repo = raw_repo(resolve_topic_path(topic_root, raw_path_override)) if raw_path_override else None
        if (fetch_only or no_raw or is_url or not raw_path_override
                or (raw_of_repo.agreed if raw_of_repo else None) != link_repo.lower()):
            print(repo_fetcher_hint(topic, repo_link, raw_path_override, topic_root, raw_of_repo), file=sys.stderr)
            return 2
        # stored and compared as the canonical link, however it was written
        source_url_override = f"https://github.com/{link_repo}"

    # Fail fast on a folder that would create a phantom new top-level wiki
    # folder (direct mode has no staging safety net to catch it later).
    # Staged mode already gets a soft warning + auto-fix at promote time via
    # wiki-promote.py's _normalize_target_folder, so only guard direct mode here.
    if folder and not staged:
        validated_folder, folder_error = validate_folder(wiki_dir, folder, allow_new_top_folder)
        if folder_error:
            print(folder_error, file=sys.stderr)
            return 1
        folder = validated_folder

    # --revises: a later snapshot of an existing entry (a repo that grew, a new
    # release). The older entry must exist; the frontmatter records the path the
    # way the lint resolves it — relative to the entry's own (final) folder. It
    # implies --force: sharing the older entry's source URL is the point.
    revises_rel = None
    if revises and not fetch_only:
        rev_path, rev_err = resolve_revises(wiki_dir, revises)
        if rev_err:
            print(f"Refusing to file: {rev_err}", file=sys.stderr)
            return 1
        base = wiki_dir / folder if folder else wiki_dir
        revises_rel = os.path.relpath(rev_path, base).replace(os.sep, "/")
        force = True

    # Dedup: if --source-url override (or source itself if it's a URL) is already
    # in the wiki, skip unless --force. Skipped in fetch-only mode (raw fetches
    # are idempotent at the file level — caller decides what to do). An internal://
    # URL names the authoring session, not a source: several entries from one
    # session share it (2026-09-15: a second decision entry was skipped as a dup).
    if not fetch_only:
        dedup_url = source_url_override or (source if source.startswith(("http://", "https://")) else None)
        if dedup_url and not force and not str(dedup_url).startswith("internal://"):
            existing = find_existing_by_url(wiki_dir, dedup_url, also=[topic_root / "_inbox" / "proposed"])
            if existing:
                print(f"Skip (dedup): URL already in wiki at {existing}")
                print(f"Use --force to re-ingest anyway, or --revises <slug> for a later snapshot of the same source.")
                print(f"duplicate_of={existing}")
                return 0

    # Acquire raw source. Skip the raw/ copy when:
    # - --raw-path override is given AND source is local (verbatim raw already exists)
    # - --no-raw flag is set (self-authored content with no external source)
    slug_hint = slugify(title) if title else None
    skip_raw_copy = no_raw or (bool(raw_path_override) and not is_url)
    # An arXiv paper link is a PDF: this fetch would save the abstract page (an abs link) or the PDF's
    # bytes as text (a pdf link). The script routes it, not a table row a session may skip (task #104).
    if is_url and not skip_raw_copy and (paper := arxiv_pdf_url(source)):
        # the link printed is the paper's, rebuilt from its id: no text of the source as typed reaches the command
        print(f"Refusing to fetch: {paper} is an arXiv paper; this fetch would save no paper text. Run:\n"
              f"  wiki-fetch-pdf.py --topic {topic} --source {paper} --ingested-by <who>\n"
              "(it downloads the PDF and keeps this link as source_url; then continue at step 2)", file=sys.stderr)
        return 2
    # A link that would add a line to the frontmatter, or a github.com link no known form reads, is refused before anything
    # is fetched or written, never passed on as a page (task #255); no text of the link is printed for the github.com case
    if problem := link_refusal(source, source_url_override):
        print(f"Refusing: {problem}", file=sys.stderr)
        return 2
    # A source fetched before is read from that raw, not fetched again (task #106); --refetch saves a
    # new copy on purpose (the source changed). A raw an entry already cites is a duplicate.
    prior = raw_for_source(raw_dir, source) if (fetch_only and is_url and not refetch) else None
    if prior:
        citing = citing_entries(topic_root).get(prior.name.rsplit(".", 1)[0], [])
        if citing:
            for e in citing:
                print(f"Duplicate: {source} was fetched before into raw/{prior.name}, which "
                      f"{e.relative_to(topic_root).as_posix()} cites")
                print(f"duplicate_of={e}")
            return 0
        print(f"  Reused: {source} was fetched before into raw/{prior.name}, which no entry cites yet "
              "(--refetch saves a new copy)")
    try:
        if prior:
            raw_path, body, suggested_title, source_url = prior, None, None, source
        else:
            raw_path, body, suggested_title, source_url = acquire_source(source, raw_dir, slug_hint, skip_raw_copy=skip_raw_copy)
    except Exception as e:
        print(f"Error acquiring source: {e}", file=sys.stderr)
        return 1

    # Fetch-only mode: stop here, just return the raw path so the caller (agent)
    # can read it, synthesize a curated summary, then call this script again
    # with --source <summary> --source-url <orig> --raw-path <raw> to file it.
    if fetch_only:
        print(f"raw_path={raw_path}")
        print(f"source_url={source_url}")
        if suggested_title:
            print(f"suggested_title={suggested_title}")
        # Content dedup before anyone reads it (task #81 P5): the same piece under another URL
        if raw_path:
            verdict = check_raw(Path(raw_path), topic_root)
            for line in report(verdict, topic_root):
                print(line)
            if not verdict.duplicate:
                print_tier_rubric()
        return 0

    final_title = title or suggested_title or Path(source).stem
    final_slug = slugify(final_title)

    # Apply overrides
    final_source_url = source_url_override or source_url
    if not source_url_override and str(tier) == "self" and str(final_source_url or "").startswith("file://"):
        # Our own page filed from a local draft (task #177, 2026-10-22): the draft is a temp file deleted once
        # filed, so file:// named nothing; the frontmatter spec's form is internal://synthesis/<date>-<slug>
        final_source_url = f"internal://synthesis/{datetime.now().strftime('%Y-%m-%d')}-{final_slug}"
    if no_raw:
        final_raw_path = None  # self-authored content has no raw archive
    else:
        final_raw_path = raw_path_override or (str(raw_path) if raw_path else None)

    # A relative --raw-path is relative to the TOPIC ROOT (the frontmatter
    # spec's convention: `raw/<file>.md`), NOT to the shell cwd. Bug fixed
    # 2026-09-02: resolving against cwd wrote a footer link that climbed out
    # of the notebook into whatever repo the agent happened to be sitting in.
    if final_raw_path:
        final_raw_path = resolve_topic_path(topic_root, final_raw_path)
        if not Path(final_raw_path).is_absolute() and not Path(final_raw_path).exists():
            print(f"  Warning: --raw-path {final_raw_path} not found under topic root "
                  f"({topic_root}) or cwd — frontmatter will carry a phantom raw_path.",
                  file=sys.stderr)

    # --keep-raw-file marks files of a repo raw the trim keeps (task #244): each must be a section of the raw, checked
    # before anything is written.
    if keep_raw_files:
        held = []
        if final_raw_path and Path(final_raw_path).is_file():
            try:
                held = section_paths(Path(final_raw_path).read_text(encoding="utf-8", errors="replace"))
            except ValueError:
                held = []
        bad = [k for k in keep_raw_files if k not in held]
        if bad:
            print(f"  Refusing to file: --keep-raw-file {', '.join(bad)} is no `## File:` or `## Code:` section of the raw "
                  f"({final_raw_path}). Nothing was written.", file=sys.stderr)
            return 1

    # Content dedup (task #81 P5): a raw that is a copy of one an entry already cites is the same
    # source under another URL; skipped like a URL duplicate unless --force.
    if final_raw_path and raw_path_override and not force and Path(final_raw_path).is_file():
        verdict = check_raw(Path(final_raw_path), topic_root)
        lines = report(verdict, topic_root)
        if verdict.duplicate:
            print("Skip (dedup): this raw is already filed under another source.")
            for line in lines:
                print(line)
            print("Use --force to file it anyway.")
            return 0
        for line in lines:
            print(f"  {line}")

    # A raw that holds only part of its source (task #96): an entry filed from it would read as covering the
    # whole. Refused unless the user said to file it anyway (--partial-source), and then the entry says so.
    completeness = raw_completeness(final_raw_path) if final_raw_path else None
    if completeness and completeness not in PARTIAL_COMPLETENESS:
        print(f"  Refusing to file: the raw's mark `completeness: {completeness}` is not one of full, "
              f"{', '.join(PARTIAL_COMPLETENESS[:-1])} or {PARTIAL_COMPLETENESS[-1]}. Fix the raw's frontmatter.",
              file=sys.stderr)
        return 1
    if completeness and not partial_source:
        print(f"  Refusing to file: the raw holds only a {completeness} of its source (completeness: "
              f"{completeness}). Get the whole source (a page no fetcher can get is saved as PDF by the user), "
              f"or, on the user's word, re-run with --partial-source '<why>' to file it marked as a {completeness}.",
              file=sys.stderr)
        return 1
    if completeness:
        print(f"  PARTIAL SOURCE (--partial-source, the raw is a {completeness}): {partial_source}")
    elif partial_source:
        print("  Note: the raw is not marked partial, so --partial-source was not needed; filed unmarked.")

    # ── Pre-write gate (2026-09-02): the mechanical half of the eval rubric ──
    # Deterministic checks shared with wiki-lint-mechanical.py (_entry_checks.py).
    # The agent's self-score covers only the judgment dimensions (extraction
    # fidelity, synthesis value); everything a script can decide is decided
    # here, by the script, not by the agent that wrote the draft. Hard failures
    # refuse to file. --no-gate '<reason>' overrides and prints the reason so
    # the override is visible in the cycle log.
    # The raw is read back so every `>` quote is checked against it (warnings).
    raw_text = read_raw_text(final_raw_path) if final_raw_path else None
    gate = check_entry_body(body, tags=tags, tier=tier, raw_text=raw_text)
    print(format_result(gate, final_title))
    if gate["errors"]:
        if no_gate:
            print(f"  GATE OVERRIDDEN (--no-gate): {no_gate}")
        else:
            print("  Refusing to file: entry fails the mechanical gate. Fix the errors "
                  "above, or re-run with --no-gate '<reason>' to file anyway.",
                  file=sys.stderr)
            return 1

    if tier is None:
        print("  Warning: --tier not provided. New entries should always specify a source quality tier (1=primary, 2=vendor, 3=expert, 4=community, self=our own synthesis). Pre-mortem fix #6.", file=sys.stderr)
    if confidence is None:
        print("  Warning: --confidence not provided. Assess how reliable this entry is: high (primary source fetched, corroborated), medium (single good source), low (synthesized from secondary refs).", file=sys.stderr)

    try:
        curated_path = write_curated(
            wiki_dir, folder, final_slug, final_title, body, final_source_url, tags,
            ingested_by=ingested_by, raw_path=final_raw_path, tier=tier, confidence=confidence,
            staged=staged, revises=revises_rel, source_completeness=completeness,
        )
    except FrontmatterError as e:
        print(f"  Refusing to file: the frontmatter would not parse ({e}). Nothing was written.",
              file=sys.stderr)
        return 1

    if not staged and final_raw_path:
        trim_filed_raw(final_raw_path, curated_path, keep_raw_files)

    # ── Integration step: bidirectional cross-link helpers ──────────────────
    # Mechanical only: detect broken outbound slug links and find inbound
    # mention candidates. Auto-rewrite unambiguous outbound matches in place.
    # Never auto-edit other files — inbound candidates are reported for the
    # agent to review.
    #
    # In --staged mode: skip outbound auto-rewrite entirely (don't touch other
    # files until promotion). Still scan for inbound candidates so we can
    # persist them in the metadata sidecar for /wiki-promote to consume.
    fixed = 0
    out_warnings = []
    inbound = []
    if not skip_integration:
        if not staged:
            fixed, out_warnings = resolve_outbound_links(curated_path, wiki_dir)
        else:
            out_warnings = check_outbound_links(curated_path, wiki_dir)
        inbound = find_inbound_candidates(curated_path, wiki_dir, final_title)

        if fixed:
            print(f"  Outbound links auto-rewritten: {fixed}")
        if out_warnings:
            print(f"  Outbound link warnings: {len(out_warnings)}")
            for text, target, candidates in out_warnings:
                print(f"    [{text}]({target}) — candidates: {candidates or 'none'}")
        if inbound:
            shown = inbound[:15]
            print(f"  Inbound mention candidates ({len(inbound)} files):")
            for path, term, snippet in shown:
                rel = path.relative_to(wiki_dir).as_posix()
                print(f"    {rel}  [{term}]  ...{snippet}...")
            if len(inbound) > 15:
                print(f"    ... and {len(inbound) - 15} more (truncated)")
            if staged:
                print(f"  → backlinks deferred to /wiki-promote (saved to metadata sidecar)")
            else:
                print(f"  → consider adding backlinks to {curated_path.name} from these files")

    # In staged mode, write the sidecar metadata so /wiki-promote can finish
    # the integration on acceptance. The sidecar contains: target folder
    # (where this entry should land on promotion), inbound candidates (files
    # that mention this topic but don't link to it yet), and suggested
    # backlinks (the same list, formatted for one-shot application).
    if staged:
        sidecar = curated_path.with_suffix(".proposed_metadata.json")
        # Contract: inbound_candidates is the ranked shortlist (informational,
        # up to 15); suggested_backlinks is the curated set wiki-promote will
        # actually apply (up to 8). Both exclude machine/hub files (2026-09-13).
        ranked = _curate_backlink_candidates(inbound, wiki_dir, max_n=15, entry_path=curated_path)
        curated = ranked[:8]
        if inbound:
            print(f"  → sidecar: {len(curated)} suggested backlink(s) curated from "
                  f"{len(inbound)} candidate(s) (hub/machine files excluded, cap 8)")
        meta = {
            "target_folder": folder or "",
            "target_path": str((wiki_dir / folder / curated_path.name) if folder
                               else (wiki_dir / curated_path.name)),
            "source_url": final_source_url or "",
            "title": final_title,
            "tier": tier,
            "confidence": confidence,
            "inbound_candidates": [
                {
                    "path": str(path.relative_to(wiki_dir).as_posix()),
                    "term": term,
                    "snippet": snippet,
                }
                for path, term, snippet in ranked
            ],
            "suggested_backlinks": [
                {
                    "file": str(path.relative_to(wiki_dir).as_posix()),
                    "link_text": final_title,
                    "link_target": curated_path.name,
                }
                for path, _term, _snippet in curated
            ],
            "created": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        if keep_raw_files:
            meta["keep_raw_files"] = list(keep_raw_files)  # the promotion's trim keeps these files of the repo raw
        if unsure is not None:
            meta["unsure"] = {"reason": unsure.strip(), "yes_at": None}  # wiki-promote.py holds it until the yes
        sidecar.write_text(json.dumps(meta, indent=2, ensure_ascii=False),
                           encoding="utf-8")
        print(f"  Metadata: {sidecar}")
        print(f"  Status:   proposed — use /wiki-promote to move to {folder or '<wiki root>'}/")

    # Regenerate INDEX (skip in staged mode — entry isn't in the wiki yet)
    if staged:
        no_index = True

    if not no_index:
        index_script = Path(__file__).parent / "wiki-index.py"
        if index_script.exists():
            print(f"  Regenerating _INDEX.md...")
            result = subprocess.run(
                [sys.executable, str(index_script), "--topic", topic, "--vault", str(vault_root)],
                capture_output=True, text=True,
            )
            if result.returncode != 0:
                print(f"  Warning: index generation failed: {result.stderr.strip()}")
            else:
                # Print the index script's status lines indented
                for line in result.stdout.strip().splitlines():
                    print(f"    {line}")
        else:
            print(f"  Warning: wiki-index.py not found at {index_script}")

    # Machine-parseable summary for callers (agent + future scripts)
    print(f"wiki_path={curated_path}")
    print(f"wiki_slug={curated_path.stem}")
    print(f"outbound_fixed={fixed}")
    print(f"outbound_warnings={len(out_warnings)}")
    print(f"inbound_candidates={len(inbound)}")

    return 0


def check_duplicate(vault_root, topic, target):
    """--check-duplicate: is this raw a copy of one an entry already cites? Exit 0 no, 3 yes
    (duplicate_of= names the entry), 2 when the raw does not exist. Run before reading a raw."""
    topic_root = Path(vault_root) / topic
    raw = Path(target)
    if not raw.is_absolute():
        raw = topic_root / target if (topic_root / target).exists() else raw
    if not raw.is_file():
        print(f"Error: --check-duplicate {target}: no such raw under {topic_root} or the cwd", file=sys.stderr)
        return 2
    verdict = check_raw(raw, topic_root)
    for line in report(verdict, topic_root):
        print(line)
    if not verdict.duplicate:
        print("no duplicate found")
        print_tier_rubric()
    return 3 if verdict.duplicate else 0


def regate_entry(vault_root, topic, target):
    """Re-run the pre-write gate on an entry already staged or filed, writing nothing.

    A worker that fixes a gate warning by hand cannot re-file (dedup refuses, and
    --force makes a `-2` copy), so the fix was never re-checked (task #81 P2,
    cycles 2026-10-05-03/-04). `target` is a path, or a slug looked up in
    _inbox/proposed/ first, then anywhere under wiki/. Exit 0 clean or warnings
    only, 1 on a gate or frontmatter error, 2 when no single entry matches."""
    topic_root = Path(vault_root) / topic
    wiki_dir = topic_root / "wiki"
    path = Path(target)
    if not path.is_file():
        slug = Path(target).name.removesuffix(".md")
        staged = topic_root / "_inbox" / "proposed" / f"{slug}.md"
        matches = [staged] if staged.is_file() else sorted(wiki_dir.rglob(f"{slug}.md"))
        if len(matches) != 1:
            found = ", ".join(str(m) for m in matches) or "none"
            print(f"Error: --regate {target}: expected one entry in {topic_root}, found {found}",
                  file=sys.stderr)
            return 2
        path = matches[0]

    text = path.read_text(encoding="utf-8")
    fm_errors = [f"{code}: {detail}" for sev, code, detail in check_frontmatter_loadable(text)
                 if sev == "ERROR"]
    fm, body = split_frontmatter(text)
    tags = fm.get("tags")
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.strip("[]").split(",") if t.strip()]
    raw_file = None
    rp = str(fm.get("raw_path") or "").strip()
    if rp and not rp.startswith("("):
        raw_file = next((c for c in (topic_root / rp, wiki_dir / rp) if c.exists()), None)
        if raw_file is None:
            print(f"  Warning: raw_path {rp} not found; quotes are not checked.", file=sys.stderr)
    gate = check_entry_body(body, tags=tags, tier=fm.get("tier"),
                            raw_text=read_raw_text(raw_file) if raw_file else None, kind=fm.get("kind"))
    gate["errors"] = fm_errors + gate["errors"]
    print(format_result(gate, fm.get("title") or path.stem))
    print(f"regate_path={path}")
    print(f"regate_errors={len(gate['errors'])}")
    print(f"regate_warnings={len(gate['warnings'])}")
    return 1 if gate["errors"] else 0


def main():
    parser = argparse.ArgumentParser(description="Update (add) a source to a topic wiki")
    parser.add_argument("--topic", required=True, help="Topic name (folder under vault)")
    parser.add_argument("--folder", default="", help="Concept subfolder under wiki/ — pass the FULL taxonomy path (e.g. 'research/orchestration'), never a bare leaf ('orchestration'). A bare leaf that unambiguously matches one canonical folder is auto-prefixed with a printed note; anything else that doesn't already exist under wiki/ is refused (see --allow-new-top-folder) to prevent silently creating a phantom top-level folder.")
    parser.add_argument("--allow-new-top-folder", action="store_true", help="Confirm that --folder should create a genuinely new top-level folder under wiki/ (bypasses the phantom-folder guard). Use only when you actually mean a new top-level taxonomy branch, not a typo.")
    parser.add_argument("--source", required=False, help="URL or local file path (the body content). Not required for --slug-for mode.")
    parser.add_argument("--source-url", default=None, help="Override source URL stored in frontmatter (use when --source is a local synthesized summary but the canonical URL is elsewhere — e.g. YouTube case)")
    parser.add_argument("--raw-path", default=None, help="Override raw archive path stored in frontmatter and footer link (e.g. pre-fetched YouTube transcript path)")
    parser.add_argument("--title", help="Override auto-detected title")
    parser.add_argument("--tags", default="", help="Comma-separated tags")
    parser.add_argument("--ingested-by", default=None, help="Who ingested this (claude-code, clawd, cli)")
    parser.add_argument("--vault", default=None, help=f"Vault root (default: {DEFAULT_VAULT})")
    parser.add_argument("--no-index", action="store_true", help="Skip _INDEX.md regeneration")
    parser.add_argument("--force", action="store_true", help="Re-ingest even if source URL already in wiki")
    parser.add_argument("--fetch-only", action="store_true", help="Only fetch source to raw/, do NOT file a curated wiki entry. Prints raw_path= for the caller to read and synthesize on top of.")
    parser.add_argument("--refetch", action="store_true", help="With --fetch-only: save a new raw even when one was fetched from this source before (the source changed). Without it, an earlier raw is reused.")
    parser.add_argument("--no-raw", action="store_true", help="Self-authored content with no external source. Skip the raw/ copy and omit raw_path from frontmatter. Use for design docs, decisions, session synthesis, etc.")
    parser.add_argument("--tier", default=None, choices=["1", "2", "3", "4", "self"], help="Source quality tier: 1=peer-reviewed/primary (papers, official spec docs, source code), 2=established documentation (vendor docs, framework docs, official blog), 3=reputable expert/first-hand (founder posts, expert blogs, conf talks, journalism), 4=community (Medium, Reddit, anonymous gists), self=self-authored synthesis. STRONGLY recommended for every new entry — prerequisite for source-quality-aware answer weighting and the future nightly auto-ingest cycle's quarantine rules.")
    parser.add_argument("--confidence", default=None, choices=["high", "medium", "low"], help="Entry confidence level. Measures how reliable OUR entry is (not the source — that's tier). high=primary source fetched + corroborated, medium=single good source fetched, low=synthesized from secondary refs or source not fetched. STRONGLY recommended for every new entry.")
    parser.add_argument("--slug-for", dest="slug_for", action="store_true", help="Lookup mode: print the canonical slug + path for --title without ingesting. Use during batch ingestion to discover slugs ahead of time so cross-references in entry bodies match the actual filenames.")
    parser.add_argument("--revises", default=None, metavar="SLUG_OR_PATH",
                        help="This entry is a later snapshot of an existing entry (a repo that grew, a new release): "
                             "writes `revises:` with the older entry's path, refuses if no such entry exists, and "
                             "implies --force so the shared source URL does not stop it.")
    parser.add_argument("--skip-integration", action="store_true", help="Skip the post-write integration step (outbound link resolution + inbound mention scan). Default is to run it.")
    parser.add_argument("--staged", action="store_true",
                        help="Stage the entry to _inbox/proposed/ instead of filing directly to wiki/<folder>/. "
                             "Adds status: proposed to frontmatter and writes a .proposed_metadata.json sidecar "
                             "containing the target folder, inbound link candidates, and suggested backlinks "
                             "for /wiki-promote to finish the integration on acceptance. Safe for automated runs. "
                             "With neither --staged nor --direct, the notebook's confirm_before_promote decides: "
                             "true (the default) stages, false files directly (task #184).")
    parser.add_argument("--direct", action="store_true",
                        help="File directly into wiki/<folder>/ even when the notebook's confirm_before_promote is "
                             "true. For this run only; the setting stays as it is.")
    parser.add_argument("--no-gate", nargs="?", const="no reason given", default=None, metavar="REASON",
                        help="Override the pre-write mechanical gate (missing TL;DR, fewer than 2 Related links, "
                             "etc. — see _entry_checks.py) and file anyway. Give a reason; it is printed with the "
                             "entry so the override is visible in the cycle log. Warnings never block.")
    parser.add_argument("--partial-source", default=None, metavar="REASON",
                        help="File an entry whose raw holds only part of its source (its frontmatter says "
                             "completeness: preview or summary: an X Article or long post, a paywalled page), which "
                             "is refused otherwise. Only on the user's word; the entry gets source_completeness: and "
                             "the reason is printed.")
    parser.add_argument("--keep-raw-file", action="append", default=None, metavar="PATH",
                        help="For an entry filed from a GitHub repo raw: keep this file's section in the raw after the "
                             "trim (repeatable). The trim keeps the README, every doc file the entry names or `>`-quotes "
                             "and these; every other file becomes one permanent link. A staged entry records the marks "
                             "in its sidecar for the promotion. Refused when it is no section of the raw.")
    parser.add_argument("--unsure", default=None, metavar="WHAT_I_SAW",
                        help="The writer could not settle that the repository is legitimate: file the entry staged "
                             "(whatever the notebook's promote setting says) with this reason in its sidecar, so "
                             "wiki-promote.py holds it until the user's yes. Not with --direct or --fetch-only.")
    parser.add_argument("--regate", default=None, metavar="SLUG_OR_PATH",
                        help="Re-run the gate on an entry already staged or filed (a path, or a slug looked up in "
                             "_inbox/proposed/ then wiki/), against its raw_path, after fixing a warning by hand. "
                             "Writes nothing and skips dedup. Exit 0 clean or warnings only, 1 on an error, "
                             "2 when no single entry matches.")
    parser.add_argument("--check-duplicate", default=None, metavar="RAW",
                        help="Before reading a raw: is it a copy of a raw an entry (filed or staged) already cites? "
                             "An exact copy or a near-identical text exits 3 with duplicate_of=; a partial overlap "
                             "warns; exit 0 otherwise, 2 when the raw does not exist.")
    args = parser.parse_args()
    if args.unsure is not None:
        if not args.unsure.strip():
            parser.error("--unsure needs a reason: what you saw that left you unsure the repository is legitimate")
        if args.direct:
            parser.error("--unsure and --direct cannot go together: an unsure entry is staged until the user says yes")
        if args.fetch_only:
            parser.error("--unsure and --fetch-only cannot go together: --unsure goes with the filing of an entry")
    if args.staged and args.direct:
        parser.error("--staged and --direct contradict each other: pass one, or neither to follow the notebook's "
                     "confirm_before_promote")

    notebook = args.topic
    # --topic <registry notebook> resolves through the registry from any cwd;
    # an explicit --vault keeps the legacy <vault>/<topic> join (2026-09-13).
    args.vault, args.topic = _resolve_vault_topic(args.topic, args.vault)
    # Lookup mode — no ingestion, just print the slug + path
    if args.slug_for:
        return print_slug_for(args.vault, args.topic, args.folder, args.title)
    if args.regate:
        return regate_entry(args.vault, args.topic, args.regate)
    if args.check_duplicate:
        return check_duplicate(args.vault, args.topic, args.check_duplicate)

    if not args.source:
        parser.error("--source is required (unless using --slug-for)")

    if not args.fetch_only:
        # task #184: until 2026-10-19 only /wrap-up read confirm_before_promote, and this script filed directly
        # unless told --staged, whatever the notebook said
        if args.unsure is not None:
            # a repo the writer could not vouch for waits for the user's yes, whatever the notebook's setting says (task #244)
            args.staged = True
            print("promote_mode=staged (--unsure: held for the user's yes)")
        elif args.staged or args.direct:
            print(f"promote_mode={'staged' if args.staged else 'direct'} "
                  f"(--{'staged' if args.staged else 'direct'} typed for this run)")
        else:
            wait, where = confirm_before_promote(notebook)
            args.staged = wait
            print(f"promote_mode={'staged' if wait else 'direct'} "
                  f"(confirm_before_promote: {str(wait).lower()}, from {where})")

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    return add_to_wiki(
        args.vault, args.topic, args.folder, args.source, args.title, tags, args.no_index,
        ingested_by=args.ingested_by,
        source_url_override=args.source_url,
        raw_path_override=args.raw_path,
        force=args.force,
        fetch_only=args.fetch_only,
        refetch=args.refetch,
        no_raw=args.no_raw,
        skip_integration=args.skip_integration,
        tier=args.tier,
        confidence=args.confidence,
        staged=args.staged,
        allow_new_top_folder=args.allow_new_top_folder,
        no_gate=args.no_gate,
        revises=args.revises,
        partial_source=args.partial_source,
        keep_raw_files=args.keep_raw_file,
        unsure=args.unsure,
    )


if __name__ == "__main__":
    sys.exit(main())
