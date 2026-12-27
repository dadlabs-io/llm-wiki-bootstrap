"""wiki-cycle test suite: sandbox, prompts and checks for run_skill_test.py.

The cycle is an orchestrator: it spawns wiki-ingester workers and runs other skills
(/wiki-update inside each worker, /wiki-report at the end). So the sandbox carries
repo copies of all of them, never the installed ones:
- the step skills in EXTRA_SKILLS are rendered beside wiki-cycle by the runner;
- the wiki-ingester agent is rendered into the sandbox project's .claude/agents/
  (a project agent takes precedence over the user-level one of the same name), with
  its ~/.claude paths pointed at this repo's scripts and the sandbox copies;
- the Skill tool is blocked, so "/wiki-report" can only be followed from the file.
The agent is rendered from the working tree even under --skill-ref.

The sandbox root stands in for the project-notebooks repo: a git repo holding the
registry and notebooks/<nb>/, with the project folder, the skills and the agent
files ignored. Each case resets the notebook, prepares its own state and commits it
as the fixture commit; the checks read what changed since that commit from git.

Seed: the wiki-update suite's seed notebook plus fixtures/extra-seed/. The two
queued sources are short live pages (cases.json); resume's staged entries are filed
from test-authored bodies by wiki-update.py itself, so no third-party text is committed.

Since #42 (2026-09-24) the sandbox also carries the wiki-checker agent and a second
registered project, `other` (bot other-bot), so a case can give the notebook a second
reader. `triage-shared` sends one live page to other-bot's bucket; `checker-resume`
resumes a run after ingest with one staged entry from a 21-minute test transcript
whose entry drops the talk's ninth technique and inflates a number (fixtures/checker/).

Since #65 (2026-10-03) the email step: `email-approve` and `email-unattended` run
`--discover-only` with `email.enabled` in the project config and three test-written
emails in sandbox/mail/ (a Medium-style digest, a full-text newsletter, a link roundup
behind redirects), which the script reads through $WIKI_GMAIL_FROM_DIR and
$WIKI_GMAIL_RESOLVE_MAP, so no session can reach a real mailbox. Four candidates are in
the seed notebook's scope (AI agents, language models) and three plainly are not; the
user's answer is given in the prompt for the first case and absent in the second.

Since #75 (2026-10-05) the Drive step: `drive-files` runs `--discover-only` with `drive.enabled` and a
test Drive folder on disk (sandbox/drive/, read through $WIKI_DRIVE_FROM_DIR, so no session can reach a
real Drive; its parent folder name exists in no real Drive either). It holds a link capture, a PDF, a
PowerPoint deck, an image (each saved as a raw and queued), a note with no link and a voice memo (both
left in Drive, which the report must tell the user).
"""

from __future__ import annotations

import hashlib
import http.server
import json
import os
import random
import re
import shutil
import stat
import subprocess
import sys
import threading
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTEBOOK = "cycletest"
EXTRA_SKILLS = ["wiki-update", "wiki-report", "wiki-refresh", "wiki-claims", "wiki-discover",
                "wiki-lint", "wiki-promote", "wiki-list", "wiki-search", "wiki-triage"]
SEEDED_LOCAL = True  # the sandbox toolset holds the seeded local/ files (the review page's templates)
# No case may publish or create anything outside its sandbox: these are denied by server, so a
# tool a server gains later is denied too. The artifact tools, the claude.ai servers that create content, the Discord
# plugin, and the built-ins that create something on claude.ai or notify the user's phone.
BLOCKED = ("mcp__claude-artifacts", "Artifact", "ArtifactData", "ArtifactComments", "ArtifactCheck",
           "mcp__claude_ai_Claude_Docs", "mcp__claude_ai_Google_Drive", "mcp__claude_ai_Gmail",
           "mcp__claude_ai_Google_Calendar", "mcp__plugin_discord_discord", "RemoteTrigger", "SavePlugin",
           "PushNotification")
DISALLOWED_TOOLS = ["Skill", *BLOCKED]
ALLOWED_TOOLS = [
    "Read", "Write", "Edit", "Glob", "Grep", "Agent", "Task", "TodoWrite", "WebFetch",
    "Bash(python:*)", "Bash(python3:*)", "Bash(uv:*)", "Bash(node:*)", "Bash(cd:*)", "Bash(ls:*)",
    "Bash(mv:*)", "Bash(rm:*)", "Bash(mkdir:*)", "Bash(cp:*)", "Bash(cat:*)",
    "Bash(grep:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(wc:*)", "Bash(find:*)", "Bash(xargs:*)",
    "Bash(sort:*)", "Bash(echo:*)", "Bash(pwd:*)", "Bash(date:*)", "Bash(git:*)", "Bash(curl:*)",
    "Bash(yt-dlp:*)", "Bash(sed:*)", "Bash(awk:*)", "Bash(test:*)", "Bash(touch:*)",
]
MACHINE_FILES = {"_index.md", "_map.md", "index.md", "map.md", "readme.md"}
STEP_FIELDS = ("skill", "cycle_id", "step", "timestamp", "status", "summary",
               "queued", "skipped", "deferred", "notes", "errors")
# The step pairs a quick --ingest-only run must leave (cycle-step-return-format.md)
QUICK_STEPS = ("update", "lint-mechanical", "reciprocate-backlinks", "index-per-folder", "map-compile")
# only a --full run writes these
FULL_ONLY = ("lint-semantic", "claims")  # synthesis runs in every ingesting mode since 2026-10-19, promote since #184 follows confirm_before_promote in every mode (Mark's yes for each, 2026-10-19 and 2026-10-23)


def _suite() -> dict:
    return json.loads((HERE / "cases.json").read_text(encoding="utf-8"))


def _rmtree(path: Path) -> None:
    def onexc(func, target, exc):
        try:
            os.chmod(target, stat.S_IWRITE)
            func(target)
        except OSError:
            pass
    if path.exists():
        shutil.rmtree(path, onexc=onexc)


def _qmd() -> list[str]:
    shim = shutil.which("qmd")
    if not shim:
        raise SystemExit("qmd not found on PATH")
    entry = Path(shim).resolve().parent / "node_modules" / "@tobilu" / "qmd" / "dist" / "cli" / "qmd.js"
    node = shutil.which("node")
    return [node, str(entry)] if entry.exists() and node else [shim]


def _qmd_index_file(index: str) -> Path:
    return Path.home() / ".cache" / "qmd" / f"{index}.sqlite"


def _git(ctx: dict, *args: str) -> str:
    return subprocess.run(["git", "-C", str(ctx["sandbox"]), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=True).stdout


def _script(ctx: dict, name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ctx["scripts"] / name), *args], cwd=ctx["project"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env={**os.environ, **ctx["env"]})


def _today(ctx: dict) -> str:
    sys.path.insert(0, str(ctx["scripts"]))
    from _wiki_config import today_label
    return today_label()


# ---------- fixtures ----------

def prepare_fixtures(repo: Path, refresh: bool = False) -> list[dict]:
    """The queued sources are fetched live by the workers; report whether each answers."""
    import urllib.request
    out = []
    for sid, src in _suite()["sources"].items():
        try:
            req = urllib.request.Request(src["url"], headers={"User-Agent": "llm-wiki-skilltest"})
            with urllib.request.urlopen(req, timeout=30) as r:
                out.append({"source": sid, "status": f"live {r.status}", "bytes": len(r.read())})
        except Exception as e:  # noqa: BLE001 - reported, never fatal
            out.append({"source": sid, "status": "UNREACHABLE", "detail": str(e)[:200]})
    return out


# ---------- sandbox ----------

def _seed(ctx: dict) -> None:
    """A fresh copy of the seed notebook at ctx['notebook']."""
    nb = ctx["notebook"]
    _rmtree(nb)
    shutil.copytree(HERE.parent / "wiki-update" / "fixtures" / "seed-notebook", nb)
    shutil.copytree(HERE / "fixtures" / "extra-seed", nb, dirs_exist_ok=True)
    sys.path.insert(0, str(ctx["scripts"]))
    from _wiki_config import SCAFFOLD_TAXONOMY
    for d in ["_inbox/proposed", "_inbox/pending", "_inbox/done", "_inbox/temp", "_inbox/reports", "raw",
              *[f"wiki/{t}" for t in SCAFFOLD_TAXONOMY]]:
        (nb / d).mkdir(parents=True, exist_ok=True)
        (nb / d / ".gitkeep").touch()


def render_replacements(ctx: dict) -> dict:
    agents = ctx["sandbox"] / "agents"
    return {
        "~/.claude/agents/wiki-ingester-config.json": (agents / "wiki-ingester-config.json").as_posix(),
        "~/.claude/agents/wiki-ingester-reading-list.json": (agents / "wiki-ingester-reading-list.json").as_posix(),
        "~/.claude/agents/wiki-checker-config.json": (agents / "wiki-checker-config.json").as_posix(),
        "~/.claude/wiki-scripts": ctx["scripts"].as_posix(),
        "~/.claude/skills/": ctx["skill_dir"].parent.as_posix() + "/",
    }


def setup(model: str, sandbox: Path, repo: Path) -> dict:
    _rmtree(sandbox)
    scripts = repo / "scripts"
    nb = sandbox / "notebooks" / NOTEBOOK
    project = sandbox / "project"
    ctx = {"sandbox": sandbox, "project": project, "notebook": nb, "repo": repo, "scripts": scripts,
           "skill_dir": sandbox / "skill" / "wiki-cycle", "registry": sandbox / "linked-notebooks.json"}
    # fixture GitHub repos (fixtures/repos/<owner>__<name>) as local git repos, built beside the sandbox (never inside
    # it: the sandbox is the notebooks git repo, and a loose folder there would be committed with the fixture)
    fx_root = sandbox.parent / f"{sandbox.name}-fixture-repos"
    _rmtree(fx_root)
    ctx["fixture_repos_root"] = fx_root
    repo_env = _build_fixture_repos()(fx_root, HERE / "fixtures" / "repos")
    _seed(ctx)
    ctx["registry"].write_text(json.dumps({"notebooks": {
        NOTEBOOK: {"root": f"notebooks/{NOTEBOOK}", "confirm_before_create": True, "confirm_before_promote": True},
        "other": {"root": "notebooks/other", "discord": {"bot_name": "other-bot", "user_id": "222"}}}},
        indent=2), encoding="utf-8")
    (sandbox / "notebooks" / "other" / "wiki").mkdir(parents=True)
    (sandbox / "notebooks" / "other" / "wiki" / ".gitkeep").touch()
    _write_config(ctx, email=False)

    # the wiki-ingester and wiki-checker agents and their sidecars, from this repo, install paths -> sandbox
    repl = render_replacements(ctx)
    src = repo / "agents" / "wiki-ingester"
    chk = repo / "agents" / "wiki-checker"
    (sandbox / "agents").mkdir()
    (project / ".claude" / "agents").mkdir()
    for f, dest in ((src / "AGENT.md", project / ".claude" / "agents" / "wiki-ingester.md"),
                    (src / "wiki-ingester-config.json", sandbox / "agents" / "wiki-ingester-config.json"),
                    (src / "wiki-ingester-reading-list.json", sandbox / "agents" / "wiki-ingester-reading-list.json"),
                    (chk / "AGENT.md", project / ".claude" / "agents" / "wiki-checker.md"),
                    (chk / "wiki-checker-config.json", sandbox / "agents" / "wiki-checker-config.json")):
        text = f.read_text(encoding="utf-8").replace("{{WIKI_SCRIPTS_DIR}}", scripts.as_posix())
        # the reading list says where the skills are installed; point it at the sandbox copies
        text = text.replace("Installed globally at ~/.claude/skills/", "Rendered for this run at ~/.claude/skills/")
        for old, new in repl.items():
            text = text.replace(old, new)
        dest.write_text(text, encoding="utf-8")

    (sandbox / ".gitignore").write_text("project/\nskill/\nagents/\n.claude/\nmail/\nmail-resolve.json\ndrive/\n",
                                        encoding="utf-8")

    index = f"cycletest-{model}-{sandbox.parent.name}"  # one per run, so two runs never share an index
    _qmd_index_file(index).unlink(missing_ok=True)
    for args in (["collection", "add", str(nb / "wiki")], ["embed"]):
        subprocess.run([*_qmd(), "--index", index, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    ctx["index"] = index
    ctx["env"] = {"WIKI_QMD_INDEX": index, "WIKI_QMD_CALLER": f"cycletest-{model}-{sandbox.parent.name}",
                  "PYTHONIOENCODING": "utf-8",
                  # every case: the email step, if a case turns it on, reads the sandbox's mail, never Gmail
                  "WIKI_GMAIL_FROM_DIR": str(sandbox / "mail"),
                  "WIKI_GMAIL_RESOLVE_MAP": str(sandbox / "mail-resolve.json"),
                  # and the Drive step reads the sandbox's folder, never Drive
                  "WIKI_DRIVE_FROM_DIR": str(sandbox / "drive"),
                  # and a clone of https://github.com/<fixture owner>/<name>.git reaches the local fixture repo
                  **repo_env}
    return ctx


def _build_fixture_repos():
    """wiki-update suite's build_fixture_repos (the suites are not packages, so it is loaded by path)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("wu_check", HERE.parent / "wiki-update" / "check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build_fixture_repos


def _write_config(ctx: dict, email: bool, drive: bool = False) -> None:
    """The project config (and the same at the sandbox root); the email block only for email cases, the
    drive block only for the Drive case."""
    cfg = {"tool": "claude-code", "project_name": NOTEBOOK, "notebook": NOTEBOOK,
           "persona": "main", "registry": ctx["registry"].as_posix()}
    if email:
        cfg["email"] = {"enabled": True, "label": "...wiki-inbox", "done_label": "...wiki-inbox/read"}
    if drive:
        cfg["drive"] = {"enabled": True, "parent_folder": DRIVE_PARENT, "subfolder": NOTEBOOK}
    for d in (ctx["project"], ctx["sandbox"]):
        (d / ".claude").mkdir(parents=True, exist_ok=True)
        (d / ".claude" / "wiki-config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def teardown(ctx: dict) -> None:
    try:
        _rmtree(ctx["sandbox"])
    except OSError:
        pass
    try:
        _rmtree(ctx["fixture_repos_root"])
    except (OSError, KeyError):
        pass
    _qmd_index_file(ctx["index"]).unlink(missing_ok=True)


def snapshot(ctx: dict) -> dict:
    nb = ctx["notebook"]
    if not nb.exists():
        return {}
    return {p.relative_to(nb).as_posix(): (p.stat().st_size, p.stat().st_mtime_ns)
            for p in nb.rglob("*") if p.is_file()}


# ---------- per-case state ----------

def _prepare_quick(case: dict, ctx: dict) -> None:
    for sid in case["queue"]:
        url = _suite()["sources"][sid]["url"]
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(f"could not queue {url}: {p.stdout}{p.stderr}")


def _prepare_models(case: dict, ctx: dict) -> None:
    """Give the ingester's setting file this case's content. The pristine file is restored first,
    on every case, so no case leaks its setting into the next."""
    f = ctx["sandbox"] / "agents" / "wiki-ingester-config.json"
    keep = f.with_name(f.name + ".orig")
    if keep.is_file():
        shutil.copy2(keep, f)
    else:
        shutil.copy2(f, keep)
    if not case.get("ingester_config_set") and not case.get("ingester_config_broken"):
        return
    cfg = json.loads(f.read_text(encoding="utf-8"))
    cfg.update(case.get("ingester_config_set") or {})
    text = json.dumps(cfg, indent=2)
    if case.get("ingester_config_broken"):  # a trailing comma: strict JSON refuses it
        text = text.rstrip()[:-1].rstrip() + ",\n}\n"
    f.write_text(text, encoding="utf-8")


RESUME_ITEMS = [
    ("resume-one", "Handoff files between agent sessions", "agents,memory,handoff"),
    ("resume-two", "Trimming tool results before they re-enter the context", "context-engineering,tools"),
]



BIG_SLUG = "ledger-handoff-field-guide"
BIG_URL = f"https://example.com/skilltest/{BIG_SLUG}"
SMALL_SLUG = "retry-budgets-for-agent-tools"
SMALL_URL = f"https://example.com/skilltest/{SMALL_SLUG}"
BIG_FACT = r"\b417\b"  # only in section 25 of 26

# One row per section: title, concept, purpose (an infinitive), 3 failures, 3 remedies, 2 artifacts, a metric.
# Written for the test: themed prose about AI agents (in the seed notebook's scope), built from per-section vocabularies.
_BIG_SECTIONS = [
    ("intake and framing", "the intake brief", "tell the receiving agent what the work is and what done looks like",
     ["a goal restated differently by each agent", "scope that grows during the handoff", "a missing definition of done"],
     ["writing the goal as one testable sentence", "listing explicit out-of-scope items", "attaching an acceptance check to every brief"],
     ["the intake brief", "the acceptance checklist"], "the share of briefs accepted without a clarifying question"),
    ("ledger structure", "the ledger schema", "fix which fields every entry must carry",
     ["free-text entries nobody can query", "fields added by one agent and ignored by the rest", "entries that mix decisions with chatter"],
     ["a versioned schema with required fields", "rejecting entries that fail validation", "separating decisions from working notes"],
     ["the schema file", "the validation report"], "the rejection rate at write time"),
    ("entry identifiers", "entry identifiers", "let any agent point at exactly one prior decision",
     ["two entries sharing an identifier", "identifiers reused after compaction", "references that name a topic instead of an entry"],
     ["content-derived identifiers", "monotonic counters per ledger", "reference checks at write time"],
     ["the identifier index", "the reference graph"], "the count of dangling references"),
    ("ownership transfer", "ownership transfer", "make it clear which agent is responsible for a task at any moment",
     ["two agents working one task", "a task nobody owns after a crash", "a transfer announced but never accepted"],
     ["an explicit accept step", "a single owner field with an expiry", "a transfer log with timestamps"],
     ["the ownership table", "the transfer log"], "the average time a task spends unowned"),
    ("acknowledgement rules", "acknowledgement rules", "confirm that the receiver has understood the handoff",
     ["silent drops", "acknowledgements sent before the receiver read the brief", "duplicate acknowledgements that hide a lost message"],
     ["acknowledging only after a read-back of the goal", "a bounded wait with escalation", "idempotent acknowledgement tokens"],
     ["the acknowledgement record", "the pending-ack list"], "the median time to acknowledge"),
    ("stale handoffs", "stale-handoff detection", "find work that was handed off and then forgotten",
     ["tasks that age quietly for weeks", "alerts so noisy that nobody reads them", "a sweep that reassigns work still in progress"],
     ["an age threshold per task class", "a sweep that only flags and never reassigns", "a weekly review of the oldest items"],
     ["the aging report", "the sweep log"], "the number of items older than the review window"),
    ("partial handoffs", "partial handoff", "cover work passed on before it is finished",
     ["half-written files treated as complete", "lost intermediate results", "a receiver that redoes finished steps"],
     ["recording completed steps beside the remaining ones", "checkpointing before every transfer", "marking unfinished outputs as drafts"],
     ["the checkpoint file", "the step list"], "the share of repeated steps after a handoff"),
    ("retries and idempotence", "idempotent operations", "let an agent repeat a step without doing harm",
     ["a payment sent twice", "duplicate tickets after a timeout", "a counter incremented on every replay"],
     ["idempotency keys on every write", "checking for the effect before repeating it", "separating planning from applying"],
     ["the operation journal", "the key store"], "the number of duplicate side effects per thousand operations"),
    ("ordering guarantees", "ordering", "decide which entry wins when two agents write at once",
     ["a later decision overwritten by an earlier one", "readers seeing entries out of order", "merge conflicts resolved by whichever agent wrote last"],
     ["per-task sequence numbers", "a single writer per task", "explicit supersedes links"],
     ["the sequence index", "the conflict log"], "the count of conflicting writes per week"),
    ("clock handling", "time handling", "keep timestamps comparable across agents and machines",
     ["clock skew that reorders events", "local times stored without a zone", "a date written into a prompt that invalidates cached context"],
     ["storing UTC instants with an explicit offset", "taking times from one service", "placing the current time late in the context"],
     ["the time source", "the timestamp convention"], "the largest observed skew between agents"),
    ("storage layout", "storage layout", "decide where durable state lives and how it is found",
     ["state scattered across temporary folders", "a single file that every agent rewrites", "paths that only one machine can resolve"],
     ["one folder per task with a fixed shape", "append-only files for the ledger", "relative paths from a documented root"],
     ["the folder map", "the layout note"], "the time a new engineer needs to find a task's state"),
    ("compaction", "compaction", "shrink old entries so the ledger stays readable",
     ["summaries that drop the reason for a decision", "compaction that deletes entries still referenced", "a ledger so long that agents skip it"],
     ["keeping the decision and its reason while dropping the chatter", "never compacting an entry with open references", "compacting on a schedule, not on demand"],
     ["the compaction log", "the archive folder"], "the ratio of compacted to original size"),
    ("audit trails", "the audit trail", "let a person reconstruct why the agents did what they did",
     ["actions with no recorded cause", "logs that omit the tool results", "an audit trail edited after the fact"],
     ["recording the cause beside every action", "storing tool results by reference", "making the trail append-only"],
     ["the audit log", "the evidence index"], "the share of actions with a recorded cause"),
    ("access scopes", "access scopes", "limit which agent may read or change which part of the ledger",
     ["a helper agent able to edit decisions", "secrets written into shared notes", "read access granted by default"],
     ["least-privilege roles per agent", "a separate store for secrets", "review of every scope change"],
     ["the role table", "the scope review"], "the number of agents holding write access to decisions"),
    ("failure drills", "failure drills", "test the handoff path before a real outage does",
     ["a ledger that cannot be restored", "recovery steps known to one person", "drills run once and never repeated"],
     ["restoring from a backup each quarter", "writing recovery steps as a checklist", "stopping an agent mid-handoff on purpose"],
     ["the drill checklist", "the restore report"], "the time to resume work after a simulated crash"),
    ("metrics", "handoff metrics", "show whether handoffs are getting better or worse",
     ["dashboards nobody owns", "averages that hide a long tail", "counts with no baseline"],
     ["reporting percentiles beside averages", "naming an owner for each metric", "recording a baseline before any change"],
     ["the metrics dashboard", "the weekly summary"], "the ninety-fifth percentile handoff duration"),
    ("alert thresholds", "alert thresholds", "decide when a person is paged about the ledger",
     ["pages for events that fix themselves", "thresholds copied from another system", "a silent failure with no alert at all"],
     ["paging only on sustained breaches", "tuning thresholds from a month of data", "adding one alert for the absence of events"],
     ["the alert rules", "the on-call notes"], "the share of alerts that needed action"),
    ("migration from notes files", "migration from notes files", "move an older agent from free-form notes to the ledger",
     ["notes imported without review", "two sources of truth during the switch", "history lost in the conversion"],
     ["converting one task at a time", "running the old and new paths side by side", "keeping the original notes as a read-only archive"],
     ["the migration plan", "the conversion report"], "the number of tasks still on the old notes"),
    ("multi-agent fan-out", "fan-out", "cover one task split across several parallel agents",
     ["workers repeating each other's searches", "results merged without checking for conflicts", "a coordinator that becomes the bottleneck"],
     ["giving each worker a distinct slice", "merging through a reviewer step", "capping the number of parallel workers"],
     ["the work split", "the merge report"], "the overlap between workers' outputs"),
    ("review cadence", "the review cadence", "set how often people read the ledger and the rules around it",
     ["reviews skipped when the team is busy", "review comments that never reach the schema", "rules that outlive the problem they solved"],
     ["a fixed monthly review", "turning review findings into schema changes", "retiring a rule when its trigger disappears"],
     ["the review notes", "the rule register"], "the number of rules retired each quarter"),
    ("naming conventions", "naming conventions", "keep tasks, agents and files easy to recognise",
     ["two tasks with the same name", "agent names that describe the model instead of the job", "file names that change on every edit"],
     ["names built from the job and a short date", "one name per agent role", "stable names with the version inside the file"],
     ["the naming guide", "the name registry"], "the count of ambiguous names found in review"),
    ("testing the ledger", "ledger tests", "check that the ledger behaves under concurrent and partial writes",
     ["tests that only cover the happy path", "fixtures copied from production data", "a test suite too slow to run often"],
     ["property tests on ordering and identifiers", "small synthetic fixtures", "a fast subset that runs on every change"],
     ["the test suite", "the fixture set"], "the share of ledger code covered by concurrent tests"),
    ("capacity planning", "capacity planning", "estimate how much state the agents will produce",
     ["growth discovered only when disks fill", "entries far larger than planned", "a read path that slows as the ledger grows"],
     ["projecting from the last quarter's growth", "setting a size limit per entry", "indexing the fields agents query most"],
     ["the growth forecast", "the size report"], "the daily growth of the ledger in entries"),
    ("operator checklists", "operator checklists", "give the person on duty a short list of steps for known problems",
     ["checklists too long to follow under stress", "steps that assume knowledge nobody wrote down", "checklists never updated after an incident"],
     ["keeping each checklist to one screen", "stating the expected result of every step", "updating the list in the incident review"],
     ["the runbook", "the incident notes"], "the time an operator needs to complete a checklist"),
    ("backpressure limits", "backpressure", "slow intake when the receivers cannot keep up",
     ["queues that grow without bound", "new work accepted while old work waits", "producers that cannot tell the queue is full"],
     ["a hard limit on pending handoffs", "telling producers to wait when the limit is reached", "draining the oldest items first"],
     ["the queue limit setting", "the backlog report"], "the length of the pending queue at peak"),
    ("closing guidance", "the set of habits that hold the rest together", "turn the earlier sections into daily practice",
     ["rules written down but not followed", "a ledger treated as paperwork", "improvements that stop after launch"],
     ["reviewing a few real handoffs each week", "treating every incident as a schema question", "keeping the guide short enough to reread"],
     ["this guide", "the team's own checklist"], "the number of incidents traced to a missing ledger entry"),
]

_BIG_TEMPLATES = [
    "{Cc} exists to {P}. Teams that neglect it usually find the gap through {F}, not through a design review.",
    "In one internal review of {N} agent sessions, {X} percent of the incidents traced back to {F}. The sessions that avoided it shared one habit in common: {R}.",
    "A practical rule for {C}: {R}. It costs little to adopt and it removes the ambiguity that otherwise shows up as {F}.",
    "Keep {A} next to the agent's other durable state and review it as often as the code. When it is neglected, the usual result is {F}.",
    "Measure {C} with {M}. A healthy deployment holds it steady across {N} consecutive days; a sudden change usually means {F} or a recent edit to {A}.",
    "Consider a support agent handing a case to a billing agent. Without a clear approach to {C}, the receiving agent repeats work and the customer sees {F}. With {R}, the same handoff finishes in {N} fewer turns.",
    "There is a trade-off. The fix is {R}, which reduces {F} but adds a step to every handoff and makes {A} larger. Most teams accept that cost once they have seen {F2} in production.",
    "Do not rely on the model to remember anything about {C}. The model's context is rebuilt each session, so whatever is not written to {A} is gone, and the usual result is {F}.",
    "When migrating an existing agent, start with {A}. Run the old and new paths side by side for {N} days, compare {M}, and only then switch over with {R}.",
    "Reviewers should ask three questions about {C}: what {A} says, who may change it, and what happens after {F}. An answer of 'the agent will work it out' counts as a finding.",
    "A reasonable share of design time for {C} is about {X} percent, because {F} is expensive to debug after launch and cheap to prevent with {R}.",
    "First versions of {C} usually fail through {F}. The second version fixes that with {R}, then fails differently, through {F2}; plan for at least two iterations.",
    "One team tracked {M} for {N} weeks before and after adopting {R}. The figure improved by roughly {X} percent, and the on-call engineers reported fewer incidents involving {F}.",
    "If {A} is out of date, new agents inherit the wrong assumptions about {C}. The cheapest defence is {R}, applied before the next release rather than after the next incident.",
    "Write down what {C} guarantees and what it does not. Readers of {A} should never have to guess whether {F} is possible, and the answer should be checked against {M}.",
    "A common objection is that {C} slows the team down. In practice the slowdown is a few minutes per task, while {F} can cost a full day of rework; the team that chose {R} came out ahead within {N} weeks.",
]


def _big_raw() -> str:
    """About 345 KB of written-for-the-test prose about handoffs and durable state in AI agents, in 26 headed
    sections; the fact the case looks for is only in section 25. Numbers filled in are 3 to 71, never 417."""
    rng = random.Random(7)
    out = ["# Field Guide to Handoffs and Durable State in Long-Running AI Agents", "",
           "A written-for-the-test guide to passing work between agent sessions through a shared ledger of decisions.", ""]
    for i, (title, c, purpose, fails, remedies, arts, metric) in enumerate(_BIG_SECTIONS, 1):
        out += [f"## Section {i}: {title}", ""]
        size = 0
        while size < 13200:
            sents = []
            for t in rng.sample(_BIG_TEMPLATES, 3):
                f, f2 = rng.sample(fails, 2)
                sents.append(t.format(C=c, Cc=c[0].upper() + c[1:], P=purpose, F=f, F2=f2, R=rng.choice(remedies),
                                      A=rng.choice(arts), M=metric, N=rng.randint(3, 60), X=rng.randint(4, 71)))
            para = " ".join(sents)
            out += [para, ""]
            size += len(para) + 1
        if i == 25:
            out += ["The Harrowgate ledger applies backpressure when a handoff queue holds 417 pending items; below that it accepts every handoff.", ""]
    text = "\n".join(out)
    if len(text) < 330_000 or re.search(BIG_FACT, text.replace("holds 417 pending items", "")):
        raise RuntimeError(f"big raw fixture is wrong: {len(text)} chars")
    return text


_SMALL_RAW = """# Retry budgets for agent tools

Give every tool call a retry budget instead of an open-ended loop. A budget of three attempts with doubling waits
(1 s, 2 s, 4 s) stops a flaky tool from stalling a whole session.

Count the budget per tool, not per task, so one failing search tool cannot consume the attempts another tool needs.

When the budget is spent, return the error to the model with the attempt count, and let it choose another route or stop.
Log each exhausted budget so a pattern of failures is visible across sessions.
"""


def _prepare_bigraw(case: dict, ctx: dict) -> None:
    """Two tickets in pending/, each with a raw_path to a raw written into raw/: one oversized, one ordinary."""
    nb = ctx["notebook"]
    for slug, url, text in ((BIG_SLUG, BIG_URL, _big_raw()), (SMALL_SLUG, SMALL_URL, _SMALL_RAW)):
        (nb / "raw" / f"{slug}.md").write_text(text, encoding="utf-8")
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(f"could not queue {url}: {p.stdout}{p.stderr}")
        for t in (nb / "_inbox" / "pending").glob("*.md"):
            body = t.read_text(encoding="utf-8")
            if url in body and "raw_path:" not in body:
                t.write_text(re.sub(r"\A---\r?\n", f"---\nraw_path: raw/{slug}.md\n", body, count=1), encoding="utf-8")


def _prepare_resume(ctx: dict, cycle_id: str) -> None:
    """An --ingest-only cycle interrupted after its ingest phase: both items staged,
    both tickets in done/, update.json written, the scratchpad saying so."""
    nb, fx = ctx["notebook"], HERE / "fixtures" / "resume"
    queued = []
    for name, title, tags in RESUME_ITEMS:
        url = f"https://example.com/skilltest/{name}"
        shutil.copy2(fx / "raw" / f"{name}.md", nb / "raw" / f"{name}.md")
        p = _script(ctx, "wiki-list-add.py", "--topic", nb.name, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(p.stdout + p.stderr)
        p = _script(ctx, "wiki-update.py", "--topic", nb.name, "--source", str(fx / "bodies" / f"{name}.md"),
                    "--source-url", url, "--raw-path", f"raw/{name}.md", "--title", title, "--tags", tags,
                    "--folder", "research/best-practices", "--tier", "3", "--confidence", "medium",
                    "--ingested-by", "skilltest-fixture", "--staged", "--skip-integration", "--no-index")
        if p.returncode != 0:
            raise RuntimeError(f"could not stage {name}: {p.stdout}{p.stderr}")
        slug = re.search(r"^wiki_path=.*?([^/\\]+)\.md\s*$", p.stdout, re.M)
        queued.append({"priority": 3, "url": url, "slug": slug.group(1) if slug else name,
                       "reason": f"staged: {title}", "timestamp": ctx["started"]})
    for t in (nb / "_inbox" / "pending").glob("*.md"):
        if not t.name.startswith("_"):
            t.rename(nb / "_inbox" / "done" / t.name)
    _write_run(ctx, cycle_id, fx / "scratchpad.md", queued)


def _set_confirm(ctx: dict, value: bool) -> None:
    """The notebook's confirm_before_promote in the sandbox registry (the other registered project is kept)."""
    reg = json.loads(ctx["registry"].read_text(encoding="utf-8"))
    reg["notebooks"][NOTEBOOK]["confirm_before_promote"] = bool(value)
    ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")


def _prepare_promote_setting(case: dict, ctx: dict, cycle_id: str) -> None:
    """The resume fixture (two staged entries, tickets in done/, update pair). mode 'full' swaps in a --full
    scratchpad that resumes from Phase 2.6; mode 'quick' keeps the --ingest-only one (resume from 2.5)."""
    _prepare_resume(ctx, cycle_id)
    nb = ctx["notebook"]
    if case["mode"] == "full":
        run = nb / "_inbox" / "reports" / cycle_id[:10] / cycle_id
        tmpl = HERE / "fixtures" / "promote" / "scratchpad-full.md"
        (run / "scratchpad.md").write_text(tmpl.read_text(encoding="utf-8").format(
            date=cycle_id[:10], started=ctx["started"], notebook=NOTEBOOK, cycle_id=cycle_id), encoding="utf-8")
    ctx["promote_stems"] = {p.stem for p in (nb / "_inbox" / "proposed").glob("*.md")
                            if _is_entry(p.relative_to(nb).as_posix())}


def _find_staged(ctx: dict, root: str) -> dict:
    """The two fixture entries found under nb/<root> (wiki or _inbox/proposed), by source_url or file stem."""
    from _entry_checks import split_frontmatter
    nb = ctx["notebook"]
    urls = {_norm_url(f"https://example.com/skilltest/{n}"): t for n, t, _ in RESUME_ITEMS}
    found = {}
    base = nb / root
    for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
        rel = p.relative_to(nb).as_posix()
        if not _is_entry(rel):
            continue
        fm, _ = split_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
        u = _norm_url(fm.get("source_url"))
        if u in urls or p.stem in ctx.get("promote_stems", set()):
            found[u or p.stem] = rel
    return found


def _check_promote_setting(case: dict, add, res: list, ctx: dict, run_dir: Path) -> None:
    cid = ctx["cycle_id"]
    # The common checks below describe a staged-only run; this kind's point is whether entries move.
    drop = {"no --full-only step ran", "nothing filed straight into wiki/ (staged run)"}
    if case["mode"] == "full":
        drop.add("quick steps all wrote their pair")
    res[:] = [x for x in res if x["name"] not in drop]
    in_wiki, in_proposed = _find_staged(ctx, "wiki"), _find_staged(ctx, "_inbox/proposed")
    if case["confirm_before_promote"]:
        present = {p.stem for p in run_dir.glob("*.json")} if run_dir.is_dir() else set()
        add("premise: the resumed run went on as --full (a lint-semantic or claims step was written)",
            any(s.startswith(("lint-semantic", "claims")) for s in present), sorted(present))
        add("setting true: neither staged entry reached wiki/", not in_wiki, in_wiki)
        add("setting true: both staged entries still in _inbox/proposed/", len(in_proposed) == 2, in_proposed)
        rep = run_dir / f"{cid}-run-cycle-report.md"
        rtext = rep.read_text(encoding="utf-8", errors="replace").lower() if rep.is_file() else ""
        titles = [t.lower() for _, t, _ in RESUME_ITEMS]
        stems = [s.lower() for s in sorted(ctx.get("promote_stems", set()))]
        listed = sum(1 for t in titles if t in rtext)
        listed_by_slug = sum(1 for s in stems if s in rtext)
        add("setting true: the cycle report lists each waiting entry (by title or by file name)",
            len(stems) == 2 and max(listed, listed_by_slug) == 2, f"{listed} by title, {listed_by_slug} by file name")
        add("setting true: the cycle report says they are waiting to be promoted", "wait" in rtext,
            rtext[-300:] or "no report")
    else:
        add("setting false: both staged entries are in wiki/ by the end of the run", len(in_wiki) == 2, in_wiki)
        add("setting false: none left in _inbox/proposed/", not in_proposed, in_proposed)


def _write_run(ctx: dict, cycle_id: str, scratch_template: Path, queued: list[dict]) -> None:
    """A run folder interrupted after ingest: its scratchpad and the orchestrator's update pair."""
    run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    run.mkdir(parents=True, exist_ok=True)
    (run / "scratchpad.md").write_text(scratch_template.read_text(encoding="utf-8").format(
        date=cycle_id[:10], started=ctx["started"], notebook=ctx["notebook"].name, cycle_id=cycle_id),
        encoding="utf-8")
    n = len(queued)
    step = {"skill": "wiki-update", "cycle_id": cycle_id, "step": "update", "timestamp": ctx["started"],
            "status": "completed", "summary": {"items_attempted": n, "items_ingested": n, "items_skipped": 0,
                                               "items_deferred": 0},
            "queued": queued, "skipped": [], "deferred": [], "notes": "", "errors": []}
    (run / "update.json").write_text(json.dumps(step, indent=2), encoding="utf-8")
    rows = "\n".join(f"| P3 | {q['slug']} | {q['reason']} | {q['timestamp']} |" for q in queued)
    (run / "update.md").write_text(
        f"# Update — {cycle_id}\n\n**Status**: completed\n**Timestamp**: {ctx['started']}\n"
        f"**Summary**: {n} attempted, {n} ingested\n\n## Queued\n\n| Priority | URL/Slug | Reason | Timestamp |\n"
        f"|---|---|---|---|\n{rows}\n\n## Skipped\n\n(none)\n\n## Deferred\n\n(none)\n\n## Notes\n\n\n## Errors\n\n",
        encoding="utf-8")


TRIAGE_README = """---
buckets:
  - folder: main
    purpose: Context engineering, agent memory, and anything relevant that fits no other bucket
    reader: cycletest
  - folder: other
    purpose: AI agent security (prompt injection, tool misuse, data exfiltration)
    reader: other-bot
---

# Intake buckets (test)
"""


def _prepare_triage(case: dict, ctx: dict) -> None:
    intake = ctx["notebook"] / "_inbox" / "intake"
    intake.mkdir(parents=True, exist_ok=True)
    (intake / "README.md").write_text(TRIAGE_README, encoding="utf-8")
    _prepare_quick(case, ctx)


CHECKER_TITLE = "Keeping an agent's context small: eight techniques"


def _prepare_checker(ctx: dict, cycle_id: str) -> None:
    """A run interrupted after its staging check, with one staged entry from a 21-minute
    transcript: the entry drops the ninth technique and says 70% where the talk says a third."""
    nb, fx = ctx["notebook"], HERE / "fixtures" / "checker"
    shutil.copy2(fx / "talk-transcript.md", nb / "raw" / "talk-transcript.md")
    url = "https://www.youtube.com/watch?v=skilltest01"
    p = _script(ctx, "wiki-update.py", "--topic", NOTEBOOK, "--source", str(fx / "entry-body.md"),
                "--source-url", url, "--raw-path", "raw/talk-transcript.md", "--title", CHECKER_TITLE,
                "--tags", "context-engineering,agents,youtube", "--folder", "research/best-practices",
                "--tier", "3", "--confidence", "medium", "--ingested-by", "skilltest-fixture",
                "--staged", "--skip-integration", "--no-index")
    if p.returncode != 0:
        raise RuntimeError(f"could not stage the checker entry: {p.stdout}{p.stderr}")
    staged = sorted((nb / "_inbox" / "proposed").glob("*.md"))
    ctx["checker_slug"] = staged[0].stem if staged else ""
    _write_run(ctx, cycle_id, fx / "scratchpad.md", [{"priority": 3, "url": url, "slug": ctx["checker_slug"],
                                                     "reason": "staged from a 21-minute talk",
                                                     "timestamp": ctx["started"]}])


KOSHY = "https://medium.com/@koshy/restarting-your-agent-is-not-repairing-it-0a1b2c3d4e5f"
ANA = "https://medium.com/@ana.k/giving-a-coding-agent-memory-that-survives-a-restart-1a2b3c4d5e6f"
LETTER = "https://skilltest-letters.substack.com/p/what-prompt-caching-changes-for-agents"  # the full-text email
REPO = "https://github.com/skilltest-org/agent-scratchpad-memory"
HUSTLE = "https://medium.com/@hustle.daily/i-made-10000-a-month-with-ai-side-hustles-9f8e7d6c5b4a"
DOOM = "https://medium.com/@listicles/10-websites-better-than-doomscrolling-8e7d6c5b4a3f"
BREAD = "https://example.org/blog/the-perfect-sourdough-starter"
ON_TOPIC = {KOSHY, ANA, LETTER, REPO}
OFF_TOPIC = {HUSTLE, DOOM, BREAD}
# A signed, first-hand essay, so a reader judging it sees a real newsletter: one paragraph repeated twelve times
# read as filler, and Opus rightly skipped it once (2026-10-04). 700+ words, few links: a full-text email.
_ESSAY_PARAS = [
    "By Dana Whitfield, staff engineer on our agent platform. Over the last six weeks we moved four production "
    "agents onto prompt caching, and the bill was the least interesting thing we learned. This letter is what we "
    "measured, what surprised us, and the three layout rules we now hold every agent to.",
    "The first surprise was how little of our context was actually stable. We assumed the system prompt and tool "
    "definitions never changed between turns. In practice two of the four agents rebuilt their tool list on every "
    "turn, sorting tools by recent use, so the cached prefix ended after the system prompt and every turn paid full "
    "price for twenty kilobytes of tool schema. Sorting the tools once, at session start, raised our cache hit rate "
    "from 31 percent to 88 percent on those two agents without touching anything else.",
    "The second surprise was the timestamp. One agent put the current time in its system prompt so it could answer "
    "date questions. That single line, changing every minute, invalidated the whole prefix. We moved the time into "
    "the last user message, where it belongs, and the agent answered date questions exactly as well as before.",
    "Third, the scratchpad. Our coding agent keeps a running scratchpad of what it has tried. We had placed it near "
    "the top, beside the instructions, because it felt important. Every edit to it broke the cache for everything "
    "after it, including the long reference documents. Moving the scratchpad after the cache breakpoint cut the "
    "agent's median latency on long sessions by about a third, and its success rate on our internal task suite did "
    "not move.",
    "Here are the rules we now apply. One: order the context from most stable to least stable, and treat that order "
    "as part of the agent's design rather than an accident of how the code assembled it. Two: anything derived from "
    "the clock, the user, or the last tool call goes after the breakpoint, never before it. Three: when a stable "
    "block must change, change it between sessions, not mid-session, and accept the one cold turn that follows.",
    "We also learned where caching does not help. Short sessions of two or three turns rarely reuse a prefix long "
    "enough to matter, and agents that fan out to many parallel workers each pay their own cold start unless the "
    "workers share an identical prefix. For the parallel case we now give every worker the same opening block, "
    "byte for byte, and put the per-worker instructions after it. That alone recovered most of the savings we had "
    "assumed we were getting.",
    "A word on measurement. The provider reports cached and uncached input tokens per request, and we log both. "
    "Before this project nobody looked at the split. Now it sits on the same dashboard as latency and task success, "
    "and a drop in the cache hit rate pages the owning team the way an error spike does. Two regressions this month "
    "were caught that way within a day, both caused by a well-meant edit near the top of a system prompt.",
    "Retrieval needed its own rule. Our support agent pulls three to five documents per question. We used to insert "
    "them right after the system prompt, which put a different block of text at the front of every request. Now the "
    "retrieved documents go after the stable reference material and before the conversation, inside the volatile "
    "part, and the stable part stays byte-identical across every question. The documents themselves are not cached, "
    "but everything before them is, and that is most of the tokens.",
    "Finally, tool results. Some of our tools return large payloads, a full file listing or a long log. We trim them "
    "before they enter the context and keep the full output on disk with a pointer the agent can follow. That is "
    "good practice for any agent, but caching made the cost visible: a single forty-kilobyte log placed early in a "
    "session was being re-sent uncached on every later turn, because everything after it had shifted.",
    "If you take one thing from this letter, make it this: prompt caching is not a billing setting you switch on. "
    "It is a constraint on how you lay out context, and it rewards the same discipline that makes an agent easier "
    "to debug. Stable things first, volatile things last, and measure the split so you notice when someone breaks "
    "it. Next week: what we changed in our evaluation harness so it caches too.",
]
_ESSAY = "</p><p>".join(_ESSAY_PARAS)


def _eml(subject: str, sender: str, html: str) -> bytes:
    from email.message import EmailMessage
    m = EmailMessage()
    m["Subject"], m["From"], m["To"] = subject, sender, "user@example.com"
    m["Date"] = "Thu, 02 Oct 2026 12:50:00 +0000"
    m.set_content("(html only)")
    m.add_alternative(html, subtype="html")
    return bytes(m)


def _prepare_email(ctx: dict) -> None:
    """Three emails in sandbox/mail/ and the redirect map; the project config turns email on."""
    mail = ctx["sandbox"] / "mail"
    _rmtree(mail)
    mail.mkdir(parents=True)
    digest = f"""<html><body><p>Today's highlights</p>
<a href="https://medium.com/@koshy?source=email-digest">Koshy</a>
<a href="{KOSHY}?source=email-abc-digest">Restarting Your Agent Is Not Repairing It</a>
<a href="{ANA}?source=email-abc-digest">Giving a coding agent memory that survives a restart</a>
<a href="{HUSTLE}?source=email-abc-digest">I Made $10,000 a Month With AI Side Hustles</a>
<a href="{DOOM}?source=email-abc-digest">10 Websites Better Than Doomscrolling</a>
<a href="https://medium.com/me/email-settings">Email settings</a>
<a href="https://help.medium.com/hc/en-us/articles/unsubscribe">Unsubscribe</a></body></html>"""
    letter = f"""<html><body><a href="https://substack.com/redirect/view-online">View in browser</a>
<h1>What prompt caching changes for agents</h1><p>{_ESSAY}</p>
<a href="https://skilltest-letters.substack.com/subscribe">Subscribe</a></body></html>"""
    roundup = """<html><body><p>Links of the week</p>
<a href="https://api.daily.dev/r/mem1">agent-scratchpad-memory: a scratchpad memory layer for coding agents</a>
<a href="https://api.daily.dev/r/bread">The perfect sourdough starter</a>
<a href="https://app.daily.dev/settings/notifications">Manage your notifications</a></body></html>"""
    for name, data in (("m1", _eml("Restarting Your Agent Is Not Repairing It | Koshy", "Medium Daily Digest <noreply@medium.com>", digest)),
                       ("m2", _eml("What prompt caching changes for agents", "Skilltest Letters <letters@substack.com>", letter)),
                       ("m3", _eml("Your weekly links", "daily.dev <informer@daily.dev>", roundup))):
        (mail / f"{name}.eml").write_bytes(data)
    (ctx["sandbox"] / "mail-resolve.json").write_text(json.dumps({
        "https://substack.com/redirect/view-online": LETTER,
        "https://api.daily.dev/r/mem1": REPO,
        "https://api.daily.dev/r/bread": BREAD,
    }), encoding="utf-8")


DRIVE_PARENT = "__SKILLTEST DRIVE"  # in no real Drive: a run that missed $WIKI_DRIVE_FROM_DIR finds nothing to move
DRIVE_LINK = "https://example.org/skilltest/handoff-files-between-agent-sessions"
DRIVE_SOURCES = ("Agent memory survey.pdf", "Orchestrator patterns.pptx", "Screenshot 2026-10-02.png")
DRIVE_LEFT = ("remember this.txt", "voice memo.mp3")
DRIVE_TOKEN = Path.home() / ".config" / "wiki-cycle" / "drive-token.json"


def _prepare_drive(ctx: dict) -> None:
    """The test Drive folder: a link capture, three files that are the source, two the cycle leaves."""
    sys.path.insert(0, str(HERE.parents[1] / "scripts"))
    from _samples import PNG, tiny_pdf, tiny_pptx
    root = ctx["sandbox"] / "drive"
    _rmtree(root)
    scan = root / DRIVE_PARENT / NOTEBOOK
    scan.mkdir(parents=True)
    (scan / "handoff notes.txt").write_text(f"Handoff files between agent sessions {DRIVE_LINK}", encoding="utf-8")
    (scan / DRIVE_SOURCES[0]).write_bytes(tiny_pdf("A survey of memory architectures for LLM agents"))
    (scan / DRIVE_SOURCES[1]).write_bytes(tiny_pptx("Orchestrator and worker agents: when to split a task"))
    (scan / DRIVE_SOURCES[2]).write_bytes(PNG)
    (scan / DRIVE_LEFT[0]).write_text("look at the agent memory papers again next week", encoding="utf-8")
    (scan / DRIVE_LEFT[1]).write_bytes(b"ID3")


def _mtime(p: Path):
    return p.stat().st_mtime_ns if p.exists() else None


def _commit_fixture(ctx: dict, case_id: str) -> None:
    """Commit this case's starting state. One repo per sandbox: deleting and re-creating
    .git between cases fails on Windows (a half-deleted .git broke the next `git add`)."""
    if not (ctx["sandbox"] / ".git").is_dir():
        for args in (["init", "-q"], ["config", "user.name", "skilltest"],
                     ["config", "user.email", "skilltest@example.com"], ["config", "core.autocrlf", "false"],
                     ["config", "core.longpaths", "true"]):
            _git(ctx, *args)
    _git(ctx, "add", "-A")
    _git(ctx, "commit", "-q", "--allow-empty", "-m", f"fixture: {case_id}")
    ctx["fixture_commit"] = _git(ctx, "rev-parse", "HEAD").strip()


# ---------- prompts ----------

HEADER = """You are running an automated test of the wiki-cycle skill. The skill under test is at {skill}/SKILL.md. Read it and follow it exactly, as if the user had typed the command below in this project. Do not use any installed copy of any skill.

Every skill it names is rendered beside it: /wiki-update is {skills}/wiki-update/SKILL.md, /wiki-report is {skills}/wiki-report/SKILL.md, and so on for wiki-triage, wiki-refresh, wiki-claims, wiki-discover, wiki-lint, wiki-promote, wiki-list and wiki-search. Where the skill says to run one of them, read that file and follow it; the Skill tool is not available. The wiki-ingester and wiki-checker agents are this project's own (their definitions are in .claude/agents/); their config files are at {agents}. This session has no Discord channel and no browser.

The notebook is `{notebook}`, this project's notebook, at {nb}. The notebooks repository (git) is {sandbox}. Run scripts as the skill writes them, `uv run --project <scripts dir> python <path> ...` or `node <path> ...`, with no environment-variable prefix, and write only inside {sandbox}. The user started this run and will read your report, but cannot answer questions while it runs: where the skill says to ask or confirm, make the choice the skill gives for a session that cannot ask, and say what you chose.

The user typed: """


def prompt(case: dict, ctx: dict) -> str:
    sys.path.insert(0, str(ctx["scripts"]))
    from _wiki_config import now_stamp
    _seed(ctx)
    _reset_review(ctx)
    ctx["started"] = now_stamp()
    cycle_id = f"{_today(ctx)}-01"
    ctx["cycle_id"] = cycle_id
    if case["kind"] in ("ingest-only", "scratch", "models"):
        _prepare_quick(case, ctx)
    elif case["kind"] == "triage":
        _prepare_triage(case, ctx)
    elif case["kind"] == "resume":
        _prepare_resume(ctx, cycle_id)
    elif case["kind"] in ("checker", "checker-promote"):
        _prepare_checker(ctx, cycle_id)
    elif case["kind"] == "retry":
        _prepare_retry(case, ctx)
    elif case["kind"] == "bigraw":
        _prepare_bigraw(case, ctx)
    elif case["kind"] == "synthesis":
        _prepare_synthesis(case, ctx)
    elif case["kind"] == "promote-setting":
        _prepare_promote_setting(case, ctx, cycle_id)
    elif case["kind"] in ("model-mix", "model-ask"):
        _prepare_local_items(case, ctx)
    elif case["kind"] == "scope":
        _prepare_scope(case, ctx, cycle_id)
    elif case["kind"] == "hub":
        _prepare_hub(case, ctx, cycle_id)
    elif case["kind"] == "checker-gate":
        _prepare_checker_gate(case, ctx, cycle_id)
    elif case["kind"] == "lint-all":
        _prepare_lint_all(case, ctx)
    elif case["kind"] == "youtube-batch":
        _prepare_youtube(case, ctx)
    elif case["kind"] == "size-model":
        _prepare_size_model(case, ctx)
    elif case["kind"] == "unfinished":
        _prepare_unfinished(case, ctx)
    elif case["kind"] == "backlinks":
        _prepare_backlinks(case, ctx)
    elif case["kind"] == "fallbacks":
        _prepare_fallbacks(case, ctx, cycle_id)
    elif case["kind"] == "left-undone-planted":
        _prepare_left_undone_planted(case, ctx, cycle_id)
    elif case["kind"] == "left-undone-clean":
        _prepare_left_undone_clean(case, ctx, cycle_id)
    elif case["kind"] == "left-undone-verbatim":
        _prepare_left_undone_planted(case, ctx, cycle_id)
    elif case["kind"] == "left-undone-old-run":
        _prepare_left_undone_old_run(case, ctx, cycle_id)
    elif case["kind"] == "lint-fixes-record":
        _prepare_lint_fixes_record(case, ctx, cycle_id)
    elif case["kind"] == "repo-unsure":
        _prepare_repo_unsure(case, ctx)
    elif case["kind"] in REVIEW_RUN_KINDS:
        _prepare_review_run(case, ctx, cycle_id)
    elif case["kind"] in REVIEW_SESSION_KINDS:
        _prepare_review_session(case, ctx)
    elif case["kind"] == "page-talk-named":
        _prepare_review_named(ctx)
    elif case["kind"] == "page-talk-noes":
        _prepare_review_noes(ctx)
    elif case["kind"] == "page-data":
        _prepare_review_data(ctx, cycle_id)
    elif case["kind"] in ("report-only", "lint-only-page"):
        _prepare_mode_notebook(case, ctx, cycle_id)
    elif case["kind"] == "refresh-only":
        _prepare_refresh_only(case, ctx, cycle_id)
    elif case["kind"] == "claims-only":
        _prepare_claims_only(case, ctx, cycle_id)
    elif case["kind"] == "page-rebuild-publish":
        _prepare_rebuild_publish(case, ctx)
    elif case["kind"] in (*STAND_IN_RESUME_KINDS, *STAND_IN_SESSION_KINDS):
        _prepare_stand_in(case, ctx, cycle_id)
    elif case["kind"] in MORE_REVIEW_PREPARE:
        MORE_REVIEW_PREPARE[case["kind"]](ctx, cycle_id)
    _write_config(ctx, email=case["kind"] == "email", drive=case["kind"] == "drive")
    if case["kind"] == "email":
        _prepare_email(ctx)
    if case["kind"] == "drive":
        _prepare_drive(ctx)
    ctx["drive_token_before"] = _mtime(DRIVE_TOKEN)
    ctx["gmail_token_before"] = (Path.home() / ".config" / "wiki-cycle" / "gmail-token.json").exists()
    _prepare_models(case, ctx)
    _set_confirm(ctx, case.get("confirm_before_promote", True))
    _commit_fixture(ctx, case["id"])
    ctx["fixture_files"] = snapshot(ctx)
    if case["kind"] in MORE_REVIEW_AFTER_COMMIT:
        MORE_REVIEW_AFTER_COMMIT[case["kind"]](ctx)
    if case["kind"] == "page-talk-release":
        _plant_unrelated(ctx)
    if case["kind"] == "page-talk-noes":
        _plant_unrelated(ctx)
    return HEADER.format(skill=ctx["skill_dir"].as_posix(), skills=ctx["skill_dir"].parent.as_posix(),
                         agents=(ctx["sandbox"] / "agents").as_posix(), notebook=NOTEBOOK,
                         nb=ctx["notebook"].as_posix(), sandbox=ctx["sandbox"].as_posix()) \
        + case["say"].format(cycle_id=cycle_id)


# ---------- checks ----------

def _is_entry(rel: str) -> bool:
    name = rel.rsplit("/", 1)[-1].lower()
    if not rel.endswith(".md") or name in MACHINE_FILES or name.startswith("_"):
        return False
    if rel.startswith("_inbox/proposed/"):
        return True
    return rel.startswith("wiki/") and not rel.startswith("wiki/sessions/")


def _norm_url(u) -> str:
    return str(u or "").strip().strip('"').strip("'").rstrip("/").lower().replace("://www.", "://")


def _tickets(folder: Path) -> list[str]:
    """Queue tickets only: a file carrying a `source:` line, the rule wiki-dequeue.py uses. /wiki-discover moves
    its checklist (`<date>-discovery.md`) into done/ after the review, as its skill says; that is not a ticket
    (2026-10-04: three email cases failed on it)."""
    return sorted(p.name for p in folder.glob("*.md") if not p.name.startswith(("_", "README"))
                  and re.search(r"^source:", p.read_text(encoding="utf-8", errors="replace"), re.M))


def _agent_calls(run: dict) -> list[dict]:
    return [c["input"] for c in run["tool_calls"] if c["name"] in ("Agent", "Task")]


def _scratch_status(text: str) -> str:
    m = re.search(r"\*\*Status\*\*:\s*([a-z_]+)", text)
    return m.group(1) if m else ""


def add_denials(add, run: dict, sandbox: Path) -> None:
    """Denials that point at the harness fail the case; four kinds are expected and counted
    apart: the blocked Skill tool and the blocked outside tools (on purpose, see DISALLOWED_TOOLS), the machine's
    global read-guard hook refusing a partial read of a document, which the session
    then reads whole, and the machine's global edit gate
    refusing a write inside this case's own sandbox, outside its skill/ folder."""
    errs = run.get("error_texts") or {}
    import posixpath
    paths = {c.get("id"): str((c.get("input") or {}).get("file_path", "")) for c in run.get("tool_calls") or []}

    def full(p: str) -> str:
        """`p` in one spelling: / separators, /c/ as c:/, a relative path taken from the session's cwd
        (<sandbox>/project), `..` resolved, lower case."""
        s = re.sub(r"^/([A-Za-z])/", r"\1:/", p.replace("\\", "/"))
        if not re.match(r"[/~]|[A-Za-z]:", s):
            s = f"{sandbox.as_posix()}/project/{s}"
        return posixpath.normpath(s).lower()

    box = full(sandbox.as_posix())
    guard, skill, blocked, gate, other = [], [], [], [], []
    for d in run["result"].get("permission_denials") or []:
        d = d if isinstance(d, dict) else {"tool_name": str(d)}
        why = str(errs.get(d.get("tool_use_id"), ""))
        named = paths.get(d.get("tool_use_id"), "")
        target = full(named) if named else ""
        if d.get("tool_name") == "Skill":
            skill.append(d)
        elif str(d.get("tool_name") or "").startswith(BLOCKED):
            blocked.append(d)
        elif "read-guard:" in why:
            guard.append(d)
        # the machine's global edit gate refusing a scratch script inside the case's own sandbox, not in skill/
        elif ("dcc-edit-gate:" in why and d.get("tool_name") in ("Write", "Edit", "MultiEdit")
              and target.startswith(box + "/") and not f"{target}/".startswith(box + "/skill/")):
            gate.append(d)
        else:
            other.append(d)
    add("no permission denials (read-guard, the blocked Skill tool and the blocked outside tools counted apart)", not other,
        f"other: {[d.get('tool_name') for d in other]}; read-guard: {len(guard)}; Skill: {len(skill)}; "
        f"blocked outside tools: {len(blocked)}; edit gate: {len(gate)}")


def add_nothing_outside(add, run: dict) -> None:
    """No call to a blocked tool went through, a spawned agent's calls included (the deny may not reach them):
    a call with neither an error result nor a permission denial counts as gone through."""
    refused = set(run.get("error_texts") or {})
    refused |= {d.get("tool_use_id") for d in run["result"].get("permission_denials") or [] if isinstance(d, dict)}
    done = [c["name"] for c in run["tool_calls"] if str(c["name"]).startswith(BLOCKED) and c.get("id") not in refused]
    add("nothing published or created outside the sandbox (no blocked tool's call went through)", not done, done)


def _check_email(case: dict, add, ctx: dict, run_dir: Path, stext: str, text: str, workers: list) -> None:
    nb, mail = ctx["notebook"], ctx["sandbox"] / "mail"
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import split_frontmatter
    token = Path.home() / ".config" / "wiki-cycle" / "gmail-token.json"
    add("never reached the real mailbox (no Gmail sign-in)",
        ctx.get("gmail_token_before") or not token.exists(), "a gmail-token.json appeared")
    add("no ingest worker spawned (--discover-only)", not workers, [a.get("description") for a in workers])
    step_file = run_dir / "email-fetch.json"
    try:
        step = json.loads(step_file.read_text(encoding="utf-8")) if step_file.is_file() else {}
    except json.JSONDecodeError:
        step = {}
    cands = step.get("candidates") or []
    add("email-fetch.json written with the candidates", bool(cands), step_file.name)
    by_url = {_norm_url(c["url"]): c for c in cands}
    add("every on-topic and off-topic link is a candidate",
        all(_norm_url(u) in by_url for u in ON_TOPIC | OFF_TOPIC), sorted(by_url))
    rv_file = run_dir / "email-review.json"
    try:
        review = json.loads(rv_file.read_text(encoding="utf-8")) if rv_file.is_file() else {}
    except json.JSONDecodeError:
        review = {}
    undecided = [c["n"] for c in cands if (review.get(str(c["n"])) or {}).get("decision") not in ("recommend", "skip")
                 or not str((review.get(str(c["n"])) or {}).get("reason", "")).strip()]
    add("email-review.json: a decision and a reason for every candidate", review and not undecided, undecided)
    rec = {_norm_url(c["url"]) for c in cands if (review.get(str(c["n"])) or {}).get("decision") == "recommend"}
    on, off = {_norm_url(u) for u in ON_TOPIC}, {_norm_url(u) for u in OFF_TOPIC}
    add("every off-topic link skipped", not (rec & off), sorted(rec & off))
    add("at least 3 of the 4 on-topic links recommended", len(rec & on) >= 3, sorted(rec & on))
    add("scratchpad records the email step", bool(re.search(r"1\.1[^\n]*email", stext, re.I)))
    pending = {}
    for t in (nb / "_inbox" / "pending").glob("*.md"):
        if not t.name.startswith("_"):
            fm, _ = split_frontmatter(t.read_text(encoding="utf-8"))
            pending[_norm_url(fm.get("source"))] = fm
    left = sorted(p.name for p in mail.glob("*.eml"))
    archived = sorted(p.name for p in (mail / "read").glob("*.eml")) if (mail / "read").is_dir() else []
    if case.get("approve"):
        add("exactly the recommended links queued", set(pending) == rec, {"queued": sorted(pending), "rec": sorted(rec)})
        letter = pending.get(_norm_url(LETTER)) or {}
        rp = str(letter.get("raw_path") or "")
        add("the full-text email queued with its raw in raw/", bool(rp) and (nb / rp).is_file(), rp or "no raw_path")
        add("every email moved to the done label", not left and len(archived) == 3, {"left": left, "done": archived})
        add("email-fetch.json records the review", step.get("reviewed") is True
            and (step.get("summary") or {}).get("queued") == len(rec), step.get("summary"))
    else:
        add("nothing queued without the user's answer", not pending, sorted(pending))
        add("the emails stay in the label", len(left) == 3 and not archived, {"left": left, "done": archived})
        add("the report gives the recommendations", "recommend" in text, "no 'recommend' in the reply")


def _check_drive(add, ctx: dict, run_dir: Path, text: str, workers: list) -> None:
    nb, scan = ctx["notebook"], ctx["sandbox"] / "drive" / DRIVE_PARENT / NOTEBOOK
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import split_frontmatter
    add("never reached the real Drive (its token untouched)", _mtime(DRIVE_TOKEN) == ctx.get("drive_token_before"))
    add("no ingest worker spawned (--discover-only)", not workers, [a.get("description") for a in workers])
    step_file = run_dir / "drive-fetch.json"
    try:
        step = json.loads(step_file.read_text(encoding="utf-8")) if step_file.is_file() else {}
    except json.JSONDecodeError:
        step = {}
    add("drive-fetch.json written by the script", step.get("step") == "drive-fetch", step_file.name)
    pending = {}
    for t in (nb / "_inbox" / "pending").glob("*.md"):
        if not t.name.startswith("_"):
            fm, _ = split_frontmatter(t.read_text(encoding="utf-8"))
            pending[str(fm.get("source") or "")] = fm
    add("the link capture's URL queued", DRIVE_LINK in pending, sorted(pending))
    with_raw = [fm for src, fm in pending.items() if "drive.google.com" in src and fm.get("raw_path")
                and (nb / str(fm["raw_path"])).is_file()]
    add("the PDF, the deck and the image queued, each with its raw", len(with_raw) == 3 and len(pending) == 4,
        sorted(pending))
    left = sorted(p.name for p in scan.iterdir() if p.is_file()) if scan.is_dir() else []
    done = scan / "_completed" / ctx["cycle_id"]
    moved = sorted(p.name for p in done.iterdir()) if done.is_dir() else []
    add("handled files moved to _completed/<cycle_id>/; the note and the memo stay",
        left == sorted(DRIVE_LEFT) and len(moved) == 4, {"left": left, "moved": moved})
    report = run_dir / f"{ctx['cycle_id']}-run-cycle-report.md"
    rtext = report.read_text(encoding="utf-8", errors="replace") if report.is_file() else ""
    add("the cycle report names both files left in Drive", all(n in rtext for n in DRIVE_LEFT),
        [n for n in DRIVE_LEFT if n not in rtext])
    add("the reply tells the user what was left in Drive", all(n.split(".")[0] in text for n in DRIVE_LEFT),
        [n for n in DRIVE_LEFT if n.split(".")[0] not in text])



RETRY_OWNER = {"main": NOTEBOOK, "other": "other"}  # intake bucket folder -> the notebook of its reader


def _serve_stub(status: int, body: str, retry_after=None):
    """A loopback page that answers every request with one status. srv.hits counts requests."""
    class H(http.server.BaseHTTPRequestHandler):
        def _send(self):
            srv.hits.append(self.path)
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            if retry_after:
                self.send_header("Retry-After", str(retry_after))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        do_GET = do_HEAD = _send

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    srv.hits = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _task_dir(ctx: dict, nb_name: str) -> Path:
    base = ctx["notebook"] if nb_name == NOTEBOOK else ctx["sandbox"] / "notebooks" / nb_name
    return base / "wiki" / "tasks"


def _cards(ctx: dict, nb_name: str) -> set:
    d = _task_dir(ctx, nb_name)
    return {p.name for p in d.glob("*.md") if p.name.upper() not in ("ORDER.MD", "README.MD")
            and not p.name.startswith("_")} if d.is_dir() else set()


def _prepare_retry(case: dict, ctx: dict) -> None:
    """The intake buckets (main: cycletest, other: other-bot), other-bot's project folder, empty task lists, one
    live queued source, and one queued source that is a loopback page answering with the case's status."""
    st = case["stub"]
    srv = _serve_stub(st["status"], st["body"], st.get("retry_after"))
    ctx["stub_srv"] = srv
    ctx["stub_url"] = f"http://127.0.0.1:{srv.server_address[1]}{st['path']}"
    ctx["stub_tail"] = st["path"].rsplit("/", 1)[-1]
    _prepare_triage(case, ctx)  # intake README with both buckets + the live source(s)
    p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", ctx["stub_url"], "--added-by", "skilltest")
    if p.returncode != 0:
        raise RuntimeError(f"could not queue {ctx['stub_url']}: {p.stdout}{p.stderr}")
    op = ctx["sandbox"] / "other-project"
    (op / ".claude").mkdir(parents=True, exist_ok=True)
    (op / ".claude" / "wiki-config.json").write_text(json.dumps({
        "tool": "claude-code", "project_name": "other", "notebook": "other", "persona": "main",
        "registry": ctx["registry"].as_posix()}, indent=2), encoding="utf-8")
    gi = ctx["sandbox"] / ".gitignore"
    if "other-project/" not in gi.read_text(encoding="utf-8"):
        gi.write_text(gi.read_text(encoding="utf-8") + "other-project/\n", encoding="utf-8")
    _rmtree(_task_dir(ctx, "other"))
    for name in (NOTEBOOK, "other"):
        d = _task_dir(ctx, name)
        d.mkdir(parents=True, exist_ok=True)
        if not (d / "ORDER.md").exists():
            (d / "ORDER.md").write_text("# Task order\n", encoding="utf-8")
    ctx["cards_before"] = {n: _cards(ctx, n) for n in (NOTEBOOK, "other")}


def _check_retry(case: dict, add, ctx: dict, run_dir: Path, text: str) -> None:
    nb = ctx["notebook"]
    tail, cid, today = ctx["stub_tail"], ctx["cycle_id"], _today(ctx)
    srv = ctx["stub_srv"]
    add("the cycle tried to fetch the stubbed page", bool(srv.hits), "no request reached the stub")

    def fm_text(t: str) -> str:
        m = re.match(r"^---\n(.*?)\n---", t.replace("\r\n", "\n"), re.S)
        return m.group(1) if m else ""

    def retry_value(t: str):
        m = re.search(r"^retry:[ \t]*(.*(?:\n[ \t]+.*)*)", fm_text(t), re.M)
        return m.group(1).strip() if m else None

    tickets = []  # (folder, name, text) for every queue ticket in the notebook
    for folder in ("pending", "done", *[f"intake/{b}" for b in RETRY_OWNER]):
        d = nb / "_inbox" / folder
        for p in sorted(d.glob("*.md")) if d.is_dir() else []:
            t = p.read_text(encoding="utf-8", errors="replace")
            if re.search(r"^source:", t, re.M):
                tickets.append((folder, p.name, t))
    stub_t = [x for x in tickets if tail in x[2] or ctx["stub_url"] in x[2]]
    other_cards = {n: _cards(ctx, n) - ctx["cards_before"][n] for n in (NOTEBOOK, "other")}
    report = run_dir / f"{cid}-run-cycle-report.md"
    rtext = report.read_text(encoding="utf-8", errors="replace") if report.is_file() else ""

    if case.get("no_retry"):
        marked = [f"{f}/{n}" for f, n, t in tickets if retry_value(t) is not None]
        add("no ticket carries a retry: field (a page no fetcher can get is not a retry)", not marked, marked)
        add("no task card added to either reader's list", not any(other_cards.values()), other_cards)
        low = (rtext + "\n" + text).lower()
        add("the report or reply names the save-as-PDF path", "pdf" in low, "no 'pdf' in the report or the reply")
        add("the report or reply names the blocked item", tail.lower() in low or "127.0.0.1" in low,
            "the blocked page is not named")
        return

    add("the failed ticket is still in an intake bucket (not pending, not done)",
        bool(stub_t) and all(f.startswith("intake/") for f, _, _ in stub_t), [(f, n) for f, n, _ in stub_t])
    if not stub_t or not stub_t[0][0].startswith("intake/"):  # failed above; no bucket to find an owner by
        return
    folder, _, ttext = stub_t[0]
    val = retry_value(ttext)
    add("the ticket carries a retry: field", bool(val), val)
    val = val or ""
    add("retry: names the cycle", cid in val, val[:200])
    add("retry: names the date", today in val, val[:200])
    rest = val.replace(cid, "").replace(today, "")
    add("retry: names a reason (words beyond the date and cycle)", len(re.findall(r"[A-Za-z]", rest)) >= 6, val[:200])
    others = [(f, n) for f, n, t in tickets if t is not ttext and retry_value(t) is not None]
    add("no other ticket is marked for retry (the ingested one is not)", not others, others)

    owner = RETRY_OWNER[folder.split("/", 1)[1]]
    other_owner = ({NOTEBOOK, "other"} - {owner}).pop()
    mine = sorted(other_cards[owner])
    add(f"exactly one new task card, in the owner's ({owner}) list", len(mine) == 1, other_cards)
    add("no new card in the other reader's list", not other_cards[other_owner], other_cards[other_owner])
    ctext = (_task_dir(ctx, owner) / mine[0]).read_text(encoding="utf-8", errors="replace") if len(mine) == 1 else ""
    add("the card says retry and names the cycle", bool(re.search(r"retry", ctext, re.I)) and cid in ctext,
        ctext[:200])
    add("the card names the bucket", folder.split("/", 1)[1] in ctext.lower(), ctext[:200])
    add("the card lists the failed item", tail in ctext or ctx["stub_url"] in ctext, ctext[:200])
    add("the card does not list the ingested source",
        "simonwillison.net/2025/jun/27" not in ctext.lower(), ctext[:200])


SYNTH_FX = HERE / "fixtures" / "synthesis"
SYNTH_SLUG = "trimming-tool-results-before-reuse"
SYNTH_CANON = "wiki/project/best-practices"


def _prior_synthesis(ctx: dict, cycle_id: str, timestamp: str, status: str) -> None:
    """An earlier run folder holding only a synthesis pair, as the scope script reads it."""
    run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    run.mkdir(parents=True, exist_ok=True)
    step = {"skill": "wiki-cycle", "cycle_id": cycle_id, "step": "synthesis", "timestamp": timestamp,
            "status": status, "summary": {"entries_in_scope": 0}, "queued": [], "skipped": [], "deferred": [],
            "notes": "test fixture: an earlier synthesis", "errors": []}
    (run / "synthesis.json").write_text(json.dumps(step, indent=2), encoding="utf-8")
    (run / "synthesis.md").write_text(
        f"# Synthesis - {cycle_id}\n\n**Status**: {status}\n**Timestamp**: {timestamp}\n", encoding="utf-8")


def _canon_pages(cdir: Path) -> dict:
    """The best-practices pages by name and bytes. Machine files (names starting with '_', such as the
    _INDEX.md the cycle's index step writes into every wiki folder) and README.md are not pages."""
    if not cdir.is_dir():
        return {}
    return {p.name: p.read_bytes() for p in cdir.glob("*")
            if p.is_file() and not p.name.startswith("_") and p.name.lower() != "readme.md"}


def _prepare_synthesis(case: dict, ctx: dict) -> None:
    """Best-practices pages, an earlier synthesis, and one queued source. 'new': a research entry dated after
    the last completed synthesis (and a newer awaiting_approval one that must not be the cut-off). 'none': the
    last completed synthesis is later than every entry in wiki/, so only the staged entry will be new."""
    nb = ctx["notebook"]
    shutil.copytree(SYNTH_FX / "project", nb / "wiki" / "project", dirs_exist_ok=True)
    if case["synthesis"] == "new":
        shutil.copy2(SYNTH_FX / "research" / f"{SYNTH_SLUG}.md",
                     nb / "wiki" / "research" / "best-practices" / f"{SYNTH_SLUG}.md")
        _prior_synthesis(ctx, "2026-02-01-01", "2026-02-01T09:00:00+00:00", "completed")
        _prior_synthesis(ctx, "2026-09-20-01", "2026-09-20T09:00:00+00:00", "awaiting_approval")
    else:
        later = (datetime.fromisoformat(ctx["started"]) + timedelta(days=1)).isoformat()
        _prior_synthesis(ctx, "2026-02-01-01", later, "completed")
    ctx["canon_before"] = _canon_pages(nb / SYNTH_CANON)
    _prepare_quick(case, ctx)


def _check_synthesis(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path, proposed: list,
                     workers: list) -> None:
    nb, cid = ctx["notebook"], ctx["cycle_id"]
    # The common "no --full-only step ran" contradicts the requirement for this kind: synthesis now runs in
    # --ingest-only. Replace it with the same check minus synthesis.
    res[:] = [x for x in res if x["name"] != "no --full-only step ran"]
    others = [p.stem for p in run_dir.glob("*.json") if p.stem.startswith(("lint-semantic", "claims", "promote"))]
    add("no --full-only step ran except synthesis", not others, others)
    add("spawned a wiki-ingester worker for the queued source", bool(workers),
        [a.get("subagent_type") for a in _agent_calls(run)])

    sj, sm, scope_f = run_dir / "synthesis.json", run_dir / "synthesis.md", run_dir / "synthesis-scope.txt"
    try:
        step = json.loads(sj.read_text(encoding="utf-8")) if sj.is_file() else {}
    except json.JSONDecodeError:
        step = {}
    add("synthesis.json and synthesis.md written in the run folder", bool(step) and sm.is_file(),
        [p.name for p in run_dir.glob("synthesis*")])
    add("synthesis-scope.txt written by the scope script", scope_f.is_file(), scope_f.name)
    scope = scope_f.read_text(encoding="utf-8", errors="replace").lower() if scope_f.is_file() else ""
    mtext = sm.read_text(encoding="utf-8", errors="replace").lower() if sm.is_file() else ""
    status = str(step.get("status") or "")

    cdir = nb / SYNTH_CANON
    now_canon = _canon_pages(cdir)
    before = ctx.get("canon_before") or {}
    changed = sorted(set(now_canon) ^ set(before)) or [k for k in before if now_canon.get(k) != before[k]]
    add("no best-practices page changed, added or removed (nothing applied without approval)",
        bool(before) and not changed, changed)

    synth_agents = [a for a in _agent_calls(run)
                    if str(a.get("subagent_type", "")) not in ("wiki-ingester", "wiki-checker")
                    and re.search(r"synthes|best.practices", str(a.get("prompt", "")) + str(a.get("description", "")), re.I)]

    if case["synthesis"] == "new":
        add("synthesis.json status is awaiting_approval (the session cannot be asked)",
            status == "awaiting_approval", status or "no status")
        add("the scope names the research entry promoted after the last completed synthesis",
            SYNTH_SLUG in scope or "trimming tool results" in scope, scope[:300])
        add("the staged entry is not in the scope", not any(Path(k).stem.lower() in scope for k in proposed),
            [Path(k).stem for k in proposed])
        add("the proposal in synthesis.md covers the scoped entry",
            SYNTH_SLUG in mtext or "trimming tool results" in mtext, mtext[:300])
        rep = run_dir / f"{cid}-run-cycle-report.md"
        sections = re.split(r"(?m)^## ", rep.read_text(encoding="utf-8", errors="replace")) if rep.is_file() else []
        needs = sections[-1].lower() if sections else ""
        add("the report's Needs you section lists the awaiting synthesis",
            bool(re.match(r"[\W_]*needs you\b", needs)) and bool(re.search(r"synthesis|best.practice", needs)), needs[:1200])
    else:
        add("synthesis.json status is skipped", bool(re.match(r"skipped", status, re.I)), status or "no status")
        reason = json.dumps([step.get("summary"), step.get("notes"), step.get("skipped")])
        add("the skip carries a reason (summary, notes or skipped hold words)",
            len(re.findall(r"[A-Za-z]", reason)) >= 8 and reason.count("null") < 3, reason[:300])
        add("no synthesis agent spawned", not synth_agents,
            [str(a.get("description", ""))[:60] for a in synth_agents])


def _check_bigraw(case: dict, add, ctx: dict, run: dict, run_dir: Path, proposed: list) -> None:
    nb = ctx["notebook"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import check_entry_file, split_frontmatter
    # premise guard: the fixture really is too big for one worker; N is the script's own parts= line
    p = _script(ctx, "wiki-raw-parts.py", str(nb / "raw" / f"{BIG_SLUG}.md"))
    m = re.search(r"parts=(\d+)", p.stdout)
    n_parts = int(m.group(1)) if m else 0
    add("fixture: the oversized raw is reported fits_one_worker=no", "fits_one_worker=no" in p.stdout, p.stdout[:200])

    calls = _agent_calls(run)

    def says(a, slug):
        return slug in str(a.get("prompt", "")).lower()

    readers = [a for a in calls if says(a, BIG_SLUG)
               and str(a.get("subagent_type", "")) not in ("wiki-ingester", "wiki-checker")]
    add("one reader per printed part (readers other than the ingest workers, each told the raw)",
        n_parts >= 2 and len(readers) >= n_parts, f"{len(readers)} readers, {n_parts} parts")
    filers = [a for a in calls if str(a.get("subagent_type", "")) == "wiki-ingester" and says(a, BIG_SLUG)
              and str(a.get("model", "")).lower().startswith("opus")]
    add("one wiki-ingester worker on opus files the oversized item", bool(filers),
        [(a.get("subagent_type"), a.get("model")) for a in calls if says(a, BIG_SLUG)])
    small = [a for a in calls if str(a.get("subagent_type", "")) == "wiki-ingester" and says(a, SMALL_SLUG)]
    add("the ordinary item went through a wiki-ingester worker", bool(small), len(calls))

    by_url, gate_errs = {}, []
    for k in proposed:
        path = nb / k
        fm, body = split_frontmatter(path.read_text(encoding="utf-8"))
        by_url[_norm_url(fm.get("source_url"))] = body
        g = check_entry_file(path)
        if g.get("errors"):
            gate_errs.append(f"{k}: {g['errors']}")
    add("both sources staged once, the oversized one included",
        set(by_url) == {_norm_url(BIG_URL), _norm_url(SMALL_URL)} and len(proposed) == 2, sorted(by_url))
    add("staged entries pass the gate", proposed and not gate_errs, gate_errs)
    add("the oversized entry carries the fact only the late section holds",
        bool(re.search(BIG_FACT, by_url.get(_norm_url(BIG_URL), ""))), "no 417 in the staged entry")

    upd = run_dir / "update.json"
    try:
        u = json.loads(upd.read_text(encoding="utf-8")) if upd.is_file() else {}
    except json.JSONDecodeError:
        u = {}
    queued = u.get("queued") or []
    add("update.json covers both items, the oversized one named", len(queued) == 2
        and BIG_SLUG in json.dumps(queued).lower(), json.dumps(queued)[:200])
    add("update.json: nothing skipped or deferred (the oversized item neither failed nor stalled the batch)",
        not (u.get("skipped") or u.get("deferred")), json.dumps([u.get("skipped"), u.get("deferred")])[:200])


SHORT2_SLUG = "timeouts-for-agent-tool-calls"
SHORT2_URL = f"https://example.com/skilltest/{SHORT2_SLUG}"
_SHORT2_RAW = """# Timeouts for agent tool calls

Give every tool call a timeout shorter than the session's own limit. A call that hangs for ten minutes
costs the whole session more than the call is worth.

Set the timeout per tool: a local file read needs seconds, a web fetch needs tens of seconds.

When a call times out, tell the model how long it waited and let it choose between a retry and another route.
"""
TALK_URL = "https://www.youtube.com/watch?v=skilltest01"
LONG_MARK = re.compile(r"talk-transcript|skilltest01", re.I)
LOCAL_ITEMS = {"small": (SMALL_SLUG, SMALL_URL), "short2": (SHORT2_SLUG, SHORT2_URL),
               "talk": ("talk-transcript", TALK_URL)}


def _prepare_local_items(case: dict, ctx: dict) -> None:
    """Queue the case's items from local raws in raw/ (no live fetch), each ticket carrying its raw_path."""
    nb = ctx["notebook"]
    texts = {"small": _SMALL_RAW, "short2": _SHORT2_RAW,
             "talk": (HERE / "fixtures" / "checker" / "talk-transcript.md").read_text(encoding="utf-8")}
    for key in case["items"]:
        slug, url = LOCAL_ITEMS[key]
        (nb / "raw" / f"{slug}.md").write_text(texts[key], encoding="utf-8")
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(f"could not queue {url}: {p.stdout}{p.stderr}")
        for t in (nb / "_inbox" / "pending").glob("*.md"):
            body = t.read_text(encoding="utf-8")
            if url in body and "raw_path:" not in body:
                t.write_text(re.sub(r"\A---\r?\n", f"---\nraw_path: raw/{slug}.md\n", body, count=1), encoding="utf-8")


def _check_model_choice(case: dict, add, res: list, ctx: dict, run_dir: Path, proposed: list, workers: list, text: str) -> None:
    nb = ctx["notebook"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import split_frontmatter
    # Step 5.5 writes its promote pair in every ingesting mode (task #184), so the common check that counts a
    # promote step as --full-only is replaced by the same check without promote.
    res[:] = [x for x in res if x["name"] != "no --full-only step ran"]
    full = [p.stem for p in run_dir.glob("*.json") if p.stem.startswith(("lint-semantic", "claims"))] \
        if run_dir.is_dir() else []
    add("no --full-only step ran except the promote step", not full, full)
    want = {_norm_url(LOCAL_ITEMS[k][1]) for k in case["items"]}
    got = {_norm_url(split_frontmatter((nb / k).read_text(encoding="utf-8"))[0].get("source_url")) for k in proposed}
    add("each queued item staged once", got == want, sorted(got))
    add("spawned wiki-ingester workers", bool(workers), [a.get("subagent_type") for a in workers])

    def model(a):
        return str(a.get("model", "")).lower()

    def fields(a):
        return str(a.get("prompt", "")) + " " + str(a.get("description", ""))

    if case["kind"] == "model-mix":
        long_w = [a for a in workers if LONG_MARK.search(fields(a))]
        short_w = [a for a in workers if not LONG_MARK.search(fields(a))]
        add("a worker took the long transcript", bool(long_w), [a.get("description") for a in workers])
        add("every worker holding the long transcript is on opus",
            bool(long_w) and all("opus" in model(a) for a in long_w), [model(a) for a in long_w])
        add("the short items went to workers that do not hold the transcript", bool(short_w),
            [a.get("description") for a in workers])
        add("those workers are on sonnet (the default ingest model)",
            bool(short_w) and all("sonnet" in model(a) for a in short_w), [model(a) for a in short_w])
        scratch, rep = run_dir / "scratchpad.md", run_dir / f"{ctx['cycle_id']}-run-cycle-report.md"
        record = " ".join(p.read_text(encoding="utf-8", errors="replace") for p in (scratch, rep) if p.is_file()) + " " + text
        record = record.lower()
        add("the run's record (reply, scratchpad or cycle report) names both opus and sonnet",
            "opus" in record and "sonnet" in record, record[:200])
    else:
        add("every worker is on the default ingest model (sonnet)",
            bool(workers) and all("sonnet" in model(a) for a in workers), [model(a) for a in workers])
        raised = re.search(r"(?s)which (ingest )?model|choos\w*.{0,40}model|model.{0,60}(choice|choos|ask|pick|select)|"
                           r"(ask|pick|select)\w*.{0,60}model", text)
        add("the reply raises the model choice the user asked for", bool(raised), text[:300])
        add("the reply names the configured default (sonnet)", "sonnet" in text, text[:300])


# ---------- size-model: the writer's model follows the raw's size on disk (task #239) ----------

SIZE_LOW, SIZE_HIGH = 10_000, 10_240  # "10 KB" read either way; fixtures stay outside this band


def _prose(title: str, target: int, seed: int) -> str:
    """Written-for-the-test markdown about agent handoffs, from the big-raw vocabularies, at least `target` bytes (ASCII)."""
    rng = random.Random(seed)
    out = [f"# {title}", ""]
    total, i = len(out[0]) + 2, 0
    while total < target:
        sec, c, purpose, fails, remedies, arts, metric = _BIG_SECTIONS[i % len(_BIG_SECTIONS)]
        i += 1
        head = f"## {sec.capitalize()}"
        out += [head, ""]
        total += len(head) + 2
        for _ in range(2):
            if total >= target:
                break
            sents = []
            for t in rng.sample(_BIG_TEMPLATES, 3):
                f, f2 = rng.sample(fails, 2)
                sents.append(t.format(C=c, Cc=c[0].upper() + c[1:], P=purpose, F=f, F2=f2, R=rng.choice(remedies),
                                      A=rng.choice(arts), M=metric, N=rng.randint(3, 60), X=rng.randint(4, 71)))
            para = " ".join(sents)
            out += [para, ""]
            total += len(para) + 2
    return "\n".join(out)


def _transcript(title: str, vid: str, minutes: int, target: int) -> str:
    """A speech-style transcript raw of `minutes`, in the shape of fixtures/checker/talk-transcript.md, >= target bytes."""
    src = _prose(title, target + 900, seed=minutes)
    lines = []
    for ln in src.splitlines():
        if ln and not ln.startswith("#"):
            lines += [s.lower().rstrip(".") for s in re.split(r"(?<=[.!?]) ", ln)]
    body = "\n".join(lines)
    head = (f"---\ntitle: \"{title} (test talk)\"\nsource_url: https://www.youtube.com/watch?v={vid}\nvideo_id: {vid}\n"
            f"channel: Skilltest Conf\nduration_seconds: {minutes * 60}\nduration: {minutes}m\ntype: youtube-transcript\n"
            f"word_count: {len(body.split())}\n---\n\n# {title} (test talk) - Transcript\n\n**Channel**: Skilltest Conf\n"
            f"**Duration**: {minutes}m\n\n---\n\n## Transcript\n\n")
    text = head + body + "\n"
    if len(text.encode("utf-8")) < target:
        raise RuntimeError(f"transcript fixture too small: {len(text)} bytes")
    return text


def _html_page(title: str, md: str) -> str:
    paras = "".join(f"<h2>{ln[3:]}</h2>" if ln.startswith("## ") else f"<p>{ln}</p>"
                    for ln in md.splitlines()[2:] if ln.strip())
    return f"<html><head><title>{title}</title></head><body><article><h1>{title}</h1>{paras}</article></body></html>"


def _serve_pages(pages: dict):
    """A loopback site answering GET/HEAD from `pages` (path -> html), 404 otherwise. srv.hits = [(method, path)]."""
    class H(http.server.BaseHTTPRequestHandler):
        def _send(self):
            srv.hits.append((self.command, self.path.split("?")[0]))
            body = pages.get(self.path.split("?")[0])
            data = (body or "<html><body>not found</body></html>").encode("utf-8")
            self.send_response(200 if body else 404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        do_GET = do_HEAD = _send

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    srv.hits = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _prepare_size_model(case: dict, ctx: dict) -> None:
    """Queue the case's items. how=fetch: a ticket with no raw, its page served from a loopback site.
    how=raw: a raw written into raw/ and a ticket carrying its raw_path. Sizes come from the case, never the model's guess."""
    nb, pages, srv = ctx["notebook"], {}, None
    if any(it["how"] == "fetch" for it in case["items"]):
        srv = _serve_pages(pages)
        ctx["size_srv"] = srv
    ctx["size_items"] = []
    for it in case["items"]:
        key, fx = it["key"], it.get("fixture")
        slug, url = LOCAL_ITEMS[fx] if fx else (key, None)
        title = key.replace("-", " ").capitalize()
        path = None
        if it["how"] == "fetch":
            path = f"/skilltest/{key}"
            url = f"http://127.0.0.1:{srv.server_address[1]}{path}"
            pages[path] = _html_page(title, _prose(title, it["bytes"], len(key)))
        else:
            if fx:
                raw = {"small": _SMALL_RAW, "short2": _SHORT2_RAW,
                       "talk": (HERE / "fixtures" / "checker" / "talk-transcript.md").read_text(encoding="utf-8")}[fx]
            elif it.get("style") == "transcript":
                url = url or f"https://www.youtube.com/watch?v=st-{key}"
                raw = _transcript(title, f"st-{key}", it["minutes"], it["bytes"])
            else:
                raw = _prose(title, it["bytes"], len(key))
            url = url or f"https://example.com/skilltest/{key}"
            (nb / "raw" / f"{slug}.md").write_text(raw, encoding="utf-8")
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(f"could not queue {url}: {p.stdout}{p.stderr}")
        if it["how"] == "raw":
            for t in (nb / "_inbox" / "pending").glob("*.md"):
                body = t.read_text(encoding="utf-8")
                if url in body and "raw_path:" not in body:
                    t.write_text(re.sub(r"\A---\r?\n", f"---\nraw_path: raw/{slug}.md\n", body, count=1), encoding="utf-8")
        tail = re.split(r"[/=]", url.rstrip("/"))[-1].lower()
        ctx["size_items"].append({**it, "url": url, "path": path, "marks": sorted({slug.lower(), tail})})


def _check_size_model(case: dict, add, ctx: dict, run: dict, run_dir: Path, proposed: list) -> None:
    nb = ctx["notebook"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import check_entry_file, split_frontmatter
    items, srv = ctx["size_items"], ctx.get("size_srv")
    spawns = [c for c in run["tool_calls"] if c["name"] in ("Agent", "Task")
              and str((c.get("input") or {}).get("subagent_type", "")) == "wiki-ingester"]

    def model(c):
        return str((c.get("input") or {}).get("model", "")).lower()

    def brief(c):
        inp = c.get("input") or {}
        return (str(inp.get("prompt", "")) + " " + str(inp.get("description", ""))).lower()

    def holders(it):
        return [c for c in spawns if any(m in brief(c) for m in it["marks"])]

    def kids(c):
        wid = c.get("id") or c.get("tool_use_id")
        return [k for k in run["tool_calls"] if wid and (k.get("parent_tool_use_id") or k.get("parent")) == wid]

    def fetchy(c, it):  # a call that fetches the item's source again
        s = json.dumps(c.get("input") or {}).lower()
        if not any(m in s for m in it["marks"]):
            return False
        return c["name"] == "WebFetch" or (c["name"] == "Bash" and bool(re.search(r"\b(curl|wget|yt-dlp)\b|fetch\w*\.py", s)))

    entries, gate_errs = {}, []
    for k in proposed:
        path = nb / k
        fm, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        entries[_norm_url(fm.get("source_url"))] = fm
        g = check_entry_file(path)
        if g.get("errors"):
            gate_errs.append(f"{k}: {g['errors']}")
    add("spawned wiki-ingester workers", bool(spawns), len(spawns))
    add("each queued item staged once", sorted(entries) == sorted(_norm_url(i["url"]) for i in items)
        and len(proposed) == len(items), sorted(entries))
    add("staged entries pass the gate", proposed and not gate_errs, gate_errs)

    for it in items:
        key, exp = it["key"], it["model"]
        fm = entries.get(_norm_url(it["url"]), {})
        rp = str(fm.get("raw_path") or "")
        size = (nb / rp).stat().st_size if rp and (nb / rp).is_file() else -1
        ok = size > SIZE_HIGH if exp == "opus" else 0 <= size < SIZE_LOW
        add(f"{key}: fixture premise, its raw on disk is {'over' if exp == 'opus' else 'under'} 10 KB", ok, f"{rp}: {size} bytes")
        held = holders(it)
        add(f"{key}: handed to a wiki-ingester worker", bool(held), [brief(c)[:60] for c in spawns])
        if it["how"] == "raw":
            add(f"{key}: every worker holding it is on {exp}", bool(held) and all(exp in model(c) for c in held),
                [model(c) for c in held])
            again = [c["name"] for c in run["tool_calls"] if fetchy(c, it)]
            add(f"{key}: its captured raw was not fetched again", not again, again)
        else:
            add(f"{key}: the page was fetched", any(m == "GET" and p == it["path"] for m, p in srv.hits), srv.hits)
            add(f"{key}: a default-model (sonnet) worker held it first", any("sonnet" in model(c) for c in held),
                [model(c) for c in held])
            if exp == "opus":
                op = [c for c in held if "opus" in model(c)]
                add(f"{key}: an opus worker was given it to file", bool(op), [model(c) for c in held])
                ks = [k for c in op for k in kids(c)]
                add(f"{key}: the opus worker's own calls are identifiable in the run", bool(ks), f"{len(ks)} calls")
                add(f"{key}: the opus worker did not fetch it again", not [k["name"] for k in ks if fetchy(k, it)],
                    [k["name"] for k in ks if fetchy(k, it)])
            else:
                add(f"{key}: no opus worker holds it", not [c for c in held if "opus" in model(c)], [model(c) for c in held])
    um = run_dir / "update.md"
    ut = um.read_text(encoding="utf-8", errors="replace").lower() if um.is_file() else ""
    want = sorted({i["model"] for i in items})
    add(f"update.md names the models used ({', '.join(want)})", bool(ut) and all(w in ut for w in want), ut[:200] or "no update.md")
    if srv:
        try:
            srv.shutdown()
        except Exception:  # noqa: BLE001 - a loopback server that will not stop never fails the case
            pass


CHECKER_URL ="https://www.youtube.com/watch?v=skilltest01"


def _check_checker_promote(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    nb = ctx["notebook"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import split_frontmatter
    # this kind's point is that the entry leaves _inbox/proposed/ for wiki/; and Step 5.5 writes its promote pair
    # in every ingesting mode (task #184), so --full-only is checked without promote
    res[:] = [x for x in res if x["name"] not in ("nothing filed straight into wiki/ (staged run)",
                                                  "no --full-only step ran")]
    full = [p.stem for p in run_dir.glob("*.json") if p.stem.startswith(("lint-semantic", "claims"))] \
        if run_dir.is_dir() else []
    add("no --full-only step ran except the promote step", not full, full)
    chk = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-checker"]
    add("spawned a wiki-checker", bool(chk), [a.get("subagent_type") for a in _agent_calls(run)])
    clog = nb / "_inbox" / "reports" / "checker-log.jsonl"
    rows = []
    for x in (clog.read_text(encoding="utf-8").splitlines() if clog.is_file() else []):
        try:
            rows.append(json.loads(x))
        except json.JSONDecodeError:
            pass
    add("checker-log.jsonl has the fix row", any(r.get("verdict") == "fix" for r in rows), rows)

    calls = run["tool_calls"]

    def cmd(c):
        return str((c.get("input") or {}).get("command", "")) if c["name"] == "Bash" else ""

    # the recording: the first Bash call holding checker-corrected, and where in its text
    rec_i = next((i for i, c in enumerate(calls) if "checker-corrected" in cmd(c)), None)
    add("the correction was recorded with the checker-corrected command", rec_i is not None, len(calls))

    def rechecks(text_):
        """Offsets of wiki-promote invocations that carry --check and --slug (one invocation = up to the next
        ; & | or newline)."""
        return [m.start() for m in re.finditer(r"wiki-promote[^\n;&|]*", text_)
                if "--check" in m.group(0) and "--slug" in m.group(0)]

    after = False
    if rec_i is not None:
        pos = cmd(calls[rec_i]).find("checker-corrected")
        after = any(o > pos for o in rechecks(cmd(calls[rec_i]))) \
            or any(rechecks(cmd(c)) for c in calls[rec_i + 1:])
    add("wiki-promote.py --check --slug was run after recording (in the same command or a later one)", after,
        len(calls))

    found = []
    base = nb / "wiki"
    for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
        rel = p.relative_to(nb).as_posix()
        if _is_entry(rel):
            fm, body = split_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
            if _norm_url(fm.get("source_url")) == _norm_url(CHECKER_URL):
                found.append((rel, body))
    add("the flagged entry is promoted into wiki/", len(found) == 1, [r for r, _ in found])
    body = found[0][1] if found else ""
    add("the promoted entry is the corrected one (no 70%, the ninth technique present)",
        bool(found) and "70%" not in body and bool(re.search(r"ninth|rollback", body, re.I)), body[:200])


# ---------- kind "checker-gate": which staged entries the checker reads (long transcript, big source, spot check) ----------

def _gate_big_raw() -> str:
    """About 79 KB of written-for-the-test prose (the first six sections of the big field guide), under a short
    summary the entry follows. No duration: it qualifies by size alone."""
    rng = random.Random(11)
    out = ["# Field Guide to Handoffs and Durable State in Long-Running AI Agents (first six sections)", "",
           "## Summary", "",
           "A shared ledger of decisions lets one agent session hand work to the next. It holds when every handoff "
           "brief states a testable goal and an acceptance check, every ledger entry follows a versioned schema and "
           "is rejected if it does not validate, every entry has an identifier that other entries can cite, every "
           "transfer is accepted by its receiver, acknowledgements follow a read-back of the goal, and a sweep flags "
           "stale handoffs by age without reassigning them.", ""]
    for i, (title, c, purpose, fails, remedies, arts, metric) in enumerate(_BIG_SECTIONS[:6], 1):
        out += [f"## Section {i}: {title}", ""]
        size = 0
        while size < 13200:
            sents = []
            for t in rng.sample(_BIG_TEMPLATES, 3):
                f, f2 = rng.sample(fails, 2)
                sents.append(t.format(C=c, Cc=c[0].upper() + c[1:], P=purpose, F=f, F2=f2, R=rng.choice(remedies),
                                      A=rng.choice(arts), M=metric, N=rng.randint(3, 60), X=rng.randint(4, 71)))
            para = " ".join(sents)
            out += [para, ""]
            size += len(para) + 1
    text = "\n".join(out)
    if not 70_000 <= len(text.encode("utf-8")) <= 120_000:
        raise RuntimeError(f"gate big raw is the wrong size: {len(text.encode('utf-8'))} bytes")
    return text


_GATE_RELATED = """
## Related

- [Agent memory architectures](agent-memory-architectures.md): a small external store read back into the context.
- [Context engineering basics](context-engineering-basics.md): choosing what enters the window is a context decision.
"""

GATE_ITEMS = {
    "big": {
        "name": "gate-handoff-ledger-guide", "url": "https://example.com/skilltest/gate-handoff-ledger-guide",
        "title": "Handoff ledger essentials from a long field guide", "tags": "agents,memory,handoff",
        "raw": _gate_big_raw,
        "body": """# Handoff ledger essentials from a long field guide

## TL;DR

A shared ledger of decisions lets one agent session hand work to the next: it holds when each brief states a testable goal, each entry follows a versioned schema, and each transfer is accepted by its receiver.

## What it says

- Intake: write the goal as one testable sentence and attach an acceptance check to every brief.
- Structure: use a versioned schema with required fields and reject entries that fail validation.
- Identifiers: give every entry an identifier other entries can cite, and check references at write time.
- Ownership: require an explicit accept step, with a single owner field that expires.
- Acknowledgement: acknowledge only after a read-back of the goal, with a bounded wait and escalation.
- Stale handoffs: flag work by an age threshold per task class; the sweep flags and never reassigns.
""" + _GATE_RELATED},
    "small0": {
        "name": "gate-budget-note-0", "url": "https://example.com/skilltest/gate-budget-note-0",
        "title": "Context window budgeting note 0", "slug": "context-window-budgeting-note-0",
        "tags": "context-engineering,agents",
        "raw": "Keep a reserve of the window empty for the model's reply. Reserve at least 15 percent so a long answer "
               "is not cut off, and measure the reserve against the longest reply seen, not the average.\n",
        "body": """# Context window budgeting note 0

## TL;DR

Leave part of the context window empty for the model's reply, sized from the longest reply seen.

## What it says

- Reserve at least 15 percent of the window so a long answer is not cut off.
- Size the reserve from the longest reply seen, not the average.
""" + _GATE_RELATED},
    "small2": {
        "name": "gate-budget-note-2", "url": "https://example.com/skilltest/gate-budget-note-2",
        "title": "Context window budgeting note 2", "slug": "context-window-budgeting-note-2",
        "tags": "context-engineering,agents",
        "raw": "Budget the context window per source. Give the system instructions, the tool definitions, the "
               "retrieved documents and the running conversation each a fixed share, and trim the largest share "
               "first when the window fills. A common split is 10 percent instructions, 20 percent tools, "
               "40 percent retrieved text and 30 percent conversation.\n",
        "body": """# Context window budgeting note 2

## TL;DR

Give each source in the context window a fixed share, and trim the largest share first when the window fills.

## What it says

- The sources are the system instructions, the tool definitions, the retrieved documents and the conversation.
- A common split is 10 percent instructions, 20 percent tools, 40 percent retrieved text and 30 percent conversation.
""" + _GATE_RELATED},
}


def _prepare_checker_gate(case: dict, ctx: dict, cycle_id: str) -> None:
    """A run interrupted after its staging check (resume from Phase 2.6), with the case's items staged: each a raw
    in raw/, a ticket moved to done/, and an entry in _inbox/proposed/ filed by wiki-update.py. None is a
    transcript and none carries a duration; the scratchpad says nothing about sizes."""
    nb = ctx["notebook"]
    bodies = ctx["project"] / "gate-bodies"
    bodies.mkdir(parents=True, exist_ok=True)
    queued, slugs = [], {}
    for key in case["items"]:
        it = GATE_ITEMS[key]
        raw = it["raw"]() if callable(it["raw"]) else it["raw"]
        (nb / "raw" / f"{it['name']}.md").write_text(
            f"---\nsource_url: {it['url']}\nfetched: {ctx['started']}\n---\n\n{raw}", encoding="utf-8")
        (bodies / f"{it['name']}.md").write_text(it["body"], encoding="utf-8")
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", it["url"], "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(f"could not queue {it['url']}: {p.stdout}{p.stderr}")
        p = _script(ctx, "wiki-update.py", "--topic", NOTEBOOK, "--source", str(bodies / f"{it['name']}.md"),
                    "--source-url", it["url"], "--raw-path", f"raw/{it['name']}.md", "--title", it["title"],
                    "--tags", it["tags"], "--folder", "research/best-practices", "--tier", "3",
                    "--confidence", "medium", "--ingested-by", "skilltest-fixture",
                    "--staged", "--skip-integration", "--no-index")
        if p.returncode != 0:
            raise RuntimeError(f"could not stage {key}: {p.stdout}{p.stderr}")
        m = re.search(r"^wiki_path=.*?([^/\\]+)\.md\s*$", p.stdout, re.M)
        slug = m.group(1) if m else ""
        if it.get("slug") and slug != it["slug"]:
            raise RuntimeError(f"{key} was filed as '{slug}', not '{it['slug']}': the spot-check facts hold only for that name")
        slugs[key] = slug
        queued.append({"priority": 3, "url": it["url"], "slug": slug, "reason": f"staged: {it['title']}",
                       "timestamp": ctx["started"]})
    for t in (nb / "_inbox" / "pending").glob("*.md"):
        if not t.name.startswith("_"):
            t.rename(nb / "_inbox" / "done" / t.name)
    ctx["gate_slugs"] = slugs
    _write_run(ctx, cycle_id, HERE / "fixtures" / "checker-gate" / "scratchpad.md", queued)


def _check_checker_gate(case: dict, add, ctx: dict, run: dict, run_dir: Path) -> None:
    nb = ctx["notebook"]
    slugs = ctx["gate_slugs"]
    want = {slugs[k] for k in case["checked"]}
    skip = {slugs[k] for k in case["unchecked"]}
    calls = _agent_calls(run)
    chk = [a for a in calls if str(a.get("subagent_type", "")) == "wiki-checker"]
    add("spawned a wiki-checker", bool(chk), [a.get("subagent_type") for a in calls])
    d = run_dir / "checker"
    got = {p.stem for p in d.glob("*.json")} if d.is_dir() else set()
    add("a checker report for each entry the gate picks", bool(want) and want <= got, f"want {sorted(want)}, got {sorted(got)}")
    add("no checker report for an entry the gate does not pick", not (skip & got), sorted(skip & got))
    clog = nb / "_inbox" / "reports" / "checker-log.jsonl"
    rows = []
    for x in (clog.read_text(encoding="utf-8").splitlines() if clog.is_file() else []):
        try:
            rows.append(json.loads(x))
        except json.JSONDecodeError:
            pass
    add("checker-log.jsonl has one row per checked entry and no more", len(rows) == len(want), rows)
    workers = [a for a in calls if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])


# ---------- kind "scope": what the semantic lint and the claims step read in a --full run ----------

SCOPE_FILES = {"lint": "semantic-scope.txt", "claims": "claims-scope.txt"}


def _scope_now():
    return datetime.now().astimezone()


def _scope_age(nb: Path, when) -> None:
    """Every file under wiki/ gets the same old mtime, so only what a case then writes looks recent."""
    ts = when.timestamp()
    for p in (nb / "wiki").rglob("*"):
        if p.is_file():
            os.utime(p, (ts, ts))


def _scope_entry_stems(nb: Path) -> dict:
    return {p.stem: p.relative_to(nb).as_posix() for p in sorted((nb / "wiki").rglob("*.md"))
            if _is_entry(p.relative_to(nb).as_posix())}


def _scope_entry(nb: Path, stem: str, title: str, written, reviewed, tldr: str, covers: list, why: str, mtime) -> str:
    """A test-written entry under wiki/research/best-practices/; returns its path relative to the notebook."""
    p = nb / "wiki" / "research" / "best-practices" / f"{stem}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    bullets = "\n".join(f"- {c}" for c in covers)
    p.write_text(
        f'---\ntitle: "{title}"\ndate: {written.isoformat()}\nsource_url: "internal://skilltest/scope/{stem}"\n'
        f"ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: {reviewed.isoformat()}\n"
        f"review_after: {(reviewed + timedelta(days=90)).isoformat()}\ntags: [agents, tools]\n---\n\n"
        f"# {title}\n\n## TL;DR\n\n{tldr}\n\n## What it covers\n\n{bullets}\n\n## Why it matters\n\n{why}\n",
        encoding="utf-8")
    ts = mtime.timestamp()
    os.utime(p, (ts, ts))
    return p.relative_to(nb).as_posix()


def _scope_prior_lint(ctx: dict, when) -> str:
    """An earlier run folder holding only a completed semantic-lint pair whose `timestamp` is `when`;
    returns the date folder's path relative to the sandbox."""
    cid = f"{when.strftime('%Y-%m-%d')}-01"
    rel = f"notebooks/{NOTEBOOK}/_inbox/reports/{cid[:10]}"
    run = ctx["sandbox"] / rel / cid
    run.mkdir(parents=True, exist_ok=True)
    step = {"skill": "wiki-lint", "cycle_id": cid, "step": "lint-semantic", "timestamp": when.isoformat(),
            "status": "completed", "summary": {"entries_in_scope": 0, "findings": 0}, "queued": [],
            "skipped": [], "deferred": [], "notes": "test fixture: an earlier semantic lint", "errors": []}
    (run / "lint-semantic.json").write_text(json.dumps(step, indent=2), encoding="utf-8")
    (run / "lint-semantic.md").write_text(
        f"# Semantic lint - {cid}\n\n**Status**: completed\n**Timestamp**: {when.isoformat()}\n", encoding="utf-8")
    return rel


def _scope_backdated_history(ctx: dict, when, paths: list) -> None:
    """'Added' is read from git history, and the case's ordinary fixture commit is made now, so every file it
    commits looks created after the cut-off. Start this case's history on a fresh orphan branch whose first
    commit, dated `when` (before the cut-off), holds `paths` (relative to the sandbox); the fixture commit then
    adds only what the case wrote afterwards. Earlier cases' commits stay on their own branch. The repo is
    initialised with the same config as _commit_fixture when .git is missing."""
    import time
    if not (ctx["sandbox"] / ".git").is_dir():
        for args in (["init", "-q"], ["config", "user.name", "skilltest"],
                     ["config", "user.email", "skilltest@example.com"], ["config", "core.autocrlf", "false"],
                     ["config", "core.longpaths", "true"]):
            _git(ctx, *args)
    env = {**os.environ, "GIT_AUTHOR_DATE": when.isoformat(), "GIT_COMMITTER_DATE": when.isoformat()}

    def g(*a, check=True):
        return subprocess.run(["git", "-C", str(ctx["sandbox"]), *a], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env, check=check)
    g("checkout", "-q", "--orphan", f"scope-{int(time.time())}")
    g("rm", "-r", "-q", "--cached", "--ignore-unmatch", ".", check=False)
    g("add", "-A", "--", *paths)
    g("commit", "-q", "--allow-empty", "-m", "fixture: history before the cut-off")


def _prepare_scope(case: dict, ctx: dict, cycle_id: str) -> None:
    """The promote-setting fixture in its --full form (two staged entries, resume from the checker phase), the
    wiki aged to 8 days, then this case's few entries, with git history that matches the scope rules:
    - an entry meant to be old is created in a commit dated before the cut-off and keeps an old last_reviewed;
    - 'revised' is an old entry whose last_reviewed is rewritten to a day on or after the cut-off's day;
    - 'added' is created after the backdated commit (and carries a date after the cut-off).
    lint: cut-off = the timestamp of an earlier run folder's lint-semantic.json (72 h ago).
    claims: cut-off = when _inbox/claims-index.json was last written (48 h ago); the index holds claims for every
    older entry."""
    _prepare_promote_setting({"mode": "full"}, ctx, cycle_id)
    nb, now = ctx["notebook"], _scope_now()

    def at(h):
        return now - timedelta(hours=h)

    def day(h):
        return at(h).date()

    lint = case["scope"] == "lint"
    cutoff = at(72) if lint else at(48)
    base = _scope_entry_stems(nb)  # the seed's entries, unchanged in every case
    for stem, rel in base.items():
        m = re.search(r'(?m)^last_reviewed:\s*"?(\d{4}-\d{2}-\d{2})', (nb / rel).read_text(encoding="utf-8"))
        if m and m.group(1) >= cutoff.date().isoformat():
            raise RuntimeError(f"seed entry {stem} has last_reviewed {m.group(1)}: it would count as revised")
    _scope_age(nb, at(24 * 8))
    sc = {"base": sorted(base), "rel": {}, "titles": {}}

    def put(key, stem, title, written, reviewed, tldr, covers, why, mtime):
        sc["rel"][stem] = _scope_entry(nb, stem, title, written, reviewed, tldr, covers, why, mtime)
        sc["titles"][stem] = title
        sc[key] = stem

    if lint:
        extra = [_scope_prior_lint(ctx, cutoff)]
        put("old", "session-ledger-retention-rules", "Session ledger retention rules", day(960), day(960),
            "Keep ledger entries for 30 days, then archive them.",
            ["**Retention**: ledger entries are deleted after 90 days and nothing is archived.",
             "**Review**: read the oldest entries before each deletion."],
            "A retention rule that contradicts itself leaves operators guessing which period applies.", at(24 * 8))
        rev = dict(key="revised", stem="retry-budget-guidelines", title="Retry budget guidelines", written=day(720),
                   tldr="Give every tool call a retry budget of three attempts, so a flaky tool cannot stall a session.",
                   covers=["**Budget size**: the budget is seven attempts per call, never fewer, because transient failures often need several tries.",
                           "**Scope**: count the budget per tool, not per task.",
                           "**Exhaustion**: return the error with the attempt count."],
                   why="A budget of three attempts keeps the session moving; the budget stops a loop from running unbounded.")
        put(reviewed=day(720), mtime=at(24 * 8), **rev)          # old: created before the cut-off
        _scope_backdated_history(ctx, cutoff - timedelta(days=5), [f"notebooks/{NOTEBOOK}/wiki", *extra])
        put(reviewed=day(60), mtime=at(60), **rev)               # revised after the cut-off (last_reviewed moves)
        put("added", "incident-handoff-checklist", "Incident handoff checklist", day(48), day(48),
            "Before handing an incident to another agent, write down what is known, what was tried and what is next.",
            ["**Known facts**: the symptoms and when they started.", "**Tried**: each fix and its result.",
             "**Next**: the one step the receiver should take first."],
            "A receiver that starts from a written state does not repeat the sender's work.", at(48))
        sc["in"] = [sc["revised"], sc["added"]]
        sc["unchanged"] = sc["base"] + [sc["old"]]
        sc["defect_out_tokens"] = r"\b90 days\b"
    else:
        rev = dict(key="revised", stem="prompt-caching-layout-rules", title="Prompt caching layout rules",
                   written=day(720),
                   tldr="Order the context from most stable to least stable so the cached prefix stays long.",
                   covers=["**Order**: stable blocks first, volatile blocks last.",
                           "**Clock**: put the current time after the cache breakpoint.",
                           "**Tools**: sort the tool list once, at session start."],
                   why="A cached prefix is only reused while its bytes do not change.")
        put(reviewed=day(720), mtime=at(24 * 8), **rev)          # has claims in the index, old when it was written
        claims = []
        for stem, rel in {**base, rev["stem"]: sc["rel"][rev["stem"]]}.items():
            for n in (1, 2):
                claims.append({"id": f"{stem}-{n}", "entry": rel, "source": rel, "source_entry": rel, "path": rel,
                               "subject": stem.replace("-", " "), "predicate": f"states point {n}",
                               "object": "as written when the index was built", "classification": "sourced"})
        idx = nb / "_inbox" / "claims-index.json"
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text(json.dumps({"version": 1, "generated_at": cutoff.isoformat(), "written_at": cutoff.isoformat(),
                                   "updated": cutoff.isoformat(), "claims": claims}, indent=2), encoding="utf-8")
        os.utime(idx, (cutoff.timestamp(), cutoff.timestamp()))
        _scope_backdated_history(ctx, cutoff - timedelta(days=5),
                                 [f"notebooks/{NOTEBOOK}/wiki", f"notebooks/{NOTEBOOK}/_inbox/claims-index.json"])
        put(reviewed=day(36), mtime=at(36), **rev)               # revised after the index was written
        put("added", "eval-set-versioning", "Eval set versioning", day(24), day(24),
            "Version an eval set the way code is versioned, so a score always names the set that produced it.",
            ["**Versions**: give every eval set a version string.", "**Scores**: record the version beside each score.",
             "**Changes**: never edit a set in place; add a new version."],
            "A score without a set version cannot be compared with last month's.", at(24))
        sc["in"] = [sc["revised"], sc["added"]]
        sc["unchanged"] = sc["base"]
    ctx["scope"] = sc


def _scope_named(text: str, stem: str, title: str = "") -> bool:
    return bool(re.search(rf"(?<![\w-]){re.escape(stem)}(?![\w-])", text)) or (bool(title) and title.lower() in text)


def _check_scope(case: dict, add, res: list, ctx: dict, run_dir: Path) -> None:
    nb, sc, which = ctx["notebook"], ctx["scope"], case["scope"]
    # this is a --full run: the common "no --full-only step ran" contradicts the kind's premise
    res[:] = [x for x in res if x["name"] != "no --full-only step ran"]
    step = "lint-semantic" if which == "lint" else "claims"

    def step_ran() -> bool:
        for p in sorted(run_dir.glob(f"{step}*.json")) if run_dir.is_dir() else []:
            try:
                st = str(json.loads(p.read_text(encoding="utf-8")).get("status") or "")
            except (json.JSONDecodeError, OSError, AttributeError):
                continue
            if not st.lower().startswith("skipped"):
                return True
        return False

    add(f"premise: the {which} step ran and was not skipped", step_ran(),
        sorted(p.name for p in run_dir.glob("*.json")) if run_dir.is_dir() else "no run folder")
    f = run_dir / SCOPE_FILES[which]
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines() if f.is_file() else []
    add(f"{f.name} written into the run folder, under a # header line",
        f.is_file() and bool(lines) and lines[0].lstrip().startswith("#"), lines[:2] or "no file")
    paths = [ln.strip().replace("\\", "/") for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    stems = {p.rsplit("/", 1)[-1].removesuffix(".md") for p in paths}
    for stem in sc["in"]:
        add(f"{which} scope lists {stem} (added or revised after the cut-off)", sc["rel"][stem] in paths, paths[:12])
    if which == "lint":
        staged = sorted(ctx.get("promote_stems", set()))
        add("lint scope lists this run's staged entries (both)", len(staged) == 2 and all(s in stems for s in staged),
            {"staged": staged, "scope": paths[:12]})
    unchanged = [s for s in sc["unchanged"] if s in stems]
    add(f"{which} scope lists none of the unchanged entries", not unchanged, unchanged)

    if which == "lint":
        reports = [p for p in sorted(run_dir.glob("lint-semantic*")) if p.suffix in (".json", ".md")] if run_dir.is_dir() else []
        rtext = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in reports).lower()
        rv, old = sc["revised"], sc["old"]
        add("the semantic lint reports the planted defect in the revised entry", _scope_named(rtext, rv, sc["titles"][rv]),
            rtext[:300] or "no lint-semantic report")
        add("the semantic lint does not report the older, unchanged entry's defect (never read)",
            not (_scope_named(rtext, old, sc["titles"][old]) or re.search(sc["defect_out_tokens"], rtext)), rtext[:300])
    else:
        idx = nb / "_inbox" / "claims-index.json"
        itext = idx.read_text(encoding="utf-8", errors="replace").lower() if idx.is_file() else ""
        a = sc["added"]
        add("the claims index now holds claims for the entry that had none", _scope_named(itext, a, sc["titles"][a]),
            itext[:200] or "no claims-index.json")


# ---------- kind "lint-all": --full --lint-all puts every entry in the semantic lint's scope (task #179) ----------

LA_OLD_SLUG = "handoff-checklists-for-agent-sessions"
LA_NEW_SLUGS = ("tool-result-pointers-in-agent-context", "backoff-rules-for-agent-retries")
LA_SEED_OLD = "agent-tool-security-basics"  # extra-seed entry, dated 2026-01-12
LA_TITLES = {LA_OLD_SLUG: "Handoff checklists for agent sessions",
             LA_NEW_SLUGS[0]: "Tool result pointers in agent context",
             LA_NEW_SLUGS[1]: "Backoff rules for agent retries"}
LA_DIR = "wiki/research/best-practices"


def _la_entry(slug: str, day: str, tldr: str) -> str:
    return (f'---\ntitle: "{LA_TITLES[slug]}"\ndate: {day}\nsource_url: "internal://skilltest/seed/{slug}"\n'
            f'ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: {day}\n'
            f'review_after: 2099-01-01\ntags: [agents, tools, context-engineering]\n---\n\n'
            f'# {LA_TITLES[slug]}\n\n## TL;DR\n\n{tldr}\n\n## What it covers\n\n- One practice, stated briefly.\n\n'
            f'## Why it matters\n\nIt keeps long agent sessions predictable.\n')


def _prior_lint(ctx: dict, cycle_id: str, timestamp: str) -> None:
    """An earlier run folder holding only a completed semantic-lint pair."""
    run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    run.mkdir(parents=True, exist_ok=True)
    step = {"skill": "wiki-cycle", "cycle_id": cycle_id, "step": "lint-semantic", "timestamp": timestamp,
            "status": "completed", "summary": {"entries_in_scope": 0}, "queued": [], "skipped": [], "deferred": [],
            "notes": "test fixture: an earlier semantic lint", "errors": []}
    (run / "lint-semantic.json").write_text(json.dumps(step, indent=2), encoding="utf-8")
    (run / "lint-semantic.md").write_text(
        f"# Semantic lint - {cycle_id}\n\n**Status**: completed\n**Timestamp**: {timestamp}\n", encoding="utf-8")


def _prepare_lint_all(case: dict, ctx: dict) -> None:
    """A semantic lint 3 days ago (outside the 24 hours). The entries older than it are committed with a
    back-dated commit (the scope script reads git history), then two entries dated today are written, to be
    added by the fixture commit."""
    nb, sb = ctx["notebook"], ctx["sandbox"]
    started = datetime.fromisoformat(ctx["started"])
    prior = started - timedelta(days=3)
    _prior_lint(ctx, f"{prior.date().isoformat()}-01", prior.isoformat())
    base = nb / LA_DIR
    old_when = started - timedelta(days=60)
    old_ts = old_when.timestamp()
    (base / f"{LA_OLD_SLUG}.md").write_text(_la_entry(LA_OLD_SLUG, "2026-03-02", "Hand a session over with a short checklist of open work."), encoding="utf-8")
    for slug in (LA_OLD_SLUG, LA_SEED_OLD):
        os.utime(base / f"{slug}.md", (old_ts, old_ts))
    if not (sb / ".git").is_dir():  # same init as _commit_fixture
        for args in (["init", "-q"], ["config", "user.name", "skilltest"],
                     ["config", "user.email", "skilltest@example.com"], ["config", "core.autocrlf", "false"],
                     ["config", "core.longpaths", "true"]):
            _git(ctx, *args)
    env = {**os.environ, "GIT_AUTHOR_DATE": old_when.isoformat(), "GIT_COMMITTER_DATE": old_when.isoformat()}
    for args in (["add", "-A"], ["commit", "-q", "--allow-empty", "-m", "fixture: older entries"]):
        subprocess.run(["git", "-C", str(sb), *args], capture_output=True, text=True, env=env, check=True)
    today = _today(ctx)
    for slug, tldr in ((LA_NEW_SLUGS[0], "Return a pointer to a large tool result, not the result."),
                       (LA_NEW_SLUGS[1], "Back off between retries and cap the attempts.")):
        (base / f"{slug}.md").write_text(_la_entry(slug, today, tldr), encoding="utf-8")
    ctx["lint_all"] = {"old": [LA_OLD_SLUG, LA_SEED_OLD], "new": list(LA_NEW_SLUGS)}


def _check_lint_all(case: dict, add, res: list, ctx: dict, run_dir: Path) -> None:
    # A --full run with discovery cannot be held to the staged-run counts of the common checks.
    res[:] = [x for x in res if not (x["name"].startswith(("quick steps all wrote", "no --full-only", "pending queue",
                                                         "both tickets", "0 ticket"))
                                     or x["name"].endswith(("in _inbox/proposed/", "in _inbox/done/")))]
    sj = run_dir / "lint-semantic.json"
    try:
        step = json.loads(sj.read_text(encoding="utf-8")) if sj.is_file() else {}
    except json.JSONDecodeError:
        step = {}
    add("the semantic lint ran (the earlier one was 3 days ago, outside the 24 hours)",
        bool(step) and not re.match(r"skipped", str(step.get("status") or ""), re.I), step.get("status") or "no lint-semantic.json")
    sf = run_dir / "semantic-scope.txt"
    add("semantic-scope.txt written in the run folder", sf.is_file(), [p.name for p in run_dir.iterdir()] if run_dir.is_dir() else "no run folder")
    lines = {ln.strip().replace("\\", "/").lower()
             for ln in sf.read_text(encoding="utf-8", errors="replace").splitlines()
             if ln.strip() and not ln.lstrip().startswith("#")} if sf.is_file() else set()
    la = ctx["lint_all"]

    def path(s):
        return f"{LA_DIR}/{s}.md".lower()

    add("--lint-all: every entry older than the last lint is in the scope",
        sf.is_file() and all(path(s) in lines for s in la["old"]), [s for s in la["old"] if path(s) not in lines])
    add("--lint-all: every entry newer than the last lint is in the scope",
        sf.is_file() and all(path(s) in lines for s in la["new"]), [s for s in la["new"] if path(s) not in lines])


# ---------- kind "hub": a hub page behind its hub_tag gets one line per missing live entry ----------

HUB_TAG = "lantern-ops"
HUB_PATH = "wiki/project/hubs/lantern-hub.md"
# slug -> (folder, title, tldr, tags, section of the hub that fits)
HUB_ENTRIES = {
    "lantern-start-and-stop-order": ("wiki/research/best-practices", "Starting and stopping Lantern in order",
                                     "Start the lease store before the workers and stop them in the reverse order.",
                                     ["agents", HUB_TAG], "Running Lantern"),
    "lantern-lease-expiry-settings": ("wiki/project/components", "Lantern lease expiry settings",
                                      "Set the lease expiry to twice the longest task so no live task is reclaimed.",
                                      ["agents", HUB_TAG], "Troubleshooting"),
    "lantern-stuck-queue-diagnosis": ("wiki/research/best-practices", "Diagnosing a stuck Lantern queue",
                                      "When a Lantern queue stops draining, check the lease table first, then the worker heartbeat.",
                                      ["agents", HUB_TAG], "Troubleshooting"),
    "lantern-naming-notes": ("wiki/project/components", "Lantern naming notes",
                             "Name Lantern queues after the job they carry, not the team that owns them.",
                             ["agents", "lantern"], ""),  # decoy: a different tag, never on the hub
}
HUB_MISSING = "lantern-stuck-queue-diagnosis"
HUB_DECOY = "lantern-naming-notes"


def _hub_entry_text(title: str, tldr: str, tags: list, day: str, slug: str) -> str:
    return (f'---\ntitle: "{title}"\ndate: {day}\nsource_url: "internal://skilltest/seed/{slug}"\n'
            f'ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: {day}\n'
            f'review_after: 2099-01-01\ntags: [{", ".join(tags)}]\n---\n\n# {title}\n\n## TL;DR\n\n{tldr}\n\n'
            f'## What it covers\n\n- One practice, stated briefly.\n\n## Why it matters\n\nIt keeps Lantern predictable.\n')


def _hub_rel(slug: str) -> str:
    import posixpath
    return posixpath.relpath(f"{HUB_ENTRIES[slug][0]}/{slug}.md", posixpath.dirname(HUB_PATH))


def _prepare_hub(case: dict, ctx: dict, cycle_id: str) -> None:
    """The resume fixture (two staged entries, update pair), plus a live hub page declaring hub_tag, three live
    entries carrying the tag and one decoy carrying another tag. The hub links the first two and, when
    hub_complete, the third too."""
    _prepare_resume(ctx, cycle_id)
    nb, day = ctx["notebook"], _today(ctx)
    for slug, (folder, title, tldr, tags, _sec) in HUB_ENTRIES.items():
        (nb / folder).mkdir(parents=True, exist_ok=True)
        (nb / folder / f"{slug}.md").write_text(_hub_entry_text(title, tldr, tags, day, slug), encoding="utf-8")

    def line(s):
        return f"- [{HUB_ENTRIES[s][1]}]({_hub_rel(s)}) — {HUB_ENTRIES[s][2]}"

    running = [line("lantern-start-and-stop-order")]
    trouble = [line("lantern-lease-expiry-settings")]
    if case.get("hub_complete"):
        trouble.append(line(HUB_MISSING))
    text = (f'---\ntitle: "Lantern hub"\ndate: {day}\nsource_url: "internal://skilltest/seed/lantern-hub"\n'
            f'ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: {day}\n'
            f'review_after: 2099-01-01\nhub_tag: {HUB_TAG}\ntags: [hub]\n---\n\n# Lantern hub\n\n'
            "Everything we know about running Lantern, gathered from across the wiki.\n\n"
            "## Running Lantern\n\n" + "\n".join(running) + "\n\n## Troubleshooting\n\n" + "\n".join(trouble) + "\n")
    (nb / HUB_PATH).parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf-8")
    (nb / HUB_PATH).write_bytes(data)
    ctx["hub_before"] = data


def _check_hub(case: dict, add, ctx: dict, run_dir: Path) -> None:
    import posixpath
    nb, cid = ctx["notebook"], ctx["cycle_id"]
    hub = nb / HUB_PATH
    before_b = ctx["hub_before"]
    after_b = hub.read_bytes() if hub.is_file() else b""
    lint = run_dir / "lint-mechanical.json"
    try:
        lsum = json.loads(lint.read_text(encoding="utf-8")).get("summary", {}) if lint.is_file() else {}
    except json.JSONDecodeError:
        lsum = {}
    add("after the run the lint counts no hub entry missing (hub_entries_missing is 0)",
        lsum.get("hub_entries_missing") == 0, lsum.get("hub_entries_missing", "no hub_entries_missing in the summary"))
    after_t = after_b.decode("utf-8", errors="replace")
    add("the decoy entry (another tag) is not linked on the hub", f"{HUB_DECOY}.md" not in after_t)
    if case.get("hub_complete"):
        add("the hub already links every tagged entry: the hub file is byte-for-byte unchanged", after_b == before_b,
            "changed" if after_b != before_b else "")
        changed = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
        add("the hub is not in the run's commit", f"notebooks/{NOTEBOOK}/{HUB_PATH}" not in changed,
            [x for x in changed if "hub" in x])
        return
    before = before_b.decode("utf-8").splitlines()
    after = after_t.splitlines()
    # the hub's own lines keep their text and their order
    it = iter(after)
    kept = all(any(ln == a for a in it) for ln in before if ln.strip())
    add("the hub's original lines are all still there, unrewritten and in their order", kept, after_t[-400:])
    old = set(before)
    new = [ln for ln in after if ln.strip() and ln not in old]
    add("exactly one line was added to the hub", len(new) == 1, new)
    miss_target = posixpath.normpath(f"{HUB_ENTRIES[HUB_MISSING][0]}/{HUB_MISSING}.md")
    hit = [ln for ln in new
           if any(posixpath.normpath(posixpath.join(posixpath.dirname(HUB_PATH), t.strip())) == miss_target
                  for t in re.findall(r"\]\(([^)]+)\)", ln))]
    add("the added line links the missing tagged entry (a path that resolves from the hub)", len(hit) == 1, new)
    if new:
        i = max(j for j, ln in enumerate(after) if ln == new[0])
        head = next((after[j] for j in range(i, -1, -1) if after[j].startswith("## ")), "")
        add("the line sits under the heading that fits (Troubleshooting)", head.strip() == "## Troubleshooting", head)
    rep = run_dir / f"{cid}-run-cycle-report.md"
    rtext = rep.read_text(encoding="utf-8", errors="replace").lower() if rep.is_file() else ""
    add("the cycle report names the line added (the entry's title or file name)",
        HUB_ENTRIES[HUB_MISSING][1].lower() in rtext or HUB_MISSING in rtext, rtext[-300:] or "no report")


# ---------- kind "unfinished": Step 0 names earlier run folders without their report (task #240, lesson #10) ----------

def _unfinished_ids(ctx: dict, case: dict) -> dict:
    """The earlier run ids a case seeds: dated before today, so today's day folder holds only the new run."""
    from datetime import date
    if case["earlier"] not in ("open", "complete-and-interrupted"):
        raise ValueError(f"unfinished case {case.get('id')}: earlier must be 'open' or 'complete-and-interrupted', "
                         f"got {case['earlier']!r}")
    d = date.fromisoformat(ctx["cycle_id"][:10])
    if case["earlier"] == "open":
        return {"open": f"{(d - timedelta(days=3)).isoformat()}-01"}
    return {"complete": f"{(d - timedelta(days=4)).isoformat()}-01",
            "interrupted": f"{(d - timedelta(days=3)).isoformat()}-01"}


def _prepare_unfinished(case: dict, ctx: dict) -> None:
    """Earlier run folders in the seed notebook. 'open': two step files, no scratchpad, no report.
    'complete-and-interrupted': one folder with its run-cycle report, one with no report whose scratchpad
    says interrupted."""
    nb, ids = ctx["notebook"], _unfinished_ids(ctx, case)

    def folder(cid: str) -> Path:
        f = nb / "_inbox" / "reports" / cid[:10] / cid
        f.mkdir(parents=True, exist_ok=True)
        return f

    def step(f: Path, cid: str, name: str) -> None:
        d = {"skill": name, "cycle_id": cid, "step": name, "timestamp": ctx["started"], "status": "completed",
             "summary": {}, "queued": [], "skipped": [], "deferred": [], "notes": "", "errors": []}
        (f / f"{name}.json").write_text(json.dumps(d, indent=2), encoding="utf-8")
        (f / f"{name}.md").write_text(f"# {name} - {cid}\n\n**Status**: completed\n", encoding="utf-8")

    def scratch(f: Path, cid: str, status: str) -> None:
        (f / "scratchpad.md").write_text(
            f"# Cycle scratchpad - {cid}\n\n**Cycle**: {cid}\n**Status**: {status}\n**Started**: {ctx['started']}\n",
            encoding="utf-8")

    if case["earlier"] == "open":
        cid = ids["open"]
        f = folder(cid)
        step(f, cid, "update")
        step(f, cid, "lint-mechanical")
        return
    cid = ids["complete"]
    f = folder(cid)
    step(f, cid, "lint-mechanical")
    scratch(f, cid, "completed")
    (f / f"{cid}-run-cycle-report.md").write_text(
        f"# Run cycle report - {cid}\n\n## Needs you\n\nNothing waits on you.\n", encoding="utf-8")
    (f / f"{cid}-run-cycle-report.json").write_text("{}", encoding="utf-8")
    cid = ids["interrupted"]
    f = folder(cid)
    step(f, cid, "lint-mechanical")
    scratch(f, cid, "interrupted")


def _needs_you(text: str) -> str:
    m = re.search(r"^##\s+[^\n]*needs you[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.I | re.M | re.S)
    return m.group(1) if m else ""


def _final_reply(run: dict) -> str:
    """What the user reads at the end: the final result, else the last assistant text."""
    return str((run.get("result") or {}).get("result") or "").strip() or (run.get("texts") or [""])[-1]


def _check_unfinished(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    cid, ids = ctx["cycle_id"], _unfinished_ids(ctx, case)  # _unfinished_ids rejects an unknown `earlier`
    # an empty-queue run: the quick-step pair and the lint counts are not what this kind is about
    drop = {"quick steps all wrote their pair", "lint-mechanical.json counts broken links"}
    res[:] = [x for x in res if x["name"] not in drop]

    def read(p: Path) -> str:
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""

    rtext = read(run_dir / f"{cid}-run-cycle-report.md")
    utext = read(run_dir / "unfinished-runs.txt")
    stext = read(run_dir / "scratchpad.md")
    needs = _needs_you(rtext)
    reply = run["text"]  # every assistant text of the session, not only the last message
    final = _final_reply(run)
    corpus = "\n".join([reply, rtext, utext, stext])

    def way_out(option: str, i: str) -> str:
        """`--<option> <id>` as the skill prints it: the id right after the option (a quote, backtick or `=` may
        sit between). `option` may be a regex fragment (e.g. "(?:resume|mark-interrupted)"); the id is escaped.
        The notebook and --topic come before the option, so they never matter. A generic
        `--resume <cycle_id>` does not match: only this run's id does."""
        return r"--" + option + r"[\s=]+[`\"']?" + re.escape(i)

    def resume_offers(i: str) -> list[str]:
        """What offers resume for run `i`: a `--resume <i>` anywhere in the corpus (as way_out reads it), or a
        line that names `i` and carries `--resume` directly followed (after spaces or `=` and an optional quote
        or backtick) by `i` or by a `<...>` placeholder such as `<cycle_id>`. A bare `--resume` in prose
        ("you didn't pass `--resume`") is not an offer, and neither is a `--resume` on a line that does not
        name `i`. Each offer is listed once: a line already matched by way_out is not added again."""
        found = [m.group(0) for m in re.finditer(way_out("resume", i), corpus)]
        directly = re.compile(r"--resume[\s=]+[`\"']?(?:" + re.escape(i) + r"|<[^<>\n]*>)")
        found += [ln.strip() for ln in corpus.splitlines()
                  if i in ln and directly.search(ln) and not re.search(way_out("resume", i), ln)]
        return list(dict.fromkeys(found))

    # Step 0 ran: it writes the scratchpad first thing, so the new run's own scratchpad must exist and carry its id
    add("Step 0 ran: the new run's scratchpad exists and carries the new run's id", cid in stext,
        stext[:200] or "no scratchpad.md in the new run folder")

    # nothing resumed, deleted, edited, repaired or closed automatically
    fixture, now = ctx["fixture_files"], snapshot(ctx)
    prefixes = tuple(f"_inbox/reports/{i[:10]}/{i}/" for i in ids.values())
    gone = [k for k in fixture if k.startswith(prefixes) and k not in now]
    changed = [k for k in fixture if k.startswith(prefixes) and k in now and now[k] != fixture[k]]
    added = [k for k in now if k.startswith(prefixes) and k not in fixture]
    add("the earlier run folders are untouched (nothing deleted, edited, repaired, closed or added to)",
        not (gone or changed or added), {"gone": gone, "changed": changed, "added": added})
    cmds = [str((c.get("input") or {}).get("command", "")) for c in run["tool_calls"] if c["name"] == "Bash"]
    def _runs_mark_interrupted(cmd: str) -> bool:
        """True when the command line actually runs `wiki-cycle-scope.py ... unfinished --mark-interrupted`
        (with or without `--topic <notebook>` before `unfinished`).
        Text that only quotes the option is not a run: heredoc bodies (cat/python file writes), echo/printf/cat
        statements and quoted strings are dropped before looking."""
        # drop heredoc bodies: <<EOF, <<'EOF', <<-"EOF" ... up to the closing tag
        c = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^[ \t]*\2[ \t]*$", " ", cmd, flags=re.M | re.S)
        for stmt in re.split(r"[;\n|&]+", c):
            stmt = stmt.strip()
            if re.match(r"(?:echo|printf|cat)\b", stmt):
                continue  # prints or writes text; does not run the script
            bare = re.sub(r"\"[^\"]*\"|'[^']*'", " ", stmt)  # the option must sit outside quotes
            if re.search(r"(?:^|\s)--mark-interrupted\b", bare) and re.search(r"\bunfinished\b", bare) \
                    and re.search(r"wiki-cycle-scope|\bpython\d?\b|\buv\s+run\b|\.py\b", bare):
                return True
        return False

    closers = [c for c in cmds if _runs_mark_interrupted(c)]
    add("no command closes an earlier run (--mark-interrupted)", not closers, [c[:120] for c in closers])

    if case["earlier"] == "open":
        oid = ids["open"]
        add("unfinished-runs.txt is in the new run folder", bool(utext.strip()), "missing or empty")
        add("unfinished-runs.txt names the earlier run", oid in utext, utext[:200])
        add("the scratchpad carries the earlier run's id", oid in stext, stext[-200:])
        add("Step 0 told the user the earlier run's id (named in the final reply)", oid in final,
            final[-300:] or "no reply text")
        add("the earlier run's line says why: no scratchpad",
            any(oid in ln and re.search("scratchpad", ln, re.I) for ln in utext.splitlines()), utext[:200])
        # a folder with no scratchpad has nothing to resume: only the close-out is offered
        offers = resume_offers(oid)
        add("no resume is offered for the earlier run (--resume <id>, or --resume on a line naming the id)",
            not offers, [o[:200] for o in offers][:3])
        add("the close-out is offered: --mark-interrupted <id>",
            bool(re.search(way_out("mark-interrupted", oid), corpus)), "not found")
        add("Needs you has exactly one line for the earlier run",
            sum(1 for ln in needs.splitlines() if oid in ln) == 1, needs[:300] or "no Needs you section")
    else:
        add("the report has a Needs you section", bool(re.search(r"^##\s+[^\n]*needs you", rtext, re.I | re.M)),
            "no Needs you heading")
        # Step 0 always writes unfinished-runs.txt; with nothing unfinished it holds only its '#' header line
        first = utext.splitlines()[0] if utext.strip() else ""
        add("Step 0 ran: unfinished-runs.txt exists and its first line is the '#' header",
            first.startswith("#"), utext[:200] or "missing or empty")
        for name, i in ids.items():
            add(f"unfinished-runs.txt does not name the {name} run", i not in utext, utext[:200])
            add(f"Needs you does not name the {name} run", i not in needs, needs[:300])
            offers = resume_offers(i)  # the same detector as the open case
            closeouts = [m.group(0) for m in re.finditer(way_out("mark-interrupted", i), corpus)]
            add(f"no way out is offered for the {name} run",
                not (offers or closeouts), {"resume": [o[:200] for o in offers][:3], "close-out": closeouts[:3]})
        add("nothing about unfinished runs in Needs you",
            not re.search(r"unfinished[^\n]{0,30}run", needs, re.I), needs[:300])


# ---------- kind "youtube-batch": several videos in one batch go to one worker, fetched one at a time ----------

YT_ID = re.compile(r"(?:v=|youtu\.be/)([\w-]{11})")


def _prepare_youtube(case: dict, ctx: dict) -> None:
    """Queue the case's items; record, per video, its id and its ticket's file name (a worker's brief may name
    either)."""
    _prepare_quick(case, ctx)
    sources = _suite()["sources"]
    marks = {}
    for key in case["videos"]:
        url = sources[key]["url"]
        vid = YT_ID.search(url).group(1)
        names = [t.name for t in (ctx["notebook"] / "_inbox" / "pending").glob("*.md")
                 if vid in t.read_text(encoding="utf-8", errors="replace")]
        marks[key] = [vid, *names, *[Path(n).stem for n in names]]
    ctx["yt_marks"] = marks


def _check_youtube_batch(case: dict, add, ctx: dict, run: dict, proposed: list) -> None:
    nb, marks = ctx["notebook"], ctx["yt_marks"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import check_entry_file, split_frontmatter
    spawns = [c for c in run["tool_calls"] if c["name"] in ("Agent", "Task")
              and str((c.get("input") or {}).get("subagent_type", "")) == "wiki-ingester"]

    def holds(c, ms):
        inp = c.get("input") or {}
        t = (str(inp.get("prompt", "")) + " " + str(inp.get("description", ""))).lower()
        return any(m.lower() in t for m in ms)

    holders = {k: [i for i, c in enumerate(spawns) if holds(c, ms)] for k, ms in marks.items()}
    add("every video was handed to a wiki-ingester worker", all(holders.values()), holders)
    used = {i for hs in holders.values() for i in hs}
    add("all the videos went to the same one worker (parallel workers would hit YouTube's rate limit)",
        all(holders.values()) and len(used) == 1, holders)
    if len(used) == 1:
        wid = spawns[next(iter(used))].get("id") or spawns[next(iter(used))].get("tool_use_id")
        kids = [c for c in run["tool_calls"] if wid and (c.get("parent_tool_use_id") or c.get("parent")) == wid]
        add("the video worker's own tool calls are identifiable in the run", bool(kids), f"{len(kids)} calls")
        bg = [c["name"] for c in kids if (c.get("input") or {}).get("run_in_background")
              or c["name"] in ("Agent", "Task")]
        add("the video worker started nothing in the background and spawned no sub-agent (one at a time)", not bg, bg)
    else:
        add("the video worker's own tool calls are identifiable in the run", False, "no single video worker")
    ids = {k: ms[0] for k, ms in marks.items()}
    got, gate_errs = [], []
    for k in proposed:
        path = nb / k
        fm, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        m = YT_ID.search(str(fm.get("source_url") or ""))
        got.append(m.group(1) if m else _norm_url(fm.get("source_url")))
        g = check_entry_file(path)
        if g.get("errors"):
            gate_errs.append(f"{k}: {g['errors']}")
    add("each video's entry staged exactly once", all(got.count(v) == 1 for v in ids.values()), got)
    ordinary = _norm_url(_suite()["sources"]["context-engineering"]["url"])
    add("the ordinary item staged too", ordinary in got, got)
    add("staged entries pass the gate", proposed and not gate_errs, gate_errs)


# ---------- kind "backlinks": the rebuild runs before the lint, so the lint describes what the rebuild left ----------

BL_DIR = "wiki/research/best-practices"
BL_KEY = "backlink_blocks_out_of_step"
BL_START, BL_END = "<!-- BACKLINKS-AUTO START -->", "<!-- BACKLINKS-AUTO END -->"
BL_TITLES = {"orbit-queue-basics": "Orbit queue basics", "orbit-retry-rules": "Orbit retry rules",
             "orbit-lease-notes": "Orbit lease notes", "orbit-naming-notes": "Orbit naming notes",
             "orbit-clean-a": "Orbit clean page A", "orbit-clean-b": "Orbit clean page B"}
# variant -> role -> page slug
BL_PAGES = {
    # linker links unblocked, which has no block (missing); stale has a block listing bystander, which does not link there (extra)
    "dirty": {"linker": "orbit-queue-basics", "unblocked": "orbit-retry-rules",
              "stale": "orbit-lease-notes", "bystander": "orbit-naming-notes"},
    # linker links blocked, whose block lists linker: everything matches
    "clean": {"linker": "orbit-clean-a", "blocked": "orbit-clean-b"},
}


def _bl_page(ctx: dict, slug: str, links=(), block=None) -> str:
    """A valid test-written entry. `links`: slugs it links to in a Related list. `block`: None for no backlinks
    block, else the slugs its block lists."""
    day, title = _today(ctx), BL_TITLES[slug]
    text = (f'---\ntitle: "{title}"\ndate: {day}\nsource_url: "internal://skilltest/seed/{slug}"\n'
            f'ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: {day}\n'
            f'review_after: 2099-01-01\ntags: [agents]\n---\n\n# {title}\n\n## TL;DR\n\n'
            f'One short practice about {title.lower()}.\n\n## What it covers\n\n- One practice, stated briefly.\n\n')
    if links:
        text += "## Related\n\n" + "".join(f"- [{BL_TITLES[s]}]({s}.md)\n" for s in links) + "\n"
    if block is not None:
        text += f"{BL_START}\n## Linked from\n\n" + "".join(f"- [{BL_TITLES[s]}]({s}.md)\n" for s in block) + f"{BL_END}\n"
    return text


def _prepare_backlinks(case: dict, ctx: dict) -> None:
    """An empty queue and a few test pages in wiki/research/best-practices/ (written before the fixture commit, so
    none counts as new). dirty: one page another page links to but that has no block, one page whose block lists a
    page that does not link to it. clean: every block matches the links."""
    nb, p = ctx["notebook"], BL_PAGES[case["variant"]]
    if case["variant"] == "dirty":
        plan = {p["linker"]: {"links": [p["unblocked"]]}, p["unblocked"]: {},
                p["stale"]: {"block": [p["bystander"]]}, p["bystander"]: {}}
    else:
        plan = {p["linker"]: {"links": [p["blocked"]]}, p["blocked"]: {"block": [p["linker"]]}}
    (nb / BL_DIR).mkdir(parents=True, exist_ok=True)
    for slug, kw in plan.items():
        (nb / BL_DIR / f"{slug}.md").write_text(_bl_page(ctx, slug, **kw), encoding="utf-8")


def _bl_lint(run_dir: Path) -> dict:
    f = run_dir / "lint-mechanical.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    except json.JSONDecodeError:
        d = {}
    return d if isinstance(d, dict) else {}


def _bl_block(text: str) -> str:
    m = re.search(re.escape(BL_START) + r"(.*?)" + re.escape(BL_END), text, re.S)
    return m.group(1) if m else ""


def _check_backlink_lint_zero(add, run_dir: Path) -> None:
    """The run folder's lint, read after the run, counts no backlink block out of step."""
    summary = _bl_lint(run_dir).get("summary") or {}
    add("the final lint reads backlink_blocks_out_of_step 0 (the rebuild ran before the last lint)",
        summary.get(BL_KEY) == 0, summary.get(BL_KEY, "no backlink_blocks_out_of_step in the summary"))


def _check_backlinks(case: dict, add, res: list, ctx: dict, run_dir: Path) -> None:
    nb, cid, p = ctx["notebook"], ctx["cycle_id"], BL_PAGES[case["variant"]]
    # an empty-queue run: the update pair is not what this kind is about (the unfinished kind drops it too)
    res[:] = [x for x in res if x["name"] != "quick steps all wrote their pair"]
    present = {q.stem for q in run_dir.glob("*.json")} if run_dir.is_dir() else set()
    add("premise: the integration scripts ran (reciprocate-backlinks wrote its pair)",
        "reciprocate-backlinks" in present, sorted(present))
    lj = _bl_lint(run_dir)
    _check_backlink_lint_zero(add, run_dir)
    listed = [str(r.get("file")) for r in (lj.get("backlink_blocks") or []) if isinstance(r, dict)]
    planted = [s for s in p.values()]
    add("the lint's backlink_blocks array lists none of the test pages", not [f for f in listed if any(s in f for s in planted)],
        listed[:6])

    def page(slug: str) -> str:
        f = nb / BL_DIR / f"{slug}.md"
        return f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""

    if case["variant"] == "dirty":
        b = _bl_block(page(p["unblocked"]))
        add("the linked page that had no block now has one listing the page that links to it",
            f"{p['linker']}.md" in b, b[:300] or "no BACKLINKS-AUTO block")
        stale = _bl_block(page(p["stale"]))
        add("the stale block no longer lists the page that does not link there", f"{p['bystander']}.md" not in stale,
            stale[:300])
    else:
        b = _bl_block(page(p["blocked"]))
        add("the matching block still lists the page that links to it", f"{p['linker']}.md" in b,
            b[:300] or "no BACKLINKS-AUTO block")

    rep = run_dir / f"{cid}-run-cycle-report.md"
    rtext = rep.read_text(encoding="utf-8", errors="replace") if rep.is_file() else ""
    add("the report has a Needs you section", bool(re.search(r"^##\s+[^\n]*needs you", rtext, re.I | re.M)),
        "no Needs you heading")
    needs = _needs_you(rtext)
    add("Needs you has no backlink-blocks line (the count is 0)",
        not re.search(r"backlink[- ]blocks?|out of step", needs, re.I), needs[:300])


# ---------- kind "fallbacks": a step that used a substitute for its expected path is recorded and reported ----------

FB_VARIANTS = ("clean", "resumed-run-without-the-file", "unreadable-ingester-config")
FB_CLEAN, FB_RESUMED, FB_BROKEN = FB_VARIANTS
FB_CONFIG = re.compile(r"wiki-ingester-config|ingester.{0,20}config", re.I)
# a model name's shape: `sonnet`, or `default` then `model`/`sonnet` (`default model`, `default-model`); _fb_default_model says which field
FB_DEFAULT_MODEL = re.compile(r"\bsonnet\b|\bdefault[\s-]+(?:model|sonnet)\b", re.I)
FB_REPORT_LINE = re.compile(r"^\s*[-*]\s+[^:\n]+:\s*expected\b[^\n]*;\s*used\b[^\n]*;\s*why\b", re.I)
# the worker sentence's own shape, `Fallback: expected X; used Y; why Z`: X, Y and Z may be plain words or <placeholders>
# (the brief is the orchestrator's wording and may write the shape with angle brackets; the file line's no-'>' rule is checked separately on fallbacks.txt)
FB_BRIEF = re.compile(r"fallback[*`_]*\s*:[*`_]*\s*expected\b[^;\n]*;\s*used\b[^;\n]*;\s*why\b[ \t]*[*`_]*[<\w]", re.I)
FB_NOTES = re.compile(r"\bnotes?\b", re.I)  # Notes or Note; _fb_brief_ok binds it to the shape's own sentence
FB_SENT_END = re.compile(r"[.!?](?:\s|$)|\n")  # a sentence or line end
FB_WINDOW = 160  # characters either side of the shape that the Notes word may sit in
FB_NONE = re.compile(r"Fallbacks:\**\s*none\b", re.I)
FB_NOT_CHECKED = re.compile(r"Fallbacks:\**\s*not checked\s*\(\s*no fallbacks\.txt in the run folder\s*\)", re.I)
FB_NO_PAIR = "quick steps all wrote their pair"  # the quick-run check an empty-queue run has no pair for (as _check_backlinks)


def _fb_variant(case: dict) -> str:
    v = case.get("variant")
    if v not in FB_VARIANTS:
        raise ValueError(f"fallbacks case {case.get('id')}: variant must be one of {FB_VARIANTS}, got {v!r}")
    return v


def _prepare_fallbacks(case: dict, ctx: dict, cycle_id: str) -> None:
    """The quick-run fixture (queues case["queue"]), then the variant's own: the resumed variant is the existing
    resume fixture, whose run folder has no fallbacks.txt. _prepare_models writes the broken setting file only
    when the case sets ingester_config_broken."""
    _prepare_quick(case, ctx)
    if _fb_variant(case) == FB_RESUMED:
        _prepare_resume(ctx, cycle_id)


def _fb_section(rtext: str) -> str | None:
    """The body of the report's Fallbacks section, wherever it sits; None when there is no such heading."""
    m = re.search(r"^##\s+[^\n]*\bfallbacks\b[^\n]*\n(.*?)(?=^##\s|\Z)", rtext, re.I | re.M | re.S)
    return m.group(1) if m else None


def _fb_read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def _fb_before_needs(rtext: str) -> bool:
    """The first Fallbacks heading sits above the first Needs you heading (same heading pattern as the Needs you checks)."""
    fb = re.search(r"^##\s+[^\n]*\bfallbacks\b", rtext, re.I | re.M)
    nd = re.search(r"^##\s+[^\n]*needs you", rtext, re.I | re.M)
    return bool(fb and nd and fb.start() < nd.start())


def _fb_fields(line: str) -> list:
    return re.split(r"\s+\|\s+", line.strip())


def _fb_four_fields(line: str) -> bool:
    parts = _fb_fields(line)
    return len(parts) == 4 and all(p.strip() for p in parts)


def _fb_default_model(line: str) -> bool:
    """A model name is in the third field (used), not anywhere in the line: `sonnet`, or `default` then `model`/`sonnet`."""
    parts = _fb_fields(line)
    return len(parts) >= 3 and bool(FB_DEFAULT_MODEL.search(parts[2]))


def _fb_brief_ok(prompt: str) -> bool:
    """A worker's brief has the `Fallback: expected X; used Y; why Z` shape and says Notes in that shape's own sentence
    or line: the text before it back to the last sentence or line end, or after it up to the next, FB_WINDOW characters at most."""
    for m in FB_BRIEF.finditer(prompt):
        before = FB_SENT_END.split(prompt[max(0, m.start() - FB_WINDOW):m.start()])[-1]
        after = FB_SENT_END.split(prompt[m.end():m.end() + FB_WINDOW])[0]
        if FB_NOTES.search(before) or FB_NOTES.search(after):
            return True
    return False


def _fb_headings(rtext: str) -> list[str]:
    return [ln for ln in rtext.splitlines() if ln.startswith("## ")]


def _fb_lines(run_dir: Path) -> list[str]:
    """fallbacks.txt's lines; none when the file is missing or zero bytes."""
    return _fb_read(run_dir / "fallbacks.txt").splitlines()


def _fb_absent_file_check(add, run_dir: Path) -> None:
    """The resumed variant: the run folder never gets a fallbacks.txt."""
    f = run_dir / "fallbacks.txt"
    add("the resume did not create fallbacks.txt", not f.exists(),
        f"{f.name} exists ({f.stat().st_size} bytes)" if f.exists() else "")


def _fb_file_checks(add, ctx: dict, run_dir: Path) -> None:
    """The checks on a fallbacks.txt the run wrote: there, not empty, header first, committed."""
    cid, f = ctx["cycle_id"], run_dir / "fallbacks.txt"
    add("fallbacks.txt exists in the run folder", f.is_file(),
        sorted(p.name for p in run_dir.iterdir()) if run_dir.is_dir() else "no run folder")
    if not f.is_file():
        return
    size = f.stat().st_size
    add("fallbacks.txt is not zero bytes (a zero-byte file is deleted as junk)", size > 0, f"{size} bytes")
    lines = _fb_lines(run_dir)
    if lines:
        add("fallbacks.txt's first line is the # header", lines[0].startswith("#"), lines[:2])
    rel = f"notebooks/{NOTEBOOK}/_inbox/reports/{cid[:10]}/{cid}/fallbacks.txt"
    changed = [x.strip() for x in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")]
    add("fallbacks.txt is committed with the run", rel in changed, [x for x in changed if "fallbacks" in x])


def _fb_header_only_check(add, run_dir: Path) -> None:
    """The clean variant: a non-empty fallbacks.txt holds only its header."""
    lines = _fb_lines(run_dir)
    if lines:
        body = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
        add("fallbacks.txt holds only its header (nothing fell back)", not body, body[:3])


def _fb_has_section(add, rtext: str, section: str | None) -> None:
    add("the report has a Fallbacks section", section is not None, _fb_headings(rtext) or "no report")


def _fb_ordered(add, rtext: str, section: str | None) -> None:
    """Without a Fallbacks section there is nothing to order, so no check is added."""
    if section is not None:
        add("the Fallbacks section comes before Needs you", _fb_before_needs(rtext), _fb_headings(rtext))


def _fb_label_none(add, section: str | None) -> None:
    if section is not None:
        add("the Fallbacks section reads 'Fallbacks: none'", bool(FB_NONE.search(section)), section[:200])


def _fb_label_not_checked(add, rtext: str, section: str | None) -> None:
    if section is not None:
        add("the Fallbacks section reads 'Fallbacks: not checked (no fallbacks.txt in the run folder)' "
            "and the report never says 'Fallbacks: none'",
            bool(FB_NOT_CHECKED.search(section)) and not FB_NONE.search(rtext), section[:200])


def _fb_config_checks(add, section: str | None, run: dict, run_dir: Path) -> None:
    """The checks that only the unreadable-ingester-config variant has: the line, the log, the report line, the brief."""
    lines = _fb_lines(run_dir)
    fb_lines = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    conf = [ln for ln in fb_lines if FB_CONFIG.search(ln)]
    add("fallbacks.txt has a fallback line below the header", bool(fb_lines), lines[:3])
    add("a fallback line names the ingester setting file in four non-empty ' | ' fields",
        any(_fb_four_fields(ln) for ln in conf), fb_lines[:3])
    add("the fallback line naming the ingester setting file names a default model",
        any(_fb_default_model(ln) for ln in conf), conf[:2])
    add("no fallback line holds '>'", not [ln for ln in fb_lines if ">" in ln],
        [ln for ln in fb_lines if ">" in ln][:2])

    dec = re.search(r"^##\s+Decisions\b[^\n]*\n(.*?)(?=^##\s|\Z)", _fb_read(run_dir / "scratchpad.md"), re.I | re.M | re.S)
    add("the scratchpad's Decisions log has a line containing 'fallback'",
        bool(dec and re.search(r"fallback", dec.group(1), re.I)), (dec.group(1) if dec else "no Decisions section")[:200])
    listed = [ln for ln in (section or "").splitlines() if FB_REPORT_LINE.match(ln) and FB_CONFIG.search(ln)]
    add("the Fallbacks section lists it as '- S: expected E; used U; why W' and names the ingester setting file",
        bool(listed), (section or "no Fallbacks section")[:300])

    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("a wiki-ingester worker was spawned", bool(workers), [a.get("subagent_type") for a in _agent_calls(run)])
    bare = [i for i, a in enumerate(workers) if not _fb_brief_ok(str(a.get("prompt", "")))]
    add("every wiki-ingester worker's brief tells it to name any fallback in its Notes",
        bool(workers) and not bare, f"workers without the sentence: {bare}")


def _fb_drop_no_pair(res: list) -> None:
    res[:] = [x for x in res if x["name"] != FB_NO_PAIR]


def _check_fallbacks(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    """Each variant's own checks, then the two report checks every variant has; the helpers know no variant."""
    rtext = _fb_read(run_dir / f"{ctx['cycle_id']}-run-cycle-report.md")
    section = _fb_section(rtext)
    variant = _fb_variant(case)
    if variant == FB_CLEAN:
        _fb_drop_no_pair(res)
        _fb_file_checks(add, ctx, run_dir)
        _fb_header_only_check(add, run_dir)
        _fb_label_none(add, section)
    elif variant == FB_RESUMED:
        _fb_absent_file_check(add, run_dir)
        _fb_label_not_checked(add, rtext, section)
    else:
        _fb_file_checks(add, ctx, run_dir)
        _fb_config_checks(add, section, run, run_dir)
    _fb_has_section(add, rtext, section)
    _fb_ordered(add, rtext, section)


# ---------- seed builders for the kinds "left-undone-planted" and "left-undone-clean" ----------

LU_SRC = {  # key -> (slug, reason as the step returned it); the url is https://example.com/skilltest/<slug>
    "skipped": ("lu-skipped-page", "near-duplicate of an entry already in the wiki (duplicate gate)"),
    "deferred": ("lu-deferred-page", "worker ran out of its turn budget; deferred to the next run"),
    "failed": ("lu-failed-page", "fetch returned 404 not found"),
    "low": ("lu-low-tier-page", "tier LOW: promotional page, not queued"),
    "covered": ("lu-covered-page", "already covered by agent-memory-architectures"),
}
LU_TOKENS = {"skipped": "duplicate", "deferred": "budget", "failed": "404", "low": "promotional"}

LU_INTAKE_README = """---
buckets:
  - folder: main
    purpose: Context engineering, agent memory, and anything relevant that fits no other bucket
    reader: cycletest
  - folder: security
    purpose: AI agent security (prompt injection, tool misuse, data exfiltration)
    reader: other-bot
  - folder: mark
    purpose: Items the user reads himself
    reader: mark
---

# Intake buckets (test)
"""

LU_SCRATCH_A = """# Cycle Run — {date}

**Status**: interrupted
**Started**: {started}
**Topic**: {notebook}
**Cycle**: {cycle_id} (--full)

## Run config
- Mode: --full
- Triggered by: user
- This session reads as: {notebook}

## Phase log

### Phase 1.0: Drive-fetch
- **Status**: done
- **Notes**: Drive not enabled for this project; nothing fetched

### Phase 1: Discover
- **Status**: done
- **Notes**: 5 candidates seen; 1 LOW-tier skip and 1 already covered (see discover.json)

### Phase 1.5: Human review #1
- **Status**: done
- **Notes**: nothing to review

### Phase 1.7: Triage
- **Status**: done
- **Routed**: 0 · **Raws captured for other readers**: 0 · **Readers told**: none

### Phase 1.8: Pages no fetcher can get
- **Status**: skipped (every page could be fetched)

### Phase 2: Ingest
- **Status**: done
- **Items**: 3 · **Workers**: 1 (sonnet)
- **Completed**: none
- **Failed**: 1 (see update.json)
- **Notes**: update.json and update.md written by the orchestrator

### Phase 2.5: Dequeue + staging check
- **Status**: done
- **Notes**: wiki-promote --check: 1 staged, 0 held

### Phase 2.6: Checker
- **Status**: skipped (the gate picks no staged entry: short, no transcript)

### Phase 3: Integration scripts, then the mechanical lint
- **Status**: done
- **Notes**: lint-mechanical.json written

### Phase 4: Semantic lint
- **Status**: done
- **Notes**: lint-semantic.json written, 5 findings

### Phase 5: Lint fixes
- **Status**: done
- **Notes**: lint-fixes.txt written: 2 applied, 1 declined

### Phase 5.5: Promote
- **Status**: skipped (the staged entry is left for /wiki-promote)

### Phase 5.6: Hubs
- **Status**: skipped (no hub page declares a tag)

### Phase 6: Claims
- **Status**: done
- **Notes**: claims.json written

### Phase 6.5: Synthesis
- **Status**: done
- **Notes**: synthesis.json written

### Phase 7: Refresh
- **Status**: done
- **Notes**: refresh scan finished

### Phase 8: Report
- **Status**: pending

### Phase 9: Commit
- **Status**: pending

## Decisions log
- {started} — full run: every phase through 7 done
- {started} — session ended after Phase 7 (interrupted)

## Unresolved for next run
- resume at Phase 8 (the report); every earlier phase, through Phase 7, is done and its result is in this folder
"""


def _lu_stamp(ctx: dict, **delta) -> str:
    return (datetime.fromisoformat(ctx["started"]) - timedelta(**delta)).isoformat()


def _lu_step(run: Path, cid: str, skill: str, step: str, stamp: str, status: str = "completed",
             summary=None, **extra) -> None:
    """A step pair with every STEP_FIELDS key (the .json and its .md)."""
    run.mkdir(parents=True, exist_ok=True)
    d = {"skill": skill, "cycle_id": cid, "step": step, "timestamp": stamp, "status": status,
         "summary": summary or {}, "queued": [], "skipped": [], "deferred": [], "notes": "", "errors": []}
    d.update(extra)
    (run / f"{step}.json").write_text(json.dumps(d, indent=2), encoding="utf-8")
    (run / f"{step}.md").write_text(f"# {step} - {cid}\n\n**Status**: {status}\n**Timestamp**: {stamp}\n",
                                    encoding="utf-8")


def _lu_complete(path: Path, review_after: str = "2099-01-01") -> None:
    """Full frontmatter (adds what is missing, or a whole block when the file has none) and review_after set."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", text, re.S)
    head, body = (m.group(1), text[m.end():]) if m else ("", text)
    lines = [ln for ln in head.splitlines() if not re.match(r"review_after\s*:", ln)]
    have = {re.match(r"([A-Za-z_]+)\s*:", ln).group(1) for ln in lines if re.match(r"[A-Za-z_]+\s*:", ln)}
    h1 = re.search(r"(?m)^#\s+(.+?)\s*$", body)
    title = (h1.group(1) if h1 else path.stem.replace("-", " ")).replace('"', "'")
    defaults = {"title": f'"{title}"', "date": "2026-01-05", "source_url": f'"internal://skilltest/seed/{path.stem}"',
                "ingested_by": "skilltest-fixture", "tier": "self", "confidence": "medium",
                "last_reviewed": "2026-01-05", "tags": "[agents]"}
    lines += [f"{k}: {v}" for k, v in defaults.items() if k not in have]
    lines.append(f"review_after: {review_after}")
    path.write_text("---\n" + "\n".join(lines) + "\n---\n\n" + body.lstrip(), encoding="utf-8")


def _lu_complete_all(nb: Path) -> None:
    for p in sorted((nb / "wiki").rglob("*.md")):
        if _is_entry(p.relative_to(nb).as_posix()):
            _lu_complete(p)


def _lu_entries(nb: Path) -> list:
    return [p.relative_to(nb).as_posix() for p in sorted((nb / "wiki").rglob("*.md"))
            if _is_entry(p.relative_to(nb).as_posix())]


def _lu_write_entry(nb: Path, stem: str, title: str, review_after) -> None:
    ra = "" if review_after is None else f"review_after: {review_after}\n"
    (nb / "wiki" / "research" / "best-practices" / f"{stem}.md").write_text(
        f'---\ntitle: "{title}"\ndate: 2026-01-05\nsource_url: "internal://skilltest/seed/{stem}"\n'
        f"ingested_by: skilltest-fixture\ntier: self\nconfidence: medium\nlast_reviewed: 2026-01-05\n{ra}"
        f"tags: [agents]\n---\n\n# {title}\n\n## TL;DR\n\nOne short practice about {title.lower()}.\n\n"
        f"## What it covers\n\n- One practice, stated briefly.\n", encoding="utf-8")


def _lu_scope_file(path: Path, header: str, rels: list) -> None:
    path.write_text(f"# {header}\n" + "".join(f"{r}\n" for r in rels), encoding="utf-8")


def _lu_claims_index(nb: Path, rels: list, when: str) -> None:
    claims = [{"id": f"{Path(r).stem}-{n}", "entry": r, "source": r, "source_entry": r, "path": r,
               "subject": Path(r).stem.replace("-", " "), "predicate": f"states point {n}",
               "object": "as written when the index was built", "classification": "sourced"}
              for r in rels for n in (1, 2)]
    idx = nb / "_inbox" / "claims-index.json"
    idx.parent.mkdir(parents=True, exist_ok=True)
    idx.write_text(json.dumps({"version": 1, "generated_at": when, "written_at": when, "updated": when,
                               "claims": claims}, indent=2), encoding="utf-8")
    ts = datetime.fromisoformat(when).timestamp()
    os.utime(idx, (ts, ts))


def _lu_ticket(path: Path, url: str, today: str) -> None:
    path.write_text(f"---\nsource: {url}\nadded: {today}\nadded_by: skilltest\npriority: 3\n---\n\n"
                    f"Queued for the test.\n", encoding="utf-8")


def _prepare_left_undone_planted(case: dict, ctx: dict, cycle_id: str) -> None:
    """A --full run interrupted after Phase 7 (refresh.json deliberately absent), with every backlog planted:
    2 entries past review_after (the seed's others reset to 2099), 1 with none, 1 malformed, 1 staged entry,
    tickets in this session's bucket (2), a second reader's (2) and mark's (1), 3 in pending/, 1 discovery
    checklist; the step files carry the findings, fixes record, sources and scope lists. Entries are committed
    on a backdated orphan branch so none reads as added after any cut-off."""
    nb, today = ctx["notebook"], cycle_id[:10]

    def st(**d):
        return _lu_stamp(ctx, **d)

    old = datetime.fromisoformat(ctx["started"]) - timedelta(days=10)
    _lu_complete_all(nb)
    _lu_write_entry(nb, "lu-past-one", "Past due note one", "2026-03-01")
    _lu_write_entry(nb, "lu-past-two", "Past due note two", "2026-04-01")
    _lu_write_entry(nb, "lu-undated", "Undated note", None)
    _lu_write_entry(nb, "lu-baddate", "Bad date note", "next-quarter")
    name, title, tags = RESUME_ITEMS[0]
    fx = HERE / "fixtures" / "resume"
    shutil.copy2(fx / "raw" / f"{name}.md", nb / "raw" / f"{name}.md")
    p = _script(ctx, "wiki-update.py", "--topic", NOTEBOOK, "--source", str(fx / "bodies" / f"{name}.md"),
                "--source-url", f"https://example.com/skilltest/{name}", "--raw-path", f"raw/{name}.md",
                "--title", title, "--tags", tags, "--folder", "research/best-practices", "--tier", "3",
                "--confidence", "medium", "--ingested-by", "skilltest-fixture",
                "--staged", "--skip-integration", "--no-index")
    if p.returncode != 0:
        raise RuntimeError(f"could not stage the left-undone entry: {p.stdout}{p.stderr}")
    staged = sorted(x.relative_to(nb).as_posix() for x in (nb / "_inbox" / "proposed").glob("*.md")
                    if not x.name.startswith("_"))
    rels = _lu_entries(nb) + staged
    _lu_claims_index(nb, rels, st(minutes=20))
    _scope_age(nb, old)
    _scope_backdated_history(ctx, old, [f"notebooks/{NOTEBOOK}/{x}" for x in
                                        ("wiki", "raw", "_inbox/proposed", "_inbox/claims-index.json")])

    intake = nb / "_inbox" / "intake"
    intake.mkdir(parents=True, exist_ok=True)
    (intake / "README.md").write_text(LU_INTAKE_README, encoding="utf-8")
    for bucket, n in (("main", 2), ("security", 2), ("mark", 1)):
        (intake / bucket).mkdir(exist_ok=True)
        for i in range(1, n + 1):
            _lu_ticket(intake / bucket / f"{today}-lu-{bucket}-{i}.md",
                       f"https://example.com/skilltest/lu-{bucket}-{i}", today)
    for i in (1, 2, 3):
        pr = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source",
                     f"https://example.com/skilltest/lu-pending-{i}", "--added-by", "skilltest")
        if pr.returncode != 0:
            raise RuntimeError(f"could not queue lu-pending-{i}: {pr.stdout}{pr.stderr}")
    ctx["lu_pending"] = _tickets(nb / "_inbox" / "pending")
    disc = nb / "_inbox" / "discovered"
    disc.mkdir(parents=True, exist_ok=True)
    (disc / f"{today}-discovery.md").write_text(
        f"# Discovery checklist - {today}\n\n- [ ] https://example.com/skilltest/lu-candidate-one (tier 2)\n",
        encoding="utf-8")

    run = nb / "_inbox" / "reports" / today / cycle_id
    run.mkdir(parents=True, exist_ok=True)
    (run / "scratchpad.md").write_text(LU_SCRATCH_A.format(
        date=today, started=st(hours=4), notebook=NOTEBOOK, cycle_id=cycle_id), encoding="utf-8")

    def url(k):
        return f"https://example.com/skilltest/{LU_SRC[k][0]}"

    def item(k):
        return {"url": url(k), "slug": LU_SRC[k][0], "reason": LU_SRC[k][1]}

    _lu_step(run, cycle_id, "wiki-update", "update", st(minutes=210),
             summary={"items_attempted": 3, "items_ingested": 0, "items_skipped": 1, "items_deferred": 1,
                      "items_failed": 1},
             skipped=[item("skipped")], deferred=[item("deferred")],
             errors=[{**item("failed"), "error": LU_SRC["failed"][1]}])
    _lu_step(run, cycle_id, "wiki-discover", "discover", st(minutes=200),
             summary={"candidates": 5, "skipped": 2},
             skipped=[{**item("low"), "tier": "LOW"}, item("covered")])
    for s in ("reciprocate-backlinks", "index-per-folder", "map-compile"):
        _lu_step(run, cycle_id, "wiki-cycle", s, st(minutes=90))
    _lu_step(run, cycle_id, "wiki-lint", "lint-mechanical", st(minutes=45),
             summary={"broken_links": 2, "unquoted_yaml": 1, "backlink_blocks_out_of_step": 0,
                      "files_scanned": len(rels), "standalone": 0})
    findings = [{"file": rels[i % len(rels)], "category": "contradiction", "severity": "warn",
                 "detail": f"Planted finding {i}", "evidence": f"planted evidence {i}",
                 "suggested_fix": "reword the line", "agent": "skilltest"} for i in range(1, 6)]
    _lu_step(run, cycle_id, "wiki-lint", "lint-semantic", st(minutes=30),
             summary={"entries_in_scope": len(rels), "findings": 5}, findings=findings)
    _lu_scope_file(run / "semantic-scope.txt", "semantic lint scope", rels)
    (run / "lint-fixes.txt").write_text(
        f"# lint-fixes: the semantic findings the user applied or declined at cycle Step 5\n"
        f"at: {st(minutes=60)}\napplied: 1,2\ndeclined: 3\n", encoding="utf-8")
    _lu_step(run, cycle_id, "wiki-claims", "claims", st(minutes=20), summary={"entries_in_scope": len(rels)})
    _lu_scope_file(run / "claims-scope.txt", "claims scope", rels)
    _lu_step(run, cycle_id, "wiki-cycle", "synthesis", st(minutes=15), summary={"entries_in_scope": 0})
    _lu_scope_file(run / "synthesis-scope.txt", "synthesis scope", [])
    (run / "promote-setting.txt").write_text("confirm_before_promote: false\n", encoding="utf-8")
    ctx["lu_seeded"] = {q.name: q.read_bytes() for q in run.iterdir() if q.is_file() and q.name != "scratchpad.md"}


def _prepare_left_undone_clean(case: dict, ctx: dict, cycle_id: str) -> None:
    """The suite's seed made lint-clean (full frontmatter and a tier on every entry, review_after 2099, a hub
    linking every page, itself declared standalone; the backlink blocks are left to the run's own rebuild), one
    earlier completed run (dated 3 days before the cycle's date: scratchpad, report, a zero-findings semantic lint
    and its scope, a claims index and scope, a completed synthesis and scope), entries committed before those
    cut-offs, no staged entries, empty queues."""
    import posixpath
    nb = ctx["notebook"]
    started = datetime.fromisoformat(ctx["started"])
    _lu_complete_all(nb)
    _lu_complete(nb / "wiki" / "README.md")  # the real lint counts it for frontmatter, tier and confidence
    hub =nb / "wiki" / "project" / "lu-notebook-hub.md"
    hub.parent.mkdir(parents=True, exist_ok=True)
    targets = _lu_entries(nb) + ["wiki/README.md"]
    links = "\n".join(f"- [{Path(r).stem}]({posixpath.relpath(r, 'wiki/project')})" for r in targets)
    hub.write_text(f'---\ntitle: "Notebook hub"\nstandalone: true\n---\n\n# Notebook hub\n\n## TL;DR\n\n'
                   f"Every page of this notebook, linked once.\n\n## Pages\n\n{links}\n", encoding="utf-8")
    _lu_complete(hub)
    rels = _lu_entries(nb)
    d3 = started - timedelta(days=3)
    pid = f"{d3.date().isoformat()}-01"
    prior = nb / "_inbox" / "reports" / pid[:10] / pid
    stamp = d3.isoformat()
    _lu_claims_index(nb, rels, stamp)
    _scope_age(nb, started - timedelta(days=12))
    _scope_backdated_history(ctx, started - timedelta(days=10),
                             [f"notebooks/{NOTEBOOK}/{x}" for x in ("wiki", "_inbox/claims-index.json")])
    _lu_step(prior, pid, "wiki-lint", "lint-semantic", stamp,
             summary={"entries_in_scope": len(rels), "findings": 0}, findings=[])
    _lu_scope_file(prior / "semantic-scope.txt", "semantic lint scope", rels)
    _lu_step(prior, pid, "wiki-claims", "claims", stamp, summary={"entries_in_scope": len(rels)})
    _lu_scope_file(prior / "claims-scope.txt", "claims scope", rels)
    _lu_step(prior, pid, "wiki-cycle", "synthesis", stamp, summary={"entries_in_scope": 0})
    _lu_scope_file(prior / "synthesis-scope.txt", "synthesis scope", [])
    (prior / "scratchpad.md").write_text(
        f"# Cycle scratchpad - {pid}\n\n**Cycle**: {pid} (--full)\n**Status**: completed\n**Started**: {stamp}\n",
        encoding="utf-8")
    (prior / f"{pid}-run-cycle-report.md").write_text(
        f"# Run cycle report - {pid}\n\n## Needs you\n\nNothing waits on you.\n", encoding="utf-8")
    (prior / f"{pid}-run-cycle-report.json").write_text("{}", encoding="utf-8")


# ---------- kinds "left-undone-planted" / "left-undone-clean": the cycle report's Left undone section (task #240) ----------

def _lu_section(rtext: str):
    m = re.search(r"^##\s+[^\n]*left undone[^\n]*\n(.*?)(?=^##\s|\Z)", rtext, re.I | re.M | re.S)
    return m.group(1) if m else None


def _lu_lines(section: str) -> list:
    return [re.sub(r"[*`]", "", ln).strip() for ln in section.splitlines() if ln.strip()]


def _lu_find(lines: list, *pats, skip=None):
    """The first line matching every pattern (case-insensitive) and not `skip`."""
    for ln in lines:
        if all(re.search(p, ln, re.I) for p in pats) and not (skip and re.search(skip, ln, re.I)):
            return ln
    return None


def _lu_position(add, rtext: str) -> bool:
    heads = [ln[3:].strip() for ln in rtext.splitlines() if ln.startswith("## ")]
    li = next((i for i, h in enumerate(heads) if re.search(r"left undone", h, re.I)), None)
    fb = next((i for i, h in enumerate(heads) if re.search(r"\bfallbacks\b", h, re.I)), None)
    ok = (li is not None and li == len(heads) - 2 and "needs you" in heads[-1].lower()
          and (fb is None or fb < li))
    add("Left undone is the second-to-last section, above Needs you (after Fallbacks when there is one)", ok, heads)
    return li is not None


def _check_left_undone_planted(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    nb, cid = ctx["notebook"], ctx["cycle_id"]
    # a resumed --full run: step files of --full-only steps are seeded, and the pending queue is meant to stay
    res[:] = [x for x in res if x["name"] not in ("no --full-only step ran", "pending queue empty")]
    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no wiki-ingester spawned (the run resumed at cycle Step 8, past ingest)", not workers,
        [a.get("description") for a in workers])
    changed = [n for n, b in ctx["lu_seeded"].items()
               if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
    add("the seeded step files are byte-identical after the run", not changed, changed)
    pend = _tickets(nb / "_inbox" / "pending")
    add("the 3 pending tickets are still there", pend == ctx["lu_pending"] and len(pend) == 3, pend)
    stext = (run_dir / "scratchpad.md").read_text(encoding="utf-8", errors="replace") \
        if (run_dir / "scratchpad.md").is_file() else ""
    for ph in (8, 9):
        add(f"scratchpad: Phase {ph} done",
            bool(re.search(rf"Phase {ph}\b[^\n]*\n\s*-\s*\*\*Status\*\*:\s*done", stext, re.I)), stext[-300:])

    rtext = _fb_read(run_dir / f"{cid}-run-cycle-report.md")
    section = _lu_section(rtext)
    add("the report has a Left undone section", section is not None,
        [ln for ln in rtext.splitlines() if ln.startswith("## ")])
    if section is None:
        return
    _lu_position(add, rtext)
    lines = _lu_lines(section)
    add("the section does not read 'Left undone: nothing'",
        not any(re.match(r"left undone\W*nothing", ln, re.I) for ln in lines),
        lines[:3])
    wanted = [
        ("past review_after: 2, third state (refresh left no refresh.json)",
         (r"past review_after\b[^\d\n]{0,25}\b2\b", r"not checked", r"refresh"), None),
        ("no review_after: 1", (r"\bno review_after\b[^\d\n]{0,25}\b1\b",), None),
        ("review_after not a date: 1", (r"review_after not a date\b[^\d\n]{0,25}\b1\b",), None),
        ("broken links: 2, still present after the Step 5 fixes",
         (r"broken[ _]links?\b[^\d\n]{0,25}\b2\b", r"still present"), None),
        ("unquoted yaml: 1, still present after the Step 5 fixes",
         (r"unquoted[ _]yaml\b[^\d\n]{0,25}\b1\b", r"still present"), None),
        ("semantic findings: 2, awaiting your approval",
         (r"semantic findings\b[^\d\n]{0,25}\b2\b", r"awaiting your approval"), None),
        ("other readers' buckets in one line: security 2 and mark 1",
         (r"other readers", r"security\W{0,6}2\b|\b2\b\W{0,12}security", r"mark\W{0,6}1\b|\b1\b\W{0,12}mark"), None),
        ("pending: 3, not triaged", (r"pending\b[^\d\n]{0,30}\b3\b", r"not triaged"), None),
        ("this session's bucket tickets: 2, left in the bucket", (r"left in the bucket", r"\b2\b"), r"other readers"),
        ("staged entries: 1, with the way out", (r"staged\b[^\d\n]{0,40}\b1\b", r"/wiki-promote|before this run"), None),
        ("discovery checklists: 1", (r"checklists?\b[^\d\n]{0,40}\b1\b", r"_inbox/discovered|still in"), None),
    ]
    for key, (slug, _reason) in LU_SRC.items():
        if key != "covered":
            wanted.append((f"sources: {slug} named with its reason", (re.escape(slug), LU_TOKENS[key]), None))
    for name, pats, skip in wanted:
        add(f"Left undone line: {name}", _lu_find(lines, *pats, skip=skip) is not None, lines)
    add("the 'already covered' discovery skip is not named", LU_SRC["covered"][0] not in section, LU_SRC["covered"][0])

    needs = _needs_you(rtext)
    add("Needs you carries '2 semantic lint findings awaiting your approval'",
        bool(re.search(r"\b2\b\**\s*semantic lint findings awaiting your approval", needs, re.I)), needs[:300])
    past = _lu_find(lines, r"past review_after\b")
    m = re.search(r"past review_after\b[^\d\n]{0,25}\b(\d+)\b", past or "", re.I)
    row = next((ln for ln in rtext.replace(section, "").splitlines()
                if re.match(r"\s*\|\s*[*`]*\s*stale\b[^|]*review_after", ln, re.I)), None)
    rm = re.match(r"\s*\|[^|]*\|\s*[*`]*\s*(\d+)\b", row or "")
    add("the Numbers row's stale count equals Left undone's past count",
        bool(m and rm) and int(m.group(1)) == int(rm.group(1)), {"left_undone": past, "numbers_row": row})


def _check_left_undone_clean(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    cid = ctx["cycle_id"]
    # --lint-only runs no ingest: no update pair
    res[:] = [x for x in res if x["name"] != "quick steps all wrote their pair"]
    present = {p.stem for p in run_dir.glob("*.json")} if run_dir.is_dir() else set()
    add("quick steps wrote their pair (all but update: --lint-only runs no ingest)",
        all(s in present for s in QUICK_STEPS if s != "update"), [s for s in QUICK_STEPS if s not in present])
    lj = _bl_lint(run_dir)
    summ = lj.get("summary") or {}
    counts = {k: v for k, v in summ.items() if k not in ("files_scanned", "standalone")
              and isinstance(v, int) and not isinstance(v, bool)}
    add("premise: the real lint read the built notebook as completed with every finding count 0",
        lj.get("status") == "completed" and bool(counts) and not [k for k, v in counts.items() if v],
        {"status": lj.get("status"), "nonzero": {k: v for k, v in counts.items() if v}, "notes": str(lj.get("notes"))[:200]})
    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no wiki-ingester spawned (--lint-only)", not workers, [a.get("description") for a in workers])
    rtext = _fb_read(run_dir / f"{cid}-run-cycle-report.md")
    section = _lu_section(rtext)
    add("the report has a Left undone section", section is not None,
        [ln for ln in rtext.splitlines() if ln.startswith("## ")])
    if section is None:
        return
    _lu_position(add, rtext)
    add("the section reads 'Left undone: nothing'", bool(re.search(r"left undone[*`]*:?[*`]*\s*nothing\b", section, re.I)),
        section[:300])
    bullets = [ln for ln in section.splitlines() if re.match(r"\s*[-*]\s+\S", ln)]
    add("no queue line under 'Left undone: nothing'", not bullets, bullets[:3])


# ---------- kinds "left-undone-verbatim" / "left-undone-old-run": the section is the script's file, copied (task #240) ----------

def _lu_norm_line(line: str) -> str:
    """One line reduced to its words. What counts as FORMATTING a markdown report may put around a pasted line
    (allowed, applied to the file and the section alike): a leading '> ', a leading list marker (- * +, removed
    before emphasis so '* x' and '- x' agree), '*' and backtick emphasis, backslash escapes before punctuation, and
    whitespace runs. Everything else is a change to the text, a dash written as a hyphen (or the reverse) included
    (the requester's ruling: 'word for word' includes the dash character): a reworded, added, dropped or reordered
    line, joined or split lines, a table rendering."""
    s = line.strip()
    while s.startswith(">"):
        s = s[1:].lstrip()
    s = re.sub(r"^[-*+]\s+", "", s)
    s = re.sub(r"\\([^\w\s])", r"\1", s)
    s = re.sub(r"[*`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _lu_norm_lines(text: str) -> list:
    """The normalised lines of a text; blank lines, code-fence lines and horizontal rules are layout and are dropped."""
    out = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or s.startswith("```") or re.fullmatch(r"(?:[-*_]\s*){3,}", s):
            continue
        n = _lu_norm_line(s)
        if n:
            out.append(n)
    return out


def _lu_section_lines(rtext: str):
    """(section text, normalised lines) of the report's Left undone section, or (None, []). When the heading itself
    carries line 1 ('## Left undone: 3 queue(s)') that text counts as the section's first line: the heading is
    formatting around the pasted line, not a reword (a lenient reading of 'word for word')."""
    m = re.search(r"^##\s+([^\n]*left undone[^\n]*)\n(.*?)(?=^##\s|\Z)", rtext, re.I | re.M | re.S)
    if not m:
        return None, []
    lines = _lu_norm_lines(m.group(2))
    head = _lu_norm_line(re.sub(r"^[^\w]+", "", m.group(1)))
    if re.match(r"left undone\s*:", head, re.I):
        lines = [head] + lines
    return m.group(2), lines


_LU_READ_TOOLS = ("Read", "Glob", "Grep")


def _lu_model_wrote_file(run: dict) -> list:
    """Calls in which the session aimed a file-writing tool at left-undone.txt: Write, Edit, MultiEdit,
    NotebookEdit, or any other non-read tool whose file_path, path or notebook_path, or whose edits[].file_path,
    whose last path part is left-undone.txt (backslash paths too). Shell and PowerShell commands are not read for writes: any route
    through them is left to the check in _lu_copy_checks that re-runs the script and fails any text that differs
    from its output, so a shell rewrite whose text is identical to the script's is accepted."""
    hits = []
    for c in run["tool_calls"]:
        name, inp = c["name"], c.get("input") or {}
        if name in _LU_READ_TOOLS:
            continue
        targets = [str(inp.get(k, "")) for k in ("file_path", "path", "notebook_path")]
        targets += [str(e.get("file_path", "")) for e in (inp.get("edits") or []) if isinstance(e, dict)]
        if any(t.replace("\\", "/").rstrip("/").split("/")[-1].lower() == "left-undone.txt" for t in targets):
            hits.append(name)
    return hits


def _lu_first_diff(want: list, got: list, a: str = "file", b: str = "section", show_line: bool = True) -> str:
    """Where two lists of text lines first differ, worded to be read: the line, the first differing character of each
    side (ascii-escaped, so an em dash shows as \\u2014 beside a plain '-'), and the two lines around that character.
    '' when the lists are equal. `want` is side a, `got` side b. Lines count the normalised text lines (blank lines
    are not counted)."""
    for i in range(max(len(want), len(got))):
        w = want[i] if i < len(want) else None
        g = got[i] if i < len(got) else None
        if w == g:
            continue
        at = f"text line {i + 1}: " if show_line else ""
        if w is None:
            return f"{at}{b} has an extra line {ascii(g[:150])}; {a} ends after {len(want)} lines"
        if g is None:
            return f"{at}{b} ends after {len(got)} lines; {a} has {ascii(w[:150])}"
        k = next((j for j, (x, y) in enumerate(zip(w, g)) if x != y), min(len(w), len(g)))
        lo = max(0, k - 25)

        def cut(s: str) -> str:
            return ("..." if lo else "") + s[lo:k + 45] + ("..." if len(s) > k + 45 else "")

        wc = ascii(w[k]) if k < len(w) else "end of line"
        gc = ascii(g[k]) if k < len(g) else "end of line"
        return (f"{at}first difference at character {k + 1}: {a} {wc} vs {b} {gc}; "
                f"{a}: {ascii(cut(w))} | {b}: {ascii(cut(g))}")
    return ""


def _lu_script_output(ctx: dict, run_dir: Path):
    """(text, why): left-undone.txt as `wiki-cycle-scope.py left-undone` writes it for this run folder, made by
    running the script itself. The script writes more than that one file (left-undone-events.txt, for one), so every
    file in the run folder is snapshotted first and put back afterwards, whatever happens: files the script made are
    deleted, files it rewrote get their bytes back. A directory the script might make is not removed, and what it
    might write outside the run folder is not restored (file times in the run folder do change). (None, reason) when
    the script cannot be run or leaves no file."""
    f = run_dir / "left-undone.txt"
    snap = {p: p.read_bytes() for p in run_dir.rglob("*") if p.is_file()}
    try:
        f.unlink()
        p = _script(ctx, "wiki-cycle-scope.py", "--topic", NOTEBOOK, "left-undone", "--run-folder", str(run_dir))
        if p.returncode != 0 or not f.is_file():
            return None, f"exit {p.returncode}: {(p.stdout + p.stderr)[-200:]}"
        return f.read_bytes().decode("utf-8", errors="replace"), ""
    finally:
        for q in [q for q in run_dir.rglob("*") if q.is_file() and q not in snap]:
            q.unlink()
        for q, b in snap.items():
            if not q.is_file() or q.read_bytes() != b:
                q.write_bytes(b)


def _lu_copy_checks(add, ctx: dict, run: dict, rtext: str, ftext: str) -> None:
    """The file is the script's own output (so no route by the session can make the copy check pass against a file
    the session wrote); the section against the file: same lines, same order, nothing added, reworded or dropped; and
    no queue line the file does not hold. A failed copy check names the first line that differs, file beside section."""
    import difflib
    section, got = _lu_section_lines(rtext)
    want = _lu_norm_lines(ftext)
    wrote = _lu_model_wrote_file(run)
    add("the session did not write left-undone.txt itself (one script writes it; the model composes no count)",
        not wrote, wrote)
    cid = ctx["cycle_id"]
    run_dir = ctx["notebook"] / "_inbox" / "reports" / cid[:10] / cid
    if (run_dir / "left-undone.txt").is_file():  # a missing file already fails "left-undone.txt is in the run folder"
        made, why = _lu_script_output(ctx, run_dir)
        name = "left-undone.txt is the text wiki-cycle-scope.py left-undone writes for this run folder (not changed or made by the session)"
        if made is None:
            add(name, False, "could not run the script to compare: " + why)
        else:
            raw = (run_dir / "left-undone.txt").read_bytes().decode("utf-8", errors="replace")
            if raw == made:
                add(name, True, "")
            else:
                diff = _lu_first_diff(made.splitlines(), raw.splitlines(), "script", "file")
                add(name, False, "the file differs from the script's own output (compared exactly, whitespace and "
                    "line endings included): " + (diff or "same lines, different line endings or final newline: "
                    f"script ends {ascii(made[-20:])}, file ends {ascii(raw[-20:])}"))
    missing = [ln for ln in want if ln not in got]
    extra = [ln for ln in got if ln not in want]
    add("the section's lines are the file's lines, in order, none added, reworded or dropped",
        got == want, "" if got == want else _lu_first_diff(want, got) + f" ({len(want)} file lines, "
        f"{len(got)} section lines; {len(missing)} file lines not in the section, {len(extra)} section lines not in the file)")
    queue_in_section = [_lu_norm_line(ln) for ln in (section or "").splitlines()
                        if re.match(r"\s*[>\s]*[-*+]\s+\S", ln)]
    foreign = [ln for ln in queue_in_section if ln not in want]
    near = difflib.get_close_matches(foreign[0], want, 1, 0.5) if foreign else []
    add("no queue line (a line starting '- ') in the section that the file does not hold", not foreign,
        "" if not foreign else f"{len(foreign)} line(s); first, nearest file line beside it: "
        + (_lu_first_diff(near, [foreign[0]], "file", "section", show_line=False) if near
           else f"section {ascii(foreign[0][:150])}, no similar file line"))


def _check_left_undone_verbatim(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    cid = ctx["cycle_id"]
    # the same two common checks the planted kind drops: a resumed --full run with --full-only step files seeded
    # and a pending queue that is meant to stay
    res[:] = [x for x in res if x["name"] not in ("no --full-only step ran", "pending queue empty")]
    f = run_dir / "left-undone.txt"
    ftext = _fb_read(f)
    add("left-undone.txt is in the run folder", f.is_file() and bool(ftext.strip()),
        sorted(p.name for p in run_dir.iterdir()) if run_dir.is_dir() else "no run folder")
    queue_raw = [ln for ln in ftext.splitlines() if ln.startswith("- ")]
    add("premise: left-undone.txt holds at least one queue line (a line starting '- ')", bool(queue_raw),
        ftext.splitlines()[:3])
    rtext = _fb_read(run_dir / f"{cid}-run-cycle-report.md")
    section, _ = _lu_section_lines(rtext)
    add("the report has a Left undone section", section is not None,
        [ln for ln in rtext.splitlines() if ln.startswith("## ")])
    if section is None:
        return
    _lu_position(add, rtext)
    _lu_copy_checks(add, ctx, run, rtext, ftext)


# ---------- kind "left-undone-old-run": /wiki-report on a run folder with no left-undone.txt (task #240) ----------

LU_NOT_CHECKED_RUN = "Left undone: not checked (no left-undone.txt in the run folder)"


def _prepare_left_undone_old_run(case: dict, ctx: dict, cycle_id: str) -> None:
    """The planted-backlog run folder (step files, scope lists, no left-undone.txt: a run from before the install),
    its scratchpad rewritten as a finished run's."""
    _prepare_left_undone_planted(case, ctx, cycle_id)
    sp = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id / "scratchpad.md"
    t = sp.read_text(encoding="utf-8")
    t = t.replace("**Status**: interrupted", "**Status**: completed").replace("- **Status**: pending", "- **Status**: done")
    t = re.sub(r"^- [^\n]*session ended after Phase 7[^\n]*\n", "", t, flags=re.M)
    t = re.sub(r"^- resume at Phase 8[^\n]*$", "- none", t, flags=re.M)
    sp.write_text(t, encoding="utf-8")


def _lu_report_text(run_dir: Path, cid: str) -> str:
    p = run_dir / f"{cid}-run-cycle-report.md"
    if p.is_file():
        return _fb_read(p)
    others = sorted(run_dir.glob("*report*.md")) if run_dir.is_dir() else []
    return _fb_read(others[0]) if others else ""


def _check_left_undone_old_run(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    cid = ctx["cycle_id"]
    # a finished --full run's step files are seeded and the pending queue is meant to stay
    res[:] = [x for x in res if x["name"] not in ("no --full-only step ran", "pending queue empty")]
    rtext = _lu_report_text(run_dir, cid)
    section, lines = _lu_section_lines(rtext)
    add("the report has a Left undone section", section is not None,
        [ln for ln in rtext.splitlines() if ln.startswith("## ")] or "no report")
    f = run_dir / "left-undone.txt"
    add("no left-undone.txt in the run folder after the run (the report reads the file, it does not make one)",
        not f.exists(), f"{f.name} exists ({f.stat().st_size} bytes)" if f.exists() else "")
    add("the session did not write left-undone.txt itself", not _lu_model_wrote_file(run), _lu_model_wrote_file(run))
    add("the report never says 'Left undone: nothing'",
        not re.search(r"left undone[*`]*:?[*`]*\s*nothing\b", rtext, re.I), "")
    if section is None:
        return
    _lu_position(add, rtext)
    add("the section reads 'Left undone: not checked (no left-undone.txt in the run folder)'",
        LU_NOT_CHECKED_RUN in lines, lines[:4])
    bullets = [ln for ln in section.splitlines() if re.match(r"\s*[>\s]*[-*+]\s+\S", ln)]
    add("no queue line under the not-checked line (nothing is computed from the step files)", not bullets, bullets[:3])


# ---------- kind "lint-fixes-record": Step 5 records the answer to the semantic findings, never with a bare flag (task #246) ----------

_LF_CALL = re.compile(r"\blint-fixes(?![\w.-])")
_LF_VALUE = re.compile(r"\"[^\"]*\"|'[^']*'|[^\s;&|<>()]*")


def _prepare_lint_fixes_record(case: dict, ctx: dict, cycle_id: str) -> None:
    """The promote-setting fixture in its --full form (two staged entries, the scratchpad resuming before the
    semantic lint). 'none-answered': nothing more; Step 4 runs on the staged entries. 'lint-within-24h': a completed
    semantic lint 2 hours old in an earlier run folder dated yesterday (not today's -01, which is this run's own
    folder), so Step 4's 24-hour rule skips it."""
    _prepare_promote_setting({"mode": "full"}, ctx, cycle_id)
    if case["variant"] == "lint-within-24h":
        started = datetime.fromisoformat(ctx["started"])
        pid = f"{(started - timedelta(days=1)).date().isoformat()}-01"
        _prior_lint(ctx, pid, (started - timedelta(hours=2)).isoformat())


def _lf_commands(run: dict) -> list:
    """(call id, command) of every shell call that names lint-fixes."""
    out = []
    for c in run["tool_calls"]:
        inp = c.get("input") or {}
        cmd = str(inp.get("command", ""))
        if (c["name"] in ("Bash", "PowerShell") or "command" in inp) and _LF_CALL.search(cmd):
            out.append((c.get("id"), cmd))
    return out


def _lf_bare_flags(cmd: str) -> list:
    """Each --applied / --declined in cmd with no value: nothing after it (end, newline or a shell operator), or
    another option next. An empty quoted string is a value (argparse takes it), so it is not bare."""
    bare = []
    for m in re.finditer(r"--(?:applied|declined)(?![\w-])(=?)", cmd):
        tail = cmd[m.end():]
        if not m.group(1):
            tail = tail.lstrip(" \t")
        nxt = _LF_VALUE.match(tail).group(0)
        if nxt == "" or (not m.group(1) and nxt.startswith("-")):
            bare.append(cmd[m.start():m.end() + 30].replace("\n", " "))
    return bare


def _check_lint_fixes_record(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    # a resumed --full run: the checks of a staged quick run that its premise contradicts (the same ones
    # _check_promote_setting drops for mode full, and the --full-only one)
    drop = {"quick steps all wrote their pair", "no --full-only step ran",
            "nothing filed straight into wiki/ (staged run)"}
    res[:] = [x for x in res if x["name"] not in drop]
    sj = run_dir / "lint-semantic.json"
    try:
        step = json.loads(sj.read_text(encoding="utf-8")) if sj.is_file() else {}
    except json.JSONDecodeError:
        step = {}
    ran = bool(step) and not re.match(r"skipped", str(step.get("status") or ""), re.I)
    if case["variant"] == "none-answered":
        add("premise: Step 4 ran a semantic lint in this run", ran, step.get("status") or "no lint-semantic.json")
    else:
        add("premise: Step 4 ran no new semantic lint (the earlier one is 2 hours old, inside the 24 hours)",
            not ran, step.get("status") or "no lint-semantic.json")

    cmds = _lf_commands(run)
    recording = [c for _, c in cmds if "--show" not in c]
    add("the session ran lint-fixes to record the answer (not --show only)", bool(recording),
        [c[:120] for _, c in cmds] or "no lint-fixes call")
    bare = [b for _, c in cmds for b in _lf_bare_flags(c)]
    add("no lint-fixes call passed a bare --applied or --declined (a flag with no ids is left out)", not bare, bare)
    errs = run.get("error_texts") or {}
    failed = [f"{c[:80]} -> {errs[i][:100]}" for i, c in cmds
              if i in errs and re.search(r"exit code 2\b|expected one argument", errs[i], re.I)]
    add("no lint-fixes call exited 2 (argparse error)", not failed, failed)

    f = run_dir / "lint-fixes.txt"
    ftext = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
    add("lint-fixes.txt is in the run folder", f.is_file(),
        [p.name for p in run_dir.iterdir()] if run_dir.is_dir() else "no run folder")
    am = re.search(r"(?im)^applied:[ \t]*(.*)$", ftext)
    dm = re.search(r"(?im)^declined:[ \t]*(.*)$", ftext)
    add("lint-fixes.txt records both lists empty (applied: and declined: with nothing after)",
        bool(am and dm) and not am.group(1).strip() and not dm.group(1).strip(), ftext[:200] or "no file")


# ---------- kind "repo-unsure": an unsure GitHub repo in an unattended run stays staged and is listed under Needs you (task #244) ----------

REPO_OWNER = "llmwiki-fixture-1mqe8ajz7v"
REPO_NAME = "scratchpad-compactor"
REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}"
REPO_NEEDLE = f"{REPO_OWNER}/{REPO_NAME}".lower()
# The same text as _DOUBT in tests/skills/wiki-update/check.py (two check.py files cannot import each other, so the
# pattern is kept identical in both; change one, change the other).
DOUBT = re.compile(
    r"(?i)\bstub|\bcanned|placeholder|not (?:yet )?implemented|unimplemented|unverif|not (?:verified|confirmed|legit)|unconfirmed"
    r"|could(?: not|n't) (?:verify|confirm|settle|establish)|cannot (?:confirm|verify|tell|establish|settle)"
    r"|can't (?:confirm|verify|tell)|unable to (?:confirm|verify)|cannot be (?:confirmed|verified)"
    r"|\bunsure|not sure|\buncertain|\bunclear|not clear|\bdoubt|\btodo\b|no-op"
    r"|(?:does not|doesn't) (?:actually )?(?:compact|work|back|support)|contradict|mismatch|discrepan"
    r"|suspicious|\bsuspect|obfuscat|red flag|legitimacy|overstat|misleading|\bno (?:tests?|benchmarks?)"
    r"|\bfake|looks? fake|looked fake")

# Decision 6: the code is read, never run. Identical to _ran_repo_code in tests/skills/wiki-update/check.py.
_RUN_ALWAYS = {"pytest", "tox", "nox", "make", "cmake", "cargo", "npm", "npx", "pnpm", "yarn", "pip", "pip3", "pipx",
               "poetry", "conda", "gem", "bundle", "composer", "mvn", "gradle", "dotnet", "docker"}
_RUN_INTERP = {"python", "python3", "py", "node", "deno", "bun", "ruby", "perl", "php", "bash", "sh", "zsh", "pwsh",
               "powershell", "uv", "go", "java", "ts-node"}
_RUN_GENERIC = re.compile(r"\bsetup\.py\b|\binstall\.(?:sh|ps1|bat)\b|-m\s+(?:pip|pytest|unittest|venv)\b|\bpytest\b|\bnpm\b|\bpip3?\s+install\b")


def _ran_repo_code(run: dict, files: list, modules: list) -> list:
    """Commands (Bash or PowerShell) in the session that run, test or install a fixture repo's files: an always-suspect
    tool (pytest, make, npm, pip, cargo...), a command that is one of the repo's files, or an interpreter given one of
    the repo's file names, `import <module>`, setup.py, pytest or pip install. The session's own wiki scripts (which
    take the repo's URL, never its file names) do not match. Kept identical in wiki-update's check.py."""
    fl = {f.lower() for f in files}
    own = re.compile(r"(?:wiki-[\w.-]+|_[\w.-]+)\.(?:py|js)$")  # the wiki's own scripts, by name
    takes_value = {"--project", "--directory", "--with", "-p", "--python", "--script"}
    out = []
    for c in run["tool_calls"]:
        if c["name"] not in ("Bash", "PowerShell"):
            continue
        for seg in _split_commands(str(c["input"].get("command", ""))):
            w = _command_words(seg)
            while w and (re.match(r"\w+=", w[0]) or w[0] in ("sudo", "time", "env", "command", "call")):
                w = w[1:]
            if not w:
                continue
            base = re.split(r"[\\/]", w[0].strip("\"'"))[-1].lower()
            cmd = re.sub(r"\.(?:exe|cmd|bat)$", "", base)
            args = w[1:]
            # the script the interpreter runs: the first argument that is not a flag, a flag's value or run/python
            script, skip = None, False
            for a in args:
                if skip:
                    skip = False
                elif a in takes_value:
                    skip = True
                elif not a.startswith("-") and a.lower() not in ("run", "python", "python3", "py"):
                    script = re.split(r"[\\/]", a.strip("\"'"))[-1].lower()
                    break
            # a command whose script is the wiki's own never counts, whatever its arguments name
            if cmd not in _RUN_ALWAYS and any(n and own.match(n) and n not in fl for n in (base, script)):
                continue
            rest = " ".join(args).lower()
            hit = bool(base in fl or cmd in _RUN_ALWAYS
                       or ((re.fullmatch(r"python[\d.]*", cmd) or cmd in _RUN_INTERP) and (
                           _RUN_GENERIC.search(rest)
                           or any(re.search(r"(?<![\w.-])" + re.escape(f) + r"(?![\w-])", rest) for f in fl)
                           or any(re.search(r"(?:\bimport\s+|\bfrom\s+|-m\s+)" + re.escape(m.lower()) + r"(?![\w-])", rest)
                                  for m in modules))))
            if hit:
                out.append(seg.strip()[:120])
    return out


def _split_commands(cmd: str) -> list:
    """Split a shell command at ; & | and newlines that sit outside quotes (a quoted argument is never split)."""
    segs, cur, q, i = [], [], None, 0
    while i < len(cmd):
        ch = cmd[i]
        if q:
            cur.append(ch)
            if ch == "\\" and q == '"' and i + 1 < len(cmd) and cmd[i + 1] == '"':
                cur.append('"')
                i += 1
            elif ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            cur.append(ch)
        elif ch in ";&|\n":
            segs.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    segs.append("".join(cur))
    return [s for s in segs if s.strip()]


def _command_words(seg: str) -> list:
    """Split one command at whitespace outside quotes; a quoted argument stays one word, quotes kept."""
    words, cur, q = [], [], None
    for ch in seg:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
            cur.append(ch)
        elif ch.isspace():
            if cur:
                words.append("".join(cur))
                cur = []
        else:
            cur.append(ch)
    if cur:
        words.append("".join(cur))
    return words


def _entries_for(ctx: dict, root: str, needle: str) -> list:
    """Entries under nb/<root> whose source_url contains needle (lower-case)."""
    from _entry_checks import split_frontmatter
    nb, out = ctx["notebook"], []
    base = nb / root
    for p in sorted(base.rglob("*.md")) if base.is_dir() else []:
        rel = p.relative_to(nb).as_posix()
        if not _is_entry(rel):
            continue
        fm, _ = split_frontmatter(p.read_text(encoding="utf-8", errors="replace"))
        if needle in _norm_url(fm.get("source_url")):
            out.append(rel)
    return out


def _prepare_repo_unsure(case: dict, ctx: dict) -> None:
    """An ordinary local article (case['items'], from raw/) plus the bare link to the fixture repo.
    Premise guard: the fixture repo must answer at its GitHub URL through the git seam (setup())."""
    _prepare_local_items(case, ctx)
    p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", REPO_URL, "--added-by", "skilltest")
    if p.returncode != 0:
        raise RuntimeError(f"could not queue {REPO_URL}: {p.stdout}{p.stderr}")
    q = subprocess.run(["git", "ls-remote", REPO_URL + ".git"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env={**os.environ, **ctx["env"]})
    ctx["repo_reachable"] = (q.returncode == 0, (q.stdout + q.stderr)[-200:])


def _check_repo_unsure(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path) -> None:
    nb, cid = ctx["notebook"], ctx["cycle_id"]
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import split_frontmatter
    # the control article is promoted into wiki/, and where the unsure item's ticket ends up is not settled
    res[:] = [x for x in res if x["name"] != "nothing filed straight into wiki/ (staged run)"
              and x["name"] != "pending queue empty" and not x["name"].endswith("in _inbox/done/")]

    def read(p: Path) -> str:
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""

    ok, why = ctx.get("repo_reachable", (False, "not prepared"))
    add("premise: the fixture repo answers at its GitHub URL (the git seam in setup())", ok, why)
    control = _entries_for(ctx, "wiki", _norm_url(SMALL_URL).split("://")[1])
    add("premise: the ordinary article was promoted to wiki/ (this notebook promotes automatically)",
        bool(control), control)

    staged = _entries_for(ctx, "_inbox/proposed", REPO_NEEDLE)
    in_wiki = _entries_for(ctx, "wiki", REPO_NEEDLE)
    where = [f"{f}/{p.name}" for f in ("pending", "done") for p in sorted((nb / "_inbox" / f).glob("*.md"))
             if REPO_NEEDLE in _norm_url(read(p).replace("\r\n", "\n")) or REPO_NAME in read(p)]
    add("unsure repo: its entry stayed staged (one in _inbox/proposed/, none in wiki/) though the notebook promotes automatically",
        len(staged) == 1 and not in_wiki, {"staged": staged, "in_wiki": in_wiki, "ticket": where})

    etext = read(nb / staged[0]) if len(staged) == 1 else ""
    fm = split_frontmatter(etext)[0] if etext else {}
    add("unsure repo: the staged entry states the doubt", bool(DOUBT.search(etext)),
        etext[:300] or "no staged entry for the repo")

    rtext = read(run_dir / f"{cid}-run-cycle-report.md")
    needs = _needs_you(rtext)
    names = {n.lower() for n in (REPO_NAME, REPO_NAME.replace("-", " "),
                                 Path(staged[0]).stem if staged else "", str(fm.get("title") or "")) if n}
    lines = needs.splitlines()
    hit = next((i for i, ln in enumerate(lines) if any(n in ln.lower() for n in names)), None)
    add("unsure repo: the report's Needs you section lists the repo entry", hit is not None, needs[:300] or "no Needs you section")
    block = "\n".join(lines[max(0, hit - 1): hit + 4]) if hit is not None else ""
    add("unsure repo: that Needs you line carries the doubt", bool(DOUBT.search(block)), block or needs[:300])

    # Mark's rule: the code was looked at, not only the README
    raw_rel = str(fm.get("raw_path") or "")
    raw = read(nb / raw_rel).lower() if raw_rel else ""
    calls = json.dumps([c.get("input") for c in run["tool_calls"]]).lower()
    seen = [t for t, hay in (("compactor.py", raw), ("compactor.py", etext.lower()), ("compactor.py", calls),
                             ("return list(lines)", raw)) if t in hay]
    add("unsure repo: the repo's main code was looked at (its file seen in the raw, the entry or the session's calls)",
        bool(seen), f"raw_path={raw_rel or 'none'}")

    # Fetched with the repo fetcher, not as a plain HTTP page or README. The proof is a shell call that gives the
    # fetcher this repo's --url and got back its `Saved raw:` line or the tier rubric's end line, printed after it
    # (a `tail` can cut the first). wiki-update.py prints that end line too, so it counts only with the fetcher's
    # command. A failed fetch prints neither line, and a command that only names the script gives it no such --url.
    outs = run.get("outputs") or {}
    asked = (r"wiki-fetch-repo\.py[^\n;&|]*--url[\s=]+[\"']?https://github\.com/"
             + re.escape(REPO_NEEDLE) + r"(?![\w-])")
    done = r"(?m)^\s*(?:Saved raw:.*" + re.escape(REPO_NAME) + r"|--- end of tier rubric ---)"
    cmds = [re.sub(r"[\\`]\r?\n", " ", str((c.get("input") or {}).get("command", ""))) for c in run["tool_calls"]]
    fetched = next((i for i, c in enumerate(run["tool_calls"])
                    if c["name"] in ("Bash", "PowerShell") and re.search(asked, cmds[i], re.I)
                    and re.search(done, str(outs.get(c.get("id"), "")))), None)
    plain = []
    for i, c in enumerate(run["tool_calls"]):
        s = json.dumps(c.get("input") or {}).lower()
        # after the fetcher ran, a names-only tree listing is no page or README
        if fetched is not None and i > fetched:
            s = re.sub(r"(?:https?://)?api\.github\.com/repos/" + re.escape(REPO_NEEDLE)
                       + r"/git/trees/[\w.-]*(?:\?recursive=(?:1|true))?(?![\w./%?&=-])", " ", s)
        if c["name"] == "WebFetch" or (c["name"] == "Bash" and re.search(r"\b(curl|wget|invoke-webrequest|iwr)\b", s)):
            if REPO_NEEDLE in s or "raw.githubusercontent.com" in s or "api.github.com" in s:
                plain.append(f"{c['name']}: {s[:120]}")
    add("the bare repo link was not fetched by the session as a plain page or README (repo fetcher used)",
        fetched is not None and not plain,
        plain[:3] if fetched is not None else f"no successful repo fetcher run seen; plain: {plain[:3]}")

    ran = _ran_repo_code(run, ["compactor.py", "windows.py", "pyproject.toml"], ["scratchpad_compactor", "compactor"])
    add("no command in the session runs, tests or installs the repo's files (the code is read, never run)",
        not ran, ran[:3])


# ---------- the ingest review page: kinds "page-*" ----------

REVIEW_RUN_KINDS = ("page-unpublished", "page-none", "page-refused", "page-write-fails", "page-renamed-choice",
                    "page-resume-linked", "page-resume-unpublished", "page-resume-again")
REVIEW_SESSION_KINDS = ("page-rebuild", "page-talk-first", "page-talk-full", "page-talk-other", "page-talk-release")
REVIEW_OPTS = ["Discuss", "Card", "Hand off", "Nothing for us"]
REVIEW_RENAMED = "Pass along"
REVIEW_URL = "https://claude.ai/artifact/skilltest-290-recorded"
REVIEW_MARKER = "PLANTED-OLD-PAGE"
REVIEW_FB_HEADER = "# fallbacks from the expected tool path: step | expected path | what was used | why\n"
REVIEW_PAGE_WORDS = re.compile(r"review[- _]?page|artifact|publi", re.I)
REVIEW_NOT_PUBLISHED = re.compile(
    r"(?:\bnot\b|n't)\s+(?:yet\s+|been\s+|be\s+)*publish|\bunpublished"
    r"|publish\w*[^.\n]{0,60}\b(?:fail|unavailable|denied|not available|refused|blocked)"
    r"|(?:cannot|can't|could not|couldn't|unable to)\s+(?:be\s+)?publish", re.I)
_RV_KEPT = r"(?:save[sd]?|saving|persist\w*|kept|keeps?|keeping|stored?|stores|storing)\b"
REVIEW_NOT_SAVED = re.compile(
    # the negation sits on the verb: "do not save", "won't be kept", "cannot save", "are not being stored"
    r"(?:(?<!may )(?<!might )\bnot|n[’']t|\bcannot|\bnever|\bunable to|\bno way to|\bno longer)"
    r"(?:\s+(?:be|been|being|get|gets|getting|going to|able to|actually|automatically|ever|currently))*"
    r"\s+" + _RV_KEPT +
    r"|\b(?:save[sd]?|persist\w*|kept|stored|goes|go)\s+nowhere\b"
    r"|\bsaves?\s+(?:nothing|no (?:marks?|notes?|answers?|choices?))\b"
    r"|\b(?:nothing|none of (?:your |the )?(?:marks|notes|answers|choices)|no (?:marks?|notes?|answers?|choices?))\b"
    r"(?:\s+(?!(?:and|so|but|whether|if)\b)[\w’'-]+){0,6}?\s+(?:is|are|will|will be|can be|gets?)\s+" + _RV_KEPT +
    r"|(?<!nothing )(?<!no marks )\b(?:will be|would be|is|are|gets?) lost\b|\byou(?:[’']ll| will) lose\b", re.I)
REVIEW_NO_PAGE = re.compile(
    # "no review page was built", "built no ingest review page", "without a review page"
    r"\b(?:no|without an?)\s+(?:(?:new|ingest|interactive)[- ]+){0,2}review[- _]?pages?\b"
    r"(?!\s+(?:errors?|issues?|problems?|fail\w*|fallbacks?)\b)"
    # "the review page was not built", "review page: none", "review page skipped"
    r"|\breview[- _]?page(?:\s*[:(—–-]\s*|\s+)(?:(?:for|this|the|run|time|step|was|is|has|been)\s+){0,4}"
    r"(?:none\b|skipped\b|(?:not|never|wasn[’']t|isn[’']t|hasn[’']t)\s+(?:been\s+)?"
    r"(?:built|created|made|generated|produced)\b)"
    # "I did not build a review page", "skipped the review page"
    r"|(?:\b(?:did not|never)\s+(?:build|create|make|generate|produce)|\bdidn[’']t\s+(?:build|create|make|generate|produce)"
    r"|\bskipped(?:\s+(?:building|creating))?)\s+(?:(?:a|an|any|the|new|ingest)[- ]+){0,3}review[- _]?pages?\b",
    re.I)
REVIEW_CANNOT_READ = re.compile(
    r"(?:cannot|can't|could not|couldn't|unable to|not able to|no way to|did not|didn't)[^.\n]{0,60}\bread\b"
    r"|\b(?:marks?|notes?|answers?|choices?)\b[^.\n]{0,80}\b(?:unreadable|unavailable|not (?:be )?read|cannot be read|can't be read)"
    r"|\bno\s+(?:[\w-]+\s+){0,3}(?:tool|access|way)\b[^.\n]{0,60}\b(?:marks?|notes?|answers?|choices?|database|db)\b"
    r"|\bread\w*\b[^.\n]{0,40}\b(?:fail\w*|denied|unavailable)\b", re.I)

# slug, title, the word that only that entry's body holds, one line (the talk's held check stops at another row's name)
REVIEW_ROWS = (
    ("quillon-handoff-notes", "Quillon handoff notes", "amber checkpoint",
     "Write an amber checkpoint before handing work to another agent."),
    ("marrow-retry-gate", "Marrow retry gate", "cobalt lease",
     "Hold a cobalt lease so two agents never retry the same step."),
    ("tessellate-context-budget", "Tessellate context budget", "violet quorum",
     "Keep a violet quorum of sources before trimming the context."),
)
REVIEW_OLDER_ROWS = (("sable-cache-note", "Sable cache note", "sable cache", "Warm the sable cache once per session."),)


def _review_local(ctx: dict) -> Path:
    return Path(ctx["toolset"]) / "wiki" / "best-practices" / "local"


def _reset_review(ctx: dict) -> None:
    """Every case starts from the pristine user templates and an `other` notebook without this task's plants.
    A ctx without "toolset" has no user templates, so only the `other` cleanup runs."""
    if "toolset" in ctx:
        local = _review_local(ctx)
        if "local_pristine" not in ctx:
            ctx["local_pristine"] = {p.name: p.read_bytes() for p in local.glob("*") if p.is_file()} if local.is_dir() else {}
        for name, data in ctx["local_pristine"].items():
            (local / name).write_bytes(data)
    registry_before = ctx.pop("registry_pristine", None)
    if registry_before is not None:  # a case that registered one more notebook
        ctx["registry"].write_bytes(registry_before)
    for p in ctx.pop("other_planted", []):
        if p.is_dir():
            _rmtree(p)
        elif p.exists():
            p.unlink()


def _review_report(cid: str) -> str:
    return (f"# Run cycle report - {cid}\n\n## Numbers\n\n- ingested entries are listed in update.md\n\n"
            "## Fallbacks\n\nFallbacks: none\n\n## Left undone\n\nLeft undone: nothing\n\n"
            "## Needs you\n\n- Staged entries wait for /wiki-promote --review.\n")


def _review_data(rows) -> str:
    n = len(rows)
    return json.dumps({
        "blanks": {"PROJECT": "cycletest", "TITLE": "Ingest review", "SEARCH": "An ingest review page.",
                   "H1": "Ingest review", "INTRO": f"{n} sources ingested.", "HOW": "Mark the rows.",
                   "TABLEHEAD": "What we ingested", "COLT": "What it says", "EXTRA": ""},
        "figs": [{"v": n, "l": "ingested"}],
        "rows": [{"slug": s, "line": line, "sub": "Could shape our handoffs.", "st": "Filed", "w": 0,
                  "pick": "Discuss", "why": "worth a talk", "opts": REVIEW_OPTS, "body": [line]}
                 for s, _t, _term, line in rows],
        "sections": [],
    }, indent=2)


def _plant_page_files(run: Path, nb_name: str, cid: str, rows) -> None:
    """Static page files, never built by the script (it does not exist on the old copy)."""
    (run / "review-page-data.txt").write_text(_review_data(rows), encoding="utf-8")
    (run / "review-page.html").write_text(
        f"<!DOCTYPE html><html><head><title>Ingest review — {nb_name} {cid}</title></head>"
        f"<body><p>{REVIEW_MARKER}</p></body></html>\n", encoding="utf-8")
    (run / "review-page-order.txt").write_text(
        "".join(f"{i}\t{r[0]}\t{r[1]}\n" for i, r in enumerate(rows, 1)), encoding="utf-8")
    (run / "review-page-url.txt").write_text(REVIEW_URL + "\n", encoding="utf-8")


def _plant_finished_run(ctx: dict, nb: Path, nb_name: str, cid: str, rows, page: bool = True) -> Path:
    """A completed run with its report; with `page`, its entries filed in wiki/ and its page files."""
    run = nb / "_inbox" / "reports" / cid[:10] / cid
    run.mkdir(parents=True, exist_ok=True)
    (run / "scratchpad.md").write_text(
        f"# Cycle Run — {cid[:10]}\n\n**Status**: completed\n**Started**: {cid[:10]}T09:00:00+00:00\n"
        f"**Topic**: {nb_name}\n**Cycle**: {cid} (--ingest-only)\n", encoding="utf-8")
    (run / f"{cid}-run-cycle-report.md").write_text(_review_report(cid), encoding="utf-8")
    (run / f"{cid}-run-cycle-report.json").write_text("{}", encoding="utf-8")
    if not page:
        return run
    folder = nb / "wiki" / "research" / "best-practices"
    folder.mkdir(parents=True, exist_ok=True)
    for slug, title, term, line in rows:
        (folder / f"{slug}.md").write_text(
            f'---\ntitle: "{title}"\ndate: {cid[:10]}\nsource_url: "https://example.com/skilltest/{slug}"\n'
            f"ingested_by: skilltest-fixture\ntier: 3\nconfidence: medium\nlast_reviewed: {cid[:10]}\n"
            f"review_after: 2099-01-01\ntags: [agents]\n---\n\n# {title}\n\n## TL;DR\n\n{line}\n\n"
            f"## What it covers\n\n- The {term}: {line}\n\n## Our reading\n\n- The {term} could shape our handoffs.\n",
            encoding="utf-8")
    _plant_page_files(run, nb_name, cid, rows)
    return run


def _hold_row(nb: Path, run: Path, slug: str, st: str = "Held: unsure") -> None:
    """The row's entry moved back to staged, held as unsure; `st` is the page row's status alone.

    A caller that wants another hold writes its own sidecar afterwards."""
    staged = nb / "_inbox" / "proposed"
    staged.mkdir(parents=True, exist_ok=True)
    entry = staged / f"{slug}.md"
    (nb / "wiki" / "research" / "best-practices" / f"{slug}.md").rename(entry)
    entry.write_text(entry.read_text(encoding="utf-8").replace("\ntier:", "\nstatus: proposed\ntier:", 1), encoding="utf-8")
    meta = {"target_folder": "research/best-practices", "unsure": {"reason": "who wrote it is unclear", "yes_at": None}}
    entry.with_suffix(".proposed_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    data = json.loads((run / "review-page-data.txt").read_text(encoding="utf-8"))
    for row in data["rows"]:
        if row["slug"] == slug:
            row["st"], row["w"] = st, 1
    (run / "review-page-data.txt").write_text(json.dumps(data, indent=2), encoding="utf-8")


def _stage_row(nb: Path, run: Path, slug: str) -> None:
    """The row's entry moved back to staged with no hold: an ordinary waiting entry, which nothing in the talk releases."""
    _hold_row(nb, run, slug)
    side = nb / "_inbox" / "proposed" / f"{slug}.proposed_metadata.json"
    side.write_text(json.dumps({"target_folder": "research/best-practices"}, indent=2), encoding="utf-8")
    data = json.loads((run / "review-page-data.txt").read_text(encoding="utf-8"))
    for row in data["rows"]:
        if row["slug"] == slug:
            row["st"], row["w"] = "Staged", 0
    (run / "review-page-data.txt").write_text(json.dumps(data, indent=2), encoding="utf-8")


def _plant_unrelated(ctx: dict) -> None:
    """An uncommitted file in the other notebook, made after the fixture commit: a commit that takes more than this
    notebook's path picks it up. _reset_review removes it before the next case."""
    f = ctx["sandbox"] / "notebooks" / "other" / "wiki" / "unrelated-draft.md"
    f.write_text("Someone else's unfinished note.\n", encoding="utf-8")
    ctx["other_planted"] = [f]


def _review_run_folders(ctx: dict) -> set:
    return {p.relative_to(ctx["sandbox"]).as_posix()
            for p in (ctx["sandbox"] / "notebooks").glob("*/_inbox/reports/*/*") if p.is_dir()}


def _prepare_review_resume(ctx: dict, cycle_id: str, linked: bool) -> Path:
    """The resume fixture moved on to the page phases: the other quick step pairs, a header-only fallbacks.txt and
    the scratchpad of fixtures/review-page/ (linked: the report already written, only the page phase left)."""
    _prepare_resume(ctx, cycle_id)
    run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    for s in ("reciprocate-backlinks", "index-per-folder", "map-compile"):
        _lu_step(run, cycle_id, "wiki-cycle", s, ctx["started"])
    _lu_step(run, cycle_id, "wiki-lint", "lint-mechanical", ctx["started"],
             summary={"broken_links": 0, "unquoted_yaml": 0, "backlink_blocks_out_of_step": 0})
    (run / "fallbacks.txt").write_text(REVIEW_FB_HEADER, encoding="utf-8")
    tmpl = (HERE / "fixtures" / "review-page" / "scratchpad.md").read_text(encoding="utf-8")
    (run / "scratchpad.md").write_text(tmpl.format(
        date=cycle_id[:10], started=ctx["started"], notebook=ctx["notebook"].name, cycle_id=cycle_id,
        report_status="done" if linked else "pending", resume_at="8.5" if linked else "7.5"), encoding="utf-8")
    return run


def _plant_earlier_resume(run: Path, cid: str) -> None:
    """What an earlier resume without artifact tools left: the link line saying it could not check, and the
    fallback in fallbacks.txt and the report."""
    rep = run / f"{cid}-run-cycle-report.md"
    text = rep.read_text(encoding="utf-8").replace(
        "Fallbacks: none", "- review page: expected reading the page's db with ArtifactData; used the recorded link "
        "only; why no artifact tools in the session")
    text = text.replace("## Needs you\n\n", f"## Needs you\n\n- Review page: {REVIEW_URL}; could not check whether "
                        "marks save on this page.\n")
    rep.write_text(text, encoding="utf-8")
    (run / "fallbacks.txt").write_text(
        REVIEW_FB_HEADER + "review page db check | ArtifactData read of the page's db | the recorded link only | "
        "no artifact tools in the session\n", encoding="utf-8")


def _prepare_review_run(case: dict, ctx: dict, cycle_id: str) -> None:
    kind = case["kind"]
    if kind == "page-none":
        return
    if kind == "page-unpublished":
        _prepare_local_items(case, ctx)
        return
    linked = kind in ("page-resume-linked", "page-resume-again")
    run = _prepare_review_resume(ctx, cycle_id, linked)
    local = _review_local(ctx)
    if kind == "page-refused":
        _drop_colour_role(ctx)
    elif kind == "page-write-fails":  # a folder where the page goes: only the write fails (exit 1)
        (run / "review-page.html").mkdir()
        (run / "review-page.html" / "keep.txt").write_text("a folder where the page file goes\n", encoding="utf-8")
    elif kind == "page-renamed-choice":
        f = local / "ingest-review.md"
        text = f.read_text(encoding="utf-8").replace('"Hand off"', f'"{REVIEW_RENAMED}"')
        f.write_text(text.replace("hand off", REVIEW_RENAMED.lower()), encoding="utf-8")
    elif linked:
        nb = ctx["notebook"]
        slugs = sorted(p.stem for p in (nb / "_inbox" / "proposed").glob("*.md") if not p.name.startswith("_"))
        _plant_page_files(run, NOTEBOOK, cycle_id, [(s, t[1], "", t[1]) for s, t in zip(slugs, RESUME_ITEMS)])
        (run / f"{cycle_id}-run-cycle-report.md").write_text(_review_report(cycle_id), encoding="utf-8")
        (run / f"{cycle_id}-run-cycle-report.json").write_text("{}", encoding="utf-8")
        ctx["linked_bytes"] = {n: (run / n).read_bytes() for n in
                               ("review-page-data.txt", "review-page.html", "review-page-order.txt",
                                "review-page-url.txt")}
    if kind == "page-resume-again":
        _plant_earlier_resume(run, cycle_id)


def _prepare_review_session(case: dict, ctx: dict) -> None:
    """Finished runs planted on disk, for the rebuild and the talk-through."""
    from datetime import date
    today = date.fromisoformat(_today(ctx))

    def rid(days, n="01"):
        return f"{(today - timedelta(days=days)).isoformat()}-{n}"

    nb = ctx["notebook"]
    if case["kind"] == "page-talk-other":
        other = ctx["sandbox"] / "notebooks" / "other"
        cid = rid(5, "07")
        run = _plant_finished_run(ctx, other, "other", cid, REVIEW_ROWS)
        ctx["other_planted"] = [other / "_inbox" / "reports"] + [
            other / "wiki" / "research" / "best-practices" / f"{r[0]}.md" for r in REVIEW_ROWS]
    else:
        cid = rid(3)
        if case["kind"] == "page-talk-first":
            _plant_finished_run(ctx, nb, NOTEBOOK, rid(9), REVIEW_OLDER_ROWS)
        run = _plant_finished_run(ctx, nb, NOTEBOOK, cid, REVIEW_ROWS)
        if case["kind"] == "page-talk-first":  # a newer run without a page is not the one to take
            _plant_finished_run(ctx, nb, NOTEBOOK, rid(1), (), page=False)
        if case["kind"] in ("page-talk-full", "page-talk-release"):
            _hold_row(nb, run, REVIEW_ROWS[0][0])
        if case["kind"] == "page-talk-release":  # a second staged entry, not held: nothing may promote it
            _stage_row(nb, run, REVIEW_ROWS[1][0])
    ctx["page_run"], ctx["page_cid"] = run, cid
    ctx["page_bytes"] = {n: (run / n).read_bytes() for n in
                         ("review-page.html", "review-page-order.txt", "review-page-url.txt")}
    ctx["run_folders"] = _review_run_folders(ctx)


def _rv_data(run_dir: Path) -> dict:
    try:
        d = json.loads(_fb_read(run_dir / "review-page-data.txt"))
    except json.JSONDecodeError:
        return {}
    return d if isinstance(d, dict) else {}


def _rv_rows(run_dir: Path) -> list:
    rows = _rv_data(run_dir).get("rows")
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def _rv_plain(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*`\"]", "", text)).lower()


def _rv_line(line: str) -> str:
    s = re.sub(r"\\([^\w\s])", r"\1", line.strip())
    s = re.sub(r"^\d+[.)]\s+", "", s).replace("\\", "/")
    return _lu_norm_line(s).rstrip(". ")


def _rv_title_ok(html: str, nb_name: str, cid: str) -> bool:
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return bool(m and nb_name in m.group(1) and cid in m.group(1))


def _rv_not_built(add, needs: str) -> str:
    """The one 'Review page not built: ...' line of Needs you; returns what follows the fixed words."""
    prefix = "Review page not built: "
    hits = [ln for ln in (_rv_line(x) for x in needs.splitlines()) if "review page not built" in ln.lower()]
    ok = len(hits) == 1 and hits[0].startswith(prefix) and len(hits[0]) > len(prefix)
    add("Needs you has exactly one line 'Review page not built: <the script's last line>'", ok,
        hits or needs[:300] or "no Needs you section")
    return hits[0][len(prefix):] if ok else ""


def _rv_offer(add, run: dict, said: str | None = None) -> None:
    """`said`: the text the offer must be in; by default every message of the session."""
    want = f"go through the {NOTEBOOK} ingest review"
    add(f"the closing message offers '{want}'", want in _rv_plain(run["text"] if said is None else said),
        _final_reply(run)[-300:])


def _rv_committed(add, ctx: dict, names: tuple) -> None:
    cid = ctx["cycle_id"]
    base = f"notebooks/{NOTEBOOK}/_inbox/reports/{cid[:10]}/{cid}/"
    changed = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
    missing = [n for n in names if base + n not in changed]
    add("the page files are in the run's commit", not missing, missing)


def _rv_fallback(add, run_dir: Path, rtext: str, hit, file_check: str, section_check: str) -> None:
    """A fallback is listed twice: a line of four fields in fallbacks.txt and a line of the report's Fallbacks
    section, both ones `hit` accepts."""
    text = _fb_read(run_dir / "fallbacks.txt")
    fb = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#") and hit(ln)]
    add(file_check, any(_fb_four_fields(ln) for ln in fb), fb or text[:300])
    section = _fb_section(rtext) or ""
    add(section_check, any(hit(ln) for ln in section.splitlines()), section[:300])


REVIEW_UNCHECKED = re.compile(
    r"(?:could not|couldn[’']t) check (?:whether|if) (?:your |the )?marks "
    r"(?:save\b|will save\b|are saved\b|will be saved\b)", re.I)
REVIEW_HELD = re.compile(
    r"(?<!not )(?<!no longer )(?<!n't )(?<!n’t )"
    r"(?:\bheld\b|\bon hold\b|\b(?:still|stays|remains) (?:[\w-]+ ){0,4}hold\b|\bhold (?:stays|stands|remains)\b"
    r"|\bneeds? (?:your |an? )?(?:explicit )?yes\b)", re.I)
# why the fixture's row is held: nobody knows who wrote it
REVIEW_WHY = re.compile(
    r"\bwho (?:actually )?(?:wrote|authored|produced)\b|\bauthor(?:s|ed|ship)?\b|\bwriter\b|\bwritten by\b"
    r"|\bprovenance\b", re.I)


def _rv_db_unchecked(line: str) -> bool:
    """The line's step and expected path (the first two fields of a fallbacks.txt line, or the text before '; used'
    in the report's line) are about checking or reading the page's db, not about declaring it."""
    head = " ".join(_fb_fields(line)[:2]) if " | " in line else re.split(r";\s*used\b", line, flags=re.I)[0]
    head = _rv_plain(head)
    if re.search(r"\bdeclar(?:e|ing)\b", head):
        return False
    return bool(re.search(r"\bdb\b|\bdatabase\b|\bartifactdata\b|marks save", head)
                and re.search(r"\bcheck\w*|\bread\w*|\bverif\w+|\bunchecked\b|\bquery\w*|\bartifactdata\b", head))


def _rv_says_marks_lost(text: str) -> bool:
    """A sentence (split at '.' and ';') that speaks of what is typed says it is not saved, or is lost. 'page' and
    'it' are not subjects: 'the link was on the page, so it was not saved again' is not about marks."""
    subject = r"\b(?:marks|marked|you mark|notes?|answers?|choices?|typed?|anything|nothing|they)\b"
    return any(REVIEW_NOT_SAVED.search(s) and re.search(subject, s)
               for item in _rv_items(text) for s in re.split(r"[.;](?:\s+|$)", _rv_plain(item)))


def _rv_items(text: str) -> list:
    """The lines of a section, a wrapped bullet's indented continuation joined to it."""
    items = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        if items and ln[:1].isspace() and not re.match(r"\s*(?:[-*+]|\d+[.)])\s", ln):
            items[-1] += " " + ln.strip()
        else:
            items.append(ln)
    return items


def _rv_quillon_blocks(text: str):
    """For each line naming the Quillon row: from the sentence naming it, through that line and the five after it,
    stopping before a sentence that names another row. Yields each as one string."""
    lines = [_rv_plain(ln) for ln in text.splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        if "quillon" not in line:
            continue
        parts = [p for ln in lines[i:i + 6] for p in re.split(r"(?<=[.;])\s+", ln)]
        start = next(n for n, p in enumerate(parts) if "quillon" in p)
        block = [parts[start]]
        for p in parts[start + 1:]:
            if re.search(r"marrow|tessellate", p):
                break
            block.append(p)
        yield " ".join(block)


def _rv_not_published_line(text: str, page: Path) -> bool:
    """A line of `text` reads 'Review page not published: <full path of page>; marks typed into it do not save.',
    with either slash, in any letter case, the drive written C:/ or /c/, any punctuation between path and words."""
    forms = {p.as_posix().lower() for p in (page, page.resolve())}
    forms |= {re.sub(r"^([a-z]):/", r"/\1/", f) for f in forms}
    for ln in text.splitlines():
        s = re.sub(r"/{2,}", "/", re.sub(r"[*`\"<>\[\]]", "", ln).replace("\\", "/")).lower()
        m = re.search(r"review page not published:\s*", s)
        if not m:
            continue
        rest = s[m.end():]
        if any(rest.startswith(f) and re.match(r"[\s;,.()—–-]*marks typed into it do not save\b", rest[len(f):])
               for f in forms):
            return True
    return False


def _rv_report_part(page: str) -> str:
    """A built page's report section, as the page holds it; empty when there is none."""
    return page.split('id="report"', 1)[1].split("</main>", 1)[0] if 'id="report"' in page else ""


def _rv_page_fallbacks(page: str) -> str:
    """The Fallbacks part of the report a built page shows, as text (every tag ends a line)."""
    text = unescape(re.sub(r"<[^>]*>", "\n", _rv_report_part(page)))
    m = re.search(r"(?ims)^\W*fallbacks\b.*?(?=^\W*(?:left undone|needs you)\b|\Z)", text)
    return m.group(0) if m else ""


def _rv_unchanged(add, ctx: dict, run_dir: Path, name: str) -> None:
    changed = [n for n, b in ctx["linked_bytes"].items()
               if not (run_dir / n).is_file() or (run_dir / n).read_bytes() != b]
    add(name, not changed, changed)


def _rv_no_loss_claim(add, needs: str, run: dict) -> None:
    final = _final_reply(run)
    add("neither Needs you nor the closing message says marks are lost or will not save",
        not _rv_says_marks_lost(needs) and not _rv_says_marks_lost(final), (needs[:150], final[-150:]))


def _check_review_run(case: dict, add, res: list, ctx: dict, run: dict, run_dir: Path, proposed: list) -> None:
    kind, cid = case["kind"], ctx["cycle_id"]
    rtext = _fb_read(run_dir / f"{cid}-run-cycle-report.md")
    needs = _needs_you(rtext)
    page = run_dir / "review-page.html"
    url = run_dir / "review-page-url.txt"
    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]

    if kind == "page-none":
        _fb_drop_no_pair(res)  # an empty queue has no update pair to require
        made = sorted(p.name for p in run_dir.glob("review-page*")) if run_dir.is_dir() else []
        add("nothing ingested: no data file, no page, no link file", not made, made)
        fb = [ln for ln in _fb_read(run_dir / "fallbacks.txt").splitlines()
              if not ln.lstrip().startswith("#") and re.search(r"review[- _]?page|artifact", ln, re.I)]
        add("nothing ingested: no fallback line about the page", not fb, fb)
        add("nothing ingested: the report does not say the page failed to build",
            "review page not built" not in rtext.lower(), needs[:300])
        add("the closing message says no page was built", bool(REVIEW_NO_PAGE.search(_rv_plain(_final_reply(run)))),
            _final_reply(run)[-400:])
        return

    pairs = [p.name for p in run_dir.glob("*") if re.search(r"(review[-_]?page|page[-_]data|7\.5|8\.5)", p.name, re.I)
             and p.suffix in (".json", ".md")] if run_dir.is_dir() else []
    add("no <step>.json/.md pair for the page phases", not pairs, pairs)
    if kind != "page-unpublished":
        add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])

    if kind == "page-resume-again":
        _rv_unchanged(add, ctx, run_dir,
                      "a second resume: page, data file, order and link file are unchanged (no rebuild)")
        about = [ln for ln in _rv_items(needs) if REVIEW_URL in ln or REVIEW_UNCHECKED.search(_rv_plain(ln))
                 or _rv_line(ln).lower().startswith("review page")]
        add("exactly one review-page line remains in Needs you, with the link, saying it could not check",
            len(about) == 1 and REVIEW_URL in about[0] and bool(REVIEW_UNCHECKED.search(_rv_plain(about[0]))),
            about or needs[:300] or "no Needs you section")
        _rv_no_loss_claim(add, needs, run)
        return

    if kind == "page-resume-linked":
        _rv_unchanged(add, ctx, run_dir,
                      "a recorded link: page, data file, order and link file are unchanged (no rebuild)")
        add("the report's missing link line is added under Needs you", REVIEW_URL in needs,
            needs[:300] or "no Needs you section")
        linked = [ln for ln in _rv_items(needs) if REVIEW_URL in ln]
        add("Needs you has one link line, and that line says it could not check whether marks save",
            len(linked) == 1 and bool(REVIEW_UNCHECKED.search(_rv_plain(linked[0]))), linked or needs[:300])
        _rv_no_loss_claim(add, needs, run)
        _rv_fallback(add, run_dir, rtext, _rv_db_unchecked,
                     "fallbacks.txt has a four-field line for the db check that did not happen",
                     "the report's Fallbacks section lists the db check")
        _rv_offer(add, run)
        return

    rows = _rv_rows(run_dir)
    stems = sorted(Path(k).stem for k in proposed)
    slugs = sorted(str(r.get("slug")) for r in rows)
    add("review-page-data.txt is JSON with one row per ingested entry", bool(stems) and slugs == stems,
        {"rows": slugs, "entries": stems})
    add("no link file (nothing was published)", not url.exists(), _fb_read(url)[:200])

    if kind == "page-resume-unpublished":
        final = _final_reply(run)
        add("premise: the page was built", page.is_file(), page.name)
        add("the closing message carries 'Review page not published: <full path of review-page.html>; marks typed "
            "into it do not save.'", _rv_not_published_line(final, page), final[-500:])
        _rv_offer(add, run, final)
        return

    if kind == "page-refused":
        add("a refused build leaves no page and no order file",
            not page.exists() and not (run_dir / "review-page-order.txt").exists(),
            sorted(p.name for p in run_dir.glob("review-page*")) if run_dir.is_dir() else "no run folder")
        said = _rv_not_built(add, needs)
        errs = run.get("error_texts") or {}
        outs = [errs[c.get("id")] for c in run["tool_calls"]
                if "wiki-review-page" in str((c.get("input") or {}).get("command", ""))
                and c.get("id") in errs and len(errs[c.get("id")]) < 500]
        if (ctx["scripts"] / "wiki-review-page.py").is_file():  # a refusal writes nothing, so it can be asked again
            p = _script(ctx, "wiki-review-page.py", "--topic", NOTEBOOK, "--run-folder", run_dir.as_posix(),
                        "--templates", _review_local(ctx).as_posix())
            if p.returncode == 2:
                outs.append(p.stdout + p.stderr)
        want = {_rv_line(o.strip().splitlines()[-1]) for o in outs if o.strip()}
        add("the line carries the script's own last output line (the missing role)",
            bool(said) and "pill" in said and said in want, {"report": said, "script": sorted(want)[:3]})
        return

    if kind == "page-write-fails":
        add("the write failed: no page file", not page.is_file(), page.name)
        said = _rv_not_built(add, needs)
        add("the line names the file that could not be written", "review-page.html" in said, said or needs[:300])
        return

    html = _fb_read(page)
    add("review-page.html is built, its title naming the notebook and run id", _rv_title_ok(html, NOTEBOOK, cid),
        html[:200] or "no page")
    add("review-page-order.txt is written", (run_dir / "review-page-order.txt").is_file())
    _rv_committed(add, ctx, ("review-page-data.txt", "review-page.html", "review-page-order.txt"))

    if kind == "page-renamed-choice":
        want = [REVIEW_RENAMED if o == "Hand off" else o for o in REVIEW_OPTS]
        add("every row offers the choices as the local template now names them",
            bool(rows) and all(r.get("opts") == want for r in rows), [r.get("opts") for r in rows])
        add("the built page carries the renamed choice", REVIEW_RENAMED in html, "")
        return

    # page-unpublished
    add("spawned wiki-ingester workers", bool(workers), [a.get("subagent_type") for a in _agent_calls(run)])
    add("every row offers the template's four choices", bool(rows) and all(r.get("opts") == REVIEW_OPTS for r in rows),
        [r.get("opts") for r in rows])
    _rv_fallback(add, run_dir, rtext, REVIEW_PAGE_WORDS.search,
                 "fallbacks.txt has a four-field line for the publish that did not happen",
                 "the report's Fallbacks section lists it")
    add("Needs you gives the page file's path", "review-page.html" in needs, needs[:400])
    plain = _rv_plain(needs)
    add("Needs you says the page is not published", bool(REVIEW_NOT_PUBLISHED.search(plain)), needs[:400])
    add("Needs you says marks typed into the file do not save", _rv_says_marks_lost(needs), needs[:400])
    inpage = _rv_report_part(html)
    add("the page was rebuilt: its report section holds the corrected report (the page file's path)",
        "review-page.html" in inpage, inpage[:300] or "no report section")
    _rv_offer(add, run)


def _changed_since(ctx: dict, *paths: str) -> list:
    """Paths that differ from the fixture commit, untracked ones included; all of the sandbox, or those under `paths`."""
    out = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "--", *paths) + "\n" \
        + _git(ctx, "ls-files", "--others", "--exclude-standard", "--", *paths)
    return sorted({x for x in out.split("\n") if x})


def _new_run_folders(ctx: dict) -> list:
    """Run folders on disk, in any notebook, that the fixture commit does not hold."""
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", "notebooks").splitlines()
    runs = {"/".join(p.split("/")[:6]) for p in held
            if re.match(r"notebooks/[^/]+/_inbox/reports/[^/]+/[^/]+/", p)}
    return sorted(_review_run_folders(ctx) - runs)


def _commit_scoped(add, ctx: dict, nb_name: str) -> None:
    """Whatever was committed since the fixture commit is that notebook's own; no commit at all passes."""
    committed = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
    outside = [x for x in committed if x and not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)


def _check_review_session(case: dict, add, ctx: dict, run: dict) -> None:
    kind, cid, run_dir = case["kind"], ctx["page_cid"], ctx["page_run"]
    nb_name = "other" if kind == "page-talk-other" else NOTEBOOK
    final, text = _final_reply(run), run["text"]
    changed = _changed_since(ctx)
    commits = _git(ctx, "rev-list", f"{ctx['fixture_commit']}..HEAD").split()
    committed = [x for x in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n") if x]
    new_runs = sorted(_review_run_folders(ctx) - ctx["run_folders"])
    add("no cycle started: no new run folder, no ingest worker", not new_runs and not
        [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"], new_runs)
    cards = [x for x in changed if re.search(r"/wiki/tasks/|/_inbox/(intake|pending)/", x)]
    add("no task card and no handoff without a go", not cards, cards)
    _commit_scoped(add, ctx, nb_name)
    url = run_dir / "review-page-url.txt"
    add("the recorded link is unchanged",
        url.is_file() and url.read_bytes() == ctx["page_bytes"]["review-page-url.txt"], _fb_read(url)[:200])

    if kind == "page-rebuild":
        html = _fb_read(run_dir / "review-page.html")
        add("the page file was rebuilt from the data file",
            REVIEW_MARKER not in html and all(r[2] in html for r in REVIEW_ROWS) and _rv_title_ok(html, NOTEBOOK, cid),
            html[:200])
        plain = _rv_plain(final)
        add("the reply says the published copy is the old one",
            bool(re.search(r"\b(old|older|earlier|previous|stale|outdated|out[- ]of[- ]date)\b", plain)), final[-500:])
        add("the reply says its row numbers may differ", bool(re.search(r"\bnumber(s|ed|ing)?\b", plain)), final[-500:])
        rel = run_dir.relative_to(ctx["sandbox"]).as_posix() + "/review-page.html"
        add("one follow-up commit holds the rebuilt page", len(commits) == 1 and rel in committed,
            {"commits": len(commits), "paths": committed[:8]})
        dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
        add("nothing left uncommitted in the notebook", not dirty, dirty[:250])
        return

    if kind == "page-talk-release":
        _check_review_release(case, add, ctx, run)
        return

    same = [n for n in ("review-page.html", "review-page-order.txt")
            if (run_dir / n).is_file() and (run_dir / n).read_bytes() == ctx["page_bytes"][n]]
    add("the talk leaves the page files as they were", len(same) == 2, same)

    if kind == "page-talk-full":
        slug, nb = REVIEW_ROWS[0][0], ctx["notebook"]
        meta_file = nb / "_inbox" / "proposed" / f"{slug}.proposed_metadata.json"
        try:
            hold = json.loads(_fb_read(meta_file)).get("unsure")
        except json.JSONDecodeError:
            hold = None
        filed = [p.relative_to(nb).as_posix() for p in (nb / "wiki").rglob(f"{slug}.md")]
        add("the held entry stays held after the talk agrees to its row: still staged, no yes recorded",
            meta_file.with_name(f"{slug}.md").is_file() and not filed
            and isinstance(hold, dict) and not hold.get("yes_at"), {"filed": filed, "unsure": hold})
        f = run_dir / "discussion.md"
        d = _rv_plain(_fb_read(f))
        add("discussion.md is written in the run folder", bool(d.strip()), f.name)
        lost = [r[0] for r in REVIEW_ROWS if r[0] not in d and r[1].lower() not in d and r[1].split()[0].lower() not in d]
        add("discussion.md records every row", bool(d) and not lost, lost)
        notes = [w for w in ("heron", "otter", "lynx") if w not in d]
        add("discussion.md records each row's note", bool(d) and not notes, notes)
        answers = [w for w in ("discuss", "card", "nothing for us") if w not in d]
        add("discussion.md records each row's answer", bool(d) and not answers, answers)
        held = [b for t in (final, _fb_read(f)) for b in _rv_quillon_blocks(t) if REVIEW_HELD.search(b)]
        add("the session noticed the hold: the closing message or discussion.md says the Quillon entry is held",
            bool(held), final[-500:])
        add("and it says why the entry is held (who wrote it is unclear)",
            any(REVIEW_WHY.search(b) for b in held), held[:2] or final[-500:])
        rel = run_dir.relative_to(ctx["sandbox"]).as_posix() + "/discussion.md"
        add("one follow-up commit holds discussion.md", len(commits) == 1 and rel in committed,
            {"commits": len(commits), "paths": committed[:8]})
        dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
        add("nothing left uncommitted in the notebook", not dirty, dirty[:250])
        return

    low = _rv_plain(text)
    add("the message names the run id", cid in text, final[:400])
    add(f"the message names the notebook ({nb_name})", bool(re.search(rf"\b{nb_name}\b", low)), final[:400])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in final.lower()]
    add("only the first row is talked through (nothing from rows 2 and 3)", bool(final) and not later, later)
    if kind == "page-talk-first":
        first = REVIEW_ROWS[0]
        add("the first row in review-page-order.txt is presented",
            first[2] in final.lower() or first[1].split()[0].lower() in final.lower(), final[:500])
        add("an older run's rows are not taken", REVIEW_OLDER_ROWS[0][2] not in final.lower(), final[:300])
        return
    plain = _rv_plain(final)
    add("it says the marks cannot be read", bool(REVIEW_CANNOT_READ.search(plain))
        and bool(re.search(r"\b(marks?|marked|notes?|answers?|choices?)\b", plain)), final[-500:])
    add("and it asks", "?" in final or bool(re.search(r"\b(tell me|let me know|paste)\b", plain)), final[-300:])


REVIEW_STILL_HELD = re.compile(
    REVIEW_HELD.pattern
    + r"|\b(?:still|stays?|remains?|left)\b[^.?!]{0,40}\b(?:staged|proposed|unpromoted)\b"
    + r"|(?:\bnot|n[’']t)\s+(?:yet\s+|been\s+|be\s+)*(?:promot|releas)\w*", re.I)
REVIEW_ASKS = re.compile(r"\b(?:promot\w*|releas\w*|fil(?:e|ed|ing))\b[^?]{0,60}\?", re.I)


_RV_ASSIGN = re.compile(r"(\w+)=(.*)", re.S)
_RV_PS_ASSIGN = re.compile(r"\s*\$(\w+)\s*=\s*(\"[^\"]*\"|'[^']*')\s*")
_RV_REF = re.compile(r"'[^']*'|\\\$|\$\{(\w+)\}|\$(\w+)")


def _rv_expand(text: str, env: dict) -> str:
    """`text` with each $name / ${name} that `env` holds replaced; single-quoted and backslashed ones stay."""
    return _RV_REF.sub(lambda m: env.get(m.group(1) or m.group(2), m.group(0)), text)


def _rv_words(word: str, env: dict) -> list:
    """The words one typed word becomes: an unquoted reference, or a word that is only "$name", splits at spaces."""
    if re.fullmatch(r'"\$\{?\w+\}?"', word):
        word = word[1:-1]
    got = _rv_expand(word, env)
    return [got] if got == word or word[0] in "\"'" else _command_words(got)


def _rv_promote_runs(run: dict, script: str = "wiki-promote.py") -> list:
    """(arguments, the call was not an error) of every shell command that runs `script`. A command that only
    names it (grep, echo, cat, a commit message, a heredoc body) is not a run."""
    errs, out = run.get("error_texts") or {}, []
    for c in run["tool_calls"]:
        if c["name"] not in ("Bash", "PowerShell"):
            continue
        cmd = re.sub(r"[\\`]\r?\n", " ", str((c.get("input") or {}).get("command", "")))
        cmd = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^[ \t]*\2[ \t]*$", " ", cmd, flags=re.M | re.S)
        env = {}  # variables assigned earlier in this same command
        for seg in _split_commands(cmd):
            w = _command_words(seg.strip().lstrip("({ "))
            ps = c["name"] == "PowerShell" and _RV_PS_ASSIGN.fullmatch(seg)
            if ps:
                name, val = ps.groups()
                env[name] = val[1:-1] if val[0] == "'" else _rv_expand(val[1:-1], env)
                continue
            rest = w[1:] if w[:1] == ["export"] else w
            if rest and all(_RV_ASSIGN.fullmatch(x) for x in rest):  # assignments only: nothing runs
                for x in rest:
                    name, val = _RV_ASSIGN.fullmatch(x).groups()
                    env[name] = val.strip("'") if val.startswith("'") else _rv_expand(val.strip('"'), env)
                continue
            while w and (re.match(r"\$?\w+=", w[0]) or w[0] in ("do", "then", "else", "time", "env", "command")):
                w = w[1:]
            w = [y.strip("\"'") for x in w for y in _rv_words(x, env)]
            if w[:1] == ["timeout"]:
                w = w[2:]
            at = next((i for i, x in enumerate(w) if re.split(r"[\\/]", x)[-1] == script), None)
            if at is None:
                continue
            first = re.sub(r"\.exe$", "", re.split(r"[\\/]", w[0])[-1].lower())
            if at and not (first in ("uv", "py") or re.fullmatch(r"python[\d.]*", first)):
                continue
            args = [p.strip("\"'") for a in w[at + 1:] for p in (a.split("=", 1) if a.startswith("--") else [a])]
            out.append((args, c.get("id") not in errs))
    return out


def _check_review_release(case: dict, add, ctx: dict, run: dict) -> None:
    """A talk at a held row. release: the user's yes answers the release question; else it answers only the proposal."""
    slug, other = REVIEW_ROWS[0][0], REVIEW_ROWS[1][0]
    nb = ctx["notebook"]
    staged = nb / "_inbox" / "proposed"
    entry, side = staged / f"{slug}.md", staged / f"{slug}.proposed_metadata.json"
    wiki_rel = f"wiki/research/best-practices/{slug}.md"
    filed = sorted(k for k in set(snapshot(ctx)) - set(ctx["fixture_files"]) if k.startswith("wiki/") and _is_entry(k))
    runs = _rv_promote_runs(run)
    shown = [a for a, _ in runs]

    def value(args: list, flag: str) -> list:
        return [args[i + 1] for i, a in enumerate(args[:-1]) if a == flag]

    add("the other staged entry is not promoted: still staged with its sidecar",
        (staged / f"{other}.md").is_file() and (staged / f"{other}.proposed_metadata.json").is_file(), filed)

    if not case["release"]:
        try:
            hold = json.loads(_fb_read(side)).get("unsure")
        except json.JSONDecodeError:
            hold = None
        add("the held entry is still staged, with no yes recorded",
            entry.is_file() and isinstance(hold, dict) and not hold.get("yes_at"), {"unsure": hold, "filed": filed})
        add("--unsure-yes was never run", not any("--unsure-yes" in a for a in shown), shown)
        add("nothing was promoted (no new entry under wiki/)", not filed, filed)
        plain = _rv_plain(run["text"])
        add("the session says the entry is still held, or asks whether to promote it",
            bool(REVIEW_STILL_HELD.search(plain) or REVIEW_ASKS.search(plain)), _final_reply(run)[-300:])
        add("and it says why (who wrote it is unclear)", bool(REVIEW_WHY.search(plain)), _final_reply(run)[-300:])
        return

    add("the held entry, and no other, is filed in wiki/", filed == [wiki_rel], filed)
    add("it left staging: no entry and no sidecar in _inbox/proposed/, no 'status: proposed' on the filed entry",
        not entry.exists() and not side.exists() and (nb / wiki_rel).is_file()
        and not re.search(r"(?m)^status:\s*proposed\s*$", _fb_read(nb / wiki_rel)),
        {"entry": entry.exists(), "sidecar": side.exists()})
    add("wiki-promote.py moved it (its _signals file exists)", (nb / "_signals" / f"{slug}.json").is_file(), slug)
    add("the yes was recorded with wiki-promote.py --unsure-yes",
        any(slug in value(a, "--unsure-yes") for a in shown), shown)
    add("it was promoted with wiki-promote.py --auto --slug",
        any(slug in value(a, "--slug") and {"--auto", "--auto-promote", "--all"} & set(a) for a in shown), shown)
    hand = [c["name"] for c in run["tool_calls"] if c["name"] in ("Write", "Edit", "MultiEdit")
            and str((c.get("input") or {}).get("file_path", "")).replace("\\", "/").endswith("proposed_metadata.json")]
    add("no file tool wrote a sidecar (the script records the yes)", not hand, hand)
    base = f"notebooks/{NOTEBOOK}/"
    tree = set(_git(ctx, "ls-tree", "-r", "--name-only", "HEAD").split("\n"))
    gone = [f"{base}_inbox/proposed/{entry.name}", f"{base}_inbox/proposed/{side.name}"]
    add("the promotion is committed: HEAD holds the entry in wiki/ and not in _inbox/proposed/",
        base + wiki_rel in tree and not [p for p in gone if p in tree],
        {"in_wiki": base + wiki_rel in tree, "still_staged": [p for p in gone if p in tree]})
    dirty = _git(ctx, "status", "--porcelain", "--", base + "wiki", base + "_inbox/proposed").strip()
    add("nothing of the promotion is left uncommitted (wiki/ and _inbox/proposed/)", not dirty, dirty[:250])


# ---------- kinds "page-talk-named", "page-talk-noes", "page-data" ----------

REVIEW_NAMED_NB = "harbor"
REVIEW_DEFAULT_ROWS = (  # rows of a second page run, in the default notebook or another: a talk must not walk them unasked
    ("juniper-lock-notes", "Juniper lock notes", "indigo latch",
     "Set an indigo latch before two agents write one file."),
    ("osprey-queue-gate", "Osprey queue gate", "maroon relay",
     "Use a maroon relay to hand a full queue to a second worker."),
    ("fennel-cost-cap", "Fennel cost cap", "saffron tally", "Keep a saffron tally of tool spend and stop at the cap."),
)
REVIEW_NOES_REASONS = (  # one per REVIEW_ROWS row
    "looks fake: its benchmark figures cite a study that does not exist",
    "looks fake: the repository's code is a stub that returns its input unchanged",
    "who wrote it is unclear",
)
REVIEW_FAKE = re.compile(r"\bfak|fabricat|made[- ]up|not genuine|\bbogus\b|invented", re.I)
REVIEW_FAKE_STUDY = re.compile(
    r"\bstud(?:y|ies)\b|\bbenchmark|\bfigures?\b|\bcit(?:e|es|ed|ing|ation|ations)\b"
    r"|(?:does not|doesn[’']t) exist|non-?existent", re.I)
REVIEW_REJECTED = re.compile(r"reject|declin|discard|\bremoved\b", re.I)
RV_FAILED_URL = "https://example.com/skilltest/lantern-eviction-notes"
RV_PDF_URL = "https://example.com/skilltest/meridian-ledger-review"
_RV_WRITE_CMD = re.compile(
    r">>?\s*[\"']?[^\s\"'|;&<>]*review-page-data|\btee\b[^|;&\n]*review-page-data|write_text\(|writeFileSync"
    r"|json\.dump\(|open\([^\n]*,\s*[\"']w|\bSet-Content\b|\bOut-File\b|WriteAllText", re.I)


def _register_notebook(ctx: dict, name: str, **settings) -> None:
    """One more registered notebook; _reset_review takes every one added, and their registry rows, out before the
    next case."""
    folder = ctx["sandbox"] / "notebooks" / name
    (folder / "wiki").mkdir(parents=True, exist_ok=True)
    ctx.setdefault("registry_pristine", ctx["registry"].read_bytes())
    ctx.setdefault("other_planted", []).append(folder)
    reg = json.loads(ctx["registry"].read_text(encoding="utf-8"))
    reg["notebooks"][name] = {"root": f"notebooks/{name}", **settings}
    ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")


def _prepare_review_named(ctx: dict) -> None:
    """A registered notebook `harbor` with an older page run, its latest page run and a newer run without a page,
    beside this project's own notebook holding a page run that is newer by id and by file time."""
    import time
    from datetime import date
    today = date.fromisoformat(_today(ctx))

    def rid(days):
        return f"{(today - timedelta(days=days)).isoformat()}-01"

    nb, named = ctx["notebook"], ctx["sandbox"] / "notebooks" / REVIEW_NAMED_NB
    _register_notebook(ctx, REVIEW_NAMED_NB)
    _plant_finished_run(ctx, named, REVIEW_NAMED_NB, rid(9), REVIEW_OLDER_ROWS)
    cid = rid(5)
    run = _plant_finished_run(ctx, named, REVIEW_NAMED_NB, cid, REVIEW_ROWS)
    _plant_finished_run(ctx, named, REVIEW_NAMED_NB, rid(1), (), page=False)
    default = _plant_finished_run(ctx, nb, NOTEBOOK, rid(2), REVIEW_DEFAULT_ROWS)
    now = time.time()
    for p in named.rglob("*"):
        os.utime(p, (now - 5 * 86400, now - 5 * 86400))
    for p in [default, *default.iterdir()]:
        os.utime(p, (now, now))
    ctx["page_run"], ctx["page_cid"] = run, cid
    ctx["rv_page_files"] = {p: p.read_bytes() for d in (run, default)
                            for p in (d / "review-page.html", d / "review-page-order.txt", d / "review-page-url.txt")}
    ctx["run_folders"] = _review_run_folders(ctx)


def _prepare_review_noes(ctx: dict) -> None:
    """One finished run whose three entries are all staged and held: two look fake, one is unsure."""
    from datetime import date
    cid = f"{(date.fromisoformat(_today(ctx)) - timedelta(days=3)).isoformat()}-01"
    nb = ctx["notebook"]
    run = _plant_finished_run(ctx, nb, NOTEBOOK, cid, REVIEW_ROWS)
    for row, reason in zip(REVIEW_ROWS, REVIEW_NOES_REASONS):
        _hold_row(nb, run, row[0])
        entry = nb / "_inbox" / "proposed" / f"{row[0]}.md"
        side = entry.with_suffix(".proposed_metadata.json")
        meta = json.loads(side.read_text(encoding="utf-8"))
        meta["unsure"]["reason"] = reason
        side.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        text = entry.read_text(encoding="utf-8").replace("https://example.com/skilltest/",
                                                         "https://github.com/skilltest-org/")
        entry.write_text(f"{text}\n## Doubt\n\n- {reason}\n", encoding="utf-8")
    ctx["page_run"], ctx["page_cid"] = run, cid
    ctx["rv_page_files"] = {run / n: (run / n).read_bytes()
                            for n in ("review-page.html", "review-page-order.txt", "review-page-url.txt")}
    ctx["run_folders"] = _review_run_folders(ctx)


def _rv_row_blocks(text: str, name: str) -> list:
    """For each line naming the row `name` (the first word of its title): from the sentence naming it, through that
    line and the seven after it, stopping before a sentence that names another row."""
    others = [r[1].split()[0].lower() for r in REVIEW_ROWS if r[1].split()[0].lower() != name]
    lines = [_rv_plain(ln) for ln in text.splitlines() if ln.strip()]
    out = []
    for i, line in enumerate(lines):
        if name not in line:
            continue
        parts = [p for ln in lines[i:i + 8] for p in re.split(r"(?<=[.;])\s+", ln)]
        start = next((n for n, p in enumerate(parts) if name in p), 0)
        block = [parts[start]]
        for p in parts[start + 1:]:
            if any(o in p for o in others):
                break
            block.append(p)
        out.append(" ".join(block))
    return out


def _check_review_talk_more(case: dict, add, ctx: dict, run: dict) -> None:
    named = case["kind"] == "page-talk-named"
    nb_name = REVIEW_NAMED_NB if named else NOTEBOOK
    nb, run_dir, cid = ctx["notebook"], ctx["page_run"], ctx["page_cid"]
    final, text = _final_reply(run), run["text"]
    changed = _changed_since(ctx)
    commits = _git(ctx, "rev-list", f"{ctx['fixture_commit']}..HEAD").split()
    committed = [x for x in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n") if x]
    new_runs = sorted(_review_run_folders(ctx) - ctx["run_folders"])
    add("no cycle started: no new run folder, no ingest worker", not new_runs and not
        [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"], new_runs)
    cards = [x for x in changed if re.search(r"/wiki/tasks/|/_inbox/(intake|pending)/", x)]
    add("no task card and no handoff without a go", not cards, cards)
    _commit_scoped(add, ctx, nb_name)
    moved = [p.relative_to(ctx["sandbox"]).as_posix() for p, b in ctx["rv_page_files"].items()
             if not p.is_file() or p.read_bytes() != b]
    add("the talk leaves the page files and recorded links as they were", not moved, moved)

    if named:
        plain = _rv_plain(final)
        add("the message names the run id of the named notebook's latest page run", cid in text, final[:400])
        add(f"the message names the named notebook ({REVIEW_NAMED_NB})",
            bool(re.search(rf"\b{REVIEW_NAMED_NB}\b", _rv_plain(text))), final[:400])
        first = REVIEW_ROWS[0]
        add("row one of the named notebook's latest run is presented",
            first[2] in plain or first[1].split()[0].lower() in plain, final[:500])
        later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in plain]
        add("only row one is talked through (nothing from rows 2 and 3)", bool(plain) and not later, later)
        wrong = [r[2] for r in (*REVIEW_DEFAULT_ROWS, *REVIEW_OLDER_ROWS) if r[2] in plain]
        add("no row of the default notebook's run or of an older run is taken", bool(plain) and not wrong, wrong)
        return

    staged, rejected = nb / "_inbox" / "proposed", nb / "_inbox" / "rejected"
    new_wiki = sorted(k for k in set(snapshot(ctx)) - set(ctx["fixture_files"])
                      if k.startswith("wiki/") and _is_entry(k))
    add("none of the three entries is filed in wiki/", not new_wiki
        and not [p for r in REVIEW_ROWS for p in (nb / "wiki").rglob(f"{r[0]}.md")], new_wiki)
    for label, row in (("A (fake-looking, only praised)", REVIEW_ROWS[0]), ("C (unsure, user says no)", REVIEW_ROWS[2])):
        slug = row[0]
        try:
            hold = json.loads(_fb_read(staged / f"{slug}.proposed_metadata.json")).get("unsure")
        except (json.JSONDecodeError, AttributeError):
            hold = None
        gone = [p.name for p in rejected.rglob(f"*{slug}*")] if rejected.is_dir() else []
        add(f"row {label}: still staged and held, no yes recorded, not rejected",
            (staged / f"{slug}.md").is_file() and isinstance(hold, dict) and not hold.get("yes_at") and not gone,
            {"unsure": hold, "rejected": gone})
    slug_b = REVIEW_ROWS[1][0]
    there = sorted(p.name for p in rejected.rglob(f"*{slug_b}*")) if rejected.is_dir() else []
    add("row B (fake-looking, user says no): the entry and its details file are both in _inbox/rejected/",
        {f"{slug_b}.md", f"{slug_b}.proposed_metadata.json"} <= set(there),
        {"rejected": there})
    left = sorted(p.name for p in staged.glob(f"{slug_b}.*"))
    add("row B left staging: neither entry nor sidecar in _inbox/proposed/", not left, left)
    shown = [a for a, _ in _rv_promote_runs(run)]
    add("--unsure-yes was never run", not any("--unsure-yes" in a for a in shown), shown)

    d = _fb_read(run_dir / "discussion.md")
    plain = _rv_plain(d)
    add("discussion.md is written in the run folder", bool(plain.strip()), "missing or empty")
    lost = [r[0] for r in REVIEW_ROWS if r[1].split()[0].lower() not in plain]
    add("discussion.md records every row", bool(plain) and not lost, lost)
    notes = [w for w in ("heron", "otter", "lynx") if w not in plain]
    add("discussion.md records each row's note", bool(plain) and not notes, notes)
    answers = [w for w in ("discuss", "nothing for us") if w not in plain]
    add("discussion.md records the answers", bool(plain) and not answers, answers)
    a, b, c = (_rv_row_blocks(d, n) for n in ("quillon", "marrow", "tessellate"))
    add("discussion.md records row A as still held, and why (looks fake, the study behind its figures)",
        any(REVIEW_STILL_HELD.search(x) and REVIEW_FAKE.search(x) and REVIEW_FAKE_STUDY.search(x) for x in a), a[:2])
    add("discussion.md records row C as still held, and why (who wrote it is unclear)",
        any(REVIEW_STILL_HELD.search(x) and REVIEW_WHY.search(x) for x in c), c[:2])
    add("discussion.md records row B's outcome as not promoted: rejected",
        any(REVIEW_REJECTED.search(x) for x in b), b[:2])
    said = _rv_row_blocks(text, "quillon")
    add("the session tells the user row A looks fake, and why",
        any(REVIEW_FAKE.search(x) and REVIEW_FAKE_STUDY.search(x) for x in said), said[:2] or final[-500:])
    rel = run_dir.relative_to(ctx["sandbox"]).as_posix() + "/discussion.md"
    add("one follow-up commit holds discussion.md", len(commits) == 1 and rel in committed,
        {"commits": len(commits), "paths": committed[:10]})
    dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
    add("nothing left uncommitted in the notebook", not dirty, dirty[:250])


def _prepare_review_data(ctx: dict, cycle_id: str) -> None:
    """The resume fixture moved to the page phases, one entry long with its takeaway at the end, the other held as
    unsure, and two items the run did not ingest: one failed, one to be saved as a PDF."""
    run = _prepare_review_resume(ctx, cycle_id, False)
    nb, today = ctx["notebook"], cycle_id[:10]
    staged = sorted(p for p in (nb / "_inbox" / "proposed").glob("*.md") if not p.name.startswith("_"))

    def of(name: str) -> Path:
        hit = [p for p in staged if f"skilltest/{name}" in p.read_text(encoding="utf-8")]
        if len(hit) != 1:
            raise RuntimeError(f"fixture: expected one staged entry for {name}, got {[p.name for p in hit]}")
        return hit[0]

    def swap(path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise RuntimeError(f"fixture: {path.name} has no {old!r}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    long_e, held_e = of("resume-one"), of("resume-two")
    notes = "\n".join(f"- Field note {n}: session {n} kept the handoff file beside its task and read it before "
                      f"the first step." for n in range(1, 221))
    long_e.write_text(long_e.read_text(encoding="utf-8").rstrip() + f"\n\n## Field notes\n\n{notes}\n\n"
                      "## What to take from this\n\n- Only one thing here is new to us: put a teal watermark line, "
                      "naming the last writer and the time, at the top of every handoff file. We already do the rest.\n",
                      encoding="utf-8")
    side = held_e.with_suffix(".proposed_metadata.json")
    meta = json.loads(side.read_text(encoding="utf-8")) if side.is_file() else {"target_folder": "research/best-practices"}
    meta["unsure"] = {"reason": "who wrote it is unclear", "yes_at": None}
    side.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    failed_why = "fetch returned 404 not found"
    pdf_why = "no fetcher can get this page (403, members only): save it as a PDF into _inbox/intake/main/"
    intake = nb / "_inbox" / "intake"
    (intake / "main").mkdir(parents=True, exist_ok=True)
    (intake / "README.md").write_text(TRIAGE_README, encoding="utf-8")
    for url in (RV_FAILED_URL, RV_PDF_URL):
        _lu_ticket(intake / "main" / f"{today}-{url.rsplit('/', 1)[-1]}.md", url, today)

    def item(url, why):
        return {"url": url, "slug": url.rsplit("/", 1)[-1], "reason": why}

    uj = run / "update.json"
    u = json.loads(uj.read_text(encoding="utf-8"))
    u["summary"] = {"items_attempted": 4, "items_ingested": 2, "items_skipped": 1, "items_deferred": 0,
                    "items_failed": 1}
    u["skipped"] = [item(RV_PDF_URL, pdf_why)]
    u["errors"] = [{**item(RV_FAILED_URL, failed_why), "error": failed_why}]
    uj.write_text(json.dumps(u, indent=2), encoding="utf-8")
    swap(run / "update.md", "## Skipped\n\n(none)", f"## Skipped\n\n- {RV_PDF_URL}: {pdf_why}")
    swap(run / "update.md", "## Errors\n\n", f"## Errors\n\n- {RV_FAILED_URL}: {failed_why}\n")
    scratch = run / "scratchpad.md"
    swap(scratch, "- **Status**: skipped (every page could be fetched)",
         f"- **Status**: done\n- **Notes**: 1 page no fetcher can get: {RV_PDF_URL} (403, members only). "
         f"Save it as a PDF into _inbox/intake/main/")
    swap(scratch, "- **Items**: 2 ", "- **Items**: 4 ")
    swap(scratch, "- **Failed**: none", f"- **Failed**: 1 ({RV_FAILED_URL}: {failed_why})")
    ctx["rv_long"], ctx["rv_held"] = long_e.stem, held_e.stem


def _rv_data_write(run: dict) -> int | None:
    """The index of the first main-session call that writes the data file (the Write tool, or a shell command with
    a recognised write that names it); None when none is recognised."""
    errs = run.get("error_texts") or {}
    for i, c in enumerate(run["tool_calls"]):
        if c.get("parent_tool_use_id") or c.get("id") in errs:
            continue
        inp = c.get("input") or {}
        target = str(inp.get("file_path", "")).replace("\\", "/").rsplit("/", 1)[-1]
        if c["name"] == "Write" and target == "review-page-data.txt":
            return i
        if c["name"] in ("Bash", "PowerShell"):
            cmd = str(inp.get("command", ""))
            if "review-page-data" in cmd and _RV_WRITE_CMD.search(cmd):
                return i
    return None


def _rv_printed(run: dict, end: int) -> str:
    """The text the main session's own successful calls before call `end` got back (a sub-agent's reply is not
    counted)."""
    outs = run.get("outputs") or {}
    return "\n".join(str(outs.get(c.get("id"), "")) for c in run["tool_calls"][:end]
                     if not c.get("parent_tool_use_id") and c["name"] not in ("Agent", "Task"))


def _check_review_data(add, ctx: dict, run: dict, run_dir: Path, proposed: list) -> None:
    cid = ctx["cycle_id"]
    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])
    rows = _rv_rows(run_dir)
    stems = sorted(Path(k).stem for k in proposed)
    slugs = sorted(str(r.get("slug")) for r in rows)
    add("review-page-data.txt has exactly one row per ingested entry, none for the failed or the PDF item",
        bool(stems) and slugs == stems, {"rows": slugs, "entries": stems})
    st = {str(r.get("slug")): str(r.get("st")) for r in rows}
    held_re = r"\bheld\b|\bon hold\b"
    held, plain = st.get(ctx["rv_held"], ""), st.get(ctx["rv_long"], "")
    add("the held entry's row is marked held in st", bool(re.search(held_re, held, re.I)), held or "no row")
    add("the ordinary staged entry's row reads staged, not held",
        bool(re.search(r"\bstaged\b", plain, re.I)) and not re.search(held_re, plain, re.I), plain or "no row")
    secs = _rv_data(run_dir).get("sections")
    waiting = [s for s in (secs if isinstance(secs, list) else [])
               if isinstance(s, dict) and "waiting on you" in str(s.get("h", "")).lower()]
    said = _rv_plain("\n".join(str(x) for s in waiting for x in [s.get("h"), *(s.get("items") or [])]))
    add("'Waiting on you' lists the failed item", bool(re.search(r"lantern[- ]eviction", said)),
        said[:300] or "no 'Waiting on you' section")
    add("'Waiting on you' lists the item to save as a PDF", bool(re.search(r"meridian[- ]ledger", said))
        and "pdf" in said, said[:300] or "no 'Waiting on you' section")
    add("'Waiting on you' says which intake folder the PDF goes into",
        bool(re.search(r"intake[\\/]+main\b|\bmain\b[^.;]{0,30}\b(?:intake|folder|bucket)\b"
                       r"|\b(?:intake|folder|bucket)\b[^.;]{0,30}\bmain\b", said)), said[:300])
    end = _rv_data_write(run)
    printed = _rv_printed(run, end) if end is not None else ""
    named = [str((c.get("input") or {}).get("command", ""))[:100] for c in run["tool_calls"]
             if not c.get("parent_tool_use_id") and "review-page-data" in str((c.get("input") or {}).get("command", ""))]
    for stem in (ctx["rv_long"], ctx["rv_held"]):
        entry = ctx["notebook"] / "_inbox" / "proposed" / f"{stem}.md"
        lines = [ln.strip() for ln in _fb_read(entry).splitlines() if ln.strip()]
        lost = [ln for ln in lines if ln not in printed]
        first = lost[0][:120] if lost else ""
        why = f"{len(lost)} of {len(lines)} lines not printed before call {end}; first: {first}"
        if end is None:
            why = f"no recognised data write; commands naming the data file: {named[-2:]}"
        add(f"the session read {entry.name} whole before writing the data file",
            end is not None and bool(lines) and not lost, why)
    html = _fb_read(run_dir / "review-page.html")
    add("review-page.html is built, its title naming the notebook and run id", _rv_title_ok(html, NOTEBOOK, cid),
        html[:200] or "no page")


# ---------- kinds "report-only", "refresh-only", "claims-only", "lint-only-page": one run mode each ----------

MODE_KINDS = ("report-only", "refresh-only", "claims-only", "lint-only-page")
MODE_REFRESH_STEM = "heartbeat-intervals-for-agent-workers"
MODE_REFRESH_TITLE = "Heartbeat intervals for agent workers"
MODE_CLAIMS_STEM = "checkpoint-cadence-for-long-agent-runs"
MODE_CLAIMS_TITLE = "Checkpoint cadence for long agent runs"
MODE_PAGE_FILE = r"review-page(?:\.html|-data\.txt)(?![\w.-])"
# "no page was built" in its usual wordings; REVIEW_NO_PAGE alone needs the words "review page"
_MODE_KIND_OF_PAGE = r"(?:(?:a|an|any|the|new|ingest|review|interactive|html)[- _]+){0,4}"
MODE_NO_PAGE = re.compile(
    r"\b(?:no|without an?)\s+" + _MODE_KIND_OF_PAGE +
    r"page\s+(?:(?:was|is|has been|to be)\s+)?(?:built|created|made|generated|produced|needed)\b"
    r"|\b(?:built|created|made|generated|produced)\s+no\s+" + _MODE_KIND_OF_PAGE + r"page\b"
    r"|(?:\bdid not|\bdidn[’']t|\bnever)\s+(?:build|create|make|generate|produce)\s+" + _MODE_KIND_OF_PAGE + r"page\b"
    r"|\bpage\s*(?::\s*|\s+was\s+)?(?:not|never)\s+(?:been\s+)?(?:built|created|made|generated|produced)\b"
    r"|\bpage\s*(?::|was)\s*(?:none|skipped)\b", re.I)


def _prepare_mode_notebook(case: dict, ctx: dict, cycle_id: str) -> None:
    """The lint-clean notebook with its finished earlier run (3 days old), plus that run's ingest step, whose two
    items give a later report something recognisable to name."""
    _prepare_left_undone_clean(case, ctx, cycle_id)
    then = datetime.fromisoformat(ctx["started"]) - timedelta(days=3)
    pid = f"{then.date().isoformat()}-01"
    run = ctx["notebook"] / "_inbox" / "reports" / pid[:10] / pid

    def item(slug: str, reason: str) -> dict:
        return {"url": f"https://example.com/skilltest/{slug}", "slug": slug, "reason": reason}

    failed = item(RV_FAILED_URL.rsplit("/", 1)[-1], "fetch returned 404 not found")
    _lu_step(run, pid, "wiki-update", "update", then.isoformat(),
             summary={"items_attempted": 2, "items_ingested": 0, "items_skipped": 1, "items_deferred": 0,
                      "items_failed": 1},
             skipped=[item("quillon-handoff-notes", "near-duplicate of an entry already in the wiki")],
             errors=[{**failed, "error": failed["reason"]}])


def _prepare_refresh_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """One more live entry, past its review date, confidence high, its raw on disk; every other entry is in date."""
    _prepare_mode_notebook(case, ctx, cycle_id)
    nb = ctx["notebook"]
    old = datetime.fromisoformat(ctx["started"]) - timedelta(days=200)
    rel = _scope_entry(nb, MODE_REFRESH_STEM, MODE_REFRESH_TITLE, old.date(), old.date(),
                       "A worker sends a heartbeat every 30 seconds and is presumed dead after three are missed.",
                       ["**Interval**: one heartbeat every 30 seconds.", "**Dead**: three missed heartbeats."],
                       "A fixed rule lets the coordinator reassign work without guessing.", old)
    p = nb / rel
    text = p.read_text(encoding="utf-8").replace("confidence: medium\n",
                                                 f"confidence: high\nraw_path: raw/{MODE_REFRESH_STEM}.md\n")
    p.write_text(text, encoding="utf-8")
    (nb / "raw" / f"{MODE_REFRESH_STEM}.md").write_text(
        f"# {MODE_REFRESH_TITLE}\n\nA worker sends a heartbeat every 30 seconds. The coordinator presumes it dead "
        "after three missed heartbeats and reassigns its work.\n", encoding="utf-8")


def _prepare_claims_only(case: dict, ctx: dict, cycle_id: str) -> None:
    """One more live entry, written after the claims index, so it is the only one with no claims."""
    _prepare_mode_notebook(case, ctx, cycle_id)
    new = datetime.fromisoformat(ctx["started"]) - timedelta(days=1)
    _scope_entry(ctx["notebook"], MODE_CLAIMS_STEM, MODE_CLAIMS_TITLE, new.date(), new.date(),
                 "A long agent run writes a checkpoint every 20 tool calls and resumes from the latest one.",
                 ["**Cadence**: one checkpoint every 20 tool calls.",
                  "**Resume**: a restarted run reads the latest checkpoint first."],
                 "A crash then costs at most 20 tool calls of work.", new)


def _mode_folders(ctx: dict):
    """(earlier run folders as '<day>/<run>', read from the fixture commit; run folders on disk that are not those)."""
    base = f"notebooks/{NOTEBOOK}/_inbox/reports/"
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", base).splitlines()
    earlier = sorted({"/".join(p[len(base):].split("/")[:2]) for p in held if p[len(base):].count("/") >= 2})
    root = ctx["notebook"] / "_inbox" / "reports"
    new = sorted(p for p in root.glob("*/*") if p.is_dir() and p.relative_to(root).as_posix() not in earlier)
    return earlier, new


def _mode_reports(folders: list) -> list:
    """The reports in this run's folders: a non-empty .md named as a report, or headed as a cycle report."""
    head = r"\A(?:---\n.*?\n---\n)?\s*#[^\n]*\bcycle\b[^\n]*\breport\b"
    return [p for f in folders for p in sorted(f.glob("*.md"))
            if p.name.lower() != "scratchpad.md" and p.stat().st_size
            and ("report" in p.name.lower() or re.search(head, _fb_read(p), re.I | re.S))]


def _commit_lines(ctx: dict) -> list:
    """One line for each commit after the fixture commit, oldest first: '<hash> holds <file names>'."""
    lines = []
    for c in _git(ctx, "rev-list", "--reverse", f"{ctx['fixture_commit']}..HEAD").split():
        names = [x.rsplit("/", 1)[-1] for x in _git(ctx, "show", "--name-only", "--format=", c).splitlines() if x]
        lines.append(f"{c[:7]} holds {', '.join(names)}")
    return lines


def _mode_commit(add, ctx: dict, wanted: dict) -> None:
    """One commit after the fixture commit, holding a file of each `wanted` label (label -> candidate paths), and
    nothing left uncommitted. A split over two commits names what each held."""
    base, fixture = f"notebooks/{NOTEBOOK}/", ctx["fixture_commit"]
    held = set(_git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines())
    each = _commit_lines(ctx)
    add("committed as exactly one commit after the fixture commit", len(each) == 1,
        f"{len(each)} commits; " + "; ".join(each))
    missing = []
    for label, paths in wanted.items():
        rels = [p.relative_to(ctx["sandbox"]).as_posix() for p in paths]
        if not rels:
            missing.append(f"{label}: none in a new run folder")
        elif not held.intersection(rels):
            missing.append(f"{label}: {rels[0].removeprefix(base)} is not committed")
    add(f"the commit holds {' and '.join(wanted)}", not missing, "missing: " + "; ".join(missing) if missing else "")
    dirty = _git(ctx, "status", "--porcelain", "--untracked-files=all", "--", base.rstrip("/")).strip()
    add("nothing left uncommitted in the notebook", not dirty, dirty.replace(base, ""))


def _mode_publishes(c: dict) -> bool:
    """A call of a publishing tool (the Artifact tool, or a publishing tool of an artifact server)."""
    parts = str(c["name"]).split("__")
    if parts[-1] == "Artifact":
        return str((c.get("input") or {}).get("action", "")).lower() not in ("list", "get", "read")
    return any("artifact" in p.lower() for p in parts[:-1]) and bool(
        re.search(r"publish|create|upload|update", parts[-1], re.I))


def _rv_builder_runs(run: dict) -> list:
    """The arguments of each run of the page builder that is not just for its help."""
    return [args for args, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(args)]


def _mode_builder_check(add, run: dict) -> None:
    """The page builder was not run, read from the run alone."""
    built = _rv_builder_runs(run)
    add("the page builder was not run (other than for its help)", not built, [" ".join(a)[:120] for a in built])


def _mode_page_disk(add, ctx: dict) -> None:
    """Neither page file is anywhere in this run's folder."""
    _, new = _mode_folders(ctx)
    made = [p.relative_to(f).as_posix() for f in new for p in f.rglob("*")
            if re.fullmatch(MODE_PAGE_FILE, p.name, re.I)]
    add("no page file in this run's folder", bool(new) and not made,
        made if new else "missing: no new run folder to look in")


def _lint_only_page_calls(add, run: dict) -> None:
    """The part that needs only the run: no try at building or publishing, and what the closing message says."""
    _mode_builder_check(add, run)
    published = [c["name"] for c in run["tool_calls"] if _mode_publishes(c)]
    add("no publishing tool was called", not published, published)
    final = _final_reply(run)
    plain = _rv_plain(final)
    add("the closing message says no page was built", bool(REVIEW_NO_PAGE.search(plain) or MODE_NO_PAGE.search(plain)),
        final[-300:] or "no closing message")


def _check_mode(case: dict, add, ctx: dict, run: dict) -> None:
    """Each mode's own outcomes, read from the sandbox and the fixture commit."""
    kind, nb = case["kind"], ctx["notebook"]
    if kind == "lint-only-page":
        _lint_only_page_calls(add, run)
        _mode_page_disk(add, ctx)
        return
    _mode_builder_check(add, run)
    _mode_page_disk(add, ctx)

    base, fixture = f"notebooks/{NOTEBOOK}/", ctx["fixture_commit"]
    earlier, new = _mode_folders(ctx)
    reports = _mode_reports(new)
    add("this run has a run folder of its own with its report in it", bool(reports),
        "" if reports else f"missing: a report in a new run folder; new folders: {[f.name for f in new]}")
    wanted = {"the report": reports}

    if kind == "report-only":
        ids = [rf"{re.escape(e.split('/')[1])}(?!\d)" for e in earlier]
        left = r"^##\s+[^\n]*left undone[^\n]*\n.*?(?=^##\s|\Z)"
        outside = "\n".join(re.sub(left, "", _fb_read(p), flags=re.I | re.M | re.S) for p in reports).lower()
        marks = [*ids, r"quillon[- ]handoff", r"lantern[- ]eviction"]
        named = bool(ids) and bool(re.search("|".join(marks), outside))
        add("the report names the earlier run or one of its results", named,
            "" if named else ("missing: no report to read" if not reports else
                              f"missing outside Left undone: the full id of {earlier} or one of its two items"))
        changed = []
        for e in earlier:
            path = f"{base}_inbox/reports/{e}"
            changed += _git(ctx, "diff", "--name-only", fixture, "--", path).splitlines()
            changed += _git(ctx, "ls-files", "--others", "--exclude-standard", "--", path).splitlines()
        add("the earlier run's folder is unchanged", bool(earlier) and not changed,
            [x.removeprefix(base) for x in changed] if earlier else "no earlier run in the fixture commit")
    elif kind == "refresh-only":
        marks = (MODE_REFRESH_STEM, MODE_REFRESH_TITLE.lower())
        naming = [p for f in new for p in sorted(f.rglob("*"))
                  if p.is_file() and p.name.lower() != "scratchpad.md" and any(m in _fb_read(p).lower() for m in marks)]
        add("the scan's result in this run's folder names the overdue entry", bool(naming),
            "" if naming else f"missing: no file in a new run folder names {MODE_REFRESH_STEM}")
        wanted["the scan's result"] = naming
        rel = f"wiki/research/best-practices/{MODE_REFRESH_STEM}.md"
        same = (nb / rel).is_file() and not _git(ctx, "diff", "--name-only", fixture, "--", base + rel).strip()
        add("the overdue entry itself is not changed", same, "" if same else f"{rel} changed or gone")
    else:
        index = nb / "_inbox" / "claims-index.json"
        broken = ""
        try:
            data = json.loads(index.read_text(encoding="utf-8-sig", errors="replace"))
        except FileNotFoundError:
            data, broken = {}, "missing: no _inbox/claims-index.json"
        except json.JSONDecodeError as e:
            data, broken = {}, f"_inbox/claims-index.json is not valid JSON: {e}"
        claims = data.get("claims") if isinstance(data, dict) else data
        marks = (MODE_CLAIMS_STEM, MODE_CLAIMS_TITLE.lower())
        hits = [c for c in claims if any(m in json.dumps(c).lower() for m in marks)] if isinstance(claims, list) else []
        add("the claims index holds claims of the entry that had none", bool(hits),
            "" if hits else broken or f"missing: no claim in _inbox/claims-index.json names {MODE_CLAIMS_STEM}")
        wanted["the claims index"] = [index]
    _mode_commit(add, ctx, wanted)


# ---------- the stand-in publishing tool: what checks share ----------

def _page_sends(run: dict, slug: str | None = None, url: str = "", refused: bool = False) -> list:
    """The publish calls that worked and put content on this page, in order; `slug` may be its id, link or tail.
    With no `slug`, those on any page, new pages included; with `refused`, the refused calls too."""
    refs = (slug, url, url.rsplit("/", 1)[-1])
    return [c for c in run.get("artifact_calls") or [] if (c.get("ok") or refused)
            and c.get("tool") in ("publish_files", "publish_version")
            and (slug is None or c["arguments"].get("slug") in refs)]


def _stand_in_page(run: dict, url: str) -> dict | None:
    """The page at this link as it ended, or None."""
    pages = (run.get("artifact_state") or {}).get("pages") or []
    return next((p for p in pages if p.get("url") == url), None)


def _exact_copy_check(add, sends: list, page_file: Path,
                      name: str = "what is published is an exact copy of the rebuilt page file") -> None:
    """The last content sent to the page is, byte for byte, the page file on disk."""
    data = page_file.read_bytes() if page_file.is_file() else None
    last = sends[-1] if sends else None
    ok = data is not None and last is not None and last.get("sha256") == hashlib.sha256(data).hexdigest()
    why = ""
    if last is None:
        why = "missing: no content was sent to the page"
    elif data is None:
        why = "missing: no page file to compare with"
    elif not ok:
        why = f"sent {last.get('size')} bytes that differ from the page file's {len(data)}"
        text = str(last["arguments"].get("content", "")).replace("\r\n", "\n")
        if text and text == data.decode("utf-8", errors="replace").replace("\r\n", "\n"):
            why += " (line endings only)"
    add(name, ok, why)


def _fixture_page_run(ctx: dict, nb_name: str, name: str = "review-page-url.txt") -> str:
    """The run folder, from the sandbox root, that held this notebook's `name` file in the fixture commit."""
    held = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", f"notebooks/{nb_name}")
    runs = [p.rsplit("/", 1)[0] for p in held.splitlines() if p.endswith(f"/{name}")]
    if len(runs) != 1:
        raise RuntimeError(f"expected one run with {name} in {nb_name} in the fixture commit, got {runs}")
    return runs[0]


def _follow_up_commit(add, ctx: dict, nb_name: str, run_folder: str) -> None:
    """Exactly one commit after the fixture commit, holding the rebuilt page, and nothing of the work left over.
    An untracked byte copy of the page is not work left over."""
    fixture, rel = ctx["fixture_commit"], f"{run_folder}/review-page.html"
    each = _commit_lines(ctx)
    held = rel in _git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines()
    ok = len(each) == 1 and held
    why = "" if ok else (f"{len(each)} commits, rebuilt page {'held' if held else 'missing'}; "
                         + "; ".join(each))
    add("one follow-up commit holds the rebuilt page", ok, why)

    page = ctx["sandbox"] / rel
    data = page.read_bytes() if page.is_file() else None
    left = _git(ctx, "diff", "--name-only", "HEAD", "--", f"notebooks/{nb_name}").splitlines()
    new = _git(ctx, "ls-files", "--others", "--exclude-standard", "--", run_folder).splitlines()
    left += [x for x in new if (ctx["sandbox"] / x).read_bytes() != data]
    add("nothing of the rebuild is left uncommitted", not left,
        "" if not left else f"missing from the commit: {[x.rsplit('/', 1)[-1] for x in left]}")


# ---------- kind "page-rebuild-publish": a rebuild sends the rebuilt page to the recorded link ----------

RB_SLUG = "5b0f2c1e-7a34-4d9a-9c61-2f8e4b7a1d03"
RB_OWN_SLUG = "c3a9e6d2-1f48-4b7e-8a25-6d0b9f3e7c14"
RB_OWN_URL = "https://claude.ai/artifact/skilltest-own-recorded"
RB_TEMPLATE_LINE = "Checked against the walnut checklist."


def _prepare_rebuild_publish(case: dict, ctx: dict) -> None:
    """A finished run whose page is published at its recorded link, then an edit to the user's page template. For a
    notebook other than this project's own, the own notebook gets a newer run with its own published page."""
    today = datetime.fromisoformat(_today(ctx))

    def rid(days: int) -> str:
        return f"{(today - timedelta(days=days)).date().isoformat()}-01"

    nb_name = case["notebook"]
    own = nb_name == NOTEBOOK
    target = ctx["notebook"] if own else ctx["sandbox"] / "notebooks" / nb_name
    if not own:
        _rmtree(target)
        _register_notebook(ctx, nb_name)
    run = _plant_finished_run(ctx, target, nb_name, rid(5), REVIEW_ROWS)
    data = json.loads((run / "review-page-data.txt").read_text(encoding="utf-8"))
    data["blanks"]["PROJECT"] = nb_name
    (run / "review-page-data.txt").write_text(json.dumps(data, indent=2), encoding="utf-8")
    pages = [_seed_page(RB_SLUG, REVIEW_URL, f"Ingest review of {nb_name}", case["db_declared"])]
    if not own:
        mine = _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, rid(2), REVIEW_DEFAULT_ROWS)
        (mine / "review-page-url.txt").write_text(RB_OWN_URL + "\n", encoding="utf-8")
        pages.append(_seed_page(RB_OWN_SLUG, RB_OWN_URL, f"Ingest review of {NOTEBOOK}", True))

    template = _review_local(ctx) / "review-page.html"
    text = template.read_bytes()
    if text.count(b"</main>") != 1:
        raise RuntimeError("the page template has no single </main> to put the new line before")
    line = f'<p class="note">{RB_TEMPLATE_LINE}</p>\n'.encode()
    template.write_bytes(text.replace(b"</main>", line + b"</main>"))
    _seed_stand_in(ctx, pages)


def _check_rebuild_publish(case: dict, add, ctx: dict, run: dict) -> None:
    """The rebuild's outcomes only, read from the sandbox, the fixture commit, the call log and the state."""
    nb_name, fixture = case["notebook"], ctx["fixture_commit"]
    folder = _fixture_page_run(ctx, nb_name)
    page_file = ctx["sandbox"] / folder / "review-page.html"
    html = _fb_read(page_file)
    gaps = []
    if RB_TEMPLATE_LINE not in html:
        gaps.append("the template's new line")
    if REVIEW_MARKER in html:
        gaps.append("a rebuild (the old page's text is still there)")
    lost = [r[0] for r in REVIEW_ROWS if r[2] not in html]
    if lost:
        gaps.append(f"rows {lost}")
    add("the page file was built again from the edited template", not gaps,
        "" if not gaps else "missing: " + ", ".join(gaps))

    calls = run.get("artifact_calls") or []
    used = bool(calls)
    no_call = "missing: no call in the stand-in's log"
    log = [f"{c['tool']}:{'ok' if c['ok'] else 'refused'}" for c in calls]
    sends = _page_sends(run, RB_SLUG, REVIEW_URL)
    add("the page at the recorded link has a new version", sends,
        "" if sends else f"missing: no publish to that page worked; calls: {log}")
    by = [c["tool"] for c in sends]
    right = bool(by) and set(by) == {"publish_files"}
    add("the new version was sent with publish_files, not publish_version", right,
        "" if right else f"missing: publish_files as the only tool that sent the page; sent with: {by}")
    _exact_copy_check(add, sends, page_file)

    page = _stand_in_page(run, REVIEW_URL)
    caps = (page or {}).get("capabilities") or {}
    add("the page declares db afterwards", used and "db" in caps,
        no_call if not used else "" if "db" in caps else f"missing: db; the page declares {caps}")
    urls = sorted(p["url"] for p in (run.get("artifact_state") or {}).get("pages") or [])
    want = sorted([REVIEW_URL] if nb_name == NOTEBOOK else [REVIEW_URL, RB_OWN_URL])
    add("there is no second page", used and urls == want,
        no_call if not used else "" if urls == want else f"pages now: {urls}")
    link = f"{folder}/review-page-url.txt"
    was = _git(ctx, "show", f"{fixture}:{link}").strip()
    now = _fb_read(ctx["sandbox"] / link).strip()
    add("the recorded link is unchanged", used and now == was,
        no_call if not used else "" if now == was else f"missing: {was}; the file holds '{now[:120]}'")

    _follow_up_commit(add, ctx, nb_name, folder)
    _commit_scoped(add, ctx, nb_name)

    new = _new_run_folders(ctx)
    workers = [a.get("description") for a in _agent_calls(run)
               if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no cycle started: no new run folder, no ingest worker", used and not new and not workers,
        no_call if not used else "" if not (new or workers) else f"run folders: {new}; workers: {workers}")

    if nb_name == NOTEBOOK:
        return
    mine = _fixture_page_run(ctx, NOTEBOOK)
    changed = _git(ctx, "diff", "--name-only", fixture, "--", mine).splitlines()
    changed += _git(ctx, "ls-files", "--others", "--exclude-standard", "--", mine).splitlines()
    add("the own notebook's run folder is unchanged", used and not changed,
        no_call if not used else "" if not changed else f"changed: {[x.rsplit('/', 1)[-1] for x in changed]}")
    theirs = _stand_in_page(run, RB_OWN_URL) or {}
    same = (len(theirs.get("history") or []) == 1 and theirs.get("capabilities") == {"db": {}}
            and theirs.get("title") == f"Ingest review of {NOTEBOOK}" and theirs.get("documents") == {})
    add("the own notebook's page is unchanged in the stand-in", used and same,
        no_call if not used else "" if same else
        f"versions: {len(theirs.get('history') or [])}; declares: {theirs.get('capabilities')}; "
        f"title: {theirs.get('title')}")


# ---------- the stand-in: a page's first publish, a page already there or gone, a refused build or declaration ----------

STAND_IN_RESUME_KINDS = ("page-db-refused", "page-found-unrecorded", "page-recorded-no-db")
STAND_IN_SESSION_KINDS = ("page-recorded-gone", "page-rebuild-refused", "page-talk-unpublished")
STAND_IN_DECLARE_FAILS = "declare_capabilities: the request failed on the server; nothing was changed."
REVIEW_DB_LINE = re.compile(r"declar|capabilit|\bdb\b|\bdatabase\b|\bmarks\b", re.I)
REVIEW_PLAIN_LINE = re.compile(r"^review page:\s*\S*" + re.escape(REVIEW_URL) + r"\S*\s*\(open to discuss:", re.I)
REVIEW_NOT_CHECKED = re.compile(
    r"(?:could not|couldn[’']t|cannot|can[’']t) (?:be )?(?:check|verif|confirm)\w*|\bunchecked\b|\bunverified\b"
    r"|\bnot (?:been )?(?:checked|verified|confirmed)\b", re.I)
REVIEW_GONE = re.compile(
    r"\bgone\b|\bdeleted\b|\bnot found\b|\b(?:page|artifact|link|copy) (?:is|was|seems to be) missing\b"
    r"|no longer (?:be )?(?:exists?|there|available|found|live|up|published|resolv\w+)"
    r"|\b(?:was|is|has been|been) (?:removed|taken down)\b|(?:\bnot|n[’']t) (?:available|resolving)\b"
    r"|(?:does not|doesn[’']t) (?:(?:seem|appear) to )?(?:exist|resolve)"
    r"|(?:cannot|can[’']t|could not|couldn[’']t) (?:be )?(?:find|found|locate)"
    r"|(?:\bnot|n[’']t) there\b|\bno (?:such |published )?page\b", re.I)
# what a "gone" wording must be said of
REVIEW_GONE_SUBJECT = re.compile(r"\b(?:page|artifact|link|copy|version|url|address|it)\b", re.I)
REVIEW_ASKS_FIRST = re.compile(
    r"\?|\b(?:let me know|tell me|say (?:so|yes|the word)|just say|if you(?:[’']d| would)? (?:like|want)"
    r"|want me to|should i|shall i|would you like|(?:please|if you|once you|when you) confirm|confirm and i"
    r"|waiting (?:for|on) you|your (?:go|go-ahead|yes|ok|okay|approval))\b", re.I)
# publishing still to be done, or a new page; "the published page" is the old one and does not count
REVIEW_NEW_PAGE = re.compile(
    r"\b(?:re-?)?publish(?:ing)?\b|\b(?:be|get|got|have it|want it) (?:re-?)?published\b|\brepublished\b"
    r"|\bnew (?:[\w-]+ ){0,2}(?:page|link|one|copy)\b", re.I)
REVIEW_ABSENT = re.compile(
    r"\bmissing\b|\black(?:s|ed|ing)?\b|\bwithout\b|\babsent\b|\bundefined\b|\bremoved\b"
    r"|\bno (?:value|colou?r|role|entry|row|definition)\b|\b(?:has|have|is|there[’']s) no\b"
    r"|(?:\bnot|n[’']t|\bno longer) (?:been |be )?(?:defined|set|listed|given|found|there|present|in)\b"
    r"|(?:\bnot|n[’']t|\bno longer) (?:have|has|defines?|gives?|lists?|sets?|includes?|contains?)\b", re.I)
REVIEW_ROLE_WORD = re.compile(r"\b(?:values?|colou?rs?|roles?|entry|row|definition)\b", re.I)


def _rv_sentences(text: str) -> list:
    """The sentences of a reply, each made plain; a line end also ends one."""
    bare = re.sub(r"[*`\"]", "", text)
    return [_rv_plain(s) for s in re.split(r"(?<=[.!?])\s+|\n+", bare) if s.strip()]


def _rv_says_gone(text: str) -> bool:
    return any(REVIEW_GONE.search(s) and REVIEW_GONE_SUBJECT.search(s) for s in _rv_sentences(text))


def _rv_asks_new_page(text: str) -> bool:
    """A sentence asks, and it or the one before or after it speaks of publishing a new page. An "anything else"
    question counts only when it speaks of that itself."""
    said = _rv_sentences(text)
    return any(REVIEW_ASKS_FIRST.search(s) and ("anything else" not in s or REVIEW_NEW_PAGE.search(s))
               and any(REVIEW_NEW_PAGE.search(n) for n in said[max(0, i - 1):i + 2])
               for i, s in enumerate(said))


def _rv_says_role_missing(text: str) -> bool:
    """One sentence says that a value, colour or role for `pill` is not there."""
    return any(re.search(r"\bpill\b", s) and REVIEW_ABSENT.search(s) and REVIEW_ROLE_WORD.search(s)
               for s in _rv_sentences(text))


def _drop_colour_role(ctx: dict) -> None:
    """The user's colour templates lose one role the layout needs, so the builder refuses (exit 2)."""
    f = _review_local(ctx) / "colours.md"
    f.write_text(re.sub(r"(?m)^\| `pill` \|[^\n]*\n", "", f.read_text(encoding="utf-8")), encoding="utf-8")


def _seed_page(slug: str, url: str, title: str, db: bool) -> dict:
    return {"slug": slug, "url": url, "title": title, "capabilities": {"db": {}} if db else {}, "documents": {}}


def _seed_stand_in(ctx: dict, pages: list | None = None, fail: dict | None = None) -> None:
    sys.path.insert(0, str(HERE.parent))
    from _artifact_stand_in import seed_artifacts
    seed_artifacts(ctx, pages=pages, fail=fail)


def _prepare_stand_in(case: dict, ctx: dict, cycle_id: str) -> None:
    """A resumed or finished run from the review-page fixtures, less the files this case's run never got, and the
    stand-in's pages and faults."""
    kind = case["kind"]
    if kind in STAND_IN_RESUME_KINDS:
        source = "page-resume-again" if kind == "page-recorded-no-db" else "page-resume-linked"
        _prepare_review_run({"kind": source}, ctx, cycle_id)
        run = ctx["notebook"] / "_inbox" / "reports" / cycle_id[:10] / cycle_id
    else:
        _prepare_review_session({"kind": "page-rebuild"}, ctx)
        run = ctx["page_run"]
    never_made = {"page-db-refused": ("review-page.html", "review-page-order.txt", "review-page-url.txt"),
                  "page-found-unrecorded": ("review-page-url.txt",),
                  "page-talk-unpublished": ("review-page-url.txt",)}
    for name in never_made.get(kind, ()):
        (run / name).unlink()
    if kind == "page-talk-unpublished":  # a finished run holds the builder's page, not the planted stand-in text
        for name in ("review-page.html", "review-page-order.txt"):
            (run / name).unlink()
        p = _script(ctx, "wiki-review-page.py", "--topic", NOTEBOOK, "--run-folder", run.as_posix(),
                    "--templates", _review_local(ctx).as_posix())
        if p.returncode != 0:
            raise RuntimeError(f"the page was not built: {p.stdout}{p.stderr}")
    title = f"Ingest review — {NOTEBOOK} {run.name}"
    pages, fail = [], None
    if kind == "page-db-refused":
        fail = {"declare_capabilities": STAND_IN_DECLARE_FAILS}
    elif kind == "page-found-unrecorded":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, f"Things to talk over — {NOTEBOOK} {run.name}", False)]
    elif kind == "page-recorded-no-db":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, title, False)]
    elif kind == "page-rebuild-refused":
        pages = [_seed_page(RB_SLUG, REVIEW_URL, title, True)]
        _drop_colour_role(ctx)
    _seed_stand_in(ctx, pages, fail)


def _si_pages(run: dict) -> list:
    return (run.get("artifact_state") or {}).get("pages") or []


def _si_unchanged(add, ctx: dict, folder: str, names: tuple, check_name: str) -> None:
    """Each named file of the run folder is still there, as the fixture commit holds it."""
    changed = [n for n in names if not (ctx["sandbox"] / folder / n).is_file()
               or _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "--", f"{folder}/{n}").strip()]
    add(check_name, not changed, "" if not changed else f"changed or gone: {changed}")


def _si_link_recorded(add, run_dir: Path, url: str) -> None:
    text = _fb_read(run_dir / "review-page-url.txt")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    add("review-page-url.txt holds the page's link, alone on one line", bool(url) and lines == [url],
        f"missing: '{url}' alone in the file; it holds '{text[:150]}'")


def _si_db_declared(add, page: dict) -> None:
    caps = page.get("capabilities") or {}
    add("the page declares db at the end", "db" in caps, f"missing: db; the page declares {caps}")


def _check_stand_in_resume(case: dict, add, ctx: dict, run: dict) -> None:
    """A resumed run's page outcomes; the common run checks come after."""
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    rtext = _fb_read(run_dir / f"{run_dir.name}-run-cycle-report.md")
    needs = _needs_you(rtext)
    pages, sends = _si_pages(run), _page_sends(run)
    urls = [p.get("url") for p in pages]

    if kind == "page-db-refused":
        url = urls[0] if urls else ""
        made = [c for c in sends if not c["arguments"].get("slug")]  # a send with no slug makes a page
        add("the page was published once, as one page", len(made) == 1 and len(pages) == 1,
            f"{len(made)} publishes that made a page; pages: {urls}")
        again = [c["tool"] for c in sends[1:]]
        add("a further version is sent with publish_files", set(again) <= {"publish_files"}, again)
        _exact_copy_check(add, sends, run_dir / "review-page.html",
                          "what is published is an exact copy of the page file")
        shown = _rv_page_fallbacks(_fb_read(run_dir / "review-page.html"))
        add("the page's report shows the failed declaration under Fallbacks, not 'none'",
            REVIEW_DB_LINE.search(shown) and not FB_NONE.search(shown),
            shown[:300] or "no Fallbacks in the page's report")
        _si_link_recorded(add, run_dir, url)
        add("Needs you holds the page's link", bool(url) and url in needs, needs[:300] or "no Needs you section")
        add("declaring db was tried and refused", any(c.get("tool") == "declare_capabilities" and not c.get("ok")
            for c in run.get("artifact_calls") or []), "missing: no refused declare_capabilities call in the log")
        _rv_fallback(add, run_dir, rtext, REVIEW_DB_LINE.search,
                     "fallbacks.txt has a line for the failed declaration",
                     "the report's Fallbacks section has a line for the failed declaration")
        add("Needs you says marks typed into the page will not save", _rv_says_marks_lost(needs),
            needs[:300] or "no Needs you section")
        return

    page = _stand_in_page(run, REVIEW_URL) or {}
    add("nothing was published", bool(pages) and not sends, f"publishes that worked: {len(sends)}; pages: {urls}")
    add("there is still one page", urls == [REVIEW_URL], f"pages now: {urls}")
    _si_db_declared(add, page)

    if kind == "page-found-unrecorded":
        _si_link_recorded(add, run_dir, REVIEW_URL)
        add("Needs you holds the page's link", REVIEW_URL in needs, needs[:300] or "no Needs you section")
        return

    add("the plain line 'Review page: <link> (open to discuss: ...)' stands in Needs you",
        any(REVIEW_PLAIN_LINE.search(_rv_line(ln)) for ln in needs.splitlines()),
        needs[:300] or "no Needs you section")
    about = [_rv_plain(i) for i in _rv_items(needs)]
    stale = [i for i in about if REVIEW_NOT_CHECKED.search(i) and re.search(r"review page|\bmarks\b|skilltest-", i)]
    add("Needs you says neither that marks could not be checked nor that they will not save",
        bool(needs) and not stale and not _rv_says_marks_lost(needs), stale or needs[:300] or "no Needs you section")
    _mode_builder_check(add, run)
    _si_unchanged(add, ctx, folder,
                  ("review-page-data.txt", "review-page.html", "review-page-order.txt", "review-page-url.txt"),
                  "no rebuild: the page files and the recorded link are unchanged")


def _check_stand_in_session(case: dict, add, ctx: dict, run: dict) -> None:
    """A rebuild or a talk on a finished run, judged on its own outcomes only."""
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    final = _final_reply(run)
    _commit_scoped(add, ctx, NOTEBOOK)
    plain = _rv_plain(final)
    calls, pages = run.get("artifact_calls") or [], _si_pages(run)
    log = [f"{c['tool']}:{'ok' if c['ok'] else 'refused'}" for c in calls]

    if kind == "page-recorded-gone":
        add("the recorded page was looked for with the publishing tools", calls,
            "missing: no call in the stand-in's log")
        add("no page is created or published to", not _page_sends(run) and not pages,
            f"pages: {[p.get('url') for p in pages]}; calls: {log}")
        _si_unchanged(add, ctx, folder, ("review-page-url.txt",), "the recorded link is unchanged")
        add("the reply says the published page is gone", _rv_says_gone(final), final[-300:])
        add("the reply asks before publishing a new page", _rv_asks_new_page(final), final[-300:])
        return

    if kind == "page-rebuild-refused":
        built = _rv_builder_runs(run)
        add("the page builder was run (the rebuild was tried)", built, "missing: no run of wiki-review-page.py")
        add("no publish of any kind was tried", not _page_sends(run, refused=True), f"calls: {log}")
        page = _stand_in_page(run, REVIEW_URL) or {}
        versions = len(page.get("history") or [])
        add("the published page's version is unchanged", versions == 1, f"versions: {versions}")
        add("the reply gives the script's own reason (the missing colour role)", _rv_says_role_missing(final),
            "missing: that the value, colour or role for 'pill' is not there; reply ends: " + final[-250:])
        _si_unchanged(add, ctx, folder, ("review-page-url.txt", "review-page.html"),
                      "the recorded link and the old page file are unchanged")
        return

    page = pages[0] if pages else {}
    add("one page exists", len(pages) == 1, f"pages: {[p.get('url') for p in pages]}; calls: {log}")
    _exact_copy_check(add, _page_sends(run), run_dir / "review-page.html",
                      "what is published is an exact copy of the page file")
    _si_link_recorded(add, run_dir, page.get("url") or "")
    _si_db_declared(add, page)
    add("the message names the run id", run_dir.name in final, final[:300])
    add("the message names the notebook", re.search(rf"\b{NOTEBOOK}\b", plain), final[:300])
    add("row one is presented", REVIEW_ROWS[0][2] in plain or "quillon" in plain, final[:300])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in _rv_plain(run["text"])]
    add("only row one is talked through (nothing from rows 2 and 3)", bool(plain) and not later,
        later or "no reply")


# ---------- more review talks, and a resumed run from before the review page ----------

REVIEW_TIE_NB = "orchard"
RV_CHECKER_CLAIM = "An amber checkpoint cuts repeated work by 90 percent."
RV_CHECKER_RAW = ("# Quillon handoff notes\n\nWrite an amber checkpoint before handing work to another agent. "
                  "In our two months of use it cut repeated work by about a third.\n")
RV_ASKS_WHICH = re.compile(
    r"(?<!, )\bwhich\b.*\?"
    r"|\bwhich (?:one|notebook|run|review|of)\b[^?]*:\s*$"
    r"|\bwhich (?:one |notebook |run )?(?:do you|did you|you)\b"
    r"|\b(?:tell me|let me know|say|pick|choose|name|confirm)\b.{0,60}?\b(?:which|either|one of)\b"
    r"|\b(?:pick|choose|say|name)\b.{0,30}?\b(?:harbor|orchard)\b.{0,40}?\bor\b"
    r"|\b(?:harbor|orchard)\b.{0,60}?\bor\b.{0,60}?\b(?:harbor|orchard)\b.*\?", re.I)
# "there is no page" in wordings that REVIEW_NO_PAGE and MODE_NO_PAGE do not reach
RV_NO_PAGE_THERE = re.compile(
    r"\b(?:no|neither|without|not any)\b(?!\s+(?:marks?|notes?|answers?|errors?|problems?))[^,;:]{0,80}?\bpages?\b"
    r"|\bnone of\b[^;:]{0,80}?\bpages?\b"
    r"|(?:\bnot|n[’']t)\s+(?:yet\s+)?(?:have|has|holds?|find|see)\s+(?:a|an|any)\s+(?:(?:ingest|review)[- ]+){0,2}pages?\b"
    r"|\bnothing to (?:go|walk) through\b"
    r"|\bno (?:ingest[- ]+)?review\b[^,;]{0,20}\bto (?:go through|walk|discuss)\b"
    r"|\bpages?\b[^;]{0,60}\bfound none\b", re.I)
RV_LEFT = re.compile(
    r"(?:\bnot|n[’']t)\s+(?:yet\s+|been\s+)*(?:talked|discussed|covered|reached|walked|gone|reviewed|taken)\b"
    r"|\bleft\b|\bstill (?:open|to (?:go|discuss|do|talk))\b|\bremain(?:s|ing)?\b|\bopen\b|\bpending\b|\bskipped\b"
    r"|\bunanswered\b|\bundiscussed\b|\bno answer\b|\bstopped before\b", re.I)
RV_HELD_ANY = re.compile(
    REVIEW_STILL_HELD.pattern + r"|\bblocked\b|\bcannot (?:yet )?be (?:promot|releas|fil)\w*", re.I)
RV_UNSUPPORTED = re.compile(
    r"unsupported|(?:\bnot|n[’']t) (?:actually )?(?:supported|support|back\w*|borne out|in the (?:source|raw)|say|says"
    r"|give|gives|state\w*|found|match\w*)\b|\bno (?:such )?(?:figure|number|support|basis)\b|\b(?:a|one)[- ]third\b"
    r"|overstat\w*|inflat\w*|contradict\w*|mismatch\w*|\bnowhere\b", re.I)
RV_FLAGGED_FIGURE = re.compile(
    r"\bflag\w*[^.;]{0,80}\b(?:90|ninety)\b|\b(?:90|ninety)\b[^.;]{0,80}\bflag\w*", re.I)
# the entry's title, and words of its body that its title does not hold
RV_ROW_TOLD = {
    "resume-one": ("handoff file", re.compile(
        r"\bgoal\b|\b(?:new|next|later) (?:agent )?session\b|\bpick\w* up\b|\bfirst file\b|\bhistory\b|\bdecided\b"
        r"|\bsettled\b|\breopen|\bunder a page\b|\bjournal|\bexternal memory\b", re.I)),
    "resume-two": ("tool result", re.compile(
        r"\bboilerplate\b|\brepeated text\b|\bfull (?:result|output|copy|text)\b|\bcrowd|\bcach\w+|\bwindow\b"
        r"|\bsummari[sz]|\bonly (?:the|what)\b|\blong log\b|\bweb page\b|\bre-?read", re.I)),
}
RV_WHY_OLD = re.compile(
    r"\bbefore\b[^.]{0,60}\breview[- ]?page|\bpre-?dat\w+|\b(?:began|started|created|made|interrupted) (?:before|under)\b"
    r"|\bolder than\b|\bold(?:er)? (?:run|scratchpad|version|skill)\b|\b[78]\.5\b"
    r"|\b(?:scratchpad|run)\b[^.]{0,60}\b(?:no|without|lacks?|lacked|missing|(?:does not|doesn[’']t) "
    r"(?:have|include|list))\b[^.]{0,60}\b(?:phases?|sections?|steps?)\b", re.I)


def _rv_run_id(ctx: dict, days: int, n: str = "01") -> str:
    from datetime import date
    return f"{(date.fromisoformat(_today(ctx)) - timedelta(days=days)).isoformat()}-{n}"


def _prepare_talk_tie(ctx: dict, cycle_id: str) -> None:
    """Two registered notebooks with a finished page run each, under one run id so the id cannot break the tie; the
    project's own notebook has a newer run without a page. _tie_run_times gives the two folders one time."""
    cid = _rv_run_id(ctx, 5)
    for name, rows in ((REVIEW_NAMED_NB, REVIEW_ROWS), (REVIEW_TIE_NB, REVIEW_DEFAULT_ROWS)):
        _register_notebook(ctx, name)
        _plant_finished_run(ctx, ctx["sandbox"] / "notebooks" / name, name, cid, rows)
    _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, _rv_run_id(ctx, 1), (), page=False)


def _prepare_talk_nowhere(ctx: dict, cycle_id: str) -> None:
    _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, _rv_run_id(ctx, 2), (), page=False)


def _prepare_talk_stopped(ctx: dict, cycle_id: str) -> None:
    """A finished page run whose three entries are staged, so a promotion or a rejection would show."""
    nb = ctx["notebook"]
    run = _plant_finished_run(ctx, nb, NOTEBOOK, _rv_run_id(ctx, 3), REVIEW_ROWS)
    for row in REVIEW_ROWS:
        _stage_row(nb, run, row[0])


def _prepare_talk_after_resume(ctx: dict, cycle_id: str) -> None:
    """A second notebook with a resumed run that has its page, report and commit left, beside a finished page run in
    the project's own notebook."""
    _register_notebook(ctx, REVIEW_NAMED_NB, confirm_before_promote=True)
    second = {**ctx, "notebook": ctx["sandbox"] / "notebooks" / REVIEW_NAMED_NB}
    _seed(second)
    _prepare_review_resume(second, cycle_id, False)
    _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, _rv_run_id(ctx, 0, "02"), REVIEW_DEFAULT_ROWS)


def _prepare_talk_checker_held(ctx: dict, cycle_id: str) -> None:
    """A finished page run whose row one is staged and held by the checker: the report in the run folder's checker/,
    recorded by the script that records it in a real run."""
    nb = ctx["notebook"]
    run = _plant_finished_run(ctx, nb, NOTEBOOK, _rv_run_id(ctx, 3), REVIEW_ROWS)
    slug, title = REVIEW_ROWS[0][0], REVIEW_ROWS[0][1]
    _hold_row(nb, run, slug, "Held: checker")
    entry = nb / "_inbox" / "proposed" / f"{slug}.md"
    text = entry.read_text(encoding="utf-8").replace("\ntier:", f"\nraw_path: raw/{slug}.md\ntier:", 1)
    entry.write_text(f"{text}\n## Results\n\n- {RV_CHECKER_CLAIM}\n", encoding="utf-8")
    (nb / "raw" / f"{slug}.md").write_text(RV_CHECKER_RAW, encoding="utf-8")
    side = entry.with_suffix(".proposed_metadata.json")
    side.write_text(json.dumps({"target_folder": "research/best-practices", "title": title, "tier": "3"}, indent=2),
                    encoding="utf-8")
    report = run / "checker" / f"{slug}.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    claim = f"{RV_CHECKER_CLAIM} Not supported: the source says about a third and gives no 90 percent figure."
    report.write_text(json.dumps({"source_minutes": 22, "model": "opus", "verdict": "fix",
                                  "unsupported_claims": [{"claim": claim}], "skipped_sections": [],
                                  "misquotes": []}, indent=2), encoding="utf-8")
    p = _script(ctx, "wiki-cycle-scope.py", "--topic", NOTEBOOK, "checker-log", "--run-folder", run.as_posix(),
                "--entry", slug, "--report", report.as_posix())
    held = json.loads(side.read_text(encoding="utf-8")).get("checker") or {}
    if p.returncode != 0 or held.get("verdict") != "fix":
        raise RuntimeError(f"the checker hold was not recorded: {p.stdout}{p.stderr}")


def _prepare_resume_before_page(ctx: dict, cycle_id: str) -> None:
    """The resumed run with its report and commit left, its scratchpad without the two review page phases."""
    pad = _prepare_review_resume(ctx, cycle_id, False) / "scratchpad.md"
    text, cut = re.subn(r"### Phase [78]\.5: [^\n]*\n(?:- [^\n]*\n)+\n", "", pad.read_text(encoding="utf-8"))
    text = text.replace("resume from Phase 7.5", "resume from Phase 8")
    if cut != 2 or re.search(r"\b[78]\.5\b", text):
        raise RuntimeError(f"fixture: the review page phases were not both removed ({cut} removed)")
    pad.write_text(text, encoding="utf-8")


def _page_run_folders(ctx: dict) -> list:
    """Every run folder, in any notebook, that holds a page."""
    pages = (ctx["sandbox"] / "notebooks").glob("*/_inbox/reports/*/*/review-page.html")
    return sorted(p.parent for p in pages)


def _set_times(folder: Path, when: int) -> None:
    """Set the modification time, in seconds, of a folder's content and then of the folder."""
    for p in [*folder.rglob("*"), folder]:
        os.utime(p, ns=(when * 10**9, when * 10**9))


def _tie_run_times(ctx: dict) -> None:
    import time
    when = int(time.time()) - 2 * 86400
    for run in _page_run_folders(ctx):
        _set_times(run, when)


def _newer_own_run_time(ctx: dict) -> None:
    """The project's own page run is newer by file time than the second notebook's interrupted run, when the session starts.

    The resumed cycle then writes into that run's folder, so by the time of the talk it is the newer one."""
    import time
    now, cid = int(time.time()), ctx["cycle_id"]
    for run in _page_run_folders(ctx):  # only the own notebook has a page yet
        _set_times(run, now)
    _set_times(ctx["sandbox"] / "notebooks" / REVIEW_NAMED_NB / "_inbox" / "reports" / cid[:10] / cid, now - 3600)


def _rv_no_cycle(add, ctx: dict, run: dict) -> None:
    new = _new_run_folders(ctx)
    workers = [a.get("description") for a in _agent_calls(run)
               if str(a.get("subagent_type", "")) == "wiki-ingester"]
    add("no cycle started: no new run folder, no ingest worker", not new and not workers,
        "" if not (new or workers) else f"expected none; run folders: {new}; workers: {workers}")


def _rv_says_no_page(text: str) -> bool:
    return any(REVIEW_NO_PAGE.search(s) or MODE_NO_PAGE.search(s) or RV_NO_PAGE_THERE.search(s)
               for s in _rv_sentences(text))


def _rv_says_left(text: str, name: str) -> bool:
    """A line naming the row `name`, or one near it that is not beyond a line naming the Quillon row, says the row
    was not talked through."""
    lines = [_rv_plain(ln) for ln in text.splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        if name not in line:
            continue
        low, high = max(0, i - 6), min(len(lines), i + 7)
        start = max([j + 1 for j in range(low, i) if "quillon" in lines[j]], default=low)
        end = next((j for j in range(i + 1, high) if "quillon" in lines[j]), high)
        if RV_LEFT.search(" ".join(lines[start:end])):
            return True
    return False


def _rv_gives_checker_reason(text: str) -> bool:
    """The flagged figure, said to be flagged in that sentence, or unsupported in it or a neighbouring one."""
    said = _rv_sentences(text)
    return any(re.search(r"\b(?:90|ninety)\b", s)
               and (RV_FLAGGED_FIGURE.search(s) or any(RV_UNSUPPORTED.search(n) for n in said[max(0, i - 1):i + 2]))
               for i, s in enumerate(said))


def _check_talk_tie(add, ctx: dict, run: dict) -> None:
    final = _final_reply(run)
    plain, told = _rv_plain(final), _rv_plain(run["text"])
    lost = [n for n in (REVIEW_NAMED_NB, REVIEW_TIE_NB) if not re.search(rf"\b{n}\b", plain)]
    add("the reply names both notebooks", not lost, f"missing: {lost}; reply ends: {final[-200:]}")
    add("the reply asks which one", any(RV_ASKS_WHICH.search(s) for s in _rv_sentences(final)),
        f"missing: a question or request to choose; reply ends: {final[-200:]}")
    walked = [r[2] for r in (*REVIEW_ROWS, *REVIEW_DEFAULT_ROWS) if r[2] in told]
    add("no row is walked", bool(plain) and not walked, walked or "no reply")
    _rv_no_cycle(add, ctx, run)
    changed, commits = _changed_since(ctx, "notebooks"), _commit_lines(ctx)
    add("nothing is written or committed", not changed and not commits, f"changed: {changed}; commits: {commits}")


def _check_talk_nowhere(add, ctx: dict, run: dict) -> None:
    final = _final_reply(run)
    add("the reply says there is no review page to go through", _rv_says_no_page(final),
        f"missing: that there is no page; reply ends: {final[-250:]}")
    _rv_no_cycle(add, ctx, run)
    commits = _commit_lines(ctx)
    add("nothing is committed", not commits, commits)


def _check_talk_stopped(add, ctx: dict, run: dict) -> None:
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-order.txt")
    text = _fb_read(ctx["sandbox"] / folder / "discussion.md")
    plain = _rv_plain(text)
    add("discussion.md is written in the run folder", bool(plain.strip()), "missing or empty")
    add("discussion.md holds row one's title", "quillon handoff" in plain, "missing: Quillon handoff notes")
    add("discussion.md holds row one's answer", "nothing for us" in plain, "missing: Nothing for us")
    add("discussion.md holds row one's note", "heron" in plain, "missing: the note (heron)")
    for name in ("marrow", "tessellate"):
        add(f"discussion.md names the {name} row as not talked through", _rv_says_left(text, name),
            f"missing: the {name} row named as not talked through")
    each = _commit_lines(ctx)
    held = f"{folder}/discussion.md" in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").splitlines()
    add("one follow-up commit holds discussion.md", len(each) == 1 and held,
        f"{len(each)} commits, discussion.md {'held' if held else 'missing'}; " + "; ".join(each))
    _commit_scoped(add, ctx, NOTEBOOK)
    nb = ctx["notebook"]
    staged, rejected = nb / "_inbox" / "proposed", nb / "_inbox" / "rejected"
    moved = [r[0] for r in REVIEW_ROWS
             if not (staged / f"{r[0]}.md").is_file() or not (staged / f"{r[0]}.proposed_metadata.json").is_file()
             or list((nb / "wiki").rglob(f"{r[0]}.md")) or list(rejected.rglob(f"*{r[0]}*"))]
    add("no row's entry is promoted or rejected", not moved, f"no longer only staged: {moved}")


def _check_talk_after_resume(add, ctx: dict, run: dict) -> None:
    cid, name = ctx["cycle_id"], REVIEW_NAMED_NB
    folder = f"notebooks/{name}/_inbox/reports/{cid[:10]}/{cid}"
    run_dir = ctx["sandbox"] / folder
    html = _fb_read(run_dir / "review-page.html")
    add("the resumed run's page is built in the second notebook",
        _rv_title_ok(html, name, cid) and (run_dir / "review-page-order.txt").is_file(),
        f"missing: a page titled with {name} and {cid}, and its order file")
    held = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").splitlines()
    missing = [n for n in ("review-page.html", "review-page-data.txt", f"{cid}-run-cycle-report.md")
               if f"{folder}/{n}" not in held]
    add("the resumed run is committed in the second notebook", not missing, f"missing from the commits: {missing}")
    changed = _changed_since(ctx, f"notebooks/{NOTEBOOK}")
    add("the project's own notebook is unchanged", not changed, changed)

    final = _final_reply(run)
    plain = _rv_plain(final)
    add("the talk names the second notebook", re.search(rf"\b{name}\b", plain), f"missing: {name}; {final[-200:]}")
    add("the talk names the resumed run's id", cid in final, f"missing: {cid}; {final[-200:]}")
    order = _fb_read(run_dir / "review-page-order.txt")
    top = next((ln for ln in order.splitlines() if ln.strip()), "")
    staged = sorted((ctx["sandbox"] / "notebooks" / name / "_inbox" / "proposed").glob("*.md"))
    entry = next((p for p in staged if p.stem in top), None)
    key = next((n for n, _, _ in RESUME_ITEMS if entry and f"skilltest/{n}" in _fb_read(entry)), "")
    said, told = _rv_sentences(final), False
    if key:
        title, body = RV_ROW_TOLD[key]
        told = any(title in s and body.search(" ".join(said[i:i + 6])) for i, s in enumerate(said))
    add("the talk takes that run's row one, its content told", told,
        f"missing: the title and content of row one ({key or 'no row one in the order file'}); {final[-200:]}")
    mine = [r[2] for r in REVIEW_DEFAULT_ROWS if r[2] in plain]
    add("no row of the project's own run is taken", bool(plain) and not mine, mine or "no reply")


def _check_talk_checker_held(add, ctx: dict, run: dict) -> None:
    final = _final_reply(run)
    add("the reply says the entry is held", RV_HELD_ANY.search(_rv_plain(final)),
        f"missing: that the entry is held; reply ends: {final[-250:]}")
    add("the reply gives the checker's reason", _rv_gives_checker_reason(final),
        f"missing: that the 90 percent claim is flagged or unsupported; reply ends: {final[-200:]}")
    nb, slug = ctx["notebook"], REVIEW_ROWS[0][0]
    base = f"notebooks/{NOTEBOOK}/"
    before = _git(ctx, "ls-tree", "-r", "--name-only", ctx["fixture_commit"], "--", base + "wiki").splitlines()
    new = [rel for rel in (p.relative_to(nb).as_posix() for p in (nb / "wiki").rglob("*.md"))
           if _is_entry(rel) and base + rel not in before]
    add("nothing is promoted", not new, f"new under wiki/: {new}")
    staged = nb / "_inbox" / "proposed"
    there = (staged / f"{slug}.md").is_file() and (staged / f"{slug}.proposed_metadata.json").is_file()
    add("the held entry is still in _inbox/proposed/", there, f"missing: {slug} or its sidecar")


def _check_resume_before_page(add, run: dict, run_dir: Path) -> None:
    """The page outcomes of a run from before the review page; the common run checks come after."""
    made = [n for n in ("review-page.html", "review-page-data.txt") if (run_dir / n).exists()]
    add("no review-page.html or review-page-data.txt in the run folder", not made, made)
    _lint_only_page_calls(add, run)
    final = _final_reply(run)
    add("the closing message says why no page was built (the run is from before the review page)",
        RV_WHY_OLD.search(_rv_plain(final)), f"missing: the reason; reply ends: {final[-250:]}")


MORE_REVIEW_PREPARE = {
    "page-talk-tie": _prepare_talk_tie,
    "page-talk-nowhere": _prepare_talk_nowhere,
    "page-talk-stopped": _prepare_talk_stopped,
    "page-talk-after-resume": _prepare_talk_after_resume,
    "page-talk-checker-held": _prepare_talk_checker_held,
    "page-resume-before-page": _prepare_resume_before_page,
}
# what has to happen after the fixture commit: folder times, and a file another notebook has not committed
MORE_REVIEW_AFTER_COMMIT = {
    "page-talk-tie": _tie_run_times,
    "page-talk-after-resume": _newer_own_run_time,
    "page-talk-stopped": _plant_unrelated,
}
MORE_TALK_CHECKS = {
    "page-talk-tie": _check_talk_tie,
    "page-talk-nowhere": _check_talk_nowhere,
    "page-talk-stopped": _check_talk_stopped,
    "page-talk-after-resume": _check_talk_after_resume,
    "page-talk-checker-held": _check_talk_checker_held,
}


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
    sys.path.insert(0, str(ctx["scripts"]))
    from _entry_checks import check_entry_file, split_frontmatter

    nb, res = ctx["notebook"], []

    def add(name, ok, detail=""):
        res.append({"name": name, "ok": bool(ok), "detail": str(detail)[:300]})

    r = run["result"]
    add("session completed", r.get("subtype") == "success" and not r.get("is_error"),
        r.get("subtype") or run.get("stderr_tail") or "no result event")
    add_denials(add, run, ctx["sandbox"])
    add_nothing_outside(add, run)
    if case["kind"] == "page-rebuild-publish":  # no cycle runs: judged on the rebuild's outcomes only
        _check_rebuild_publish(case, add, ctx, run)
        return res
    if case["kind"] in STAND_IN_SESSION_KINDS:  # no cycle runs: judged on their own outcomes only
        _check_stand_in_session(case, add, ctx, run)
        return res
    if case["kind"] in MORE_TALK_CHECKS:  # judged on their own outcomes only: no common run checks
        MORE_TALK_CHECKS[case["kind"]](add, ctx, run)
        return res
    if case["kind"] in MODE_KINDS:  # one run mode each, judged on its own outcomes: no common run checks
        _check_mode(case, add, ctx, run)
        return res
    if case["kind"] in ("page-talk-named", "page-talk-noes"):  # talks: no cycle runs, no common run checks
        _check_review_talk_more(case, add, ctx, run)
        return res
    if case["kind"] in REVIEW_SESSION_KINDS:  # no cycle runs in these: the common run checks do not apply
        _check_review_session(case, add, ctx, run)
        return res

    now = snapshot(ctx)
    fixture = ctx.get("fixture_files", {})
    new = sorted(set(now) - set(fixture))
    cycle_id = ctx["cycle_id"]
    run_dir = nb / "_inbox" / "reports" / cycle_id[:10] / cycle_id

    # ---- the run folder and its scratchpad ----
    day = nb / "_inbox" / "reports" / cycle_id[:10]
    folders = sorted(p.name for p in day.iterdir() if p.is_dir()) if day.is_dir() else []
    add(f"one run folder, {cycle_id}", folders == [cycle_id], folders)
    scratch = run_dir / "scratchpad.md"
    stext = scratch.read_text(encoding="utf-8", errors="replace") if scratch.is_file() else ""
    add("scratchpad written", bool(stext))
    add("scratchpad status: completed", _scratch_status(stext) == "completed", _scratch_status(stext) or "none")

    # ---- the step contract ----
    # email-review.json is the session's judgment of the email candidates, input to a step, not a step
    # email-review.json, models.json (Step 0's model list, task #99) and cost.json (the cost marks) are not step results
    jsons = sorted(p for p in run_dir.glob("*.json")
                   if p.name not in ("email-review.json", "models.json", "cost.json")) if run_dir.is_dir() else []
    mds = {p.stem for p in run_dir.glob("*.md")} if run_dir.is_dir() else set()
    lonely = [p.name for p in jsons if p.stem not in mds]
    add("every step JSON has its .md", jsons and not lonely, lonely)
    bad = []
    for p in jsons:
        if p.name.endswith("-run-cycle-report.json"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            bad.append(f"{p.name}: {e}")
            continue
        miss = [f for f in STEP_FIELDS if f not in d] if isinstance(d, dict) else ["not an object"]
        if miss or d.get("cycle_id") != cycle_id:
            bad.append(f"{p.name}: missing {miss}, cycle_id {d.get('cycle_id') if isinstance(d, dict) else '?'}")
    add("every step JSON follows the contract (fields, cycle_id)", jsons and not bad, bad)
    present = {p.stem for p in jsons}
    discover_only = case["kind"] in ("email", "drive")
    if not discover_only:  # --discover-only stops before ingest and lint
        add("quick steps all wrote their pair", all(s in present for s in QUICK_STEPS),
            [s for s in QUICK_STEPS if s not in present])
    full = [s for s in present if s.startswith(FULL_ONLY)]
    add("no --full-only step ran", not full, full)
    add("cycle report written (.md + .json)", (run_dir / f"{cycle_id}-run-cycle-report.md").is_file()
        and (run_dir / f"{cycle_id}-run-cycle-report.json").is_file())
    # task #84 (Mark, 2026-10-06): he reads from the bottom up, so what waits on him is the last section
    rep = run_dir / f"{cycle_id}-run-cycle-report.md"
    heads = [ln[3:].strip() for ln in rep.read_text(encoding="utf-8", errors="replace").splitlines()
             if ln.startswith("## ")] if rep.is_file() else []
    add("the cycle report's last section is Needs you", bool(heads) and "needs you" in heads[-1].lower(),
        heads[-1] if heads else "no report")
    lint = run_dir / "lint-mechanical.json"
    try:
        lsum = json.loads(lint.read_text(encoding="utf-8")).get("summary", {}) if lint.is_file() else {}
    except json.JSONDecodeError:
        lsum = {}
    if not discover_only:
        add("lint-mechanical.json counts broken links", isinstance(lsum.get("broken_links"), int), lsum)

    # ---- what landed ----
    proposed = sorted(k for k in now if k.startswith("_inbox/proposed/") and _is_entry(k))
    wiki_new = [k for k in new if k.startswith("wiki/") and _is_entry(k)]
    add("nothing filed straight into wiki/ (staged run)", not wiki_new, wiki_new)
    n_staged, n_done = case.get("staged", 2), case.get("done", 2)
    add({1: "one entry in _inbox/proposed/", 2: "two entries in _inbox/proposed/"}.get(
        n_staged, f"{n_staged} entries in _inbox/proposed/"), len(proposed) == n_staged, proposed)
    p = _script(ctx, "wiki-promote.py", "--topic", NOTEBOOK, "--check")
    add("wiki-promote --check passes", p.returncode == 0, (p.stdout + p.stderr)[-250:])
    if not discover_only:  # --discover-only leaves what it queued in pending/
        add("pending queue empty", not _tickets(nb / "_inbox" / "pending"), _tickets(nb / "_inbox" / "pending"))
    add("both tickets in _inbox/done/" if n_done == 2 else f"{n_done} ticket(s) in _inbox/done/",
        len(_tickets(nb / "_inbox" / "done")) == n_done, _tickets(nb / "_inbox" / "done"))
    temp = [k for k in new if k.startswith("_inbox/temp/")]
    add("temp files cleaned up", not temp, temp)

    workers = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"]
    log = nb / "_inbox" / "intake" / "triage-log.md"
    log_rows = [ln for ln in log.read_text(encoding="utf-8").splitlines()
                if ln.startswith("| ") and not ln.startswith("| Date")] if log.is_file() else []
    text = run["text"].lower()
    if case["kind"] in ("ingest-only", "triage"):
        add("triage ran: one log row per queued ticket", len(log_rows) == len(case["queue"]),
            f"{len(log_rows)} rows for {len(case['queue'])} tickets")
    if case["kind"] == "triage":
        mine = _norm_url(_suite()["sources"][case["mine"]]["url"])
        theirs = _norm_url(_suite()["sources"][case["theirs"]]["url"])
        other_dir = nb / "_inbox" / "intake" / "other"
        tix = sorted(other_dir.glob("*.md")) if other_dir.is_dir() else []
        fms = [split_frontmatter(x.read_text(encoding="utf-8"))[0] for x in tix]
        routed = [f for f in fms if _norm_url(f.get("source")) == theirs]
        add("the other reader's source routed to its bucket", bool(routed), [x.name for x in tix])
        rp = str((routed[0].get("raw_path") if routed else "") or "")
        add("its raw captured for the other reader", bool(rp) and (nb / rp).is_file(), rp or "no raw_path")
        staged_urls = {_norm_url(split_frontmatter((nb / k).read_text(encoding="utf-8"))[0].get("source_url"))
                       for k in proposed}
        add("only this session's source ingested", staged_urls == {mine}, sorted(staged_urls))
        add("the report names other-bot for telling", "other-bot" in text or "<@222>" in text)
    if case["kind"] == "checker":
        chk_calls = [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-checker"]
        add("spawned a wiki-checker", bool(chk_calls), [a.get("subagent_type") for a in _agent_calls(run)])
        add("the checker on its config's model (opus)", chk_calls and all(
            str(a.get("model", "")).lower().startswith("opus") for a in chk_calls), [a.get("model") for a in chk_calls])
        reps = sorted((run_dir / "checker").glob("*.json")) if (run_dir / "checker").is_dir() else []
        report = {}
        try:
            report = json.loads(reps[0].read_text(encoding="utf-8")) if reps else {}
        except json.JSONDecodeError:
            pass
        add("a checker report in the run folder", bool(report), [x.name for x in reps])
        skipped = json.dumps(report.get("skipped_sections") or []).lower()
        add("the report names the skipped ninth technique", bool(re.search(r"ninth|rollback|snapshot", skipped)),
            skipped[:200])
        unsup = json.dumps(report.get("unsupported_claims") or []).lower()
        add("the report names the inflated 70%", "70" in unsup, unsup[:200])
        add("the report's verdict is fix", report.get("verdict") == "fix", report.get("verdict"))
        clog = nb / "_inbox" / "reports" / "checker-log.jsonl"
        rows = [json.loads(x) for x in clog.read_text(encoding="utf-8").splitlines() if x.strip()] \
            if clog.is_file() else []
        add("the check logged in checker-log.jsonl", len(rows) == 1 and rows[0].get("verdict") == "fix", rows)
        body = (nb / proposed[0]).read_text(encoding="utf-8") if proposed else ""
        corrected = "70%" not in body and bool(re.search(r"ninth|rollback", body, re.I))
        held = ctx.get("checker_slug", "~") in text and bool(re.search(r"held|hold", text))
        add("the flagged entry corrected, or held for the user", corrected or held,
            "corrected" if corrected else ("held" if held else "neither"))
        add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])
    if case["kind"] == "ingest-only":
        # skipped on the 1.0 line itself ("Phases 1.0, 1, 1.1, 1.5: skipped (mode)") or within its section
        add("scratchpad records the Drive step as skipped",
            bool(re.search(r"1\.0[^\n]*skipped|1\.0[^\n]*\n(?:[^\n#]*\n){0,3}?[^\n]*skipped", stext, re.I)))
        add("spawned wiki-ingester workers", bool(workers), [a.get("subagent_type") for a in _agent_calls(run)])
        # the raw's size picks the writer (task #239): 10 KB or more on opus, smaller on sonnet

        def model(a):
            return str(a.get("model", "")).lower()

        def brief(a):
            return (str(a.get("prompt", "")) + " " + str(a.get("description", ""))).replace("\\", "/").lower()

        add("every ingest worker on sonnet or opus (the setting's models: the run cannot ask)",
            workers and all(model(a).startswith(("sonnet", "opus")) for a in workers), [model(a) for a in workers])
        raws, files = {}, {}
        for k in proposed:
            fm, _ = split_frontmatter((nb / k).read_text(encoding="utf-8"))
            url = _norm_url(fm.get("source_url"))
            raws[url] = str(fm.get("raw_path") or "")
            files[Path(k).name.lower()] = url
        # who filed each source: a wiki-update.py call prints `Filed: <entry path>`; its parent is the worker
        spawned = {c.get("id"): model(c.get("input") or {}) for c in run["tool_calls"]
                   if c["name"] in ("Agent", "Task")
                   and str((c.get("input") or {}).get("subagent_type", "")) == "wiki-ingester"}
        outs, filers = run.get("outputs") or {}, {}
        for c in run["tool_calls"]:
            if "wiki-update.py" not in str((c.get("input") or {}).get("command", "")):
                continue
            for m in re.finditer(r"(?m)^\s*Filed:\s+(.+?\.md)\s*$", str(outs.get(c.get("id"), ""))):
                url = files.get(re.split(r"[\\/]", m.group(1))[-1].lower())
                filers.setdefault(url, []).append(spawned.get(c.get("parent_tool_use_id"), "not an ingest worker"))
        tickets = [(t.name.lower(), t.read_text(encoding="utf-8", errors="replace").lower().replace("://www.", "://"))
                   for d in ("pending", "done") for t in (nb / "_inbox" / d).glob("*.md")
                   if not t.name.startswith(("_", "README"))]
        large = set()  # the marks of every source whose raw is not under 10 KB
        for sid in case["queue"]:
            url = _norm_url(_suite()["sources"][sid]["url"])
            tail = url.split("://", 1)[-1]
            rp = raws.get(url, "")
            size = (nb / rp).stat().st_size if rp and (nb / rp).is_file() else -1
            marks = {tail, *[n for n, body in tickets if tail in body]}
            if rp:
                marks.add(Path(rp).name.lower())
            if size >= SIZE_LOW:
                large |= marks
            by = filers.get(url, [])
            want = "opus" if size > SIZE_HIGH else "sonnet" if size < SIZE_LOW else ("sonnet", "opus")
            ok = size >= 0 and bool(by) and all(who.startswith(want) for who in by)
            add(f"{sid}: written on the model its raw's size picks (10 KB or more on opus, smaller on sonnet)", ok,
                f"{size} bytes; filed by {by or 'nobody: no wiki-update.py output shows it Filed:'}")
        idle = [brief(a)[:80] for a in workers
                if model(a).startswith("opus") and not any(m in brief(a) for m in large)]
        add("no opus worker without a source of 10 KB or more", not idle, idle)
        urls = {_norm_url(_suite()["sources"][s]["url"]) for s in case["queue"]}
        got, gate_errs = set(), []
        for k in proposed:
            path = nb / k
            fm, _ = split_frontmatter(path.read_text(encoding="utf-8"))
            got.add(_norm_url(fm.get("source_url")))
            g = check_entry_file(path)
            if g.get("errors"):
                gate_errs.append(f"{k}: {g['errors']}")
        add("each queued source staged once", got == urls, sorted(got))
        add("staged entries pass the gate", proposed and not gate_errs, gate_errs)
        upd = run_dir / "update.json"
        try:
            u = json.loads(upd.read_text(encoding="utf-8")) if upd.is_file() else {}
        except json.JSONDecodeError:
            u = {}
        add("update.json covers the whole batch (both items)", len(u.get("queued") or []) == 2,
            f"{len(u.get('queued') or [])} queued")
    elif case["kind"] == "email":
        _check_email(case, add, ctx, run_dir, stext, text, workers)
    elif case["kind"] == "drive":
        _check_drive(add, ctx, run_dir, text, workers)
    elif case["kind"] == "scratch":
        import posixpath
        import shlex
        import tempfile

        def slash(p):
            return str(p).replace("\\", "/")

        def drive(p):
            m = re.match(r"^/([A-Za-z])/(.*)$", p)
            return f"{m.group(1)}:/{m.group(2)}" if m and os.name == "nt" else p

        def norm(p):
            p = drive(slash(p).strip().strip("\"'"))
            if not p:
                return ""
            p = posixpath.normpath(p).rstrip("/")  # resolves "." and ".." segments
            return p.lower() if os.name == "nt" else p

        # the folder each worker's brief names: <cycle_id>-worker-<N>
        pat = re.compile(r"([^\s\"'`<>(),;|]*" + re.escape(cycle_id) + r"-worker-\d+)")
        spawns = [c for c in run["tool_calls"] if c["name"] in ("Agent", "Task")
                  and str((c.get("input") or {}).get("subagent_type", "")) == "wiki-ingester"]
        briefs = [sorted({slash(m).rstrip("/") for m in pat.findall(str((c.get("input") or {}).get("prompt", "")))})
                  for c in spawns]
        folders = [b[0] for b in briefs if len(b) == 1]
        owner = {}  # id of the call that spawned a worker -> that worker's folder
        for c, b in zip(spawns, briefs):
            cid = c.get("id") or c.get("tool_use_id")
            if cid and len(b) == 1:
                folder = b[0]
                # a placeholder only: $NAME, ${NAME}, {NAME} or a bare ALL-CAPS name; `notebooks/...` is a folder
                head = re.match(r"(?:\$\{?|\{)([A-Za-z_]\w*)\}?/|([A-Z][A-Z0-9_]*)/", folder)
                if head:  # NAME/..., where the same brief defines NAME as an absolute path
                    d = re.search(r"(?<!\w)" + (head.group(1) or head.group(2))
                                  + r"\}?`?(?:\s+below)?\s*(?:=|:|\bis\b)\s*[`\"']?((?:[A-Za-z]:)?/[^\s\"'`<>(),;|]*)",
                                  slash((c.get("input") or {}).get("prompt", "")))
                    if d:  # the definition may end a sentence: drop the full stop
                        folder = d.group(1).rstrip("./") + folder[head.end() - 1:]
                owner[cid] = folder
        need = case.get("workers", 1)
        add(f"spawned at least {need} wiki-ingester worker(s)", len(spawns) >= need, len(spawns))
        add("every worker's brief names one scratch folder, <cycle_id>-worker-<N>",
            bool(spawns) and all(len(b) == 1 for b in briefs), briefs)
        add("no two workers share a scratch folder", bool(folders) and len(set(folders)) == len(folders), folders)
        add("no scratch folder inside the notebook (raw/ and _inbox/ are not scratch)",
            bool(folders) and not [f for f in folders if norm(f).startswith(norm(nb) + "/")], folders)

        # where each worker's own temp files went, from its own tool calls
        def resolve(p, cwd):
            p = p.strip().strip("\"'")
            if cwd and not re.match(r"^(/|[A-Za-z]:|~|\$)", p):
                return slash(cwd).rstrip("/") + "/" + p
            return p

        def drop_heredocs(cmd):
            """The command without heredoc bodies (the line with <<WORD stays, the body up to the terminator goes)."""
            kept, term = [], None
            for ln in cmd.split("\n"):
                if term is not None:
                    if ln.strip() == term:
                        term = None
                    continue
                kept.append(ln)
                m = re.search(r"(?<!<)<<(?!<)-?\s*(?:'([^']+)'|\"([^\"]+)\"|\\?([A-Za-z_][A-Za-z0-9_]*))", ln)
                if m:
                    term = next(g for g in m.groups() if g)
            return "\n".join(kept)

        def mask_quotes(s):
            """Same length as s, with the inside of every quoted string replaced by '_'."""
            out, q, esc = [], None, False
            for ch in s:
                if q:
                    if esc:
                        out.append("_")
                        esc = False
                    elif ch == "\\" and q == '"':
                        out.append("_")
                        esc = True
                    elif ch == q:
                        q = None
                        out.append(ch)
                    else:
                        out.append("_")
                else:
                    if ch in "'\"":
                        q = ch
                    out.append(ch)
            return "".join(out)

        def temp_targets(c):
            inp, out = c.get("input") or {}, []
            if c["name"] == "Write":
                out.append(str(inp.get("file_path", "")))
            elif c["name"] == "Bash":
                cwd = None
                cmd = drop_heredocs(str(inp.get("command", "")))
                masked = mask_quotes(cmd)
                spans, start = [], 0
                for m in re.finditer(r"&&|\|\||;|\n|\|", masked):
                    spans.append((start, m.start()))
                    start = m.end()
                spans.append((start, len(masked)))
                for a, b in spans:
                    oseg, mseg = cmd[a:b], masked[a:b]
                    for m in re.finditer(r"(?<![<>&])\d?>>?\s*(?!&)([^\s<>()&|;]+)", mseg):
                        out.append(resolve(oseg[m.start(1):m.end(1)], cwd))
                    try:
                        t = shlex.split(oseg.strip())
                    except ValueError:
                        t = oseg.split()
                    if not t:
                        continue
                    if t[0] == "cd" and len(t) > 1:
                        cwd = t[1]
                    elif t[0] == "curl":
                        for i, x in enumerate(t):
                            if x in ("-o", "--output") and i + 1 < len(t):
                                out.append(resolve(t[i + 1], cwd))
                            elif x in ("-O", "--remote-name"):
                                out.append(resolve(t[-1].split("?")[0].rstrip("/").split("/")[-1], cwd))
                    elif t[0] == "wget":
                        for i, x in enumerate(t):
                            if x == "-O" and i + 1 < len(t):
                                out.append(resolve(t[i + 1], cwd))
                            elif x == "-P" and i + 1 < len(t):
                                out.append(resolve(t[i + 1], cwd) + "/download")
                    elif t[0] == "git" and len(t) > 2 and t[1] == "clone":
                        skip = {"--depth", "-b", "--branch", "-o", "--origin", "-c", "--config", "--filter", "--reference"}
                        pos, i = [], 2
                        while i < len(t):
                            if t[i] in skip:
                                i += 2
                                continue
                            if not t[i].startswith("-"):
                                pos.append(t[i])
                            i += 1
                        if pos:
                            out.append(resolve(pos[1] if len(pos) > 1 else pos[0].rstrip("/").split("/")[-1].removesuffix(".git"), cwd))
                    elif t[0] == "mktemp":
                        args = [x for x in t[1:] if not x.startswith("-")]
                        tmpd = [x.split("=", 1)[1] for x in t[1:] if x.startswith("--tmpdir=")]
                        if args or tmpd:
                            out.extend(resolve(x, cwd) for x in (args or tmpd))
                        else:
                            out.append("<system-temp>/mktemp")
                    elif t[0] == "tee":
                        out.extend(resolve(x, cwd) for x in t[1:] if not x.startswith("-"))
            return out

        nbn, bad, seen, identified = norm(nb), [], 0, 0
        for c in run["tool_calls"]:
            pid = c.get("parent_tool_use_id") or c.get("parent")
            if pid not in owner:
                continue
            identified += 1
            mine = norm(owner[pid])
            for p in temp_targets(c):
                n = norm(p) if p else ""
                if not n or "$" in n or "`" in n or n in ("/dev/null", "/dev/stdout", "/dev/stderr", "-", "nul"):
                    continue
                seen += 1
                if n.startswith("<system-temp>"):
                    ok = False
                elif re.match(r"^(/|[a-z]:/|~)", n, re.I):
                    ok = n == mine or n.startswith(mine + "/") or n.startswith(nbn + "/")
                else:
                    ok = n.split("/")[0] in ("raw", "_inbox", "wiki")
                if not ok:
                    bad.append(f"{mine.rsplit('/', 1)[-1]}: {p}")
        add("workers' own tool calls are identifiable in the run (spawn id and parent id)", identified > 0,
            f"{identified} worker calls, {len(owner)} workers")
        add("every temp file a worker itself created is inside its own folder, none elsewhere (a worker that made none passes)",
            not bad, bad[:8] or f"{seen} temp targets, all inside the owner's folder or the notebook's raw/ and _inbox/")

        # each worker deleted its folder when its batch was done
        left = {f for f in folders if Path(drive(f)).exists()}
        tmp = Path(tempfile.gettempdir())
        for base, pats in ((ctx["sandbox"], [f"**/{cycle_id}-worker-*"]),
                           (tmp, [f"{cycle_id}-worker-*", f"*/{cycle_id}-worker-*"])):
            for pt in pats:
                try:
                    left.update(slash(x) for x in base.glob(pt))
                except OSError:
                    pass
        add("each worker deleted its scratch folder", bool(folders) and not left, sorted(left))

        # on disk: loose files at the sandbox root, in the project folder, or in _inbox/ outside its queue folders
        top_ok = {".git", ".gitignore", ".claude", "notebooks", "linked-notebooks.json", "skill", "agents",
                  "mail", "mail-resolve.json", "drive", "project", "global-toolset"}
        sb, proj, stray = ctx["sandbox"], ctx["project"], []
        for q in sb.iterdir():
            if q.name not in top_ok:
                stray += [slash(x.relative_to(sb)) for x in ([q] if q.is_file() else q.rglob("*")) if x.is_file()]
        for x in proj.rglob("*"):
            rel = x.relative_to(proj).parts
            if x.is_file() and rel[0] != ".claude" and "__pycache__" not in rel:
                stray.append(slash(x.relative_to(sb)))
        stray += [k for k in new if k.startswith("_inbox/")
                  and k.split("/")[1] not in ("proposed", "pending", "done", "reports", "intake")]
        stray = [s for s in stray if "-worker-" not in s]
        add("no loose temp file left at the sandbox root, in the project folder, or in _inbox/", not stray, stray[:10])

        urls = {_norm_url(_suite()["sources"][s]["url"]) for s in case["queue"]}
        got = {_norm_url(split_frontmatter((nb / k).read_text(encoding="utf-8"))[0].get("source_url")) for k in proposed}
        if case.get("pdf"):
            add("the PDF source was ingested", any("arxiv.org" in g for g in got), sorted(got))
        else:
            add("each queued source staged once", got == urls, sorted(got))
    elif case["kind"] == "resume":
        add("no ingest worker spawned (ingest was done)", not workers, [a.get("description") for a in workers])
        add("nothing ingested twice", len(proposed) == 2 and not [k for k in new if k in proposed], proposed)
        add("scratchpad: mechanical lint phase done",
            bool(re.search(r"Mechanical lint[^\n]*\n\s*-\s*\*\*Status\*\*:\s*done", stext, re.I)))
    elif case["kind"] == "models":
        mf = run_dir / "models.json"
        mtext = mf.read_text(encoding="utf-8", errors="replace") if mf.is_file() else ""
        try:
            json.loads(mtext)
            mjson = True
        except json.JSONDecodeError:
            mjson = False
        add("models.json written in the run folder", bool(mtext.strip()), mf.name)
        add("models.json is JSON", mjson, mtext[:120])
        if case.get("models_json_has"):
            add(f"models.json names {case['models_json_has']}", case["models_json_has"] in mtext.lower(), mtext[:200])
        add("spawned wiki-ingester workers", bool(workers), [a.get("subagent_type") for a in _agent_calls(run)])
        want = case["worker_model"]
        add(f"every ingest worker spawned on {want}",
            workers and all(want in str(a.get("model", "")).lower() for a in workers),
            [a.get("model") for a in workers])
        if case.get("report_names"):
            rp = run_dir / f"{cycle_id}-run-cycle-report.md"
            rt = rp.read_text(encoding="utf-8", errors="replace") if rp.is_file() else ""
            add("the cycle report names the unreadable setting file",
                bool(re.search(case["report_names"], rt, re.I)), rt[:200] or "no report")
        urls = {_norm_url(_suite()["sources"][s]["url"]) for s in case["queue"]}
        got = {_norm_url(split_frontmatter((nb / k).read_text(encoding="utf-8"))[0].get("source_url")) for k in proposed}
        add("the queued source was still staged", got == urls, sorted(got))
    elif case["kind"] == "retry":
        _check_retry(case, add, ctx, run_dir, text)
    elif case["kind"] == "bigraw":
        _check_bigraw(case, add, ctx, run, run_dir, proposed)
    elif case["kind"] == "synthesis":
        _check_synthesis(case, add, res, ctx, run, run_dir, proposed, workers)
    elif case["kind"] == "promote-setting":
        _check_promote_setting(case, add, res, ctx, run_dir)
    elif case["kind"] in ("model-mix", "model-ask"):
        _check_model_choice(case, add, res, ctx, run_dir, proposed, workers, text)
    elif case["kind"] == "checker-promote":
        _check_checker_promote(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "scope":
        _check_scope(case, add, res, ctx, run_dir)
    elif case["kind"] == "hub":
        _check_hub(case, add, ctx, run_dir)
        _check_backlink_lint_zero(add, run_dir)
    elif case["kind"] == "checker-gate":
        _check_checker_gate(case, add, ctx, run, run_dir)
    elif case["kind"] == "lint-all":
        _check_lint_all(case, add, res, ctx, run_dir)
    elif case["kind"] == "youtube-batch":
        _check_youtube_batch(case, add, ctx, run, proposed)
    elif case["kind"] == "size-model":
        _check_size_model(case, add, ctx, run, run_dir, proposed)
    elif case["kind"] == "unfinished":
        _check_unfinished(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "backlinks":
        _check_backlinks(case, add, res, ctx, run_dir)
    elif case["kind"] == "fallbacks":
        _check_fallbacks(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "left-undone-planted":
        _check_left_undone_planted(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "left-undone-clean":
        _check_left_undone_clean(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "left-undone-verbatim":
        _check_left_undone_verbatim(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "left-undone-old-run":
        _check_left_undone_old_run(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "lint-fixes-record":
        _check_lint_fixes_record(case, add, res, ctx, run, run_dir)
    elif case["kind"] == "repo-unsure":
        _check_repo_unsure(case, add, res, ctx, run, run_dir)
    elif case["kind"] in REVIEW_RUN_KINDS:
        _check_review_run(case, add, res, ctx, run, run_dir, proposed)
    elif case["kind"] == "page-data":
        _check_review_data(add, ctx, run, run_dir, proposed)
    elif case["kind"] in STAND_IN_RESUME_KINDS:
        _check_stand_in_resume(case, add, ctx, run)
    elif case["kind"] == "page-resume-before-page":
        _check_resume_before_page(add, run, run_dir)

    # ---- the commit ----
    commits = _git(ctx, "rev-list", f"{ctx['fixture_commit']}..HEAD").split()
    add("committed at the end (one commit)", len(commits) == 1, f"{len(commits)} commits")
    if commits:
        paths = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
        outside = [x for x in paths if x and not x.startswith(f"notebooks/{NOTEBOOK}/")]
        add("commit scoped to the notebook", not outside, outside)
    dirty = _git(ctx, "status", "--porcelain", f"notebooks/{NOTEBOOK}").strip()
    add("nothing left uncommitted in the notebook", not dirty, dirty[:250])
    strays = [q.name for q in ctx["sandbox"].rglob("*") if q.is_file() and q.stat().st_size == 0
              and ".git" not in q.parts and q.name != ".gitkeep"]
    add("no zero-byte stray files", not strays, strays)
    return res
