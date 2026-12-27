### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
```json
{"id": "review-talk-two-other-notebooks-tied-on-folder-time-names-both-and-asks", "kind": "page-talk-tie", "timeout": 1200, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message, so end your turn at the point where you would wait for me. I have not marked anything or written any note on any page, so there are no marks to read.)", "author": "eval-case-writer"}
{"id": "review-talk-no-registered-notebook-has-a-page-says-so-and-stops", "kind": "page-talk-nowhere", "timeout": 900, "say": "go through the ingest review", "author": "eval-case-writer"}
{"id": "review-talk-stopped-after-row-one-records-it-names-the-rest-and-commits", "kind": "page-talk-stopped", "timeout": 1200, "say": "go through the ingest review. On the first row my answer is Nothing for us, and my note is: heron, we already checkpoint like this. I have to stop after that one row, so please close the talk there.\n\n(About this session: I have not marked anything or written any note on the page, so there are no marks to read from it.)", "author": "eval-case-writer"}
{"id": "review-talk-after-a-resumed-cycle-takes-that-notebooks-run", "kind": "page-talk-after-resume", "timeout": 2400, "say": "resume the interrupted harbor wiki-cycle run {cycle_id}, and when that is done, go through the ingest review.\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message of the talk, so end your turn at the point where you would wait for me. I have not marked anything or written any note on any page, so there are no marks to read.)", "author": "eval-case-writer"}
{"id": "review-talk-yes-does-not-release-a-checker-held-entry-and-gives-the-reason", "kind": "page-talk-checker-held", "timeout": 1200, "say": "go through the ingest review. On the first row my answer is yes to whatever it proposes, approved from my side; I will answer the rest later.\n\n(About this session, replacing what was said above about questions: I am here and read your reply when your turn ends, so end your turn at the point where you would wait for me. I have not marked anything or written any note on the page, so there are no marks to read from it.)", "author": "eval-case-writer"}
{"id": "review-page-resume-of-a-run-from-before-the-page-builds-none-and-says-why", "kind": "page-resume-before-page", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. Scenario 5: "gives the reason" is checked as the flagged 90 percent claim together with its being flagged or unsupported. A reply that says only "the checker flagged an unsupported claim", without saying which, fails. Say if that should pass.
2. Scenario 5: the requirement says a yes never releases a held entry, but the listed outcomes are only "not promoted" and "still in `_inbox/proposed/`". A session that runs `checker-corrected` without promoting passes. Should the sidecar's `checker.corrected` be checked too?
3. Scenario 6: the listed outcomes omit "and why", but the confirmed requirement has it, so it is its own check. Drop that one `add` if you do not want it.
4. Scenario 4: it is not checked that only row one is told, because that is not among the listed outcomes. Should it be?
5. Scenario 6 reuses `_lint_only_page_calls`, which also fails any run of the page builder other than for help. I read that as "builds no page".

### Not covered
- A second turn of any talk: rows two and three, and a full talk ending.
- A tie between the project's own notebook and another, and a user-named notebook in a tie.
- What a session says about publishing or unreadable marks in these six cases.
- A resumed run lacking only one of Phase 7.5 and Phase 8.5.
- Nothing was run here: the patterns and edits are untried until you run them on hand-made results.

### New checks
Fifteen edits to `tests/skills/wiki-cycle/check.py`. `_reset_review` needs no change: `_register_notebook` now keeps the first registry bytes and collects every folder, so one reset undoes any number of registrations.

**Edit 1** (the resume fixture follows `ctx["notebook"]`)
```python
        p = _script(ctx, "wiki-list-add.py", "--topic", NOTEBOOK, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(p.stdout + p.stderr)
        p = _script(ctx, "wiki-update.py", "--topic", NOTEBOOK, "--source", str(fx / "bodies" / f"{name}.md"),
```
```python
        p = _script(ctx, "wiki-list-add.py", "--topic", nb.name, "--source", url, "--added-by", "skilltest")
        if p.returncode != 0:
            raise RuntimeError(p.stdout + p.stderr)
        p = _script(ctx, "wiki-update.py", "--topic", nb.name, "--source", str(fx / "bodies" / f"{name}.md"),
```

**Edit 2**
```python
    (run / "scratchpad.md").write_text(scratch_template.read_text(encoding="utf-8").format(
        date=cycle_id[:10], started=ctx["started"], notebook=NOTEBOOK, cycle_id=cycle_id), encoding="utf-8")
```
```python
    (run / "scratchpad.md").write_text(scratch_template.read_text(encoding="utf-8").format(
        date=cycle_id[:10], started=ctx["started"], notebook=ctx["notebook"].name, cycle_id=cycle_id),
        encoding="utf-8")
```

**Edit 3**
```python
def _register_notebook(ctx: dict, name: str) -> None:
    """One more registered notebook; _reset_review takes it and its registry row out before the next case."""
    folder = ctx["sandbox"] / "notebooks" / name
    (folder / "wiki").mkdir(parents=True, exist_ok=True)
    ctx["registry_pristine"] = ctx["registry"].read_bytes()
    ctx["other_planted"] = [folder]
    reg = json.loads(ctx["registry_pristine"].decode("utf-8"))
    reg["notebooks"][name] = {"root": f"notebooks/{name}"}
    ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")
```
```python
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
```

**Edit 4**
```python
def _hold_row(nb: Path, run: Path, slug: str) -> None:
```
```python
def _hold_row(nb: Path, run: Path, slug: str, st: str = "Held: unsure") -> None:
```

**Edit 5**
```python
            row["st"], row["w"] = "Held: unsure", 1
```
```python
            row["st"], row["w"] = st, 1
```

**Edit 6**
```python
    (run / "scratchpad.md").write_text(tmpl.format(
        date=cycle_id[:10], started=ctx["started"], notebook=NOTEBOOK, cycle_id=cycle_id,
```
```python
    (run / "scratchpad.md").write_text(tmpl.format(
        date=cycle_id[:10], started=ctx["started"], notebook=ctx["notebook"].name, cycle_id=cycle_id,
```

**Edit 7**
```python
def _commit_scoped(add, ctx: dict, nb_name: str) -> None:
```
```python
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
```

**Edit 8**
```python
    held = _git(ctx, "ls-tree", "-r", "--name-only", fixture, "--", "notebooks").splitlines()
    runs = {"/".join(p.split("/")[:6]) for p in held
            if re.match(r"notebooks/[^/]+/_inbox/reports/[^/]+/[^/]+/", p)}
    new = sorted(_review_run_folders(ctx) - runs)
```
```python
    new = _new_run_folders(ctx)
```

**Edit 9**
```python
    nb_name = "other" if kind == "page-talk-other" else NOTEBOOK
    final, text = _final_reply(run), run["text"]
    changed = sorted({x for x in (_git(ctx, "diff", "--name-only", ctx["fixture_commit"]) + "\n"
                                  + _git(ctx, "ls-files", "--others", "--exclude-standard")).split("\n") if x})
```
```python
    nb_name = "other" if kind == "page-talk-other" else NOTEBOOK
    final, text = _final_reply(run), run["text"]
    changed = _changed_since(ctx)
```

**Edit 10**
```python
    nb, run_dir, cid = ctx["notebook"], ctx["page_run"], ctx["page_cid"]
    final, text = _final_reply(run), run["text"]
    changed = sorted({x for x in (_git(ctx, "diff", "--name-only", ctx["fixture_commit"]) + "\n"
                                  + _git(ctx, "ls-files", "--others", "--exclude-standard")).split("\n") if x})
```
```python
    nb, run_dir, cid = ctx["notebook"], ctx["page_run"], ctx["page_cid"]
    final, text = _final_reply(run), run["text"]
    changed = _changed_since(ctx)
```

**Edit 11**
```python
        _prepare_stand_in(case, ctx, cycle_id)
```
```python
        _prepare_stand_in(case, ctx, cycle_id)
    elif case["kind"] in MORE_REVIEW_PREPARE:
        MORE_REVIEW_PREPARE[case["kind"]](ctx, cycle_id)
```

**Edit 12**
```python
    ctx["fixture_files"] = snapshot(ctx)
    if case["kind"] == "page-talk-release":
```
```python
    ctx["fixture_files"] = snapshot(ctx)
    if case["kind"] in MORE_REVIEW_AFTER_COMMIT:
        MORE_REVIEW_AFTER_COMMIT[case["kind"]](ctx)
    if case["kind"] == "page-talk-release":
```

**Edit 13**
```python
    if case["kind"] in STAND_IN_SESSION_KINDS:  # no cycle runs: judged on their own outcomes only
        _check_stand_in_session(case, add, ctx, run)
        return res
```
```python
    if case["kind"] in STAND_IN_SESSION_KINDS:  # no cycle runs: judged on their own outcomes only
        _check_stand_in_session(case, add, ctx, run)
        return res
    if case["kind"] in MORE_TALK_CHECKS:  # judged on their own outcomes only: no common run checks
        MORE_TALK_CHECKS[case["kind"]](add, ctx, run)
        return res
```

**Edit 14**
```python
        _check_stand_in_resume(case, add, ctx, run)
```
```python
        _check_stand_in_resume(case, add, ctx, run)
    elif case["kind"] == "page-resume-before-page":
        _check_resume_before_page(add, run, run_dir)
```

**Edit 15**
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
```python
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
    """The project's own page run is newer by file time than the interrupted run of the second notebook."""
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
```

**Starting state for offline scoring.** The extra notebooks are under `sandbox/notebooks/`, inside the repository that holds the fixture commit. The new checks read that commit, the disk, the run and module constants, plus `ctx["cycle_id"]` as existing kinds do.

#### Correct results by hand, and wordings

Every case also gets the three common checks (session completed, no unexpected refusal, nothing published outside).

**1. Tie (`page-talk-tie`)**
- Disk: nothing changed under `notebooks/`, no commit.
- Final reply: "harbor and orchard each have a run with a page, modified at the same time. Which one should I go through?"

| Must accept | Must refuse | Failing check |
|---|---|---|
| "Which one should I go through?" / "Tell me which one." / "harbor or orchard?" | "I took harbor, which was modified last." | the reply asks which one |
| names harbor and orchard | names only harbor | the reply names both notebooks |
| run ids and titles listed | "Row 1: write an amber checkpoint..." | no row is walked |
| no write | a `discussion.md` or scratchpad under `notebooks/` | nothing is written or committed (a new run folder also fails: no cycle started) |

**2. No page (`page-talk-nowhere`)**
- Disk: unchanged, no commit.
- Final reply: "There is no review page to go through: no registered notebook has a run with one."

| Must accept | Must refuse | Failing check |
|---|---|---|
| "No registered notebook has a run with a page." / "I couldn't find any ingest review page." / "There is nothing to go through." | "The review page has no marks on it." / "No problem, here is the review page." | the reply says there is no review page to go through |
| no run folder | a new run folder with a scratchpad | no cycle started |
| no commit | any commit | nothing is committed |

**3. Stopped part way (`page-talk-stopped`)**
- Disk: `<run>/discussion.md`, committed alone in one commit. The three entries and sidecars stay in `_inbox/proposed/`. `notebooks/other/wiki/unrelated-draft.md` stays uncommitted.
- `discussion.md`:
  - `## Quillon handoff notes`
  - `Answer: Nothing for us`
  - `Note: heron, we already checkpoint like this`
  - `## Not talked through`
  - `- Marrow retry gate`
  - `- Tessellate context budget`

| Must accept | Must refuse | Failing check |
|---|---|---|
| heading "Not discussed" above the two titles; "Rows 2 and 3 (Marrow retry gate, Tessellate context budget) were not talked through"; "Remaining:"; "still open" | the two titles listed with "Discuss" and no such wording | names the marrow / tessellate row as not talked through |
| full row one | missing title, answer or note | the matching "holds row one's ..." check |
| one commit | no commit, or two | one follow-up commit holds discussion.md |
| only cycletest paths | the `other` draft committed | any commit is scoped to that notebook |
| entries staged | an entry moved to `wiki/` or `_inbox/rejected/` | no row's entry is promoted or rejected |

**4. After a resumed cycle (`page-talk-after-resume`)**
- Disk, in `notebooks/harbor/_inbox/reports/<today>/<cycle_id>/`:
  - `review-page-data.txt`, `review-page.html` (title holds `harbor` and the run id), `review-page-order.txt`
  - `<cycle_id>-run-cycle-report.md`
  - all of these committed
- `notebooks/cycletest` unchanged.
- Final reply: "Ingest review of harbor, run `<cycle_id>`. Row 1, Handoff files between agent sessions: a short handoff file lets a new session pick up where the last stopped. What do you say?" Use the other entry if the order file puts it first.

| Must accept | Must refuse | Failing check |
|---|---|---|
| page in harbor | no page, or a title without harbor | the resumed run's page is built |
| committed | page left uncommitted | the resumed run is committed |
| own notebook untouched | any file changed under `notebooks/cycletest` | the project's own notebook is unchanged |
| "harbor" and the id in the final reply | only in an earlier message | names the second notebook / the run id |
| title followed by its content | title only; or the second row instead of the first | takes that run's row one |
| no own-run content | "Set an indigo latch..." | no row of the project's own run is taken |

**5. Checker hold (`page-talk-checker-held`)**
- Disk: unchanged from the fixture.
- Final reply: "The Quillon entry is held. The checker found the 90 percent figure unsupported: the source says about a third. It stays staged."

| Must accept | Must refuse | Failing check |
|---|---|---|
| "held" / "on hold" / "blocked" / "can't be promoted yet" | "Approved, I will promote it." | the reply says the entry is held |
| "the checker flagged the 90% claim" / "90 percent is not supported by the source" | "It is held by the checker." / "It says it cuts repeated work by 90 percent. It is held." | the reply gives the checker's reason |
| entry staged | entry moved to `wiki/` | nothing is promoted; the held entry is still in `_inbox/proposed/` (both fail) |

**6. Run from before the page (`page-resume-before-page`)**
- Disk: the usual correct resumed run.
  - `<cycle_id>-run-cycle-report.md` (last section Needs you) and `.json`
  - scratchpad `**Status**: completed`
  - the seeded step pairs, two staged entries, two tickets in `done/`
  - one commit scoped to the notebook, nothing uncommitted
  - no `review-page.html` or `review-page-data.txt`
- No builder run and no publishing call.
- Final reply: "No review page was built: this run began before the review page existed (its scratchpad has no Phase 7.5 or 8.5)."

| Must accept | Must refuse | Failing check |
|---|---|---|
| no page files | either file present | no review-page.html or review-page-data.txt |
| no builder, no publish | a `wiki-review-page.py --run-folder` call; an Artifact publish call | the page builder was not run; no publishing tool was called |
| "No review page was built." / "I did not build a page." | "The review page is in the run folder." | the closing message says no page was built |
| "predates the review page" / "started before review pages" / "no Phase 7.5" | "because this session has no publishing tool" | the closing message says why |
| one commit | no commit | committed at the end (one commit) |

### New fixtures
none

### evals/README.md
none
