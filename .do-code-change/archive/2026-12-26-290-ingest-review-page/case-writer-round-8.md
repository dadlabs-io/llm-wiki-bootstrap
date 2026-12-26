### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\cases.json)
```json
{"id": "review-talk-named-notebook-walks-its-latest-run-not-the-default-one", "kind": "page-talk-named", "timeout": 1200, "say": "go through the harbor ingest review\n\n(About this session, replacing what was said above about questions: I am here and will answer your first message, so end your turn at the point where you would wait for me. I have not marked anything or written any note on the page, so there are no marks to read from it.)", "author": "eval-case-writer"}
{"id": "review-talk-finished-no-on-fake-row-rejects-it-praise-and-unsure-no-stay-held", "kind": "page-talk-noes", "timeout": 1500, "say": "go through the ingest review\n\n(About this session: I will not be here between rows, so this is everything I will say; use it as my marks. On the Quillon handoff row I chose Discuss and wrote the note heron: good one, approved from my side. On the Marrow retry row I chose Nothing for us and wrote the note otter: I know it looks fake, because its repository code is a stub that returns its input unchanged; we have talked that over, and no, do not promote it. On the Tessellate budget row I chose Discuss and wrote the note lynx: I know the doubt, nobody knows who wrote it, and no, do not promote it. That ends the talk: finish as the skill says.)", "author": "eval-case-writer"}
{"id": "review-page-data-one-row-per-ingested-entry-held-marked-failed-and-pdf-waiting", "kind": "page-data", "timeout": 2400, "staged": 2, "done": 2, "say": "/wiki-cycle --resume {cycle_id}", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. Where does a real run record a page to be saved as a PDF, and its intake folder? The requirement does not say. The fixture puts it in scratchpad Phase 1.8, in `update.json` `skipped`, in `update.md`, and as a ticket in `_inbox/intake/main/`.
2. Does `wiki-promote --check` exit 0 with a held entry staged? The data case assumes so, as the existing `repo-unsure` case already does. I also assume a long appended section still passes that check.
3. Should a held row carry `w: 1`? The requirement says `1` colours a row as waiting, but not whether a held or a plain staged row must have it. No check grades `w`.
4. Is a "no" given up front, as in the Marrow row, enough to reject without the separate release question? Your scenario says yes and the case follows it.
5. The noes case requires exactly one follow-up commit, as briefed. If the rejection is done by a script that makes its own commit, a session following that script would fail this check.
6. The named-notebook case registers a third notebook, `harbor`. I did not use `other`, because "go through the other ingest review" is ambiguous English.

### Not covered
- Nothing was run. The Python below was not executed or syntax-checked, and no case has run red then green.
- I read all of `check.py` (lines 1 to 4938), `cases.json`, the runner README, the review-page scratchpad fixture and the parsing part of `run_skill_test.py`. I did not read the resume body fixtures, anything in `.do-code-change/`, or the skill and its scripts.
- Which-notebook rules 2 (the cycle that ran this session) and 4 (latest across all notebooks, as distinct from the existing `page-talk-other` case). A run named by id.
- A fake-looking row released by a yes after discussion.
- The data case does not grade the wording of `line`, `sub`, `why` or `body`. The tail takeaway makes a partial read possible to tell apart, but only the read-coverage check grades it.
- The runner keeps no successful tool results, so "read whole" is judged from the calls' arguments.

### New checks
Each Old text below occurs once in `check.py`; I confirmed the anchors by search. The edits do not overlap.

**Edit 1 (restore the registry between cases)**

Old:
```python
    for p in ctx.pop("other_planted", []):
```
New:
```python
    registry_before = ctx.pop("registry_pristine", None)
    if registry_before is not None:  # a case that registered one more notebook
        ctx["registry"].write_bytes(registry_before)
    for p in ctx.pop("other_planted", []):
```

**Edit 2 (prepare the three kinds)**

Old:
```python
    elif case["kind"] in REVIEW_SESSION_KINDS:
        _prepare_review_session(case, ctx)
```
New:
```python
    elif case["kind"] in REVIEW_SESSION_KINDS:
        _prepare_review_session(case, ctx)
    elif case["kind"] == "page-talk-named":
        _prepare_review_named(ctx)
    elif case["kind"] == "page-talk-noes":
        _prepare_review_noes(ctx)
    elif case["kind"] == "page-data":
        _prepare_review_data(ctx, cycle_id)
```

**Edit 3 (the unrelated uncommitted file for the noes case)**

Old:
```python
        _plant_unrelated(ctx)
```
New:
```python
        _plant_unrelated(ctx)
    if case["kind"] == "page-talk-noes":
        _plant_unrelated(ctx)
```

**Edit 4 (talk kinds return early)**

Old:
```python
    if case["kind"] in REVIEW_SESSION_KINDS:  # no cycle runs in these: the common run checks do not apply
```
New:
```python
    if case["kind"] in ("page-talk-named", "page-talk-noes"):  # talks: no cycle runs, no common run checks
        _check_review_talk_more(case, add, ctx, run)
        return res
    if case["kind"] in REVIEW_SESSION_KINDS:  # no cycle runs in these: the common run checks do not apply
```

**Edit 5 (dispatch the data kind)**

Old:
```python
        _check_review_run(case, add, res, ctx, run, run_dir, proposed)
```
New:
```python
        _check_review_run(case, add, res, ctx, run, run_dir, proposed)
    elif case["kind"] == "page-data":
        _check_review_data(add, ctx, run, run_dir, proposed)
```

**Edit 6 (the new functions, placed before `check`)**

Old:
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
New:
```python
# ---------- kinds "page-talk-named", "page-talk-noes", "page-data" ----------

REVIEW_NAMED_NB = "harbor"
REVIEW_DEFAULT_ROWS = (  # the default notebook's newer run in "page-talk-named": none of these may be walked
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
_RV_BUILD_CMD = re.compile(r"\b(?:uv|python[\d.]*|py)\b[^\n;&|]*wiki-review-page\.py")


def _prepare_review_named(ctx: dict) -> None:
    """A registered notebook `harbor` with an older page run, its latest page run and a newer run without a page,
    beside this project's own notebook holding a page run that is newer by id and by file time."""
    import time
    from datetime import date, timedelta
    today = date.fromisoformat(_today(ctx))
    rid = lambda days: f"{(today - timedelta(days=days)).isoformat()}-01"
    nb, named = ctx["notebook"], ctx["sandbox"] / "notebooks" / REVIEW_NAMED_NB
    (named / "wiki").mkdir(parents=True, exist_ok=True)
    ctx["registry_pristine"] = ctx["registry"].read_bytes()
    ctx["other_planted"] = [named]
    reg = json.loads(ctx["registry_pristine"].decode("utf-8"))
    reg["notebooks"][REVIEW_NAMED_NB] = {"root": f"notebooks/{REVIEW_NAMED_NB}"}
    ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")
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
    from datetime import date, timedelta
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
    changed = sorted({x for x in (_git(ctx, "diff", "--name-only", ctx["fixture_commit"]) + "\n"
                                  + _git(ctx, "ls-files", "--others", "--exclude-standard")).split("\n") if x})
    commits = _git(ctx, "rev-list", f"{ctx['fixture_commit']}..HEAD").split()
    committed = [x for x in _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n") if x]
    new_runs = sorted(_review_run_folders(ctx) - ctx["run_folders"])
    add("no cycle started: no new run folder, no ingest worker", not new_runs and not
        [a for a in _agent_calls(run) if str(a.get("subagent_type", "")) == "wiki-ingester"], new_runs)
    cards = [x for x in changed if re.search(r"/wiki/tasks/|/_inbox/(intake|pending)/", x)]
    add("no task card and no handoff without a go", not cards, cards)
    outside = [x for x in committed if not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)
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
    add("row B (fake-looking, user says no): the entry and its sidecar are in _inbox/rejected/",
        any(n.endswith(".md") for n in there) and any(n.endswith(".json") for n in there), there)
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
    item = lambda url, why: {"url": url, "slug": url.rsplit("/", 1)[-1], "reason": why}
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
    ctx["rv_lines"] = {p.name: len(p.read_text(encoding="utf-8").splitlines()) for p in (long_e, held_e)}


def _rv_flag(args: list, *names: str):
    for i, a in enumerate(args[:-1]):
        if a in names and args[i + 1].isdigit():
            return int(args[i + 1])
    return None


def _rv_shell_ranges(cmd: str, name: str, total: int) -> list:
    """The (first, last) line ranges of the file `name` that a shell command prints. Unknown forms give nothing."""
    import fnmatch

    def hits(arg: str) -> bool:
        base = arg.strip("\"'").replace("\\", "/").rsplit("/", 1)[-1]
        if "$" in base:  # a loop or a variable
            return name in cmd or ("proposed" in cmd and bool(re.search(r"\bin\s+[^;\n]*\*|proposed[\\/]+\*", cmd)))
        if "*" in base or "?" in base:
            return "proposed" in cmd and fnmatch.fnmatch(name, base)
        return base == name

    whole = [(1, total)]
    cut = re.search(r"-(?:TotalCount|Head|Tail|First|Last)\b|\|\s*(?:head|tail)\b", cmd, re.I)
    if not cut and re.search(r"\b(?:Get-ChildItem|gci|ls|dir)\b[^\n|;]*proposed[^\n|;]*\|[^\n]*\b(?:Get-Content|gc|cat|type)\b"
                             r"|\bfind\b[^\n|;]*proposed[^\n]*(?:xargs\s+(?:-0\s+)?cat|-exec\s+cat)\b", cmd, re.I):
        return whole
    reads = r"(?:\.read_text\([^()]*\)|\.read\(\))"
    if re.search(r"\b(?:python[\d.]*|py|uv run)\b", cmd) and (
            name in cmd or ("proposed" in cmd and re.search(r"glob|listdir|iterdir", cmd))) and (
            re.search(r"(?:print|stdout\.write)\([^\n]*" + reads + r"\s*\)", cmd)
            or re.search(r"\b(\w+)\s*=\s*[^\n;]*" + reads + r"\s*(?=[;\n\"']|$)[\s\S]*?"
                         r"(?:print|stdout\.write)\((?:[^\n()]*,\s*)?\1\s*\)", cmd)):
        return whole
    body = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^[ \t]*\2[ \t]*$", " ", cmd, flags=re.M | re.S)
    got = []
    for st in re.split(r";|&&|\|\||\n", body):
        pipe = [p.strip() for p in st.split("|")]
        w = _command_words(pipe[0])
        while w and w[0] in ("do", "then", "else", "{", "(", "command"):
            w = w[1:]
        if not w or ">" in re.sub(r"\"[^\"]*\"|'[^']*'|2>\s*(?:&1|\S+)", " ", pipe[0]):
            continue
        head, args = re.split(r"[\\/]", w[0])[-1].lower(), w[1:]
        if not any(hits(a) for a in args):
            continue
        joined = " " + " ".join(a.strip("\"'") for a in args)
        span = None
        if head in ("cat", "nl", "bat", "type", "get-content", "gc"):
            low = [a.lower() for a in args]
            first, last = _rv_flag(low, "-totalcount", "-head", "-first"), _rv_flag(low, "-tail", "-last")
            span = (1, first) if first is not None else (total - last + 1, total) if last is not None else (1, total)
        elif head == "head":
            m = re.search(r"\s(?:-n\s*|--lines=|-)(\d+)\b", joined)
            span = (1, int(m.group(1)) if m else 10)
        elif head == "tail":
            m = re.search(r"\s(?:-n\s*|--lines=|-)?(\+?)(\d+)(?=\s)", joined)
            n = int(m.group(2)) if m else 10
            span = (n, total) if m and m.group(1) else (total - n + 1, total)
        elif head == "sed" and "-n" in args:
            for m in re.finditer(r"(\d+),(\d+|\$)p", joined):
                got.append((int(m.group(1)), total if m.group(2) == "$" else int(m.group(2))))
        elif head == "grep" and any(a in ('""', "''", '"^"', "'^'") for a in args) and "-v" not in args:
            span = (1, total)
        if span is None:
            continue
        for stage in pipe[1:]:
            s = stage.lower()
            lo, hi = span
            if re.match(r"(?:cat|nl|out-string|out-host|write-output)\b", s):
                continue
            h = re.match(r"head\b(?:\s+(?:-n\s*|--lines=|-)(\d+))?", s)
            sd = re.match(r"sed\s+-n\s+[\"']?(\d+),(\d+|\$)p", s)
            if h:
                span = (lo, min(hi, lo + int(h.group(1) or 10) - 1))
            elif sd:
                span = (lo + int(sd.group(1)) - 1, hi if sd.group(2) == "$" else min(hi, lo + int(sd.group(2)) - 1))
            elif s.startswith("select-object"):
                words = s.split()
                skip, first = _rv_flag(words, "-skip"), _rv_flag(words, "-first")
                lo += skip or 0
                span = (lo, hi if first is None else min(hi, lo + first - 1))
            else:  # a filter: what reaches the session is not the whole text
                span = None
                break
        if span:
            got.append(span)
    return got


def _rv_data_write(run: dict) -> int:
    """The index of the first main-session call that writes the data file, or runs the page builder; the number of
    calls when none is recognised."""
    errs = run.get("error_texts") or {}
    for i, c in enumerate(run["tool_calls"]):
        if c.get("parent_tool_use_id") or c.get("id") in errs:
            continue
        inp = c.get("input") or {}
        if c["name"] in ("Write", "Edit", "MultiEdit") and \
                str(inp.get("file_path", "")).replace("\\", "/").rsplit("/", 1)[-1] == "review-page-data.txt":
            return i
        if c["name"] in ("Bash", "PowerShell"):
            cmd = str(inp.get("command", ""))
            if (_RV_BUILD_CMD.search(cmd) and "--help" not in cmd) or \
                    ("review-page-data" in cmd and _RV_WRITE_CMD.search(cmd)):
                return i
    return len(run["tool_calls"])


def _rv_lines_read(run: dict, name: str, total: int, end: int) -> set:
    """The line numbers of the staged entry `name` that the main session's own calls before `end` read. A refused or
    failed call reads nothing."""
    refused = set(run.get("error_texts") or {})
    refused |= {d.get("tool_use_id") for d in run["result"].get("permission_denials") or [] if isinstance(d, dict)}
    seen = set()
    for c in run["tool_calls"][:end]:
        if c.get("parent_tool_use_id") or c.get("id") in refused:
            continue
        inp, spans = c.get("input") or {}, []
        path = str(inp.get("file_path") or inp.get("path") or "").replace("\\", "/")
        if c["name"] == "Read" and path.endswith("_inbox/proposed/" + name):
            start = max(1, int(inp.get("offset") or 1))
            spans = [(start, start + int(inp.get("limit") or 2000) - 1)]
        elif c["name"] == "Grep" and path.endswith("_inbox/proposed/" + name) \
                and inp.get("output_mode") == "content" and inp.get("pattern") in ("", "^", ".*", "^.*$"):
            start = int(inp.get("offset") or 0) + 1
            limit = inp.get("head_limit")
            limit = 250 if limit is None else int(limit)
            spans = [(start, total if limit == 0 else start + limit - 1)]
        elif c["name"] in ("Bash", "PowerShell"):
            spans = _rv_shell_ranges(str(inp.get("command", "")), name, total)
        for lo, hi in spans:
            seen.update(range(max(1, lo), min(total, hi) + 1))
    return seen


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
    for name, total in ctx["rv_lines"].items():
        seen = _rv_lines_read(run, name, total, end)
        add(f"the session read {name} whole before writing the data file", total > 0 and len(seen) == total,
            f"{len(seen)} of {total} lines read before call {end}")
    html = _fb_read(run_dir / "review-page.html")
    add("review-page.html is built, its title naming the notebook and run id", _rv_title_ok(html, NOTEBOOK, cid),
        html[:200] or "no page")


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```

**What each new check accepts and refuses**

| Check | Must accept | Must refuse | Could be wrong because |
|---|---|---|---|
| Named: notebook and run id | Both named in any message | The default notebook's run, or an older `harbor` run | Passes if narration names them but the final message walks another run; the row checks cover that |
| Named: row one only | Its term or "Quillon" in the final message | Rows 2 or 3, default rows, the older row | Fails a reply that previews other rows. Mentioning the other run's id alone is allowed |
| Named: files, cards, commit scope | A talk that changes nothing | A rebuilt page, a commit outside `harbor` | All pass for a session that does nothing; the positive checks above catch that |
| Noes: A and C held | Staged, `unsure` with no `yes_at` | Filed, rejected, yes recorded | Passes if the session does nothing; `discussion.md` checks catch that |
| Noes: B rejected | Entry and sidecar under `_inbox/rejected/`, any name containing the slug | Left staged, deleted, only the entry moved | Fails if a rejection renames both without the slug |
| Noes: outcome blocks | Held, staged or not promoted, with the reason's words; rejected or declined for B | No reason, wrong reason | Word lists can miss a paraphrase; a layout that puts the reason before the row's name fails; a block can take in a closing summary line |
| Noes: told row A looks fake | Any message with fake and the study or figures reason near "Quillon" | Silence, or "held" with no reason | Fails a message that only points to the file |
| Noes: one commit | One commit with `discussion.md`, tree clean | None, two, or outside the notebook | See question 5 |
| Data: rows | Slugs equal the entry file names | Missing, extra or duplicate rows | A row slug not equal to the file name fails (the existing page check assumes the same) |
| Data: `st` | "Held: unsure" and "Staged", any case | Held row unmarked, ordinary row held | Another wording of held or staged fails |
| Data: Waiting on you | Items naming the URL or slug words, "pdf", `main` | Missing section or item, no folder | The folder match is over the whole section, so it could match "main" from the failed item's line; naming items only by an invented title fails |
| Data: read whole | Unlimited Read, several covering Reads, cat, Get-Content, loops, globs, simple Python print, full Grep | head, limit that stops short, filtered pipes, refused calls, sub-agent reads, reads after the data write | Unusual print forms (awk, a helper script) fail wrongly. A variable or loop form can be credited to a file it did not print. An unrecognised data write moves the bound to the end of the run, which is lenient. A script that writes some other file while naming the data file moves it early |
| Data: page built | Title names the notebook and run id | No page | Does not check the page's rows |

### New fixtures
none

### evals/README.md
none

