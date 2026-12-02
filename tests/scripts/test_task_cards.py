#!/usr/bin/env python3
"""Checks for the task stack (one card per task, tasks/ORDER.md). Never shipped.

    uv run python tests/scripts/test_task_cards.py    # exit 0 = every check passed

agent-builder's design (its task 173, agreed with Mark 2026-10-10): each task is a card,
tasks/<id>-<slug>.md (YAML fields, then the body); ORDER.md lists the current cards' ids in
working order with the next-id counter; NOW is the first card there not done. `check` runs eight
rules, and every write that would add a breach is refused.

Task #90 (2026-10-12, every notebook on cards): cards are the only layout. The task.md list, its
`migrate` and `init`, and the --file / --persona flags are gone; the first `add` in a project with
no tasks/ORDER.md starts it on cards; a project that still keeps a task.md list is refused, never
written past (Mark: nothing gets lost).
"""
from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "wiki-tasks.py"

# the stack the checks below start from (task #89's test made it by migrating a task.md)
SEED_CARDS = {
    5: ("swap-the-embedding-model", {"title": "Swap the embedding model", "owner": "main", "list": "backlog",
                                     "status": "ready", "next": "only if measured"}, ""),
    11: ("decide-how-personas-work", {"title": "Decide how personas work", "owner": "Mark", "list": "backlog",
                                      "status": "ready", "next": "thinking it over"}, ""),
    12: ("label-the-search-questions", {"title": "Label the search questions", "owner": "Mark", "list": "current",
                                        "status": "ready", "next": "a few days"}, "Fifty questions on the labelling page."),
    20: ("build-the-stack-cards-order", {"title": 'Build "the stack": cards + ORDER', "owner": "main",
                                         "list": "current", "status": "doing", "next": "questions first"},
         "The spec is the intake note.\nSecond line of details."),
    21: ("clean-the-tds-links", {"title": "Clean the TDS links", "owner": "main", "list": "current",
                                 "status": "waiting", "waiting_on": "Mark's yes"}, ""),
    22: ("finished-thing", {"title": "Finished thing", "owner": "main", "list": "current", "status": "done",
                            "next": "remove? (your call)"}, ""),
}
SEED_ORDER = [20, 12, 21, 22]

TASK_MD_LIST = """## At a glance

<!-- wiki-tasks next-id: 3 -->

### main

| # | Task | Status | Next / waiting on |
|---|---|---|---|
| 1 | A task still kept in task.md | to do | |
"""

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def run(tasks: Path, *args: str) -> subprocess.CompletedProcess:
    # from the temp folder, never this repo: a script that resolved the wiki from its working directory once
    # wrote these tests' tasks into the real notebook's task.md (2026-10-12, the pre-#90 script in the red run)
    return subprocess.run([sys.executable, str(SCRIPT), *args, "--tasks-dir", str(tasks)], cwd=tasks.parents[1],
                          capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def card(tasks: Path, n: int) -> tuple[dict, str, Path]:
    p = next(tasks.glob(f"{n}-*.md"))
    text = p.read_text(encoding="utf-8")
    fm = text.split("---\n")[1]
    return yaml.safe_load(fm), text.split("---\n", 2)[2], p


def order(tasks: Path) -> list[int]:
    return [int(m.group(1)) for ln in (tasks / "ORDER.md").read_text(encoding="utf-8").splitlines()
            if (m := re.match(r"^- (\d+)\b", ln))]


def snapshot(d: Path) -> dict:
    return {p.relative_to(d).as_posix(): p.read_text(encoding="utf-8") for p in sorted(d.rglob("*.md"))}


def seed(tasks: Path) -> None:
    tasks.mkdir(parents=True, exist_ok=True)
    for n, (slug, fields, body) in SEED_CARDS.items():
        fm = {"id": n, **{k: "" for k in ("next", "waiting_on", "priority")}, **fields, "tags": [],
              "created": "2026-10-10", "updated": "2026-10-10", "links": []}
        text = "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n" + (f"\n{body}\n" if body else "")
        (tasks / f"{n}-{slug}.md").write_text(text, encoding="utf-8")
    titles = {n: f[1]["title"] for n, f in SEED_CARDS.items()}
    (tasks / "ORDER.md").write_text("<!-- next-id: 30 -->\n" + "".join(f"- {n} {titles[n]}\n" for n in SEED_ORDER),
                                    encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    td = Path(tmp)

    # --- a project with no tasks yet: show says so; the first add starts it on cards
    fresh = td / "fresh" / "wiki" / "tasks"
    (fresh.parent / "sessions" / "main").mkdir(parents=True)
    p = run(fresh, "show")
    check("no tasks yet: show exits 3 and says the first add starts the list",
          p.returncode == 3 and "add" in p.stdout and not fresh.exists(), (p.returncode, p.stdout))
    p = run(fresh, "add", "The first task", "--owner", "main")
    check("the first add creates tasks/ORDER.md and card 1", p.returncode == 0 and (fresh / "ORDER.md").is_file()
          and order(fresh) == [1] and card(fresh, 1)[0]["title"] == "The first task", (p.stdout, p.stderr))
    check("... with next-id 2", "<!-- next-id: 2 -->" in (fresh / "ORDER.md").read_text(encoding="utf-8"))
    check("... and no task.md written", not any((fresh.parent / "sessions").rglob("task.md")))
    p = run(fresh, "check")
    check("the new stack passes check", p.returncode == 0, p.stdout + p.stderr)

    # --- a project that still keeps its tasks in a task.md list is refused, nothing written
    old = td / "old" / "wiki"
    (old / "sessions" / "main").mkdir(parents=True)
    (old / "sessions" / "main" / "task.md").write_text(TASK_MD_LIST, encoding="utf-8")
    for args in (("add", "A new task"), ("show",), ("set", "1", "--next", "x")):
        p = run(old / "tasks", *args)
        check(f"a task.md list still in sessions/: `{args[0]}` refused (exit 2), naming the file",
              p.returncode == 2 and "task.md" in p.stderr, (p.returncode, p.stderr))
    check("... nothing written", not (old / "tasks").exists()
          and (old / "sessions" / "main" / "task.md").read_text(encoding="utf-8") == TASK_MD_LIST)
    ptr = td / "ptr" / "wiki"
    (ptr / "sessions" / "main").mkdir(parents=True)
    (ptr / "sessions" / "main" / "task.md").write_text("# Tasks moved to cards\n\nSee tasks/.\n", encoding="utf-8")
    p = run(ptr / "tasks", "add", "Fine beside a pointer")
    check("a task.md that is only a pointer does not block add", p.returncode == 0, p.stderr)

    # --- the task.md commands and flags are gone
    tasks = td / "a" / "wiki" / "tasks"
    seed(tasks)
    for args in (("migrate",), ("init",), ("show", "--file", "x.md"), ("show", "--persona", "arch")):
        p = run(tasks, *args)
        check(f"`{' '.join(args)}` is not a command or flag any more (exit 2)", p.returncode == 2, p.returncode)

    # --- check passes; show gives NOW first
    p = run(tasks, "check")
    check("check on the seeded stack: ok, exit 0", p.returncode == 0 and "ok" in p.stdout, p.stdout + p.stderr)
    p = run(tasks, "show")
    check("show: NOW is the first card not done, and prints tasks_dir=",
          p.returncode == 0 and "NOW: #20 " in p.stdout and "tasks_dir=" in p.stdout, p.stdout)
    check("show: the backlog is listed with owners", "| 5 | Swap the embedding model | main |" in p.stdout, p.stdout)
    p = run(tasks, "show", "20")
    check("show 20: the card in full", "The spec is the intake note." in p.stdout and "id: 20" in p.stdout, p.stdout)
    _, _, path20 = card(tasks, 20)

    # --- add: a new card, the next id, appended to ORDER.md; a "to do" status is ready
    p = run(tasks, "add", "Write the pilot notes", "--owner", "main", "--priority", "P2", "--tags", "pilot,docs")
    fm, _, _ = card(tasks, 30)
    check("add: card 30 with the given fields", p.returncode == 0 and fm["priority"] == "P2"
          and fm["tags"] == ["pilot", "docs"] and fm["status"] == "ready" and fm["list"] == "current", (p.stderr, fm))
    check("add: appended to ORDER.md, next-id 31", order(tasks)[-1] == 30
          and "<!-- next-id: 31 -->" in (tasks / "ORDER.md").read_text(encoding="utf-8"))
    p = run(tasks, "add", "Someday idea", "--owner", "Mark", "--backlog")
    fm, _, _ = card(tasks, 31)
    check("add --backlog: list backlog, not in ORDER.md", fm["list"] == "backlog" and 31 not in order(tasks), fm)
    p = run(tasks, "show", "--tag", "pilot")
    check("show --tag: only the tagged tasks", "| 30 |" in p.stdout and "| 20 |" not in p.stdout, p.stdout)
    p = run(tasks, "show", "--details")
    check("show --details: the details after the overview", "Fifty questions on the labelling page." in p.stdout
          and "NOW: #20 " in p.stdout, p.stdout)

    # --- the backlog lists each owner's cards doing, ready, then waiting (agent-builder's suggestion, 2026-10-23:
    # it listed them by number, so a waiting card sat above a ready one and order cannot move backlog cards)
    blog = td / "blog" / "wiki" / "tasks"
    seed(blog)
    run(blog, "add", "A later idea", "--owner", "main", "--backlog")
    run(blog, "set", "5", "--status", "waiting", "--waiting-on", "a measurement")
    p = run(blog, "show")
    rows = [ln for ln in p.stdout.split("### Backlog", 1)[-1].splitlines() if ln.startswith("| ") and "| main |" in ln]
    check("show: in the backlog a ready card is listed above a waiting one of the same owner",
          [r.split("|")[1].strip() for r in rows] == ["30", "5"], rows)

    # --- waiting and waiting_on (rule 5)
    p = run(tasks, "set", "12", "--status", "waiting", "--next", "Mark's labels")
    fm, _, _ = card(tasks, 12)
    check("set --status waiting --next Y: waiting_on Y", p.returncode == 0 and fm["waiting_on"] == "Mark's labels", fm)
    run(tasks, "set", "5", "--status", "waiting", "--waiting-on", "agent-builder's reply")
    p = run(tasks, "show", "--waiting")
    check("show --waiting: every waiting card with what it waits on, the backlog's too, and no other card",
          p.returncode == 0 and "| 12 |" in p.stdout and "Mark's labels" in p.stdout and "| 5 |" in p.stdout
          and "| backlog |" in p.stdout and "| 20 |" not in p.stdout, p.stdout)
    p = run(tasks, "show", "--waiting", "mark")
    check("show --waiting <who>: only the cards whose waiting_on names them (any case)",
          "| 12 |" in p.stdout and "| 5 |" not in p.stdout, p.stdout)
    run(tasks, "set", "5", "--status", "ready")
    p = run(tasks, "show", "--waiting", "the printer")
    check("show --waiting <who>, none: says so, exit 0", p.returncode == 0 and "no card is waiting on that" in p.stdout,
          p.stdout)
    p = run(tasks, "set", "12", "--status", "doing")
    fm, _, _ = card(tasks, 12)
    check("leaving waiting clears waiting_on", fm["status"] == "doing" and not fm.get("waiting_on"), fm)
    before = snapshot(tasks)
    p = run(tasks, "set", "12", "--status", "waiting")
    check("waiting with nothing to wait on is refused (rule 5), nothing written",
          p.returncode == 2 and "rule 5" in p.stderr and snapshot(tasks) == before, p.stderr)

    # --- done stays in ORDER.md; NOW moves on; remove takes it out, the card stays
    run(tasks, "done", "20", "--next", "built")
    p = run(tasks, "show")
    check("done 20: still in ORDER.md, NOW moves to the next open card, the done one is named",
          20 in order(tasks) and "NOW: #12 " in p.stdout and "remove: #20" in p.stdout, p.stdout)
    p = run(tasks, "remove", "20")
    check("remove without --confirmed: exit 2", p.returncode == 2, p.stderr)
    p = run(tasks, "remove", "20", "--confirmed")
    fm, _, _ = card(tasks, 20)
    check("remove --confirmed: list done, out of ORDER.md, card kept",
          p.returncode == 0 and fm["list"] == "done" and 20 not in order(tasks) and path20.exists(), (p.stderr, fm))

    # --- backlog / unbacklog / order / owner
    run(tasks, "backlog", "21")
    check("backlog 21: out of ORDER.md", 21 not in order(tasks) and card(tasks, 21)[0]["list"] == "backlog")
    run(tasks, "unbacklog", "21")
    check("unbacklog 21: back at the end of ORDER.md", order(tasks)[-1] == 21 and card(tasks, 21)[0]["list"] == "current")
    run(tasks, "order", "21", "--top")
    check("order --top", order(tasks)[0] == 21, order(tasks))
    run(tasks, "order", "30", "--before", "12")
    o = order(tasks)
    check("order --before", o.index(30) == o.index(12) - 1, o)
    p = run(tasks, "order", "31", "--top")
    check("order on a backlog card: exit 2", p.returncode == 2, p.stderr)
    p = run(tasks, "set", "30", "--status", "parked")
    check("set --status parked on cards: to the backlog", card(tasks, 30)[0]["list"] == "backlog"
          and 30 not in order(tasks), p.stdout + p.stderr)
    run(tasks, "set", "21", "--owner", "Mark")
    check("set --owner: the card's owner changes", card(tasks, 21)[0]["owner"] == "Mark")
    p = run(tasks, "set", "21", "--owner", "Backlog")
    check("Backlog is not an owner: exit 2", p.returncode == 2, p.stderr)

    # --- log, details, the slug
    run(tasks, "log", "12", "started labelling")
    run(tasks, "log", "12", "half done")
    _, body, _ = card(tasks, 12)
    check("log: a **Log** section with dated lines, in order",
          re.search(r"\*\*Log\*\*\n\n- \d{4}-\d{2}-\d{2}: started labelling\n- \d{4}-\d{2}-\d{2}: half done", body), body)
    # task #101 (agent-builder's card 197, 2026-10-12: a progress note sent with set --details replaced the
    # source and the steps written into the details)
    _, _, p12 = card(tasks, 12)
    before = p12.read_text(encoding="utf-8")
    p = run(tasks, "set", "12", "--details", "Done so far: half labelled.")
    check("set --details on a card with details is refused (exit 2), the card untouched, the options named",
          p.returncode == 2 and p12.read_text(encoding="utf-8") == before and "--append-details" in p.stderr
          and "log 12" in p.stderr, (p.returncode, p.stderr))
    p = run(tasks, "done", "12", "--details", "Finished.")
    check("done --details on a card with details is refused too, and the card is not marked done",
          p.returncode == 2 and p12.read_text(encoding="utf-8") == before, p.returncode)
    p = run(tasks, "set", "12", "--append-details", "Done so far: half labelled.")
    _, body, _ = card(tasks, 12)
    check("--append-details adds a paragraph after the details, before the Log, keeping both",
          p.returncode == 0 and re.search(r"Fifty questions[^\n]*\n(?:[^\n]+\n)*\nDone so far: half labelled\.\n\n\*\*Log\*\*",
                                          body) is not None and "half done" in body, body)
    run(tasks, "set", "12", "--details", "New details only.", "--replace-details")
    _, body, _ = card(tasks, 12)
    check("set --details --replace-details replaces the details and keeps the log",
          body.lstrip().startswith("New details only.") and "Fifty questions" not in body
          and "Done so far" not in body and "half done" in body, body)
    _, _, p12 = card(tasks, 12)
    run(tasks, "set", "12", "--task", "Label the fifty search questions")
    _, _, p12b = card(tasks, 12)
    check("set --task: the title changes, the file name never does", p12 == p12b
          and card(tasks, 12)[0]["title"] == "Label the fifty search questions")
    check("ORDER.md's title is refreshed from the card",
          "- 12 Label the fifty search questions" in (tasks / "ORDER.md").read_text(encoding="utf-8"))
    p = run(tasks, "add", "x" * 71)
    check("a task over 70 characters is refused (exit 2)", p.returncode == 2 and "70" in p.stderr, p.stderr)

    # --- check catches hand edits, rule by rule
    good = snapshot(tasks)

    def restore():
        for p_ in tasks.rglob("*.md"):
            p_.unlink()
        for rel, text in good.items():
            (tasks / rel).parent.mkdir(parents=True, exist_ok=True)
            (tasks / rel).write_text(text, encoding="utf-8")

    def edits(name: str, fn, rule: str):
        restore()
        fn()
        p_ = run(tasks, "check")
        check(f"check: {name} -> {rule}, exit 1", p_.returncode == 1 and rule in p_.stdout, p_.stdout + p_.stderr)

    o_path = tasks / "ORDER.md"
    edits("a current card's line deleted from ORDER.md",
          lambda: o_path.write_text(re.sub(r"^- 12 .*\n", "", o_path.read_text(encoding="utf-8"), flags=re.M),
                                    encoding="utf-8"), "rule 1")
    edits("an id in ORDER.md with no card", lambda: o_path.write_text(o_path.read_text(encoding="utf-8") + "- 99\n",
                                                                    encoding="utf-8"), "rule 2")
    edits("a backlog card listed in ORDER.md", lambda: o_path.write_text(o_path.read_text(encoding="utf-8") + "- 5\n",
                                                                        encoding="utf-8"), "rule 1")
    edits("two cards with one id", lambda: (tasks / "12-copy.md").write_text(card(tasks, 12)[2].read_text(encoding="utf-8"),
                                                                            encoding="utf-8"), "rule 3")
    edits("a file name that is not its id",
          lambda: card(tasks, 21)[2].rename(tasks / "77-wrong.md"), "rule 3")
    edits("a status outside the fixed words",
          lambda: card(tasks, 31)[2].write_text(card(tasks, 31)[2].read_text(encoding="utf-8")
                                                .replace("status: ready", "status: someday"), encoding="utf-8"), "rule 4")
    edits("a required field removed",
          lambda: card(tasks, 21)[2].write_text(re.sub(r"^owner:.*\n", "", card(tasks, 21)[2].read_text(encoding="utf-8"),
                                                       flags=re.M), encoding="utf-8"), "rule 4")
    edits("waiting_on filled on a card not waiting",
          lambda: card(tasks, 31)[2].write_text(card(tasks, 31)[2].read_text(encoding="utf-8")
                                                .replace("waiting_on:\n", "waiting_on: someone\n"), encoding="utf-8"),
          "rule 5")
    edits("next-id not above every id", lambda: o_path.write_text(o_path.read_text(encoding="utf-8")
                                                                  .replace("next-id: 32", "next-id: 25"),
                                                                  encoding="utf-8"), "rule 6")
    edits("front matter that does not parse",
          lambda: card(tasks, 21)[2].write_text("---\nid: [21\n---\nx\n", encoding="utf-8"), "rule 4")

    # --- a write never adds a breach, and a breach already there does not block an unrelated write
    restore()
    o_path.write_text(o_path.read_text(encoding="utf-8") + "- 99\n", encoding="utf-8")
    p = run(tasks, "set", "21", "--next", "unrelated edit")
    check("an unrelated write goes through beside an existing breach", p.returncode == 0, p.stderr)
    restore()

    # --- the SessionStart hook: ORDER.md and the NOW card, never task.md or other cards
    proj = td / "proj"
    wiki = proj / "llm-wiki" / "wiki"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps({"vault_root": str(proj), "wiki_topic": "llm-wiki"}),
                                                       encoding="utf-8")
    (wiki / "sessions" / "main").mkdir(parents=True)
    (wiki / "sessions" / "main" / "handoff.md").write_text("GOAL: carry on\n", encoding="utf-8")
    (wiki / "sessions" / "main" / "task.md").write_text("# Tasks moved to cards\n", encoding="utf-8")
    hook = ROOT / "scripts" / "wiki-session-start.py"

    def context() -> str:
        p_ = subprocess.run([sys.executable, str(hook), "--cwd", str(proj)], capture_output=True, text=True,
                            encoding="utf-8")
        return json.loads(p_.stdout)["hookSpecificOutput"]["additionalContext"] if p_.stdout.strip() else ""

    ctx = context()
    check("hook, no cards yet: the handoff is listed, never task.md, and the first add is named",
          "handoff.md" in ctx and "task.md" not in ctx and not re.search(r"^\s+\d+\. .*ORDER\.md", ctx, re.M)
          and "no task cards yet" in ctx, ctx)
    ptasks = wiki / "tasks"
    seed(ptasks)
    run(ptasks, "order", "21", "--top")
    ctx = context()
    now_card = next(ptasks.glob("21-*.md"))
    check("hook, cards: lists ORDER.md and the NOW card", str(ptasks / "ORDER.md") in ctx and str(now_card) in ctx, ctx)
    check("hook, cards: no other card and no task.md", "20-build" not in ctx and "12-label" not in ctx
          and "task.md" not in ctx and "read only the NOW card" in ctx, ctx)
    for n in (21, 20, 12, 22):
        run(ptasks, "done", str(n))
    ctx = context()
    check("hook, cards, nothing open: no card listed, ask the user", "ask the user what to work on" in ctx
          and not re.search(r"\\tasks\\\d+-|/tasks/\d+-", ctx), ctx)

    # --- the lint: cards are not entries; a link into tasks/ resolves; the task check is reported
    entry = wiki / "project" / "decisions" / "decide-the-stack.md"
    entry.parent.mkdir(parents=True)
    entry.write_text('---\ntitle: "Decide the stack"\ndate: 2026-10-11\ntier: self\nconfidence: high\n---\n\n'
                     "See [the card](../../tasks/12-label-the-search-questions.md) and "
                     "[a gone card](../../tasks/99-gone.md).\n", encoding="utf-8")
    lint = ROOT / "scripts" / "wiki-lint-mechanical.py"

    def run_lint(*extra: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(lint), "--topic", "llm-wiki", "--vault", str(proj), *extra],
                              capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})

    p = run_lint()
    out = p.stdout
    check("lint: the cards are not scanned as entries", "**Files scanned**: 1" in out, out[:600])
    check("lint: a link into tasks/ to a real card is not broken; a missing card is",
          "12-label-the-search-questions.md" not in out.split("## 🔗 Broken Links")[1].split("##")[0]
          and "99-gone.md" in out.split("## 🔗 Broken Links")[1].split("##")[0], out)
    check("lint: the task check is reported, clean", "**Task cards (`tasks/`)**: 0" in out, out[:900])
    o_path = ptasks / "ORDER.md"
    o_path.write_text(o_path.read_text(encoding="utf-8") + "- 98\n", encoding="utf-8")
    entry.write_text(entry.read_text(encoding="utf-8").replace(" and [a gone card](../../tasks/99-gone.md)", ""),
                     encoding="utf-8")
    p = run_lint("--strict")
    check("lint: a task breach is listed and fails --strict", p.returncode == 1 and "rule 2: id 98" in p.stdout,
          (p.returncode, p.stdout[-800:]))

    # --- search: the wrapper drops results under wiki/tasks/
    import importlib.util
    spec = importlib.util.spec_from_file_location("wqq", ROOT / "scripts" / "wiki-qmd-query.py")
    wqq = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wqq)
    rows = json.dumps([{"file": "qmd://C:\\nb\\wiki/tasks/12-label.md"}, {"file": "qmd://C:\\nb\\wiki/tasks/ORDER.md"},
                       {"file": "qmd://C:\\nb\\wiki/project/decisions/x.md"}])
    kept, dropped = wqq.drop_machine_files(rows, "json", 30)
    check("search: card and ORDER.md results are dropped, an entry kept",
          dropped == 2 and "project/decisions/x.md" in kept and "tasks/" not in kept, kept)

    # --- card file names: cut at the last whole word within 50 characters (agent-builder's pilot)
    sys.path.insert(0, str(ROOT / "scripts"))
    import _task_cards as tcm
    long_title = "GitHub CI: run our tests in Actions, read results automatically"
    s = tcm.slugify(long_title)
    check("slug: a long title is cut at a whole word, not mid-word",
          len(s) <= 50 and long_title.lower().replace(":", "").replace(",", "").replace(" ", "-").startswith(s)
          and s == "github-ci-run-our-tests-in-actions-read-results", s)
    check("slug: a short title is kept whole", tcm.slugify("Decide the -C ceiling: 120 or 200")
          == "decide-the-c-ceiling-120-or-200")
    check("slug: one word longer than 50 is still cut at 50", len(tcm.slugify("x" * 70)) == 50)

# --- steps (task #258): the Steps / Log heading recogniser, the details guard, rule 7, the `step` commands, the
# Steps column, the size warning. Each check is a top-level function (the freeze finds a test by its name), run on its
# own scratch stack by the driver at the end of this section; a function that raises is one FAIL, never a crash.
def put_card(tasks: Path, n: int, body: str = "", **kw) -> Path:
    """One card written the way Card.text() writes it (fields, then a blank line, then the body)."""
    fm = {"id": n, "title": kw.get("title", f"Card {n}"), "owner": kw.get("owner", "main"),
          "list": kw.get("list", "current"), "status": kw.get("status", "ready"), "next": "", "waiting_on": "",
          "priority": "", "tags": [], "created": "2026-10-10", "updated": "2026-10-10", "links": []}
    text = "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n" + (f"\n{body}\n" if body else "")
    p = tasks / f"{n}-card-{n}.md"
    p.write_text(text, encoding="utf-8")
    return p


def mk_stack(base: Path, cards: dict) -> Path:
    """A scratch stack under base/wiki/tasks: {id: body} or {id: (body, {field: value})}; the current cards in ORDER.md."""
    tasks = base / "wiki" / "tasks"
    tasks.mkdir(parents=True)
    current = []
    for n, spec in cards.items():
        body, kw = spec if isinstance(spec, tuple) else (spec, {})
        put_card(tasks, n, body, **kw)
        if kw.get("list", "current") == "current":
            current.append(n)
    (tasks / "ORDER.md").write_text("<!-- next-id: 100 -->\n" + "".join(f"- {n} Card {n}\n" for n in current),
                                    encoding="utf-8")
    return tasks


def body_of(tasks: Path, n: int) -> str:
    return card(tasks, n)[1].strip("\n")


def fields_of(tasks: Path, n: int) -> dict:
    """The card's front matter as parsed fields, `updated` left out (a write sets it to today)."""
    return {k: "" if v is None else v for k, v in card(tasks, n)[0].items() if k != "updated"}  # `next: ''` is written `next:`


STEPS_HEADED = {
    1: "Old details\n\n**Steps**\n- [ ] 1. a\n\n**Log**\n\n- 2026-10-10: x",
    2: "Old details\n\n**Steps** (plan: x)\n- [ ] 1. a",
    3: "Old details\n\n## Steps\n- [ ] 1. a\n\n**Log**\n\n- 2026-10-10: x",
}
DETAILS_FLAGS = (("--details", "--replace-details"), ("--details",), ("--append-details",))


def set_refuses_details_text_with_a_steps_heading_line_leaving_the_card_untouched(td: Path):
    name = "set_refuses_details_text_with_a_steps_heading_line_leaving_the_card_untouched"
    tasks = mk_stack(td, STEPS_HEADED)
    for n in STEPS_HEADED:
        for heading in ("**Steps**", "## Steps", "**Steps** (note)"):
            for flags in DETAILS_FLAGS:
                before = snapshot(tasks)
                flag, extra = flags[0], flags[1:]
                p = run(tasks, "set", str(n), flag, f"x\n{heading}\n- [ ] 1", *extra)
                check(f"{name}: #{n} {' '.join(flags)} with {heading!r} exits 2, names the line and `step {n} add`, "
                      "writes nothing",
                      p.returncode == 2 and snapshot(tasks) == before and heading in p.stderr
                      and f"step {n} add" in p.stderr, (p.returncode, p.stderr, snapshot(tasks) == before))


def set_refuses_details_text_with_a_log_heading_line_pointing_to_the_log_command(td: Path):
    name = "set_refuses_details_text_with_a_log_heading_line_pointing_to_the_log_command"
    tasks = mk_stack(td, {1: "Old details\n\n**Log**\n\n- 2026-10-10: x", 2: ""})
    for n in (1, 2):
        for heading in ("**Log**", "## Log", "**Log** (2026)"):
            before = snapshot(tasks)
            p = run(tasks, "set", str(n), "--details", f"x\n{heading}\ny", "--replace-details")
            check(f"{name}: #{n} with {heading!r} exits 2, names the line and `log {n}`, writes nothing",
                  p.returncode == 2 and snapshot(tasks) == before and heading in p.stderr
                  and f'log {n} "<text>"' in p.stderr, (p.returncode, p.stderr, snapshot(tasks) == before))


def done_details_with_a_steps_heading_line_is_refused_leaving_the_card_not_done(td: Path):
    name = "done_details_with_a_steps_heading_line_is_refused_leaving_the_card_not_done"
    tasks = mk_stack(td, {1: "Old details", 2: ""})
    for n in (1, 2):
        before = snapshot(tasks)
        p = run(tasks, "done", str(n), "--details", "x\n**Steps**\n- [ ] 1", "--replace-details")
        check(f"{name}: #{n} exits 2 naming `step {n} add`, the card not marked done",
              p.returncode == 2 and f"step {n} add" in p.stderr and snapshot(tasks) == before
              and card(tasks, n)[0]["status"] == "ready", (p.returncode, p.stderr))


def add_with_a_log_heading_line_in_details_leaves_the_stack_byte_identical(td: Path):
    name = "add_with_a_log_heading_line_in_details_leaves_the_stack_byte_identical"
    tasks = mk_stack(td, {1: ""})
    before = snapshot(tasks)
    p = run(tasks, "add", "T", "--details", "a\n**Log**\nb")
    check(f"{name}: exit 2, no card file, ORDER.md and next-id unchanged",
          p.returncode == 2 and snapshot(tasks) == before and sorted(x.name for x in tasks.glob("*.md"))
          == ["1-card-1.md", "ORDER.md"], (p.returncode, p.stderr))


def replace_details_keeps_the_steps_list_under_a_noted_or_markdown_heading(td: Path):
    name = "replace_details_keeps_the_steps_list_under_a_noted_or_markdown_heading"
    cards = {2: "Old details\n\n**Steps** (plan: x)\n- [ ] 1. a\n- [x] 2. b",
             3: "Old details\n\n## Steps\n- [ ] 1. a\n\n**Log**\n\n- 2026-10-10: x"}
    tasks = mk_stack(td, cards)
    for n, body in cards.items():
        p = run(tasks, "set", str(n), "--details", "New details", "--replace-details")
        check(f"{name}: #{n} only the details change",
              p.returncode == 0 and body_of(tasks, n) == body.replace("Old details", "New details"),
              (p.returncode, p.stderr, body_of(tasks, n)))


def log_appends_under_a_noted_or_markdown_log_heading_keeping_one_log_section(td: Path):
    name = "log_appends_under_a_noted_or_markdown_log_heading_keeping_one_log_section"
    cards = {1: "Details\n\n**Log** (2026)\n\n- 2026-10-01: a", 2: "Details\n\n## Log\n\n- 2026-10-01: a"}
    tasks = mk_stack(td, cards)
    for n, body in cards.items():
        p = run(tasks, "log", str(n), "x")
        lines = body_of(tasks, n).split("\n")
        heads = [ln for ln in lines if re.match(r"(\*\*Log\*\*|## Log)", ln)]
        check(f"{name}: #{n} one Log heading, the entry right under the old one",
              p.returncode == 0 and len(heads) == 1 and lines[:-1] == body.split("\n")
              and re.fullmatch(r"- \d{4}-\d{2}-\d{2}: x", lines[-1]) is not None, (p.returncode, p.stderr, lines))


def heading_of_reads_a_heading_line_by_its_start_in_bold_or_markdown_form(td: Path):
    name = "heading_of_reads_a_heading_line_by_its_start_in_bold_or_markdown_form"
    table = [("**Steps**", "Steps"), ("**Log**", "Log"), ("  **Steps**  ", "Steps"), ("**Steps** (plan: x)", "Steps"),
             ("**Log** (2026)", "Log"), ("**Steps**: x", "Steps"), ("# Steps", "Steps"), ("## Steps", "Steps"),
             ("### Log", "Log"), ("## Steps (plan)", "Steps"), ("## Steps.", "Steps"),
             ("a **Steps** b", None), ("**Logs**", None), ("**Stepsx**", None), ("##Steps", None),
             ("## Stepsx", None), ("## steps", None), ("**steps**", None), ("## Logs", None), ("- [ ] x", None),
             ("", None), ("Steps", None), ("# Other", None), ("see ## Steps", None)]
    got = [(line, tcm.heading_of(line), want) for line, want in table]
    check(f"{name}: {len(table)} lines", all(g == w for _, g, w in got), [t for t in got if t[1] != t[2]])


def details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line(td: Path):
    name = "details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line"
    tasks = mk_stack(td, {1: "", 2: ""})
    text = "a **Steps** b\n**Logs**\n- [ ] loose\n- [x] y\nthe **Log** is later"
    p = run(tasks, "set", "1", "--details", text)
    check(f"{name}: a heading mid-line, `**Logs**` and loose checkboxes land in the details",
          p.returncode == 0 and body_of(tasks, 1) == text, (p.returncode, p.stderr, body_of(tasks, 1)))
    p = run(tasks, "add", "T", "--details", text)
    check(f"{name}: add takes the same text", p.returncode == 0 and body_of(tasks, 100) == text, (p.returncode, p.stderr))
    p = run(tasks, "set", "1", "--details", "", "--replace-details")
    check(f"{name}: an empty --details still clears the details", p.returncode == 0 and body_of(tasks, 1) == "",
          (p.returncode, p.stderr, body_of(tasks, 1)))


def details_refusal_message_keeps_a_heading_line_of_exactly_80_characters(td: Path):
    name = "details_refusal_message_keeps_a_heading_line_of_exactly_80_characters"
    tasks = mk_stack(td, {1: ""})
    line = "**Steps** " + "w" * 70
    p = run(tasks, "set", "1", "--details", f"a\n{line}\nb")
    check(f"{name}: the 80 characters are named whole, with no `...`",
          len(line) == 80 and p.returncode == 2 and f'("{line}")' in p.stderr, (p.returncode, p.stderr))


def details_refusal_message_cuts_a_long_heading_line_at_80_characters(td: Path):
    name = "details_refusal_message_cuts_a_long_heading_line_at_80_characters"
    tasks = mk_stack(td, {1: ""})
    line = "**Steps** " + "w" * 100
    p = run(tasks, "set", "1", "--details", f"a\n{line}\nb")
    check(f"{name}: 77 characters and `...` are named (80 in all), the 78th is not",
          p.returncode == 2 and line[:77] + "..." in p.stderr and line[:78] not in p.stderr, (p.returncode, p.stderr))


RULE_7_CARDS = {
    1: "Intro\n\n**Steps**\n- [ ] 1. a\n\n**Steps**\n- [ ] 2. b",
    2: "Intro\n\n**Steps**\n- [ ] 1. a\n\n**Steps** (plan: x)\n- [ ] 2. b",
    3: "Intro\n\n**Log**\n\n- 2026-10-01: a\n\n**Log**\n\n- 2026-10-02: b",
    4: "Intro\n\n**Steps**\n- [ ] 1. a\n\n## Steps\n- [ ] 2. b",
    5: "Intro\n\n**Steps**\n- [ ] 1. a\n\n**Log**\n\n- 2026-10-01: a",
}


def check_exits_1_naming_rule_7_for_a_card_with_two_steps_or_two_log_headings(td: Path):
    name = "check_exits_1_naming_rule_7_for_a_card_with_two_steps_or_two_log_headings"
    tasks = mk_stack(td, RULE_7_CARDS)
    p = run(tasks, "check")
    check(f"{name}: exit 1, no ok line", p.returncode == 1 and "ok:" not in p.stdout, (p.returncode, p.stdout))
    for n, kind in ((1, "Steps"), (2, "Steps"), (3, "Log"), (4, "Steps")):
        check(f"{name}: #{n} two {kind} headings are named by file",
              f"rule 7: {n}-card-{n}.md: 2 **{kind}** sections" in p.stdout, p.stdout)
    check(f"{name}: the card with one Steps and one Log is not named", "5-card-5.md" not in p.stdout, p.stdout)


def check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section(td: Path):
    name = "check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section"
    hand_edited = ("Intro\n\n**Steps** (plan: x)\n- [x] Requirements . [x] Plan\n- [ ] 5.1 odd\n  - [ ] 5.2 indented\n"
                   "- [ ] 5.1 duplicate label\n- [ ] no label\n\n**Log**\n\n- 2026-10-01: a")
    tasks = mk_stack(td, {1: hand_edited, 2: "just details", 3: "**Steps**\n- [ ] A1. x"})
    p = run(tasks, "check")
    check(f"{name}: exit 0 and the eight-rules line with the card count",
          p.returncode == 0 and "ok: the eight task rules hold (3 cards checked)" in p.stdout, (p.returncode, p.stdout))


def lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none(td: Path):
    name = "lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none"
    proj = td / "proj"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps({"vault_root": str(proj), "wiki_topic": "llm-wiki"}),
                                                       encoding="utf-8")
    tasks = mk_stack(proj / "llm-wiki", {1: RULE_7_CARDS[5], 2: "x"})
    entry = proj / "llm-wiki" / "wiki" / "project" / "decisions" / "decide-the-stack.md"
    entry.parent.mkdir(parents=True)
    entry.write_text('---\ntitle: "Decide the stack"\ndate: 2026-10-11\ntier: self\nconfidence: high\n---\n\nA decision.\n',
                     encoding="utf-8")
    p = run_lint("--vault", str(proj), "--strict")
    check(f"{name}: a clean stack: the report says the eight rules hold and counts no breach",
          "**Task cards (`tasks/`)**: 0" in p.stdout and "_None — the eight task rules hold._" in p.stdout,
          (p.returncode, p.stdout[-600:], p.stderr[-300:]))
    put_card(tasks, 1, RULE_7_CARDS[1])
    p = run_lint("--vault", str(proj), "--strict")
    check(f"{name}: a card with two Steps headings: exit 1, the rule 7 line listed",
          p.returncode == 1 and "rule 7: 1-card-1.md: 2 **Steps** sections" in p.stdout, (p.returncode, p.stdout[-600:]))


def save_refuses_a_write_that_adds_a_second_steps_or_log_heading_naming_rule_7(td: Path):
    name = "save_refuses_a_write_that_adds_a_second_steps_or_log_heading_naming_rule_7"
    tasks = mk_stack(td, {1: "Intro\n\n**Steps**\n- [ ] 1. a\n\n**Log**\n\n- 2026-10-01: a"})
    for kind in ("Steps", "Log"):
        stack = tcm.Stack(tasks)
        before = stack.check()
        c = stack.find(1)
        c.body += f"\n\n**{kind}**\n\n- 2026-10-02: b"
        stack.touch(c, "2026-12-01")
        snap = snapshot(tasks)
        try:
            stack.save(before)
            raised = None
        except tcm.UserError as e:
            raised = str(e)
        check(f"{name}: a second {kind} heading is refused naming rule 7, nothing written",
              raised is not None and f"rule 7: 1-card-1.md: 2 **{kind}** sections" in raised and snapshot(tasks) == snap,
              raised)


def a_rule_7_breach_already_on_a_card_does_not_block_an_unrelated_write(td: Path):
    name = "a_rule_7_breach_already_on_a_card_does_not_block_an_unrelated_write"
    tasks = mk_stack(td, {1: RULE_7_CARDS[1]})
    p = run(tasks, "set", "1", "--next", "unrelated edit")
    check(f"{name}: exit 0, the field written, the body as it was",
          p.returncode == 0 and card(tasks, 1)[0]["next"] == "unrelated edit" and body_of(tasks, 1) == RULE_7_CARDS[1],
          (p.returncode, p.stderr))
    p = run(tasks, "check")
    check(f"{name}: check still names the breach", p.returncode == 1 and "rule 7: 1-card-1.md" in p.stdout, p.stdout)


def add_details_with_a_heading_line_does_not_point_to_the_card_it_never_wrote(td: Path):
    name = "add_details_with_a_heading_line_does_not_point_to_the_card_it_never_wrote"
    tasks = mk_stack(td, {1: ""})
    for heading, use in (("**Steps**", "step "), ("**Log**", "log ")):
        before = snapshot(tasks)
        p = run(tasks, "add", "T", "--details", f"a\n{heading}\nb")
        check(f"{name}: {heading} exits 2, writes nothing, tells to add the task without the line, then use "
              f"`{use}<id>`, and never names card 100",
              p.returncode == 2 and snapshot(tasks) == before and "without" in p.stderr
              and f"`{use}<id>" in p.stderr and "100" not in p.stderr, (p.returncode, p.stderr))


def refused(p: subprocess.CompletedProcess) -> bool:
    """A refusal by the script itself (exit 2 and its own `error:` line), never argparse's usage error."""
    return p.returncode == 2 and p.stderr.startswith("error:")


def today() -> str:
    return datetime.date.today().strftime("%Y-%m-%d")


FOUR = "- [ ] A1. one\n- [ ] A2. two\n- [ ] A3. three\n- [ ] A4. four"
TICK_CARDS = {
    1: f"Intro\n\n**Steps**\n\n{FOUR}\n\n**Log**\n\n- 2026-10-01: a",
    2: f"Intro\n\n**Steps**\n{FOUR}",
    3: f"Intro\n\n**Steps** (plan: x)\n{FOUR}\n\n**Log**\n\n- 2026-10-01: a",
}
TWELVE = "Intro\n\n**Steps**\n" + "\n".join(f"- [ ] {i}. step {i}" for i in range(1, 13)) + "\n\n**Log**\n\n- 2026-10-01: a"
PHASE = "- [x] Requirements (Q644-Q650) . [x] Plan . [x] Red-team (twice) . [x] Plan confirmation (Q651-Q654)"
SHAPE_93 = ("Intro\n\n**Steps** (2026-10-11)\n" + PHASE + "\n"
            + "\n".join(f"- [{'x' if i < 6 else ' '}] {i}. numbered {i}" for i in range(1, 18))
            + "\n- [ ] Review, fix all\n- [ ] Finish\n\n**Log**\n\n- 2026-10-01: a")


def tick_sets_only_the_named_box_printing_the_line_with_updated_today(td: Path):
    name = "tick_sets_only_the_named_box_printing_the_line_with_updated_today"
    tasks = mk_stack(td, TICK_CARDS)
    for n, body in TICK_CARDS.items():
        fields = fields_of(tasks, n)
        p = run(tasks, "step", str(n), "tick", "a2")
        lines = p.stdout.splitlines()
        check(f"{name}: #{n} exit 0, the changed line then tasks_dir=",
              p.returncode == 0 and "- [x] A2. two" in lines[0] and lines[-1].startswith("tasks_dir="),
              (p.returncode, p.stdout, p.stderr))
        check(f"{name}: #{n} the body differs by that one box",
              body_of(tasks, n) == body.replace("- [ ] A2. two", "- [x] A2. two"), body_of(tasks, n))
        check(f"{name}: #{n} the fields are as they were and updated is today",
              fields_of(tasks, n) == fields and card(tasks, n)[0]["updated"] == today(), card(tasks, n)[0])


def tick_with_a_note_adds_one_dated_log_line_creating_the_log_when_the_card_has_none(td: Path):
    name = "tick_with_a_note_adds_one_dated_log_line_creating_the_log_when_the_card_has_none"
    tasks = mk_stack(td, TICK_CARDS)
    entry = f"- {today()}: step A2: tests green"
    for n, body in TICK_CARDS.items():
        p = run(tasks, "step", str(n), "tick", "A2", "--note", "tests   green")
        ticked = body.replace("- [ ] A2. two", "- [x] A2. two")
        want = ticked + f"\n{entry}" if "**Log**" in body else ticked + f"\n\n**Log**\n\n{entry}"
        check(f"{name}: #{n} the box and one Log line, nothing else",
              p.returncode == 0 and body_of(tasks, n) == want, (p.returncode, p.stderr, body_of(tasks, n)))


def untick_restores_the_box_that_tick_set(td: Path):
    name = "untick_restores_the_box_that_tick_set"
    tasks = mk_stack(td, TICK_CARDS)
    for n, body in TICK_CARDS.items():
        p = run(tasks, "step", str(n), "tick", "A2")
        check(f"{name}: #{n} tick first set the box", p.returncode == 0 and "- [x] A2. two" in body_of(tasks, n),
              (p.returncode, p.stderr))
        p = run(tasks, "step", str(n), "untick", "A2")
        check(f"{name}: #{n} exit 0, the line printed unticked, the body as it was",
              p.returncode == 0 and "- [ ] A2. two" in p.stdout.splitlines()[0] and body_of(tasks, n) == body,
              (p.returncode, p.stdout, body_of(tasks, n)))


def tick_matches_a_label_written_dotted_letter_suffixed_or_indented_in_any_case(td: Path):
    name = "tick_matches_a_label_written_dotted_letter_suffixed_or_indented_in_any_case"
    lines = ["- [ ] 5.1 dotted", "- [ ] 6.4.12b odd", "  - [ ] 7. indented", "- [ ] 8) paren", "- [ ] 9: colon",
             "* [ ] 10. star", "- [ ] W1. letter"]
    body = "Intro\n\n**Steps**\n" + "\n".join(lines)
    tasks = mk_stack(td, {1: body})
    for i, label in enumerate(("5.1", "6.4.12B", "7", "8", "9", "10", "w1")):
        p = run(tasks, "step", "1", "tick", label)
        lines[i] = lines[i].replace("[ ]", "[x]", 1)
        check(f"{name}: {label} ticks only its line", p.returncode == 0
              and body_of(tasks, 1) == "Intro\n\n**Steps**\n" + "\n".join(lines), (p.returncode, p.stderr, body_of(tasks, 1)))


def tick_refuses_an_unknown_empty_or_unlabelled_target_listing_the_labels_on_the_card(td: Path):
    name = "tick_refuses_an_unknown_empty_or_unlabelled_target_listing_the_labels_on_the_card"
    body = f"Intro\n\n**Steps**\n- [ ] 1. a . [ ] 2. b\n{FOUR}\n- [x] Finish"
    tasks = mk_stack(td, {1: body})
    for target in ("A9", "", "Finish", "1", "b"):
        before = snapshot(tasks)
        p = run(tasks, "step", "1", "tick", target)
        check(f"{name}: {target!r} refused, lists A1, A2, A3, A4, writes nothing",
              refused(p) and "A1, A2, A3, A4" in p.stderr and snapshot(tasks) == before, (p.returncode, p.stderr))


def tick_refuses_a_label_on_two_lines_naming_both_lines(td: Path):
    name = "tick_refuses_a_label_on_two_lines_naming_both_lines"
    tasks = mk_stack(td, {1: "**Steps**\n- [ ] A1. first\n- [ ] a1. second\n- [ ] A2. other"})
    before = snapshot(tasks)
    p = run(tasks, "step", "1", "tick", "A1")
    check(f"{name}: refused, both lines named, nothing written",
          refused(p) and "A1. first" in p.stderr and "a1. second" in p.stderr and snapshot(tasks) == before,
          (p.returncode, p.stderr))


def step_refuses_an_unknown_card_or_two_steps_or_log_headings_naming_check(td: Path):
    name = "step_refuses_an_unknown_card_or_two_steps_or_log_headings_naming_check"
    tasks = mk_stack(td, {1: RULE_7_CARDS[1], 3: RULE_7_CARDS[3], 5: RULE_7_CARDS[5]})
    before = snapshot(tasks)
    p = run(tasks, "step", "99", "tick", "1")
    check(f"{name}: unknown card", refused(p) and "no card #99" in p.stderr and snapshot(tasks) == before, p.stderr)
    for n in (1, 3):
        for extra in ((), ("--note", "x")):
            p = run(tasks, "step", str(n), "tick", "1", *extra)
            check(f"{name}: #{n} {extra} refused naming check, nothing written",
                  refused(p) and "check" in p.stderr and snapshot(tasks) == before, (p.returncode, p.stderr))
    p = run(tasks, "step", "5", "tick", "1")
    check(f"{name}: a card with one Steps and one Log is not refused for that", p.returncode == 0, p.stderr)


def step_refuses_a_label_with_tick_a_note_with_untick_or_an_empty_note(td: Path):
    name = "step_refuses_a_label_with_tick_a_note_with_untick_or_an_empty_note"
    tasks = mk_stack(td, {1: f"**Steps**\n{FOUR}"})
    before = snapshot(tasks)
    for args, flag in ((("tick", "A1", "--label", "X1"), "--label"), (("untick", "A1", "--label", "X1"), "--label"),
                       (("untick", "A1", "--note", "x"), "--note"), (("tick", "A1", "--note", ""), "--note")):
        p = run(tasks, "step", "1", *args)
        check(f"{name}: {' '.join(args)!r} refused naming {flag}, nothing written",
              refused(p) and flag in p.stderr and snapshot(tasks) == before, (p.returncode, p.stderr))


def tick_on_an_already_ticked_step_exits_0_saying_so_writing_nothing(td: Path):
    name = "tick_on_an_already_ticked_step_exits_0_saying_so_writing_nothing"
    tasks = mk_stack(td, {1: "**Steps**\n- [x] A1. one\n- [ ] A2. two"})
    before = snapshot(tasks)
    p = run(tasks, "step", "1", "tick", "A1")
    check(f"{name}: tick of a ticked step", p.returncode == 0 and "already ticked" in p.stdout
          and p.stdout.splitlines()[-1].startswith("tasks_dir=") and snapshot(tasks) == before, (p.stdout, p.stderr))
    p = run(tasks, "step", "1", "untick", "A2")
    check(f"{name}: untick of an unticked step", p.returncode == 0 and "already unticked" in p.stdout
          and snapshot(tasks) == before, (p.stdout, p.stderr))


def tick_with_a_note_on_an_unchanged_step_is_refused_saying_it_is_already_so(td: Path):
    name = "tick_with_a_note_on_an_unchanged_step_is_refused_saying_it_is_already_so"
    tasks = mk_stack(td, {1: "**Steps**\n- [x] A1. one\n- [ ] A2. two"})
    before = snapshot(tasks)
    p = run(tasks, "step", "1", "tick", "A1", "--note", "again")
    check(f"{name}: a note on a ticked step", refused(p) and "already ticked" in p.stderr and snapshot(tasks) == before,
          (p.returncode, p.stderr))


def tick_changes_one_box_on_a_12_step_card_or_a_93_shaped_card_leaving_the_phase_line_untouched(td: Path):
    name = "tick_changes_one_box_on_a_12_step_card_or_a_93_shaped_card_leaving_the_phase_line_untouched"
    tasks = mk_stack(td, {1: TWELVE, 2: SHAPE_93})
    for n, body, old, new in ((1, TWELVE, "- [ ] 7. step 7", "- [x] 7. step 7"),
                              (2, SHAPE_93, "- [ ] 9. numbered 9", "- [x] 9. numbered 9")):
        fields = fields_of(tasks, n)
        run(tasks, "step", str(n), "tick", "9" if n == 2 else "7")
        check(f"{name}: #{n} without a note the body differs in that box only",
              body_of(tasks, n) == body.replace(old, new) and fields_of(tasks, n) == fields, body_of(tasks, n))
        run(tasks, "step", str(n), "untick", "9" if n == 2 else "7")
        run(tasks, "step", str(n), "tick", "9" if n == 2 else "7", "--note", "n")
        check(f"{name}: #{n} with a note the body differs in that box plus one Log line",
              body_of(tasks, n) == body.replace(old, new) + f"\n- {today()}: step {'9' if n == 2 else '7'}: n",
              body_of(tasks, n))


def tick_note_logs_the_label_as_written_on_the_card_not_as_typed(td: Path):
    name = "tick_note_logs_the_label_as_written_on_the_card_not_as_typed"
    tasks = mk_stack(td, {1: TICK_CARDS[1]})
    p = run(tasks, "step", "1", "tick", "a2", "--note", "x")
    check(f"{name}: `tick a2` on step A2 logs `step A2: x`",
          p.returncode == 0 and f"- {today()}: step A2: x" in body_of(tasks, 1).split("\n")
          and "- [x] A2. two" in body_of(tasks, 1), (p.returncode, p.stderr, body_of(tasks, 1)))


def steps_reads_the_single_box_lines_of_the_first_steps_section_with_their_labels(td: Path):
    name = "steps_reads_the_single_box_lines_of_the_first_steps_section_with_their_labels"
    body = "\n".join(["- [ ] loose before", "**Steps** (plan)", "- [x] Requirements . [ ] Plan", "- [ ] A1. first",
                    "  - [X] A2. indented done", "* [ ] 5.1 star", "- [ ] Finish", "plain text", "**Log**",
                    "- [ ] in log"])
    got = [tuple(s) for s in tcm.Card(td, {}, body).steps()]
    check(f"{name}: a phase line, loose and Log boxes are not steps", got == [
        (3, "A1", False, "A1. first"), (4, "A2", True, "A2. indented done"), (5, "5.1", False, "5.1 star"),
        (6, "", False, "Finish")], got)
    got = [s.label for s in tcm.Card(td, {}, "**Steps**\n- [ ] 1. a\n**Steps**\n- [ ] 2. b").steps()]
    check(f"{name}: a second Steps heading ends the section", got == ["1"], got)
    got = [s.label for s in tcm.Card(td, {}, "## Steps\n- [ ] 1. a").steps()]
    check(f"{name}: a Markdown heading starts it", got == ["1"], got)
    table = [("1. a", "1"), ("A2. x", "A2"), ("5.1 y", "5.1"), ("6.4.12b z", "6.4.12b"), ("4b. q", "4b"),
             ("Finish", ""), ("2) x", "2"), ("A2: x", "A2"), ("", "")]
    got = [(t, tcm.label_of(t), w) for t, w in table]
    check(f"{name}: label_of", all(g == w for _, g, w in got), [t for t in got if t[1] != t[2]])


def with_line_after(body: str, after: str, new: str) -> str:
    lines = body.split("\n")
    lines.insert(lines.index(after) + 1, new)
    return "\n".join(lines)


def add_puts_the_new_step_right_after_the_last_box_line_continuing_the_cards_label_scheme(td: Path):
    name = "add_puts_the_new_step_right_after_the_last_box_line_continuing_the_cards_label_scheme"
    tail = "\n\n**Log**\n\n- 2026-10-01: a"
    cases = [
        ("A scheme", "Intro\n\n**Steps**\n\n- [ ] A1. one\n- [x] A2. two\n- [ ] A3. three" + tail, (), "- [ ] A3. three",
         "- [ ] A4. New one"),
        ("numbers", "Intro\n\n**Steps**\n- [ ] 1. a\n- [ ] 2. b\n- [ ] 3. c" + tail, (), "- [ ] 3. c", "- [ ] 4. New one"),
        ("dotted", "Intro\n\n**Steps**\n- [ ] 5.1 a" + tail, (), "- [ ] 5.1 a", "- [ ] 6. New one"),
        ("unlabelled", "Intro\n\n**Steps**\n- [ ] Finish" + tail, (), "- [ ] Finish", "- [ ] 1. New one"),
        ("explicit label", "Intro\n\n**Steps**\n- [ ] A1. one" + tail, ("--label", "X9"), "- [ ] A1. one",
         "- [ ] X9. New one"),
        ("highest number", "**Steps**\n- [ ] A3. a\n- [ ] A1. b\n- [ ] A2. c", (), "- [ ] A2. c", "- [ ] A4. New one"),
        ("title stripped", "**Steps**\n- [ ] 1. a", (), "- [ ] 1. a", "- [ ] 2. New one"),
    ]
    tasks = mk_stack(td, {i: c[1] for i, c in enumerate(cases, 1)})
    for i, (what, body, extra, after, new) in enumerate(cases, 1):
        fields = fields_of(tasks, i)
        title = "  New one  " if what == "title stripped" else "New one"
        p = run(tasks, "step", str(i), "add", title, *extra)
        lines = p.stdout.splitlines()
        check(f"{name}: {what}: exit 0, the written line printed, then tasks_dir=",
              p.returncode == 0 and new in lines[0] and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))
        check(f"{name}: {what}: the body gains that one line after {after!r}",
              body_of(tasks, i) == with_line_after(body, after, new), body_of(tasks, i))
        check(f"{name}: {what}: fields as they were, updated today",
              fields_of(tasks, i) == fields and card(tasks, i)[0]["updated"] == today(), card(tasks, i)[0])


def add_creates_a_steps_section_above_the_log_or_at_the_end_when_the_card_has_none(td: Path):
    name = "add_creates_a_steps_section_above_the_log_or_at_the_end_when_the_card_has_none"
    cases = {1: ("Intro\n\n**Log**\n\n- 2026-10-01: a", "Intro\n\n**Steps**\n\n- [ ] 1. New\n\n**Log**\n\n- 2026-10-01: a"),
             2: ("Intro", "Intro\n\n**Steps**\n\n- [ ] 1. New"),
             3: ("", "**Steps**\n\n- [ ] 1. New"),
             4: ("**Log**\n\n- 2026-10-01: a", "**Steps**\n\n- [ ] 1. New\n\n**Log**\n\n- 2026-10-01: a")}
    tasks = mk_stack(td, {n: c[0] for n, c in cases.items()})
    for n, (body, want) in cases.items():
        p = run(tasks, "step", str(n), "add", "New")
        check(f"{name}: #{n} {body[:12]!r}", p.returncode == 0 and body_of(tasks, n) == want,
              (p.returncode, p.stderr, body_of(tasks, n)))


def add_puts_the_new_step_after_the_continuation_lines_of_the_last_box_line(td: Path):
    name = "add_puts_the_new_step_after_the_continuation_lines_of_the_last_box_line"
    tail = "\n\n**Log**\n\n- 2026-10-01: a"
    cases = {1: ("**Steps**\n- [ ] A1. one\n  note under one\n  more note" + tail, "  more note", "- [ ] A2. New"),
             2: ("**Steps**\n- [ ] A1. one\n  - [ ] A1a. sub\n    deeper text" + tail, "    deeper text", "- [ ] A2. New"),
             3: ("**Steps**\n- [ ] A1. one\n  note\nunindented prose" + tail, "  note", "- [ ] A2. New")}
    tasks = mk_stack(td, {n: c[0] for n, c in cases.items()})
    for n, (body, after, new) in cases.items():
        p = run(tasks, "step", str(n), "add", "New")
        check(f"{name}: #{n} the new top-level line follows {after!r}",
              p.returncode == 0 and body_of(tasks, n) == with_line_after(body, after, new), (p.stderr, body_of(tasks, n)))


def add_under_a_steps_heading_with_no_box_line_inserts_one_blank_line_between(td: Path):
    name = "add_under_a_steps_heading_with_no_box_line_inserts_one_blank_line_between"
    tasks = mk_stack(td, {1: "Intro\n\n**Steps** (plan: x)"})
    p = run(tasks, "step", "1", "add", "New")
    check(f"{name}: a blank line, then the step", p.returncode == 0
          and body_of(tasks, 1) == "Intro\n\n**Steps** (plan: x)\n\n- [ ] 1. New", (p.stderr, body_of(tasks, 1)))


def add_to_a_markdown_steps_heading_adds_a_fifth_box_in_that_section_keeping_one_heading(td: Path):
    name = "add_to_a_markdown_steps_heading_adds_a_fifth_box_in_that_section_keeping_one_heading"
    body = "Intro\n\n## Steps\n\n- [x] 1. a\n- [x] 2. b\n- [ ] 3. c\n- [ ] 4. d\n\n**Log**\n\n- 2026-10-01: x"
    tasks = mk_stack(td, {1: body})
    p = run(tasks, "step", "1", "add", "New")
    check(f"{name}: the fifth box follows the fourth, one heading",
          p.returncode == 0 and body_of(tasks, 1) == with_line_after(body, "- [ ] 4. d", "- [ ] 5. New"), (p.stderr, body_of(tasks, 1)))
    p = run(tasks, "check")
    check(f"{name}: check is clean", p.returncode == 0, p.stdout)


def add_past_ten_steps_writes_the_line_then_warns_with_the_count(td: Path):
    name = "add_past_ten_steps_writes_the_line_then_warns_with_the_count"
    def steps_of(k: int) -> str:
        return "**Steps**\n" + "\n".join(f"- [ ] {i}. s{i}" for i in range(1, k + 1))
    tasks = mk_stack(td, {1: steps_of(9), 2: steps_of(10), 3: steps_of(12)})
    p = run(tasks, "step", "1", "add", "New")
    check(f"{name}: the 10th step is written without a warning", p.returncode == 0 and "warning" not in p.stdout
          and "- [ ] 10. New" in body_of(tasks, 1), (p.stdout, p.stderr))
    for n, k in ((2, 11), (3, 13)):
        p = run(tasks, "step", str(n), "add", "New")
        lines = p.stdout.splitlines()
        check(f"{name}: #{n} step {k} is written, then the warning, exit 0",
              p.returncode == 0 and f"- [ ] {k}. New" in body_of(tasks, n) and f"- [ ] {k}. New" in lines[0]
              and lines[1] == f"warning: #{n} now has {k} steps; a task is a small piece with about 8-10 steps: "
                              "split it into smaller cards" and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout))


def add_to_a_93_shaped_card_adds_only_the_one_line_after_the_last_box(td: Path):
    name = "add_to_a_93_shaped_card_adds_only_the_one_line_after_the_last_box"
    tasks = mk_stack(td, {1: SHAPE_93})
    fields = fields_of(tasks, 1)
    p = run(tasks, "step", "1", "add", "New")
    check(f"{name}: label 18, the phase line and the rest as they were",
          p.returncode == 0 and body_of(tasks, 1) == with_line_after(SHAPE_93, "- [ ] Finish", "- [ ] 18. New")
          and fields_of(tasks, 1) == fields, (p.stderr, body_of(tasks, 1)))


def step_add_refuses_a_bad_title_label_or_note_writing_nothing(td: Path):
    name = "step_add_refuses_a_bad_title_label_or_note_writing_nothing"
    tasks = mk_stack(td, {1: "**Steps**\n- [ ] A1. one"})
    before = snapshot(tasks)
    for what, args in (("empty title", ("",)), ("blank title", ("   ",)), ("newline title", ("a\nb",)),
                       ("label on the card", ("T", "--label", "A1")), ("label on the card, other case", ("T", "--label", "a1")),
                       ("label with no digit", ("T", "--label", "X")), ("label with white space", ("T", "--label", "A 2")),
                       ("a note", ("T", "--note", "x"))):
        p = run(tasks, "step", "1", "add", *args)
        check(f"{name}: {what}", refused(p) and snapshot(tasks) == before, (p.returncode, p.stderr))


def step_add_refuses_an_unknown_card_or_a_card_with_two_steps_or_log_headings(td: Path):
    name = "step_add_refuses_an_unknown_card_or_a_card_with_two_steps_or_log_headings"
    tasks = mk_stack(td, {n: RULE_7_CARDS[n] for n in (1, 2, 3, 4)})
    before = snapshot(tasks)
    p = run(tasks, "step", "99", "add", "T")
    check(f"{name}: unknown card", refused(p) and "no card #99" in p.stderr and snapshot(tasks) == before, p.stderr)
    for n in (1, 2, 3, 4):
        p = run(tasks, "step", str(n), "add", "T")
        check(f"{name}: #{n} refused naming check", refused(p) and "check" in p.stderr and snapshot(tasks) == before,
              (p.returncode, p.stderr))


def next_label_continues_the_highest_number_with_the_last_prefix_or_gives_1(td: Path):
    name = "next_label_continues_the_highest_number_with_the_last_prefix_or_gives_1"
    table = [([], "1"), (["A1", "A2"], "A3"), (["1", "2", "3"], "4"), (["5.1"], "6"), (["A3", "B1"], "B4"),
             (["A3", "A1"], "A4"), (["4b"], "5"), (["6.4.12b"], "7"), (["(2"], "1")]
    got = [(labels, tcm.next_label(labels), want) for labels, want in table]
    check(f"{name}: {len(table)} label lists", all(g == w for _, g, w in got), [t for t in got if t[1] != t[2]])


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def show_puts_steps_done_over_total_after_status_in_both_tables_not_counting_a_phase_line(td: Path):
    name = "show_puts_steps_done_over_total_after_status_in_both_tables_not_counting_a_phase_line"
    all_done = "**Steps**\n" + "\n".join(f"- [x] {i}. s{i}" for i in range(1, 8))
    tasks = mk_stack(td, {1: "**Steps**\n- [x] A1. one\n- [x] A2. two\n- [ ] A3. three\n- [ ] A4. four",
                          2: all_done, 3: "just details", 4: SHAPE_93,
                          5: ("**Steps**\n- [x] A1. one\n- [ ] A2. two", {"list": "backlog"}),
                          6: ("no steps here", {"list": "backlog"})})
    p = run(tasks, "show")
    head = "| # | Task | Owner | Status | Steps | Parts | P | Next / waiting on |"
    sep = "|---|---|---|---|---|---|---|---|"
    check(f"{name}: both tables carry the Steps column after Status",
          p.returncode == 0 and p.stdout.count(head) == 2 and p.stdout.count(sep) == 2, (p.returncode, p.stdout, p.stderr))
    rows = {int(cs[0]): cs for ln in p.stdout.splitlines() if ln.startswith("| ") and (cs := cells(ln))[0].isdigit()}
    got = {n: rows[n][4] for n in rows}
    check(f"{name}: done/total per card, empty with no steps, the phase line not counted",
          got == {1: "2/4", 2: "7/7", 3: "", 4: "5/19", 5: "1/2", 6: ""}, got)
    check(f"{name}: the cells around Steps are where they were",
          rows[1] == ["1", "Card 1", "main", "ready", "2/4", "", "", ""], rows[1])


def show_names_the_first_open_step_on_the_now_line_or_says_all_ticked_or_adds_nothing(td: Path):
    name = "show_names_the_first_open_step_on_the_now_line_or_says_all_ticked_or_adds_nothing"
    long_text = "L1. " + "w" * 90
    cases = [
        ("a labelled step", "**Steps**\n- [x] A1. one\n- [x] A2. two\n- [ ] A3. three\n- [ ] A4. four",
         "NOW: #1 Card 1 (ready, owner main) - step 3 of 4: A3. three"),
        ("a phase line before the steps", SHAPE_93, "NOW: #1 Card 1 (ready, owner main) - step 6 of 19: 6. numbered 6"),
        ("unlabelled steps", "**Steps**\n- [x] Draft\n- [ ] Finish\n- [ ] Ship",
         "NOW: #1 Card 1 (ready, owner main) - step 2 of 3: Finish"),
        ("a long step", f"**Steps**\n- [ ] {long_text}", f"NOW: #1 Card 1 (ready, owner main) - step 1 of 1: {long_text[:77]}..."),
        ("an 80-character step", f"**Steps**\n- [ ] {long_text[:80]}",
         f"NOW: #1 Card 1 (ready, owner main) - step 1 of 1: {long_text[:80]}"),
        ("every step ticked", "**Steps**\n- [x] 1. a\n- [x] 2. b\n- [X] 3. c", "NOW: #1 Card 1 (ready, owner main) - all 3 steps ticked"),
        ("no steps", "Just details", "NOW: #1 Card 1 (ready, owner main)"),
        ("two Steps headings", "**Steps**\n- [x] 1. a\n- [ ] 2. b\n\n**Steps**\n- [ ] 3. c",
         "NOW: #1 Card 1 (ready, owner main) - step 2 of 2: 2. b"),
    ]
    for what, body, want in cases:
        tasks = mk_stack(td / what.replace(" ", "-"), {1: body})
        p = run(tasks, "show")
        now = next((ln for ln in p.stdout.splitlines() if ln.startswith("NOW: ")), None)
        check(f"{name}: {what}", p.returncode == 0 and now == want, (p.returncode, now, p.stderr))


def a_markdown_steps_card_shows_its_list_counted_with_the_added_step(td: Path):
    name = "a_markdown_steps_card_shows_its_list_counted_with_the_added_step"
    body = "Intro\n\n## Steps\n\n- [x] 1. a\n- [x] 2. b\n- [ ] 3. c\n- [ ] 4. d\n\n**Log**\n\n- 2026-10-01: x"
    tasks = mk_stack(td, {1: body})
    p = run(tasks, "step", "1", "add", "New")
    check(f"{name}: the step is added", p.returncode == 0, (p.returncode, p.stderr))
    p = run(tasks, "show")
    row = next((cells(ln) for ln in p.stdout.splitlines() if ln.startswith("| 1 |")), [])
    check(f"{name}: show counts n/5", len(row) == 8 and row[4] == "2/5", (row, p.stdout))
    check(f"{name}: and names step 3 as the current one", "NOW: #1 Card 1 (ready, owner main) - step 3 of 5: 3. c" in p.stdout,
          p.stdout)
    p = run(tasks, "set", "1", "--details", "Fresh intro", "--replace-details")
    want = with_line_after(body, "- [ ] 4. d", "- [ ] 5. New").replace("Intro", "Fresh intro")
    check(f"{name}: set --replace-details keeps the list and the Log", p.returncode == 0 and body_of(tasks, 1) == want,
          (p.stderr, body_of(tasks, 1)))


def n_steps(k: int) -> str:
    return "Intro\n\n**Steps**\n" + "\n".join(f"- [ ] {i}. s{i}" for i in range(1, k + 1)) + "\n\n**Log**\n\n- 2026-10-01: a"


SIZE_ADVICE = "a task is a small piece with about 8-10 steps: split it into smaller cards"


def check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0(td: Path):
    name = "check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0"
    tasks = mk_stack(td, {1: n_steps(12), 2: (n_steps(12), {"list": "backlog"}), 3: n_steps(10), 4: n_steps(11),
                          5: (n_steps(20), {"list": "done"}), 6: "no steps"})
    p = run(tasks, "check")
    lines = p.stdout.splitlines()
    want = ["ok: the eight task rules hold (6 cards checked)",
            f"warning: 1-card-1.md: 12 steps (more than 10): {SIZE_ADVICE}",
            f"warning: 2-card-2.md: 12 steps (more than 10): {SIZE_ADVICE}",
            f"warning: 4-card-4.md: 11 steps (more than 10): {SIZE_ADVICE}"]
    check(f"{name}: exit 0, the ok line, one warning per card over 10 (not 10, not a done card), then tasks_dir=",
          p.returncode == 0 and lines[:-1] == want and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))


def check_prints_a_rule_7_error_before_a_size_warning_exit_1(td: Path):
    name = "check_prints_a_rule_7_error_before_a_size_warning_exit_1"
    tasks = mk_stack(td, {1: RULE_7_CARDS[1], 2: n_steps(12)})
    p = run(tasks, "check")
    lines = p.stdout.splitlines()
    check(f"{name}: errors first, the warning after, then tasks_dir=, exit 1",
          p.returncode == 1 and len(lines) == 3 and lines[0].startswith("rule 7: 1-card-1.md")
          and lines[1] == f"warning: 2-card-2.md: 12 steps (more than 10): {SIZE_ADVICE}"
          and lines[2].startswith("tasks_dir="), (p.returncode, p.stdout))


def size_warnings_name_a_card_over_ten_steps_check_keeps_no_error_for_it(td: Path):
    name = "size_warnings_name_a_card_over_ten_steps_check_keeps_no_error_for_it"
    tasks = mk_stack(td, {1: n_steps(12), 2: n_steps(10)})
    stack = tcm.Stack(tasks)
    check(f"{name}: check() has no error for a card of 12 steps", stack.check() == [], stack.check())
    check(f"{name}: size_warnings() names the one card with its count",
          stack.size_warnings() == [f"warning: 1-card-1.md: 12 steps (more than 10): {SIZE_ADVICE}"], stack.size_warnings())


def a_card_of_93_steps_never_makes_a_write_or_check_refuse(td: Path):
    name = "a_card_of_93_steps_never_makes_a_write_or_check_refuse"
    tasks = mk_stack(td, {1: n_steps(93), 2: "x"})
    cmds = (("check",), ("set", "1", "--next", "n"), ("set", "1", "--details", "d", "--replace-details"),
            ("step", "1", "tick", "50"), ("step", "1", "untick", "50"), ("step", "1", "add", "More"),
            ("log", "1", "note"), ("set", "2", "--next", "other"), ("done", "1"))
    for args in cmds:
        p = run(tasks, *args)
        check(f"{name}: `{' '.join(args)}` exits 0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))


def lint_reports_no_task_card_problem_for_a_card_over_ten_steps(td: Path):
    name = "lint_reports_no_task_card_problem_for_a_card_over_ten_steps"
    proj = td / "proj"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps({"vault_root": str(proj), "wiki_topic": "llm-wiki"}),
                                                       encoding="utf-8")
    mk_stack(proj / "llm-wiki", {1: n_steps(12), 2: "x"})
    entry = proj / "llm-wiki" / "wiki" / "project" / "decisions" / "decide-the-stack.md"
    entry.parent.mkdir(parents=True)
    entry.write_text('---\ntitle: "Decide the stack"\ndate: 2026-10-11\ntier: self\nconfidence: high\n---\n\nA decision.\n',
                     encoding="utf-8")
    p = run_lint("--vault", str(proj), "--strict")
    check(f"{name}: zero task-card problems, the eight-rules line, no steps warning",
          "**Task cards (`tasks/`)**: 0" in p.stdout and "_None — the eight task rules hold._" in p.stdout
          and "12 steps" not in p.stdout, (p.returncode, p.stdout[-600:], p.stderr[-300:]))


STEPS_TESTS = [
    set_refuses_details_text_with_a_steps_heading_line_leaving_the_card_untouched,
    set_refuses_details_text_with_a_log_heading_line_pointing_to_the_log_command,
    done_details_with_a_steps_heading_line_is_refused_leaving_the_card_not_done,
    add_with_a_log_heading_line_in_details_leaves_the_stack_byte_identical,
    replace_details_keeps_the_steps_list_under_a_noted_or_markdown_heading,
    log_appends_under_a_noted_or_markdown_log_heading_keeping_one_log_section,
    heading_of_reads_a_heading_line_by_its_start_in_bold_or_markdown_form,
    details_text_with_no_heading_line_is_accepted_whatever_it_holds_mid_line,
    details_refusal_message_cuts_a_long_heading_line_at_80_characters,
    details_refusal_message_keeps_a_heading_line_of_exactly_80_characters,
    tick_note_logs_the_label_as_written_on_the_card_not_as_typed,
    check_exits_1_naming_rule_7_for_a_card_with_two_steps_or_two_log_headings,
    check_prints_the_seven_rules_ok_line_for_hand_edited_steps_with_no_second_section,
    lint_fails_strict_on_a_rule_7_breach_where_a_clean_stack_reports_none,
    save_refuses_a_write_that_adds_a_second_steps_or_log_heading_naming_rule_7,
    a_rule_7_breach_already_on_a_card_does_not_block_an_unrelated_write,
    add_details_with_a_heading_line_does_not_point_to_the_card_it_never_wrote,
    tick_sets_only_the_named_box_printing_the_line_with_updated_today,
    tick_with_a_note_adds_one_dated_log_line_creating_the_log_when_the_card_has_none,
    untick_restores_the_box_that_tick_set,
    tick_matches_a_label_written_dotted_letter_suffixed_or_indented_in_any_case,
    tick_refuses_an_unknown_empty_or_unlabelled_target_listing_the_labels_on_the_card,
    tick_refuses_a_label_on_two_lines_naming_both_lines,
    step_refuses_an_unknown_card_or_two_steps_or_log_headings_naming_check,
    step_refuses_a_label_with_tick_a_note_with_untick_or_an_empty_note,
    tick_on_an_already_ticked_step_exits_0_saying_so_writing_nothing,
    tick_with_a_note_on_an_unchanged_step_is_refused_saying_it_is_already_so,
    tick_changes_one_box_on_a_12_step_card_or_a_93_shaped_card_leaving_the_phase_line_untouched,
    steps_reads_the_single_box_lines_of_the_first_steps_section_with_their_labels,
    add_puts_the_new_step_right_after_the_last_box_line_continuing_the_cards_label_scheme,
    add_creates_a_steps_section_above_the_log_or_at_the_end_when_the_card_has_none,
    add_puts_the_new_step_after_the_continuation_lines_of_the_last_box_line,
    add_under_a_steps_heading_with_no_box_line_inserts_one_blank_line_between,
    add_to_a_markdown_steps_heading_adds_a_fifth_box_in_that_section_keeping_one_heading,
    add_past_ten_steps_writes_the_line_then_warns_with_the_count,
    add_to_a_93_shaped_card_adds_only_the_one_line_after_the_last_box,
    step_add_refuses_a_bad_title_label_or_note_writing_nothing,
    step_add_refuses_an_unknown_card_or_a_card_with_two_steps_or_log_headings,
    next_label_continues_the_highest_number_with_the_last_prefix_or_gives_1,
    show_puts_steps_done_over_total_after_status_in_both_tables_not_counting_a_phase_line,
    show_names_the_first_open_step_on_the_now_line_or_says_all_ticked_or_adds_nothing,
    a_markdown_steps_card_shows_its_list_counted_with_the_added_step,
    check_lists_each_card_over_ten_steps_as_a_warning_after_the_ok_line_exit_0,
    check_prints_a_rule_7_error_before_a_size_warning_exit_1,
    size_warnings_name_a_card_over_ten_steps_check_keeps_no_error_for_it,
    a_card_of_93_steps_never_makes_a_write_or_check_refuse,
    lint_reports_no_task_card_problem_for_a_card_over_ten_steps,
]

with tempfile.TemporaryDirectory() as tmp_steps:
    for i, fn in enumerate(STEPS_TESTS):
        try:
            fn(Path(tmp_steps) / f"t{i}")
        except Exception as e:  # a raising test is one FAIL line, not a crashed script
            check(f"{fn.__name__}: raised {e!r}", False)

# --- parts (task #270): `part_of` on a part card names its bigger card; rule 8; the Parts column; the two-level NOW
# line; `show <N>` listing. Each check is a top-level function run by the second driver below. Cards that must hold a
# link are written as raw YAML text (`put_card` and `mk_stack` read only title, owner, list and status, and would write
# no link at all, so every check over them would pass for nothing).
def raw_card(tasks: Path, n: int, *, title: str | None = None, part_line: str | None = None, list_: str = "current",
             status: str = "ready", owner: str = "main", body: str = "") -> Path:
    """One card as raw front matter in Card.text() order; `part_line` is written as is (`part_of: 3`) after `links:`."""
    lines = ["---", f"id: {n}", f"title: {title or f'Card {n}'}", f"owner: {owner}", f"list: {list_}", f"status: {status}",
             "next:", "waiting_on:", "priority:", "tags: []", "created: '2026-10-10'", "updated: '2026-10-10'",
             "links: []"]
    if part_line is not None:
        lines.append(part_line)
    text = "\n".join(lines + ["---"]) + "\n" + (f"\n{body}\n" if body else "")
    p = tasks / f"{n}-card-{n}.md"
    p.write_text(text, encoding="utf-8", newline="\n")  # LF as the script writes it, never Windows' CRLF
    return p


def linked_stack(base: Path, specs: dict) -> Path:
    """A scratch stack from {id: raw_card keywords}; ORDER.md lists the current cards with their real titles (save
    rewrites ORDER.md from the cards, so a stand-in title would make its bytes change for the wrong reason)."""
    tasks = base / "wiki" / "tasks"
    tasks.mkdir(parents=True)
    current = []
    for n, kw in specs.items():
        raw_card(tasks, n, **kw)
        if kw.get("list_", "current") == "current":
            current.append(n)
    (tasks / "ORDER.md").write_text("<!-- next-id: 100 -->\n" + "".join(f"- {n} {specs[n].get('title') or f'Card {n}'}\n"
                                                                         for n in current), encoding="utf-8",
                                    newline="\n")  # LF as the script writes it: a byte comparison would see CRLF as a change
    return tasks


UNLINKED = {3: {"title": "Deploy"}, 4: {"title": "Release"}, 5: {"title": "Part five"}, 12: {"title": "Other work"}}
LINKED_5 = {**UNLINKED, 5: {"title": "Part five", "part_line": "part_of: 3"}}


def the_raw_card_helper_writes_a_part_of_line_the_script_reads_as_an_int(td: Path):
    name = "the_raw_card_helper_writes_a_part_of_line_the_script_reads_as_an_int"
    tasks = linked_stack(td, LINKED_5)
    text = card(tasks, 5)[2].read_text(encoding="utf-8")
    check(f"{name}: the card file holds a `part_of: 3` line after `links:`", "links: []\npart_of: 3\n---" in text, text)
    loaded = tcm.Stack(tasks).by_id()[5].fields.get("part_of")
    check(f"{name}: the module loads it as the int 3", loaded == 3 and type(loaded) is int, loaded)
    check(f"{name}: the cards without a link hold no such line", "part_of" not in card(tasks, 4)[2].read_text(encoding="utf-8"))
    shown = run(tasks, "show", "5")
    check(f"{name}: the script's `show 5` reads and prints it", shown.returncode == 0 and "part_of: 3" in shown.stdout.splitlines(),
          (shown.returncode, shown.stdout))


def set_part_of_writes_an_int_link_after_links_printing_the_updated_line(td: Path):
    name = "set_part_of_writes_an_int_link_after_links_printing_the_updated_line"
    tasks = linked_stack(td, UNLINKED)
    p = run(tasks, "set", "5", "--part-of", "3")
    lines = p.stdout.splitlines()
    check(f"{name}: exit 0, the updated line first, then tasks_dir=",
          p.returncode == 0 and lines[:1] and lines[0].startswith("updated #5 | Part five |")
          and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))
    fm, _, path = card(tasks, 5)
    check(f"{name}: part_of is the int 3 in the parsed front matter", type(fm.get("part_of")) is int and fm["part_of"] == 3, fm)
    check(f"{name}: the file text holds `part_of: 3` right after the links line",
          "links: []\npart_of: 3\n---" in path.read_text(encoding="utf-8"), path.read_text(encoding="utf-8"))


def show_prints_the_part_of_line_of_a_linked_card(td: Path):
    name = "show_prints_the_part_of_line_of_a_linked_card"
    tasks = linked_stack(td, UNLINKED)
    run(tasks, "set", "5", "--part-of", "3")
    p = run(tasks, "show", "5")
    check(f"{name}: `show 5` prints the part_of line", p.returncode == 0 and "part_of: 3" in p.stdout.splitlines(),
          (p.returncode, p.stdout))


def set_part_of_relinks_a_linked_card_to_another_card(td: Path):
    name = "set_part_of_relinks_a_linked_card_to_another_card"
    tasks = linked_stack(td, LINKED_5)
    p = run(tasks, "set", "5", "--part-of", "4")
    text = card(tasks, 5)[2].read_text(encoding="utf-8")
    check(f"{name}: exit 0, part_of 4 once, no 3 left", p.returncode == 0 and card(tasks, 5)[0].get("part_of") == 4
          and text.count("part_of") == 1 and "part_of: 3" not in text, (p.returncode, p.stderr, text))


def set_part_of_empty_removes_the_part_of_line_from_the_card_file(td: Path):
    name = "set_part_of_empty_removes_the_part_of_line_from_the_card_file"
    tasks = linked_stack(td, LINKED_5)
    p = run(tasks, "set", "5", "--part-of", "")
    text = card(tasks, 5)[2].read_text(encoding="utf-8")
    check(f"{name}: exit 0, the file text holds no `part_of` at all", p.returncode == 0 and "part_of" not in text,
          (p.returncode, p.stderr, text))


def add_part_of_creates_the_card_with_the_link(td: Path):
    name = "add_part_of_creates_the_card_with_the_link"
    tasks = linked_stack(td, UNLINKED)
    p = run(tasks, "add", "A new part", "--part-of", "3")
    check(f"{name}: exit 0, card 100 holds part_of 3 as an int",
          p.returncode == 0 and type(card(tasks, 100)[0].get("part_of")) is int and card(tasks, 100)[0]["part_of"] == 3,
          (p.returncode, p.stderr))


def add_part_of_empty_creates_a_card_with_no_part_of_line(td: Path):
    name = "add_part_of_empty_creates_a_card_with_no_part_of_line"
    tasks = linked_stack(td, UNLINKED)
    p = run(tasks, "add", "A new card", "--part-of", "")
    check(f"{name}: exit 0, card 100 written, its file text holds no `part_of`",
          p.returncode == 0 and "part_of" not in card(tasks, 100)[2].read_text(encoding="utf-8"), (p.returncode, p.stderr))


def set_part_of_with_a_hash_form_is_refused_naming_digits_only_leaving_the_stack_unchanged(td: Path):
    name = "set_part_of_with_a_hash_form_is_refused_naming_digits_only_leaving_the_stack_unchanged"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    p = run(tasks, "set", "5", "--part-of", "#3")
    check(f"{name}: the script's own refusal (exit 2), `digits only` and `--part-of` in the message, nothing written",
          refused(p) and "digits only" in p.stderr and "--part-of" in p.stderr and snapshot(tasks) == before,
          (p.returncode, p.stderr))


def add_part_of_with_a_hash_form_is_refused_writing_no_card_file(td: Path):
    name = "add_part_of_with_a_hash_form_is_refused_writing_no_card_file"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    files = sorted(x.name for x in tasks.glob("*.md"))
    p = run(tasks, "add", "A new part", "--part-of", "#3")
    check(f"{name}: refused with `digits only` and `--part-of`, no card file, ORDER.md and next-id unchanged",
          refused(p) and "digits only" in p.stderr and "--part-of" in p.stderr and snapshot(tasks) == before
          and sorted(x.name for x in tasks.glob("*.md")) == files, (p.returncode, p.stderr))


def edits_that_set_no_link_add_no_part_of_line_to_an_unlinked_card(td: Path):
    name = "edits_that_set_no_link_add_no_part_of_line_to_an_unlinked_card"
    tasks = linked_stack(td, UNLINKED)
    for args in (("--next", "x"), ("--priority", "P1")):
        p = run(tasks, "set", "12", *args)
        check(f"{name}: `set 12 {args[0]}` exits 0 and leaves no `part_of` in the file",
              p.returncode == 0 and "part_of" not in card(tasks, 12)[2].read_text(encoding="utf-8"), (p.returncode, p.stderr))


def a_link_then_a_clear_leaves_the_card_equal_to_its_start(td: Path):
    name = "a_link_then_a_clear_leaves_the_card_equal_to_its_start"
    tasks = linked_stack(td, UNLINKED)
    start_fields, start_body = fields_of(tasks, 5), body_of(tasks, 5)
    p = run(tasks, "set", "5", "--part-of", "3")
    check(f"{name}: the link was made first", p.returncode == 0 and fields_of(tasks, 5).get("part_of") == 3,
          (p.returncode, p.stderr))
    p = run(tasks, "set", "5", "--part-of", "")
    check(f"{name}: after the clear the fields (updated apart) and the body are the start's",
          p.returncode == 0 and fields_of(tasks, 5) == start_fields and body_of(tasks, 5) == start_body,
          (p.returncode, p.stderr, fields_of(tasks, 5)))


def a_link_a_relink_or_a_clear_leaves_order_md_bytes_unchanged(td: Path):
    name = "a_link_a_relink_or_a_clear_leaves_order_md_bytes_unchanged"
    tasks = linked_stack(td, UNLINKED)
    start = (tasks / "ORDER.md").read_bytes()
    for value, want in (("3", 3), ("4", 4), ("", None)):
        p = run(tasks, "set", "5", "--part-of", value)
        check(f"{name}: `--part-of {value!r}` exits 0, card 5 holds part_of {want!r} and ORDER.md is the same bytes",
              p.returncode == 0 and card(tasks, 5)[0].get("part_of") == want
              and (tasks / "ORDER.md").read_bytes() == start, (p.returncode, p.stderr))


def done_on_a_bigger_card_with_an_open_part_prints_the_old_line_touching_no_other_file(td: Path):
    name = "done_on_a_bigger_card_with_an_open_part_prints_the_old_line_touching_no_other_file"
    tasks = linked_stack(td, LINKED_5)
    others = {k: v for k, v in snapshot(tasks).items() if not k.startswith("3-")}
    p = run(tasks, "done", "3")
    lines = p.stdout.splitlines()
    check(f"{name}: exit 0 and exactly the line `done` printed before this change, then tasks_dir=",
          p.returncode == 0 and len(lines) == 2
          and lines[0] == "updated #3 | Deploy | done | remove? (your call) | owner: main, list: current"
          and lines[1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))
    check(f"{name}: the part's file, its link, ORDER.md and the other cards are as they were",
          {k: v for k, v in snapshot(tasks).items() if not k.startswith("3-")} == others, snapshot(tasks))


# --- step 2: rule 8
RULE_8_WORDS = "must name another card that is not itself a part"


def refused_by_rule_8(p: subprocess.CompletedProcess, file_name: str, value: str) -> bool:
    """The script's own refusal, with rule 8's message for this file and this value (as the message writes it)."""
    return refused(p) and f"rule 8: {file_name}: part_of {value} {RULE_8_WORDS}" in p.stderr


def lint_project(base: Path, specs: dict) -> Path:
    """A scratch project the lint can read: a wiki-config.json, an entry page and the stack under llm-wiki/wiki/tasks."""
    proj = base / "proj"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps({"vault_root": str(proj), "wiki_topic": "llm-wiki"}),
                                                       encoding="utf-8")
    linked_stack(proj / "llm-wiki", specs)
    entry = proj / "llm-wiki" / "wiki" / "project" / "decisions" / "decide-the-stack.md"
    entry.parent.mkdir(parents=True)
    entry.write_text('---\ntitle: "Decide the stack"\ndate: 2026-10-11\ntier: self\nconfidence: high\n---\n\nA decision.\n',
                     encoding="utf-8")
    return proj


VALID_LINKS = {3: {"title": "Deploy"}, 5: {"title": "Part five", "part_line": "part_of: 3"},
               6: {"title": "Part six", "part_line": "part_of: 3"}}


def set_part_of_naming_no_card_is_refused_by_rule_8_leaving_the_stack_unchanged(td: Path):
    name = "set_part_of_naming_no_card_is_refused_by_rule_8_leaving_the_stack_unchanged"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    p = run(tasks, "set", "5", "--part-of", "99")
    check(f"{name}: refused naming rule 8 on 5's file, nothing written",
          refused_by_rule_8(p, "5-card-5.md", "99") and snapshot(tasks) == before, (p.returncode, p.stderr))


def set_part_of_naming_the_card_itself_is_refused_by_rule_8_leaving_the_stack_unchanged(td: Path):
    name = "set_part_of_naming_the_card_itself_is_refused_by_rule_8_leaving_the_stack_unchanged"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    p = run(tasks, "set", "5", "--part-of", "5")
    check(f"{name}: refused naming rule 8 on 5's file, nothing written",
          refused_by_rule_8(p, "5-card-5.md", "5") and snapshot(tasks) == before, (p.returncode, p.stderr))


def set_part_of_on_a_card_whose_bigger_card_is_a_part_is_refused_naming_the_card_being_linked(td: Path):
    name = "set_part_of_on_a_card_whose_bigger_card_is_a_part_is_refused_naming_the_card_being_linked"
    tasks = linked_stack(td, {**LINKED_5, 6: {"title": "Part six"}})
    before = snapshot(tasks)
    p = run(tasks, "set", "6", "--part-of", "5")
    check(f"{name}: refused naming rule 8 on 6's file only, nothing written",
          refused_by_rule_8(p, "6-card-6.md", "5") and "5-card-5.md" not in p.stderr and snapshot(tasks) == before,
          (p.returncode, p.stderr))


def set_part_of_making_a_bigger_card_a_part_is_refused_naming_the_part_already_linked_to_it(td: Path):
    name = "set_part_of_making_a_bigger_card_a_part_is_refused_naming_the_part_already_linked_to_it"
    tasks = linked_stack(td, LINKED_5)
    before = snapshot(tasks)
    p = run(tasks, "set", "3", "--part-of", "4")
    check(f"{name}: refused naming rule 8 on 5's file (the part already linked), not on 3's, nothing written",
          refused_by_rule_8(p, "5-card-5.md", "3") and "3-card-3.md" not in p.stderr and snapshot(tasks) == before,
          (p.returncode, p.stderr))


def add_part_of_naming_no_card_is_refused_by_rule_8_writing_no_card_file(td: Path):
    name = "add_part_of_naming_no_card_is_refused_by_rule_8_writing_no_card_file"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    files = sorted(x.name for x in tasks.glob("*.md"))
    p = run(tasks, "add", "A new part", "--part-of", "99")
    check(f"{name}: refused naming rule 8, no card file, ORDER.md and next-id unchanged",
          refused_by_rule_8(p, "100-a-new-part.md", "99") and snapshot(tasks) == before
          and sorted(x.name for x in tasks.glob("*.md")) == files, (p.returncode, p.stderr))


def set_part_of_naming_an_existing_card_exits_0_also_for_a_done_or_backlog_bigger_card(td: Path):
    name = "set_part_of_naming_an_existing_card_exits_0_also_for_a_done_or_backlog_bigger_card"
    tasks = linked_stack(td, {**UNLINKED, 7: {"title": "Removed", "list_": "done"}, 8: {"title": "Later", "list_": "backlog"}})
    for n, bigger in ((5, "3"), (12, "7"), (4, "8")):
        p = run(tasks, "set", str(n), "--part-of", bigger)
        check(f"{name}: #{n} part of #{bigger} exits 0 and is written",
              p.returncode == 0 and card(tasks, n)[0].get("part_of") == int(bigger), (p.returncode, p.stderr))


def check_on_a_stack_of_valid_links_prints_the_eight_rules_ok_line_exit_0(td: Path):
    name = "check_on_a_stack_of_valid_links_prints_the_eight_rules_ok_line_exit_0"
    tasks = linked_stack(td, VALID_LINKS)
    p = run(tasks, "check")
    check(f"{name}: exit 0 and the eight-rules line with the card count",
          p.returncode == 0 and p.stdout.splitlines()[:1] == ["ok: the eight task rules hold (3 cards checked)"],
          (p.returncode, p.stdout, p.stderr))


def lint_on_a_stack_of_valid_links_reports_no_problem_under_the_eight_rules_line(td: Path):
    name = "lint_on_a_stack_of_valid_links_reports_no_problem_under_the_eight_rules_line"
    proj = lint_project(td, VALID_LINKS)
    p = run_lint("--vault", str(proj), "--strict")
    check(f"{name}: zero task-card problems and the eight-rules line",
          "**Task cards (`tasks/`)**: 0" in p.stdout and "_None — the eight task rules hold._" in p.stdout,
          (p.returncode, p.stdout[-600:], p.stderr[-300:]))


def a_bigger_card_with_12_parts_prints_no_warning_of_any_kind_about_parts(td: Path):
    name = "a_bigger_card_with_12_parts_prints_no_warning_of_any_kind_about_parts"
    specs = {3: {"title": "Deploy"}, **{n: {"title": f"Part {n}", "part_line": "part_of: 3"} for n in range(10, 22)}}
    tasks = linked_stack(td, specs)
    p = run(tasks, "check")
    lines = p.stdout.splitlines()
    check(f"{name}: exit 0, stdout is the ok line and tasks_dir= only, stderr empty, nothing about parts",
          p.returncode == 0 and len(lines) == 2 and lines[0].startswith("ok: ") and lines[1].startswith("tasks_dir=")
          and p.stderr == "" and "part" not in p.stdout.lower(), (p.returncode, p.stdout, p.stderr))


def check_exits_1_naming_rule_8_for_a_hand_written_non_number_link(td: Path):
    name = "check_exits_1_naming_rule_8_for_a_hand_written_non_number_link"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 5: {"part_line": 'part_of: "3"'}, 6: {"part_line": "part_of:"},
                              7: {"part_line": "part_of: true"}, 8: {"part_line": "part_of: #3"}})
    p = run(tasks, "check")
    want = {"5-card-5.md": "'3'", "6-card-6.md": "None", "7-card-7.md": "True", "8-card-8.md": "None"}
    check(f"{name}: exit 1, each card named by file with its own value",
          p.returncode == 1 and all(f"rule 8: {f}: part_of {v} {RULE_8_WORDS}" in p.stdout for f, v in want.items()),
          (p.returncode, p.stdout))


def check_exits_1_naming_rule_8_for_a_hand_written_link_to_no_card_or_to_itself(td: Path):
    name = "check_exits_1_naming_rule_8_for_a_hand_written_link_to_no_card_or_to_itself"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 5: {"part_line": "part_of: 99"}, 6: {"part_line": "part_of: 6"}})
    p = run(tasks, "check")
    check(f"{name}: exit 1, the two cards named by file with their own value",
          p.returncode == 1 and f"rule 8: 5-card-5.md: part_of 99 {RULE_8_WORDS}" in p.stdout
          and f"rule 8: 6-card-6.md: part_of 6 {RULE_8_WORDS}" in p.stdout and "3-card-3.md" not in p.stdout,
          (p.returncode, p.stdout))


def check_exits_1_naming_rule_8_for_the_flagged_card_of_a_hand_written_chain(td: Path):
    name = "check_exits_1_naming_rule_8_for_the_flagged_card_of_a_hand_written_chain"
    tasks = linked_stack(td, {2: {"title": "Top"}, 3: {"part_line": "part_of: 2"}, 5: {"part_line": "part_of: 3"}})
    p = run(tasks, "check")
    check(f"{name}: exit 1, only 5 (whose bigger card is itself a part) is named",
          p.returncode == 1 and f"rule 8: 5-card-5.md: part_of 3 {RULE_8_WORDS}" in p.stdout
          and "3-card-3.md" not in p.stdout and "2-card-2.md" not in p.stdout, (p.returncode, p.stdout))


def lint_strict_exits_1_listing_each_hand_written_rule_8_breach(td: Path):
    name = "lint_strict_exits_1_listing_each_hand_written_rule_8_breach"
    proj = lint_project(td, {2: {"title": "Top"}, 4: {"part_line": "part_of: 2"}, 5: {"part_line": "part_of: 4"},
                             6: {"part_line": 'part_of: "2"'}, 7: {"part_line": "part_of: 99"}})
    p = run_lint("--vault", str(proj), "--strict")
    check(f"{name}: exit 1, the chain's flagged card, the non-number and the dangling link listed, the valid middle card not",
          p.returncode == 1 and all(f"rule 8: {f}: part_of {v} {RULE_8_WORDS}" in p.stdout
                                    for f, v in (("5-card-5.md", "4"), ("6-card-6.md", "'2'"), ("7-card-7.md", "99"))
                                    ) and "rule 8: 4-card-4.md" not in p.stdout, (p.returncode, p.stdout[-800:]))


def a_rule_8_breach_already_on_disk_does_not_block_an_unrelated_write(td: Path):
    name = "a_rule_8_breach_already_on_disk_does_not_block_an_unrelated_write"
    tasks = linked_stack(td, {1: {"part_line": "part_of: 99"}, 12: {"title": "Other work"}})
    p = run(tasks, "set", "12", "--next", "x")
    check(f"{name}: the write exits 0 and is made", p.returncode == 0 and card(tasks, 12)[0]["next"] == "x",
          (p.returncode, p.stderr))
    p = run(tasks, "check")
    check(f"{name}: check still lists the bad link", p.returncode == 1 and "rule 8: 1-card-1.md: part_of 99" in p.stdout,
          (p.returncode, p.stdout))


def check_returns_the_same_strings_across_an_unrelated_field_edit(td: Path):
    name = "check_returns_the_same_strings_across_an_unrelated_field_edit"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 5: {"part_line": "part_of: 3"}, 6: {"part_line": "part_of: 5"},
                              7: {"part_line": "part_of: 99"}})
    before = tcm.Stack(tasks).check()
    check(f"{name}: the stack holds two rule 8 errors to begin with", sum(e.startswith("rule 8") for e in before) == 2, before)
    for args in (("5", "--next", "y"), ("3", "--status", "doing"), ("3", "--task", "Deploy it")):
        p = run(tasks, "set", *args)
        check(f"{name}: `set {' '.join(args)}` exits 0 and check() returns the same strings",
              p.returncode == 0 and tcm.Stack(tasks).check() == before, (p.returncode, p.stderr, tcm.Stack(tasks).check()))


def save_refuses_a_field_change_adding_a_bad_link_naming_rule_8(td: Path):
    name = "save_refuses_a_field_change_adding_a_bad_link_naming_rule_8"
    tasks = linked_stack(td, UNLINKED)
    stack = tcm.Stack(tasks)
    before = stack.check()
    c = stack.find(5)
    c.fields["part_of"] = 99
    stack.touch(c, "2026-12-02")
    snap = snapshot(tasks)
    try:
        stack.save(before)
        raised = None
    except tcm.UserError as e:
        raised = str(e)
    check(f"{name}: UserError naming rule 8 on 5's file, nothing written",
          raised is not None and f"rule 8: 5-card-5.md: part_of 99 {RULE_8_WORDS}" in raised and snapshot(tasks) == snap,
          raised)


def parent_of_names_the_bigger_card_only_for_an_effective_link(td: Path):
    name = "parent_of_names_the_bigger_card_only_for_an_effective_link"

    def mk(n: int, **f) -> tcm.Card:
        return tcm.Card(td / f"{n}.md", {"id": n, **f}, "")
    cards = {1: mk(1), 2: mk(2, part_of=1), 3: mk(3, part_of=1), 4: mk(4, part_of=2), 5: mk(5, part_of=5),
             6: mk(6, part_of=99), 7: mk(7, part_of="1"), 8: mk(8, part_of=None), 9: mk(9, part_of=True),
             10: mk(10, part_of=8)}
    got = {n: tcm.parent_of(c, cards) for n, c in cards.items()}
    want = {1: None, 2: 1, 3: 1, 4: None, 5: None, 6: None, 7: None, 8: None, 9: None, 10: None}
    check(f"{name}: no key, a plain bigger card, a part as bigger card, self, a missing card, a string, a blank, "
          "True and a blank bigger card", got == want, got)


# --- step 3: the Parts column
def parts_cells(stdout: str) -> dict:
    """{card number: its row's cells} over both tables of `show`."""
    return {int(cs[0]): cs for ln in stdout.splitlines() if ln.startswith("| ") and (cs := cells(ln))[0].isdigit()}


def show_has_a_parts_column_in_both_tables_with_a_count_on_the_bigger_card_of_number_on_each_part(td: Path):
    name = "show_has_a_parts_column_in_both_tables_with_a_count_on_the_bigger_card_of_number_on_each_part"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 5: {"part_line": "part_of: 3", "status": "done"},
                              6: {"part_line": "part_of: 3"}, 7: {"part_line": "part_of: 3", "list_": "backlog"},
                              12: {"title": "Other work"}})
    p = run(tasks, "show")
    head = "| # | Task | Owner | Status | Steps | Parts | P | Next / waiting on |"
    sep = "|---|---|---|---|---|---|---|---|"
    check(f"{name}: both tables carry `Parts` after `Steps` with eight separator cells",
          p.returncode == 0 and p.stdout.count(head) == 2 and p.stdout.count(sep) == 2, (p.returncode, p.stdout, p.stderr))
    rows = parts_cells(p.stdout)
    got = {n: rows[n][5] for n in rows}
    check(f"{name}: 1/3 on the bigger card, `of #3` on each part (the backlog one too), empty on an unlinked card",
          got == {3: "1/3", 5: "of #3", 6: "of #3", 7: "of #3", 12: ""}, got)
    check(f"{name}: the cells around Parts are where they were",
          rows[6] == ["6", "Card 6", "main", "ready", "", "of #3", "", ""], rows[6])


def a_part_counts_as_done_by_its_status_or_its_list_in_any_list(td: Path):
    name = "a_part_counts_as_done_by_its_status_or_its_list_in_any_list"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 4: {"part_line": "part_of: 3", "status": "done"},
                              5: {"part_line": "part_of: 3", "list_": "done"},
                              6: {"part_line": "part_of: 3", "list_": "backlog", "status": "done"},
                              7: {"part_line": "part_of: 3", "list_": "backlog"}, 8: {"part_line": "part_of: 3"}})
    p = run(tasks, "show")
    rows = parts_cells(p.stdout)
    check(f"{name}: status done, list done and a done backlog card count, two open ones do not: 3/5",
          p.returncode == 0 and rows[3][5] == "3/5", (p.returncode, rows.get(3), p.stderr))


def show_tag_filters_the_rows_but_never_the_parts_counts(td: Path):
    name = "show_tag_filters_the_rows_but_never_the_parts_counts"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 5: {"part_line": "part_of: 3"}, 6: {"part_line": "part_of: 3"}})
    for args in (("3", "--tags", "pilot"), ("5", "--tags", "pilot"), ("5", "--status", "done")):
        run(tasks, "set", *args)
    p = run(tasks, "show", "--tag", "pilot")
    rows = parts_cells(p.stdout)
    check(f"{name}: only the tagged rows show, the bigger card still counts the untagged part: 1/2 and `of #3`",
          p.returncode == 0 and sorted(rows) == [3, 5] and rows[3][5] == "1/2" and rows[5][5] == "of #3",
          (p.returncode, p.stdout, p.stderr))


def a_dangling_blank_or_flagged_link_leaves_the_parts_cell_empty_the_valid_middle_card_keeps_its_link(td: Path):
    name = "a_dangling_blank_or_flagged_link_leaves_the_parts_cell_empty_the_valid_middle_card_keeps_its_link"
    tasks = linked_stack(td, {2: {"title": "Top"}, 3: {"part_line": "part_of: 2"}, 5: {"part_line": "part_of: 3"},
                              6: {"part_line": "part_of: 99"}, 7: {"part_line": "part_of:"}})
    p = run(tasks, "show")
    rows = parts_cells(p.stdout)
    check(f"{name}: show exits 0 and the dangling, blank and flagged cards have an empty Parts cell",
          p.returncode == 0 and [rows[n][5] for n in (5, 6, 7)] == ["", "", ""], (p.returncode, p.stdout, p.stderr))
    check(f"{name}: the valid middle card shows `of #2` and card 2 counts it: 0/1",
          rows[3][5] == "of #2" and rows[2][5] == "0/1", (rows[3], rows[2]))


def part_index_lists_the_order_md_parts_in_order_then_the_rest_by_number_with_their_progress(td: Path):
    name = "part_index_lists_the_order_md_parts_in_order_then_the_rest_by_number_with_their_progress"
    tasks = linked_stack(td, {3: {"title": "Deploy"}, 7: {"part_line": "part_of: 3"},
                              5: {"part_line": "part_of: 3", "status": "done"}, 9: {"part_line": "part_of: 3"},
                              4: {"part_line": "part_of: 3", "list_": "backlog"},
                              6: {"part_line": "part_of: 3", "list_": "done"}, 12: {"part_line": "part_of: 99"}})
    index = tcm.Stack(tasks).part_index()
    got = {k: [c.id for c in v] for k, v in index.items()}
    check(f"{name}: one entry, the ORDER.md parts in ORDER.md order, then the backlog and removed ones by number",
          got == {3: [7, 5, 9, 4, 6]}, got)
    check(f"{name}: two of the five are done (a status done and a list done)", tcm.parts_progress(index[3]) == (2, 5),
          tcm.parts_progress(index[3]))


# --- step 4: the NOW line, two levels
STEPS_4 = "**Steps**\n- [x] A1. one\n- [x] A2. two\n- [ ] A3. three\n- [ ] A4. four"


def now_line(stdout: str):
    return next((ln for ln in stdout.splitlines() if ln.startswith("NOW: ")), None)


def now_names_the_bigger_card_with_parts_done_over_total_then_the_current_part_with_its_step(td: Path):
    name = "now_names_the_bigger_card_with_parts_done_over_total_then_the_current_part_with_its_step"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing"},
                              5: {"title": "Part five", "part_line": "part_of: 9", "status": "done"},
                              6: {"title": "Part six", "part_line": "part_of: 9", "body": STEPS_4},
                              7: {"title": "Part seven", "part_line": "part_of: 9"}})
    p = run(tasks, "show")
    want = ("NOW: #9 Deploy (doing, owner main) - parts 1/3 -> #6 Part six (ready, owner main) - step 3 of 4: A3. three")
    check(f"{name}: the bigger card, parts 1/3, then the first open part with its step tail",
          p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def now_names_the_first_open_part_in_order_md_order_not_the_lowest_or_the_last_number(td: Path):
    name = "now_names_the_first_open_part_in_order_md_order_not_the_lowest_or_the_last_number"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing"},
                              8: {"title": "Part eight", "part_line": "part_of: 9", "status": "done"},
                              7: {"title": "Part seven", "part_line": "part_of: 9"},
                              5: {"title": "Part five", "part_line": "part_of: 9"},
                              6: {"title": "Part six", "part_line": "part_of: 9"}})
    p = run(tasks, "show")
    want = "NOW: #9 Deploy (doing, owner main) - parts 1/4 -> #7 Part seven (ready, owner main)"
    check(f"{name}: ORDER.md has 8 (done), 7, 5, 6: the arrow names #7, with no step tail for a part with no steps",
          p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def now_on_a_part_opens_with_its_bigger_card_whatever_that_cards_list_or_status(td: Path):
    name = "now_on_a_part_opens_with_its_bigger_card_whatever_that_cards_list_or_status"
    for what, bigger in (("a backlog bigger card", {"list_": "backlog"}),
                         ("a removed done bigger card", {"list_": "done", "status": "done"}),
                         ("a waiting bigger card", {"status": "waiting"}), ("a doing bigger card", {"status": "doing"})):
        tasks = linked_stack(td / what.replace(" ", "-"), {6: {"title": "Part six", "part_line": "part_of: 9", "body": STEPS_4},
                                                           9: {"title": "Deploy", **bigger}, 7: {"part_line": "part_of: 9"}})
        p = run(tasks, "show")
        status = bigger.get("status", "ready")
        want = (f"NOW: #9 Deploy ({status}, owner main) - parts 0/2 -> "
                "#6 Part six (ready, owner main) - step 3 of 4: A3. three")
        check(f"{name}: {what}: the two-level line with the part as the current part",
              p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def now_with_every_part_done_says_parts_total_over_total_then_the_bigger_cards_own_step_with_no_arrow(td: Path):
    name = "now_with_every_part_done_says_parts_total_over_total_then_the_bigger_cards_own_step_with_no_arrow"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing", "body": STEPS_4},
                              5: {"part_line": "part_of: 9", "status": "done"},
                              6: {"part_line": "part_of: 9", "list_": "done"}})
    p = run(tasks, "show")
    want = "NOW: #9 Deploy (doing, owner main) - parts 2/2 - step 3 of 4: A3. three"
    check(f"{name}: parts 2/2, the bigger card's step tail, no arrow",
          p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def now_with_its_only_open_part_in_the_backlog_has_no_arrow_naming_no_backlog_part(td: Path):
    name = "now_with_its_only_open_part_in_the_backlog_has_no_arrow_naming_no_backlog_part"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing", "body": STEPS_4},
                              5: {"title": "Part five", "part_line": "part_of: 9", "status": "done"},
                              6: {"title": "Part six", "part_line": "part_of: 9", "list_": "backlog"}})
    p = run(tasks, "show")
    want = "NOW: #9 Deploy (doing, owner main) - parts 1/2 - step 3 of 4: A3. three"
    check(f"{name}: parts 1/2, the bigger card's step tail, no arrow, #6 not on the line",
          p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def now_on_a_card_with_no_link_either_way_is_todays_line_byte_for_byte_for_a_title_with_a_pipe_plus_doubled_spaces(td: Path):
    name = "now_on_a_card_with_no_link_either_way_is_todays_line_byte_for_byte_for_a_title_with_a_pipe_plus_doubled_spaces"
    tasks = linked_stack(td, {1: {"title": "A | B  C", "body": "**Steps**\n- [x] A1. one\n- [ ] A2. two"},
                              9: {"title": "Deploy"}, 5: {"title": "Part five", "part_line": "part_of: 9"}})
    p = run(tasks, "show")
    check(f"{name}: the unlinked NOW card prints its title raw with the 258 step tail",
          p.returncode == 0 and now_line(p.stdout) == "NOW: #1 A | B  C (ready, owner main) - step 2 of 2: A2. two",
          (p.returncode, now_line(p.stdout), p.stderr))


def now_on_a_dangling_blank_or_flagged_link_is_todays_line_a_valid_middle_card_still_opens_with_its_top(td: Path):
    name = "now_on_a_dangling_blank_or_flagged_link_is_todays_line_a_valid_middle_card_still_opens_with_its_top"
    for what, specs, want in (
            ("a dangling link", {6: {"part_line": "part_of: 99"}, 9: {}}, "NOW: #6 Card 6 (ready, owner main)"),
            ("a blank link", {6: {"part_line": "part_of:"}, 9: {}}, "NOW: #6 Card 6 (ready, owner main)"),
            ("the flagged card of a chain", {5: {"part_line": "part_of: 3"}, 3: {"part_line": "part_of: 2"}, 2: {"title": "Top"}},
             "NOW: #5 Card 5 (ready, owner main)"),
            ("the valid middle card of that chain", {3: {"part_line": "part_of: 2"}, 5: {"part_line": "part_of: 3"},
                                                    2: {"title": "Top"}},
             "NOW: #2 Top (ready, owner main) - parts 0/1 -> #3 Card 3 (ready, owner main)")):
        tasks = linked_stack(td / what.replace(" ", "-"), specs)
        p = run(tasks, "show")
        check(f"{name}: {what}", p.returncode == 0 and now_line(p.stdout) == want, (p.returncode, now_line(p.stdout), p.stderr))


def the_tag_filter_changes_neither_the_now_line_nor_a_count(td: Path):
    name = "the_tag_filter_changes_neither_the_now_line_nor_a_count"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing"},
                              5: {"title": "Part five", "part_line": "part_of: 9", "status": "done"},
                              6: {"title": "Part six", "part_line": "part_of: 9"}})
    run(tasks, "set", "6", "--tags", "pilot")
    p = run(tasks, "show", "--tag", "pilot")
    want = "NOW: #9 Deploy (doing, owner main) - parts 1/2 -> #6 Part six (ready, owner main)"
    check(f"{name}: with only card 6 tagged the line still opens with #9 and counts 1/2",
          p.returncode == 0 and now_line(p.stdout) == want and sorted(parts_cells(p.stdout)) == [6],
          (p.returncode, p.stdout, p.stderr))


def now_returns_the_card_listed_first_whether_it_is_the_bigger_card_or_the_part(td: Path):
    name = "now_returns_the_card_listed_first_whether_it_is_the_bigger_card_or_the_part"
    above = tcm.Stack(linked_stack(td / "above", {9: {"title": "Deploy"}, 6: {"part_line": "part_of: 9"}})).now()
    below = tcm.Stack(linked_stack(td / "below", {6: {"part_line": "part_of: 9"}, 9: {"title": "Deploy"}})).now()
    check(f"{name}: ORDER.md 9, 6 gives card 9 and ORDER.md 6, 9 gives card 6",
          above is not None and above.id == 9 and below is not None and below.id == 6, (above and above.id, below and below.id))


# --- step 5: `show <N>` lists the parts of a bigger card or the bigger card of a part
def file_lines(tasks: Path, n: int) -> list[str]:
    return card(tasks, n)[2].read_text(encoding="utf-8").rstrip().splitlines()


def show_n_on_a_bigger_card_lists_its_parts_in_order_md_order_then_by_number_after_the_card_file(td: Path):
    name = "show_n_on_a_bigger_card_lists_its_parts_in_order_md_order_then_by_number_after_the_card_file"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing"}, 7: {"title": "Part seven", "part_line": "part_of: 9"},
                              6: {"title": "Part six", "part_line": "part_of: 9", "status": "done"},
                              5: {"title": "Part five", "part_line": "part_of: 9", "list_": "backlog"},
                              4: {"title": "Part four", "part_line": "part_of: 9", "list_": "done"},
                              12: {"title": "Other work"}})
    before = snapshot(tasks)
    p = run(tasks, "show", "9")
    lines = p.stdout.splitlines()
    want = file_lines(tasks, 9) + ["", "Parts 2/4:", "- #7 Part seven (ready)", "- #6 Part six (done)",
                                   "- #4 Part four (ready)", "- #5 Part five (ready)"]
    check(f"{name}: the card file, a blank line, `Parts 2/4:` and the four parts, then tasks_dir=",
          p.returncode == 0 and lines[:-1] == want and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))
    check(f"{name}: nothing is written", snapshot(tasks) == before)


def show_n_on_a_part_prints_a_part_of_line_with_its_bigger_cards_status_after_the_card_file(td: Path):
    name = "show_n_on_a_part_prints_a_part_of_line_with_its_bigger_cards_status_after_the_card_file"
    tasks = linked_stack(td, {9: {"title": "Deploy", "status": "doing"}, 7: {"title": "Part seven", "part_line": "part_of: 9"}})
    before = snapshot(tasks)
    p = run(tasks, "show", "7")
    lines = p.stdout.splitlines()
    check(f"{name}: the card file, a blank line, `Part of: #9 Deploy (doing)`, then tasks_dir=",
          p.returncode == 0 and lines[:-1] == file_lines(tasks, 7) + ["", "Part of: #9 Deploy (doing)"]
          and lines[-1].startswith("tasks_dir="), (p.returncode, p.stdout, p.stderr))
    check(f"{name}: nothing is written", snapshot(tasks) == before)


def show_n_on_a_card_with_no_link_or_a_dangling_link_prints_the_card_file_only(td: Path):
    name = "show_n_on_a_card_with_no_link_or_a_dangling_link_prints_the_card_file_only"
    tasks = linked_stack(td, {9: {"title": "Deploy"}, 7: {"part_line": "part_of: 9"}, 12: {"title": "Other work"},
                              5: {"part_line": "part_of: 99"}, 6: {"part_line": "part_of:"}})
    for n in (12, 5, 6):
        p = run(tasks, "show", str(n))
        lines = p.stdout.splitlines()
        check(f"{name}: #{n} prints exactly its card file then tasks_dir=",
              p.returncode == 0 and lines[:-1] == file_lines(tasks, n) and lines[-1].startswith("tasks_dir=")
              and p.stderr == "", (p.returncode, p.stdout, p.stderr))


def show_n_on_an_unknown_card_still_exits_2_saying_no_card(td: Path):
    name = "show_n_on_an_unknown_card_still_exits_2_saying_no_card"
    tasks = linked_stack(td, {9: {"title": "Deploy"}, 7: {"part_line": "part_of: 9"}})
    p = run(tasks, "show", "99")
    check(f"{name}: exit 2 and `no card #99`", refused(p) and "no card #99" in p.stderr, (p.returncode, p.stderr))


# --- added after the hand mutation pass (survivors A1, A3, A4, S3)
def set_part_of_with_spaces_around_the_number_stores_the_number(td: Path):
    name = "set_part_of_with_spaces_around_the_number_stores_the_number"
    tasks = linked_stack(td, UNLINKED)
    p = run(tasks, "set", "5", "--part-of", " 3 ")
    check(f"{name}: exit 0 and the int 3 is stored", p.returncode == 0 and card(tasks, 5)[0].get("part_of") == 3,
          (p.returncode, p.stderr, card(tasks, 5)[0].get("part_of")))


def set_part_of_with_a_non_ascii_digit_or_trailing_text_is_refused_naming_digits_only(td: Path):
    name = "set_part_of_with_a_non_ascii_digit_or_trailing_text_is_refused_naming_digits_only"
    tasks = linked_stack(td, UNLINKED)
    before = snapshot(tasks)
    for value in ("٣", "3x"):
        p = run(tasks, "set", "5", "--part-of", value)
        check(f"{name}: {ascii(value)} is the script's own refusal (exit 2, `digits only`, no traceback), nothing written",
              refused(p) and "digits only" in p.stderr and "Traceback" not in p.stderr and snapshot(tasks) == before,
              (p.returncode, p.stderr))


def show_n_on_a_bigger_card_with_exactly_one_part_lists_it(td: Path):
    name = "show_n_on_a_bigger_card_with_exactly_one_part_lists_it"
    tasks = linked_stack(td, {9: {"title": "Deploy"}, 7: {"title": "Part seven", "part_line": "part_of: 9"}})
    p = run(tasks, "show", "9")
    check(f"{name}: `Parts 0/1:` and the one part follow the card file",
          p.returncode == 0 and p.stdout.splitlines()[-3:-1] == ["Parts 0/1:", "- #7 Part seven (ready)"],
          (p.returncode, p.stdout, p.stderr))


PARTS_TESTS = [
    the_raw_card_helper_writes_a_part_of_line_the_script_reads_as_an_int,
    set_part_of_writes_an_int_link_after_links_printing_the_updated_line,
    show_prints_the_part_of_line_of_a_linked_card,
    set_part_of_relinks_a_linked_card_to_another_card,
    set_part_of_empty_removes_the_part_of_line_from_the_card_file,
    add_part_of_creates_the_card_with_the_link,
    add_part_of_empty_creates_a_card_with_no_part_of_line,
    set_part_of_with_a_hash_form_is_refused_naming_digits_only_leaving_the_stack_unchanged,
    add_part_of_with_a_hash_form_is_refused_writing_no_card_file,
    edits_that_set_no_link_add_no_part_of_line_to_an_unlinked_card,
    a_link_then_a_clear_leaves_the_card_equal_to_its_start,
    a_link_a_relink_or_a_clear_leaves_order_md_bytes_unchanged,
    done_on_a_bigger_card_with_an_open_part_prints_the_old_line_touching_no_other_file,
    set_part_of_naming_no_card_is_refused_by_rule_8_leaving_the_stack_unchanged,
    set_part_of_naming_the_card_itself_is_refused_by_rule_8_leaving_the_stack_unchanged,
    set_part_of_on_a_card_whose_bigger_card_is_a_part_is_refused_naming_the_card_being_linked,
    set_part_of_making_a_bigger_card_a_part_is_refused_naming_the_part_already_linked_to_it,
    add_part_of_naming_no_card_is_refused_by_rule_8_writing_no_card_file,
    set_part_of_naming_an_existing_card_exits_0_also_for_a_done_or_backlog_bigger_card,
    check_on_a_stack_of_valid_links_prints_the_eight_rules_ok_line_exit_0,
    lint_on_a_stack_of_valid_links_reports_no_problem_under_the_eight_rules_line,
    a_bigger_card_with_12_parts_prints_no_warning_of_any_kind_about_parts,
    check_exits_1_naming_rule_8_for_a_hand_written_non_number_link,
    check_exits_1_naming_rule_8_for_a_hand_written_link_to_no_card_or_to_itself,
    check_exits_1_naming_rule_8_for_the_flagged_card_of_a_hand_written_chain,
    lint_strict_exits_1_listing_each_hand_written_rule_8_breach,
    a_rule_8_breach_already_on_disk_does_not_block_an_unrelated_write,
    check_returns_the_same_strings_across_an_unrelated_field_edit,
    save_refuses_a_field_change_adding_a_bad_link_naming_rule_8,
    parent_of_names_the_bigger_card_only_for_an_effective_link,
    show_has_a_parts_column_in_both_tables_with_a_count_on_the_bigger_card_of_number_on_each_part,
    a_part_counts_as_done_by_its_status_or_its_list_in_any_list,
    show_tag_filters_the_rows_but_never_the_parts_counts,
    a_dangling_blank_or_flagged_link_leaves_the_parts_cell_empty_the_valid_middle_card_keeps_its_link,
    part_index_lists_the_order_md_parts_in_order_then_the_rest_by_number_with_their_progress,
    now_names_the_bigger_card_with_parts_done_over_total_then_the_current_part_with_its_step,
    now_names_the_first_open_part_in_order_md_order_not_the_lowest_or_the_last_number,
    now_on_a_part_opens_with_its_bigger_card_whatever_that_cards_list_or_status,
    now_with_every_part_done_says_parts_total_over_total_then_the_bigger_cards_own_step_with_no_arrow,
    now_with_its_only_open_part_in_the_backlog_has_no_arrow_naming_no_backlog_part,
    now_on_a_card_with_no_link_either_way_is_todays_line_byte_for_byte_for_a_title_with_a_pipe_plus_doubled_spaces,
    now_on_a_dangling_blank_or_flagged_link_is_todays_line_a_valid_middle_card_still_opens_with_its_top,
    the_tag_filter_changes_neither_the_now_line_nor_a_count,
    now_returns_the_card_listed_first_whether_it_is_the_bigger_card_or_the_part,
    show_n_on_a_bigger_card_lists_its_parts_in_order_md_order_then_by_number_after_the_card_file,
    show_n_on_a_part_prints_a_part_of_line_with_its_bigger_cards_status_after_the_card_file,
    show_n_on_a_card_with_no_link_or_a_dangling_link_prints_the_card_file_only,
    show_n_on_an_unknown_card_still_exits_2_saying_no_card,
    set_part_of_with_spaces_around_the_number_stores_the_number,
    set_part_of_with_a_non_ascii_digit_or_trailing_text_is_refused_naming_digits_only,
    show_n_on_a_bigger_card_with_exactly_one_part_lists_it,
]

# test names on the command line keep only their lines (the freeze's red command names one test, so its witness is
# that test's own FAIL line and a test that passes ends the run green); with none, every line is shown
only = sys.argv[1:]
with tempfile.TemporaryDirectory() as tmp_parts:
    for i, fn in enumerate(PARTS_TESTS):
        try:
            fn(Path(tmp_parts) / f"t{i}")
        except Exception as e:  # a raising test is one FAIL line, not a crashed script
            check(f"{fn.__name__}: raised {e!r}", False)

shown = [(ok, n) for ok, n in results if not only or n.split(":", 1)[0] in only]
failed = [n for ok, n in shown if not ok]
for ok, n in shown:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(shown) - len(failed)}/{len(shown)} passed")
sys.exit(1 if failed or not shown else 0)
