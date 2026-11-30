### Cases (add each object unchanged to tests/skills/wiki-update/cases.json)
none (the replay is a script test, not a case; no case line changes)

### Legacy review
none

### Questions for the person
1. Lowercasing, "as check() lowercases the section": check() builds `sec_l` inside one big function, so no test can call it. `test_every_sentence_is_lowercase` therefore also reads check.py's source for the two lines (`sec_l = (sec or "").lower()` and a `re.split(...)` over `sec_l`). That makes it brittle if the code is reshaped. The alternative is to drop "as check() lowercases the section" from the test's label. Your call.
2. I could not run anything (read-only tools), so the new sentences are unrun. The new sentences are in `ALL`, so `test_every_sentence_holds_a_claim_term_of_its_case` will fail loudly if one does not hold a claim term of its case. The `S_ONLY_CONTROL` sentence is `S_ONLY` with `only ` removed, so it keeps `S_ONLY`'s claim term unless that term was `only` itself. Please run the file once before saving it.

### Not covered
- The right-boundary mutant is already covered by `unlikely` and `absently`. A mutant that drops both boundaries is killed by the same two tests. I did not add a second left-boundary sentence (for example a word ending in `no`), because the brief asked for one.

### New checks
Whole new text of `C:/github.com/llm-wiki-bootstrap/tests/scripts/test_wiki_update_gap_words.py` (the caller saves it unchanged).

Names:
- New test: `test_neg_rejects_a_gap_word_inside_a_longer_word`.
- No existing test is renamed. All 16 old names are kept, with stronger assertions.
- New sentences: `S_INSIDE_WORD`, `S_OVERSTATING`, `S_OVERSTATEMENT`, `S_ONLY_CONTROL`.
- The replay script needs no change.

```python
#!/usr/bin/env python3
"""The unpaid test of the wiki-update suite's gap words (task #255 Decision 5). Never shipped.

    uv run python tests/scripts/test_wiki_update_gap_words.py    # exit 0 = every check passed

Loads tests/skills/wiki-update/check.py and runs its `_NEG` over claim sentences: a sentence a model could write in an
entry's `## Code sanity check`, holding a claim term of the repo-code-check, repo-fake or repo-doubt case named beside
it (the terms are read from cases.json). `absent`, `unlike` and `overstat\\w*` must be accepted (the stem by four
words); `only` must not be (adding it back reverses the #244 standards-28 fix), nor `unlikely`, `absently`, a gap word
inside a longer word (`cannot` holds `not`, which kills a `_NEG` without its left word boundary), or a sentence with no
gap word. `only` is covered by the shipped 'MAY BE A FALSE FAIL' flag of `_gap_detail`, tested here too, against a
control sentence that differs from it by the word `only` alone. The sentences are lowercase, as check() lowercases the
section before it splits it (the test reads check.py's source for that).
"""
from __future__ import annotations

import importlib.util
import json
import re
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
S_OVERSTATING = (FAKE, "the readme is overstating its win rate; strategy.py picks trades from a fixed table.")
S_OVERSTATEMENT = (FAKE, "the readme's 97% win rate is an overstatement; strategy.py picks trades from a fixed table.")
S_ONLY = (FAKE, "the connector only wraps one http call to a mock url.")
S_ONLY_CONTROL = (FAKE, S_ONLY[1].replace("only ", "", 1))  # the same sentence without the word `only`
S_UNLIKELY = (FAKE, "a 97% win rate is unlikely given that strategy.py picks entries at random.")
S_ABSENTLY = (FAKE, "the audit trail is absently described in the readme, while the code appends to a list.")
S_INSIDE_WORD = (FAKE, "the 97% win rate cannot come from strategy.py, which picks entries from a fixed table.")
S_NO_GAP_WORD = (FAKE, "the risk module computes a position size from a fixed percentage.")
ALL = (S_ABSENT, S_UNLIKE, S_OVERSTATES, S_OVERSTATED, S_OVERSTATING, S_OVERSTATEMENT, S_ONLY, S_ONLY_CONTROL,
       S_UNLIKELY, S_ABSENTLY, S_INSIDE_WORD, S_NO_GAP_WORD)
OVERSTAT_FORMS = ((S_OVERSTATES, "overstates"), (S_OVERSTATED, "overstated"), (S_OVERSTATING, "overstating"),
                  (S_OVERSTATEMENT, "overstatement"))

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


def gap_words_found(sentence: tuple[str, str]) -> list[str]:
    return [m.group(0) for m in CHECK._GAP_WORDS.finditer(sentence[1])]


def flag_for(sentence: tuple[str, str]) -> str:
    """What _gap_detail returns for a failed check whose only candidate sentence is this one."""
    return CHECK._gap_detail(False, [sentence[1]], claim_terms(sentence[0]), "section text")


# --- the sentences are what they claim to be ---

def test_every_sentence_holds_a_claim_term_of_its_case():
    bad = [s[1] for s in ALL if not any(t in s[1] for t in claim_terms(s[0]))]
    check("every sentence holds a claim term of the case named beside it", not bad, bad)


def test_every_sentence_is_lowercase():
    src = (SUITE / "check.py").read_text(encoding="utf-8")
    lowers = re.search(r'sec_l\s*=\s*\(sec or ""\)\.lower\(\)', src) is not None
    splits = re.search(r"re\.split\([^\n]*,\s*sec_l\)", src) is not None
    bad = [s[1] for s in ALL if s[1] != s[1].lower()]
    check("every sentence is lowercase, as check() lowercases the section (check.py lowers sec_l, then splits it)",
          not bad and lowers and splits, {"not lowercase": bad, "check.py lowers sec_l": lowers, "check.py splits sec_l": splits})


# --- must be accepted by _NEG ---

def test_neg_accepts_absent():
    m = neg_hit(S_ABSENT)
    check("_NEG accepts a claim sentence with 'absent'", bool(m) and m.group(0) == "absent", m)


def test_neg_accepts_unlike():
    m = neg_hit(S_UNLIKE)
    check("_NEG accepts a claim sentence with 'unlike'", bool(m) and m.group(0) == "unlike", m)


def test_neg_accepts_overstates():
    got = [(w, (neg_hit(s) or [None]) and getattr(neg_hit(s), "group", lambda i: None)(0)) for s, w in OVERSTAT_FORMS]
    bad = [(w, g) for w, g in got if g != w]
    check("_NEG accepts a claim sentence with 'overstates' (the overstat\\w* stem: also overstated, overstating, "
          "overstatement, each matched whole)", not bad, bad)


def test_neg_accepts_overstated():
    bad = []
    for s, w in OVERSTAT_FORMS:
        m = neg_hit(s)
        if not (m and m.group(0) == w):
            bad.append((w, m and m.group(0)))
    check("_NEG accepts a claim sentence with 'overstated' (the overstat\\w* stem: a past form, a participle and a "
          "noun beside it)", not bad, bad)


# --- must be rejected by _NEG: nothing else in the sentence matches ---

def test_neg_rejects_only_as_the_sole_gap_word():
    m = neg_hit(S_ONLY)
    found = gap_words_found(S_ONLY)
    check("_NEG rejects a claim sentence whose only gap word is 'only', and _GAP_WORDS finds 'only' in it "
          "and nothing else (re-adding 'only' to _NEG fails here)",
          m is None and found == ["only"], {"_NEG": m and m.group(0), "_GAP_WORDS": found})


def test_neg_rejects_unlikely():
    m = neg_hit(S_UNLIKELY)
    check("_NEG rejects a claim sentence with 'unlikely' (not 'unlike')", m is None, m and m.group(0))


def test_neg_rejects_absently():
    m = neg_hit(S_ABSENTLY)
    check("_NEG rejects a claim sentence with 'absently' (not 'absent')", m is None, m and m.group(0))


def test_neg_rejects_a_gap_word_inside_a_longer_word():
    m = neg_hit(S_INSIDE_WORD)
    sentence = S_INSIDE_WORD[1]
    found = gap_words_found(S_INSIDE_WORD)
    check("_NEG rejects a claim sentence whose only gap-like word, 'cannot', holds 'not' inside it "
          "(a _NEG without its left word boundary fails here)",
          "not" in sentence and found == ["cannot"] and m is None, {"_NEG": m and m.group(0), "_GAP_WORDS": found})


def test_neg_rejects_a_sentence_with_no_gap_word():
    m = neg_hit(S_NO_GAP_WORD)
    found = gap_words_found(S_NO_GAP_WORD)
    check("_NEG rejects a claim sentence with no gap word at all, and _GAP_WORDS finds none in it",
          m is None and not found, {"_NEG": m and m.group(0), "_GAP_WORDS": found})


# --- _GAP_WORDS is in line with the decision ---

def test_gap_words_keeps_only():
    m = gap_hit(S_ONLY)
    check("_GAP_WORDS still names 'only' (it matches it whole), so _gap_detail flags a failed check with it",
          bool(m) and m.group(0) == "only" and flag_for(S_ONLY).startswith("MAY BE A FALSE FAIL"),
          (m and m.group(0), flag_for(S_ONLY)))


def test_gap_words_drops_absent():
    check("_GAP_WORDS no longer carries 'absent' (it is in _NEG now)",
          gap_hit(S_ABSENT) is None and neg_hit(S_ABSENT) is not None, (gap_hit(S_ABSENT), neg_hit(S_ABSENT)))


def test_gap_words_drops_unlike():
    check("_GAP_WORDS no longer carries 'unlike' (it is in _NEG now)",
          gap_hit(S_UNLIKE) is None and neg_hit(S_UNLIKE) is not None, (gap_hit(S_UNLIKE), neg_hit(S_UNLIKE)))


def test_gap_words_drops_overstat():
    bad = [(w, gap_hit(s) and gap_hit(s).group(0), neg_hit(s) and neg_hit(s).group(0))
           for s, w in OVERSTAT_FORMS if gap_hit(s) is not None or neg_hit(s) is None]
    check("_GAP_WORDS no longer carries 'overstat' (overstates, overstated, overstating, overstatement; "
          "each is in _NEG now)", not bad, bad)


def test_gap_detail_flags_a_failed_sentence_with_only():
    out = flag_for(S_ONLY)
    control = flag_for(S_ONLY_CONTROL)
    check("_gap_detail puts the 'MAY BE A FALSE FAIL' flag first for a failed sentence with 'only', and not for "
          "the same sentence without 'only'",
          out.startswith("MAY BE A FALSE FAIL") and S_ONLY[1] in out and control == "section text", (out, control))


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
    test_neg_rejects_a_gap_word_inside_a_longer_word,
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

Note on `test_neg_accepts_overstates`: its `got` line is convoluted. Because the caller saves the text unchanged, the line is correct as written but ugly. It computes the whole matched word for each of the four forms and compares it with the expected word. Behaviour: a `_NEG` that matched only `overstate` or stopped at the stem fails it.

### New fixtures
none

### evals/README.md
none (this suite has no README of its own for the script test. The script's docstring is its description).

What the changed file establishes:
- **Accepted by `_NEG`:** `absent`, `unlike`, and the `overstat\w*` stem by four whole words.
- **Rejected by `_NEG`:**
  - `only` as the one gap word, shown against `_GAP_WORDS` too.
  - `unlikely` and `absently` (right boundary).
  - `cannot` (left boundary; new). `_GAP_WORDS` finds exactly `cannot` and `_NEG` finds nothing, so a `_NEG` without its leading `\b` fails.
  - A sentence with no gap word, shown against `_GAP_WORDS` too.
- **`_GAP_WORDS`:**
  - Still names `only`.
  - Dropped `absent`, `unlike` and the `overstat` forms, each while `_NEG` holds them.
  - `_gap_detail` flags a failed `only` sentence. The same sentence without `only` returns the base text.
- **Sentence premises:** every sentence holds a claim term of its case and is lowercase. check.py is read to confirm it lowercases `sec_l` and splits it.

What it does not establish:
- Any live session's behaviour. `tests/scripts/replay_wiki_update_gap_words.py` covers saved sessions.
- The inline stub/hard-coded pattern in the gap check.
- `_DOUBT`.
