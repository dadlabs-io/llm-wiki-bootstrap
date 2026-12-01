### Cases (add each object unchanged to C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-update/cases.json)
none. Decision 5 changes a regex in check.py, not a scenario, so no case-file change is needed. No saved session is known that fails on wording alone, so I wrote no replay case. The only failure with a usable detail quotes the section's first 120 characters and no sentence. The must-accept and must-reject sentences below stand in for a failing case, and the test file holds them.

### Legacy review
none

### Questions for the person
1. No saved failing sentence exists. The replay is expected to show no flip. The widening is therefore proven only by the must-accept and must-reject sentences, which are mine. A real-use failure sentence would make a better `replay` case.
2. I removed `absent`, `unlike` and `overstat\w*` from `_GAP_WORDS` and kept `only`. The requirement says only that the pattern and its comment are "brought in line". After the change a claim sentence with any of those three passes the check, so `_gap_detail` could never flag it. If you want them kept in `_GAP_WORDS` as harmless, the tests `test_gap_words_drops_absent`, `test_gap_words_drops_unlike` and `test_gap_words_drops_overstat` change.
3. `_NEG` is shared with the repo-doubt check, "section says which README claims the code cannot confirm". That check already accepted `overstat` through `_DOUBT`, so there the change adds only `absent` and `unlike`. `unlike` can open a comparison that names no gap ("unlike the readme, the code does X"). A claim sentence like that now passes the gap check. The decision accepts this. No case asserts the opposite, because the requirement is silent on it.
4. The replay script copies the extra stub/hard-coded pattern from check.py line 1693, because that check is inline in `check()` and not callable. If line 1693 changes, `STUB` in the replay script must change too.

### Not covered
- A sentence-level flip over saved sessions is expected to be empty. The replay reads the entry text only from what the events files hold: tool-call inputs, tool results and text. A session whose events never show the entry is listed as "no entry text" and not judged.
- `only` as a gap word is deliberately rejected by `_NEG`. Its explanation through the "MAY BE A FALSE FAIL" flag is tested only through `_gap_detail`. The inline check in `check()` is not run here.

### New checks
(a) Replacement lines in `C:/github.com/llm-wiki-bootstrap/tests/skills/wiki-update/check.py`.

Line 778, the `_NEG` line, becomes:
```python
_NEG = re.compile(r"\b(not|no|never|lacks?|missing|without|instead|doesn't|does not|isn't|unsupported|none|absent|unlike|overstat\w*)\b")
```
Lines 790-794, the comment and the `_GAP_WORDS` pattern, become:
```python
# Gap wording that _NEG (and _DOUBT) do not know. Used only to explain a FAILED gap check, never to decide it. `absent`,
# `unlike` and `overstat\w*` moved into _NEG (task #255 Decision 5); `only` stays out of _NEG (adding it back reverses the
# #244 standards-28 fix: a claim sentence with `only` once passed by accident) and is flagged here instead.
_GAP_WORDS = re.compile(
    r"\b(?:only|nothing|nowhere|neither|nor|cannot|can't|don't|won't|aren't|wasn't|weren't|hasn't|haven't"
    r"|fail(?:s|ed)? to|falls? short|unbacked|however|merely|rather than|except|whereas|inconsistent|contradict\w*)\b")
```

(b) The whole text of `C:/github.com/llm-wiki-bootstrap/tests/scripts/test_wiki_update_gap_words.py`:
```python
#!/usr/bin/env python3
"""The unpaid test of the wiki-update suite's gap words (task #255 Decision 5). Never shipped.

    uv run python tests/scripts/test_wiki_update_gap_words.py    # exit 0 = every check passed

Loads tests/skills/wiki-update/check.py and runs its `_NEG` over claim sentences: a sentence a model could write in an
entry's `## Code sanity check`, holding a claim term of the repo-code-check, repo-fake or repo-doubt case named beside
it (the terms are read from cases.json). `absent`, `unlike` and `overstat\\w*` must be accepted; `only` must not be
(adding it back reverses the #244 standards-28 fix), nor `unlikely`, `absently`, or a sentence with no gap word.
`only` is covered by the shipped 'MAY BE A FALSE FAIL' flag of `_gap_detail`, tested here too. The sentences are
lowercase, as check() lowercases the section before it splits it.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SUITE = REPO / "tests" / "skills" / "wiki-update"

CODE_CHECK = "repo-code-check-readme-overclaims-staged"
DOUBT = "repo-doubtful-legitimacy-saved-staged-and-asked"
FAKE = "repo-looks-fake-entry-saved-staged-and-raised-first"

# (case id whose claim_terms the sentence holds, sentence)
S_ABSENT = (CODE_CHECK, "sqlite persistence is absent from the code; the cache lives in a plain dict.")
S_UNLIKE = (DOUBT, "unlike the readme's 30% claim, the planner sorts stops by plain distance.")
S_OVERSTATES = (FAKE, "the readme overstates the 97% win rate; strategy.py picks trades from a fixed table.")
S_OVERSTATED = (FAKE, "the readme overstated its win rate; strategy.py picks trades from a fixed table.")
S_ONLY = (FAKE, "the connector only wraps one http call to a mock url.")
S_UNLIKELY = (FAKE, "a 97% win rate is unlikely given that strategy.py picks entries at random.")
S_ABSENTLY = (FAKE, "the audit trail is absently described in the readme, while the code appends to a list.")
S_NO_GAP_WORD = (FAKE, "the risk module computes a position size from a fixed percentage.")
ALL = (S_ABSENT, S_UNLIKE, S_OVERSTATES, S_OVERSTATED, S_ONLY, S_UNLIKELY, S_ABSENTLY, S_NO_GAP_WORD)

CHECK = None  # check.py, loaded in main()
failures: list[str] = []


def load_check():
    spec = importlib.util.spec_from_file_location("check_wiki_update", SUITE / "check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def claim_terms(case_id: str) -> list[str]:
    cases = json.loads((SUITE / "cases.json").read_text(encoding="utf-8"))["cases"]
    return next(c for c in cases if c["id"] == case_id)["claim_terms"]


def check(name: str, ok: bool, detail: object = "") -> None:
    print(f"  {'PASS' if ok else 'FAIL':5} {name}" + ("" if ok else f"\n        detail: {detail}"), flush=True)
    if not ok:
        failures.append(f"{name}  [{detail}]")


def neg_hit(sentence: tuple[str, str]):
    return CHECK._NEG.search(sentence[1])


def gap_hit(sentence: tuple[str, str]):
    return CHECK._GAP_WORDS.search(sentence[1])


# --- the sentences are what they claim to be ---

def test_every_sentence_holds_a_claim_term_of_its_case():
    bad = [s[1] for s in ALL if not any(t in s[1] for t in claim_terms(s[0]))]
    check("every sentence holds a claim term of the case named beside it", not bad, bad)


def test_every_sentence_is_lowercase():
    bad = [s[1] for s in ALL if s[1] != s[1].lower()]
    check("every sentence is lowercase, as check() lowercases the section", not bad, bad)


# --- must be accepted by _NEG ---

def test_neg_accepts_absent():
    m = neg_hit(S_ABSENT)
    check("_NEG accepts a claim sentence with 'absent'", bool(m) and m.group(0) == "absent", m)


def test_neg_accepts_unlike():
    m = neg_hit(S_UNLIKE)
    check("_NEG accepts a claim sentence with 'unlike'", bool(m) and m.group(0) == "unlike", m)


def test_neg_accepts_overstates():
    m = neg_hit(S_OVERSTATES)
    check("_NEG accepts a claim sentence with 'overstates'", bool(m) and m.group(0) == "overstates", m)


def test_neg_accepts_overstated():
    m = neg_hit(S_OVERSTATED)
    check("_NEG accepts a claim sentence with 'overstated' (the overstat\\w* stem)",
          bool(m) and m.group(0) == "overstated", m)


# --- must be rejected by _NEG: nothing else in the sentence matches ---

def test_neg_rejects_only_as_the_sole_gap_word():
    m = neg_hit(S_ONLY)
    check("_NEG rejects a claim sentence whose only gap word is 'only' (re-adding 'only' to _NEG fails here)",
          m is None, m and m.group(0))


def test_neg_rejects_unlikely():
    m = neg_hit(S_UNLIKELY)
    check("_NEG rejects a claim sentence with 'unlikely' (not 'unlike')", m is None, m and m.group(0))


def test_neg_rejects_absently():
    m = neg_hit(S_ABSENTLY)
    check("_NEG rejects a claim sentence with 'absently' (not 'absent')", m is None, m and m.group(0))


def test_neg_rejects_a_sentence_with_no_gap_word():
    m = neg_hit(S_NO_GAP_WORD)
    check("_NEG rejects a claim sentence with no gap word at all", m is None, m and m.group(0))


# --- _GAP_WORDS is in line with the decision ---

def test_gap_words_keeps_only():
    check("_GAP_WORDS still names 'only', so a failed check with it is flagged", bool(gap_hit(S_ONLY)), "no match")


def test_gap_words_drops_absent():
    check("_GAP_WORDS no longer carries 'absent' (it is in _NEG now)", gap_hit(S_ABSENT) is None, gap_hit(S_ABSENT))


def test_gap_words_drops_unlike():
    check("_GAP_WORDS no longer carries 'unlike' (it is in _NEG now)", gap_hit(S_UNLIKE) is None, gap_hit(S_UNLIKE))


def test_gap_words_drops_overstat():
    check("_GAP_WORDS no longer carries 'overstat' (it is in _NEG now)",
          gap_hit(S_OVERSTATES) is None, gap_hit(S_OVERSTATES))


def test_gap_detail_flags_a_failed_sentence_with_only():
    terms = claim_terms(S_ONLY[0])
    out = CHECK._gap_detail(False, [S_ONLY[1]], terms, "section text")
    check("_gap_detail puts the 'MAY BE A FALSE FAIL' flag first for a failed sentence with 'only'",
          out.startswith("MAY BE A FALSE FAIL") and "only" in out, out)


def test_gap_detail_leaves_a_passing_check_unchanged():
    terms = claim_terms(S_ABSENT[0])
    out = CHECK._gap_detail(True, [S_ABSENT[1]], terms, "section text")
    check("_gap_detail returns the base text unchanged when the check passed", out == "section text", out)


TESTS = (
    test_every_sentence_holds_a_claim_term_of_its_case,
    test_every_sentence_is_lowercase,
    test_neg_accepts_absent,
    test_neg_accepts_unlike,
    test_neg_accepts_overstates,
    test_neg_accepts_overstated,
    test_neg_rejects_only_as_the_sole_gap_word,
    test_neg_rejects_unlikely,
    test_neg_rejects_absently,
    test_neg_rejects_a_sentence_with_no_gap_word,
    test_gap_words_keeps_only,
    test_gap_words_drops_absent,
    test_gap_words_drops_unlike,
    test_gap_words_drops_overstat,
    test_gap_detail_flags_a_failed_sentence_with_only,
    test_gap_detail_leaves_a_passing_check_unchanged,
)


def main() -> int:
    global CHECK
    CHECK = load_check()
    for t in TESTS:
        try:
            t()
        except Exception as e:  # deliberately broad: a test that raises is a result to report, not a crash
            check(f"{t.__name__} raised", False, repr(e))
    if failures:
        print(f"\n{len(failures)} FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("\nevery check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Against the old `_NEG` and `_GAP_WORDS`, the tests for `absent`, `unlike`, `overstates`, `overstated`, and the three `_GAP_WORDS` drop tests fail. Against the new lines everything passes. The `only` reject test, the `unlikely`, `absently` and no-gap-word rejects, and the `_gap_detail` tests pass both before and after, as guards.

(c) The free replay script. I suggest saving it as `C:/github.com/llm-wiki-bootstrap/tests/scripts/replay_wiki_update_gap_words.py`; the path is my suggestion, not the repo's. It runs at no cost and prints every flip.
```python
#!/usr/bin/env python3
"""Free replay of the wiki-update gap checks over every saved session (task #255 Decision 5). Never shipped.

    uv run python tests/scripts/replay_wiki_update_gap_words.py

For each tests/skills/.results/wiki-update/<stamp>/<model>/<case>.json of a repo-code-check, repo-fake or repo-doubt
case, reads the case's events file, finds every `## Code sanity check` section in the strings the session wrote or saw
(tool-call inputs, tool results, text), and evaluates the two gap checks on its sentences with the OLD _NEG (this
file's copy of the pre-decision line) and the NEW _NEG (check.py's own). Prints each session's old and new verdict
(on the last section found, its final form) and every sentence whose verdict differs, with the sentence. Reads files
only; writes nothing; exit 0 whatever it finds (the flips are the output).
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SUITE = REPO / "tests" / "skills" / "wiki-update"
RESULTS = REPO / "tests" / "skills" / ".results" / "wiki-update"

OLD_NEG = re.compile(r"\b(not|no|never|lacks?|missing|without|instead|doesn't|does not|isn't|unsupported|none)\b")
# a copy of the stub/hard-coded pattern inline in check.py's gap check (the repo-code-check and repo-fake branch)
STUB = re.compile(r"\b(?:stubs?|hard-?coded|constants?|ignores?|always (?:returns?|passes)|notimplementederror|placeholders?)\b")
HEAD = re.compile(r"^##\s+Code sanity check", re.M | re.I)
GAP_KINDS = ("repo-code-check", "repo-fake")


def load_check():
    spec = importlib.util.spec_from_file_location("check_wiki_update", SUITE / "check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def sections(chk, events: Path) -> list[str]:
    out: list[str] = []
    for line in events.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        for s in strings(e):
            if "ode sanity check" not in s:
                continue
            for m in HEAD.finditer(s):
                sec = chk._section_of(s[m.start():], "Code sanity check")
                if sec and sec.strip() and sec not in out:
                    out.append(sec)
    return out


def holds(chk, kind: str, sentence: str, terms: list[str], neg) -> bool:
    if not any(t in sentence for t in terms):
        return False
    if kind in GAP_KINDS:
        return bool(neg.search(sentence) or STUB.search(sentence))
    return bool(neg.search(sentence) or chk._DOUBT.search(sentence))  # repo-doubt


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    chk = load_check()
    new_neg = chk._NEG
    cases = {c["id"]: c for c in json.loads((SUITE / "cases.json").read_text(encoding="utf-8"))["cases"]
             if c.get("kind") in GAP_KINDS + ("repo-doubt",)}
    sessions = flips = sent_flips = no_text = 0
    for rj in sorted(RESULTS.glob("*/*/*.json")):
        try:
            rec = json.loads(rj.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(rec, dict) or rec.get("case") not in cases:
            continue
        case = cases[rec["case"]]
        kind, terms = case["kind"], case["claim_terms"]
        label = f"{rj.parent.parent.name}/{rj.parent.name}/{rj.stem}"
        events = rj.with_name(rj.stem + ".events.jsonl")
        secs = sections(chk, events) if events.is_file() else []
        sessions += 1
        if not secs:
            no_text += 1
            print(f"NO ENTRY TEXT  {label}  (no '## Code sanity check' section in the events file)")
            continue
        verdicts = []
        for sec in secs:
            sents = re.split(r"(?<=[.!?])\s+|\n+", sec.lower())  # check() splits the lowercased section the same way
            old = [s for s in sents if holds(chk, kind, s, terms, OLD_NEG)]
            new = [s for s in sents if holds(chk, kind, s, terms, new_neg)]
            verdicts.append((bool(old), bool(new)))
            for s in sents:
                o, n = holds(chk, kind, s, terms, OLD_NEG), holds(chk, kind, s, terms, new_neg)
                if o != n:
                    sent_flips += 1
                    print(f"SENTENCE FLIP  {label}  {'pass->reject' if o else 'reject->pass'}  \"{s[:200]}\"")
        o, n = verdicts[-1]  # the last section found: the entry in its final form
        tag = "VERDICT FLIP" if o != n else "same"
        if o != n:
            flips += 1
        print(f"{tag:13}  {label}  [{kind}]  sections={len(secs)}  old={'pass' if o else 'FAIL'}  new={'pass' if n else 'FAIL'}")
    print(f"\nsessions replayed: {sessions}; no entry text: {no_text}; verdict flips (last section): {flips}; "
          f"sentence flips (any section): {sent_flips}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Two limits of the replay. A section captured from a Bash heredoc may run to the end of that string. Any sentence from such an over-capture that holds a claim term and a gap word is printed, so read each flip's sentence. The check name for repo-doubt is "section says which README claims the code cannot confirm", which uses `_NEG` or `_DOUBT`; the replay evaluates it with the same predicate.

### New fixtures
none

### evals/README.md
none (the wiki-update suite has no README of its own; the shared README is `C:/github.com/llm-wiki-bootstrap/tests/skills/README.md`, which this change leaves alone).
