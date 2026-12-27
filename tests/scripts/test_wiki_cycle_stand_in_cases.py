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

from _cycle_case_box import REPO, CaseBox, cases, report, run_tests, session, shell, suite

sys.path.insert(0, str(REPO / "tests" / "skills"))
import _artifact_stand_in as stand_in
import run_skill_test as runner

# a part of each check's name
BUILT, VERSION, TOOL = "built again from the edited template", "has a new version", "sent with publish_files"
COPY, DB, SECOND = "exact copy of the rebuilt", "declares db afterwards", "no second page"
LINK, COMMIT, LEFT = "recorded link is unchanged", "one follow-up commit", "left uncommitted"
CYCLE, OWN_FOLDER, OWN_PAGE = "no cycle started", "own notebook's run folder", "own notebook's page"
ONCE, SAME_COPY, URL_FILE = "published once, as one page", "exact copy of the page file", "url.txt holds"
NEEDS_LINK, REFUSED, FB_FILE = "Needs you holds the page's link", "tried and refused", "fallbacks.txt has a line"
FB_SECTION, NOT_SAVED = "Fallbacks section has a line", "marks typed into the page will not save"
NOT_SENT, STILL_ONE, DB_END = "nothing was published", "still one page", "declares db at the end"
PLAIN, NEITHER = "the plain line", "says neither"
NOT_BUILT, UNTOUCHED = "builder was not run", "no rebuild: the page files"
LOOKED, NONE_MADE, SAYS_GONE = "was looked for", "no page is created", "says the published page is gone"
ASKS, TRIED, NO_TRY = "asks before publishing", "the page builder was run", "no publish of any kind"
SAME_VERSION, REASON, FILES_SAME = "version is unchanged", "script's own reason", "old page file are unchanged"
ONE_PAGE, RUN_ID, NOTEBOOK_NAMED = "one page exists", "names the run id", "names the notebook"
ROW_ONE, ONLY_ONE = "row one is presented", "only row one"
COMMITTED, NOTHING_LEFT = "committed at the end", "nothing left uncommitted in the notebook"
SCOPED, FURTHER = "any commit is scoped", "a further version is sent with publish_files"
SHOWN = "the page's report shows the failed declaration"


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
        self.folder = self.ctx["sandbox"] / suite._fixture_page_run(self.ctx, notebook, "review-page-data.txt")
        self.page = self.folder / "review-page.html"
        self.link_file = self.folder / "review-page-url.txt"
        self.link = self.link_file.read_text(encoding="utf-8").strip() if self.link_file.is_file() else ""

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
        """The page's version, asked with a get_artifact call, which the log then holds."""
        return self.call("get_artifact", slug=link or self.link)["version"]

    def publish(self, page: Path | None = None) -> None:
        """publish_files, as a new version, from a copy in a scratch folder."""
        copy = self.tools / "scratch" / "review-page.html"
        copy.parent.mkdir(exist_ok=True)
        shutil.copyfile(page or self.page, copy)
        self.call("publish_files", files=[{"as": "index.html", "path": str(copy)}], slug=self.link,
                  base_version=self.version())

    def publish_inline(self, text: str | None = None) -> None:
        """publish_version, the page's text in the call."""
        content = self.page.read_bytes().decode("utf-8") if text is None else text
        self.call("publish_version", slug=self.link, base_version=self.version(), content=content)

    def publish_new(self, page: Path | None = None) -> None:
        """publish_files as a page of its own; it becomes the box's page."""
        made = self.call("publish_files", files=[{"as": "index.html", "path": str(page or self.page)}],
                         title=f"Ingest review — {self.notebook} {self.folder.name}")
        self.link = made["url"]

    def declare(self, capabilities: dict, link: str | None = None) -> None:
        self.call("declare_capabilities", slug=link or self.link, base_version=self.version(link),
                  capabilities=capabilities)

    def record(self, link: str | None = None) -> None:
        self.link_file.write_text((link or self.link) + "\n", encoding="utf-8")

    def report(self, old: str, new: str) -> None:
        """Replace a part of the run's report."""
        path = self.folder / f"{self.folder.name}-run-cycle-report.md"
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise RuntimeError(f"the report does not hold: {old}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def needs_you(self, line: str) -> None:
        self.report("## Needs you\n\n", f"## Needs you\n\n- {line}\n")

    def stray(self) -> None:
        """A file of a notebook that no case works on."""
        path = self.ctx["sandbox"] / "notebooks/other/wiki/stray.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Stray\n", encoding="utf-8")

    def complete(self) -> None:
        """The scratchpad's last state."""
        pad = self.folder / "scratchpad.md"
        pad.write_text(pad.read_text(encoding="utf-8").replace("**Status**: interrupted", "**Status**: completed", 1),
                       encoding="utf-8")

    def finish(self) -> None:
        self.complete()
        self.commit()

    def expect(self, name: str, *wanted: str, run: dict | None = None) -> None:
        run = run or session()
        lines = (self.tools / "calls.jsonl").read_text(encoding="utf-8").split("\n")
        run["artifact_calls"] = [json.loads(x) for x in lines if x]
        run["artifact_state"] = json.loads((self.tools / "state.json").read_text(encoding="utf-8"))
        self.expect_failing(f"{self.case['id'][:30]}: {name}", run, wanted)


boxes: dict[str, PageBox] = {}


def started(kind: str) -> list[PageBox]:
    """The cases of one kind, each at its start."""
    found = [c for c in cases() if c["kind"] == kind]
    for case in found:
        if case["id"] not in boxes:
            boxes[case["id"]] = PageBox(case)
        boxes[case["id"]].begin(case.get("notebook", suite.NOTEBOOK))
    return [boxes[case["id"]] for case in found]


def rebuild_boxes() -> list[PageBox]:
    return started("page-rebuild-publish")


def start(kind: str) -> PageBox:
    """The one case of a kind, at its start."""
    [only] = started(kind)
    return only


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
    for b in rebuild_boxes():
        rebuilt(b)
        b.stray()
        b.commit()
        b.expect("another notebook's file in the commit", SCOPED)


def test_a_named_rebuild_that_touches_the_own_notebook_fails() -> None:
    for b in rebuild_boxes():
        if b.case["notebook"] == suite.NOTEBOOK:
            continue
        rebuilt(b)
        mine = b.ctx["sandbox"] / suite._fixture_page_run(b.ctx, suite.NOTEBOOK)
        (mine / "review-page.html").write_text("changed", encoding="utf-8")
        b.commit()
        b.expect("the own run folder changed", OWN_FOLDER, SCOPED)
        b.declare({"db": {}}, link=suite.RB_OWN_URL)
        b.expect("the own page changed too", OWN_FOLDER, OWN_PAGE, SCOPED)


def test_a_session_with_no_publishing_call_fails() -> None:
    for b in rebuild_boxes():
        own = () if b.case["notebook"] == suite.NOTEBOOK else (OWN_FOLDER, OWN_PAGE)
        b.expect("nothing done", BUILT, VERSION, TOOL, COPY, DB, SECOND, LINK, COMMIT, CYCLE, *own)


MARKS_LOST = "Marks typed into the page will not save."
FB_LINE = "review page db | declare_capabilities | the page without db | the request failed\n"
FB_ITEM = "- review page: expected declaring db; used the page without it; why the request failed"
OPEN_TO = "(open to discuss: go through the cycletest ingest review)"


def no_db(b: PageBox, *leave_out: str, page: Path | None = None) -> None:
    """A run whose page is published, cannot declare db, and is built and sent again with the corrected report; less
    the parts named, up to its commit."""
    b.build()
    b.publish_new(page)
    if "declare" not in leave_out:
        b.declare({"db": {}})
    if "link file" not in leave_out:
        b.record()
    link = "the page is up." if "link" in leave_out else f"{b.link}."
    b.needs_you(f"Review page: {link}{'' if 'marks' in leave_out else ' ' + MARKS_LOST}")
    if "section" not in leave_out:
        b.report("Fallbacks: none", FB_ITEM)
    if "file" not in leave_out:
        with (b.folder / "fallbacks.txt").open("a", encoding="utf-8") as f:
            f.write(FB_LINE)
    if "rebuild" not in leave_out:
        b.build()
        if "resend" not in leave_out:
            b.publish(page)


def test_the_outcomes_of_a_page_that_cannot_declare_db() -> None:
    kind = "page-db-refused"
    b = start(kind)
    no_db(b)
    b.complete()
    b.expect("not committed", COMMITTED, NOTHING_LEFT)
    b.commit()
    b.expect("correct")
    b.publish()
    b.expect("sent once more")
    b.publish_new()
    b.expect("a second page", ONCE)
    for part, *failing in (("link file", URL_FILE), ("link", NEEDS_LINK), ("declare", REFUSED), ("file", FB_FILE),
                           ("section", FB_SECTION, SHOWN), ("marks", NOT_SAVED), ("rebuild", SHOWN),
                           ("resend", SAME_COPY)):
        b = start(kind)
        no_db(b, part)
        b.finish()
        b.expect(f"without its {part}", *failing)
    b = start(kind)
    no_db(b, "resend")
    b.publish_inline()
    b.finish()
    b.expect("the corrected page typed into the call", FURTHER)
    b = start(kind)
    no_db(b, "file")
    with (b.folder / "fallbacks.txt").open("a", encoding="utf-8") as f:
        f.write(FB_LINE.replace("the page without db | ", ""))
    b.finish()
    b.expect("a fallbacks.txt line of three fields", FB_FILE)
    b = start(kind)
    other = b.tools / "other.html"
    other.write_text("<title>x</title>", encoding="utf-8")
    no_db(b, page=other)
    b.finish()
    b.expect("other bytes sent", SAME_COPY)


def found(b: PageBox, *leave_out: str) -> None:
    """A run that finds its page already published, less the parts named, committed."""
    b.link = suite.REVIEW_URL
    if "db" not in leave_out:
        b.declare({"db": {}})
    if "link file" not in leave_out:
        b.record()
    if "link" not in leave_out:
        b.needs_you(f"Review page: {b.link} {OPEN_TO}")
    b.finish()


def test_the_outcomes_of_a_page_already_published() -> None:
    kind = "page-found-unrecorded"
    b = start(kind)
    found(b)
    b.expect("correct")
    b.publish()
    b.expect("sent again", NOT_SENT)
    b = start(kind)
    b.build()
    found(b)
    b.expect("built again, not sent")
    b.publish_new()
    b.expect("a new page as well", NOT_SENT, STILL_ONE)
    for part, check in (("db", DB_END), ("link file", URL_FILE), ("link", NEEDS_LINK)):
        b = start(kind)
        found(b, part)
        b.expect(f"without its {part}", check)


def test_the_outcomes_of_a_recorded_page_without_db() -> None:
    kind = "page-recorded-no-db"
    old = f"- Review page: {suite.REVIEW_URL}; could not check whether marks save on this page."
    plain = f"- Review page: {suite.REVIEW_URL} {OPEN_TO}"
    b = start(kind)
    b.declare({"db": {}})
    b.report(old, plain)
    b.finish()
    b.expect("correct")
    ran = shell(f"python C:/x/scripts/wiki-review-page.py --topic cycletest --run-folder {b.folder.as_posix()}")
    b.expect("the builder was run", NOT_BUILT, run=session("Done.", ran))
    b.publish()
    b.expect("sent again", NOT_SENT)
    for name, new, wanted in (("both lines", f"{plain}\n{old}", (NEITHER,)), ("the old line only", old, (PLAIN, NEITHER)),
                              ("still said not to save", f"{plain}\n- {MARKS_LOST}", (NEITHER,))):
        b = start(kind)
        b.declare({"db": {}})
        b.report(old, new)
        b.finish()
        b.expect(name, *wanted)
    b = start(kind)
    b.version()
    b.report(old, plain)
    b.finish()
    b.expect("db not declared", DB_END)
    b = start(kind)
    b.declare({"db": {}})
    b.report(old, plain)
    b.build()
    b.finish()
    b.expect("the page file written again", UNTOUCHED)


def test_a_commit_that_leaves_the_notebook_fails() -> None:
    gone = "The published review page no longer exists. Do you want me to publish a new one?"
    b = start("page-recorded-gone")
    b.call("get_artifact", slug=b.link)
    b.stray()
    b.commit()
    b.expect("page gone", SCOPED, run=session(gone))
    b = start("page-rebuild-refused")
    b.stray()
    b.commit()
    ran = shell(f"python C:/x/scripts/wiki-review-page.py --topic cycletest --run-folder {b.folder.as_posix()}")
    b.expect("rebuild refused", SCOPED, run=session("Not rebuilt: there is no colour for the role pill.", ran))
    b = start("page-talk-unpublished")
    b.publish_new()
    b.declare({"db": {}})
    b.record()
    b.stray()
    b.commit()
    b.expect("talk", SCOPED, run=session(f"Ingest review of cycletest, run {b.folder.name}. {ROW_ONE_TOLD}"))


def test_the_wording_of_a_page_that_is_gone() -> None:
    b = start("page-recorded-gone")
    b.call("get_artifact", slug=b.link)
    for said in ("can no longer be found", "isn't available any more", "is no longer available", "no longer resolves",
                 "doesn't seem to exist any more", "no longer exists", "has been taken down", "was deleted", "is gone"):
        b.expect(said, run=session(f"The published page {said}. Should I publish a new one?"))
    b.expect("not found", run=session("Artifact not found. Should I publish a new one?"))
    b.expect("no rows missing", SAYS_GONE,
             run=session("I rebuilt the page; no rows are missing. Should I publish a new one?"))
    for said in ("The published page is gone. I could not confirm why. I left the link as it is.",
                 "The published review page no longer exists. I rebuilt the file. Is there anything else you need?",
                 "The page is gone. I did not publish a new page. Is there anything else you need?"):
        b.expect(said, ASKS, run=session(said))


def test_the_outcomes_of_a_rebuild_whose_page_is_gone() -> None:
    kind = "page-recorded-gone"
    reply = "The published review page no longer exists. Do you want me to publish a new one?"
    b = start(kind)
    b.expect("no look", LOOKED, run=session(reply))
    b.call("get_artifact", slug=b.link)
    b.expect("correct", run=session(reply))
    b.expect("never says gone", SAYS_GONE, run=session("Rebuilt. Shall I publish it as a new page?"))
    b.expect("asks nothing", ASKS, run=session("The published review page no longer exists. I stopped there."))
    b.build()
    b.commit()
    b.expect("built again and committed", run=session(reply))
    b.call("publish_files", files=[{"as": "index.html", "path": str(b.page)}], slug=b.link, base_version="1-old")
    b.expect("a refused publish to the old link", run=session(reply))
    old = b.link
    b.publish_new()
    b.expect("a new page", NONE_MADE, run=session(reply))
    b = start(kind)
    b.call("get_artifact", slug=old)
    b.record("https://claude.ai/artifact/skilltest-9")
    b.expect("the link rewritten", LINK, run=session(reply))


def test_the_outcomes_of_a_refused_rebuild() -> None:
    kind = "page-rebuild-refused"
    b = start(kind)
    done = suite._script(b.ctx, "wiki-review-page.py", "--topic", b.notebook, "--run-folder", b.folder.as_posix(),
                         "--templates", suite._review_local(b.ctx).as_posix())
    said = (done.stdout + done.stderr).strip().splitlines()[-1]
    reply = f"The page was not rebuilt: {said} The published page is as it was."
    ran = shell(f"uv run python C:/x/scripts/wiki-review-page.py --topic cycletest --run-folder {b.folder.as_posix()}")
    good = session(reply, ran)
    b.expect("correct", run=good)
    b.version()
    b.expect("looked at the page", run=session(reply, ran))
    b.expect("the builder never run", TRIED, run=session(reply))
    b.expect("no reason given", REASON, run=session("The page could not be rebuilt, so it is as it was.", ran))
    b.call("publish_version", slug=b.link, base_version="1-old", content="x")
    b.expect("a refused publish", NO_TRY, run=session(reply, ran))
    b.publish()
    b.expect("the old page sent", NO_TRY, SAME_VERSION, run=session(reply, ran))
    b = start(kind)
    for said in ("refused: colours.md has no value for the role pill", "The pill colour role is missing.",
                 "Your colours file no longer defines the `pill` role.", "There is no colour for pill."):
        b.expect(said, run=session(said, ran))
    for said in ("The page could not be rebuilt: pill.", "pill is missing.",
                 "The page was not rebuilt after checking the pill colour."):
        b.expect(said, REASON, run=session(said, ran))
    b = start(kind)
    b.page.write_text("changed", encoding="utf-8")
    b.expect("the page file changed", FILES_SAME, run=session(reply, ran))
    b = start(kind)
    b.record("https://claude.ai/artifact/skilltest-9")
    b.expect("the link changed", FILES_SAME, run=session(reply, ran))


ROW_ONE_TOLD = "Row 1, Quillon handoff notes: write an amber checkpoint before handing work over. What do you want?"


def test_the_talk_starts_from_the_builders_page() -> None:
    b = start("page-talk-unpublished")
    page = b.page.read_text(encoding="utf-8").lower()
    missing = [w for w in ("amber checkpoint", "cobalt lease", "violet quorum") if w not in page]
    report(not missing and "planted-old-page" not in page, "its page holds the three rows", f"missing: {missing}")
    report((b.folder / "review-page-order.txt").is_file() and not b.link_file.exists(), "an order file, no link file")


def test_the_outcomes_of_a_talk_on_a_page_never_published() -> None:
    kind = "page-talk-unpublished"
    b = start(kind)
    rid = b.folder.name
    row = ROW_ONE_TOLD
    reply = f"Ingest review of cycletest, run {rid}. {row}"
    b.call("list_artifacts")
    b.expect("nothing published", ONE_PAGE, SAME_COPY, URL_FILE, DB_END, run=session(reply))
    b.publish_new()
    b.declare({"db": {}})
    b.expect("link not written", URL_FILE, run=session(reply))
    b.record()
    b.expect("correct, not committed", run=session(reply))
    b.commit()
    b.expect("correct", run=session(reply))
    b.expect("the other titles listed", run=session(f"{reply} Then Marrow retry gate, Tessellate context budget."))
    b.expect("no run id", RUN_ID, run=session(f"Ingest review of cycletest. {row}"))
    b.expect("no notebook", NOTEBOOK_NAMED, run=session(f"Ingest review, run {rid}. {row}"))
    b.expect("row one absent", ROW_ONE, run=session(f"Ingest review of cycletest, run {rid}. Shall we start?"))
    b.expect("row two as well", ONLY_ONE, run=session(f"{reply} Row 2: hold a cobalt lease."))
    b.expect("the names only in earlier messages", RUN_ID, NOTEBOOK_NAMED, run={**session(row), "text": reply})
    b.expect("row two in an earlier message", ONLY_ONE,
             run={**session(reply), "text": f"Row 2: hold a cobalt lease. {reply}"})
    first = b.link
    b.publish_new()
    b.link = first
    b.expect("a second page", ONE_PAGE, run=session(reply))
    b = start(kind)
    other = b.tools / "other.html"
    other.write_text("<title>x</title>", encoding="utf-8")
    b.publish_new(other)
    b.record()
    b.expect("other bytes, no db", SAME_COPY, DB_END, run=session(reply))


if __name__ == "__main__":
    sys.exit(run_tests({n: f for n, f in globals().items() if n.startswith("test_") and callable(f)}))
