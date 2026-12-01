#!/usr/bin/env python3
"""Checks for task #244 step 12: the wiki-update suite's seed folders become local git repos that a GitHub URL resolves
to. Never shipped.

    uv run python tests/scripts/test_wiki_update_fixture_repos.py    # exit 0 = every check passed

A git repo cannot be a static seed file, so `tests/skills/wiki-update/check.py` turns each folder under
`fixtures/repos/<owner>__<name>/` into a local repo in the sandbox and adds git's `url.<path>.insteadOf` mapping
(`GIT_CONFIG_COUNT/KEY/VALUE`) to `ctx["env"]`, the environment `run_skill_test.py` merges into the model's session. No
check here runs a model, and `setup()` runs with a stand-in for qmd. One check reaches the network:
`clone_without_the_env_mapping_exits_3_with_no_raw` runs the fetcher with no mapping, so git goes to github.com for the
fixture's name and fails there (exit 3); it passes for any clone failure, an offline one included.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
CHECK = ROOT / "tests" / "skills" / "wiki-update" / "check.py"
OWNER = "llmwiki-fixture-1mqe8ajz7v"
SEED = f"{OWNER}__tiny-example"
URL = f"https://github.com/{OWNER}/tiny-example"

results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def load_suite():
    spec = importlib.util.spec_from_file_location("check_wiki_update_fixture_repos", CHECK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # setup() builds a qmd index of the sandbox notebook; a stand-in that exits 0 keeps these checks free and fast
    mod._qmd = lambda: [sys.executable, "-c", "pass"]
    return mod


def fetch(ctx: dict, env: dict):
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-fetch-repo.py"), "--topic", "skilltest", "--url", URL,
                           "--ingested-by", "test"], cwd=ctx["project"], capture_output=True, text=True,
                          encoding="utf-8", timeout=180, env=env)


def raws(ctx: dict) -> list[Path]:
    raw_dir = ctx["notebook"] / "raw"
    return sorted(p for p in raw_dir.glob("*.md") if "github-repo" in p.read_text(encoding="utf-8", errors="replace"))


def seeds(td: Path, *names: str) -> Path:
    """A fixtures folder holding one README-only seed folder per name."""
    root = td / "fixtures"
    for n in names:
        (root / n).mkdir(parents=True)
        (root / n / "README.md").write_text(f"# {n}\n\nA seed.\n", encoding="utf-8")
    return root


def seed_folder_is_cloned_from_its_github_url_through_the_env_mapping():
    name = "seed_folder_is_cloned_from_its_github_url_through_the_env_mapping"
    with tempfile.TemporaryDirectory() as t:
        suite = load_suite()
        ctx = suite.setup("sonnet", Path(t) / "run" / "sandbox", ROOT)
        env = {**os.environ, **ctx["env"], "GIT_TERMINAL_PROMPT": "0"}
        mapped = [v for k, v in ctx["env"].items() if k.startswith("GIT_CONFIG_VALUE_")]
        check(f"{name}: ctx env maps the seed's GitHub clone URL", f"{URL}.git" in mapped, mapped)
        p = fetch(ctx, env)
        check(f"{name}: wiki-fetch-repo.py on the seed's GitHub URL exits 0", p.returncode == 0,
              (p.returncode, p.stderr[-300:]))
        found = raws(ctx)
        check(f"{name}: one github-repo raw is written", len(found) == 1, [r.name for r in found])
        text = found[0].read_text(encoding="utf-8") if found else ""
        check(f"{name}: the raw holds the seed's README text", "It holds one command, `greet`" in text)
        check(f"{name}: the raw holds the seed's code under a Code heading",
              "## Code: src/main.py" in text and "def greet(name: str)" in text)


def clone_without_the_env_mapping_exits_3_with_no_raw():
    name = "clone_without_the_env_mapping_exits_3_with_no_raw"
    with tempfile.TemporaryDirectory() as t:
        suite = load_suite()
        ctx = suite.setup("sonnet", Path(t) / "run" / "sandbox", ROOT)
        env = {k: v for k, v in {**os.environ, **ctx["env"], "GIT_TERMINAL_PROMPT": "0"}.items()
               if not k.startswith("GIT_CONFIG_")}
        p = fetch(ctx, env)
        check(f"{name}: the same run without the GIT_CONFIG_* mapping exits 3 (clone failed)",
              p.returncode == 3 and "git clone failed" in p.stderr, (p.returncode, p.stderr[-300:]))
        check(f"{name}: no raw is written", not raws(ctx), [r.name for r in raws(ctx)])


def two_seed_folders_get_two_numbered_env_mappings():
    name = "two_seed_folders_get_two_numbered_env_mappings"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        suite = load_suite()
        env = suite.build_fixture_repos(td / "sandbox", seeds(td, "ownera__first-repo", "ownerb__second__repo"))
        check(f"{name}: GIT_CONFIG_COUNT is 2", env.get("GIT_CONFIG_COUNT") == "2", env.get("GIT_CONFIG_COUNT"))
        want = {"https://github.com/ownera/first-repo.git": "ownera__first-repo",
                "https://github.com/ownerb/second__repo.git": "ownerb__second__repo"}
        got = {}
        for i in range(2):
            key = env.get(f"GIT_CONFIG_KEY_{i}", "")
            folder = key[len("url."):-len(".insteadOf")] if key.startswith("url.") and key.endswith(".insteadOf") else ""
            got[env.get(f"GIT_CONFIG_VALUE_{i}", "")] = Path(folder).name if folder else ""
            check(f"{name}: key {i} is url.<sandbox repo folder>.insteadOf and that folder is a git repo",
                  bool(folder) and (Path(folder) / ".git").is_dir() and Path(folder).resolve().is_relative_to((td / "sandbox").resolve()),
                  key)
        check(f"{name}: each clone URL (owner and repo split at the first double underscore) maps to its own seed's folder",
              got == want, got)


def seed_folder_named_without_double_underscore_raises_naming_the_folder():
    name = "seed_folder_named_without_double_underscore_raises_naming_the_folder"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        suite = load_suite()
        root = seeds(td, "ownera__fine", "no-separator-here")
        try:
            suite.build_fixture_repos(td / "sandbox", root)
            raised = ""
        except ValueError as exc:
            raised = str(exc)
        check(f"{name}: a ValueError names the folder", "no-separator-here" in raised, raised or "nothing raised")


def existing_sandbox_repo_folder_raises_leaving_its_content_untouched():
    name = "existing_sandbox_repo_folder_raises_leaving_its_content_untouched"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        suite = load_suite()
        taken = td / "sandbox" / "repos" / "ownera__fine"
        taken.mkdir(parents=True)
        (taken / "keep.txt").write_text("mine", encoding="utf-8")
        try:
            suite.build_fixture_repos(td / "sandbox", seeds(td, "ownera__fine"))
            raised = ""
        except FileExistsError as exc:
            raised = str(exc)
        check(f"{name}: a FileExistsError names the folder", "ownera__fine" in raised, raised or "nothing raised")
        check(f"{name}: the folder already there is unchanged (no README copied in, no .git made)",
              sorted(p.name for p in taken.iterdir()) == ["keep.txt"], sorted(p.name for p in taken.iterdir()))
        check(f"{name}: its file still reads as before", (taken / "keep.txt").read_text(encoding="utf-8") == "mine")


def seed_folder_holding_neither_readme_nor_code_is_still_a_repo():
    name = "seed_folder_holding_neither_readme_nor_code_is_still_a_repo"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        suite = load_suite()
        root = td / "fixtures"
        (root / "ownera__bare").mkdir(parents=True)
        (root / "ownera__bare" / "LICENSE").write_text("MIT\n", encoding="utf-8")
        suite.build_fixture_repos(td / "sandbox", root)
        repo = td / "sandbox" / "repos" / "ownera__bare"
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "HEAD"], capture_output=True, text=True)
        check(f"{name}: the folder is a git repo with a commit", head.returncode == 0 and (repo / ".git").is_dir(),
              head.stderr[-200:])


# A session's Python reads a raw GitHub URL over HTTP (the old wiki-update.py fetched a bare repo link's README so). The
# suite's env puts tests/skills/_fixture_http/sitecustomize.py on PYTHONPATH so such a URL reaches the seed folder. The
# probe runs under a dead proxy: whatever is not served from disk fails at once and offline, never on the network.
DEAD_PROXY = "http://127.0.0.1:9"
RAW_README = f"https://raw.githubusercontent.com/{OWNER}/tiny-example/HEAD/README.md"
PROBE = (
    "import sys, urllib.error, urllib.request\n"
    "try:\n"
    "    r = urllib.request.urlopen(sys.argv[1], timeout=20)\n"
    "    sys.stdout.buffer.write(('OK ' + str(r.status) + '\\n').encode() + r.read())\n"
    "except urllib.error.HTTPError as e:\n"
    "    sys.stdout.write('HTTP ' + str(e.code))\n"
    "except Exception as e:\n"
    "    sys.stdout.write('ERR ' + type(e).__name__)\n"
)


def probe(url: str, env: dict):
    """What a session's Python gets from urlopen(url): the probe's one line (`OK 200` and the body, `HTTP <code>`, `ERR <type>`)."""
    env = {k: v for k, v in env.items() if k.upper() not in ("NO_PROXY", "ALL_PROXY")}
    env.update(HTTPS_PROXY=DEAD_PROXY, HTTP_PROXY=DEAD_PROXY, https_proxy=DEAD_PROXY, http_proxy=DEAD_PROXY, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, "-c", PROBE, url], capture_output=True, text=True, encoding="utf-8",
                          timeout=60, env=env).stdout


def seam_env(ctx: dict, drop: tuple = ()) -> dict:
    return {k: v for k, v in {**os.environ, **ctx["env"]}.items() if k not in drop}


def seed_raw_readme_url_is_served_from_the_seed_folder_through_the_env_seam():
    name = "seed_raw_readme_url_is_served_from_the_seed_folder_through_the_env_seam"
    with tempfile.TemporaryDirectory() as t:
        suite = load_suite()
        ctx = suite.setup("sonnet", Path(t) / "run" / "sandbox", ROOT)
        got = probe(RAW_README, seam_env(ctx))
        want = (suite.FIXTURE_REPOS / SEED / "README.md").read_text(encoding="utf-8")
        check(f"{name}: urlopen of the seed's raw README URL answers 200 with the seed's README text",
              got == "OK 200\n" + want, got[:200])
        missing = probe(RAW_README.replace("README.md", "no-such-file.md"), seam_env(ctx))
        check(f"{name}: a file the seed folder lacks is a 404, as on GitHub", missing == "HTTP 404", missing[:200])


def seed_raw_readme_url_is_not_served_locally_without_the_seam_env():
    name = "seed_raw_readme_url_is_not_served_locally_without_the_seam_env"
    with tempfile.TemporaryDirectory() as t:
        suite = load_suite()
        ctx = suite.setup("sonnet", Path(t) / "run" / "sandbox", ROOT)
        got = probe(RAW_README, seam_env(ctx, drop=("PYTHONPATH", "LLMWIKI_FIXTURE_REPOS")))
        check(f"{name}: without PYTHONPATH and LLMWIKI_FIXTURE_REPOS the URL goes to the network layer (here the dead proxy)",
              got.startswith("ERR "), got[:200])


def raw_url_of_a_repo_that_is_no_seed_is_passed_through_not_read_from_disk():
    name = "raw_url_of_a_repo_that_is_no_seed_is_passed_through_not_read_from_disk"
    with tempfile.TemporaryDirectory() as t:
        suite = load_suite()
        ctx = suite.setup("sonnet", Path(t) / "run" / "sandbox", ROOT)
        for url in (f"https://raw.githubusercontent.com/{OWNER}/not-a-seed/HEAD/README.md",
                    "https://raw.githubusercontent.com/python/cpython/HEAD/README.rst", "https://example.com/README.md"):
            got = probe(url, seam_env(ctx))
            check(f"{name}: {url} goes to the network layer, not to a file", got.startswith("ERR "), got[:200])


def fixture_env_puts_the_seam_folder_first_keeping_an_existing_pythonpath_without_an_empty_entry():
    name = "fixture_env_puts_the_seam_folder_first_keeping_an_existing_pythonpath_without_an_empty_entry"
    seam = ROOT / "tests" / "skills" / "_fixture_http"
    saved = os.environ.get("PYTHONPATH")
    try:
        with tempfile.TemporaryDirectory() as t:
            td = Path(t)
            suite = load_suite()
            os.environ.pop("PYTHONPATH", None)
            bare = suite.build_fixture_repos(td / "one", seeds(td, "ownera__first-repo"))
            check(f"{name}: with no PYTHONPATH set it is the seam folder alone (no trailing separator)",
                  Path(bare.get("PYTHONPATH", "")) == seam and os.pathsep not in bare.get("PYTHONPATH", ""), bare.get("PYTHONPATH"))
            os.environ["PYTHONPATH"] = "elsewhere"
            kept = suite.build_fixture_repos(td / "two", seeds(td, "ownerb__second-repo"))
            parts = kept.get("PYTHONPATH", "").split(os.pathsep)
            check(f"{name}: with PYTHONPATH set it is the seam folder first, then the old value",
                  len(parts) == 2 and Path(parts[0]) == seam and parts[1] == "elsewhere", kept.get("PYTHONPATH"))
            check(f"{name}: LLMWIKI_FIXTURE_REPOS is the repos folder the function builds under its sandbox",
                  Path(kept.get("LLMWIKI_FIXTURE_REPOS", "")) == td / "two" / "repos", kept.get("LLMWIKI_FIXTURE_REPOS"))
    finally:
        if saved is None:
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = saved


def fixture_env_with_no_seed_folder_adds_no_seam_variables():
    name = "fixture_env_with_no_seed_folder_adds_no_seam_variables"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        suite = load_suite()
        (td / "fixtures").mkdir()
        env = suite.build_fixture_repos(td / "sandbox", td / "fixtures")
        check(f"{name}: the env is empty", env == {}, env)


SEAM = ROOT / "tests" / "skills" / "_fixture_http"


def own_seam_env(seed_root: Path) -> dict:
    """The two variables the seam reads, set by hand for a seed folder this test builds (no suite setup)."""
    return {**os.environ, "PYTHONPATH": str(SEAM), "LLMWIKI_FIXTURE_REPOS": str(seed_root)}


def seam_does_not_serve_an_owner_holding_a_backslash_or_only_dots():
    name = "seam_does_not_serve_an_owner_holding_a_backslash_or_only_dots"
    with tempfile.TemporaryDirectory() as t:
        td = Path(t)
        root = td / "seeds"
        for rel, text in (("ownerg__x/README.md", "GOOD"), ("..__x/README.md", "DOTS"), ("../secret__x/README.md", "SECRET")):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        env = own_seam_env(root)
        base = "https://raw.githubusercontent.com"
        good = probe(f"{base}/ownerg/x/HEAD/README.md", env)
        check(f"{name}: a plain seed owner is served (the seam is on for this test)", good == "OK 200\nGOOD", good[:200])
        for label, url in (("a backslash in the owner climbs to a folder beside the seed root", f"{base}/..\\secret/x/HEAD/README.md"),
                           ("an owner of only dots", f"{base}/../x/HEAD/README.md")):
            got = probe(url, env)
            check(f"{name}: {label} goes to the network layer, not to a file", got.startswith("ERR "), got[:200])


def seam_answers_a_seed_owners_path_other_than_head_readme_with_a_404_reading_no_file():
    name = "seam_answers_a_seed_owners_path_other_than_head_readme_with_a_404_reading_no_file"
    with tempfile.TemporaryDirectory() as t:
        root = Path(t) / "seeds"
        (root / "ownerg__x" / "docs").mkdir(parents=True)
        (root / "ownerg__x" / "README.md").write_text("GOOD", encoding="utf-8")
        (root / "ownerg__x" / "docs" / "x.md").write_text("DOC", encoding="utf-8")
        env = own_seam_env(root)
        base = "https://raw.githubusercontent.com/ownerg/x"
        got = probe(f"{base}/HEAD/README.md", env)
        check(f"{name}: HEAD/README.md is served", got == "OK 200\nGOOD", got[:200])
        for label, path in (("a blob-style path with a branch", "main/docs/x.md"), ("a doc under HEAD", "HEAD/docs/x.md")):
            got = probe(f"{base}/{path}", env)
            check(f"{name}: {label} is a 404 and the file is not served", got == "HTTP 404", got[:200])


def seam_module_loads_nothing_when_the_seed_root_variable_is_unset():
    name = "seam_module_loads_nothing_when_the_seed_root_variable_is_unset"
    env = {k: v for k, v in os.environ.items() if k != "LLMWIKI_FIXTURE_REPOS"}
    code = (f"import sys; sys.path.insert(0, {str(SEAM)!r}); import sitecustomize; "
            "print(hasattr(sitecustomize, '_FixtureRawHandler'), 'urllib.request' in sys.modules)")
    got = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60, env=env)
    check(f"{name}: no handler class and urllib.request not imported", got.stdout.strip() == "False False", (got.stdout, got.stderr[-200:]))


TESTS = (
    seam_does_not_serve_an_owner_holding_a_backslash_or_only_dots,
    seam_answers_a_seed_owners_path_other_than_head_readme_with_a_404_reading_no_file,
    seam_module_loads_nothing_when_the_seed_root_variable_is_unset,
    seed_raw_readme_url_is_served_from_the_seed_folder_through_the_env_seam,
    seed_raw_readme_url_is_not_served_locally_without_the_seam_env,
    raw_url_of_a_repo_that_is_no_seed_is_passed_through_not_read_from_disk,
    fixture_env_puts_the_seam_folder_first_keeping_an_existing_pythonpath_without_an_empty_entry,
    fixture_env_with_no_seed_folder_adds_no_seam_variables,
    seed_folder_is_cloned_from_its_github_url_through_the_env_mapping,
    clone_without_the_env_mapping_exits_3_with_no_raw,
    two_seed_folders_get_two_numbered_env_mappings,
    seed_folder_named_without_double_underscore_raises_naming_the_folder,
    existing_sandbox_repo_folder_raises_leaving_its_content_untouched,
    seed_folder_holding_neither_readme_nor_code_is_still_a_repo,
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
