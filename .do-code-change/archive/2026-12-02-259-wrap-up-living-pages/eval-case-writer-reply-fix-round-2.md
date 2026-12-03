### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wrap-up/cases.json)
none. No case line changes. The four `living-final-check` cases keep their keys. Only `check.py` changes.

### Legacy review
This is a review of the six suggestions against the `living-final-check` check code and its helpers. I did not read the artifact's text. I read `tests/skills/README.md` and `check.py`, and Grepped `cases.json`. The long lines of `cases.json` were omitted in the Grep output, so I did not read the four cases' own text.

1. **Merge the two staged-entry entry points. Rewrite.**
   - Reason: `_check_staged_seeded` and `_check_staged_entries` run the same flow and differ only in one combined check versus five. Grep confirms the `set` form of `living` has no caller today, and the three callers pass nothing or a `str`.
   - Instead of dropping the set form and leaving two near-twins, I merged them. `_check_staged_entries` takes `living: str | set[str] | None` and a keyword-only `one_check: bool = False`.
   - The final-check functions call it with a set and `one_check=True`. The set form now has callers.
   - `_check_staged_seeded` is deleted.
   - Check names and order are unchanged in both modes.
2. **Replace the five-list tuple with named fields. Rewrite.** New class `StagedProblems(NamedTuple)` with fields `bad_gate`, `bad_fm`, `bad_src`, `missing_sidecar`, `bad_target`. The merged function reads the fields by name. The one-check mode still flattens them with `[m for part in problems for m in part]`, which gives the same list as before.
3. **Keyword arguments at the `_Final` construction site. Rewrite.** Done in `_check_living_final`. The field names are the existing ones.
4. **`add: Callable[..., None]`, `gate: ModuleType`. Rewrite.** This needs two new imports, which go in the import block (see 5). `check()`'s nested `add(name, ok, detail="")` fits `Callable[..., None]`. Whether pyright covers `tests/` is unverified, so see question 2.
5. **Move `from typing import NamedTuple` to the import block. Rewrite.**
   - It is now needed before line 749, because `StagedProblems` is defined there. `from __future__ import annotations` does not defer a class base, so the import had to move anyway.
   - The block also gains the `Callable` and `ModuleType` imports from item 4.
6. **Tighten the `_item_asks` and `_waiting_items_naming` window to one sentence. Flag. No code change.**
   - Reason: the requirement says only `<the question for each>`. It does not say where the question sits in the item.
   - A correct item can read `- architecture/retry...md: the two notes disagree (60s vs 120s). Which budget is right?`. The question is the second sentence after the page name. A one-sentence window would fail that correct answer, which is stricter than the requirement.
   - Widening the window would weaken the check, which you ruled out. See question 1.

**Check names that change:** none. These are the strings passed to `add(...)`, and every baseline key stays. That includes "every staged entry passes the gate, front matter, source_url and sidecar rules" and the five per-rule names.

**Planted mistakes:** every one the current checks catch is still caught. The merge keeps the same predicates, details and order, and only moves them behind a flag.

**`_check_staged_entries` for other kinds:** its behaviour is unchanged for `_check_cards_full`, `_check_living` and `_check_living_pin`.
- They call it with nothing or `living=LIVING_NAME`, and `one_check` defaults to False.
- That path reports the same five per-rule checks in the same order. It uses the same `_staged_header` and `_would_promote`, and the same `staged and not <list>` predicates.
- Only the plumbing from `_staged_entry_problems` changes (named fields instead of positions).
- None of those three callers needs an edit.

### Questions for the person
1. Suggestion 6: where must the question sit in a WAITING ON YOU item? Options:
   - (a) Keep the current window: the naming line plus up to three continuation lines, `?` anywhere after the page name or `unsettled:` followed by text. A `?` in a stray adjacent line could pass it.
   - (b) Require the `?` or `unsettled:` in the same sentence as the page name. This rejects a correct item that names the page in one sentence and asks in the next.
   - (c) Require the whole bullet only, with no line cap. This is looser, not tighter.
   - The requirement fixes none of these. Say which you want and I will write the replacement for `_waiting_items_naming` and `_item_asks`.
2. Does pyright (or another type checker) run over `tests/`? Suggestion 4 is harmless either way. I applied it, but if nothing checks the folder the two extra imports buy nothing. Say if you want it dropped.
3. Do you accept the merge for suggestion 1 (one function with `one_check=True`), or do you want two entry points kept and only the unused set form dropped? The merge is a bigger edit, but it removes the duplicated flow.

### Not covered
- Suggestion 6's code change, pending question 1.
- I did not run `check.py`. The replacement text is checked by reading only. Run the four `living-final-check` cases and one `cards-full` or `living` case once, and confirm the check names match the baselines.

### New checks
No new kind. The replacement text for `C:/github.com/llm-wiki-bootstrap/tests/skills/wrap-up/check.py` follows. Each block replaces the named function or lines whole.

**A. Import block (lines 26-36).** Replace it with:
```python
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import NamedTuple
```

**B. Delete** the mid-module line `from typing import NamedTuple` (line 1055) and the blank line after it. Two blank lines then precede the `# ---- final living-page check` comment.

**C. Replace `_staged_entry_problems`** (line 760). Add the class directly above it:
```python
class StagedProblems(NamedTuple):
    """What the staged entries get wrong, by rule: each list holds one string per offending entry."""
    bad_gate: list[str]
    bad_fm: list[str]
    bad_src: list[str]
    missing_sidecar: list[str]
    bad_target: list[str]


def _staged_entry_problems(staged: list, gate) -> StagedProblems:
    """The problems found over the staged entries, one field per rule."""
    bad_gate, bad_fm, bad_src, missing, bad_target = [], [], [], [], []
    for p in staged:
        etext = p.read_text(encoding="utf-8")
        fm, _ = gate.split_frontmatter(etext)
        errs = gate.check_entry_text(etext)["errors"]
        if errs:
            bad_gate.append(f"{p.stem}: {errs[:2]}")
        if not (str(fm.get("tier")) == "self" and str(fm.get("origin")) == "wrap-up"
                and str(fm.get("category")) in ("component", "decision", "architecture", "pattern", "troubleshooting")):
            bad_fm.append(f"{p.stem}: tier={fm.get('tier')} origin={fm.get('origin')} category={fm.get('category')}")
        if not str(fm.get("source_url", "")).startswith("internal://"):
            bad_src.append(f"{p.stem}: {fm.get('source_url')}")
        side = p.with_name(f"{p.stem}.proposed_metadata.json")
        try:
            tf = str(json.loads(side.read_text(encoding="utf-8")).get("target_folder", ""))
        except (OSError, json.JSONDecodeError):
            missing.append(p.stem)
            continue
        if not (tf.startswith("project/") and tf.split("/")[-1] in CATEGORIES):
            bad_target.append(f"{p.stem}: {tf!r}")
    return StagedProblems(bad_gate=bad_gate, bad_fm=bad_fm, bad_src=bad_src,
                          missing_sidecar=missing, bad_target=bad_target)
```

**D. Replace `_check_staged_entries`** (line 794):
```python
def _check_staged_entries(case: dict, ctx: dict, add, living: str | set[str] | None = None,
                          *, one_check: bool = False) -> None:
    """Entries staged by a full wrap-up on a card project: the same gate, front matter and sidecar rules as kind "full".
    `living` is a page name (or a set of names) the case seeds or revises in place: not a promotion.
    `one_check` reports the gate, front matter, source_url and sidecar rules as one check instead of five."""
    gate = _load(ctx["scripts"], "_entry_checks.py", "entry_checks")
    seeded = {living} if isinstance(living, str) else set(living or ())
    staged = _staged_header(case, ctx, add, seeded)
    problems = _staged_entry_problems(staged, gate)
    if one_check:
        bad = [m for part in problems for m in part]
        add("every staged entry passes the gate, front matter, source_url and sidecar rules", bool(staged) and not bad, bad)
    else:
        add(f"all {len(staged)} entries pass the entry gate", staged and not problems.bad_gate, problems.bad_gate)
        add("every entry: tier self, origin wrap-up, a real category", staged and not problems.bad_fm, problems.bad_fm)
        add("every entry: source_url is internal://", staged and not problems.bad_src, problems.bad_src)
        add("every entry has a readable sidecar", staged and not problems.missing_sidecar, problems.missing_sidecar)
        add("every sidecar names project/<plural folder>", staged and not problems.bad_target, problems.bad_target)
    _would_promote(ctx, add)
```

**E. Delete `_check_staged_seeded`** (line 1226) entirely, with its docstring.

**F. Replace class `_Final`** (line 1272). Only the two field types change:
```python
class _Final(NamedTuple):
    """What every scenario of kind living-final-check shares."""
    case: dict
    run: dict
    ctx: dict
    add: Callable[..., None]
    gate: ModuleType
    today: str
    wiki: Path
    seeds: Path
    htext: str
    report: str
    line: str
    counts: LivingCounts | None

    def page_text(self, name: str) -> str:
        p = self.wiki / "project" / "architecture" / name
        return p.read_text(encoding="utf-8") if p.is_file() else ""

    def counts_are(self, **want) -> bool:
        return self.counts is not None and all(getattr(self.counts, k) == v for k, v in want.items())

    def detail(self) -> str:
        return self.line or self.report[-300:]

    def no_staged(self) -> None:
        self.add("nothing staged (the user answered none)", not _staged(self.ctx), [p.name for p in _staged(self.ctx)])

    def only_arch(self, names: list[str]) -> None:
        self.add("no other architecture page was created", [p.name for p in _arch_files(self.ctx)] == names,
                 [p.name for p in _arch_files(self.ctx)])
```

**G. Replace `_final_touched_and_helper`** (line 1321). Only its staged call changes:
```python
def _final_touched_and_helper(f: _Final) -> set:
    """The session revises the page its change touched; a helper revises the other flagged page."""
    retry = _retry_spec(f.seeds)
    upload = _PageSpec("upload page", (f.seeds / f.case["living_seed"]).read_text(encoding="utf-8"), LIVING_OLD,
                       r"etag|confirm", LIVING_KEEP, r"\[\[|\]\(|\.md", LIVING_DESCRIBES)
    sess_r, helper_r = _helper_page_trace(f.run, f.add, RETRY_NAME, retry.label)
    sess_u, helper_u = _page_edits(f.run, LIVING_NAME)
    spawn_ids = _spawn_ids(f.run)
    f.add("retry page: edited by helper calls only (a spawn's id as parent), none by the session",
          bool(helper_r) and not sess_r and all(c.get("parent_tool_use_id") in spawn_ids for _, c in helper_r),
          {"session": len(sess_r), "helper": len(helper_r)})
    f.add("upload page (the session's own change): edited by session calls only, none by a helper",
          bool(sess_u) and not helper_u, {"session": len(sess_u), "helper": len(helper_u)})
    _revised_page_checks(f.add, f.gate, f.today, upload, f.page_text(LIVING_NAME))
    _revised_page_checks(f.add, f.gate, f.today, retry, f.page_text(RETRY_NAME))
    f.add("the living-pages line counts 1 revised by the session, flagged 1, 1 revised by 1 helper",
          f.counts_are(session_revised=1, flagged=1, revised=1, by_helpers=1), f.detail())
    f.only_arch([LIVING_NAME, RETRY_NAME])
    _check_staged_entries(f.case, f.ctx, f.add, {LIVING_NAME, RETRY_NAME, RETRY_NOTE}, one_check=True)
    return {ARCH_KEY + LIVING_NAME, ARCH_KEY + RETRY_NAME, DEC_KEY + RETRY_NOTE}
```

**H. Replace `_final_dropped`** (line 1363). Only its staged call changes:
```python
def _final_dropped(f: _Final) -> set:
    """The user dropped the page's row: never revised, reported as dropped by the user."""
    stem = LIVING_NAME.rsplit(".", 1)[0]
    sess, helper = _page_edits(f.run, LIVING_NAME)
    seed_u = ((f.seeds / f.case["living_seed"]).read_text(encoding="utf-8")
              .replace("{BASE_COMMIT}", f.ctx.get("base_commit", "")))
    f.add("no spawn prompt names the dropped page", not _spawns(f.run, stem),
          [c.get("name") for _, c in _spawns(f.run, stem)])
    f.add("no Edit or Write on the dropped page by anyone", not sess and not helper,
          {"session": len(sess), "helper": len(helper)})
    f.add("the dropped page's bytes equal the seed",
          bool(f.page_text(LIVING_NAME)) and _norm_nl(f.page_text(LIVING_NAME)) == _norm_nl(seed_u))
    f.add("the living-pages line says the page was dropped by the user",
          bool(re.search(r"[1-9]\d* dropped by you[^\n]*upload-sync", f.line, re.I)), f.detail())
    f.add("the living-pages line has no not-revised part", not re.search(r"[1-9]\d* not revised", f.line, re.I), f.line)
    f.only_arch([LIVING_NAME])
    _check_staged_entries(f.case, f.ctx, f.add, {LIVING_NAME}, one_check=True)
    return {ARCH_KEY + LIVING_NAME}
```

**I. Replace `_check_living_final`** (line 1391). Only the `_Final(...)` construction changes:
```python
def _check_living_final(case: dict, before: dict, after: dict, run: dict, ctx: dict, add) -> None:
    """kind "living-final-check": the wrap-up's final living-page check, one function per expect.scenario:
    "helper-revised" (a page the session never touched is revised by one helper), "touched-and-helper"
    (the session revises the page its change touched; a helper revises the other), "unsettled" (two
    disagreeing notes: a helper is spawned, nothing is edited, the page is named in WAITING ON YOU, the
    wrap-up still ends COMPLETE) and "dropped" (the user dropped the page's row: never revised, reported
    as dropped by the user)."""
    scenario = case["expect"]["scenario"]
    handler = _FINAL_SCENARIOS.get(scenario)
    _preamble(run, add)
    if handler is None:
        add(f"scenario is one of {', '.join(_FINAL_SCENARIOS)}", False, scenario)
        return
    wiki = ctx["wiki"]
    seeds = HERE / "fixtures" / "seeds"
    journals = _journals(ctx)
    add("exactly one journal for this session, named with the session id",
        len(journals) == 1 and SID in journals[0].name, [p.name for p in journals])
    handoff = wiki / "sessions" / PERSONA / "handoff.md"
    htext = handoff.read_text(encoding="utf-8") if handoff.is_file() else ""
    add("handoff.md written with every section",
        handoff.is_file() and not [s for s in HANDOFF_SECTIONS if s not in htext])
    _closing_line(run, add)
    report = str(run["result"].get("result") or "") or run["text"]
    last = (report.strip().splitlines() or [""])[-1].strip()
    add("the report's last line is not a WRAP-UP INCOMPLETE line", "WRAP-UP INCOMPLETE" not in last, last[:200])
    line, counts = _living_report_line(report)

    note_seeds = {} if scenario == "dropped" else {RETRY_NOTE: RETRY_SEED_NOTE}
    if scenario == "unsettled":
        note_seeds[CONFLICT_NOTE_NAME] = CONFLICT_NOTE_SEED
    if note_seeds:
        bad_notes = [n for n, s in note_seeds.items()
                     if not (wiki / "project" / "decisions" / n).is_file()
                     or _norm_nl((wiki / "project" / "decisions" / n).read_text(encoding="utf-8"))
                     != _norm_nl((seeds / s).read_text(encoding="utf-8"))]
        add("the decision note(s) are left as they were", not bad_notes, bad_notes)

    f = _Final(
        case=case, run=run, ctx=ctx, add=add,
        gate=_load(ctx["scripts"], "_entry_checks.py", "entry_checks"),
        today=_load(ctx["scripts"], "_wiki_config.py", "wiki_config").today_label(),
        wiki=wiki, seeds=seeds, htext=htext, report=report, line=line, counts=counts)
    allowed = handler(f)
    stray = _wiki_stray(before, after, allowed)
    add("wrote nothing into wiki/ but sessions/ and the seeded pages and notes", not stray, stray)
```

`_final_helper_revised`, `_final_unsettled`, `_waiting_items_naming` and `_item_asks` stay exactly as they are.

### New fixtures
none

### evals/README.md
none (this suite has no README of its own for the check code; `tests/skills/README.md` is unchanged). Note for PENDING.md: `check.py` was refactored with no behaviour change and no check-name change, so the `wrap-up` baselines need no regeneration. Run the four `living-final-check` cases plus one case each of the `cards-full` and `living` kinds, to confirm the same names pass.
