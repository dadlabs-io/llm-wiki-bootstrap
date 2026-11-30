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
