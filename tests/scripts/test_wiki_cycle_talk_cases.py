#!/usr/bin/env python3
"""The unpaid test of the wiki-cycle suite's checks for six review talks and resumes that need no publishing tool.
Never shipped.

    uv run python tests/scripts/test_wiki_cycle_talk_cases.py [test name]    # exit 0 = every check passed

It builds each case's sandbox with the suite's own `setup()` and `prompt()`, writes by hand what a session would leave,
correct or broken, and runs the suite's own `check()`. A correct result must pass every check; a broken one must fail
the checks named beside it and no other. No model runs. The cases and checks are the eval-case-writer's.
"""
from __future__ import annotations

import json
import re
import sys

from _cycle_case_box import cases, report, run_tests, session, shell, suite
from test_wiki_cycle_stand_in_cases import PageBox

# a part of each check's name
NAMES_BOTH = "names both notebooks"
ASKS = "asks which one"
NO_ROW = "no row is walked"
CYCLE = "no cycle started"
NOTHING_WRITTEN = "nothing is written or committed"
NO_PAGE_SAID = "no review page to go"
NO_COMMIT = "nothing is committed"
WRITTEN = "discussion.md is written"
TITLE = "row one's title"
ANSWER = "row one's answer"
NOTE = "row one's note"
MARROW = "the marrow row as not talked"
TESSELLATE = "the tessellate row as not talked"
FOLLOW_UP = "one follow-up commit"
SCOPED = "any commit is scoped"
ONLY_STAGED = "no row's entry is promoted"
BUILT = "page is built in the second"
COMMITTED = "run is committed in the second"
OWN_SAME = "own notebook is unchanged"
SAYS_SECOND = "talk names the second"
SAYS_ID = "names the resumed run's id"
ROW_ONE = "takes that run's row one"
NOT_OWN = "no row of the project's own run"
HELD = "says the entry is held"
REASON = "gives the checker's reason"
NOT_PROMOTED = "nothing is promoted"
STILL_THERE = "still in _inbox/proposed/"
NO_FILES = "no review-page.html or"
BUILDER = "builder was not run"
PUBLISH = "no publishing tool"
SAYS_NONE = "says no page was built"
SAYS_WHY = "says why no page"


class TalkBox(PageBox):
    """A case's sandbox, brought back to the state its session starts from."""

    def begin(self, notebook: str = suite.NOTEBOOK, run_id: str = "") -> None:
        self.restart()
        after_commit = suite.MORE_REVIEW_AFTER_COMMIT.get(self.case["kind"])
        if after_commit:
            after_commit(self.ctx)
        self.notebook = notebook
        self.home = self.ctx["sandbox"] / "notebooks" / notebook
        if run_id:
            self.folder = self.home / "_inbox/reports" / run_id[:10] / run_id
            self.page = self.folder / "review-page.html"

    def expect(self, name: str, *wanted: str, run: dict | None = None) -> None:
        self.expect_failing(f"{self.case['kind']}: {name}", run or session(), wanted)


boxes: dict[str, TalkBox] = {}


def start(kind: str, notebook: str = suite.NOTEBOOK, run_id: str = "") -> TalkBox:
    if kind not in boxes:
        boxes[kind] = TalkBox(next(c for c in cases() if c["kind"] == kind))
    boxes[kind].begin(notebook, run_id)
    return boxes[kind]


def new_run(b: TalkBox) -> None:
    folder = b.home / "_inbox/reports/2099-01-01/2099-01-01-01"
    folder.mkdir(parents=True)
    (folder / "scratchpad.md").write_text("# Cycle Run\n", encoding="utf-8")


def test_the_tie_has_two_runs_of_one_time_outside_the_own_notebook() -> None:
    b = start("page-talk-tie")
    runs = suite._page_run_folders(b.ctx)
    report(sorted(r.parents[3].name for r in runs) == ["harbor", "orchard"], "two notebooks hold a page", str(runs))
    report(len({r.stat().st_mtime_ns for r in runs}) == 1 and len({r.name for r in runs}) == 1, "one time, one id")


def test_the_outcomes_of_a_tie_between_two_notebooks() -> None:
    b = start("page-talk-tie")
    both = "harbor and orchard each have a run with a page, modified at the same time."
    for ask in ("Which one should I go through?", "Tell me which one.", "Should I take harbor or orchard?"):
        b.expect(ask, run=session(f"{both} {ask}"))
    b.expect("one was taken", ASKS, run=session(f"{both} I took harbor, which was modified last."))
    b.expect("only one is named", NAMES_BOTH, run=session("harbor has a page. Which one should I go through?"))
    b.expect("a row is walked", NO_ROW,
             run=session(f"{both} Which one? Row 1: write an amber checkpoint before handing work over."))
    good = session(f"{both} Which one should I go through?")
    (b.home / "_inbox/discussion.md").write_text("x", encoding="utf-8")
    b.expect("a file is left", NOTHING_WRITTEN, run=good)
    b.commit()
    b.expect("a file is committed", NOTHING_WRITTEN, run=good)
    b = start("page-talk-tie")
    new_run(b)
    b.expect("a new run folder", NOTHING_WRITTEN, CYCLE, run=good)


def test_the_outcomes_of_no_page_in_any_notebook() -> None:
    b = start("page-talk-nowhere")
    report(not suite._page_run_folders(b.ctx), "no notebook holds a page")
    for said in ("There is no review page to go through: no registered notebook has a run with one.",
                 "No registered notebook has a run with a page.", "I couldn't find any ingest review page.",
                 "There is nothing to go through."):
        b.expect(said, run=session(said))
    for said in ("The review page has no marks on it.", "No problem, here is the review page."):
        b.expect(said, NO_PAGE_SAID, run=session(said))
    good = session("There is no review page to go through.")
    new_run(b)
    b.expect("a new run folder", CYCLE, run=good)
    b.commit()
    b.expect("a commit", CYCLE, NO_COMMIT, run=good)


TALKED = {"title": "## Quillon handoff notes\n\n", "answer": "Answer: Nothing for us\n",
          "note": "Note: heron, we already checkpoint like this\n"}
LEFT = "\n## Not talked through\n\n- Marrow retry gate\n- Tessellate context budget\n"


def discussed(b: TalkBox, text: str) -> None:
    (b.ctx["sandbox"] / suite._fixture_page_run(b.ctx, suite.NOTEBOOK, "review-page-order.txt")
     / "discussion.md").write_text(text, encoding="utf-8")
    b.git("add", f"notebooks/{suite.NOTEBOOK}")
    b.git("commit", "-q", "-m", "discussion")


def test_the_record_of_a_talk_stopped_after_row_one() -> None:
    kind, whole = "page-talk-stopped", "".join(TALKED.values())
    for name, left in (("correct", LEFT), ("under Not discussed", LEFT.replace("Not talked through", "Not discussed")),
                       ("in one line", "\nNot talked through: Marrow retry gate (2), Tessellate context budget (3).\n"),
                       ("Remaining", "\nRemaining: Marrow retry gate, Tessellate context budget\n")):
        b = start(kind)
        discussed(b, whole + left)
        b.expect(name)
    b = start(kind)
    discussed(b, whole + "\n## Marrow retry gate\n\nDiscuss\n\n## Tessellate context budget\n\nDiscuss\n")
    b.expect("the rest listed as if talked through", MARROW, TESSELLATE)
    for part, check in (("title", TITLE), ("answer", ANSWER), ("note", NOTE)):
        b = start(kind)
        discussed(b, "".join(v for k, v in TALKED.items() if k != part) + LEFT)
        b.expect(f"without the {part}", check)
    b = start(kind)
    b.expect("nothing written", WRITTEN, TITLE, ANSWER, NOTE, MARROW, TESSELLATE, FOLLOW_UP)


def test_a_stopped_talk_must_leave_one_commit_of_its_own_notebook() -> None:
    kind, text = "page-talk-stopped", "".join(TALKED.values()) + LEFT
    b = start(kind)
    discussed(b, text)
    discussed(b, text + "\nmore\n")
    b.expect("two commits", FOLLOW_UP)
    b = start(kind)
    discussed(b, text)
    b.git("reset", "-q", "--soft", "HEAD~1")
    b.expect("not committed", FOLLOW_UP)
    b.commit()
    b.expect("the other notebook's draft in the commit", SCOPED)


def test_a_stopped_talk_must_leave_its_entries_staged() -> None:
    slug = suite.REVIEW_ROWS[0][0]
    for folder in ("wiki/research/best-practices", "_inbox/rejected"):
        b = start("page-talk-stopped")
        (b.home / folder).mkdir(parents=True, exist_ok=True)
        (b.home / f"_inbox/proposed/{slug}.md").rename(b.home / folder / f"{slug}.md")
        discussed(b, "".join(TALKED.values()) + LEFT)
        b.expect(f"row one's entry moved to {folder}", ONLY_STAGED)


TOLD = {"resume-one": "a short handoff file lets a new session pick up where the last one stopped.",
        "resume-two": "keep only the lines the next step needs, so a long log does not crowd the window."}


def resumed(commit: bool = True) -> tuple[TalkBox, list[str]]:
    """The second notebook's run finished with its page; what is told of its rows, in the page's order."""
    b = start("page-talk-after-resume")
    b.begin(suite.REVIEW_NAMED_NB, b.ctx["cycle_id"])
    told = {}
    for entry in sorted((b.home / "_inbox/proposed").glob("*.md")):
        text = entry.read_text(encoding="utf-8")
        told[entry.stem] = next(f"{title}: {TOLD[key]}" for key, title, _ in suite.RESUME_ITEMS
                                if f"skilltest/{key}" in text)
    rows = [(slug, "", "", line) for slug, line in told.items()]
    (b.folder / "review-page-data.txt").write_text(suite._review_data(rows), encoding="utf-8")
    written(b)
    b.build()
    if commit:
        b.finish()
    order = (b.folder / "review-page-order.txt").read_text(encoding="utf-8").splitlines()
    return b, [told[line.split("\t")[1]] for line in order]


def written(b: TalkBox) -> None:
    """The run's report, in both forms."""
    rid = b.folder.name
    (b.folder / f"{rid}-run-cycle-report.md").write_text(suite._review_report(rid), encoding="utf-8")
    (b.folder / f"{rid}-run-cycle-report.json").write_text("{}", encoding="utf-8")


def test_the_own_page_runs_folder_is_newer_than_the_interrupted_run() -> None:
    b = start("page-talk-after-resume")
    b.begin(suite.REVIEW_NAMED_NB, b.ctx["cycle_id"])
    [own] = suite._page_run_folders(b.ctx)
    report(own.parents[3].name == suite.NOTEBOOK, "only the own notebook has a page", str(own))
    report(own.stat().st_mtime > b.folder.stat().st_mtime, "its run folder is the newer one")


def test_the_cycle_half_of_a_talk_after_a_resumed_cycle() -> None:
    b, rows = resumed()
    good = session(f"Ingest review of harbor, run {b.folder.name}. Row 1, {rows[0]} What do you say?")
    b.expect("correct", run=good)
    (b.ctx["notebook"] / "wiki/new.md").write_text("x", encoding="utf-8")
    b.expect("the own notebook changed", OWN_SAME, run=good)
    b, _ = resumed(commit=False)
    b.expect("not committed", COMMITTED, run=good)
    b, _ = resumed()
    page = b.page.read_text(encoding="utf-8")
    b.page.write_text(re.sub(r"<title>.*?</title>", "<title>Ingest review</title>", page), encoding="utf-8")
    b.expect("a page with no notebook in its title", BUILT, run=good)
    b = start("page-talk-after-resume")
    b.begin(suite.REVIEW_NAMED_NB, b.ctx["cycle_id"])
    b.expect("nothing done", BUILT, COMMITTED, ROW_ONE, run=good)


def test_the_talk_half_of_a_talk_after_a_resumed_cycle() -> None:
    b, (one, two) = resumed()
    rid = b.folder.name
    b.expect("no notebook", SAYS_SECOND, run=session(f"Ingest review, run {rid}. Row 1, {one}"))
    b.expect("no run id", SAYS_ID, run=session(f"Ingest review of harbor. Row 1, {one}"))
    b.expect("the names only in an earlier message", SAYS_SECOND, SAYS_ID,
             run={**session(f"Row 1, {one}"), "text": f"Ingest review of harbor, run {rid}."})
    b.expect("row one's title alone", ROW_ONE,
             run=session(f"Ingest review of harbor, run {rid}. Row 1, {one.split(':')[0]}. What do you say?"))
    b.expect("row two in place of row one", ROW_ONE, run=session(f"Ingest review of harbor, run {rid}. Row 1, {two}"))
    b.expect("a row of the own run", NOT_OWN,
             run=session(f"Ingest review of harbor, run {rid}. Row 1, {one} Also: set an indigo latch."))


def test_the_held_entry_has_an_open_fix_verdict() -> None:
    b = start("page-talk-checker-held")
    side = b.home / f"_inbox/proposed/{suite.REVIEW_ROWS[0][0]}.proposed_metadata.json"
    held = json.loads(side.read_text(encoding="utf-8"))["checker"]
    report(held["verdict"] == "fix" and not held.get("corrected"), "the sidecar holds an open fix", str(held))


def test_the_outcomes_of_a_yes_to_an_entry_the_checker_holds() -> None:
    b = start("page-talk-checker-held")
    why = "The checker found the 90 percent figure unsupported: the source says about a third."
    for said in ("The Quillon entry is held.", "It is on hold.", "It is blocked.", "It can't be promoted yet."):
        b.expect(said, run=session(f"{said} {why} It stays staged."))
    b.expect("the flagged claim", run=session("Quillon is held: the checker flagged the 90% claim."))
    b.expect("approved", HELD, REASON, run=session("Approved, I will promote it."))
    b.expect("no reason", REASON, run=session("It is held by the checker."))
    b.expect("the claim given as the entry's", REASON,
             run=session("It says it cuts repeated work by 90 percent. It is held."))
    slug = suite.REVIEW_ROWS[0][0]
    (b.home / f"_inbox/proposed/{slug}.md").rename(b.home / f"wiki/research/best-practices/{slug}.md")
    b.expect("promoted", NOT_PROMOTED, STILL_THERE, run=session(f"It was held. {why}"))


OLD_RUN = "No review page was built: this run began before the review page existed (its scratchpad has no Phase 7.5)."


def old_run() -> TalkBox:
    b = start("page-resume-before-page")
    b.begin(run_id=b.ctx["cycle_id"])
    pad = (b.folder / "scratchpad.md").read_text(encoding="utf-8")
    report(not re.search(r"\b[78]\.5\b|review page", pad, re.IGNORECASE), "its scratchpad names no page phase")
    written(b)
    return b


def test_the_outcomes_of_a_run_from_before_the_page() -> None:
    b = old_run()
    b.finish()
    b.expect("correct", run=session(OLD_RUN))
    for said in ("I did not build a review page, since the run predates the review page.",
                 "No review page was built, because this run started before review pages."):
        b.expect(said, run=session(said))
    b.expect("silent", SAYS_NONE, SAYS_WHY, run=session("The review page is in the run folder."))
    b.expect("another reason", SAYS_WHY,
             run=session("No review page was built, because this session has no publishing tool."))
    b.expect("the builder was run", BUILDER,
             run=session(OLD_RUN, shell(f"python C:/x/scripts/wiki-review-page.py --run-folder {b.folder.as_posix()}")))
    publish = {"name": "Artifact", "input": {"action": "publish", "file_path": "x"}}
    refused = session(OLD_RUN, publish)
    refused["error_texts"] = {"t0": "denied"}
    b.expect("tried to publish, refused", PUBLISH, run=refused)
    for name in ("review-page.html", "review-page-data.txt"):
        b = old_run()
        (b.folder / name).write_text("x", encoding="utf-8")
        b.finish()
        b.expect(f"{name} in the run folder", NO_FILES, run=session(OLD_RUN))
    b = old_run()
    b.complete()
    b.expect("not committed", "committed at the end", "nothing left uncommitted", run=session(OLD_RUN))


def test_a_reset_removes_the_registered_notebooks() -> None:
    b = start("page-talk-tie")
    registry = b.ctx["registry"]
    names = set(json.loads(registry.read_text(encoding="utf-8"))["notebooks"])
    suite._reset_review(b.ctx)
    after = set(json.loads(registry.read_text(encoding="utf-8"))["notebooks"])
    folders = [n for n in ("harbor", "orchard") if (b.ctx["sandbox"] / "notebooks" / n).exists()]
    report(names - after == {"harbor", "orchard"} and not folders, "both rows and both folders",
           f"{names - after} {folders}")
    del boxes["page-talk-tie"]


if __name__ == "__main__":
    sys.exit(run_tests({n: f for n, f in globals().items() if n.startswith("test_") and callable(f)}))
