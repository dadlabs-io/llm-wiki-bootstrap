#!/usr/bin/env python3
"""Checks for task #244 steps 8 and 9: an entry the writer is unsure about is staged with the doubt and held until the
user's yes is recorded. Never shipped.

    uv run python tests/scripts/test_unsure_hold.py    # exit 0 = every check passed

`wiki-update.py --unsure "<what I saw>"` files the entry staged whatever the notebook's confirm_before_promote says and
writes `"unsure": {"reason": ..., "yes_at": null}` to its sidecar (step 8). `wiki-promote.py` holds such an entry in
`--auto`, asks in `--review`, and notes it in `--check` until `--unsure-yes <slug>` records the yes (step 9). No network:
the search index is a stand-in.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
REASON = "the README names a plugin system the code does not show"
results: list[tuple[bool, str]] = []


def check(name: str, ok: bool, detail: object = ""):
    results.append((bool(ok), name + (f"  [{detail}]" if not ok and detail != "" else "")))


def notebooks(tmp: Path) -> Path:
    """Registry with `auto` (confirm_before_promote false) and a project folder whose default notebook is `auto`."""
    reg = {"notebooks": {"auto": {"root": "notebooks/auto", "confirm_before_promote": False}}}
    nb = tmp / "notebooks" / "auto"
    (nb / "wiki" / "research" / "tooling").mkdir(parents=True)
    (nb / "raw").mkdir()
    (nb / "raw" / "src.md").write_text("---\ntitle: A source\n---\n\nAgents keep state in files.\n", encoding="utf-8")
    (tmp / "linked-notebooks.json").write_text(json.dumps(reg), encoding="utf-8")
    proj = tmp / "project"
    (proj / ".claude").mkdir(parents=True)
    (proj / ".claude" / "wiki-config.json").write_text(json.dumps(
        {"notebook": "auto", "registry": (tmp / "linked-notebooks.json").as_posix()}), encoding="utf-8")
    (tmp / "draft.md").write_text("## TL;DR\n\nState in files lets a later run pick up.\n\n"
                                  "## Related\n\n- [a](a.md)\n- [b](b.md)\n", encoding="utf-8")
    return proj


def file_entry(tmp: Path, proj: Path, *flags: str):
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--topic", "auto", "--folder", "research/tooling",
                           "--source", str(tmp / "draft.md"), "--source-url", "https://example.com/1", "--raw-path", "raw/src.md",
                           "--title", "Unsure entry", "--tags", "a,b,c", "--tier", "3", "--confidence", "medium",
                           "--no-index", "--skip-integration", *flags], cwd=proj, capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=120)


def written(tmp: Path) -> list[str]:
    nb = tmp / "notebooks" / "auto"
    return sorted(p.relative_to(nb).as_posix() for base in (nb / "wiki", nb / "_inbox") if base.is_dir()
                  for p in base.rglob("*") if p.is_file())


def unsure_stages_the_entry_on_a_notebook_that_files_directly():
    name = "unsure_stages_the_entry_on_a_notebook_that_files_directly"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        p = file_entry(tmp, proj, "--unsure", REASON)
        staged = (tmp / "notebooks" / "auto" / "_inbox" / "proposed" / "unsure-entry.md").is_file()
        in_wiki = (tmp / "notebooks" / "auto" / "wiki" / "research" / "tooling" / "unsure-entry.md").is_file()
    out = p.stdout + p.stderr
    check(f"{name}: exit 0, staged and not filed", p.returncode == 0 and staged and not in_wiki, (p.returncode, out[-400:]))


def unsure_prints_that_the_entry_is_staged_held_for_the_users_yes():
    name = "unsure_prints_that_the_entry_is_staged_held_for_the_users_yes"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        p = file_entry(tmp, proj, "--unsure", REASON)
    out = p.stdout + p.stderr
    check(f"{name}: it says why", "promote_mode=staged (--unsure: held for the user's yes)" in out, out[-400:])


def unsure_records_the_reason_plus_a_null_yes_in_the_sidecar():
    name = "unsure_records_the_reason_plus_a_null_yes_in_the_sidecar"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_entry(tmp, proj, "--unsure", REASON)
        sidecar = tmp / "notebooks" / "auto" / "_inbox" / "proposed" / "unsure-entry.proposed_metadata.json"
        meta = json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else {}
    check(f"{name}: the sidecar holds the reason and a null yes", meta.get("unsure") == {"reason": REASON, "yes_at": None}, meta)


def unsure_with_a_blank_reason_exits_2_writing_nothing():
    name = "unsure_with_a_blank_reason_exits_2_writing_nothing"
    for blank in ("", "   "):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            proj = notebooks(tmp)
            before = written(tmp)
            p = file_entry(tmp, proj, "--unsure", blank)
            after = written(tmp)
        check(f"{name}: {blank!r}: exit 2, the error says --unsure needs a reason, nothing is written", p.returncode == 2 and after == before
              and any("error:" in l and "--unsure" in l and "reason" in l for l in p.stderr.splitlines()),
              (p.returncode, (p.stdout + p.stderr)[-300:], after))


def unsure_with_direct_is_a_parser_error_writing_nothing():
    name = "unsure_with_direct_is_a_parser_error_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        before = written(tmp)
        p = file_entry(tmp, proj, "--unsure", REASON, "--direct")
        after = written(tmp)
    check(f"{name}: exit 2, the error names --unsure and --direct, nothing is written",
          p.returncode == 2 and after == before and any("error:" in l and "--unsure" in l and "--direct" in l and "cannot" in l for l in p.stderr.splitlines()),
          (p.returncode, p.stderr[-300:], after))


def unsure_with_fetch_only_is_a_parser_error_writing_nothing():
    name = "unsure_with_fetch_only_is_a_parser_error_writing_nothing"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        before = written(tmp)
        p = file_entry(tmp, proj, "--unsure", REASON, "--fetch-only")
        after = written(tmp)
    check(f"{name}: exit 2, the error names --unsure and --fetch-only, nothing is written",
          p.returncode == 2 and after == before and any("error:" in l and "--unsure" in l and "--fetch-only" in l and "cannot" in l for l in p.stderr.splitlines()),
          (p.returncode, p.stderr[-300:], after))


# ── step 9: the promote script holds an unsure entry until the user's yes is recorded ──


def file_other(tmp: Path, proj: Path, title: str, *flags: str, folder: str | None = "research/tooling"):
    folder_flags = ["--folder", folder] if folder else []
    slug = title.lower().replace(" ", "-")
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-update.py"), "--topic", "auto", *folder_flags,
                           "--source", str(tmp / "draft.md"), "--source-url", f"https://example.com/{slug}",
                           "--raw-path", "raw/src.md", "--title", title, "--tags", "a,b,c", "--tier", "3",
                           "--confidence", "medium", "--no-index", "--skip-integration", *flags], cwd=proj,
                          capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=120)


def promote(tmp: Path, proj: Path, *args: str, stdin: str = ""):
    """wiki-promote.py with a stand-in for the search index (a real qmd run is a GPU job); closed stdin unless given."""
    log = tmp / "qmd-calls.log"
    if os.name == "nt":
        qmd = tmp / "fake-qmd.cmd"
        qmd.write_text(f'@echo off\r\necho %*>>"{log}"\r\necho Done! Embedded 0 chunks\r\n', encoding="utf-8")
    else:
        qmd = tmp / "fake-qmd"
        qmd.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\necho "Done! Embedded 0 chunks"\n', encoding="utf-8")
        qmd.chmod(0o755)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "WIKI_QMD_BIN": str(qmd), "WIKI_SEARCH_MODE": "full",
           "WIKI_QMD_SLOT_DIR": str(tmp / "slots")}
    return subprocess.run([sys.executable, str(SCRIPTS / "wiki-promote.py"), "--topic", "auto", *args], cwd=proj,
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=180, input=stdin)


def staged_dir(tmp: Path) -> Path:
    return tmp / "notebooks" / "auto" / "_inbox" / "proposed"


def filed(tmp: Path, slug: str) -> bool:
    return (tmp / "notebooks" / "auto" / "wiki" / "research" / "tooling" / f"{slug}.md").is_file()


def sidecar_of(tmp: Path, slug: str) -> dict:
    f = staged_dir(tmp) / f"{slug}.proposed_metadata.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def held_unsure_run(tmp: Path, proj: Path):
    """An unsure entry staged, then `--auto --slug` with a run folder: (the process, the promote.json rows, still staged, filed)."""
    file_other(tmp, proj, "Held repo", "--unsure", REASON)
    run_folder = tmp / "run"
    p = promote(tmp, proj, "--auto", "--slug", "held-repo", "--cycle-id", "c1", "--run-folder", str(run_folder))
    rows = json.loads((run_folder / "promote.json").read_text(encoding="utf-8"))["skipped"] if (run_folder / "promote.json").is_file() else []
    return p, rows, (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")


def auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed():
    name = "auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        p, _rows, still, in_wiki = held_unsure_run(tmp, notebooks(tmp))
    out = p.stdout + p.stderr
    check(f"{name}: exit 4, HELD with the reason, the entry is still staged (the notebook files directly, so the "
          "setting does not release it)", p.returncode == 4 and "HELD" in out and "repo legitimacy unsure" in out and REASON in out
          and still and not in_wiki, (p.returncode, out[-500:]))


def auto_hold_of_an_unsure_entry_does_not_say_to_fix_the_sidecar():
    name = "auto_hold_of_an_unsure_entry_does_not_say_to_fix_the_sidecar"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        p, _rows, _still, _in_wiki = held_unsure_run(tmp, notebooks(tmp))
    out = p.stdout + p.stderr
    check(f"{name}: the hint does not say to fix the sidecar", "fix the sidecar" not in out, out[-500:])


def auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command():
    name = "auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        _p, rows, _still, _in_wiki = held_unsure_run(tmp, notebooks(tmp))
    check(f"{name}: promote.json holds a row with the reason and the --unsure-yes command",
          any(REASON in r.get("reason", "") and "--unsure-yes held-repo" in r.get("reason", "") for r in rows), rows)


def unsure_yes_records_the_yes_moving_nothing():
    name = "unsure_yes_records_the_yes_moving_nothing"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        y = promote(tmp, proj, "--unsure-yes", "held-repo")
        meta = sidecar_of(tmp, "held-repo")
        moved = filed(tmp, "held-repo")
    check(f"{name}: exit 0 with no prompt read, yes_at is set, nothing moved",
          y.returncode == 0 and bool((meta.get("unsure") or {}).get("yes_at")) and not moved, (y.returncode, (y.stdout + y.stderr)[-300:], meta))


def auto_promotes_an_unsure_entry_once_its_yes_is_recorded():
    name = "auto_promotes_an_unsure_entry_once_its_yes_is_recorded"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        promote(tmp, proj, "--unsure-yes", "held-repo")
        p = promote(tmp, proj, "--auto", "--slug", "held-repo")
        promoted = filed(tmp, "held-repo")
    check(f"{name}: then --auto promotes it", p.returncode == 0 and promoted, (p.returncode, (p.stdout + p.stderr)[-300:]))


def review_prints_the_unsure_line_with_the_reason():
    name = "review_prints_the_unsure_line_with_the_reason"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--review", "--slug", "held-repo", stdin="s\n")
        out = p.stdout + p.stderr
    check(f"{name}: the Unsure line shows the reason", f"Unsure: {REASON}" in out, out[-500:])


def review_p_promotes_an_unsure_entry_without_unsure_yes():
    name = "review_p_promotes_an_unsure_entry_without_unsure_yes"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--review", "--slug", "held-repo", stdin="p\n")
        out = p.stdout + p.stderr
        promoted = filed(tmp, "held-repo")
    check(f"{name}: P promotes it", p.returncode == 0 and promoted, (p.returncode, out[-500:]))


def review_s_leaves_an_unsure_entry_staged_with_yes_at_null():
    name = "review_s_leaves_an_unsure_entry_staged_with_yes_at_null"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--review", "--slug", "held-repo", stdin="s\n")
        meta = sidecar_of(tmp, "held-repo")
        still = (staged_dir(tmp) / "held-repo.md").is_file()
        in_wiki = filed(tmp, "held-repo")
    check(f"{name}: skipped: still staged, not filed, yes_at null", still and not in_wiki
          and (meta.get("unsure") or {}).get("yes_at") is None and "Unsure:" in p.stdout, (p.returncode, p.stdout[-300:], meta))


def check_notes_an_unsure_entry_without_counting_it_a_problem():
    name = "check_notes_an_unsure_entry_without_counting_it_a_problem"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--check")
        out = p.stdout + p.stderr
    check(f"{name}: exit 0 with a NOTE naming the slug and the reason", p.returncode == 0
          and f"NOTE unsure: held-repo: {REASON}" in out, (p.returncode, out[-400:]))


def unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error():
    name = "unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        missing = promote(tmp, proj, "--unsure-yes", "no-such-entry")
    check(f"{name}: a slug that is not staged exits 2 with the script's own ERR line",
          missing.returncode == 2 and "[wiki-promote] ERR" in missing.stderr, (missing.returncode, missing.stderr[-300:]))


def unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged():
    name = "unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Clean repo", "--staged")
        before = (staged_dir(tmp) / "clean-repo.proposed_metadata.json").read_bytes()
        plain = promote(tmp, proj, "--unsure-yes", "clean-repo")
        same = (staged_dir(tmp) / "clean-repo.proposed_metadata.json").read_bytes() == before
    check(f"{name}: a staged entry with no unsure exits 2 with the script's own ERR line and its sidecar is unchanged",
          plain.returncode == 2 and "[wiki-promote] ERR" in plain.stderr and same, (plain.returncode, plain.stderr[-300:]))


def auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry():
    name = "auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        file_other(tmp, proj, "Clean repo", "--staged")
        p = promote(tmp, proj, "--auto")
        out = p.stdout + p.stderr
        clean_filed, held_filed = filed(tmp, "clean-repo"), filed(tmp, "held-repo")
        held_staged = (staged_dir(tmp) / "held-repo.md").is_file()
    check(f"{name}: exit 4, the clean entry is filed, the unsure one stays staged",
          p.returncode == 4 and clean_filed and not held_filed and held_staged, (p.returncode, out[-500:]))


def unsure_entry_with_a_real_problem_is_held_with_the_real_problem():
    name = "unsure_entry_with_a_real_problem_is_held_with_the_real_problem"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON, folder=None)
        p = promote(tmp, proj, "--auto", "--slug", "held-repo")
        out = p.stdout + p.stderr
    check(f"{name}: held for the missing target folder, not for the doubt", p.returncode == 4 and "target_folder" in out
          and "repo legitimacy unsure" not in out, (p.returncode, out[-500:]))


# ── fix round 1 (doubt cycle): the hold fails closed ──


def set_unsure(tmp: Path, slug: str, value: object) -> None:
    """Replace the sidecar's `unsure` by `value` (a hand edit or a broken writer)."""
    f = staged_dir(tmp) / f"{slug}.proposed_metadata.json"
    meta = json.loads(f.read_text(encoding="utf-8"))
    meta["unsure"] = value
    f.write_text(json.dumps(meta), encoding="utf-8")


def auto_holds_an_entry_whose_sidecar_unsure_is_not_an_object():
    name = "auto_holds_an_entry_whose_sidecar_unsure_is_not_an_object"
    for bad in ("yes", True, ["x"], None):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            proj = notebooks(tmp)
            file_other(tmp, proj, "Held repo", "--staged")
            set_unsure(tmp, "held-repo", bad)
            p = promote(tmp, proj, "--auto", "--slug", "held-repo")
            out = p.stdout + p.stderr
            still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
        check(f"{name}: {bad!r}: exit 4, held as malformed with the fix said once, still staged, not filed",
              p.returncode == 4 and "malformed unsure in sidecar" in out and out.count("fix the sidecar and re-run") == 1
              and still and not in_wiki, (p.returncode, out[-400:]))


def auto_keeps_holding_while_yes_at_is_not_a_non_blank_string():
    name = "auto_keeps_holding_while_yes_at_is_not_a_non_blank_string"
    for bad in (True, 1, " "):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            proj = notebooks(tmp)
            file_other(tmp, proj, "Held repo", "--unsure", REASON)
            set_unsure(tmp, "held-repo", {"reason": REASON, "yes_at": bad})
            p = promote(tmp, proj, "--auto", "--slug", "held-repo")
            out = p.stdout + p.stderr
            still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
        check(f"{name}: yes_at {bad!r}: exit 4, HELD for the doubt, still staged, not filed",
              p.returncode == 4 and "repo legitimacy unsure" in out and still and not in_wiki, (p.returncode, out[-400:]))


def review_leaves_an_unsure_entry_staged_for_an_empty_line_or_unrecognised_input():
    name = "review_leaves_an_unsure_entry_staged_for_an_empty_line_or_unrecognised_input"
    for answer in ("\n", "maybe\n"):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            proj = notebooks(tmp)
            file_other(tmp, proj, "Held repo", "--unsure", REASON)
            p = promote(tmp, proj, "--review", "--slug", "held-repo", stdin=answer)
            meta = sidecar_of(tmp, "held-repo")
            still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
        check(f"{name}: {answer!r}: still staged, not filed, yes_at null",
              still and not in_wiki and (meta.get("unsure") or {}).get("yes_at") is None, (p.returncode, p.stdout[-300:], meta))


def review_empty_line_still_promotes_an_ordinary_entry():
    name = "review_empty_line_still_promotes_an_ordinary_entry"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Clean repo", "--staged")
        p = promote(tmp, proj, "--review", "--slug", "clean-repo", stdin="\n")
        promoted = filed(tmp, "clean-repo")
    check(f"{name}: an entry with no unsure keeps the default to promote", p.returncode == 0 and promoted,
          (p.returncode, (p.stdout + p.stderr)[-300:]))


# ── hand mutation pass (step 15): checks for lines the first tests left unpinned ──


def auto_holds_an_unsure_entry_whose_reason_is_empty_or_missing():
    name = "auto_holds_an_unsure_entry_whose_reason_is_empty_or_missing"
    for value in ({"reason": "", "yes_at": None}, {"yes_at": None}):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            proj = notebooks(tmp)
            file_other(tmp, proj, "Held repo", "--staged")
            set_unsure(tmp, "held-repo", value)
            p = promote(tmp, proj, "--auto", "--slug", "held-repo")
            out = p.stdout + p.stderr
            still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
        check(f"{name}: {value!r}: exit 4, HELD for the doubt with no reason given, still staged, not filed",
              p.returncode == 4 and "repo legitimacy unsure: no reason given" in out and still and not in_wiki, (p.returncode, out[-400:]))


def review_p_in_a_dry_run_leaves_the_unsure_entry_staged_with_yes_at_null():
    name = "review_p_in_a_dry_run_leaves_the_unsure_entry_staged_with_yes_at_null"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--review", "--dry-run", "--slug", "held-repo", stdin="p\n")
        meta = sidecar_of(tmp, "held-repo")
        still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
    check(f"{name}: exit 0, still staged, not filed, and the dry run recorded no yes",
          p.returncode == 0 and still and not in_wiki and (meta.get("unsure") or {}).get("yes_at") is None,
          (p.returncode, (p.stdout + p.stderr)[-300:], meta))


def unsure_reason_is_stored_without_its_surrounding_whitespace():
    name = "unsure_reason_is_stored_without_its_surrounding_whitespace"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_entry(tmp, proj, "--unsure", f"  {REASON}  ")
        sidecar = tmp / "notebooks" / "auto" / "_inbox" / "proposed" / "unsure-entry.proposed_metadata.json"
        meta = json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else {}
    check(f"{name}: the sidecar holds the reason trimmed", (meta.get("unsure") or {}).get("reason") == REASON, meta)


# ── fix round 9 (review round 1): the R answer, and a checker fix beside the doubt ──


def review_r_rejects_an_unsure_entry_recording_no_yes():
    name = "review_r_rejects_an_unsure_entry_recording_no_yes"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        p = promote(tmp, proj, "--review", "--slug", "held-repo", stdin="r\n")
        rejected = tmp / "notebooks" / "auto" / "_inbox" / "rejected"
        sidecar = rejected / "held-repo.proposed_metadata.json"
        meta = json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else {}
        in_rejected = (rejected / "held-repo.md").is_file()
        staged = (staged_dir(tmp) / "held-repo.md").is_file()
        in_wiki = filed(tmp, "held-repo")
    check(f"{name}: exit 0, the entry is in rejected/, not staged, not filed, and its sidecar still has yes_at null",
          p.returncode == 0 and in_rejected and not staged and not in_wiki and (meta.get("unsure") or {}).get("yes_at") is None,
          (p.returncode, (p.stdout + p.stderr)[-300:], meta))


def auto_holds_an_unsure_entry_with_a_checker_fix_for_the_checker_not_for_the_doubt():
    name = "auto_holds_an_unsure_entry_with_a_checker_fix_for_the_checker_not_for_the_doubt"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        proj = notebooks(tmp)
        file_other(tmp, proj, "Held repo", "--unsure", REASON)
        sidecar = staged_dir(tmp) / "held-repo.proposed_metadata.json"
        meta = json.loads(sidecar.read_text(encoding="utf-8"))
        meta["checker"] = {"verdict": "fix", "report": "checker/held-repo.json"}
        sidecar.write_text(json.dumps(meta), encoding="utf-8")
        p = promote(tmp, proj, "--auto", "--slug", "held-repo")
        out = p.stdout + p.stderr
        still, in_wiki = (staged_dir(tmp) / "held-repo.md").is_file(), filed(tmp, "held-repo")
    check(f"{name}: exit 4, HELD with the checker's text and not the doubt's, still staged, not filed",
          p.returncode == 4 and "the checker found problems not yet corrected" in out and "repo legitimacy unsure" not in out
          and still and not in_wiki, (p.returncode, out[-500:]))


TESTS = (
    review_r_rejects_an_unsure_entry_recording_no_yes,
    auto_holds_an_unsure_entry_with_a_checker_fix_for_the_checker_not_for_the_doubt,
    auto_holds_an_unsure_entry_whose_reason_is_empty_or_missing,
    review_p_in_a_dry_run_leaves_the_unsure_entry_staged_with_yes_at_null,
    unsure_reason_is_stored_without_its_surrounding_whitespace,
    unsure_stages_the_entry_on_a_notebook_that_files_directly,
    unsure_prints_that_the_entry_is_staged_held_for_the_users_yes,
    unsure_records_the_reason_plus_a_null_yes_in_the_sidecar,
    unsure_with_a_blank_reason_exits_2_writing_nothing,
    unsure_with_direct_is_a_parser_error_writing_nothing,
    unsure_with_fetch_only_is_a_parser_error_writing_nothing,
    auto_exits_4_holding_an_unsure_entry_staged_with_the_reason_printed,
    auto_hold_of_an_unsure_entry_does_not_say_to_fix_the_sidecar,
    auto_hold_writes_a_promote_json_row_with_the_reason_plus_the_unsure_yes_command,
    unsure_yes_records_the_yes_moving_nothing,
    auto_promotes_an_unsure_entry_once_its_yes_is_recorded,
    review_prints_the_unsure_line_with_the_reason,
    review_p_promotes_an_unsure_entry_without_unsure_yes,
    review_s_leaves_an_unsure_entry_staged_with_yes_at_null,
    check_notes_an_unsure_entry_without_counting_it_a_problem,
    unsure_yes_for_an_unstaged_slug_exits_2_with_the_script_error,
    unsure_yes_for_a_staged_entry_without_unsure_exits_2_leaving_its_sidecar_unchanged,
    auto_batch_with_one_unsure_entry_exits_4_filing_only_the_clean_entry,
    unsure_entry_with_a_real_problem_is_held_with_the_real_problem,
    auto_holds_an_entry_whose_sidecar_unsure_is_not_an_object,
    auto_keeps_holding_while_yes_at_is_not_a_non_blank_string,
    review_leaves_an_unsure_entry_staged_for_an_empty_line_or_unrecognised_input,
    review_empty_line_still_promotes_an_ordinary_entry,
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
