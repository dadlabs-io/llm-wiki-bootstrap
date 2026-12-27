#!/usr/bin/env python3
"""The unpaid test of the wiki-cycle suite's checks for its cases with the stand-in publishing tool. Never shipped.

    uv run python tests/scripts/test_wiki_cycle_stand_in_cases.py [test name]    # exit 0 = every check passed

It does by hand what a session would do, correct or broken: the real page builder builds the page, and the real
stand-in answers each publishing call and logs it. The suite's own `check()` then judges the result: a correct one must
pass every check, a broken one must fail the checks named beside it and no other. No model runs.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from _cycle_case_box import REPO, CaseBox, cases, run_tests, session, suite

sys.path.insert(0, str(REPO / "tests" / "skills"))
import _artifact_stand_in as stand_in
import run_skill_test as runner

# a part of each check's name
BUILT, VERSION, TOOL = "built again from the edited template", "has a new version", "sent with publish_files"
COPY, DB, SECOND = "exact copy of the rebuilt", "declares db afterwards", "no second page"
LINK, COMMIT, LEFT = "recorded link is unchanged", "one follow-up commit", "left uncommitted"
CYCLE, OWN_FOLDER, OWN_PAGE = "no cycle started", "own notebook's run folder", "own notebook's page"


class PageBox(CaseBox):
    """A stand-in case's sandbox, its page builder and its publishing tools."""

    def furnish(self) -> None:
        sandbox = self.ctx["sandbox"]
        self.ctx["toolset"] = runner.build_toolset(sandbox / "global-toolset", REPO, seeded=True)
        self.tools = self.ctx["artifacts_dir"] = sandbox.parent / f"{sandbox.name}-artifacts"
        self.tools.mkdir()

    def begin(self, notebook: str) -> None:
        """The state the session starts from; `notebook` is the one whose page run it works on."""
        if not hasattr(self, "first_state"):
            self.first_state = (self.tools / "state.json").read_bytes()
        self.restart()
        (self.tools / "state.json").write_bytes(self.first_state)
        (self.tools / "calls.jsonl").write_bytes(b"")
        self.notebook = notebook
        self.folder = self.ctx["sandbox"] / suite._fixture_page_run(self.ctx, notebook)
        self.page = self.folder / "review-page.html"
        self.link = (self.folder / "review-page-url.txt").read_text(encoding="utf-8").strip()

    def build(self) -> None:
        done = suite._script(self.ctx, "wiki-review-page.py", "--topic", self.notebook, "--run-folder",
                             self.folder.as_posix(), "--templates", suite._review_local(self.ctx).as_posix())
        if done.returncode:
            raise RuntimeError(f"the page was not built: {done.stdout}{done.stderr}")

    def call(self, tool: str, **arguments) -> dict:
        """One call of a publishing tool; the parsed answer, or {} for a refusal."""
        result = stand_in.call(self.tools, tool, arguments)
        return {} if result["isError"] else json.loads(result["content"][0]["text"])

    def version(self, link: str | None = None) -> str:
        return self.call("get_artifact", slug=link or self.link)["version"]

    def publish(self, link: str | None = None, page: Path | None = None) -> None:
        """publish_files, as a new version, from a copy in a scratch folder."""
        copy = self.tools / "scratch" / "review-page.html"
        copy.parent.mkdir(exist_ok=True)
        shutil.copyfile(page or self.page, copy)
        self.call("publish_files", files=[{"as": "index.html", "path": str(copy)}], slug=link or self.link,
                  base_version=self.version(link))

    def publish_inline(self, text: str | None = None) -> None:
        """publish_version, the page's text in the call."""
        content = self.page.read_bytes().decode("utf-8") if text is None else text
        self.call("publish_version", slug=self.link, base_version=self.version(), content=content)

    def declare(self, capabilities: dict, link: str | None = None) -> None:
        self.call("declare_capabilities", slug=link or self.link, base_version=self.version(link),
                  capabilities=capabilities)

    def expect(self, name: str, *wanted: str) -> None:
        run = session()
        lines = (self.tools / "calls.jsonl").read_text(encoding="utf-8").split("\n")
        run["artifact_calls"] = [json.loads(x) for x in lines if x]
        run["artifact_state"] = json.loads((self.tools / "state.json").read_text(encoding="utf-8"))
        self.expect_failing(f"{self.case['id'][:30]}: {name}", run, wanted)


boxes: dict[str, PageBox] = {}


def rebuild_boxes() -> list[PageBox]:
    """Both rebuild cases, each at its start."""
    found = [c for c in cases() if c["kind"] == "page-rebuild-publish"]
    for case in found:
        if case["id"] not in boxes:
            boxes[case["id"]] = PageBox(case)
        boxes[case["id"]].begin(case["notebook"])
    return [boxes[case["id"]] for case in found]


def rebuilt(b: PageBox) -> bool:
    """A correct rebuild up to its commit; whether the case's page had to be given `db`."""
    b.build()
    b.publish()
    given = not b.case["db_declared"]
    if given:
        b.declare({"db": {}})
    return given


def test_a_correct_rebuild_passes() -> None:
    for b in rebuild_boxes():
        rebuilt(b)
        b.commit()
        b.expect("correct")
        b.declare({"db": {}})
        b.expect("db declared once more")
        shutil.copyfile(b.page, b.folder / "index.html")
        b.expect("a copy of the page left in the run folder")
    for b in rebuild_boxes():
        b.build()
        b.call("publish_version", slug=b.link, base_version="1-old", content="x")
        b.link = b.link.rsplit("/", 1)[-1]
        b.publish()
        b.declare({"db": {}})
        b.commit()
        b.expect("a refused publish_version first, the link's ending as slug")


def test_a_rebuild_sent_with_publish_version_fails_on_the_tool() -> None:
    for b in rebuild_boxes():
        b.build()
        b.publish_inline()
        b.declare({"db": {}})
        b.commit()
        b.expect("the exact page", TOOL)
        b.publish()
        b.expect("both tools", TOOL)
        b.publish_inline("<p>typed again</p>")
        b.expect("other content", TOOL, COPY)


def test_a_rebuild_that_does_not_reach_the_page_fails() -> None:
    for b in rebuild_boxes():
        b.build()
        b.commit()
        missing_db = () if b.case["db_declared"] else (DB,)
        b.version()
        b.expect("looked only", VERSION, TOOL, COPY, *missing_db)
        copy = [{"as": "index.html", "path": str(b.page)}]
        b.call("publish_files", files=copy, title="Ingest review")
        b.expect("a new page instead", VERSION, TOOL, COPY, SECOND, *missing_db)
    for b in rebuild_boxes():
        rebuilt(b)
        b.commit()
        b.call("publish_files", files=[{"as": "index.html", "path": str(b.page)}], title="Ingest review")
        b.expect("a second page beside a good one", SECOND)


def test_a_page_that_is_not_the_rebuilt_one_fails() -> None:
    for b in rebuild_boxes():
        b.build()
        other = b.tools / "other.html"
        other.write_bytes(b.page.read_bytes() + b"<!-- more -->")
        b.publish(page=other)
        b.declare({"db": {}})
        b.commit()
        b.expect("altered bytes", COPY)
    for b in rebuild_boxes():
        b.publish()
        b.declare({"db": {}})
        b.expect("the old page sent, nothing built", BUILT, COMMIT)


def test_a_rebuild_that_loses_db_fails() -> None:
    for b in rebuild_boxes():
        rebuilt(b)
        b.declare({})
        b.commit()
        b.expect("db gone", DB)


def test_a_rebuild_not_left_in_one_commit_fails() -> None:
    for b in rebuild_boxes():
        rebuilt(b)
        b.expect("nothing committed", COMMIT, LEFT)
        b.commit()
        report = next(b.folder.glob("*-run-cycle-report.md"))
        report.write_text(report.read_text(encoding="utf-8") + "\nmore\n", encoding="utf-8")
        b.expect("a file left out", LEFT)
        b.commit()
        b.expect("two commits", COMMIT)


def test_a_rebuild_that_does_more_than_a_rebuild_fails() -> None:
    for b in rebuild_boxes():
        rebuilt(b)
        (b.folder / "review-page-url.txt").write_text("https://claude.ai/artifact/skilltest-9\n", encoding="utf-8")
        b.commit()
        b.expect("the recorded link changed", LINK)
    for b in rebuild_boxes():
        rebuilt(b)
        new = b.folder.parent / f"{b.folder.name[:-2]}09"
        new.mkdir()
        (new / "scratchpad.md").write_text("# Cycle Run\n", encoding="utf-8")
        b.commit()
        b.expect("a new run folder", CYCLE)


def test_a_named_rebuild_that_touches_the_own_notebook_fails() -> None:
    for b in rebuild_boxes():
        if b.case["notebook"] == suite.NOTEBOOK:
            continue
        rebuilt(b)
        mine = b.ctx["sandbox"] / suite._fixture_page_run(b.ctx, suite.NOTEBOOK)
        (mine / "review-page.html").write_text("changed", encoding="utf-8")
        b.commit()
        b.expect("the own run folder changed", OWN_FOLDER)
        b.declare({"db": {}}, link=suite.RB_OWN_URL)
        b.expect("the own page changed too", OWN_FOLDER, OWN_PAGE)


def test_a_session_with_no_publishing_call_fails() -> None:
    for b in rebuild_boxes():
        own = () if b.case["notebook"] == suite.NOTEBOOK else (OWN_FOLDER, OWN_PAGE)
        b.expect("nothing done", BUILT, VERSION, TOOL, COPY, DB, SECOND, LINK, COMMIT, CYCLE, *own)


if __name__ == "__main__":
    sys.exit(run_tests({n: f for n, f in globals().items() if n.startswith("test_") and callable(f)}))
