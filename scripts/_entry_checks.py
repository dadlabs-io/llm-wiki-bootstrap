#!/usr/bin/env python3
"""Shared body-level checks for wiki entries — the MECHANICAL half of the eval rubric.

Single source of truth for every structural rule the eval rubric
("Scoring an entry" in the wiki-authoring practice, `framework-docs/wiki-authoring-best-practices.md`) and the wiki-update skill
state in prose. Two callers:

  * `wiki-update.py`           — pre-write GATE. Hard failures refuse to file
                                  (override with --no-gate + a printed reason).
  * `wiki-lint-mechanical.py`  — backlog VIEW. Same checks over every existing
                                  entry, warn-only, so drift is visible.

Why one module: a rule that lives only as prose in a SKILL.md is enforced only
by the drafting agent's goodwill — and the drafting agent scoring its own
draft is circular. The 2026-08-13 lint retrofit found exactly that: "everything
the lint script checks is clean; everything it doesn't check has decayed."
Pairing each prose rule with a deterministic check (the hybrid-artifact
pattern — Huk, "Context as Code", O'Reilly Radar 2026-06-03; ingested into
agentic-design 2026-09-02) is the fix. The judgment dimensions of the rubric
(extraction fidelity, synthesis value) stay with the agent; everything here is
what a script can decide.

Checks (rubric dimension → rule → severity):
  structure  → a `## TL;DR` section exists                         → ERROR
  cross-link → a `## Related…` section with >= 2 links to .md files → ERROR
               (tier `self` entries: WARNING — project notes may legitimately
               start thin, and the CLAUDE.md inline-filing flow files them)
  metadata   → >= 3 tags                                            → WARNING
  structure  → < 30 non-blank lines AND < 300 words, no `stub` tag    → WARNING
  fidelity   → numeric claims in prose outside a `>` blockquote      → WARNING
               (numbers must be quoted + attributed; paraphrased numbers drift.
               Only a line starting with `>` counts as quoted — a number inside
               inline quotation marks "like this" is still prose to this check.
               Not on a `kind: living` page, which describes our own system)
  structure  → layout: body (TL;DR … Related) → Source/Raw footer →  → ERROR
               auto backlinks block; nothing after the footer except
               that block, nothing after the block (2026-09-14)
  fidelity   → every quoted span on a `>` line is in the raw source,   → WARNING
               its `...` pieces in the source's order (2026-09-23; only
               when the caller passes the raw text — see check_quotes; a PDF
               page's `## Page N (...)` heading and the bare page number
               beside it are ignored — see drop_page_breaks)

Retired entries (`superseded_by` / `status: superseded`, frontmatter spec) are
exempt, and `is_superseded()` is how the INDEX, MAP, search and the orphan list
skip them. `add_related_link()` is the one place a script adds a Related link.

System pages (HOME.md, README.md, _MAP.md, _INDEX.md, index.md) and
framework-contract docs are skipped by `is_exempt()`.

Also here (2026-09-08): `check_frontmatter_loadable()` — does the YAML block
parse at all? Used by the lint (entries + installed skills/agents), and through
`frontmatter_errors()`, its ERRORs as lines, by `_install_tooling.py` (refuses to
install a skill/agent whose frontmatter the loader would drop), `wiki-update.py`
and `wiki-promote.py`. Loadability is checked on the RAW block, not on the parsed
dict — `split_frontmatter()` strips quotes, so a parsed value can't tell you
whether it was quoted.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

SYSTEM_STEMS = {"_INDEX", "_MAP", "HOME", "README", "index", "_pending-list"}

MIN_RELATED_LINKS = 2
MIN_TAGS = 3
STUB_LINE_THRESHOLD = 30
STUB_WORD_THRESHOLD = 300

# A `## TL;DR` heading, or the older bold-lead style `**TL;DR**: …` at line
# start (61 entries in agentic-design used it when this check was added).
_TLDR_RE = re.compile(r"^(?:#{1,6}\s*\**\s*|\*\*\s*)TL;?DR\b", re.IGNORECASE | re.MULTILINE)
_RELATED_HEADING_RE = re.compile(r"^(#{1,6})\s*\**\s*Related\b", re.IGNORECASE | re.MULTILINE)
_HEADING_RE = re.compile(r"^(#{1,6})\s", re.MULTILINE)
_MD_LINK_RE = re.compile(r"\]\(([^)\s]+\.md)(?:#[^)]*)?\)")
# Numeric claims that the rubric says must be blockquoted + attributed.
# Deliberately narrow: percentages, multipliers, token/star/size counts,
# latencies, money. Bare integers (dates, step numbers, list numbers) are
# NOT matched — they are almost never "claims".
_NUMBER_CLAIM_RE = re.compile(
    r"(?<![\w./-])"
    r"(?:\$\s?\d[\d,]*(?:\.\d+)?[kKmMbB]?"                   # money
    r"|\d[\d,]*(?:\.\d+)?\s?(?:%|percent|×|x(?![\w-])"       # 40%, 3x, 2.5×
    r"|[kKmMbB]\s?(?:tokens?|stars?|params?|parameters|users?|rows?|docs?|files?)"
    r"|tokens?|stars?|ms|milliseconds|seconds?|minutes?|hours?|GB|MB|TB|LOC)"
    r"(?![\w-]))"
)


# ── Parsing helpers (kept local to avoid circular imports) ───────────────────


FRONTMATTER_BLOCK = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)


def yaml_scalar(value: str) -> str:
    """One scalar as YAML reads the forms the wiki writes: a double-quoted value decoded (`\\"`, `\\\\`, `\\u00e9`;
    json.dumps writes them), a single-quoted one with its pair off and `''` as a quote, anything else as it stands.
    Until 2026-10-22 each script stripped every quote at both ends (task #177)."""
    v = value.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            out = json.loads(v)
            return out if isinstance(out, str) else v[1:-1]
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def split_frontmatter(text: str, flat: bool = False):
    """Return (frontmatter_dict, body): the one frontmatter parser every script uses (task #177, 2026-10-22).
    Minimal YAML: top-level `key: value` lines (an indented line is never a top-level key; a repeated key, the
    last wins), values by yaml_scalar(); inline `[a, b]` and block (`- item`) lists as lists; an empty value is
    "". The body starts on the line after the closing `---`. No block at the top: ({}, text).
    flat=True keeps every value a string, for scripts that read fields as text: an inline list stays its own
    `[a, b]` text and block-list items are skipped (their key reads ""), as those scripts always had it."""
    m = FRONTMATTER_BLOCK.match(text)
    if not m:
        return {}, text
    fm: dict = {}
    last_key = None
    for line in m.group(1).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") or stripped == "-":
            if last_key is not None and not flat:
                if not isinstance(fm.get(last_key), list):
                    if fm.get(last_key):
                        continue  # a list item under a scalar: not this parser's business
                    fm[last_key] = []
                fm[last_key].append(yaml_scalar(stripped[1:]))
            continue
        if line[0] in " \t" or ":" not in line:
            continue  # a nested mapping or a continuation line
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if value.startswith("[") and value.endswith("]"):
            fm[key] = value if flat else [yaml_scalar(v) for v in value[1:-1].split(",") if v.strip()]
        else:
            fm[key] = yaml_scalar(value)
        last_key = key
    return fm, text[m.end():]


def check_frontmatter_loadable(text: str) -> list[tuple[str, str, str]]:
    """Frontmatter LOADABILITY check — does the YAML block parse at all?

    Returns [(severity, code, detail)] with severity "ERROR" or "WARNING".
    An unparseable block is worse than a missing field: Claude Code's skill
    loader drops EVERY field, so the skill is listed by its H1 instead of its
    description and never triggers by description (found 2026-09-06: wrap-up,
    wiki-rollback, wiki-ingester all shipped this way; rule from Trail of Bits'
    plugin validator, via the agent-builder handoff of the same day).

      ERROR   frontmatter-unquoted-scalar     top-level plain scalar contains `: `
                                              (or ends with `:`) — "mapping values
                                              are not allowed here"
      ERROR   frontmatter-reserved-indicator  plain scalar starts with a YAML
                                              indicator (* & ! % @ `)
      WARNING description-comment-truncates   plain scalar contains ` #` — YAML
                                              starts a comment there and silently
                                              truncates the value
      ERROR   frontmatter-yaml-parse          PyYAML (when installed) rejects the
                                              block for any other reason

    Only top-level `key: value` lines are inspected; quoted (" '), block (| >)
    and flow ([ {) scalars are skipped — those forms are what the fix looks like.
    """
    findings: list[tuple[str, str, str]] = []
    if not text.startswith("---"):
        return findings
    end = text.find("\n---", 3)
    if end < 0:
        return [("ERROR", "frontmatter-yaml-parse", "opening --- without a closing ---")]
    header = text[3:end]
    for raw_line in header.splitlines():
        if not raw_line.strip() or raw_line.startswith((" ", "\t", "#", "-")):
            continue  # continuation / list item / comment — not a top-level scalar
        if ":" not in raw_line:
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not value or value[0] in "\"'|>[{":
            continue  # empty (block follows), quoted, block scalar, or flow — safe
        if value[0] in "*&!%@`":
            findings.append(("ERROR", "frontmatter-reserved-indicator",
                             f"`{key}:` starts with `{value[0]}` — quote the value"))
            continue
        if ": " in value or value.endswith(":"):
            findings.append(("ERROR", "frontmatter-unquoted-scalar",
                             f"`{key}:` contains `: ` unquoted — quote the value (every field is dropped otherwise)"))
        if " #" in value:
            findings.append(("WARNING", "description-comment-truncates",
                             f"`{key}:` contains ` #` unquoted — YAML treats the rest as a comment"))
    try:  # belt and braces: a real parser, when one is available
        import yaml  # type: ignore
        try:
            parsed = yaml.safe_load(header)
            if not isinstance(parsed, dict):
                findings.append(("ERROR", "frontmatter-yaml-parse", "block does not parse to a mapping"))
        except Exception as e:  # noqa: BLE001
            msg = str(e).splitlines()[0][:100]
            if not any(code == "frontmatter-unquoted-scalar" for _, code, _ in findings):
                findings.append(("ERROR", "frontmatter-yaml-parse", msg))
    except ImportError:
        pass
    return findings


def frontmatter_errors(text: str) -> list[str]:
    """The ERROR findings of check_frontmatter_loadable() as "<code>: <detail>", warnings left out."""
    return [f"{code}: {detail}" for sev, code, detail in check_frontmatter_loadable(text) if sev == "ERROR"]


def is_exempt(path, fm: dict | None = None, wiki_root=None) -> bool:
    """System / hub / framework-contract pages are not 'entries' and skip body checks.
    Pass `wiki_root` to also exempt files sitting directly at the wiki root
    (HOME, glossary, concept-gaps, user guide, system overview — hub pages by
    position, whatever their names)."""
    path = Path(path)
    stem = path.stem
    if stem in SYSTEM_STEMS or stem.startswith("_"):
        return True
    if wiki_root is not None:
        try:
            if path.resolve().parent == Path(wiki_root).resolve():
                return True
        except OSError:
            pass
    if fm and str(fm.get("framework-contract", "")).lower() == "true":
        return True
    if fm and str(fm.get("type", "")).lower() in {"rollback", "review"}:
        return True
    if is_superseded(fm):
        return True
    return False


def is_superseded(fm: dict | None) -> bool:
    """Retired per the frontmatter spec: `superseded_by: <successor>` (and
    `status: superseded`). The entry stays on disk (no deletion, only
    forgetting); the INDEX, MAP, search results, body checks and orphan list
    skip it."""
    if not fm:
        return False
    return bool(fm.get("superseded_by")) or str(fm.get("status", "")).strip().lower() == "superseded"


# The entry layout: body (TL;DR … `## Related`) → the Source/Raw footer that
# wiki-update.py writes last → the block wiki-reciprocate-backlinks.py appends.
_FOOTER_RE = re.compile(r"\n---[ \t]*\n\s*\*\*Source\*\*:[^\n]*(?:\n\s*\*\*Raw\*\*:[^\n]*)?")
_BACKLINKS_START = "<!-- BACKLINKS-AUTO START -->"
_BACKLINKS_END = "<!-- BACKLINKS-AUTO END -->"
_BACKLINKS_RE = re.compile(re.escape(_BACKLINKS_START) + r".*?" + re.escape(_BACKLINKS_END), re.DOTALL)


def _strip_footer(body: str) -> str:
    """Drop the footer's own lines and any auto-managed BACKLINKS block so their
    links/numbers don't count. Until 2026-09-14 this cut from the footer to the
    end of the file, so a `## Related` section sitting after the footer vanished
    and was reported as missing (60 agentic-design entries)."""
    return _FOOTER_RE.sub("", _BACKLINKS_RE.sub("", body))


def layout_errors(body: str) -> list[str]:
    """Anything after the footer other than the backlinks block, or anything
    after the backlinks block, is out of order."""
    errors = []
    end = body.find(_BACKLINKS_END)
    if end >= 0 and body[end + len(_BACKLINKS_END):].strip():
        heads = re.findall(r"^#{1,6}\s*(.+?)\s*$", body[end:], re.MULTILINE)
        what = f"`## {heads[0]}`" if heads else "text"
        errors.append(f"{what} after the auto backlinks block — that block is always last; move it "
                      "above the Source/Raw footer (rubric: structure)")
    feet = list(_FOOTER_RE.finditer(body))
    if feet:
        start = body.find(_BACKLINKS_START, feet[-1].end())
        between = body[feet[-1].end():start if start >= 0 else len(body)]
        if between.strip():
            heads = re.findall(r"^#{1,6}\s*(.+?)\s*$", between, re.MULTILINE)
            what = f"`## {heads[0]}`" if heads else "text"
            errors.append(f"{what} after the Source/Raw footer — the footer follows the body; move it "
                          "above the footer (rubric: structure)")
    return errors


def add_related_link(text: str, bullet: str) -> str:
    """Add one `- [title](path) — why` bullet where the layout puts it: at the
    end of the first `## Related…` section above the footer; with no such
    section, a new `## Related in this wiki` just above the footer (else above
    the backlinks block, else at the end)."""
    stop = len(text)
    foot = _FOOTER_RE.search(text)
    if foot:
        stop = foot.start()
    block = text.find(_BACKLINKS_START)
    if 0 <= block < stop:
        stop = block
    m = _RELATED_HEADING_RE.search(text, 0, stop)
    if m:
        line_end = text.find("\n", m.end(), stop)
        line_end = stop if line_end < 0 else line_end
        sec_end = stop
        for h in _HEADING_RE.finditer(text, line_end, stop):
            if len(h.group(1)) <= len(m.group(1)):
                sec_end = h.start()
                break
        items = list(re.finditer(r"^[ \t]*[-*] .*$", text[line_end:sec_end], re.MULTILINE))
        if items:
            at = line_end + items[-1].end()
            return text[:at] + "\n" + bullet + text[at:]
        return text[:line_end] + "\n\n" + bullet + text[line_end:]
    head, tail = text[:stop].rstrip("\n"), text[stop:].lstrip("\n")
    return f"{head}\n\n## Related in this wiki\n\n{bullet}\n" + (f"\n{tail}" if tail else "")


def _prose_only(body: str) -> str:
    """Body with fenced code, inline code, blockquote lines, and table rows removed."""
    b = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    b = re.sub(r"`[^`\n]*`", "", b)
    keep = []
    for line in b.splitlines():
        s = line.lstrip()
        if s.startswith(">") or s.startswith("|"):
            continue
        keep.append(line)
    return "\n".join(keep)


def _related_section(body: str) -> str | None:
    """Text of the first `## Related…` section (up to the next heading of the
    same or higher level), or None if absent."""
    m = _RELATED_HEADING_RE.search(body)
    if not m:
        return None
    level = len(m.group(1))
    start = m.end()
    for h in _HEADING_RE.finditer(body, start):
        if len(h.group(1)) <= level:
            return body[start:h.start()]
    return body[start:]


# ── Quotes against the raw (2026-09-23) ──────────────────────────────────────
# agent-builder checked six sonnet-ingested entries against their raws
# (2026-09-23 ingest-fidelity handoff): quotes spliced in reverse order, lightly
# reworded, model names swapped inside `>` lines, one phrase that is nowhere in
# the source. Every worker self-scored fidelity 3.5-5.0. A `>` line is this
# wiki's claim "the source says exactly this", so a script checks it.
#
# Comparison is on word tokens with case, punctuation, whitespace and speech
# fillers removed and the tokens then run together: auto-caption raws break
# words across lines ("have\n\nn't") and carry "uh"/"um", which a quote rightly
# drops. A changed word, a changed number or a reordered splice still differs.

RAW_TEXT_SUFFIXES = {".md", ".txt", ".vtt", ".srt", ".html", ".htm", ".ipynb", ".json", ".py", ".yaml", ".yml"}
QUOTE_MIN_TOKENS = 4  # shorter spans ("Departments", "version") are labels, not claims
_FILLERS = {"uh", "um", "uhm", "hmm", "ahem", "er", "erm", "mm"}
_WORD_RE = re.compile(r"[^\W_]+")
_QUOTED_SPAN_RE = re.compile(r'"([^"\n]+)"')
# `...`, `…` and a `[bracketed insertion]` all mark where the quote leaves the source
_ELLIPSIS_RE = re.compile(r"\s*(?:\[[^\]\n]*\]|\.\.\.|…)\s*")
_MD_LINK_TEXT_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_TAG_RE = re.compile(r"<[^>\n]{1,200}>")
# Transcript timestamps ("11:39", "[00:23:00]", "1:02:03.500") sit between the
# words of a spoken sentence in many raws.
_TIMESTAMP_RE = re.compile(r"[\[(]?\b\d{1,2}(?::\d{2}){1,2}(?:[.,]\d+)?\b[\])]?")


def _norm_quotes(s: str) -> str:
    """HTML entities decoded (raws keep `&#x27;`), curly double quotes made straight."""
    return html.unescape(s).translate({0x201C: '"', 0x201D: '"', 0x201E: '"', 0x00AB: '"', 0x00BB: '"'})


def _squash(text: str) -> str:
    """Word tokens, lower-cased, fillers and timestamps dropped, run together."""
    text = _TIMESTAMP_RE.sub(" ", _MD_LINK_TEXT_RE.sub(r"\1", text))
    return "".join(t for t in (w.lower() for w in _WORD_RE.findall(text)) if t not in _FILLERS)


def _longest_prefix_in(key: str, raw: str) -> int:
    lo, hi = 0, len(key)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if key[:mid] in raw:
            lo = mid
        else:
            hi = mid - 1
    return lo


def _raw_file_text(path: Path) -> str | None:
    suffix = path.suffix.lower()
    if suffix not in RAW_TEXT_SUFFIXES:
        return None  # a PDF or an image: no text to check against
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if suffix == ".ipynb":
        import json
        def joined(v):
            return "".join(v) if isinstance(v, list) else str(v or "")
        try:
            parts = []
            for c in json.loads(text).get("cells", []):
                parts.append(joined(c.get("source")))
                for o in c.get("outputs", []):  # printed results are quoted too
                    parts.append(joined(o.get("text")))
                    parts.append(joined((o.get("data") or {}).get("text/plain")))
            return "\n".join(parts)
        except (ValueError, AttributeError):
            return text
    if suffix in {".vtt", ".srt"}:
        text = "\n".join(ln for ln in text.splitlines() if "-->" not in ln and not ln.strip().isdigit())
    if suffix in {".vtt", ".srt", ".html", ".htm"}:
        text = _TAG_RE.sub(" ", text)
    return text


def read_raw_text(path) -> str | None:
    """The raw source's text for check_quotes: a file, or every text file under
    a folder raw_path. None when there is nothing textual to compare with."""
    path = Path(path)
    if path.is_dir():
        parts = [t for f in sorted(path.rglob("*")) if f.is_file() and (t := _raw_file_text(f))]
        return "\n".join(parts) or None
    if path.is_file():
        return _raw_file_text(path)
    return None


# How much of its source a raw holds (task #96, from Chubby Skills): a fetcher that got only part of it writes
# `completeness: preview` (the opening: an X Article or long post, a paywalled page) or `summary` (a description
# in place of the source). No mark, or `full`, is the whole source. Raws saved before the mark carry its old
# signs: the page fetcher's `paywall:` line and the X fetcher's long-post note.
PARTIAL_COMPLETENESS = ("preview", "summary")
_LONG_POST_NOTE = "> **Note**: this tweet has a `note_tweet`"


def raw_completeness(path) -> str | None:
    """The raw's completeness mark when it is not the whole source ("preview", "summary", or an unknown value
    as written), else None. A folder, a PDF or a missing file has no mark."""
    path = Path(path)
    if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    fm, body = split_frontmatter(text)
    mark = str(fm.get("completeness") or "").strip().strip("\"'").lower()
    if mark and mark != "full":
        return mark
    if not mark and (fm.get("paywall") or any(ln.startswith(_LONG_POST_NOTE) for ln in body.splitlines())):
        return "preview"
    return None


# A forward pointer a retired or history page carries ("> **Current design:** [60 Members](../architecture/60-members.md)
# (2026-10-20). ..."): a bold label, then a link to a wiki page. Our own note, never source text (task #187).
_POINTER_RE = re.compile(r"\*\*[^*\n]+\*\*:?\s*\[[^\]\n]*\]\([^)\s]+\.md(?:#[^)]*)?\)")


def _blockquotes(body: str) -> list[str]:
    """Each run of consecutive `>` lines as one string, fenced code removed.
    Obsidian callouts (`> [!note]`) and forward pointers to a wiki page are our own notes, not source text."""
    body = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    blocks, cur = [], []
    for line in body.splitlines() + [""]:
        s = line.lstrip()
        if s.startswith(">"):
            cur.append(s.lstrip(">").strip())
            continue
        if cur and not re.match(r"\[!\w", cur[0]) and not _POINTER_RE.match(cur[0]):
            blocks.append(" ".join(cur))
        cur = []
    return blocks


# One heading line (its own name: reusing _HEADING_RE here replaced the multi-line one above, task #233).
_LINE_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_TRANSCRIBED_RE = re.compile(r"^Transcribed from .+ by .+", re.I)


def split_transcriptions(raw_text: str) -> tuple[str, str]:
    """(the source's own text, text a worker transcribed from its images). A transcription is a
    `## Transcribed from <image> by <worker>, <date>` section, ended by the next heading of the same
    or a higher level (task #81 P4: image-only raws made every slide quote "not found")."""
    own, transcribed, level = [], [], 0
    for line in raw_text.splitlines():
        m = _LINE_HEADING_RE.match(line.strip())
        if m and level and len(m.group(1)) <= level and not _TRANSCRIBED_RE.match(m.group(2)):
            level = 0
        if m and _TRANSCRIBED_RE.match(m.group(2)):
            level = len(m.group(1))
            continue
        (transcribed if level else own).append(line)
    return "\n".join(own), "\n".join(transcribed)


def raw_key(text: str) -> str:
    """The comparison form of a raw's text, as `check_quotes` searches it: entities decoded, curly quotes straight, then
    word tokens lower-cased and run together. A repo raw is trimmed by this key too (task #244), so the trim and the
    lint agree on where a quote sits."""
    return _squash(_norm_quotes(text))


def quote_pieces(body: str) -> list[list[tuple[str, str]]]:
    """Per quoted span of an entry's `>` lines, its pieces between ellipses as (piece text, key): the key is what
    `check_quotes` looks for in the raw, in the raw's order within one span. A `>` line with no quoted span is one span,
    minus a trailing ` — attribution`; a piece under QUOTE_MIN_TOKENS words is not a claim and is left out."""
    spans_out = []
    for block in _blockquotes(_strip_footer(body)):
        block = _norm_quotes(block)
        spans = _QUOTED_SPAN_RE.findall(block)
        if not spans:
            spans = [re.split(r"\s+[—–]\s+|\s+--\s+", block)[0]]
        for span in spans:
            pieces = []
            for piece in _ELLIPSIS_RE.split(_MD_LINK_TEXT_RE.sub(r"\1", span)):
                if len([w for w in _WORD_RE.findall(piece) if w.lower() not in _FILLERS]) < QUOTE_MIN_TOKENS:
                    continue
                pieces.append((piece, _squash(piece)))
            spans_out.append(pieces)
    return spans_out


_PAGE_HEADING_RE = re.compile(r"## Page [0-9]+ \((?:pdftotext|pypdf|ocr)\)")
_BARE_DIGITS_RE = re.compile(r"[0-9]+")


def _nearest_non_blank(lines: list[str], i: int, step: int) -> int | None:
    """Index of the first line from i + step, moving by step, that is not blank; None past either end."""
    j = i + step
    while 0 <= j < len(lines) and not lines[j].strip():
        j += step
    return j if 0 <= j < len(lines) else None


def drop_page_breaks(text: str) -> str:
    """The source's own text without the PDF fetcher's page breaks, so a quote across one is found (task #266). A line is
    a page heading when its stripped text is exactly `## Page <digits> (pdftotext|pypdf|ocr)`; it is dropped, and so is the
    nearest non-blank line above it and the nearest below it when that line is only ASCII digits (`12`, `  213`), whatever
    its value. Any other form (`## Page 3 (draft)`, `Page 3 of 40`, `iv`, `12a`, `- 12 -`) is kept, as is a number not
    beside a heading. Text with no heading is returned as given. Only the text compared is changed, never the raw file."""
    lines = text.splitlines()
    drop = set()
    for i, line in enumerate(lines):
        if not _PAGE_HEADING_RE.fullmatch(line.strip()):
            continue
        drop.add(i)
        for step in (-1, 1):
            j = _nearest_non_blank(lines, i, step)
            if j is not None and _BARE_DIGITS_RE.fullmatch(lines[j].strip()):
                drop.add(j)
    if not drop:
        return text
    return "\n".join(line for i, line in enumerate(lines) if i not in drop)


def check_quotes(body: str, raw_text: str | None) -> list[str]:
    """Every double-quoted span on a `>` line must be in the raw: each piece
    between ellipses a substring of it, the pieces in the raw's order. A `>`
    line with no quoted span is checked whole, minus a trailing ` — attribution`.
    A piece found only in a worker's transcription of an image is reported on its
    own line: the worker checked it against its own reading, not the source.
    Returns warnings (none when there is no raw text)."""
    if not raw_text:
        return []
    own_text, transcribed_text = split_transcriptions(raw_text)
    own_text = drop_page_breaks(own_text)
    raw = raw_key(own_text)
    raw_rev = raw[::-1]
    transcribed = raw_key(transcribed_text)
    missing, reworded, reordered, from_image = [], [], [], []
    for span_pieces in quote_pieces(body):
        pos = 0
        for piece, key in span_pieces:
            at = raw.find(key, pos)
            if at >= 0:
                pos = at + len(key)
            elif transcribed and key in transcribed:
                from_image.append(piece.strip())
            elif key in raw:
                reordered.append(piece.strip())
            elif max(_longest_prefix_in(key, raw), _longest_prefix_in(key[::-1], raw_rev)) * 10 >= len(key) * 3:
                reworded.append(piece.strip())  # a third of it matches at one end: the wording drifted
            else:
                missing.append(piece.strip())
    warnings = []
    for label, found in (("worded differently from the raw source", reworded),
                         ("not found in the raw source (a wrong quote, or a raw that lacks the passage)", missing),
                         ("in the raw source but out of order across the `...`", reordered)):
        if found:
            sample = "; ".join(f'"{p[:80]}{"…" if len(p) > 80 else ""}"' for p in found[:3])
            warnings.append(
                f"{len(found)} quoted fragment(s) on `>` lines {label} (e.g. {sample}) — quote the "
                "source word for word, or take the line out of `>` and write it as paraphrase "
                "(rubric: extraction fidelity)")
    if from_image:
        sample = "; ".join(f'"{p[:80]}{"…" if len(p) > 80 else ""}"' for p in from_image[:3])
        warnings.append(
            f"{len(from_image)} quoted fragment(s) on `>` lines checked only against a transcription of an "
            f"image in the raw (e.g. {sample}): the worker's own reading, not the source's text; a "
            "reviewer may compare them with the image")
    return warnings


# ── The checks ───────────────────────────────────────────────────────────────


def check_entry_body(body: str, *, tags=None, tier=None, raw_text=None, kind=None) -> dict:
    """Run the mechanical rubric checks on an entry BODY (frontmatter already split off).

    Returns {"errors": [...], "warnings": [...], "stats": {...}}.
    `tags` may be a list or None (None = unknown → tag checks skipped).
    `tier` is the frontmatter tier as a string ("1".."4", "self") or None.
    `raw_text` is the raw source's text (read_raw_text); None skips the quote check.
    `kind` is the frontmatter kind; a `living` page skips the numbers-in-prose rule (its figures describe our own
    system, not an outside source's claims; task #187).
    """
    errors: list[str] = []
    warnings: list[str] = []
    # structure → layout (checked before the footer and backlinks are stripped)
    errors.extend(layout_errors(body or ""))
    body = _strip_footer(body or "")
    tags = [str(t).strip().lower() for t in (tags or [])] if tags is not None else None
    is_self = str(tier).strip().lower() == "self"

    # structure → TL;DR
    has_tldr = bool(_TLDR_RE.search(body))
    if not has_tldr:
        errors.append("missing `## TL;DR` section (rubric: structural completeness)")

    # cross-link → Related section with >= 2 .md links
    related = _related_section(body)
    related_links = len(_MD_LINK_RE.findall(related)) if related is not None else 0
    if related is None:
        msg = "no `## Related` section (rubric: cross-link quality — orphan trap)"
        (warnings if is_self else errors).append(msg)
    elif related_links < MIN_RELATED_LINKS:
        msg = (f"`## Related` section has {related_links} wiki link(s); need >= {MIN_RELATED_LINKS} "
               "(rubric: cross-link quality)")
        (warnings if is_self else errors).append(msg)

    # metadata → tags
    if tags is not None and len(tags) < MIN_TAGS:
        warnings.append(f"{len(tags)} tag(s); spec wants >= {MIN_TAGS}")

    # structure → stub marking. Both thresholds must trip: a dense entry with
    # long paragraphs has few lines but plenty of words and is not a stub.
    nonblank = [ln for ln in body.splitlines() if ln.strip()]
    word_count = len(body.split())
    if (len(nonblank) < STUB_LINE_THRESHOLD and word_count < STUB_WORD_THRESHOLD
            and tags is not None and "stub" not in tags):
        warnings.append(f"only {len(nonblank)} non-blank lines / {word_count} words but not tagged `stub`")

    # fidelity → numbers outside blockquotes
    prose = _prose_only(body)
    is_living = str(kind or "").strip().lower() == "living"
    number_hits = [] if is_living else [m.group(0) for m in _NUMBER_CLAIM_RE.finditer(prose)]
    if number_hits:
        sample = ", ".join(dict.fromkeys(number_hits[:3]))
        warnings.append(
            f"{len(number_hits)} numeric claim(s) in prose outside a `>` blockquote "
            f"(e.g. {sample}) — put the figure on a `>` line with attribution, or drop it; "
            f"inline quotation marks do not count (rubric: extraction fidelity)"
        )

    # fidelity → quotes against the raw
    warnings.extend(check_quotes(body, raw_text))

    return {
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "has_tldr": has_tldr,
            "has_related": related is not None,
            "related_links": related_links,
            "tags": None if tags is None else len(tags),
            "nonblank_lines": len(nonblank),
            "number_claims": len(number_hits),
        },
    }


def check_entry_text(text: str) -> dict:
    """Convenience: full file text (frontmatter + body) → same result dict,
    with `fm` added. Exempt pages return an empty result with `exempt: True`."""
    fm, body = split_frontmatter(text)
    tags = fm.get("tags")
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.strip("[]").split(",") if t.strip()]
    result = check_entry_body(body, tags=tags if tags is not None else None, tier=fm.get("tier"), kind=fm.get("kind"))
    result["fm"] = fm
    return result


def check_entry_file(path) -> dict:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    fm, _ = split_frontmatter(text)
    if is_exempt(path, fm):
        return {"errors": [], "warnings": [], "stats": {}, "fm": fm, "exempt": True}
    result = check_entry_text(text)
    result["exempt"] = False
    return result


def format_result(result: dict, label: str = "") -> str:
    lines = []
    head = f"Entry checks{': ' + label if label else ''}"
    lines.append(head)
    for e in result.get("errors", []):
        lines.append(f"  ERROR    {e}")
    for w in result.get("warnings", []):
        lines.append(f"  warning  {w}")
    if not result.get("errors") and not result.get("warnings"):
        lines.append("  clean")
    return "\n".join(lines)


if __name__ == "__main__":  # tiny CLI for ad-hoc use: python _entry_checks.py <file.md> [...]
    import sys
    rc = 0
    for arg in sys.argv[1:]:
        r = check_entry_file(arg)
        if r.get("exempt"):
            print(f"{arg}: exempt")
            continue
        print(format_result(r, arg))
        if r["errors"]:
            rc = 1
    sys.exit(rc)
