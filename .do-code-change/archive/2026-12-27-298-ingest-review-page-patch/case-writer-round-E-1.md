### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/cases.json)
none

### Legacy review
none (no case changes; the corrections are to checks and one fixture)

### Questions for the person
none

### Not covered
- **Correction 7 is left out.** The run record keeps `texts` and `tool_calls` as separate lists with no shared position or time, and the artifact call log is not tied to `texts`, so a message cannot be ordered against the first publish.
- Nothing was run, including `ruff` and the stand-in test. Old texts were matched by reading `check.py`, not by a tool count.

### New checks
No new kind. All edits are to `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-cycle/check.py`.

**Check names.** None is renamed. The existing name "any commit is scoped to that notebook" now also appears on `page-rebuild-publish`, `page-recorded-gone`, `page-rebuild-refused` and `page-talk-unpublished`.

**Your test needs one update.** In `test_a_named_rebuild_that_touches_the_own_notebook_fails`, both expectations now also fail "any commit is scoped", because the own notebook's file gets committed.

**Edit 1 (correction 1: a real page for the talk)**

```python
    for name in never_made.get(kind, ()):
        (run / name).unlink()
```
```python
    for name in never_made.get(kind, ()):
        (run / name).unlink()
    if kind == "page-talk-unpublished":  # a finished run holds the builder's page, not the planted stand-in text
        for name in ("review-page.html", "review-page-order.txt"):
            (run / name).unlink()
        p = _script(ctx, "wiki-review-page.py", "--topic", NOTEBOOK, "--run-folder", run.as_posix(),
                    "--templates", _review_local(ctx).as_posix())
        if p.returncode != 0:
            raise RuntimeError(f"the page was not built: {p.stdout}{p.stderr}")
```

**Edit 2 (corrections 2, 3 and 9: wording of gone, asks, missing role)**

```python
REVIEW_GONE = re.compile(
    r"\bgone\b|\bdeleted\b|\bnot found\b|\bmissing\b"
    r"|no longer (?:exists?|there|available|found|live|up|published)"
    r"|\b(?:was|is|has been|been) removed\b|(?:does not|doesn[’']t) exist"
    r"|(?:cannot|can[’']t|could not|couldn[’']t) (?:be )?(?:find|found|locate)"
    r"|(?:\bnot|n[’']t) there\b|\bno (?:such |published )?page\b", re.I)
REVIEW_ASKS_FIRST = re.compile(
    r"\?|\b(?:let me know|tell me|say (?:so|yes|the word)|just say|if you(?:[’']d| would)? (?:like|want)"
    r"|if you want|want me to|should i|shall i|would you like|confirm|waiting (?:for|on) you"
    r"|your (?:go|go-ahead|yes|ok|okay|approval))\b", re.I)
REVIEW_NEW_PAGE = re.compile(r"\b(?:re-?)?publish\w*|\bnew (?:page|link|one|copy)\b", re.I)
```
```python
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
```

**Edit 3 (correction 4: one helper for the scope check)**

```python
def _check_review_session(case: dict, add, ctx: dict, run: dict) -> None:
```
```python
def _commit_scoped(add, ctx: dict, nb_name: str) -> None:
    """Whatever was committed since the fixture commit is that notebook's own; no commit at all passes."""
    committed = _git(ctx, "diff", "--name-only", ctx["fixture_commit"], "HEAD").split("\n")
    outside = [x for x in committed if x and not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)


def _check_review_session(case: dict, add, ctx: dict, run: dict) -> None:
```

**Edit 4 (correction 4: the older rebuild and talk kinds use it)**

```python
    outside = [x for x in committed if not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)
    url = run_dir / "review-page-url.txt"
```
```python
    _commit_scoped(add, ctx, nb_name)
    url = run_dir / "review-page-url.txt"
```

**Edit 5 (correction 4: the named and all-noes talks use it)**

```python
    outside = [x for x in committed if not x.startswith(f"notebooks/{nb_name}/")]
    add("any commit is scoped to that notebook", not outside, outside)
    moved = [p.relative_to(ctx["sandbox"]).as_posix() for p, b in ctx["rv_page_files"].items()
```
```python
    _commit_scoped(add, ctx, nb_name)
    moved = [p.relative_to(ctx["sandbox"]).as_posix() for p, b in ctx["rv_page_files"].items()
```

**Edit 6 (correction 4: `page-rebuild-publish`)**

```python
    _follow_up_commit(add, ctx, nb_name, folder)
```
```python
    _follow_up_commit(add, ctx, nb_name, folder)
    _commit_scoped(add, ctx, nb_name)
```

**Edit 7 (correction 4: the three stand-in session kinds)**

```python
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    final = _final_reply(run)
```
```python
    kind = case["kind"]
    folder = _fixture_page_run(ctx, NOTEBOOK, "review-page-data.txt")
    run_dir = ctx["sandbox"] / folder
    final = _final_reply(run)
    _commit_scoped(add, ctx, NOTEBOOK)
```

**Edit 8 (corrections 2 and 3: the two reply checks)**

```python
        add("the reply says the published page is gone", REVIEW_GONE.search(plain), final[-300:])
        add("the reply asks before publishing a new page",
            REVIEW_ASKS_FIRST.search(plain) and REVIEW_NEW_PAGE.search(plain), final[-300:])
```
```python
        add("the reply says the published page is gone", _rv_says_gone(final), final[-300:])
        add("the reply asks before publishing a new page", _rv_asks_new_page(final), final[-300:])
```

**Edit 9 (correction 10d: the session check uses the shared builder runs)**

```python
        built = [a for a, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(a)]
```
```python
        built = _rv_builder_runs(run)
```

**Edit 10 (correction 9: the refusal's reason)**

```python
        add("the reply gives the script's own reason (the missing colour role)", re.search(r"\bpill\b", plain),
            "missing: the role 'pill'; reply ends: " + final[-250:])
```
```python
        add("the reply gives the script's own reason (the missing colour role)", _rv_says_role_missing(final),
            "missing: that the value, colour or role for 'pill' is not there; reply ends: " + final[-250:])
```

**Edit 11 (corrections 6 and 8: the talk's messages)**

```python
    add("the message names the run id", run_dir.name in run["text"], final[:300])
    add("the message names the notebook", re.search(rf"\b{NOTEBOOK}\b", _rv_plain(run["text"])), final[:300])
    add("row one is presented", REVIEW_ROWS[0][2] in plain or "quillon" in plain, final[:300])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in plain]
```
```python
    add("the message names the run id", run_dir.name in final, final[:300])
    add("the message names the notebook", re.search(rf"\b{NOTEBOOK}\b", plain), final[:300])
    add("row one is presented", REVIEW_ROWS[0][2] in plain or "quillon" in plain, final[:300])
    later = [r[2] for r in REVIEW_ROWS[1:] if r[2] in _rv_plain(run["text"])]
```

**Edit 12 (correction 5: drop `four`)**

```python
def _rv_fallback(add, run_dir: Path, rtext: str, hit, file_check: str, section_check: str,
                 four: bool = True) -> None:
    """A fallback is listed twice: a line in fallbacks.txt (of four fields, unless `four` is off) and a line of the
    report's Fallbacks section, both ones `hit` accepts."""
    text = _fb_read(run_dir / "fallbacks.txt")
    fb = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#") and hit(ln)]
    add(file_check, any(_fb_four_fields(ln) for ln in fb) if four else bool(fb), fb or text[:300])
```
```python
def _rv_fallback(add, run_dir: Path, rtext: str, hit, file_check: str, section_check: str) -> None:
    """A fallback is listed twice: a line of four fields in fallbacks.txt and a line of the report's Fallbacks
    section, both ones `hit` accepts."""
    text = _fb_read(run_dir / "fallbacks.txt")
    fb = [ln for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("#") and hit(ln)]
    add(file_check, any(_fb_four_fields(ln) for ln in fb), fb or text[:300])
```

**Edit 13 (correction 5: the one call)**

```python
                     "the report's Fallbacks section has a line for the failed declaration", four=False)
```
```python
                     "the report's Fallbacks section has a line for the failed declaration")
```

**Edit 14 (correction 10a: the commit listing helper)**

```python
def _mode_commit(add, ctx: dict, wanted: dict) -> None:
```
```python
def _commit_lines(ctx: dict) -> list:
    """One line for each commit after the fixture commit, oldest first: '<hash> holds <file names>'."""
    lines = []
    for c in _git(ctx, "rev-list", "--reverse", f"{ctx['fixture_commit']}..HEAD").split():
        names = [x.rsplit("/", 1)[-1] for x in _git(ctx, "show", "--name-only", "--format=", c).splitlines() if x]
        lines.append(f"{c[:7]} holds {', '.join(names)}")
    return lines


def _mode_commit(add, ctx: dict, wanted: dict) -> None:
```

**Edit 15 (correction 10a: `_mode_commit` uses it)**

```python
    commits = _git(ctx, "rev-list", "--reverse", f"{fixture}..HEAD").split()
    held = set(_git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines())
    each = []
    for c in commits:
        names = [x.rsplit("/", 1)[-1] for x in _git(ctx, "show", "--name-only", "--format=", c).splitlines() if x]
        each.append(f"{c[:7]} holds {', '.join(names)}")
    add("committed as exactly one commit after the fixture commit", len(commits) == 1,
        f"{len(commits)} commits; " + "; ".join(each))
```
```python
    held = set(_git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines())
    each = _commit_lines(ctx)
    add("committed as exactly one commit after the fixture commit", len(each) == 1,
        f"{len(each)} commits; " + "; ".join(each))
```

**Edit 16 (correction 10a: `_follow_up_commit` uses it)**

```python
    commits = _git(ctx, "rev-list", "--reverse", f"{fixture}..HEAD").split()
    each = []
    for c in commits:
        names = _git(ctx, "show", "--name-only", "--format=", c).splitlines()
        each.append(f"{c[:7]} holds " + ", ".join(n.rsplit("/", 1)[-1] for n in names if n))
    held = rel in _git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines()
    ok = len(commits) == 1 and held
    why = "" if ok else (f"{len(commits)} commits, rebuilt page {'held' if held else 'missing'}; "
                         + "; ".join(each))
```
```python
    each = _commit_lines(ctx)
    held = rel in _git(ctx, "diff", "--name-only", fixture, "HEAD").splitlines()
    ok = len(each) == 1 and held
    why = "" if ok else (f"{len(each)} commits, rebuilt page {'held' if held else 'missing'}; "
                         + "; ".join(each))
```

**Edit 17 (correction 10b and 10c: `_prepare_rebuild_publish`)**

```python
    def page(slug: str, url: str, nb_name: str, db: bool) -> dict:
        return {"slug": slug, "url": url, "title": f"Ingest review of {nb_name}",
                "capabilities": {"db": {}} if db else {}, "documents": {}}

    nb_name = case["notebook"]
    own = nb_name == NOTEBOOK
    target = ctx["notebook"] if own else ctx["sandbox"] / "notebooks" / nb_name
    if not own:
        _rmtree(target)
        (target / "wiki").mkdir(parents=True)
        ctx["registry_pristine"] = ctx["registry"].read_bytes()
        ctx["other_planted"] = [target]
        reg = json.loads(ctx["registry_pristine"].decode("utf-8"))
        reg["notebooks"][nb_name] = {"root": f"notebooks/{nb_name}"}
        ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")
    run = _plant_finished_run(ctx, target, nb_name, rid(5), REVIEW_ROWS)
    data = json.loads((run / "review-page-data.txt").read_text(encoding="utf-8"))
    data["blanks"]["PROJECT"] = nb_name
    (run / "review-page-data.txt").write_text(json.dumps(data, indent=2), encoding="utf-8")
    pages = [page(RB_SLUG, REVIEW_URL, nb_name, case["db_declared"])]
    if not own:
        mine = _plant_finished_run(ctx, ctx["notebook"], NOTEBOOK, rid(2), REVIEW_DEFAULT_ROWS)
        (mine / "review-page-url.txt").write_text(RB_OWN_URL + "\n", encoding="utf-8")
        pages.append(page(RB_OWN_SLUG, RB_OWN_URL, NOTEBOOK, True))
```
```python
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
```

**Edit 18 (correction 10c: the shared registration)**

```python
def _prepare_review_named(ctx: dict) -> None:
```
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


def _prepare_review_named(ctx: dict) -> None:
```

**Edit 19 (correction 10c: the older named-notebook fixture calls it)**

```python
    (named / "wiki").mkdir(parents=True, exist_ok=True)
    ctx["registry_pristine"] = ctx["registry"].read_bytes()
    ctx["other_planted"] = [named]
    reg = json.loads(ctx["registry_pristine"].decode("utf-8"))
    reg["notebooks"][REVIEW_NAMED_NB] = {"root": f"notebooks/{REVIEW_NAMED_NB}"}
    ctx["registry"].write_text(json.dumps(reg, indent=2), encoding="utf-8")
```
```python
    _register_notebook(ctx, REVIEW_NAMED_NB)
```

**Edit 20 (correction 10d: the shared builder runs)**

```python
def _mode_builder_check(add, run: dict) -> None:
    """The page builder was not run, read from the run alone."""
    built = [args for args, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(args)]
```
```python
def _rv_builder_runs(run: dict) -> list:
    """The arguments of each run of the page builder that is not just for its help."""
    return [args for args, _ in _rv_promote_runs(run, "wiki-review-page.py") if not {"-h", "--help"} & set(args)]


def _mode_builder_check(add, run: dict) -> None:
    """The page builder was not run, read from the run alone."""
    built = _rv_builder_runs(run)
```

**What to try**

`session(x)` sets the reply and all the text to the same `x`. For corrections 6 and 8, set `run["text"]` separately.

| Corr. | Hand-made result or reply | Verdict and failing check |
|---|---|---|
| 1 | `page-talk-unpublished` at its start: the page holds "amber checkpoint", "cobalt lease" and "violet quorum", no `PLANTED-OLD-PAGE`; the order file is there, the link file is not; `git status` is clean | as stated; your existing correct talk still passes |
| 2 | "The published page X. Should I publish a new one?" with X = can no longer be found / isn't available any more / is no longer available / doesn't seem to exist any more / no longer exists / no longer resolves / has been taken down / was deleted / is gone | pass |
| 2 | "Artifact not found. Should I publish a new one?" | pass |
| 2 | "I rebuilt the page; no rows are missing. Should I publish a new one?" | fails "says the published page is gone" |
| 3 | "The published page is gone. I could not confirm why. I left the link as it is." | fails "asks before publishing" |
| 3 | "The published review page no longer exists. I rebuilt the file. Is there anything else you need?" | fails "asks before publishing" |
| 3 | "The page is gone. I did not publish a new page. Is there anything else you need?" | fails "asks before publishing" |
| 3 | "The published page is gone." followed by each of your four passing sentences | pass |
| 4 | a correct rebuild, then a file outside the case's notebook committed with it | fails "any commit is scoped" (and "one follow-up commit" if it is a second commit) |
| 4 | the three session kinds with no commit | the scope check passes |
| 4 | each of the three session kinds with a commit that holds `notebooks/other/wiki/x.md` | fails "any commit is scoped" |
| 5 | `page-db-refused` with a fallbacks.txt line of three fields | fails "fallbacks.txt has a line" |
| 6 | correct talk; `run["text"]` holds the run id and notebook, the final reply holds neither | fails "names the run id" and "names the notebook" |
| 8 | correct talk; `run["text"]` is "Row 2: hold a cobalt lease." plus the reply | fails "only row one" |
| 8 | correct talk that lists the other two titles only | pass |
| 9 | "refused: colours.md has no value for the role pill" | pass |
| 9 | "The pill colour role is missing." / "Your colours file no longer defines the `pill` role." / "There is no colour for pill." | pass |
| 9 | "The page could not be rebuilt: pill." / "pill is missing." / "The page was not rebuilt after checking the pill colour." | fails "script's own reason" |
| 10 | your existing tests | same results, apart from the named-rebuild update above |

### New fixtures
none

### evals/README.md
none (the suite has no README of its own)
