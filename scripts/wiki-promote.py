#!/usr/bin/env python3
"""
wiki-promote.py — promote entries from _inbox/proposed/ to wiki/<folder>/.

Reads each *.md in <vault>/_inbox/proposed/, loads its
.proposed_metadata.json sidecar (written by `wiki-update.py --staged`),
optionally asks the user, then moves the entry to its target folder,
strips status: proposed from the frontmatter, applies the suggested
backlinks (Edit-ing each listed file to add a See-also line), normalizes
the promoted entries' links (wiki-fix-links.py), rebuilds the BACKLINKS-AUTO
blocks (wiki-reciprocate-backlinks.py) and regenerates _INDEX.md + _MAP.md.

Modes:
  --review      Interactive: print each entry's summary, prompt
                accept/reject/skip. (Default if no mode flag.)
  --auto / --auto-promote / --all
                Promote everything without prompting.
  --reject-all  Move everything to _inbox/rejected/.
  --check       Validate the staging area without moving anything: every entry
                needs a sidecar that parses and names a target_folder, and
                frontmatter that parses.

Optional filters:
  --slug <slug>      Only consider this entry; repeat it for several, promoted in one
                     run with one rebuild of links, indexes, MAP and search (task #112;
                     a 32-entry cycle promoted one slug per run rebuilt 32 times).
  --max <n>          Stop after N promotions.

An entry whose sidecar is missing, is not valid JSON, or names no
target_folder is never promoted: it stays in _inbox/proposed/ with the reason
printed, because promoting it would drop it at the wiki root with no backlinks.
An entry whose own frontmatter does not parse (an ERROR of the lint's check; a
warning holds nothing) stays there too: correct the entry and re-run.

Exit codes:
  0  success
  1  unrecoverable error; with --check, at least one entry would be held back
  3  user cancelled
  4  some entries held back (the HELD lines say why and what to correct), re-run

Usage:
  python wiki-promote.py --vault llm-wiki/wiki --review
  python wiki-promote.py --vault llm-wiki/wiki --auto
  python wiki-promote.py --vault llm-wiki/wiki --slug foo-bar --auto
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# Atomic-write helper (icarus §8).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _atomic_io import atomic_write_text  # noqa: E402
from _entry_checks import add_related_link, check_frontmatter_loadable, split_frontmatter  # noqa: E402
from _repo_raw import is_github_repo_raw, trim_repo_raw  # noqa: E402
from _source_identity import github_repo_link  # noqa: E402


# Path-resolution helpers live in the shared _wiki_config module (single
# source of truth for the multi-wiki config schema). Re-exported under the
# historical private names so the rest of this script is unchanged.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _wiki_config import (  # noqa: E402
    resolve_vault_topic as _resolve_vault_topic,
    default_vault as _default_vault,
    default_topic as _default_topic,
    MERGED_TAXONOMY,
)


# --- Defensive sidecar normalization (A2) -------------------------------------
# wiki-update.py writes conforming sidecars, but agents that hand-author them in
# batch ingests have produced three recurring deviations that used to break or
# mis-file promotion. We normalize rather than trust. See the staged-ingest
# sidecar contract in skills/wiki-update/SKILL.md.

_SIDECAR_SUFFIXES = (".proposed_metadata.json", "_proposed_metadata.json")


def _find_sidecar(md: Path) -> Path | None:
    """Return the entry's sidecar, accepting BOTH the canonical dot form
    (<slug>.proposed_metadata.json) and the legacy underscore form."""
    dot = md.with_suffix(".proposed_metadata.json")
    if dot.exists():
        return dot
    under = md.with_name(md.stem + "_proposed_metadata.json")
    if under.exists():
        return under
    return None


def _normalize_target_folder(folder: str, wiki_root: Path | None = None) -> tuple[str, str | None]:
    """Validate target_folder against the taxonomy. Returns (folder, warning).
    A bare leaf like 'long-term' is auto-prefixed to its 'research/<leaf>' (or
    'project/<leaf>') home if exactly one match exists; otherwise left as-is
    with a warning so it never silently dumps to the wiki root.
    A notebook's own folder (research/agents, research/vendors) is known when it
    carries a README.md saying what it is for (#44, the user's rule 2026-09-24):
    a typo'd folder the script creates never gets one, so it keeps warning."""
    if not folder:
        return "", None
    folder = folder.strip("/").replace("\\", "/")
    if folder in MERGED_TAXONOMY or folder == "sessions":
        return folder, None
    if wiki_root is not None and (Path(wiki_root) / folder / "README.md").is_file():
        return folder, None
    if "/" not in folder:
        matches = [t for t in MERGED_TAXONOMY if t.rsplit("/", 1)[-1] == folder]
        if len(matches) == 1:
            return matches[0], f"target_folder '{folder}' auto-prefixed to '{matches[0]}'"
    # Singular category names (defect 6, 2026-09-12 batch): /wrap-up's category
    # vocabulary is singular (component, decision, pattern) while the folders are
    # plural (components/, decisions/, patterns/). Three entries once landed in
    # phantom project/component/ and project/decision/ folders. Map leaf -> leaf+s
    # (and leaf+ies for a trailing y), within the given prefix when there is one.
    prefix, _, leaf = folder.rpartition("/")
    plurals = [leaf + "s"] + ([leaf[:-1] + "ies"] if leaf.endswith("y") else [])
    for pl in plurals:
        cands = [t for t in MERGED_TAXONOMY
                 if t.rsplit("/", 1)[-1] == pl and (not prefix or t.startswith(prefix + "/"))]
        if len(cands) == 1:
            return cands[0], f"target_folder '{folder}' is the singular of '{cands[0]}' — mapped"
    return folder, (f"target_folder '{folder}' is not a known taxonomy path and has no README.md — promoting "
                    f"as-is. Check the spelling; a folder meant to exist gets a README.md saying what it is for")


def _normalize_backlinks(meta: dict, entry_title: str, slug: str) -> list[dict]:
    """Coerce suggested_backlinks into a list of {file, link_text, link_target}
    dicts. Tolerates bare-string items (file path only) and dicts missing keys;
    drops items with no resolvable 'file'."""
    out = []
    for bl in meta.get("suggested_backlinks", []) or []:
        if isinstance(bl, str):
            file, link_text, link_target = bl, entry_title, slug + ".md"
        elif isinstance(bl, dict):
            file = bl.get("file") or bl.get("target") or bl.get("path")
            link_text = bl.get("link_text") or entry_title
            link_target = bl.get("link_target") or (slug + ".md")
        else:
            continue
        if not file:
            continue
        out.append({"file": str(file).replace("\\", "/").lstrip("/"),
                    "link_text": link_text, "link_target": link_target})
    return out


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# ---------- Helpers ----------


def _info(msg):
    print(f"[wiki-promote] {msg}")


def _ok(msg):
    print(f"[wiki-promote] OK {msg}")


def _warn(msg):
    print(f"[wiki-promote] ! {msg}", file=sys.stderr)


def _err(msg):
    print(f"[wiki-promote] ERR {msg}", file=sys.stderr)


def _strip_status_proposed(text: str) -> str:
    """Remove the `status: proposed` line from frontmatter, leaving the rest
    of the frontmatter intact. Safe to run on entries that don't have the
    line — they're returned unchanged."""
    if not text.startswith("---"):
        return text
    end = text.find("---", 3)
    if end < 0:
        return text
    header = text[3:end]
    new_header_lines = [
        ln for ln in header.split("\n")
        if not re.match(r"^\s*status\s*:\s*proposed\s*$", ln)
    ]
    new_header = "\n".join(new_header_lines)
    return f"---{new_header}---{text[end + 3:]}"


_REL_LINK_RE = re.compile(r'(\]\()(\.{1,2}/[^)\s]+)(\))')


def _build_basename_index(vault: Path):
    """basename -> list[abs Path] across the wiki (minus _inbox) + sibling raw/.
    Used as a fallback when naive relative-path recomputation would produce a
    path that doesn't actually resolve (see _recompute_relative_links)."""
    idx = {}
    raw_dir = vault.parent / "raw"
    for base in (vault, raw_dir):
        if not base.exists():
            continue
        for f in base.rglob("*.md"):
            if "_inbox" in f.parts:
                continue
            idx.setdefault(f.name, []).append(f)
    return idx


def _recompute_relative_links(text: str, from_dir: Path, to_dir: Path,
                              basename_index: dict | None = None) -> str:
    """Rewrite relative markdown-link targets so they resolve to the SAME file
    after the entry moves from ``from_dir`` to ``to_dir``.

    Staged entries are written with paths relative to ``_inbox/proposed/``; on
    promote to ``wiki/<folder>/`` the depth changes, so e.g. the raw footer
    ``[..](../../raw/x.md)`` must become ``../../../raw/x.md``.

    ROBUSTNESS (fixes A3 double-shift): a naive depth shift assumes the staged
    link was written relative to ``from_dir``. But ``wiki-update.py`` sometimes
    writes footers at the FINAL folder depth (it varies with the cwd the ingest
    ran from), so a blind ``os.path.relpath((from_dir/target), to_dir)`` can emit
    a path that resolves nowhere (the ``../../../../raw`` over-shoot seen in cycle
    2026-07-02). So we VERIFY: if the recomputed target exists, use it; if not,
    fall back to resolving the link's basename against the real corpus
    (``basename_index``); if that's unique, emit its correct relpath; otherwise
    leave the original untouched (never emit a known-broken path). This mirrors
    ``wiki-fix-links.py`` — which is also run as a cycle step and is the canonical
    comprehensive normalizer (it additionally handles BARE-slug links)."""
    if from_dir == to_dir:
        return text

    def _fix(m):
        target = m.group(2)
        abs_target = (from_dir / target).resolve()
        new_rel = os.path.relpath(abs_target, to_dir).replace(os.sep, "/")
        # Verify the recomputed target actually exists; if so, trust it.
        if (to_dir / new_rel).resolve().exists():
            return m.group(1) + new_rel + m.group(3)
        # Fall back to basename resolution against the real corpus.
        if basename_index is not None:
            matches = basename_index.get(target.rsplit("/", 1)[-1], [])
            if len(matches) == 1:
                fixed = os.path.relpath(matches[0], to_dir).replace(os.sep, "/")
                return m.group(1) + fixed + m.group(3)
        # Unknown / ambiguous — leave the original as-is rather than break it.
        return m.group(0)

    return _REL_LINK_RE.sub(_fix, text)


def _is_framework_contract(path: Path) -> bool:
    """A framework-contract doc (`framework-contract: true`) is managed by the
    framework: the docs refresh replaces any project copy that differs, so a
    backlink added here would be flagged as a local edit and then overwritten
    (agent-builder's 2026-09-14 promotion added one to the authoring doc)."""
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return False
    return bool(re.search(r"^framework-contract:\s*true\s*$", head, re.M))


def _add_backlink(target_file: Path, link_text: str, link_target: str) -> bool:
    """Add a one-line link to the target file's `## Related` section, above the
    Source/Raw footer (`add_related_link`, the entry layout in _entry_checks.py;
    step 4 of the skill). Until 2026-09-14 this appended a `## See also`
    section at the very end, after the auto backlinks block — 464
    agentic-design entries carried one. Idempotent — skips if the link target
    already appears anywhere in the file. Returns True if a backlink was
    added, False if skipped."""
    if not target_file.exists():
        return False
    text = target_file.read_text(encoding="utf-8")
    # Skip if link target already mentioned
    if link_target in text:
        return False
    target_file.write_text(add_related_link(text, f"- [{link_text}](./{link_target})"), encoding="utf-8")
    return True


def _regenerate_indexes(scripts_dir: Path, topic: str, vault: Path, dry_run: bool,
                        promoted_paths: list[str] | None = None):
    """Run wiki-fix-links.py (scoped to the promoted entries), then
    wiki-reciprocate-backlinks.py, wiki-index-per-folder.py and wiki-map-compile.py
    to wire and refresh the wiki after a promotion. Best-effort — warns on failure.

    `vault` here is the topic's wiki dir (<topic_root>/wiki). The index/map
    scripts resolve their wiki root as <vault>/<topic>, so they need the
    VAULT-OF-TOPIC-ROOTS (the notebooks/ dir that CONTAINS the topic folder),
    not the wiki dir itself. Passing the wiki dir double-nests it to
    <topic>/wiki/<topic>/wiki and fails ('wiki root not found')."""
    topic_root = vault.parent if vault.name == "wiki" else vault
    roots_vault = topic_root.parent
    # wiki-fix-links.py FIRST: it resolves the bare-slug and same-batch links this
    # script deliberately leaves alone (_recompute_relative_links only re-depths a
    # link that already carries ./ or ../, and the basename index skips _inbox), so
    # the index and map are compiled from entries whose links already resolve.
    # Before 2026-09-17 every caller had to remember this step and /wrap-up's Step 6
    # did not, which is where the recurring broken-links-after-promote bug came from.
    # wiki-reciprocate-backlinks.py SECOND, once the links resolve: a promoted entry links
    # out to older ones, and until their BACKLINKS-AUTO blocks name it, nothing links to
    # it and the lint counts it an orphan. Outside a promotion it runs in /wiki-cycle (before
    # its lint), /wiki-verify and /wiki-rollback, so without it here every /wrap-up would leave its new entries orphaned. It rebuilds every block in
    # the notebook (idempotent), so a notebook whose blocks were behind catches up here.
    for script_name in ("wiki-fix-links.py", "wiki-reciprocate-backlinks.py",
                        "wiki-index-per-folder.py", "wiki-map-compile.py"):
        script = scripts_dir / script_name
        if not script.exists():
            _warn(f"{script_name} not found at {script}; skipping regen")
            continue
        cmd = [sys.executable, str(script), "--topic", topic, "--vault", str(roots_vault)]
        if script_name == "wiki-fix-links.py":
            # Scope it to the entries THIS run moved. Left to its default the
            # normalizer walks the whole wiki, so an unrelated pre-existing broken
            # link would be rewritten by a promote that had nothing to do with it.
            if not promoted_paths:
                continue
            cmd += ["--files", *promoted_paths]
        if dry_run:
            print(f"  WOULD run: {' '.join(cmd)}")
            continue
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            _warn(f"{script_name} exited {result.returncode}: {result.stderr.strip()[:200]}")

    # The search index LAST, once the entries sit in wiki/ with their links and backlinks
    # written: until it runs, a search cannot find what was just promoted (task #81 P1;
    # cycle 2026-10-05-02's workers searched an index 12 days stale). Update, then embed on
    # a full machine; a few seconds for a handful of entries. Best-effort: a failure warns
    # and the promotion stands; the lint's index check names the command to run by hand.
    reindex_cmd = [sys.executable, str(scripts_dir / "wiki-qmd-query.py"), "--reindex"]
    if dry_run:
        print(f"  WOULD run: {' '.join(reindex_cmd)}")
        return
    result = subprocess.run(reindex_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    note = (result.stderr.strip().splitlines() or [""])[-1]
    if result.returncode != 0:
        _warn(f"search re-index exited {result.returncode}: {note[:300]}")
    else:
        _info(note or "search re-indexed")


# ---------- Promote ----------


def list_proposed(vault: Path):
    """Return all proposed entries as (md_path, sidecar_path_or_None) tuples.
    Staging lives at the TOPIC ROOT (<topic_root>/_inbox/proposed), a sibling of
    the wiki dir. `vault` is the wiki dir (<topic_root>/wiki)."""
    topic_root = vault.parent if vault.name == "wiki" else vault
    proposed_dir = topic_root / "_inbox" / "proposed"
    if not proposed_dir.exists():
        return []
    items = []
    for md in sorted(proposed_dir.glob("*.md")):
        items.append((md, _find_sidecar(md)))
    return items


def _load_sidecar(sidecar: Path | None) -> tuple[dict, str | None, str | None]:
    """Return (metadata, problem, unsure). A problem means the entry must not be promoted:
    without a readable sidecar naming a target_folder, promote_entry writes the
    entry to the wiki root with no backlinks. Until 2026-09-14 an unreadable
    sidecar only warned and promoted anyway; a hand-edited sidecar with a trailing
    comma once would have gone to the root that way.

    `unsure` is apart from the problem (task #244): the writer's reason while an entry the writer could not vouch for
    still waits for the user's yes (`yes_at` null), else None. It is not a problem: `main()` holds it in --auto, asks
    in --review and notes it in --check, and a real problem still wins over it."""
    if not sidecar or not sidecar.exists():
        return {}, "no sidecar (<slug>.proposed_metadata.json)", None
    try:
        meta = json.loads(sidecar.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return {}, f"sidecar is not valid JSON ({e})", None
    if not isinstance(meta, dict):
        return {}, "sidecar is not a JSON object", None
    state = meta.get("unsure")
    if "unsure" in meta and not isinstance(state, dict):
        return meta, "malformed unsure in sidecar", None  # fail closed: the hint adds "fix the sidecar and re-run"
    # only a non-blank string is a recorded yes; anything else (true, 1, " ") keeps the hold
    yes = state.get("yes_at") if isinstance(state, dict) else None
    unsure = (str(state.get("reason") or "no reason given") if isinstance(state, dict)
              and not (isinstance(yes, str) and yes.strip()) else None)
    if not str(meta.get("target_folder") or "").strip():
        return meta, "sidecar names no target_folder", unsure
    # An entry the wiki-checker flagged is never promoted as flagged (checker decision, 2026-09-24). Until
    # 2026-10-22 only the orchestrator's choice of slugs held it (task #178 row 8); wiki-cycle-scope.py
    # checker-log writes the verdict here and checker-corrected records the fix.
    chk = meta.get("checker")
    if isinstance(chk, dict) and chk.get("verdict") == "fix" and not chk.get("corrected"):
        return meta, (f"the checker found problems not yet corrected (report: {chk.get('report') or 'not named'}); "
                      f"correct the entry from it, then run `wiki-cycle-scope.py checker-corrected --entry "
                      f"{sidecar.name.split('.')[0].removesuffix('_proposed_metadata')}`"), unsure
    return meta, None, unsure


def _frontmatter_problem(md_path: Path) -> str | None:
    """The reason to hold an entry whose own frontmatter the lint's loadability check gives an ERROR (task #312), else
    None; a WARNING holds nothing. A file that cannot be read raises."""
    errors = [f"{code}: {detail}"
              for sev, code, detail in check_frontmatter_loadable(md_path.read_text(encoding="utf-8")) if sev == "ERROR"]
    return f"the entry's frontmatter does not parse ({'; '.join(errors)})" if errors else None


def _write_unsure_yes(sidecar: Path | None, meta: dict) -> None:
    """Record the user's yes: `unsure.yes_at` in the sidecar."""
    from _wiki_config import now_stamp
    if sidecar and isinstance(meta.get("unsure"), dict):
        meta["unsure"]["yes_at"] = now_stamp()
        atomic_write_text(sidecar, json.dumps(meta, indent=2, ensure_ascii=False))


def _record_unsure_yes(vault: Path, slug: str) -> int:
    """--unsure-yes <slug>: write the yes for a staged entry that carries an `unsure` state; promote nothing. Like
    `checker-corrected`, any session can run it: only the instruction text ties it to the user's yes."""
    for md_path, sidecar in list_proposed(vault):
        if md_path.stem != slug:
            continue
        meta, _problem, _unsure = _load_sidecar(sidecar)
        if not isinstance(meta.get("unsure"), dict):
            break
        _write_unsure_yes(sidecar, meta)
        _ok(f"{slug}: the yes is recorded; promote it with --slug {slug}")
        return 0
    _err(f"--unsure-yes {slug}: no staged entry of that name carries an unsure state")
    return 2


def _summarize_entry(md_path: Path, meta: dict) -> str:
    """One-line summary for the --review prompt."""
    title = meta.get("title") or md_path.stem
    tier = meta.get("tier") or "?"
    folder = meta.get("target_folder") or "<root>"
    n_backlinks = len(meta.get("suggested_backlinks", []))
    return f"{md_path.name}  →  {folder}/  [T{tier}]  ({n_backlinks} backlinks)  {title}"


def _init_truth_status_sidecar(vault: Path, slug: str, dry_run: bool) -> Path | None:
    """Mirror-on-create initialization for the icarus truth-status block (icarus §2).

    Per the memory-signals-sidecar spec, the truth-status block is created EAGERLY
    at promote time so the schema is uniform and lint can detect missing blocks
    reliably. Initial values:
      verified: "unverified"
      verified_at: null
      verified_by: (omitted)
      contradicted_by: []
      rolled_back_at: null

    If a sidecar already exists (e.g., from a previous /wiki-update --staged flow
    that pre-initialized it, or a carry-over from an earlier cycle), this function
    is a no-op on the truth-status fields — recency-class fields are untouched
    regardless, and any pre-existing truth-status fields are preserved.

    Returns the sidecar path if created/updated, None on dry-run-no-action.
    """
    # Topic root = vault.parent if vault ends in /wiki; else vault itself.
    # Sidecars live at <topic-root>/_signals/<slug>.json per the spec.
    if vault.name == "wiki":
        topic_root = vault.parent
    else:
        topic_root = vault
    sc_path = topic_root / "_signals" / f"{slug}.json"

    existing: dict = {}
    if sc_path.exists():
        try:
            existing = json.loads(sc_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            existing = {}

    # Don't clobber pre-existing truth-status fields if a verify/rollback already ran.
    if "verified" not in existing:
        existing.setdefault("slug", slug)
        existing["verified"] = "unverified"
        existing["verified_at"] = None
        existing["contradicted_by"] = []
        existing["rolled_back_at"] = None
    else:
        # Block exists; ensure structural fields are present without overwriting.
        existing.setdefault("slug", slug)
        existing.setdefault("contradicted_by", [])
        existing.setdefault("rolled_back_at", None)

    if dry_run:
        return None
    sc_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(sc_path, json.dumps(existing, indent=2))
    return sc_path


def _trim_promoted_raw(entry: Path, meta: dict, vault: Path) -> None:
    """After a promotion: trim the GitHub repo raw the entry was staged from (task #244), keeping the files its text names
    or quotes and the sidecar's `keep_raw_files`. The wiki-checker has read the raw by now. A raw that is no repo raw is
    left alone; a raw that is gone is a warning when the entry is about a repo link (its type cannot be read, so the
    entry's `source_url` says); a failure is a warning and never undoes the promotion."""
    topic_root = vault.parent if vault.name == "wiki" else vault
    try:
        text = entry.read_text(encoding="utf-8")
        m = re.search(r"^raw_path:\s*['\"]?(.+?)['\"]?\s*$", text, re.M)
        if not m:
            return
        raw = Path(m.group(1))
        raw = raw if raw.is_absolute() else topic_root / raw
        if not raw.is_file():
            if github_repo_link(split_frontmatter(text)[0].get("source_url")):
                _warn(f"{entry.name}: the raw was not trimmed ({raw} not found)")
            return
        if not is_github_repo_raw(raw):
            return
        got = trim_repo_raw(raw, text, list(meta.get("keep_raw_files") or []), entry)
        if got:
            _info(f"raw trimmed: kept {got[0]} files, {got[1]} linked ({raw.name})")
    except (OSError, ValueError) as e:
        _warn(f"{entry.name}: the raw was not trimmed ({e})")


def promote_entry(md_path: Path, meta: dict, vault: Path, dry_run: bool = False) -> dict:
    """Promote one entry. Returns a result dict with counts."""
    folder, folder_warning = _normalize_target_folder(meta.get("target_folder") or "", vault)
    if folder_warning:
        _warn(f"{md_path.name}: {folder_warning}")
    target_dir = vault / folder if folder else vault
    target_path = target_dir / md_path.name

    result = {
        "slug": md_path.stem,
        "from": str(md_path),
        "to": str(target_path),
        "moved": False,
        "backlinks_added": 0,
        "backlinks_skipped": 0,
        "sidecar_initialized": False,
    }

    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=True)
        # Strip status: proposed from frontmatter
        text = md_path.read_text(encoding="utf-8")
        text = _strip_status_proposed(text)
        # A3: recompute the entry's own relative links for the new (deeper) folder
        # depth so the raw_path footer + relative cross-links don't break on move.
        # Pass a corpus basename index so a wrong-depth staged link resolves to the
        # REAL file instead of being blindly depth-shifted into a broken path.
        text = _recompute_relative_links(text, md_path.parent, target_path.parent,
                                         _build_basename_index(vault))
        atomic_write_text(target_path, text)
        md_path.unlink()
        # Clean up sidecar (either canonical dot form or legacy underscore form)
        sidecar = _find_sidecar(md_path)
        if sidecar and sidecar.exists():
            sidecar.unlink()
        result["moved"] = True

        # Apply backlinks. The sidecar's link_target is the entry's BARE filename
        # (its final folder isn't known at --staged time), so we must compute the
        # link path RELATIVE TO each backlink source file's directory now that the
        # entry's promoted location (target_path) is known. Using the bare filename
        # would point every cross-folder backlink at the source's own folder = broken.
        entry_title = meta.get("title") or md_path.stem
        for bl in _normalize_backlinks(meta, entry_title, md_path.stem):
            target_file = vault / bl["file"]
            if not target_file.exists():
                result["backlinks_skipped"] += 1
                continue
            if _is_framework_contract(target_file):
                result["backlinks_skipped"] += 1
                _warn(f"{md_path.name}: no backlink added to {bl['file']}: it is a framework-contract doc, "
                      "which the docs refresh would overwrite")
                continue
            rel_target = os.path.relpath(target_path, target_file.parent).replace(os.sep, "/")
            if _add_backlink(target_file, bl["link_text"], rel_target):
                result["backlinks_added"] += 1
            else:
                result["backlinks_skipped"] += 1

        # icarus §2 mirror-on-create: initialize truth-status sidecar block.
        sc = _init_truth_status_sidecar(vault, md_path.stem, dry_run=False)
        if sc is not None:
            result["sidecar_initialized"] = True
            result["sidecar_path"] = str(sc)

        _trim_promoted_raw(target_path, meta, vault)
    else:
        result["moved"] = True  # would have moved
        result["backlinks_added"] = len(meta.get("suggested_backlinks", []))
    return result


def reject_entry(md_path: Path, vault: Path, dry_run: bool = False) -> dict:
    """Move an entry to _inbox/rejected/. Sidecar moves with it."""
    topic_root = vault.parent if vault.name == "wiki" else vault
    rejected_dir = topic_root / "_inbox" / "rejected"
    target_path = rejected_dir / md_path.name
    sidecar = md_path.with_suffix(".proposed_metadata.json")

    if not dry_run:
        rejected_dir.mkdir(parents=True, exist_ok=True)
        md_path.rename(target_path)
        if sidecar.exists():
            sidecar.rename(rejected_dir / sidecar.name)

    return {"slug": md_path.stem, "moved_to": str(target_path)}


def cleanup_empty_inbox_dirs(vault: Path, dry_run: bool = False) -> None:
    """Create-on-demand convention (2026-09-01): proposed/ and rejected/ exist
    only while they hold items — the folder's presence IS the signal. Writers
    mkdir -p before writing; this removes each dir once empty. A lone
    `.gitkeep` counts as empty (it is removed along with the dir)."""
    if dry_run:
        return
    topic_root = vault.parent if vault.name == "wiki" else vault
    for name in ("proposed", "rejected"):
        d = topic_root / "_inbox" / name
        try:
            if not d.exists():
                continue
            leftovers = list(d.iterdir())
            if any(p.name != ".gitkeep" for p in leftovers):
                continue
            for p in leftovers:
                p.unlink()
            d.rmdir()
            _info(f"{name}/ empty — removed (create-on-demand)")
        except OSError:
            pass


def write_step_files(run_folder: Path, cycle_id: str, vault: Path, staged_total: int, promoted: list, held: list,
                     skipped: list) -> None:
    """The cycle contract's promote.json + promote.md (Step 5.5; task #177 row 6, 2026-10-22: until then no script
    wrote them, so a session wrote them by hand or not at all)."""
    from _wiki_config import now_stamp
    run_folder = Path(run_folder)
    run_folder.mkdir(parents=True, exist_ok=True)
    stamp = now_stamp()
    queued = [{"priority": None, "slug": r["slug"],
               "folder": Path(r["to"]).parent.resolve().relative_to(vault.resolve()).as_posix(),
               "reason": f"promoted (+{r['backlinks_added']} backlinks)", "timestamp": stamp} for r in promoted]
    held_rows = [{"priority": None, "slug": h["slug"], "reason": h["problem"], "timestamp": stamp} for h in held]
    held_rows += [{"priority": None, "slug": s, "reason": "skipped at review", "timestamp": stamp} for s in skipped]
    summary = {"staged_total": staged_total, "promoted": len(promoted), "held": len(held) + len(skipped),
               "backlinks_added": sum(r.get("backlinks_added", 0) for r in promoted)}
    step = {"skill": "wiki-promote", "cycle_id": cycle_id, "step": "promote", "timestamp": stamp,
            "status": "completed", "summary": summary, "queued": queued, "skipped": held_rows, "deferred": [],
            "notes": "", "errors": []}
    atomic_write_text(run_folder / "promote.json", json.dumps(step, indent=2, ensure_ascii=False) + "\n")

    def table(rows, key):
        if not rows:
            return ["_(none)_"]
        return ["| Priority | Slug | Reason | Timestamp |", "|---|---|---|---|"] + [
            f"| — | {r['slug']}{' → ' + r['folder'] if key == 'queued' else ''} | {r['reason']} | {r['timestamp']} |"
            for r in rows]
    md = [f"# promote — {cycle_id}", "", "**Status**: completed", f"**Timestamp**: {stamp}",
          "**Summary**: " + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in summary.items()), "",
          "## Queued", "", *table(queued, "queued"), "", "## Skipped", "", *table(held_rows, "skipped"), "",
          "## Deferred", "", "_(none)_", "", "## Notes", "", "", "## Errors", "", "_(none)_", ""]
    atomic_write_text(run_folder / "promote.md", "\n".join(md))


# ---------- Main ----------


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--topic", default=None,
                        help="Topic name (only needed if vault default doesn't resolve correctly)")
    parser.add_argument("--vault", default=None,
                        help="Wiki vault root (default: resolved from .claude/wiki-config.json or llm-wiki/wiki)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--review", action="store_true",
                      help="Interactive: prompt accept/reject/skip per entry (default)")
    mode.add_argument("--auto", "--auto-promote", "--all", dest="auto", action="store_true",
                      help="Promote everything without prompting")
    mode.add_argument("--reject-all", action="store_true",
                      help="Move everything in _inbox/proposed/ to _inbox/rejected/")
    mode.add_argument("--check", action="store_true",
                      help="Validate staged entries (sidecar present, valid JSON, target_folder; the entry's "
                           "frontmatter parses) without moving anything; exit 1 if any would be held back")
    parser.add_argument("--slug", action="append", default=None,
                        help="Only operate on this slug; repeat for several (one rebuild for all)")
    parser.add_argument("--max", type=int, default=None, help="Stop after N promotions")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without writing")
    parser.add_argument(
        "--verify", action="store_true",
        help="Also run /wiki-verify on each successfully promoted entry. "
             "Use for tier-1 entries with strong empirical backing where you're "
             "willing to certify in the same human-review pass. Most entries "
             "should NOT be auto-verified at promote time — verification is a "
             "deliberate later step. icarus integration plan §9.",
    )
    parser.add_argument(
        "--verify-by", default="human", choices=["human", "agent", "tool"],
        help="Who is doing the verification when --verify is set. Default: human.",
    )
    parser.add_argument(
        "--verify-evidence", default="",
        help="Optional one-line evidence note recorded with the verification.",
    )
    parser.add_argument("--unsure-yes", default=None, metavar="SLUG",
                        help="Record the user's yes for a staged entry the writer was unsure about (`--unsure` at "
                             "filing): writes yes_at to its sidecar and promotes nothing. Only after the user's yes.")
    parser.add_argument("--cycle-id", default=None,
                        help="/wiki-cycle's cycle id; with --run-folder, also write promote.json + .md there (Step 5.5)")
    parser.add_argument("--run-folder", default=None, help="the cycle's run folder (see --cycle-id)")
    args = parser.parse_args()
    step_files = bool(args.cycle_id and args.run_folder) and not args.check and not args.dry_run

    if args.vault:
        vault = Path(args.vault)
    else:
        # promote operates on the wiki dir: <topic_root>/wiki. The topic root comes
        # from the registry when --topic names a notebook (any cwd, 2026-09-13),
        # else <default_vault>/<topic>.
        _topic = args.topic or _default_topic()
        _root, _folder = _resolve_vault_topic(_topic, None)
        vault = Path(_root) / _folder / "wiki"
    if not vault.exists():
        _err(f"vault not found: {vault}")
        return 1

    if args.unsure_yes:
        return _record_unsure_yes(vault, args.unsure_yes)

    # Default mode = review (if nothing else specified)
    if not (args.auto or args.review or args.reject_all or args.check):
        args.review = True

    items = list_proposed(vault)
    if args.slug:
        missing = sorted(set(args.slug) - {m.stem for m, _ in items})
        if missing:
            _warn(f"not staged, skipped: {', '.join(missing)}")
        items = [(m, s) for m, s in items if m.stem in args.slug]
    if not items:
        _info("nothing in _inbox/proposed/ to promote")
        if not args.check:
            cleanup_empty_inbox_dirs(vault, args.dry_run)
        if step_files:
            write_step_files(Path(args.run_folder), args.cycle_id, vault, 0, [], [], [])
        return 0

    _proposed_root = (vault.parent if vault.name == "wiki" else vault) / "_inbox" / "proposed"
    _info(f"found {len(items)} proposed entries in {_proposed_root}/")

    if args.check:
        problems = 0
        for md_path, sidecar in items:
            meta, problem, unsure = _load_sidecar(sidecar)
            problem = problem or _frontmatter_problem(md_path)
            if problem:
                problems += 1
                _err(f"{md_path.name}: {problem}")
                continue
            if unsure:
                _info(f"NOTE unsure: {md_path.stem}: {unsure}")
            _, folder_warning = _normalize_target_folder(meta.get("target_folder") or "", vault)
            if folder_warning:
                _warn(f"{md_path.name}: {folder_warning}")
        _info(f"check: {len(items)} staged, {problems} would be held back")
        return 1 if problems else 0
    scripts_dir = Path(__file__).resolve().parent

    # Topic name fallback for index/map regen
    topic = args.topic or vault.parent.name  # llm-wiki/wiki -> "llm-wiki" if not set

    promoted = []
    rejected = []
    skipped = []
    held = []
    promote_count = 0

    for md_path, sidecar in items:
        meta, problem, unsure = _load_sidecar(sidecar)
        summary = _summarize_entry(md_path, meta)

        if args.reject_all:
            r = reject_entry(md_path, vault, dry_run=args.dry_run)
            rejected.append(r)
            _info(f"REJECTED  {summary}")
            continue

        if problem:
            fix = "" if "checker" in problem else "; fix the sidecar and re-run"
        else:
            problem = _frontmatter_problem(md_path)
            fix = "; correct the entry's frontmatter and re-run"
        if problem:
            held.append({"slug": md_path.stem, "problem": problem})
            _err(f"HELD      {md_path.name}: {problem} — not promoted{fix}")
            continue

        # An entry the writer could not vouch for waits for the user's yes (task #244): held here, asked in --review
        if unsure and not (args.review and not args.auto):
            problem = (f"repo legitimacy unsure: {unsure}; ask the user, then wiki-promote.py --topic {topic} "
                       f"--unsure-yes {md_path.stem}")
            held.append({"slug": md_path.stem, "problem": problem})
            _err(f"HELD      {md_path.name}: {problem} — not promoted")
            continue

        decision = "p"  # default: promote
        if args.review and not args.auto:
            print()
            print("─" * 70)
            print(summary)
            if meta.get("source_url"):
                print(f"  Source: {meta['source_url']}")
            if unsure:
                print(f"  Unsure: {unsure}")
            chk = meta.get("checker")
            if isinstance(chk, dict):
                state = ", corrected" if chk.get("corrected") else ""
                print(f"  Checker: {chk.get('verdict')}{state} (report: {chk.get('report') or 'not named'})")
            if meta.get("suggested_backlinks"):
                print(f"  Backlinks to add:")
                _bls = _normalize_backlinks(meta, meta.get("title") or md_path.stem, md_path.stem)
                for bl in _bls[:5]:
                    print(f"    - {bl['file']}")
                if len(_bls) > 5:
                    print(f"    ... and {len(_bls) - 5} more")
            choice = input("  [P]romote / [R]eject / [S]kip / [Q]uit: ").strip().lower()
            if choice.startswith("q"):
                _info("user quit")
                break
            if choice.startswith("r"):
                decision = "r"
            elif choice.startswith("s"):
                decision = "s"
            elif unsure and not choice.startswith("p"):
                decision = "s"  # an unsure entry needs an explicit P: an empty line or a typo is no yes
            else:
                decision = "p"

        if decision == "p":
            if unsure and not args.dry_run:
                _write_unsure_yes(sidecar, meta)  # the user's P is the yes
            r = promote_entry(md_path, meta, vault, dry_run=args.dry_run)
            promoted.append(r)
            _info(f"PROMOTED  {summary}  (+{r['backlinks_added']} backlinks)")
            # §9: optional verify-after-promote for tier-1 entries with strong empirical backing.
            # Most entries should stay unverified post-promote; this flag is opt-in per cycle.
            if args.verify and r.get("moved") and not args.dry_run:
                try:
                    import subprocess
                    verify_cmd = [
                        sys.executable,
                        str(scripts_dir / "wiki-verify.py"),
                        r["slug"],
                        "--topic", topic,
                        "--vault", str(vault.parent),  # wiki-verify wants the vault-of-topic-roots
                        "--by", args.verify_by,
                    ]
                    if args.verify_evidence:
                        verify_cmd += ["--evidence", args.verify_evidence]
                    res = subprocess.run(verify_cmd, capture_output=True, text=True, check=False)
                    if res.returncode == 0:
                        r["verified"] = True
                        _info(f"VERIFIED  {r['slug']}  (by={args.verify_by})")
                    else:
                        r["verified"] = False
                        r["verify_error"] = res.stderr.strip().splitlines()[-1] if res.stderr else "(no stderr)"
                        _warn(f"verify failed for {r['slug']}: {r['verify_error']}")
                except Exception as e:
                    r["verified"] = False
                    r["verify_error"] = str(e)
                    _warn(f"verify subprocess crashed for {r['slug']}: {e}")
            promote_count += 1
            if args.max and promote_count >= args.max:
                _info(f"--max {args.max} reached, stopping")
                break
        elif decision == "r":
            r = reject_entry(md_path, vault, dry_run=args.dry_run)
            rejected.append(r)
            _info(f"REJECTED  {summary}")
        else:
            skipped.append(md_path.stem)
            _info(f"SKIPPED   {summary}")

    # Regen indexes if anything was promoted
    if promoted and not args.dry_run:
        _info("normalizing links, rebuilding backlinks, then regenerating _INDEX.md + _MAP.md...")
        _regenerate_indexes(scripts_dir, topic, vault, args.dry_run,
                            promoted_paths=[r["to"] for r in promoted if r.get("to")])

    cleanup_empty_inbox_dirs(vault, args.dry_run)

    # JSON summary for orchestrator
    print(json.dumps({
        "status": "held" if held else "ok",
        "vault": str(vault),
        "topic": topic,
        "counts": {
            "promoted": len(promoted),
            "rejected": len(rejected),
            "skipped": len(skipped),
            "held": len(held),
        },
        "promoted": promoted,
        "rejected": rejected,
        "skipped": skipped,
        "held": held,
        "completed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }, indent=2))
    if step_files:
        write_step_files(Path(args.run_folder), args.cycle_id, vault, len(items), promoted, held, skipped)
    return 4 if held else 0


if __name__ == "__main__":
    sys.exit(main())
