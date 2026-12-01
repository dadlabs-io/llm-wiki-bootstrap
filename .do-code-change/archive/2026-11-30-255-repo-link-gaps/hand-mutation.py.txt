"""Hand mutation pass for change 255 (mutation is on demand here; prove_tests_bite.py cannot see scripts/).

Usage: uv run python hand-mutation.py <scratch-root> <result.json> [ids]
<scratch-root> holds a copy of the repo's scripts/, tests/scripts/ and tests/skills/wiki-update/ (the tests find the repo
from their own __file__, ROOT = parents[2]). One bug is planted at a time, in the copy only, never in the repo. A mutant is
killed when a test file exits non-zero or its last line is not 'N/N passed'; files run in order, stopping at the first kill.
Control characters are written as escapes (chr()), never as the characters."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(r"C:\github.com\llm-wiki-bootstrap")
SCRATCH = Path(sys.argv[1])
OUT = Path(sys.argv[2])
PY = str(REPO / ".venv" / "Scripts" / "python.exe")
FILES = ["link_problem", "fetcher_link_checks", "repo_link_forms", "repo_url_stop", "fetch_repo", "fetch_repo_code",
         "wiki_update_gap_words"]
B = chr(92)
BS, Q = chr(92), chr(34)
SI, WU, GM, PDF, PAGE, YT, CHK = ("_source_identity.py", "wiki-update.py", "wiki-fetch-gmail.py", "wiki-fetch-pdf.py",
                                   "wiki-fetch-page.py", "wiki-fetch-youtube.py", None)
M = []  # (id, relative path under the repo, function text -> text)


def sub(old, new):
    def f(text):
        assert text.count(old) == 1, f"{text.count(old)} occurrences of {old!r}"
        return text.replace(old, new)
    f.desc = f"{old.strip()}  ->  {new.strip()}"
    return f


def move(block_start, block_end, before):
    """Cut text[block_start:block_end] (both markers kept in the block) and put it in front of the marker `before`."""
    def f(text):
        i, j = text.index(block_start), text.index(block_end) + len(block_end)
        block = text[i:j]
        rest = text[:i] + text[j:]
        assert rest.count(before) == 1, before
        k = rest.index(before)
        k = rest.rfind("\n", 0, k) + 1
        return rest[:k] + block + rest[k:]
    f.desc = f"block starting {block_start.strip()[:40]!r} moved in front of {before.strip()[:50]!r}"
    return f


def m(i, path, fn):
    M.append((i, path, fn))


S = "scripts/" + SI
CC = '"[\\x00-\\x1f\\x7f-\\x9f\\u2028\\u2029]"'   # the class as it stands in the source
# canary: not a changed line, must be killed
m("M0", S, sub("if m and _github_link_spelled_oddly(link, m):", "if False and _github_link_spelled_oddly(link, m):"))   # canary: the odd-spelling rules off
m("M1", S, sub(CC, '"[\\x7f-\\x9f\\u2028\\u2029]"'))                    # C0 dropped
m("M2", S, sub(CC, '"[\\x00-\\x1f\\x80-\\x9f\\u2028\\u2029]"'))          # DEL dropped
m("M3", S, sub(CC, '"[\\x00-\\x1f\\x7f\\u2028\\u2029]"'))                # C1 dropped
m("M4", S, sub(CC, '"[\\x00-\\x1f\\x7f-\\x9f\\u2029]"'))                 # U+2028 dropped
m("M5", S, sub(CC, '"[\\x00-\\x1f\\x7f-\\x9f\\u2028]"'))                 # U+2029 dropped
m("M6", S, sub('or (not link.startswith("file://") and re.search(r"\\s", link))', "or False"))       # white-space test dropped
m("M7", S, sub('if CONTROL_CHARS.search(link) or (not link', 'if (CONTROL_CHARS.search(link) and not link.startswith("file://")) or (not link'))  # exemption skips control chars too
m("M8", S, sub('not link.startswith("file://") and re.search', 'not "://" in link and re.search'))     # exemption widened to every scheme
m("M9", S, sub("has_backslash = " + Q + BS + BS + Q + " in link", "has_backslash = False"))   # backslash rule dropped
m("M10", S, sub("wrong_slashes = slashes != " + Q + "//" + Q + " if scheme", "wrong_slashes = False if scheme"))   # slash rule after a scheme dropped
m("M11", S, sub("upper_case_scheme = bool(scheme) and scheme != scheme.lower()", "upper_case_scheme = False"))   # scheme case dropped
m("M12", S, sub("else slashes not in (" + Q + Q + ", " + Q + "//" + Q + ")", "else False"))   # no-scheme leading-slash branch dropped
m("M13", S, sub('path = path[1:]', 'path = path.lstrip("/:")'))                                          # all leading slashes after the host
m("M14", S, sub('if path.endswith("/") and path != "/":', "if False:"))                                  # trailing-slash allowance dropped
m("M15", S, sub('for segment in path.split("/")', 'for segment in path.split("/") if segment != "."'))  # dot segment dropped
m("M16", S, sub('segment in ("", ".", "..")', 'segment in ("", ".")'))                                   # .. dropped
m("M17", S, sub('segment in ("", ".", "..")', 'segment in (".", "..")'))                                 # empty segment dropped
m("M18", S, sub("(?P<scheme>[a-z][a-z0-9+.-]+:)?", "(?P<scheme>[a-z][a-z0-9+.-]*:)?"))                  # one-letter scheme (drive letter)
m("M19", S, sub("(?:[^/\\\\@\\s?#]*@)?", "(?:[^/\\\\@\\s]*@)?"))                                         # user@ may run into a query
m("M20", S, sub("if not isinstance(link, str) or not link:", "if not link:"))                           # non-string guard dropped
m("M21", S, sub('return f"{label} {CONTROL_CHAR_PROBLEM}"', "return CONTROL_CHAR_PROBLEM"))             # label dropped
m("M22", S, sub("return bool(path) and any(", "return any("))   # bare host odd
m("M23", S, sub("holds a control character (a line break", "holds a control char (a line break"))       # sentence changed
m("M24", S, sub("a link on github.com is written in a form", "a link on github is written in a form"))   # sentence changed
m("M25", S, sub("(?:www\\.)?github\\.com\\.?(?=$|[/\\\\:?#])", "(?:www\\.)?github\\.com\\.?"))           # host boundary dropped
m("M26", S, sub('if path[:1] in ("/", ":"):', 'if path[:1] in ("/",):'))                                  # colon (port) not dropped
W = "scripts/" + WU
BLOCK_START = "    # A link that would add a line to the frontmatter, or a github.com link no known form reads"
BLOCK_END = '        print(f"Refusing: {problem}", file=sys.stderr)\n        return 2\n'
m("M30", W, move(BLOCK_START, BLOCK_END, "    is_url = source.startswith((\"http://\", \"https://\"))"))   # before the repo gate
m("M31", W, move(BLOCK_START, BLOCK_END, "    # An arXiv paper link is a PDF: this fetch"))        # no-op position (kept as a control: it IS before arXiv)
m("M32", W, move(BLOCK_START, BLOCK_END, "    # Dedup: if --source-url override"))                  # before dedup
m("M33", W, sub("source_problem = None if Path(source).expanduser().exists() else link_problem(source, " + Q + "--source" + Q + ")", "source_problem = None"))   # --source check dropped
m("M34", W, sub("None if Path(source).expanduser().exists() else link_problem(source, " + Q + "--source" + Q + ")", "link_problem(source, " + Q + "--source" + Q + ")"))   # exemption dropped
m("M35", W, sub("source_url_problem = link_problem(source_url_override, " + Q + "--source-url" + Q + ")", "source_url_problem = None"))   # --source-url check dropped
m("M36", W, sub("print(f" + Q + "Refusing: {problem}" + Q + ", file=sys.stderr)", "print(f" + Q + "Refusing: {problem[:20]}" + Q + ", file=sys.stderr)"))
m("M80", S, sub("return UNREADABLE_LINK if unreadable_github_link(link) else None", "return None"))   # the folded pair rule dropped
m("M81", S, sub("if m and _github_link_spelled_oddly(link, m):", "if m:"))   # every github link odd
m("M82", W, sub("return source_url_problem or source_problem", "return source_problem"))   # --source-url sentence lost when --source is clean
G = "scripts/" + GM
m("M40", G, sub("            failed += 1\n            step[\"deferred\"].append(_row(c[\"url\"], problem, stamp))", "            step[\"deferred\"].append(_row(c[\"url\"], problem, stamp))"))   # skip without failed += 1
m("M41", G, sub('if c["kind"] == "email" and (problem := link_problem(c["url"])):', 'if (problem := link_problem(c["url"])):'))   # link kind checked too
m("M42", G, sub("            print(f\"error: candidate {c['n']} not queued: {problem}\", file=sys.stderr)\n            continue\n", "            print(f\"error: candidate {c['n']} not queued: {problem}\", file=sys.stderr)\n"))   # no continue
m("M43", G, sub('            step["deferred"].append(_row(c["url"], problem, stamp))\n            print(f"error: candidate', '            print(f"error: candidate'))   # not deferred
m("M44", G, sub('print(f"error: candidate {c[\'n\']} not queued: {problem}", file=sys.stderr)', 'pass'))   # not loud
P = "scripts/" + PDF
m("M50", P, sub('if source.startswith(("http://", "https://")) and (problem := link_problem(source, "--source")):', 'if (problem := link_problem(source, "--source")):'))
m("M51", P, move("    # a URL that would add a line to the raw's frontmatter", "        return 2\n", "    is_url = source.startswith((\"http://\", \"https://\"))"))
m("M52", P, sub('print(f"ERROR: {problem}", file=sys.stderr)\n        return 2', 'print(f"ERROR: {problem}", file=sys.stderr)\n        return 1'))
Pg = "scripts/" + PAGE
m("M53", Pg, move("    if problem := link_problem(args.url", "        return 2\n", "    print(f\"Fetching (playwright"))   # after the slot is taken
m("M54", Pg, sub('_err(problem)\n        return 2', '_err(problem)\n        return 1'))
Y = "scripts/" + YT
m("M55", Y, move("    # a link that would add a line to the raw's frontmatter", "        return 2\n", "    td = download_transcript(url)"))
m("M56", Y, sub('print(f"ERROR: {problem}", file=sys.stderr)\n        return 2', 'print(f"ERROR: {problem}", file=sys.stderr)\n        return 1'))
R = "scripts/wiki-fetch-repo.py"
m("M57", R, sub('print(f"ERROR: the URL {CONTROL_CHAR_PROBLEM}", file=sys.stderr)', 'print(f"ERROR: the URL holds a control char", file=sys.stderr)'))
EXTRA = Path(sys.argv[4]) if len(sys.argv) > 4 else None   # optional: a python file adding more m(...) lines (the _NEG mutant)
if EXTRA:
    exec(EXTRA.read_text(encoding="utf-8"))


def run_file(name):
    p = subprocess.run([PY, f"tests/scripts/test_{name}.py"], cwd=SCRATCH, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    lines = p.stdout.strip().splitlines() or [""]
    tail = lines[-1] if lines[-1] else (p.stderr.strip().splitlines() or [""])[-1]
    return p.returncode == 0 and (re.match(r"^(\d+)/\1 passed", lines[-1]) is not None or lines[-1] == "every check passed"), tail


only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] != "-" else None
base = {}
for f in FILES:
    ok, tail = run_file(f)
    base[f] = tail
    print(f"baseline {f}: {tail}", flush=True)
    assert ok, f"unmutated {f} is not green: {tail}"
results = []
for mid, rel, fn in M:
    if only and mid not in only:
        continue
    target, orig_path = SCRATCH / rel, REPO / rel
    orig = orig_path.read_text(encoding="utf-8")
    target.write_text(fn(orig), encoding="utf-8", newline="\n")
    killed_by, tail, t0 = None, "", time.time()
    try:
        for f in FILES:
            ok, tail = run_file(f)
            if not ok:
                killed_by = f
                break
    except subprocess.TimeoutExpired:
        killed_by, tail = f, "timeout"
    finally:
        shutil.copyfile(orig_path, target)
    r = {"id": mid, "file": rel, "change": fn.desc, "killed_by": killed_by, "last_line": tail, "killed": killed_by is not None}
    results.append(r)
    print(f"{mid} {rel}: {'killed by ' + killed_by + ' (' + tail[:70] + ')' if killed_by else 'SURVIVED'}  [{time.time() - t0:.0f}s]", flush=True)
    OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
s = sum(not r["killed"] for r in results)
print(f"total {len(results)}, killed {len(results) - s}, survived {s}")
