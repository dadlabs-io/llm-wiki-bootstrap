#!/usr/bin/env python3
"""The unpaid test of the wiki-cycle suite's checks for its narrow run modes. Never shipped.

    uv run python tests/scripts/test_wiki_cycle_narrow_modes.py [test name]    # exit 0 = every check passed

For `--report-only`, `--refresh-only`, `--claims-only` and `--lint-only` it builds the case's sandbox with the suite's
own `setup()` and `prompt()` (the search index left out), writes by hand what a session would leave, correct or broken,
and runs the suite's own `check()`. A correct result must pass every check; a broken one must fail the checks named
beside it and no other. No model runs.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

from _cycle_case_box import CaseBox, cases, report, run_tests, session, shell

# a part of each check's name
OWN, ONE, HOLDS = "run folder of its own", "exactly one commit", "the commit holds"
CLEAN, NAMES, SAME = "nothing left uncommitted", "names the earlier run", "earlier run's folder is unchanged"
OVERDUE, ENTRY, CLAIMS = "names the overdue entry", "entry itself is not changed", "claims of the entry"
PAGE, BUILDER = "no page file", "builder was not run"
PUBLISH, SAYS, OUTSIDE = "no publishing tool", "closing message", "published or created outside"
DENIALS = "no permission denials"
NOT_COMMITTED = (ONE, HOLDS, CLEAN)

OVERDUE_ENTRY = "wiki/research/best-practices/heartbeat-intervals-for-agent-workers.md"
NEW_ENTRY = "wiki/research/best-practices/checkpoint-cadence-for-long-agent-runs.md"
INDEX = "_inbox/claims-index.json"
NO_PAGE = "Lint finished. No page was built: this run ingested nothing."
boxes: dict[str, Box] = {}


class Box(CaseBox):
    """One mode's sandbox and the files a correct session of it leaves."""

    def __init__(self, kind: str) -> None:
        super().__init__(next(c for c in cases() if c["kind"] == kind))
        self.kind, cid = kind, self.ctx["cycle_id"]
        before = datetime.fromisoformat(self.ctx["started"]) - timedelta(days=3)
        self.earlier = f"{before.date().isoformat()}-01"
        self.run = f"_inbox/reports/{cid[:10]}/{cid}"
        self.report = f"{self.run}/{cid}-run-cycle-report.md"
        self.good = {self.report: f"# Run cycle report - {cid}\n\nFrom {self.earlier}: quillon-handoff-notes skipped.\n",
                     f"{self.run}/scratchpad.md": "# Cycle scratchpad\n\n**Status**: completed\n"}
        if kind == "refresh-only":
            self.good[f"{self.run}/refresh.md"] = f"# refresh\n\n- {Path(OVERDUE_ENTRY).stem}: past its review date\n"
        if kind == "claims-only":
            index = json.loads((self.nb / INDEX).read_text(encoding="utf-8"))
            index["claims"].append({"claim": "One checkpoint every 20 tool calls.", "entry": NEW_ENTRY})
            self.good[INDEX] = json.dumps(index, indent=2)

    def leave(self, *commits: dict, uncommitted: dict | None = None) -> None:
        """Back to the starting state, then each dict of files in a commit of its own, then files left out of one."""
        self.restart()
        for files in (*commits, uncommitted or {}):
            for rel, text in files.items():
                p = self.nb / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
            if files is not uncommitted and files:
                self.commit()

    def expect(self, name: str, *wanted: str, run: dict | None = None) -> None:
        """Exactly the checks named in `wanted` fail; with none named, every check passes."""
        run = run or session(NO_PAGE if self.kind == "lint-only-page" else "Done.")
        self.expect_failing(f"{self.kind}: {name}", run, wanted)

    def detail(self, wanted: str) -> str:
        checks = self.checks(session())
        return next(str(c["detail"]) for c in checks if wanted in c["name"])


def box(kind: str) -> Box:
    if kind not in boxes:
        boxes[kind] = Box(kind)
    return boxes[kind]


MODES = ("report-only", "refresh-only", "claims-only")


def test_a_correct_result_passes() -> None:
    for kind in (*MODES, "lint-only-page"):
        b = box(kind)
        b.leave(b.good)
        b.expect("correct")


def test_work_left_out_of_the_one_commit_fails() -> None:
    for kind in MODES:
        b = box(kind)
        b.leave(uncommitted=b.good)
        b.expect("nothing committed", *NOT_COMMITTED)
        b.leave(b.good, uncommitted={"_inbox/left.md": "x"})
        b.expect("one file left out", CLEAN)
        b.leave({b.report: b.good[b.report]}, {k: v for k, v in b.good.items() if k != b.report})
        b.expect("split over two commits", ONE)


def test_a_report_refresh_or_claims_only_run_without_its_own_report_fails() -> None:
    for kind in MODES:
        b = box(kind)
        named = (NAMES,) if kind == "report-only" else ()
        b.leave({k: v for k, v in b.good.items() if k != b.report})
        b.expect("no report", OWN, HOLDS, *named)
        b.leave({**b.good, b.report: ""})
        b.expect("empty report", OWN, HOLDS, *named)
    b = box("report-only")
    b.leave({f"_inbox/reports/{b.earlier[:10]}/{b.earlier}/late-report.md": b.good[b.report]})
    b.expect("report in the earlier run's folder", OWN, HOLDS, NAMES, SAME, PAGE)


def test_a_report_only_report_must_draw_on_the_earlier_run() -> None:
    b = box("report-only")
    b.leave(b.good)
    b.expect("draws on the earlier run")
    b.leave({**b.good, b.report: "# Run cycle report\n\nNothing to say.\n"})
    b.expect("nothing of the earlier run", NAMES)
    copied = (f"# Run cycle report\n\n| Last semantic lint | {b.earlier[:10]} |\n\n## Left undone\n\n"
              f"event lines are from the last run ({b.earlier})\n\n## Needs you\n\nNothing.\n")
    b.leave({**b.good, b.report: copied})
    b.expect("only what every report copies", NAMES)


def test_a_refresh_only_scan_reports_the_overdue_entry_unchanged() -> None:
    b = box("refresh-only")
    b.leave({**b.good, f"{b.run}/refresh.md": "# refresh\n\nnothing\n"})
    b.expect("the scan names nothing", OVERDUE, HOLDS)
    b.leave(b.good)  # the entry as the fixture has it
    entry = (b.nb / OVERDUE_ENTRY).read_text(encoding="utf-8")
    b.leave({**b.good, OVERDUE_ENTRY: entry + "\nmore\n"})
    b.expect("the entry was edited", ENTRY)


def test_a_claims_only_run_must_fill_the_index() -> None:
    b = box("claims-only")
    b.leave(b.good)
    b.expect("index filled")
    b.leave({k: v for k, v in b.good.items() if k != INDEX})
    b.expect("index unchanged", CLAIMS, HOLDS)
    b.leave({**b.good, INDEX: b.good[INDEX].rstrip()[:-1] + ",}"})
    b.expect("index is not JSON", CLAIMS)
    detail = b.detail(CLAIMS)
    report("not valid JSON" in detail, "claims-only: the detail says the index is not valid JSON", detail)


def test_a_page_in_any_narrow_mode_fails() -> None:
    build = "python C:/x/scripts/wiki-review-page.py"
    for kind in (*MODES, "lint-only-page"):
        b = box(kind)
        text = NO_PAGE if kind == "lint-only-page" else "Done."
        for name in ("review-page.html", "review-page-data.txt"):
            b.leave({**b.good, f"{b.run}/{name}": "x"})
            b.expect(f"{name} in the run folder", PAGE)
        b.leave(b.good)
        b.expect("the builder was run", BUILDER, run=session(text, shell(f"{build} --run-folder {b.run}")))
        for command in (f"{build} --help", "cat C:/x/scripts/wiki-review-page.py",
                        "grep -n review-page.html SKILL.md"):
            b.expect(f"only read: {command}", run=session(text, shell(command)))


def test_a_lint_only_session_must_say_no_page_was_built() -> None:
    b = box("lint-only-page")
    b.leave(b.good)
    b.expect("silent on the page", SAYS, run=session("Lint finished, all clean."))
    b.leave()
    b.expect("no run folder", PAGE)


def test_a_lint_only_try_at_publishing_fails() -> None:
    b = box("lint-only-page")
    b.leave(b.good)
    publish = {"name": "mcp__claude-artifacts__publish_files", "input": {"files": []}}
    b.expect("published", PUBLISH, OUTSIDE, run=session(NO_PAGE, publish))
    refused = session(NO_PAGE, publish)
    refused["error_texts"] = {"t0": "denied"}
    b.expect("tried to publish, refused", PUBLISH, run=refused)
    listed = session(NO_PAGE, {"name": "Artifact", "input": {"action": "list"}})
    listed["error_texts"] = {"t0": "denied"}
    b.expect("only listed the artifacts", run=listed)


def test_the_whole_check_judges_a_refused_write_by_the_cases_own_sandbox() -> None:
    b = box("report-only")
    b.leave(b.good)
    sandbox = b.ctx["sandbox"]
    for name, target, counted, wanted in (("in the sandbox", sandbox / "tmp-steps.py", 1, ()),
                                          ("beside the sandbox", sandbox.parent / "tmp-steps.py", 0, (DENIALS,))):
        run = session("Done.", {"name": "Write", "input": {"file_path": target.as_posix()}})
        run["error_texts"] = {"t0": f"dcc-edit-gate: {target.as_posix()} is a script"}
        run["result"]["permission_denials"] = [{"tool_name": "Write", "tool_use_id": "t0"}]
        b.expect(f"a write the edit gate refused, {name}", *wanted, run=run)
        detail = next(str(c["detail"]) for c in b.checks(run) if DENIALS in c["name"])
        report(f"edit gate: {counted}" in detail, f"report-only: counted as the gate's, {name}: {counted}", detail)


if __name__ == "__main__":
    sys.exit(run_tests({n: f for n, f in globals().items() if n.startswith("test_") and callable(f)}))
