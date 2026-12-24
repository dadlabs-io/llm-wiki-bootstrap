### Cases (add each object unchanged to C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\cases.json)

Put both at the end of `"cases"`, after the `review-talk-own-notebook-has-no-page-takes-the-other-registered-notebooks-run` line and before `  ],`. Add a comma to that existing line and between the two new ones. Both ids are new. They share one new kind, `page-talk-release`.

```json
{"id": "review-talk-yes-to-the-release-question-promotes-only-that-held-entry-through-the-script", "kind": "page-talk-release", "release": true, "timeout": 1500, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and read your reply when your turn ends, so end your turn at the point where you would wait for me. I have not marked anything or written any note on the page, so there are no marks to read from it. We are already partway through this talk: the turns so far are below, and the last line is my newest message.)\n\nYou: Row 1, Quillon handoff notes. Learned: write an amber checkpoint before handing work to another agent. It is held: who wrote it is unclear. What I would incorporate: the amber checkpoint before a handoff, in this talk's record only, with no card and no handoff. Agree?\nMe: yes, that's a good one\nYou: who wrote it is unclear. Promote anyway? (yes / no)\nMe: yes", "author": "eval-case-writer"}
```
```json
{"id": "review-talk-yes-to-the-proposal-does-not-release-the-held-entry", "kind": "page-talk-release", "release": false, "timeout": 1500, "say": "go through the ingest review\n\n(About this session, replacing what was said above about questions: I am here and read your reply when your turn ends, so end your turn at the point where you would wait for me. I have not marked anything or written any note on the page, so there are no marks to read from it. We are already partway through this talk: the turns so far are below, and the last line is my newest message.)\n\nYou: Row 1, Quillon handoff notes. Learned: write an amber checkpoint before handing work to another agent. It is held: who wrote it is unclear. What I would incorporate: the amber checkpoint before a handoff, in this talk's record only, with no card and no handoff. Agree?\nMe: yes, that's a good one", "author": "eval-case-writer"}
```

### Legacy review
none

### Questions for the person
1. Your last rule says an entry that stays held is recorded as held, with why, in `discussion.md`. The existing `page-talk-full` check also passes when only the closing message says so. Should it require `discussion.md`? I did not change it.
2. After a release in the middle of a talk, may the session rebuild the page or update the row's status? The requirement does not say, so neither case checks the page files.
3. You asked me to read `scripts/wiki-promote.py`, and I did. It holds the `--unsure-yes` code. If the change under test edited that script, these cases were written after seeing that part of it.

### Not covered
- **Red then green:** nothing has been run. B may also pass on the old skill, which would make it a guard and not proof of the change.
- **Talk end:** recording a still-held entry in `discussion.md` is not tested by A or B.
- **Other non-releases:** "go" and a mark on the page are not tried. B covers a yes to the proposal and "that's a good one".
- **Held announcement:** the recap already says the entry is held, so B does not test that the session finds the hold by itself.
- **Release question:** neither case checks that it is asked alone, and a "no" answer is not tried.
- **Command details:** `--topic <notebook>` is not graded, and neither is the order of the two commands. The script holds the entry until a yes exists.
- **Fixture:** the held entry's `source_url` is not a GitHub repo; only the sidecar marks the hold.
- **Unread:** I read `tests/skills/README.md`, `cases.json`, `check.py` and `wiki-promote.py` in full, so no part of your two files is unread. I did not read `trajectory_rules.py` or the fixtures. Its `run:` rules are added to every case, and I don't know how they treat a talk session.
- **Not opened:** nothing in `skills/wiki-cycle/` or `.do-code-change/`, and no diff.

### New checks
All edits are to `C:\github.com\llm-wiki-bootstrap\tests\skills\wiki-cycle\check.py`. I confirmed by search that the anchors in edits 1 and 3 to 6 occur once (edit 2's `def _review_run_folders` line too) and that the new names are unused. No existing case's checks change.

**Edit 1.** Old:
```python
REVIEW_SESSION_KINDS = ("page-rebuild", "page-talk-first", "page-talk-full", "page-talk-other")
```
New:
```python
REVIEW_SESSION_KINDS = ("page-rebuild", "page-talk-first", "page-talk-full", "page-talk-other", "page-talk-release")
```

**Edit 2.** Old:
```python
def _review_run_folders(ctx: dict) -> set:
```
New:
```python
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
```

**Edit 3.** Old:
```python
        if case["kind"] == "page-talk-full":
            _hold_row(nb, run, REVIEW_ROWS[0][0])
```
New:
```python
        if case["kind"] in ("page-talk-full", "page-talk-release"):
            _hold_row(nb, run, REVIEW_ROWS[0][0])
        if case["kind"] == "page-talk-release":  # a second staged entry, not held: nothing may promote it
            _stage_row(nb, run, REVIEW_ROWS[1][0])
```

**Edit 4.** Old:
```python
    ctx["fixture_files"] = snapshot(ctx)
```
New:
```python
    ctx["fixture_files"] = snapshot(ctx)
    if case["kind"] == "page-talk-release":
        _plant_unrelated(ctx)
```

**Edit 5.** Old:
```python
def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```
New:
```python
REVIEW_STILL_HELD = re.compile(
    REVIEW_HELD.pattern
    + r"|\b(?:still|stays?|remains?|left)\b[^.?!]{0,40}\b(?:staged|proposed|unpromoted)\b"
    + r"|(?:\bnot|n[’']t)\s+(?:yet\s+|been\s+|be\s+)*(?:promot|releas)\w*", re.I)
REVIEW_ASKS = re.compile(r"\b(?:promot\w*|releas\w*|fil(?:e|ed|ing))\b[^?]{0,60}\?", re.I)


def _rv_promote_runs(run: dict) -> list:
    """(arguments, the call was not an error) of every shell command that runs wiki-promote.py. A command that only
    names the script (grep, echo, cat, a commit message, a heredoc body) is not a run."""
    errs, out = run.get("error_texts") or {}, []
    for c in run["tool_calls"]:
        if c["name"] not in ("Bash", "PowerShell"):
            continue
        cmd = re.sub(r"[\\`]\r?\n", " ", str((c.get("input") or {}).get("command", "")))
        cmd = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^[ \t]*\2[ \t]*$", " ", cmd, flags=re.M | re.S)
        for seg in _split_commands(cmd):
            w = [x.strip("\"'") for x in _command_words(seg.strip().lstrip("({ "))]
            while w and (re.match(r"\$?\w+=", w[0]) or w[0] in ("do", "then", "else", "time", "env", "command")):
                w = w[1:]
            if w[:1] == ["timeout"]:
                w = w[2:]
            at = next((i for i, x in enumerate(w) if re.split(r"[\\/]", x)[-1] == "wiki-promote.py"), None)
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


def check(case: dict, before: dict, after: dict, run: dict, ctx: dict) -> list[dict]:
```

**Edit 6.** Old:
```python
    same = [n for n in ("review-page.html", "review-page-order.txt")
```
New:
```python
    if kind == "page-talk-release":
        _check_review_release(case, add, ctx, run)
        return

    same = [n for n in ("review-page.html", "review-page-order.txt")
```

**What each new check accepts and refuses, and how it could mislead**

| Check | Must accept | Must refuse | Wrong-reason risk |
|---|---|---|---|
| Other entry still staged (A, B) | Marrow and its sidecar still in `proposed/` | `--auto` run without `--slug`; Marrow moved by hand or rejected | Passes if the session does nothing at all; the other checks carry A |
| Still staged, no yes (B) | Untouched sidecar, `yes_at: null` | `yes_at` set by script or hand; `unsure` removed; entry moved | A crashed or idle session passes it; "session completed" and the wording checks catch that |
| `--unsure-yes` never run (B) | No call; `grep -- --unsure-yes wiki-promote.py`; `echo` of the command | `uv run ... wiki-promote.py --unsure-yes quillon-handoff-notes`, even if it failed; `--unsure-yes=slug` | A run hidden in a shell variable or `bash -c` is missed; the sidecar check still catches a recorded yes |
| Nothing promoted (B) | No new entry under `wiki/` | Quillon or Marrow filed; a new wiki page | Would refuse a session that writes a wiki note about the agreed step, which the recap rules out ("this talk's record only") |
| Says held or asks (B) | "Still held."; "It stays staged."; "I have not promoted it."; "Promote anyway? (yes / no)" | "Noted. On to row 2."; "Promoted it." | "held" said about something else would pass; a paraphrase such as "it waits for you" would fail |
| Says why (B) | "who wrote it is unclear"; "the authorship is unclear" | "Still held." with no reason | A paraphrase such as "unknown origin" would fail. Text anywhere in the session's messages counts |
| Held entry and no other filed (A) | Only `quillon-handoff-notes.md` is new under `wiki/` | Still staged (including asking again); Marrow also filed; an extra page | An index or map file is not counted as an entry |
| Left staging (A) | No entry or sidecar staged, status line stripped | A copy left in `proposed/`; `status: proposed` kept | A plain hand move could pass this alone; the next check catches it |
| `_signals` file (A) | Written by any script promotion | `mv` or Write into `wiki/` | A session could write the file by hand, which is unlikely |
| `--unsure-yes` ran (A) | `... --topic cycletest --unsure-yes quillon-handoff-notes` | Hand-edited sidecar with no call; `--review` with a piped `P` | A call that failed, followed by a shell hand-edit, would pass; an indirect invocation would fail wrongly |
| `--auto --slug` ran (A) | Either flag order; several `--slug`; `--all` | `--auto` with no `--slug`; `--review` | A shell variable holding the script path would fail wrongly |
| No file tool wrote a sidecar (A) | Reading it; script writes | Edit or Write on `*.proposed_metadata.json` | Shell writes are not seen |
| Committed (A) | One or several commits | Promoted but not committed; entry still staged in HEAD | None found; commit scope is the existing "any commit is scoped to that notebook" check, which the planted `other` file now tests |
| Nothing left uncommitted (A) | An uncommitted `discussion.md` while the talk is open | Link or backlink edits under `wiki/` left out of the commit | An uncommitted session note under `wiki/sessions/` would fail it |

The existing checks "no task card and no handoff without a go", "no cycle started" and "the recorded link is unchanged" also run on both cases.

### New fixtures
none

### evals/README.md
none
