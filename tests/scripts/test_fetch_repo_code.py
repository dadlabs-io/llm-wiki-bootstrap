#!/usr/bin/env python3
"""Checks for task #244 (steps 1 and 2): wiki-fetch-repo.py puts a repo's main code in the raw, and says what the raw
holds and what it left out. Never shipped.

    uv run python tests/scripts/test_fetch_repo_code.py    # exit 0 = every check passed

Before: the fetcher kept prose only, so a bare repo link was read from its README with no code behind it. Now the raw
also holds a capped, fixed-rule set of the repo's main code files, whole, under `## Code: <path>`. A local git repo
plays GitHub (`--clone-from`), so no check touches the network. The old checks of the prose raw stay in
test_fetch_repo.py.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
URL = "https://github.com/example/demo-code"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def sized(first: str, last: str, n: int) -> str:
    """A text of exactly n characters (all ASCII): a first line, a run of x, a last line."""
    filler = n - len(first) - len(last) - 3
    return first + "\n" + "x" * filler + "\n" + last + "\n"


def workspace(td: Path, files: dict) -> tuple[Path, Path]:
    """A local git repo holding `files` (str or bytes) and an empty notebook `nb`: (repo, vault)."""
    repo = td / "demo-code"
    for rel, content in files.items():
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))

    # an empty hooks folder: this machine's global pre-commit hook refuses a commit that stages a script
    nohooks = td / "nohooks"
    nohooks.mkdir()

    def git(*a):
        return subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", *a], capture_output=True,
                              text=True, encoding="utf-8")

    git("init", "-q")
    git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    return repo, vault


def fetch(repo: Path, vault: Path, *extra: str):
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb",
                           "--url", URL, "--clone-from", str(repo), "--ingested-by", "test", *extra],
                          capture_output=True, text=True, encoding="utf-8", timeout=180)


def raw_of(vault: Path) -> str:
    raws = sorted((vault / "nb" / "raw").glob("*.md")) if (vault / "nb" / "raw").is_dir() else []
    return raws[0].read_text(encoding="utf-8") if raws else ""


# The fixture of step 1: exact byte sizes, so the cap run below is worked out by hand (see the checks).
STEP1_FILES = {
    "README.md": "# Demo\n\nA demo repo.\n",
    "docs/guide.md": "# Guide\n\nRun it.\n",
    "package.json": sized("{", "//END-OF-PACKAGE", 40),
    "src/app.py": sized("def main():", "# END-OF-APP", 90),
    "src/big.py": sized("def big():", "# END-OF-BIG", 3000),
    "src/user.mapper.ts": sized("export const m = 1;", "//END-OF-MAPPER", 50),
    "src/x.locking.py": sized("x = 1", "# END-OF-LOCKING", 30),
    "assets/blob.py": b"\x00\x01binary\x00 END-OF-BLOB\x00\x00\n",
    "dist/x.min.js": "var a=1;//END-OF-DIST-MIN\n",
    "src/x.min.js": "var b=2;//END-OF-SRC-MIN\n",
    "tests/test_app.py": "def test_app():\n    pass\n# END-OF-TEST\n",
    "src/a.js.map": "{}\n//END-OF-JS-MAP\n",
    "src/types.d.ts": "export type T = 1;\n//END-OF-DTS\n",
    "src/deps.lock": "# END-OF-DEPS-LOCK\n",
    "src/x_pb2.py": "# END-OF-PB2\n",
}


def fetched_raw_lists_main_code_under_code_headings_in_selection_order():
    name = "fetched_raw_lists_main_code_under_code_headings_in_selection_order"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    order =["package.json", "src/app.py", "src/big.py", "src/user.mapper.ts", "src/x.locking.py"]
    at = [text.find(f"## Code: {rel}\n") for rel in order]
    check(f"{name}: the manifest first, then the entry-point name, then the rest by size",
          all(a >= 0 for a in at) and at == sorted(at), at)


def fetched_code_is_fenced_with_its_extension_whole_to_its_last_line():
    name = "fetched_code_is_fenced_with_its_extension_whole_to_its_last_line"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        fetch(repo, vault)
        text = raw_of(vault)
    app = STEP1_FILES["src/app.py"].rstrip()
    check(f"{name}: src/app.py sits in a fence tagged py, with its last line",
          f"## Code: src/app.py\n\n```py\n{app}\n```\n" in text, text[-600:])
    package = STEP1_FILES["package.json"].rstrip()
    check(f"{name}: package.json sits in a fence tagged json, with its last line",
          f"## Code: package.json\n\n```json\n{package}\n```\n" in text, text[-600:])


def fetched_raw_header_counts_prose_files_code_files_plus_code_kb():
    name = "fetched_raw_header_counts_prose_files_code_files_plus_code_kb"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        fetch(repo, vault)
        text = raw_of(vault)
    fm = text.split("\n---\n")[0]
    check(f"{name}: files: still counts the prose only", "\nfiles: 2\n" in fm, fm)
    check(f"{name}: code_files: counts the code sections", "\ncode_files: 5\n" in fm, fm)
    check(f"{name}: code_kb: is the KB of code in the raw (3210 bytes = 3.1 KB)", "\ncode_kb: 3.1\n" in fm, fm)


def code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one():
    name = "code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one"
    # --max-code-kb 0.1 is 102.4 bytes. By hand: package.json 40 fits (40); src/app.py 90 would make 130, out;
    # src/big.py 3000, out; src/user.mapper.ts 50 fits (90): taken though larger files before it were left out;
    # src/x.locking.py 30 would make 120, out; assets/blob.py is 24 bytes, would make 114, out.
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p = fetch(repo, vault, "--max-code-kb", "0.1")
        text = raw_of(vault)
    fm = text.split("\n---\n")[0]
    check(f"{name}: exit 0 although code files were left out", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the manifest and the smaller later file are taken, whole to their last line",
          "## Code: package.json\n" in text and "//END-OF-PACKAGE" in text
          and "## Code: src/user.mapper.ts\n" in text and "//END-OF-MAPPER" in text, text[-500:])
    check(f"{name}: a file that would pass the cap is not taken, not cut short",
          "## Code: src/app.py" not in text and "END-OF-APP" not in text and "x" * 100 not in text
          and "## Code: src/x.locking.py" not in text and "END-OF-LOCKING" not in text, text[-500:])
    check(f"{name}: code_files: is 2", "\ncode_files: 2\n" in fm, fm)


def code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names():
    name = "code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    for rel, marker in (("dist/x.min.js", "END-OF-DIST-MIN"), ("src/x.min.js", "END-OF-SRC-MIN"),
                        ("assets/blob.py", "END-OF-BLOB"), ("tests/test_app.py", "END-OF-TEST"),
                        ("src/a.js.map", "END-OF-JS-MAP"), ("src/types.d.ts", "END-OF-DTS"),
                        ("src/deps.lock", "END-OF-DEPS-LOCK"), ("src/x_pb2.py", "END-OF-PB2")):
        check(f"{name}: {rel} is not in the raw as code",
              f"## Code: {rel}" not in text and marker not in text, rel)
    check(f"{name}: src/user.mapper.ts (not a .map file) is code",
          "## Code: src/user.mapper.ts\n" in text and "//END-OF-MAPPER" in text, text[-300:])
    check(f"{name}: src/x.locking.py (not a .lock file) is code",
          "## Code: src/x.locking.py\n" in text and "# END-OF-LOCKING" in text, text[-300:])


def code_fence_outgrows_the_longest_backtick_run_in_the_file():
    name = "code_fence_outgrows_the_longest_backtick_run_in_the_file"
    body = 'DOC = """\n````\nnot a fence\n````\n"""\n# END-OF-CLI\n'
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n", "cli.py": body})
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: a file with a run of four backticks gets a fence of five",
          f"## Code: cli.py\n\n`````py\n{body.rstrip()}\n`````\n" in text, text[-300:])


# ── step 2: the raw says what it holds and what it left out ──


def summary_of(text: str) -> str:
    return text.split("## Size summary", 1)[1].split("\n## ", 1)[0] if "## Size summary" in text else ""


def size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files():
    name = "size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p1 = fetch(repo, vault)
        full = raw_of(vault)
    check(f"{name}: exit 0", p1.returncode == 0, p1.stderr[-300:])
    # Every candidate counts, taken or not: .py app 90 + big 3000 + x.locking 30 + blob 24 = 3144 B (3.1 KB, 4 files);
    # .ts user.mapper 50 B (0.0 KB, 1 file); .json package.json 40 B (0.0 KB, 1 file).
    rows = summary_of(full)
    check(f"{name}: a table row per extension: files in the repo and KB, taken or not",
          "| extension | files in repo | KB |" in rows and "| .py | 4 | 3.1 |" in rows and "| .ts | 1 | 0.0 |" in rows
          and "| .json | 1 | 0.0 |" in rows, rows)


def left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out():
    name = "left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p1 = fetch(repo, vault)
        full = raw_of(vault)
        for old in (vault / "nb" / "raw").glob("*.md"):
            old.unlink()
        p2 = fetch(repo, vault, "--max-code-kb", "0.1")
        capped = raw_of(vault)
    check(f"{name}: both runs exit 0", p1.returncode == 0 and p2.returncode == 0, (p1.stderr + p2.stderr)[-300:])
    check(f"{name}: a file read and found binary is listed as binary",
          "- `assets/blob.py` · 0.0 KB · binary" in summary_of(full), summary_of(full))
    # --max-code-kb 0.1 takes package.json and src/user.mapper.ts; the other four are over the cap, the largest first.
    cut = summary_of(capped)
    wanted = ["- `src/big.py` · 2.9 KB · over cap", "- `src/app.py` · 0.1 KB · over cap",
              "- `src/x.locking.py` · 0.0 KB · over cap", "- `assets/blob.py` · 0.0 KB · over cap"]
    at = [cut.find(w) for w in wanted]
    check(f"{name}: a file over the cap is listed as over cap, the largest first",
          all(a >= 0 for a in at) and at == sorted(at), cut)
    check(f"{name}: a file that was taken is not in the left-out list",
          "`package.json` ·" not in cut and "`src/user.mapper.ts` ·" not in cut, cut)


def left_out_list_stops_at_the_100_largest_then_counts_the_rest():
    name = "left_out_list_stops_at_the_100_largest_then_counts_the_rest"
    # 102 files f000..f101, f(i) of 100 + i bytes, and a cap of 204.8 bytes: f101 (201 B) is taken, the other 101 are
    # over the cap. The list holds the 100 largest of those (f100..f001); f000 (100 B, 0.1 KB) is the one more.
    files = {"README.md": "# Many\n"}
    for i in range(102):
        files[f"src/f{i:03d}.py"] = sized("x = 1", f"# END-F{i:03d}", 100 + i)
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault, "--max-code-kb", "0.2")
        text = raw_of(vault)
    summary = summary_of(text)
    listed = [l for l in summary.splitlines() if l.startswith("- `src/f") and "over cap" in l]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: 100 files are listed, the largest of the left-out ones first",
          len(listed) == 100 and listed[0].startswith("- `src/f100.py`") and listed[-1].startswith("- `src/f001.py`"),
          (len(listed), listed[:1], listed[-1:]))
    check(f"{name}: the rest are counted with their KB", "…and 1 more (0.1 KB)" in summary, summary[-200:])


def docs_only_repo_saves_with_the_no_code_line():
    name = "docs_only_repo_saves_with_the_no_code_line"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Docs\n\nOnly documents.\n", "docs/guide.md": "# Guide\n\nRead.\n"})
        p = fetch(repo, vault)
        text = raw_of(vault)
    fm = text.split("\n---\n")[0]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the size summary says no code was found",
          "No code files were found: the repository holds only documents." in text, text[-400:])
    check(f"{name}: code_files: 0 and no Code section", "\ncode_files: 0\n" in fm and "## Code:" not in text, fm)


NO_README_FILES = {"docs/guide.md": "# Guide\n\nInstall it.\n", "src/app.py": "def main():\n    pass\n# END-OF-APP\n"}


def repo_without_readme_saves_with_the_no_readme_line():
    name = "repo_without_readme_saves_with_the_no_readme_line"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), NO_README_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the raw says there is no README", "No README in this repository." in text, text[:600])


def repo_without_readme_still_saves_every_prose_file_plus_the_code():
    name = "repo_without_readme_still_saves_every_prose_file_plus_the_code"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), NO_README_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: every prose file and the code are in the raw",
          "## File: docs/guide.md\n" in text and "## Code: src/app.py\n" in text and "# END-OF-APP" in text, text[-400:])


CODE_ONLY_FILES = {"src/app.py": "def main():\n    pass\n# END-OF-APP\n"}


def repo_with_code_only_saves_with_the_no_readme_line():
    name = "repo_with_code_only_saves_with_the_no_readme_line"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), CODE_ONLY_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the raw says there is no README", "No README in this repository." in text, text[:600])


def repo_with_code_only_saves_its_code_counting_no_prose_file():
    name = "repo_with_code_only_saves_its_code_counting_no_prose_file"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), CODE_ONLY_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    fm = text.split("\n---\n")[0]
    check(f"{name}: exit 0, no prose and one code file", p.returncode == 0 and "\nfiles: 0\n" in fm
          and "\ncode_files: 1\n" in fm, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the code section is in the raw", "## Code: src/app.py\n" in text and "# END-OF-APP" in text, text[-400:])


def repo_with_code_only_has_no_left_out_list():
    name = "repo_with_code_only_has_no_left_out_list"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), CODE_ONLY_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: nothing was left out, so no left-out list", "Left out" not in text, text[-300:])


CAP_FILES = {"README.md": "# Cap\n", "src/a.py": sized("a = 1", "# END-OF-A", 1024),
             "src/b.py": sized("b = 1", "# END-OF-B", 1025)}


def code_file_at_exactly_the_cap_is_taken_whole():
    name = "code_file_at_exactly_the_cap_is_taken_whole"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), CAP_FILES)
        p = fetch(repo, vault, "--max-code-kb", "1")
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the 1024-byte file fits a 1 KB cap and is taken whole",
          "## Code: src/a.py\n" in text and "# END-OF-A" in text, text[-300:])


def code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short():
    name = "code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), CAP_FILES)
        p = fetch(repo, vault, "--max-code-kb", "1")
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the 1025-byte file is left out, listed, and not cut short",
          "## Code: src/b.py" not in text and "END-OF-B" not in text and "- `src/b.py` · 1.0 KB · over cap" in text,
          text[-500:])


def repo_with_neither_prose_nor_code_exits_2_with_no_raw():
    name = "repo_with_neither_prose_nor_code_exits_2_with_no_raw"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"assets/logo.png": b"\x89PNG\r\n\x1a\n\x00\x00"})
        p = fetch(repo, vault)
        written = list((vault / "nb" / "raw").glob("*.md")) if (vault / "nb" / "raw").is_dir() else []
    check(f"{name}: exit 2 with an ERROR on stderr", p.returncode == 2 and "ERROR" in p.stderr, (p.returncode, p.stderr[-300:]))
    check(f"{name}: no raw is written", not written, [w.name for w in written])


def clone_failure_exits_3_with_no_raw():
    name = "clone_failure_exits_3_with_no_raw"
    with tempfile.TemporaryDirectory() as td:
        notrepo = Path(td) / "not-a-repo"
        notrepo.mkdir()
        vault = Path(td) / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        p = fetch(notrepo, vault)
        written = list((vault / "nb" / "raw").glob("*.md")) if (vault / "nb" / "raw").is_dir() else []
    check(f"{name}: exit 3 with an ERROR on stderr", p.returncode == 3 and "ERROR" in p.stderr, (p.returncode, p.stderr[-300:]))
    check(f"{name}: no raw is written", not written, [w.name for w in written])


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


def code_ties_in_tier_plus_size_come_in_case_insensitive_path_order():
    name = "code_ties_in_tier_plus_size_come_in_case_insensitive_path_order"
    # git lists src/B.py before src/a.py (byte order); the rule orders equal tier and size by the lower-cased path
    files = {"README.md": "# T\n", "src/B.py": sized("b = 1", "# END-OF-B", 60), "src/a.py": sized("a = 1", "# END-OF-A", 60),
             "src/c.py": sized("c = 1", "# END-OF-C", 60)}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    at = [text.find(f"## Code: src/{n}.py\n") for n in ("a", "B", "c")]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: a.py, then B.py, then c.py", all(x >= 0 for x in at) and at == sorted(at), at)


def code_deeper_than_two_levels_comes_after_shallow_code_whatever_its_size():
    name = "code_deeper_than_two_levels_comes_after_shallow_code_whatever_its_size"
    files = {"README.md": "# T\n", "src/small.py": sized("s = 1", "# END-OF-SMALL", 50),
             "src/pkg/mid.py": sized("m = 1", "# END-OF-MID", 500), "src/pkg/sub/deep.py": sized("d = 1", "# END-OF-DEEP", 2000)}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    # src/small.py is two levels deep (tier 2); the other two are deeper (tier 3), the larger first
    at = [text.find(f"## Code: {rel}\n") for rel in ("src/small.py", "src/pkg/sub/deep.py", "src/pkg/mid.py")]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the shallow file first, then the deeper ones by size", all(x >= 0 for x in at) and at == sorted(at), at)


def max_code_kb_zero_takes_every_candidate_whole_with_no_cap():
    name = "max_code_kb_zero_takes_every_candidate_whole_with_no_cap"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), STEP1_FILES)
        p = fetch(repo, vault, "--max-code-kb", "0")
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the 3000-byte file is taken whole to its last line", "## Code: src/big.py\n" in text and "# END-OF-BIG" in text,
          text[-300:])
    check(f"{name}: all five code files are in the raw", "\ncode_files: 5\n" in text.split("\n---\n")[0], text.split("\n---\n")[0])


def code_file_that_is_not_utf8_without_a_nul_byte_is_left_out_as_binary():
    name = "code_file_that_is_not_utf8_without_a_nul_byte_is_left_out_as_binary"
    files = {"README.md": "# T\n", "src/latin.py": b"caf\xe9 = 1\n# END-OF-LATIN\n", "src/ok.py": "ok = 1\n# END-OF-OK\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the Latin-1 file is not in the raw as code and is listed as binary",
          "## Code: src/latin.py" not in text and "END-OF-LATIN" not in text and "- `src/latin.py` · 0.0 KB · binary" in text,
          text[-400:])
    check(f"{name}: the UTF-8 file beside it is taken", "## Code: src/ok.py\n" in text, text[-400:])


def code_cap_counts_the_bytes_of_a_file_not_its_characters():
    name = "code_cap_counts_the_bytes_of_a_file_not_its_characters"
    # each file is 99 bytes (51 characters): 2 + 48 two-byte letters + a newline. A 0.15 KB cap is 153.6 bytes: the first
    # fits (99), the second would make 198, over; counted in characters (51 + 51 = 102) both would fit
    body = ("# " + "é" * 48 + "\n").encode("utf-8")
    files = {"README.md": "# T\n", "src/a.py": body, "src/b.py": body}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault, "--max-code-kb", "0.15")
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the first file is taken and the second is left out over the cap",
          "## Code: src/a.py\n" in text and "## Code: src/b.py" not in text and "- `src/b.py` · 0.1 KB · over cap" in text, text[-400:])
    check(f"{name}: code_kb: is the 99 bytes of the file taken, 0.1 KB, not its 50 characters",
          "\ncode_kb: 0.1\n" in text.split("\n---\n")[0], text.split("\n---\n")[0])


def code_filter_leaves_out_generated_grpc_stubs():
    name = "code_filter_leaves_out_generated_grpc_stubs"
    files = {"README.md": "# T\n", "src/x_pb2_grpc.py": "# END-OF-GRPC\n", "src/real.py": "real = 1\n# END-OF-REAL\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: the gRPC stub is not code in the raw, the real file is",
          "## Code: src/x_pb2_grpc.py" not in text and "END-OF-GRPC" not in text and "## Code: src/real.py\n" in text, text[-300:])


def code_filter_leaves_out_code_under_a_language_folder():
    name = "code_filter_leaves_out_code_under_a_language_folder"
    files = {"README.md": "# T\n", "zh/tool.py": "# END-OF-ZH\n", "src/tool.py": "tool = 1\n# END-OF-TOOL\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: zh/tool.py (a language folder) is out, src/tool.py is in",
          "## Code: zh/tool.py" not in text and "END-OF-ZH" not in text and "## Code: src/tool.py\n" in text, text[-300:])


def manifest_below_the_root_is_not_code():
    name = "manifest_below_the_root_is_not_code"
    files = {"README.md": "# T\n", "web/package.json": '{"name": "web"}\n// END-OF-WEB-PKG\n', "package.json": '{"name": "root"}\n// END-OF-ROOT-PKG\n'}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: web/package.json is not in the raw, the root package.json is",
          "## Code: web/package.json" not in text and "END-OF-WEB-PKG" not in text and "## Code: package.json\n" in text, text[-300:])


def manifest_names_match_in_any_letter_case():
    name = "manifest_names_match_in_any_letter_case"
    files = {"README.md": "# T\n", "Makefile": "all:\n\techo hi\n# END-OF-MAKEFILE\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: a root Makefile is code", "## Code: Makefile\n" in text and "# END-OF-MAKEFILE" in text, text[-300:])


def code_suffixes_match_in_any_letter_case():
    name = "code_suffixes_match_in_any_letter_case"
    files = {"README.md": "# T\n", "src/RUN.PY": "run = 1\n# END-OF-RUN-PY\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: src/RUN.PY is code", "## Code: src/RUN.PY\n" in text and "# END-OF-RUN-PY" in text, text[-300:])


def left_out_list_of_exactly_100_files_has_no_further_count_line():
    name = "left_out_list_of_exactly_100_files_has_no_further_count_line"
    # 101 files f000..f100 of 100 + i bytes and a 204.8-byte cap: f100 (200 B) is taken, the other 100 are over the cap
    files = {"README.md": "# Many\n"}
    for i in range(101):
        files[f"src/f{i:03d}.py"] = sized("x = 1", f"# END-F{i:03d}", 100 + i)
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault, "--max-code-kb", "0.2")
        text = raw_of(vault)
    summary = summary_of(text)
    listed = [l for l in summary.splitlines() if l.startswith("- `src/f") and "over cap" in l]
    check(f"{name}: exit 0 and 100 files are listed", p.returncode == 0 and len(listed) == 100, (p.returncode, len(listed)))
    check(f"{name}: no line counts further files", "…and" not in summary, summary[-200:])


def repo_with_only_a_nested_readme_says_there_is_no_readme():
    name = "repo_with_only_a_nested_readme_says_there_is_no_readme"
    files = {"docs/README.md": "# Docs readme\n\nNested.\n", "src/app.py": "def main():\n    pass\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-300:])
    check(f"{name}: a README below the root is no README of the repository", "No README in this repository." in text, text[:600])


# ── a path holding a control character cannot be listed in the raw's header ──


def plumbing_workspace(td: Path, files: dict) -> tuple[Path, Path]:
    """Like workspace(), but the tree is written with git's own commands, so a path may hold a line break, a tab or a
    carriage return (no file system here could create one): (repo, vault)."""
    repo = td / "demo-code"
    repo.mkdir()
    nohooks = td / "nohooks"
    nohooks.mkdir()

    def git(*a, text: str | None = None) -> str:
        r = subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", "-c", "core.protectNTFS=false",
                            "-c", "user.name=t", "-c", "user.email=t@t", *a], input=text, capture_output=True, text=True,
                           encoding="utf-8")
        assert r.returncode == 0, (a, r.stderr)
        return r.stdout.strip()

    git("init", "-q")
    for rel, content in files.items():
        git("update-index", "--add", "--cacheinfo", f"100644,{git('hash-object', '-w', '--stdin', text=content)},{rel}")
    git("update-ref", "HEAD", git("commit-tree", git("write-tree"), "-m", "init"))
    vault = td / "vault"
    (vault / "nb" / "wiki").mkdir(parents=True)
    return repo, vault


CONTROL_PATH_FILES = {
    "README.md": "# Demo\n\nA demo repo.\n",
    "a.md": "# A\n\nThe a text.\n",
    "b\nc.md": "# B\n\nEND-OF-LF-DOC\n",
    "r\rs.md": "# R\n\nEND-OF-CR-DOC\n",
    "z.md": "# Z\n\nThe z text.\n",
    "src/ok.py": "ok = 1\n# END-OF-OK\n",
    "src/x\ty.py": "x = 1\n# END-OF-TAB-CODE\n",
}


def paths_with_a_control_character_are_left_out_listed_escaped_with_the_reason():
    name = "paths_with_a_control_character_are_left_out_listed_escaped_with_the_reason"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = plumbing_workspace(Path(td), CONTROL_PATH_FILES)
        p = fetch(repo, vault)
        text = raw_of(vault)
    fm = text.split("\n---\n")[0]
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    listed = text.split("Files, in the order below:\n\n", 1)[1].split("\n\n", 1)[0] if "Files, in the order below:" in text else ""
    check(f"{name}: the header's file list holds the three safe docs, whole, in order",
          listed == "- `README.md`\n- `a.md`\n- `z.md`", listed)
    check(f"{name}: each safe doc after the bad paths has its own section",
          "\n## File: a.md\n\n# A\n\nThe a text." in text and "\n## File: z.md\n\n# Z\n\nThe z text." in text, text[-500:])
    check(f"{name}: none of the three bad paths' text is in the raw",
          not any(m in text for m in ("END-OF-LF-DOC", "END-OF-CR-DOC", "END-OF-TAB-CODE")), text[-500:])
    check(f"{name}: no raw heading line or list line holds the bad paths unescaped",
          "b\nc.md" not in text and "r\rs.md" not in text and "x\ty.py" not in text, text[-500:])
    check(f"{name}: the code list and the counts hold the safe file only",
          "Code files, in the order below:\n\n- `src/ok.py`\n" in text and "\nfiles: 3\n" in fm and "\ncode_files: 1\n" in fm, fm)
    summary = summary_of(text)
    for escaped in ("b\\x0ac.md", "r\\x0ds.md", "src/x\\x09y.py"):
        check(f"{name}: {escaped} is listed in the size summary with its reason",
              f"- `{escaped}` · 0.0 KB · control character in the path" in summary, summary)


def docs_only_repo_with_a_control_character_path_lists_it_under_the_no_code_line():
    name = "docs_only_repo_with_a_control_character_path_lists_it_under_the_no_code_line"
    files = {"README.md": "# Demo\n", "b\nc.md": "# B\n\nEND-OF-LF-DOC\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = plumbing_workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    summary = summary_of(text)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the no-code line stays and the left-out bad path is listed after it",
          "No code files were found: the repository holds only documents." in summary
          and "- `b\\x0ac.md` · 0.0 KB · control character in the path" in summary and "END-OF-LF-DOC" not in text
          and summary.index("No code files") < summary.index("- `b\\x0ac.md`"), summary)


def url_holding_a_control_character_exits_2_writing_no_raw():
    name = "url_holding_a_control_character_exits_2_writing_no_raw"
    for label, char in (("line feed", "\n"), ("tab", "\t"), ("carriage return", "\r")):
        with tempfile.TemporaryDirectory() as td:
            repo, vault = workspace(Path(td), {"README.md": "# Demo\n"})
            p = fetch(repo, vault, "--url", f"{URL}?x=1{char}type: forged")
            text = raw_of(vault)
        check(f"{name}: {label}: exit 2 with the reason on stderr", p.returncode == 2 and "control character" in p.stderr,
              (p.returncode, p.stderr[-300:]))
        check(f"{name}: {label}: no raw is written", text == "", text[:200])


LINE_BREAKS = (("vertical tab", "\x0b"), ("form feed", "\x0c"), ("file separator", "\x1c"), ("group separator", "\x1d"),
               ("record separator", "\x1e"), ("delete", "\x7f"), ("C1 start", "\x80"), ("next line", "\x85"), ("C1 end", "\x9f"),
               ("line separator", " "), ("paragraph separator", " "))   # str.splitlines() breaks on the ones past the C0 range


def url_holding_a_line_break_character_or_c1_control_exits_2_writing_no_raw():
    name = "url_holding_a_line_break_character_or_c1_control_exits_2_writing_no_raw"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n"})
        for label, char in LINE_BREAKS:
            p = fetch(repo, vault, "--url", f"{URL}?x=1{char}type: forged")
            check(f"{name}: {label}: exit 2 with the reason on stderr", p.returncode == 2 and "control character" in p.stderr,
                  (p.returncode, p.stderr[-300:]))
        text = raw_of(vault)
    check(f"{name}: no raw is written for any of them", text == "", ascii(text[:200]))


def paths_holding_a_line_break_character_or_c1_control_are_left_out_listed_escaped_with_the_reason():
    name = "paths_holding_a_line_break_character_or_c1_control_are_left_out_listed_escaped_with_the_reason"
    files = {"README.md": "# Demo\n\nA demo repo.\n", "b c.md": "# B\n\nEND-OF-LS-DOC\n", "d\x85e.md": "# D\n\nEND-OF-NEL-DOC\n",
             "z.md": "# Z\n\nThe z text.\n", "src/f g.py": "f = 1\n# END-OF-PS-CODE\n", "src/ok.py": "ok = 1\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = plumbing_workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, ascii((p.stdout + p.stderr)[-400:]))
    check(f"{name}: none of the three paths' text is in the raw",
          not any(m in text for m in ("END-OF-LS-DOC", "END-OF-NEL-DOC", "END-OF-PS-CODE")), ascii(text[-500:]))
    check(f"{name}: no line break character of the paths is in the raw", not any(c in text for c in (" ", " ", "\x85")),
          [hex(ord(c)) for c in (" ", " ", "\x85") if c in text])
    check(f"{name}: str.splitlines() breaks the raw only where it has a line feed", len(text.splitlines()) == text.count("\n") + (not text.endswith("\n")),
          (len(text.splitlines()), text.count("\n")))
    summary = summary_of(text)
    for escaped in ("b\\u2028c.md", "d\\x85e.md", "src/f\\u2029g.py"):
        check(f"{name}: {escaped} is listed in the size summary with its reason",
              f"- `{escaped}` · 0.0 KB · control character in the path" in summary, ascii(summary))
    listed = text.split("Files, in the order below:\n\n", 1)[1].split("\n\n", 1)[0] if "Files, in the order below:" in text else ""
    check(f"{name}: the header's file list holds the two safe docs", listed == "- `README.md`\n- `z.md`", ascii(listed))


def owner_or_name_outside_the_github_alphabet_or_made_of_dots_exits_2_with_no_clone_writing_no_raw():
    name = "owner_or_name_outside_the_github_alphabet_or_made_of_dots_exits_2_with_no_clone_writing_no_raw"
    for label, url in (("name ..", "https://github.com/example/.."), ("name .", "https://github.com/example/."),
                       ("name with a backslash", "https://github.com/example/a\\b"), ("owner ..", "https://github.com/../demo"),
                       ("owner with a backslash", "https://github.com/a\\b/demo")):
        with tempfile.TemporaryDirectory() as td:
            repo, vault = workspace(Path(td), {"README.md": "# Demo\n"})
            p = fetch(repo, vault, "--url", url)
            text = raw_of(vault)
        check(f"{name}: {label}: exit 2 with the reason on stderr", p.returncode == 2 and "ERROR" in p.stderr,
              (p.returncode, p.stderr[-300:]))
        check(f"{name}: {label}: no clone is started and no raw is written", "Cloning" not in p.stdout and text == "",
              (p.stdout[-200:], text[:200]))


def repo_named_like_a_windows_device_is_cloned_into_a_folder_the_url_does_not_name():
    name = "repo_named_like_a_windows_device_is_cloned_into_a_folder_the_url_does_not_name"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n\nEND-OF-DEVICE-REPO\n"})
        p = fetch(repo, vault, "--url", "https://github.com/example/aux")
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the raw holds the README", "END-OF-DEVICE-REPO" in text, text[-300:])


def default_code_cap_takes_a_300_kb_file_whole_leaving_out_a_second_file_that_does_not_fit():
    name = "default_code_cap_takes_a_300_kb_file_whole_leaving_out_a_second_file_that_does_not_fit"
    files = {"README.md": "# Demo\n", "src/a.py": sized("def a():", "# END-OF-A", 300 * 1024),
             "src/b.py": sized("def b():", "# END-OF-B", 100)}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the 307200-byte file is taken whole under the default cap",
          "\n## Code: src/a.py\n" in text and "# END-OF-A" in text, text[:300])
    check(f"{name}: the 100-byte file after it does not fit, is not in the raw and is listed as over the cap",
          "END-OF-B" not in text and "- `src/b.py` · 0.1 KB · over cap" in summary_of(text), summary_of(text))


def unit_separator_in_a_doc_path_is_left_out_listed_while_a_control_path_no_rule_takes_is_not_listed():
    name = "unit_separator_in_a_doc_path_is_left_out_listed_while_a_control_path_no_rule_takes_is_not_listed"
    files = {"README.md": "# Demo\n", "a\x1fb.md": "# U\n\nEND-OF-US-DOC\n", "img\nx.png": "png\n"}
    with tempfile.TemporaryDirectory() as td:
        repo, vault = plumbing_workspace(Path(td), files)
        p = fetch(repo, vault)
        text = raw_of(vault)
    summary = summary_of(text)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the doc whose path holds U+001F is left out of the raw and listed escaped with the reason",
          "END-OF-US-DOC" not in text and "- `a\\x1fb.md` · 0.0 KB · control character in the path" in summary, summary)
    check(f"{name}: the png whose path holds a line break would never have been taken, so it is not listed",
          "img" not in summary and "x.png" not in summary, summary)


def empty_code_file_is_taken_as_an_empty_section_not_left_out_as_binary():
    name = "empty_code_file_is_taken_as_an_empty_section_not_left_out_as_binary"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n", "src/empty.py": ""})
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0", p.returncode == 0, (p.stdout + p.stderr)[-400:])
    check(f"{name}: the empty file has its code section", "\n## Code: src/empty.py\n" in text, text[-400:])
    check(f"{name}: it is not listed as left out", "src/empty.py` ·" not in summary_of(text), summary_of(text))


def path_that_is_not_utf8_is_ignored_when_no_rule_would_take_it():
    name = "path_that_is_not_utf8_is_ignored_when_no_rule_would_take_it"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        repo = td / "demo-code"
        repo.mkdir()
        nohooks = td / "nohooks"
        nohooks.mkdir()

        def git(*a, data=None):
            return subprocess.run(["git", "-C", str(repo), "-c", f"core.hooksPath={nohooks}", "-c", "user.name=t",
                                   "-c", "user.email=t@t", *a], input=data, capture_output=True)

        git("init", "-q")
        oid = git("hash-object", "-w", "--stdin", data=b"# Demo\n").stdout.strip()
        git("update-index", "--add", "-z", "--index-info",
            data=b"100644 " + oid + b"\tREADME.md\0" + b"100644 " + oid + b"\tassets/caf\xe9.png\0")
        commit = git("commit-tree", git("write-tree").stdout.strip().decode(), "-m", "init").stdout.strip().decode()
        git("update-ref", "HEAD", commit)
        vault = td / "vault"
        (vault / "nb" / "wiki").mkdir(parents=True)
        p = fetch(repo, vault)
        text = raw_of(vault)
    check(f"{name}: exit 0 and the README is in the raw (the undecodable path did not crash the listing)",
          p.returncode == 0 and "\n## File: README.md\n" in text, (p.returncode, (p.stdout + p.stderr)[-400:]))


def url_with_a_trailing_line_break_is_read_as_the_plain_link():
    name = "url_with_a_trailing_line_break_is_read_as_the_plain_link"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n"})
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb", "--url",
                            URL + "\n", "--clone-from", str(repo), "--ingested-by", "test"], capture_output=True, text=True,
                           encoding="utf-8", timeout=180)
        text = raw_of(vault)
    check(f"{name}: exit 0 and a raw is saved (surrounding white space is the user's paste, not a control character in the link)",
          p.returncode == 0 and "\n## File: README.md\n" in text, (p.returncode, (p.stdout + p.stderr)[-400:]))


def owner_with_an_underscore_plus_name_with_a_dot_are_fetched():
    name = "owner_with_an_underscore_plus_name_with_a_dot_are_fetched"
    with tempfile.TemporaryDirectory() as td:
        repo, vault = workspace(Path(td), {"README.md": "# Demo\n"})
        p = subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--vault", str(vault), "--topic", "nb", "--url",
                            "https://github.com/own_er/my.repo", "--clone-from", str(repo), "--ingested-by", "test"],
                           capture_output=True, text=True, encoding="utf-8", timeout=180)
        text = raw_of(vault)
    check(f"{name}: exit 0 and a raw is saved", p.returncode == 0 and "\n## File: README.md\n" in text,
          (p.returncode, (p.stdout + p.stderr)[-400:]))


TESTS = (
    owner_or_name_outside_the_github_alphabet_or_made_of_dots_exits_2_with_no_clone_writing_no_raw,
    repo_named_like_a_windows_device_is_cloned_into_a_folder_the_url_does_not_name,
    url_holding_a_line_break_character_or_c1_control_exits_2_writing_no_raw,
    paths_holding_a_line_break_character_or_c1_control_are_left_out_listed_escaped_with_the_reason,
    url_holding_a_control_character_exits_2_writing_no_raw,
    paths_with_a_control_character_are_left_out_listed_escaped_with_the_reason,
    docs_only_repo_with_a_control_character_path_lists_it_under_the_no_code_line,
    code_ties_in_tier_plus_size_come_in_case_insensitive_path_order,
    code_deeper_than_two_levels_comes_after_shallow_code_whatever_its_size,
    max_code_kb_zero_takes_every_candidate_whole_with_no_cap,
    code_file_that_is_not_utf8_without_a_nul_byte_is_left_out_as_binary,
    code_cap_counts_the_bytes_of_a_file_not_its_characters,
    code_filter_leaves_out_generated_grpc_stubs,
    code_filter_leaves_out_code_under_a_language_folder,
    manifest_below_the_root_is_not_code,
    manifest_names_match_in_any_letter_case,
    code_suffixes_match_in_any_letter_case,
    left_out_list_of_exactly_100_files_has_no_further_count_line,
    repo_with_only_a_nested_readme_says_there_is_no_readme,
    fetched_raw_lists_main_code_under_code_headings_in_selection_order,
    fetched_code_is_fenced_with_its_extension_whole_to_its_last_line,
    fetched_raw_header_counts_prose_files_code_files_plus_code_kb,
    code_cap_skips_a_file_that_does_not_fit_then_takes_a_smaller_later_one,
    code_filter_leaves_out_generated_binary_test_files_but_keeps_lookalike_names,
    code_fence_outgrows_the_longest_backtick_run_in_the_file,
    size_summary_lists_a_row_per_extension_counting_taken_plus_left_out_files,
    left_out_list_marks_binary_plus_over_cap_files_largest_first_leaving_taken_files_out,
    left_out_list_stops_at_the_100_largest_then_counts_the_rest,
    docs_only_repo_saves_with_the_no_code_line,
    repo_without_readme_saves_with_the_no_readme_line,
    repo_without_readme_still_saves_every_prose_file_plus_the_code,
    repo_with_code_only_saves_with_the_no_readme_line,
    repo_with_code_only_saves_its_code_counting_no_prose_file,
    repo_with_code_only_has_no_left_out_list,
    code_file_at_exactly_the_cap_is_taken_whole,
    code_file_one_byte_over_the_cap_is_listed_as_left_out_not_cut_short,
    repo_with_neither_prose_nor_code_exits_2_with_no_raw,
    clone_failure_exits_3_with_no_raw,
    default_code_cap_takes_a_300_kb_file_whole_leaving_out_a_second_file_that_does_not_fit,
    unit_separator_in_a_doc_path_is_left_out_listed_while_a_control_path_no_rule_takes_is_not_listed,
    empty_code_file_is_taken_as_an_empty_section_not_left_out_as_binary,
    path_that_is_not_utf8_is_ignored_when_no_rule_would_take_it,
    url_with_a_trailing_line_break_is_read_as_the_plain_link,
    owner_with_an_underscore_plus_name_with_a_dot_are_fetched,
)


def run(test):
    try:
        test()
    except Exception as exc:  # a crashed test is a failed test, named
        check(f"{test.__name__}: raised {exc!r}", False)


for t in TESTS:
    run(t)

failed = [n for ok, n in results if not ok]
for ok, n in results:
    print(("PASS " if ok else "FAIL ") + n)
print(f"\n{len(results) - len(failed)}/{len(results)} passed")
sys.exit(1 if failed else 0)
