#!/usr/bin/env python3
"""Shared wiki path-resolution helpers (v3 — registry-aware).

Single source of truth for resolving WHICH wiki the /wiki-* tooling operates on.
Reads ``<cwd>/.claude/wiki-config.json`` — resolution is PER-PROJECT (cwd-scoped):
you run the tooling from inside the project whose wiki you want to touch.

THREE config shapes are supported (newest first), all back-compatible:

v3 — registry pointer (thin config; locations live in ONE shared registry)::

    {
      "notebook": "agent-builder-bootstrap",
      "registry": "C:/github.com/project-notebooks/linked-notebooks.json"
    }

  The registry (``linked-notebooks.json``) is the single source of truth for WHERE
  every notebook lives — so a notebook's location is recorded in exactly one place
  and cross-notebook links resolve through it::

    { "notebooks": {
        "agent-builder-bootstrap": { "vault_root": "notebooks/agent-builder-bootstrap", "topic": "llm-wiki" },
        "agentic-design":          { "vault_root": "C:/.../vault/wikis", "topic": "agentic-design" }
    } }

  Each entry is ``{vault_root, topic}`` (topic_root = vault_root/topic). vault_root
  may be relative (resolved against the registry file's folder) or absolute. A bare
  string entry is also accepted and treated as the flat topic_root.

v2 — explicit multi-wiki: ``vault_root`` + ``topics[]`` + ``default_topic``.
v1 — explicit single: ``vault_root`` + ``wiki_topic``.

Resolution order in every helper: registry (if ``notebook`` + ``registry`` present)
→ explicit ``vault_root`` → cwd. So existing v1/v2 configs keep working unchanged.
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

DEFAULT_TOPIC_FALLBACK = "llm-wiki"


# ---------- Canonical date/time standard (single source) ----------
# THE RULE for all llm-wiki tooling:
#   * DATE LABELS (calendar day a human reads/organizes by — cycle ids, report
#     folders, `date:`/`last_reviewed:`/`review_after:` frontmatter): use LOCAL
#     date via today_label(). A cycle run at 8pm local files under the local day,
#     never tomorrow's UTC day.
#   * TIMESTAMPS (a precise instant for audit/ordering — `created`, `*_at`, run
#     stamps): use now_stamp() — LOCAL time WITH an explicit UTC offset (tz-aware,
#     ISO-8601). Never a naive timestamp; the zone is always labelled.
# Do NOT use datetime.now(timezone.utc) for human date labels (off-by-one at night)
# and never emit a naive .isoformat() (ambiguous zone). New code: import these.

def today_label() -> str:
    """Local calendar date, e.g. '2026-06-17'. For human-facing date labels."""
    return datetime.now().strftime("%Y-%m-%d")


def now_stamp(timespec: str = "seconds") -> str:
    """Local timestamp WITH explicit offset, e.g. '2026-06-17T00:05:07-04:00'.
    tz-aware (never naive) so the zone is always labelled. For audit/event fields."""
    return datetime.now().astimezone().isoformat(timespec=timespec)


def future_label(days: int = 90) -> str:
    """Local date label N DAYS out, e.g. for `review_after:` frontmatter.
    Day-based by decision (2026-09-01): plain timedelta arithmetic — no
    calendar-month edge cases (Aug 31 + 3mo, Feb 29 + 1yr) and no drift between
    scripts. Conventions: 90 ≈ 3 months, 365 ≈ 1 year; tier cadences pass their
    own day counts (see wiki-update.py)."""
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")

# Canonical wiki folder taxonomy — the SINGLE source of truth for the structure a
# new wiki gets. The scaffolder (new-wiki.py phase B) and the folder guards in
# wiki-update.py / wiki-promote.py import it, so nothing keeps a second list.
#   research/  — semantic memory (external): what we ingested
#   project/   — semantic memory (internal): what we built
#   sessions/  — episodic memory (per-persona logs, created on demand)
#
# Two halves, offered separately by /new-wiki (2026-09-09): each is created with
# its default stubs, as an empty root, or not at all (new-wiki.py
# --project-folder / --research-folder stubs|empty|none). sessions/ is always
# created — /wrap-up writes there. A wiki with neither half is a plain notes
# notebook (maggies-computer-notes is one).
PROJECT_TAXONOMY = [
    "project/components", "project/decisions", "project/architecture",
    "project/patterns", "project/troubleshooting", "project/best-practices",
]
# The generic research stubs. implementation/, skills/ and orchestration/ were
# the agentic-design notebook's topic map frozen into every new wiki; dropped
# from the default set 2026-09-09 (still recognised below so existing wikis and
# the bare-leaf auto-prefix keep working).
RESEARCH_TAXONOMY = [
    "research/active", "research/long-term", "research/tooling",
    "research/best-practices", "research/interesting-docs",
]
LEGACY_RESEARCH_TAXONOMY = [
    "research/implementation", "research/skills", "research/orchestration",
]
# What a default scaffold creates: both halves with stubs, plus sessions/. taxonomy_for() also adds
# best-practices/local (every scaffold gets it), which this constant leaves out on purpose.
SCAFFOLD_TAXONOMY = RESEARCH_TAXONOMY + PROJECT_TAXONOMY + ["sessions"]
# Every path the folder guards recognise (wiki-update.py validate_folder,
# wiki-promote.py _normalize_target_folder): the scaffold set plus the legacy
# research folders existing wikis still carry.
# project/code-changes (2026-09-14, agreed with agent-builder): one summary entry per
# finished do-code-change run, raw_path -> raw/code-changes/<date>-<change>/ where the
# run's working files are copied unchanged. Recognised, not scaffolded — created on the
# first filing, so it stays out of PROJECT_TAXONOMY.
MERGED_TAXONOMY = (RESEARCH_TAXONOMY + LEGACY_RESEARCH_TAXONOMY + PROJECT_TAXONOMY
                   + ["project/code-changes", "best-practices/local", "sessions"])

FOLDER_CHOICES = ("stubs", "empty", "none")


def taxonomy_for(project_folder: str = "stubs", research_folder: str = "stubs") -> list:
    """The folders a scaffold creates for a pair of /new-wiki answers. Each answer
    is 'stubs' (the half with its default subfolders), 'empty' (the half's root
    only — subfolders appear on first use) or 'none'. best-practices/local (the user's own changes to the
    framework docs) and sessions/ are always last, in that order."""
    for label, value in (("project_folder", project_folder), ("research_folder", research_folder)):
        if value not in FOLDER_CHOICES:
            raise ValueError(f"{label} must be one of {FOLDER_CHOICES}, got {value!r}")
    folders = []
    if research_folder == "stubs":
        folders += RESEARCH_TAXONOMY
    elif research_folder == "empty":
        folders.append("research")
    if project_folder == "stubs":
        folders += PROJECT_TAXONOMY
    elif project_folder == "empty":
        folders.append("project")
    folders.append("best-practices/local")
    folders.append("sessions")
    return folders


# ---------- sessions/ classification (working + episodic memory) ----------
# sessions/ holds NON-CURATED memory and is exempt from the curated pipeline the
# same way _inbox/ is — lint/map/index/reciprocate skip it (and /wiki-refresh),
# while qmd still indexes it so it stays searchable. Two tiers, by folder depth:
#   * persona-root dashboards — sessions/<persona>/{task,handoff,BACKLOG}.md,
#     sessions/<persona>/reading-list.json, sessions/active-context.md — MUTABLE
#     working memory, overwrite-in-place, written by /wrap-up (Step 0.5).
#   * dated journals — sessions/<persona>/<YYYY-MM>/*.md — append-only episodic
#     memory, written by /wrap-up (Step 0). (The old /upd-docs skill that owned the
#     dashboards was folded into /wrap-up on 2026-07-06.)
# Persona folders are created ON DEMAND by the running persona (no fixed list).
_SESSION_MONTH_RE = re.compile(r"\d{4}-\d{2}")


def in_sessions(path) -> bool:
    """True if ``path`` is anywhere under a ``sessions/`` folder."""
    return "sessions" in Path(path).parts


def is_session_journal(path) -> bool:
    """True for a dated episodic journal (``sessions/<persona>/<YYYY-MM>/*.md``)."""
    p = Path(path)
    return "sessions" in p.parts and any(_SESSION_MONTH_RE.fullmatch(part) for part in p.parts)


def is_session_dashboard(path) -> bool:
    """True for a persona-root mutable working-memory file — anything under
    ``sessions/`` that is NOT a dated journal (task/handoff/BACKLOG/reading-list/
    active-context)."""
    return in_sessions(path) and not is_session_journal(path)


# ---------- tasks/ (the task stack, task #89) ----------
# A project on cards keeps one card per task in wiki/tasks/ (+ ORDER.md, archive/).
# Cards are not entries: lint/map/index/reciprocate skip the folder, search drops
# it, and an entry's link into it is a valid link. The lint runs the task check.
TASKS_FOLDER = "tasks"


def in_tasks(path) -> bool:
    """True if ``path`` (relative to the wiki root) is under the top-level ``tasks/``."""
    parts = Path(path).parts
    return bool(parts) and parts[0] == TASKS_FOLDER


def _find_config_path(cwd=None):
    """Walk up from cwd to the filesystem root; return the first existing
    ``.claude/wiki-config.json`` Path, or None. Makes resolution robust to being
    run from a NESTED cwd (e.g. from inside a notebook folder that has no config
    of its own but sits under a project/hub that does). Fixes B11 — without this,
    a nested cwd found no registry and ``topic_root`` fell back to ``cwd/topic``,
    silently DOUBLING the path (e.g. ``notebooks/agentic-design/agentic-design``)."""
    base = Path(cwd) if cwd else Path.cwd()
    for d in [base, *base.parents]:
        p = d / ".claude" / "wiki-config.json"
        if p.exists():
            return p
    # No project config above cwd (a foreign folder, a worker's scratch dir, the
    # vault root itself): fall back to the machine config, which carries the
    # `registry` pointer since 2026-09-13 so `--topic <notebook>` still resolves
    # through linked-notebooks.json without --vault (defect 1, 2026-09-12 batch).
    g = Path.home() / ".claude" / "wiki-config.json"
    if g.exists():
        return g
    return None


def load_config(cwd=None):
    """Parsed wiki-config.json dict for the given cwd (default: real cwd), or {}.
    Walks up parent dirs to find the NEAREST ``.claude/wiki-config.json`` (B11)."""
    cfg_path = _find_config_path(cwd)
    if cfg_path:
        try:
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {}


# ---------- registry (linked-notebooks.json) ----------

def load_registry(cwd=None, cfg=None):
    """Return (notebooks_dict, registry_path) from the cfg's ``registry`` pointer,
    or (None, registry_path|None) if absent/unreadable."""
    cfg = cfg if cfg is not None else load_config(cwd)
    reg_path = cfg.get("registry")
    if not reg_path:
        return None, None
    rp = Path(reg_path)
    if not rp.is_absolute():
        # Resolve a relative registry path against the config FILE's project root
        # (the dir above .claude/), not the cwd — so a nested cwd still resolves it.
        cfg_path = _find_config_path(cwd)
        base = cfg_path.parent.parent if cfg_path else (Path(cwd) if cwd else Path.cwd())
        rp = base / reg_path
    if rp.exists():
        try:
            data = json.loads(rp.read_text(encoding="utf-8"))
            return (data.get("notebooks", data), rp)
        except (json.JSONDecodeError, OSError):
            pass
    return None, rp


def _abs_against(base_file, p):
    """Resolve p against base_file's folder if relative; else return p as-is."""
    pp = Path(p)
    return pp if pp.is_absolute() else (Path(base_file).parent / pp)


def _registry_resolve(name, cwd=None, cfg=None):
    """Look up ``name`` in the registry → (vault_root_abs:str, topic:str) or None."""
    cfg = cfg if cfg is not None else load_config(cwd)
    reg, reg_path = load_registry(cwd, cfg)
    if not reg or name not in reg:
        return None
    entry = reg[name]
    if isinstance(entry, str):
        root = _abs_against(reg_path, entry)
        return (str(root.parent), root.name)
    if isinstance(entry, dict):
        # Object entry. Two accepted shapes (both may also carry per-notebook
        # options like confirm_before_create / confirm_before_promote, which are
        # ignored here):
        #   {"root": "notebooks/<name>"}      → flat topic_root (preferred)
        #   {"vault_root": "...", "topic": ".."}  → split form (back-compat)
        if entry.get("root"):
            root = _abs_against(reg_path, entry["root"])
            return (str(root.parent), root.name)
        if entry.get("vault_root"):
            return (str(_abs_against(reg_path, entry["vault_root"])), entry.get("topic") or name)
    return None


def notebook_option(name, key, default=None, cwd=None, cfg=None):
    """Read a per-notebook option (e.g. 'confirm_before_create', 'confirm_before_promote')
    from the registry entry for ``name``. Returns ``default`` if the entry is a flat string, the key
    is absent, or the registry can't be read. The registry is the single home for
    per-notebook settings so they travel with the notebook, not the calling project."""
    cfg = cfg if cfg is not None else load_config(cwd)
    reg, _ = load_registry(cwd, cfg)
    if not reg or name not in reg:
        return default
    entry = reg[name]
    if isinstance(entry, dict):
        return entry.get(key, default)
    return default


def confirm_before_promote(name, cwd=None, cfg=None):
    """Whether staged entries wait for the user before they are promoted → (bool, where it came from).

    Resolved as /wrap-up always did: the notebook's registry entry → the project's wiki-config.json → true.
    Since 2026-10-19 (task #184) /wiki-update and /wiki-cycle read it too; until then only /wrap-up did."""
    cfg = cfg if cfg is not None else load_config(cwd)
    val = notebook_option(name, "confirm_before_promote", None, cwd=cwd, cfg=cfg)
    if val is not None:
        return bool(val), "the registry"
    if (cfg or {}).get("confirm_before_promote") is not None:
        return bool(cfg["confirm_before_promote"]), "the project's wiki-config.json"
    return True, "the default (no setting)"


def project_root(name, notebook_root_path, cwd=None):
    """The repo a notebook's ``describes`` paths resolve against → (abs_path|None, reason).

    A vault notebook names its code in the registry: ``"project_root"`` in its entry,
    relative to the registry file's folder like ``root`` (2026-09-17). No guessing —
    a notebook without the key has no repo, and the reason says so. A wiki that lives
    inside its project (``<repo>/llm-wiki``, not a registry notebook) needs no key:
    its repo is the folder above ``llm-wiki/``."""
    reg, reg_path = load_registry(cwd)
    if reg and name in reg:
        entry = reg[name]
        value = entry.get("project_root") if isinstance(entry, dict) else None
        if not value:
            return None, f"no project_root in the registry entry for '{name}'"
        return str(_abs_against(reg_path, value).resolve()), "registry project_root"
    nb = Path(notebook_root_path)
    if nb.name == DEFAULT_TOPIC_FALLBACK:
        return str(nb.parent.resolve()), "in-project wiki (the folder above llm-wiki/)"
    return None, f"'{name}' is not in the registry and is not an in-project llm-wiki/"


# ---------- resolution helpers (registry → vault_root → cwd) ----------

def default_vault(cwd=None):
    """The cwd notebook's vault_root: registry → explicit vault_root → cwd."""
    cfg = load_config(cwd)
    nb = cfg.get("notebook")
    if nb and cfg.get("registry"):
        r = _registry_resolve(nb, cwd, cfg)
        if r:
            return r[0]
    v = cfg.get("vault_root")
    if v:
        return str(Path(v))
    return str(Path(cwd) if cwd else Path.cwd())


def default_topic(cwd=None):
    """The cwd notebook's topic: registry → default_topic/wiki_topic → 'llm-wiki'."""
    cfg = load_config(cwd)
    nb = cfg.get("notebook")
    if nb and cfg.get("registry"):
        r = _registry_resolve(nb, cwd, cfg)
        if r:
            return r[1]
    return cfg.get("default_topic") or cfg.get("wiki_topic") or DEFAULT_TOPIC_FALLBACK


def notebook_root(name, cwd=None):
    """Absolute topic_root for a notebook NAME via the registry (cross-notebook
    links). Returns None if the name isn't in the registry."""
    r = _registry_resolve(name, cwd)
    if r:
        return str(Path(r[0]) / r[1])
    return None


def _refuse_unknown(topic, vault_root, cwd=None):
    """A notebook named on the command line that is neither in the registry nor an existing folder
    stops the script (exit 2) instead of being created as <vault>/<topic> (task #88: the wiki-cycle
    suite's sandbox, inside this repo, found this repo's config by walking up, and the Drive step
    created project-notebooks/notebooks/cycletest/ in the real vault)."""
    path = Path(vault_root) / topic
    if path.exists():
        return
    _, reg_path = load_registry(cwd)
    print(f"error: notebook '{topic}' is not in the registry ({reg_path or 'no registry found'}) and "
          f"{path} does not exist; refusing to create it. Run from the notebook's project folder, or "
          f"name a registered notebook.", file=sys.stderr)
    raise SystemExit(2)


def topic_root(topic=None, cwd=None):
    """Full path to a topic's root. If ``topic`` is a registry key (a notebook
    name), resolve it through the registry (cross-notebook). Otherwise it's
    ``<default_vault>/<topic-or-default>``, which must already exist when the
    topic was named (``_refuse_unknown``)."""
    if topic:
        r = _registry_resolve(topic, cwd)
        if r:
            return str(Path(r[0]) / r[1])
        _refuse_unknown(topic, default_vault(cwd), cwd)
    t = topic or default_topic(cwd)
    return str(Path(default_vault(cwd)) / t)


def resolve_vault_topic(topic=None, vault=None, cwd=None):
    """(vault_root, topic_folder) for a script's ``--topic`` / ``--vault`` pair.

    Registry first (2026-09-13, defect 1 of the 2026-09-12 ingest batch): when
    ``vault`` was not given and ``topic`` names a registry notebook, the pair is
    that notebook's own vault root and folder name, whatever the cwd is — so
    ``--topic agentic-design`` works from any folder and a notebook whose root
    is not ``<vault>/<name>`` (an in-project ``llm-wiki``) resolves too. An
    explicit ``vault`` is honoured unchanged (legacy ``<vault>/<topic>`` join).
    Otherwise falls back to the cwd notebook's vault + the given/default topic.
    """
    if vault:
        return str(Path(vault)), topic or default_topic(cwd)
    if topic:
        r = _registry_resolve(topic, cwd)
        if r:
            return r[0], r[1]
        _refuse_unknown(topic, default_vault(cwd), cwd)
    return default_vault(cwd), (topic or default_topic(cwd))


def wiki_dir(topic=None, vault=None, cwd=None):
    """Absolute path to a topic's ``wiki/`` folder.

    Registry-aware: resolves the topic root via ``topic_root()`` (which honors
    the linked-notebooks registry, including notebooks whose root has an extra
    path segment like ``.../<name>/llm-wiki``). Pass an explicit ``vault`` to
    force the legacy ``<vault>/<topic>/wiki`` join (override / non-registry use)
    — this is the convention most ``wiki-*.py`` scripts' own ``--vault`` flag
    uses: ``vault`` = the VAULT-OF-TOPIC-ROOTS (the dir that CONTAINS the topic
    folder), e.g. ``notebooks/``.

    ``wiki-promote.py``'s own top-level ``--vault`` flag means something
    different — the topic's ``wiki/`` dir itself (``<topic_root>/wiki``) — and
    internally translates before calling scripts that use this function. If a
    caller passes that shape here instead (a common mix-up — see
    llm-wiki-bootstrap issue "wiki-map-compile.py --vault CLI inconsistency"),
    the legacy join below produces a doubled, nonexistent path. Recognize the
    two most common misuse shapes (``vault`` already IS ``<topic_root>/wiki``,
    or already IS ``<topic_root>``) before falling back to the legacy path —
    gated on the folder name actually matching the topic, so a genuine
    vault-of-topic-roots whose own name happens to collide isn't misread.
    """
    if vault:
        t = topic or default_topic(cwd)
        legacy = Path(vault) / t / "wiki"
        if legacy.is_dir():
            return str(legacy)
        direct = Path(vault)
        if direct.name == "wiki" and direct.parent.name == t and direct.is_dir():
            return str(direct)  # vault was already "<topic_root>/wiki"
        if direct.name == t and (direct / "wiki").is_dir():
            return str(direct / "wiki")  # vault was already "<topic_root>"
        return str(legacy)  # nothing resolved — keep the expected-path error honest
    return str(Path(topic_root(topic, cwd)) / "wiki")


# ---------- search mode (per machine, ~/.claude/wiki-config.json) ----------
# qmd's full search (`qmd query`) runs three models. With no GPU they fall back to
# the CPU and take every core: on 2026-10-02 one full search on the CPU used ~9,900
# CPU-seconds and hung the laptop without finishing (task #63). So a machine is set to
#   full    — the GPU search (keyword + meaning + rerank), as before
#   keyword — `qmd search`, qmd's keyword index; no model ever loads, no `qmd embed`
# The installer sets it from the GPU check; `wiki-qmd-query.py --set-mode` switches it.
SEARCH_MODES = ("full", "keyword")


def global_config_path() -> Path:
    """The machine config, ~/.claude/wiki-config.json ($WIKI_GLOBAL_CONFIG overrides, for tests)."""
    import os
    return Path(os.environ.get("WIKI_GLOBAL_CONFIG") or Path.home() / ".claude" / "wiki-config.json")


def search_mode(config_path=None) -> str:
    """This machine's search mode. No setting reads as "full": every machine installed
    before the setting existed had its GPU set up. An unknown value reads as "keyword",
    the side that never loads a model. $WIKI_SEARCH_MODE overrides the file."""
    import os
    value = os.environ.get("WIKI_SEARCH_MODE")
    if value is None:
        p = Path(config_path) if config_path else global_config_path()
        try:
            value = json.loads(p.read_text(encoding="utf-8")).get("search_mode") if p.is_file() else None
        except (json.JSONDecodeError, OSError, AttributeError):
            value = None
    if value is None:
        return "full"
    return value if value in SEARCH_MODES else "keyword"


def qmd_command(index: str | None = None) -> list | None:
    """The command that starts qmd, the one launcher the search helper, the lint and the test suites share (task #181,
    2026-10-22; three copies before). npm's Windows shim (qmd.CMD) hands off to /bin/sh, which exists only inside
    Git Bash, so launched from Python it fails; qmd's own bin script just runs `node <pkg>/dist/cli/qmd.js`, so that
    runs directly when the package sits beside the shim. $WIKI_QMD_BIN overrides (tests). `index` adds qmd's
    `--index <name>`; callers pass the one they mean ($WIKI_QMD_INDEX for the helper and the lint). None: no qmd."""
    import os
    import shutil
    extra = ["--index", index] if index else []
    override = os.environ.get("WIKI_QMD_BIN")
    if override:
        return [override, *extra]
    shim = shutil.which("qmd")
    if not shim:
        return None
    entry = Path(shim).resolve().parent / "node_modules" / "@tobilu" / "qmd" / "dist" / "cli" / "qmd.js"
    node = shutil.which("node")
    return [node, str(entry), *extra] if entry.exists() and node else [shim, *extra]


def set_search_mode(mode: str, config_path=None) -> Path:
    """Write this machine's search mode, keeping every other key. Returns the file written."""
    if mode not in SEARCH_MODES:
        raise ValueError(f"search mode must be one of {SEARCH_MODES}, got {mode!r}")
    from _atomic_io import atomic_write_text
    p = Path(config_path) if config_path else global_config_path()
    try:
        cfg = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except (json.JSONDecodeError, OSError):
        cfg = {}
    cfg["search_mode"] = mode
    p.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(p, json.dumps(cfg, indent=2, sort_keys=True))
    return p


# ---------- the global toolset (one notebook for every global tooling doc, task #25) ----------
# The pack usage docs (how-to/<pack>/) and the six framework-contract docs live once, in the
# global-toolset notebook, never in a project's wiki (the user, 2026-10-04). Its place: the
# registry entry of that name; else, with a registry, <registry folder>/notebooks/global-toolset
# (where the install creates and registers it); else, a machine with no registry,
# ~/.claude/global-toolset. The install writes the answer into every skill as {{TOOLSET_DIR}}.
TOOLSET_NAME = "global-toolset"
TOOLSET_FRAMEWORK_DOCS = Path("wiki") / "best-practices" / "framework"
# The user's own changes to the framework docs. The install writes its README.md and seeds the files
# `toolset_seeded_files` names (never overwriting one the user edited); every other file is the user's.
TOOLSET_LOCAL_DIR = Path("wiki") / "best-practices" / "local"
# Where installs before task 243 put the six docs; read only by the refresh's remove scan.
TOOLSET_OLD_FRAMEWORK_DOCS = Path("wiki") / "project" / "best-practices" / "framework"


def toolset_location(config_path=None):
    """(root, registry_path, registered) for the global toolset; read-only.

    The registry is the machine config's ``registry`` pointer (~/.claude/wiki-config.json, or
    ``config_path``). ``registered`` is True when the registry already has the entry."""
    p = Path(config_path) if config_path else global_config_path()
    try:
        cfg = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except (json.JSONDecodeError, OSError):
        cfg = {}
    reg_value = cfg.get("registry")
    if not reg_value:
        return (Path.home() / ".claude" / TOOLSET_NAME).resolve(), None, False
    reg_path = Path(reg_value)
    try:
        data = json.loads(reg_path.read_text(encoding="utf-8"))
        reg = data.get("notebooks", data)
    except (json.JSONDecodeError, OSError):
        reg = {}
    entry = reg.get(TOOLSET_NAME)
    root_value = entry.get("root") if isinstance(entry, dict) else entry
    if root_value:
        return _abs_against(reg_path, root_value).resolve(), reg_path, True
    vault = reg_path.parent / "notebooks"
    return ((vault if vault.is_dir() else reg_path.parent) / TOOLSET_NAME).resolve(), reg_path, False


def toolset_dir_value(config_path=None) -> str:
    """The toolset root as the install writes it for {{TOOLSET_DIR}}: absolute, forward slashes."""
    return toolset_location(config_path)[0].as_posix()


def fill_placeholders(text: str, scripts_value: str, toolset_value: str) -> str:
    """An installed skill's or agent's text: {{WIKI_SCRIPTS_DIR}} and {{TOOLSET_DIR}} filled in."""
    return text.replace("{{WIKI_SCRIPTS_DIR}}", scripts_value).replace("{{TOOLSET_DIR}}", toolset_value)


def list_topics(cwd=None):
    """All known notebooks/topics: registry keys → explicit topics[] →
    [default_topic()]."""
    cfg = load_config(cwd)
    reg, _ = load_registry(cwd, cfg)
    if reg:
        return [k for k in reg.keys() if k != TOOLSET_NAME]
    ts = cfg.get("topics")
    if isinstance(ts, list) and ts:
        return [str(t) for t in ts]
    if isinstance(ts, dict) and ts:
        return list(ts.keys())
    return [default_topic(cwd)]
