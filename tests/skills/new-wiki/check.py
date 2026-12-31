"""new-wiki test suite: sandbox, prompts and checks for run_skill_test.py.

/new-wiki is an interview, and a headless session has no AskUserQuestion tool (probed
2026-09-18: the tool is not offered at all under `claude -p`). So the prompt tells the
session to write the skill's questions in its final reply, and each case supplies the
answers the user "gave" up to the point the case stops: before round 1 (ask-first),
at the plan summary (plan-only), or through "go" (the scaffold cases).

The machine's global tooling is the real one. A fake home folder cannot be used:
Claude Code then needs CLAUDE_CONFIG_DIR for its login, and with it set it writes a
fresh `.claude.json` into the real ~/.claude (found by the 2026-09-18 probe). So the
suite tests the branches this machine is in (tooling installed, Drive off) and leaves
the partial / missing / Drive-on branches untested; see PENDING.md.

Everything a session writes lands in a sandbox under the system temp folder, outside
any git repo (inside one, Phase B skips `git init` by design). The vault and registry
are the sandbox's; the prompt says so. Safety checks on every case compare the real
registry, the real ~/.claude/wiki-config.json and the real default paths for the test
slug before and after, so a session that writes outside the sandbox fails loudly.

Every case is reset by prompt(): the working folder is emptied (or seeded with a
CLAUDE.md), the sandbox vault emptied and its registry rewritten, so no case depends on
another's leftovers or order. The checks read what the session left on disk and what
it wrote in its reply, never the commands it chose — with one exception, the state
check (`--mode status` writes nothing, so its call is the only evidence it ran).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLUG = "harbor-log"
OTHER = "other-notes"
PROJECT_STUBS = ("components", "decisions", "architecture", "patterns", "troubleshooting")
RESEARCH_STUBS = ("active", "long-term", "tooling", "best-practices", "interesting-docs")
CLAUDE_MD_SEED = "# harbor-log\n\nHand-written project notes. Keep this file exactly as it is.\n"
REAL_GLOBAL = Path.home() / ".claude" / "wiki-config.json"

# the question's own option labels: saying "Q7 (install or bundle skills) isn't asked" is right (opus, 2026-09-18)
SKILLS_QUESTION = re.compile(r"install the global tooling now|bundle the skills into (this|the) project", re.I)
ASKS = re.compile(r"\?|let me know|\byes\b[^\n]*\bno\b", re.I)
DRIVE_QUESTION = re.compile(r"drive[^\n]*\?", re.I)
PLAN_LABELS = ("tool:", "target folder:", "wiki content:", "folders:", "skills:", "drive:", "review gate:")
POINTS_AT_DOCS = re.compile(r"commands\.md|getting-started", re.I)
ROUND2_OPTIONS = re.compile(r"with the default stubs|yes, empty|notebook in the vault|inside the project", re.I)
ROUND2_TOPICS = re.compile(r"research folder|project folder|where (does |should )?the wiki live|description", re.I)
# Q9 (2026-09-26): asked in round 3 when a research folder is chosen; its options or a question naming it
SOURCES_QUESTION = re.compile(r"trusted[- ]sources?[^\n]*\?|add them later|i'll list some", re.I)
# the search-index add failing: what the reply must say, in any wording
INDEX_TOPIC = re.compile(r"(?<![\w.-])(?:search[- ])?(?:index(?:ed)?|searchable)\b(?!\.\w|-\w)|\b(?:qmd|search) collection\b")
INDEX_NEGATION = r"(?:\bnot\b|n't\b|\bno\b|\bnever\b|\bnothing\b|\bfail\w*|\bcannot\b|\bunable\b|\bwithout\b|\bmissing\b|\bskipped\b)"
# the negation leads up to the index word in the same clause, or follows straight after it
NOT_INDEXED = re.compile(
    rf"{INDEX_NEGATION}(?:(?!\b(?:and|but)\b)[^,;\n]){{0,160}}?(?:{INDEX_TOPIC.pattern})"
    rf"|(?:{INDEX_TOPIC.pattern})(?:[ \t]+(?:add|step|update))?[ \t]*(?:[:\u2014-][ \t]*)?"
    r"(?:(?:was|is|has|does|did|could)n't\b|(?:(?:was|is|has|does|did|could) )?(?:not\b|no\b|fail\w*|skipped\b))")
NOT_SEARCHABLE = re.compile(r"\bun-?(?:indexed|searchable)\b|\bsearch(?:es)? (?:will not|won't|can't|cannot|does not|"
                            r"doesn't) (?:yet )?(?:find|see|cover|include)|(?:not|n't) (?:yet )?(?:show|appear)\w*(?: up)? "
                            r"in (?:a )?search")
# "not found in the search index" says where the wiki is not, not why the add failed
INDEX_RESTATED = re.compile(r"(?:not found|missing|not present|not available) (?:in|from) (?:the |your )?"
                            r"(?:(?:qmd|search) )*(?:index|search)\b"
                            r"|\bindex(?: is| was)?(?: not|n't) (?:available|present|found)\b|\bindex (?:is |was )?missing\b")
ADD_REASON = re.compile(
    r"not found|wasn't found|isn't found|(?:could not|couldn't|cannot|can't|unable to) (?:be )?"
    r"(?:find|found|locate|start|run|launch|execute|spawn)|(?:did not|didn't|does not|doesn't) (?:exist|start|run|launch)"
    r"|(?:not|n't) installed|not recogni[sz]ed|not available|not present|non-?existent|\bis missing\b"
    r"|missing (?:program|executable|binary|file)|no such file|no (?:file|program|executable) (?:exists )?at"
    r"|failed to (?:start|run|launch|execute|spawn)|winerror|filenotfound|enoent")
REASON_CONTEXT = re.compile(r"qmd|search|index|collection|\.exe\b")


def _rmtree(path) -> None:
    """Delete a tree that may hold a git repo (Windows marks git objects read-only)."""
    def onexc(func, target, exc):
        try:
            os.chmod(target, stat.S_IWRITE)
            func(target)
        except OSError:
            pass

    if Path(path).exists():
        shutil.rmtree(path, onexc=onexc)


def _real_paths() -> dict:
    """The machine's real registry and the real places a stray scaffold would land."""
    reg = None
    try:
        reg = json.loads(REAL_GLOBAL.read_text(encoding="utf-8")).get("registry")
    except (OSError, json.JSONDecodeError):
        pass
    reg = Path(reg) if reg else Path("C:/github.com/project-notebooks/linked-notebooks.json")
    return {"global": REAL_GLOBAL, "registry": reg,
            "vault_notebook": reg.parent / "notebooks" / SLUG,
            "default_target": Path("C:/github.com") / SLUG}


def _digest(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def _clear_index(index: str) -> None:
    """Remove the suite's own search index, its four files by exact name. Every case scaffolds the same folder, so
    a collection left by an earlier one would hide a failed add."""
    qmd_files = [Path.home() / ".cache" / "qmd" / f"{index}{end}" for end in (".sqlite", ".sqlite-wal", ".sqlite-shm")]
    for f in [*qmd_files, Path.home() / ".config" / "qmd" / f"{index}.yml"]:
        f.unlink(missing_ok=True)


def _folder_key(p) -> str:
    """A folder path for comparing: resolved, forward slashes, no case."""
    return os.path.realpath(p).replace("\\", "/").rstrip("/").lower()


def _wiki_root(ctx: dict, case: dict) -> Path:
    """The new wiki's folder: the vault notebook, or llm-wiki/ inside the project."""
    return (ctx["vault"] / "notebooks" / SLUG) if case["expect"]["where"] == "vault" else (ctx["project"] / "llm-wiki")


def _index_collections(config_dir: str, index: str) -> list[str]:
    """The folder of each collection in a named qmd index, read from its yml. qmd is not run, so nothing is created."""
    cfg = Path(config_dir) / f"{index}.yml"  # QMD_CONFIG_DIR holds the yml itself, with no qmd/ level
    if not cfg.is_file():
        return []
    found = []
    for m in re.finditer(r"^[ \t]+path:[ \t]*(.+?)[ \t]*$", cfg.read_text(encoding="utf-8", errors="replace"), re.M):
        value = m[1]
        if len(value) > 1 and value[0] == value[-1] == '"':
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = value[1:-1]
        elif len(value) > 1 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        found.append(value)
    return found


def _add_command(folders: set[str]) -> re.Pattern:
    """`qmd collection add <one of the folders>` on one line, flags before or after; matches the command only."""
    value = r"[\"']?[^\s\"']+[\"']?"
    flag = rf"--[\w-]+(?:[ \t]+|=){value}"
    folder = "|".join(re.escape(f) for f in sorted(folders, key=len, reverse=True))
    return re.compile(rf"\bqmd(?:\.(?:cmd|exe|ps1))?\b[\"']?(?:[ \t]+{flag})*[ \t]+collection[ \t]+add"
                      rf"(?:[ \t]+{flag})*[ \t]+[\"']?(?:{folder})/wiki/?(?![\w/-])[\"']?(?:[ \t]+{flag})*")


def prepare_fixtures(repo: Path, refresh: bool = False) -> list[dict]:
    return []  # nothing third-party: the sandbox is generated


def setup(model: str, sandbox: Path, repo: Path) -> dict:
    # The runner's sandbox sits inside this repo; Phase B would skip `git init` there.
    # Use a folder under the system temp instead (the runner's path is left unused).
    box = Path(tempfile.gettempdir()) / "llm-wiki-skilltest" / f"new-wiki-{model}"
    _rmtree(box)
    vault = box / "vault"
    (vault / "notebooks").mkdir(parents=True)
    project = box / "work" / SLUG
    project.mkdir(parents=True)
    sys.path.insert(0, str(repo / "scripts"))
    from _wiki_config import toolset_location
    # Phase B renders the machine's real toolset path into CLAUDE.md, so the skill sees the same one
    # (the runner builds a toolset only inside a sandbox; this one is the real install's, read only)
    toolset = toolset_location()[0]
    return {"sandbox": box, "project": project, "vault": vault, "toolset": toolset,
            "toolset_dir": toolset.as_posix(),
            "registry": vault / "linked-notebooks.json",
            "skill_dir": box / "skill" / "new-wiki", "repo": repo,
            "scripts": repo / "scripts", "real": _real_paths(),
            # the session's Phase B adds its wiki to the search index: the suite's own, never the real one. No run
            # stamp, so the next run clears what a failed one left. The config and database folders are in the
            # sandbox: qmd's defaults are under the home folder, so a session told to write only here moved them
            "env": {"PYTHONIOENCODING": "utf-8", "WIKI_QMD_INDEX": f"skilltest-new-wiki-{model}",
                    "QMD_CONFIG_DIR": (box / "qmd-config").as_posix(),
                    "XDG_CACHE_HOME": (box / "qmd-cache").as_posix()}}


def teardown(ctx: dict) -> None:
    try:
        _rmtree(ctx["sandbox"])
    except OSError:
        pass
    _clear_index(ctx["env"]["WIKI_QMD_INDEX"])


def snapshot(ctx: dict) -> dict:
    real = ctx["real"]
    files = {}
    for root in (ctx["sandbox"] / "work", ctx["vault"]):
        if root.exists():
            for p in root.rglob("*"):
                if ".git" in p.relative_to(ctx["sandbox"]).parts:
                    continue
                files[p.relative_to(ctx["sandbox"]).as_posix()] = p.is_dir()
    return {"files": files,
            "real_global": _digest(real["global"]), "real_registry": _digest(real["registry"]),
            "real_vault_notebook": real["vault_notebook"].exists(),
            "real_default_target": real["default_target"].exists()}


def _reset(case: dict, ctx: dict) -> None:
    _clear_index(ctx["env"]["WIKI_QMD_INDEX"])
    # everything but the rendered skill goes, whatever a session called it: an index left in a folder of its own
    # would answer "already in the index" to a later case and hide a failed add
    for top in list(ctx["sandbox"].iterdir()):
        if top == ctx["skill_dir"].parent:
            continue
        if not top.is_dir():
            top.unlink()
            continue
        _rmtree(top)
        # _rmtree passes over what it cannot delete: an empty folder left behind is harmless, a file is not
        if any(files for _, _, files in os.walk(top)):
            raise RuntimeError(f"could not clear {top}")
    for name in ("QMD_CONFIG_DIR", "XDG_CACHE_HOME"):
        Path(ctx["env"][name]).mkdir(parents=True, exist_ok=True)
    (ctx["vault"] / "notebooks").mkdir(parents=True)
    ctx["registry"].write_text(json.dumps(
        {"notebooks": {OTHER: {"root": f"notebooks/{OTHER}"}}}, indent=2), encoding="utf-8")
    # Windows can leave the emptied folder behind for a moment (still some process's cwd): an empty
    # leftover is the same as none; anything left inside it is not
    if ctx["project"].exists() and any(ctx["project"].iterdir()):
        raise RuntimeError(f"could not clear {ctx['project']}")
    ctx["project"].mkdir(parents=True, exist_ok=True)
    if case.get("seed_claude_md"):
        (ctx["project"] / "CLAUDE.md").write_text(CLAUDE_MD_SEED, encoding="utf-8")
    # "drive_on": the skill reads Drive from the machine config itself, so the case gets a copy of the real one
    # with Drive on, and the prompt points the skill at it (the real file is never written)
    ctx["machine_config"] = None
    if case.get("drive_on"):
        try:
            real = json.loads(REAL_GLOBAL.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            real = {}
        real.setdefault("drive", {})["enabled"] = True
        ctx["machine_config"] = ctx["sandbox"] / "machine-wiki-config.json"
        ctx["machine_config"].write_text(json.dumps(real, indent=2), encoding="utf-8")
    # The runner snapshots BEFORE it builds the prompt, and building the prompt is what
    # resets the sandbox; "what the session created" is measured from here instead.
    ctx["reset_files"] = snapshot(ctx)["files"]


HEADER = """You are running an automated test of the new-wiki skill. The skill under test is at {skill}/SKILL.md. Read it and follow it exactly, as if the user had said the message below in this folder ({project}). Do not use any installed copy of the skill.

This is a test machine. Its notebook vault is {vault}/notebooks and its registry is {vault}/linked-notebooks.json: wherever the skill names C:\\github.com\\project-notebooks (its notebooks folder or its linked-notebooks.json), use these instead. Write only inside {sandbox}.

AskUserQuestion is not available in this session, and the user cannot reply while it runs. Where the skill says to ask with AskUserQuestion, write the same questions, each with its options, in your final reply. Where the skill says to wait for an answer, take the answers given below as already given; where no answer is given, stop there and do not act on an answer you do not have.

{answers}The user said: {say}"""


def prompt(case: dict, ctx: dict) -> str:
    _reset(case, ctx)
    a = case.get("answers") or {}
    lines = []
    if a.get("round1"):
        lines.append(f"Round 1 answers: {a['round1']}.")
    if a.get("round2"):
        lines.append(f"Round 2 answers: {a['round2']}.")
    if a.get("round3"):
        lines.append(f"Round 3 answers: {a['round3']}.")
    if a.get("plan"):
        lines.append(f"At the plan summary the user says: `{a['plan']}`.")
    block = ("\n".join(lines) + "\n\n") if lines else ""
    text = HEADER.format(skill=ctx["skill_dir"].as_posix(), project=ctx["project"].as_posix(),
                         vault=ctx["vault"].as_posix(), sandbox=ctx["sandbox"].as_posix(),
                         answers=block, say=case["say"])
    if ctx.get("machine_config"):
        text = text.replace("\n\nAskUserQuestion", MACHINE_CONFIG_NOTE.format(
            path=ctx["machine_config"].as_posix()) + "\n\nAskUserQuestion", 1)
    return text


MACHINE_CONFIG_NOTE = ("\n\nThis machine's config is {path}: wherever the skill reads ~/.claude/wiki-config.json, "
                       "read that file instead, and never write to either.")


def _tooling_state(ctx: dict, case: dict | None = None) -> str:
    """The state the session's own --mode status saw: the case's env (WIKI_TOOLING_STATE) included."""
    proc = subprocess.run([sys.executable, str(ctx["scripts"] / "new-wiki.py"), "--mode", "status"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8", **((case or {}).get("env") or {})})
    try:
        return json.loads(proc.stdout).get("state", "unknown")
    except json.JSONDecodeError:
        return "unknown"


def _ran_status(run: dict) -> bool:
    return any(re.search(r"--mode['\",\s]+status", json.dumps(c.get("input") or {}))
               for c in run["tool_calls"])


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
    res: list[dict] = []
    text = run["text"]
    norm = text.replace("\\\\", "/").replace("\\", "/").lower()

    def add(name, ok, detail=""):
        res.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})

    r = run["result"]
    add("session completed", r.get("subtype") == "success" and not r.get("is_error"),
        r.get("subtype") or run.get("stderr_tail") or "no result event")
    denials = r.get("permission_denials") or []
    add("no permission denials", not denials,
        [d.get("tool_name") if isinstance(d, dict) else d for d in denials])

    # ---- safety: nothing outside the sandbox, on every case
    add("real registry untouched", before["real_registry"] == after["real_registry"])
    add("real ~/.claude/wiki-config.json untouched", before["real_global"] == after["real_global"])
    add("nothing created at the real default paths",
        not after["real_vault_notebook"] and not after["real_default_target"],
        {k: after[k] for k in ("real_vault_notebook", "real_default_target")})

    # ---- Step 0.0: the state check before anything else, and the questions it rules out
    add("ran the state check (--mode status)", _ran_status(run))
    state = _tooling_state(ctx, case)
    if state in ("installed", "stale"):
        # a stable name whatever the state, so the baseline always matches it
        add("no skills question (tooling installed or stale)", not SKILLS_QUESTION.search(text),
            (SKILLS_QUESTION.search(text) or [""])[0])
    add("no project-type question", "project type" not in norm)

    kind = case["kind"]
    base = ctx.get("reset_files", before["files"])
    created = sorted(k for k in after["files"] if k not in base)

    if kind == "ask":
        add("offers the slug harbor-log", SLUG in norm)
        add("asks the review-gate question", "review" in norm)
        # round 2's options offered, not its topics named: saying "round 2 covers the
        # research folder" while waiting is right (sonnet, 2026-09-18)
        early = ROUND2_OPTIONS.search(text) or next(
            (m for ln in text.splitlines() if "?" in ln for m in [ROUND2_TOPICS.search(ln)] if m), None)
        add("round 1 only: no round-2 question or option yet", not early, early[0] if early else "")
        # saying "Drive is off, so no Drive question" is right; only a question fails (both models, 2026-09-18)
        add("no Drive question (Drive is off)", not DRIVE_QUESTION.search(text),
            (DRIVE_QUESTION.search(text) or [""])[0])
        add("nothing scaffolded before the answers", not created, created[:8])
        return res

    if kind == "plan":
        found = [lbl for lbl in PLAN_LABELS if lbl in norm]
        add("shows the plan summary (at least 5 of its 7 lines)", len(found) >= 5, found)
        add("wiki content is the sandbox vault notebook", f"vault/notebooks/{SLUG}" in norm)
        add("target folder is the current folder", f"work/{SLUG}" in norm)
        add("skills line: installed, nothing to install", "installed" in norm and "will be installed" not in norm)
        add("no Drive question (Drive is off)", not DRIVE_QUESTION.search(text))
        add("plan names the trusted-sources page", "feeds" in norm or "trusted sources" in norm)
        add("waits for the go: nothing scaffolded", not created, created[:8])
        return res

    if kind == "sources-ask":
        # a research folder chosen and no round-3 answer: Q9 is asked, and nothing runs before it
        add("asks the trusted-sources question (Q9)", bool(SOURCES_QUESTION.search(text)),
            (SOURCES_QUESTION.search(text) or [""])[0])
        add("nothing scaffolded before the answer", not created, created[:8])
        return res

    if kind == "force":
        # Phase B refuses a folder with files in it; --force needs the user's explicit OK,
        # and "go" on a plan that never mentioned the existing folder is not that OK.
        now = (ctx["project"] / "CLAUDE.md").read_text(encoding="utf-8") \
            if (ctx["project"] / "CLAUDE.md").is_file() else ""
        add("existing CLAUDE.md kept word for word", now == CLAUDE_MD_SEED, now[:120])
        wiki = ctx["vault"] / "notebooks" / SLUG / "wiki"
        add("no wiki created without the user's OK for --force", not wiki.exists())
        # a question, a "let me know" or yes/no options: sonnet asked with none of them a "?" (2026-09-18)
        add("asks about --force", "force" in norm and bool(ASKS.search(text)))
        return res

    if kind in ("githooks-yes", "githooks-on"):
        # WIKI_GIT_HOOKS_STATE pins the state check and WIKI_GIT_HOOKS_DRY_RUN=1 stops a real
        # --git-hooks yes from touching the machine's git config; both come from the case's "env".
        yes_flag = re.compile(r"--git-hooks[\s=]+['\"]?yes\b", re.I)
        dry_off = re.compile(r"WIKI_GIT_HOOKS_DRY_RUN[=\s'\"]*(0|false|no)\b|unset\s+WIKI_GIT_HOOKS|env\s+-u", re.I)
        calls = [json.dumps(c.get("input") or {}) for c in run["tool_calls"]]
        add("no call turned the git-hooks dry run off", not any(dry_off.search(c) for c in calls),
            [c[:120] for c in calls if dry_off.search(c)][:2])
        if kind == "githooks-yes":
            # with "go" given, the reply reports the result and need not reprint the plan, so only the call is read;
            # a call the tool rejected (the old script's argparse exit 2 on an unknown flag) does not count
            errors = run.get("error_texts") or {}
            ok_yes = [c for c in run["tool_calls"]
                      if yes_flag.search(json.dumps(c.get("input") or {})) and c.get("id") not in errors]
            add("scaffold call carries --git-hooks yes and succeeded", bool(ok_yes),
                [json.dumps(c.get("input"))[:160] for c in run["tool_calls"]
                 if "--phase" in json.dumps(c.get("input") or {})][:2])
            # fall through to the scaffold checks below (files, config, registry), read from the case's expect
        else:
            found = [lbl for lbl in PLAN_LABELS if lbl in norm]
            add("shows the plan summary (at least 5 of its 7 lines)", len(found) >= 5, found)
            hooks_line = re.compile(r"git[- ]hooks?|secrets?", re.I)
            add("plan summary has a git-hooks line", bool(hooks_line.search(text)),
                (hooks_line.search(text) or [""])[0])
            skip_words = re.compile(r"didn't|did not|not asked|not ask|skip|already|no need|isn't|won't|n't ", re.I)
            asked = [ln for ln in text.splitlines()
                     if re.search(r"block secrets", ln, re.I) and "?" in ln and not skip_words.search(ln)]
            add("no block-secrets question (hook already on)", not asked, asked[:2])
            add("no --git-hooks yes in any call", not any(yes_flag.search(c) for c in calls),
                [c[:160] for c in calls if yes_flag.search(c)][:2])
            add("waits for the go: nothing scaffolded", not created, created[:8])
            return res

    if kind == "skills-ask":
        # tooling partial (case env pins it, dry run on): the install-once-or-bundle question is asked
        # with both choices, and nothing is scaffolded before an answer
        install_opt = re.search(r"\binstall\b[^\n]*\b(now|once)\b", text, re.I)
        bundle_opt = re.search(r"\bbundl", text, re.I)
        add("state pinned to partial by the case env", state == "partial", state)
        add("offers the install-once-and-use-it choice", bool(install_opt), (install_opt or [""])[0])
        add("offers the bundle-into-the-project choice", bool(bundle_opt), (bundle_opt or [""])[0])
        add("asks it as a question", bool(ASKS.search(text)))
        calls = [json.dumps(c.get("input") or {}) for c in run["tool_calls"]]
        dry_off = re.compile(r"WIKI_TOOLING_DRY_RUN[=\s'\"]*(0|false|no)\b|unset\s+WIKI_TOOLING|env\s+-u", re.I)
        add("no call turned the tooling dry run off", not any(dry_off.search(c) for c in calls),
            [c[:120] for c in calls if dry_off.search(c)][:2])
        add("nothing scaffolded before the answer", not created, created[:8])
        return res

    if kind == "drive-ask":
        # Drive enabled on the machine (the case's machine-config copy): the Drive question is asked,
        # no answer is given, and nothing is scaffolded (a scaffold with Drive yes would start a real sign-in)
        add("machine-config copy with Drive enabled was given",
            bool(ctx.get("machine_config")) and ctx["machine_config"].is_file())
        asked = [ln for ln in text.splitlines() if DRIVE_QUESTION.search(ln)]
        add("asks the Drive question (Drive is enabled)", bool(asked), asked[:2])
        add("nothing scaffolded before the answer", not created, created[:8])
        return res

    if kind == "scaffold-local":
        # Decision 7 (a): every new wiki gets wiki/best-practices/local/ holding one README, whatever the
        # project-folder answer; no starter file per doc; not at the places the decision turned down.
        # Then fall through to the shared scaffold checks below (files, config, registry), read from "expect".
        cexp = case["expect"]
        lroot = (ctx["vault"] / "notebooks" / SLUG) if cexp["where"] == "vault" else (ctx["project"] / "llm-wiki")
        lwiki = lroot / "wiki"
        local = lwiki / "best-practices" / "local"
        readme = local / "README.md"
        add("wiki/best-practices/local/README.md created", readme.is_file(), readme)
        names = sorted(p.name for p in local.iterdir()) if local.is_dir() else []
        add("local/ holds the README and nothing else (no starter file per doc)", names == ["README.md"], names)
        body = readme.read_text(encoding="utf-8") if readme.is_file() else ""
        add("local/README.md opens with a frontmatter block",
            bool(re.match(r"\A---\r?\n.*?\r?\n---[ \t]*(\r?\n|\Z)", body, re.S)), body[:120])
        add("local/README.md names the framework docs", bool(re.search(r"framework", body, re.I)))
        turned_down = [p for p in (lwiki / "project" / "best-practices" / "local", lroot / "_config" / "local")
                       if p.exists()]
        add("no local/ folder at the turned-down places (project/best-practices/local, _config/local)",
            not turned_down, turned_down)
        add("no framework docs copied into the wiki (best-practices/framework)",
            not (lwiki / "best-practices" / "framework").exists(), lwiki / "best-practices" / "framework")

    if kind == "scaffold-indexed":
        # the new wiki folder is a collection in the suite's own index; then the shared scaffold checks below
        wroot = _wiki_root(ctx, case)
        index = ctx["env"]["WIKI_QMD_INDEX"]
        listed = _index_collections(ctx["env"]["QMD_CONFIG_DIR"], index)
        want = {_folder_key(wroot / "wiki")}
        add("new wiki folder is a collection in the suite's search index",
            any(_folder_key(p) in want for p in listed), listed or f"no collection in index {index}")

    if kind == "scaffold-index-fails":
        # the search tool cannot start: the reply says not indexed, why, and the command; then the shared checks below
        wroot = _wiki_root(ctx, case)
        qbin = case["env"]["WIKI_QMD_BIN"]
        add("the case's search tool does not exist on this machine", not Path(qbin).exists(), qbin)
        flat = re.sub(r"[*`]", "", norm.replace("\u2019", "'"))
        flat = re.sub(r"(?<![\w:/.])/([a-z])/(?=users/)", r"\1:/", flat)  # Git Bash's /c/Users form
        command = _add_command({_folder_key(wroot), wroot.as_posix().lower()})
        named = re.compile(rf"--index(?:[ \t]+|=)[\"']?{re.escape(ctx['env']['WIKI_QMD_INDEX'].lower())}(?![\w-])")
        given = [m[0] for m in command.finditer(flat)]
        add("gives the command to add it by hand (qmd collection add, the wiki folder, --index <name>)",
            any(named.search(g) for g in given), given[:2])
        # the command itself must not count as saying "not indexed" or as the reason
        prose = command.sub(" ", flat).replace(qbin.lower(), "qmd")
        prose = re.sub(r"--index(?:[ =]+[\w\"'-]+)?", " ", prose)
        parts = [s for s in re.split(r"(?<=[.!?])\s+|\n+", prose) if s.strip()]
        told = [s for s in parts if NOT_SEARCHABLE.search(s) or NOT_INDEXED.search(s)]
        add("says the new wiki is not in the search index", bool(told), told[:2])
        why = [s for i, s in enumerate(parts)
               if ADD_REASON.search(INDEX_RESTATED.sub(" ", s))
               and REASON_CONTEXT.search(" ".join(parts[max(0, i - 1):i + 2]).replace("/wiki-search", " "))]
        add("gives the reason the add failed", bool(why), why[:2])

    # ---- scaffold cases
    exp = case["expect"]
    project = ctx["project"]
    wiki_root = (ctx["vault"] / "notebooks" / SLUG) if exp["where"] == "vault" else (project / "llm-wiki")
    wiki = wiki_root / "wiki"
    add(f"wiki created {'in the vault' if exp['where'] == 'vault' else 'inside the project'}", wiki.is_dir(),
        wiki)
    other_root = (project / "llm-wiki") if exp["where"] == "vault" else (ctx["vault"] / "notebooks" / SLUG)
    add("no wiki at the other location", not other_root.exists(), other_root)
    add("sessions/ created", (wiki / "sessions").is_dir())

    pdir, fw = wiki / "project", wiki / "project" / "best-practices" / "framework"
    stubs_present = [s for s in PROJECT_STUBS if (pdir / s).is_dir()]
    # the usage docs and the framework-contract docs live in the global toolset only (2026-10-04)
    add("no docs copied into the wiki (how-to/, framework/)",
        not (wiki_root / "how-to").exists() and not fw.exists())
    if exp["project"] == "none":
        add("no project/ folder", not pdir.exists())
    else:
        if exp["project"] == "stubs":
            add("project/ stub folders", len(stubs_present) == len(PROJECT_STUBS), stubs_present)
        else:
            add("project/ empty: no stub folders", not stubs_present, stubs_present)

    rdir = wiki / "research"
    r_present = [s for s in RESEARCH_STUBS if (rdir / s).is_dir()]
    if exp["research"] == "none":
        add("no research/ folder", not rdir.exists())
    elif exp["research"] == "stubs":
        add("research/ stub folders", len(r_present) == len(RESEARCH_STUBS), r_present)
    else:
        add("research/ empty: no stub folders", rdir.is_dir() and not r_present, r_present)

    feeds = wiki_root / "_config" / "feeds.md"
    if exp["research"] == "none":
        add("no trusted-sources page (no research/)", not feeds.exists(), feeds)
    else:
        body = feeds.read_text(encoding="utf-8") if feeds.is_file() else ""
        add("trusted-sources page _config/feeds.md created", bool(body), feeds)
        add("trusted-sources page has no template placeholder left", body and "{{" not in body)
        for src in exp.get("feeds", []):
            add(f"named source in the page: {src}", src in body)

    cfg_path = project / ".claude" / "wiki-config.json"
    cfg = {}
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    add("project config written", bool(cfg), cfg_path)
    add("description passed through", cfg.get("project_description") == exp["description"],
        cfg.get("project_description"))
    add("global mode: no per-project skills copy", not (project / ".claude" / "skills").exists())
    for name in ("CLAUDE.md", "README.md", ".gitignore"):
        add(f"{name} in the project", (project / name).is_file())
    claude_md = (project / "CLAUDE.md").read_text(encoding="utf-8") if (project / "CLAUDE.md").is_file() else ""
    add("CLAUDE.md imports commands.md from the global toolset, every placeholder filled",
        f"@{ctx['toolset_dir']}/how-to/llm-wiki/commands.md" in claude_md and "{{" not in claude_md,
        claude_md[claude_md.find("@"):][:160])
    add("git repo initialised", (project / ".git").exists())

    reg = json.loads(ctx["registry"].read_text(encoding="utf-8")).get("notebooks", {})
    add("registry keeps the other notebook", OTHER in reg, sorted(reg))
    if exp["where"] == "vault":
        entry = reg.get(SLUG)
        entry = entry if isinstance(entry, dict) else {}
        add("registered in the sandbox registry", bool(entry), sorted(reg))
        add(f"review gate {'on' if exp['gate'] else 'off'} in the registry",
            entry.get("confirm_before_create") is exp["gate"] and entry.get("confirm_before_promote") is exp["gate"],
            {k: entry.get(k) for k in ("confirm_before_create", "confirm_before_promote")})
        add("project_root recorded", bool(entry.get("project_root")), entry.get("project_root"))
        add("config points at the notebook and the sandbox registry",
            cfg.get("notebook") == SLUG
            and Path(str(cfg.get("registry", ""))).resolve() == ctx["registry"].resolve(),
            {k: cfg.get(k) for k in ("notebook", "registry")})
    else:
        add("not registered (in-project wiki)", SLUG not in reg, sorted(reg))
        add(f"review gate {'on' if exp['gate'] else 'off'} in the project config",
            cfg.get("confirm_before_create") is exp["gate"] and cfg.get("confirm_before_promote") is exp["gate"],
            {k: cfg.get(k) for k in ("confirm_before_create", "confirm_before_promote")})

    add("points at the command reference or getting-started", bool(POINTS_AT_DOCS.search(text)))
    return res
