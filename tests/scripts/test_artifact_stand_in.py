#!/usr/bin/env python3
"""The stand-in publishing tool (#298), spoken to as a separate process over its pipes. Never shipped.

    uv run python tests/scripts/test_artifact_stand_in.py [test_name ...]    # exit 0 = every check passed
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

STAND_IN = Path(__file__).resolve().parents[1] / "skills" / "_artifact_stand_in.py"
spec = importlib.util.spec_from_file_location("stand_in", STAND_IN)
stand_in = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stand_in)
failures: list[str] = []


def expect(name: str, ok: bool, detail: object = "") -> None:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
    if not ok:
        failures.append(name)


class Server:
    """The stand-in running on a state folder; each reply is read while its input is still open."""

    def __init__(self, folder: Path):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # it has to force UTF-8 itself
        self.process = subprocess.Popen([sys.executable, str(STAND_IN), str(folder)], env=env,
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.timer = threading.Timer(30, self.process.kill)
        self.timer.start()
        self.sent = 0

    def send(self, message: dict) -> None:
        self.process.stdin.write(json.dumps(message, ensure_ascii=False).encode("utf-8") + b"\n")
        self.process.stdin.flush()

    def ask(self, method: str, params: dict | None = None) -> dict:
        self.sent += 1
        self.send({"jsonrpc": "2.0", "id": self.sent, "method": method, "params": params or {}})
        line = self.process.stdout.readline()
        if not line.endswith(b"\n") or line.endswith(b"\r\n"):
            raise ValueError(f"not one line ending in a newline: {line!r}")
        reply = json.loads(line.decode("utf-8"))
        if reply["id"] != self.sent:
            raise ValueError(f"reply to another request: {reply}")
        return reply

    def call(self, tool: str, **arguments) -> tuple[bool, str]:
        """(whether it worked, the answer's text blocks joined by newlines)."""
        result = self.ask("tools/call", {"name": tool, "arguments": arguments})["result"]
        return not result["isError"], "\n".join(block["text"] for block in result["content"])

    def close(self) -> None:
        self.timer.cancel()
        self.process.kill()
        self.process.communicate()


def test_the_nine_tools_are_listed(server: Server, folder: Path) -> None:
    name = "test_the_nine_tools_are_listed"
    hello = server.ask("initialize", {"protocolVersion": "2099-01-01", "capabilities": {}})["result"]
    expect(f"{name}: the handshake", hello["protocolVersion"] == "2099-01-01" and "tools" in hello["capabilities"]
           and hello["serverInfo"]["name"] == "skilltest-artifacts", hello)
    server.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    expect(f"{name}: ping", server.ask("ping")["result"] == {})
    tools = server.ask("tools/list")["result"]["tools"]
    got = {t["name"]: (set(t["inputSchema"]["properties"]), set(t["inputSchema"]["required"])) for t in tools}
    want = {"guide": ("topic intent", ""), "describe_capabilities": ("capability slug", ""),
            "list_artifacts": ("query paged", ""), "get_artifact": ("slug", "slug"),
            "publish_files": ("files title icon label slug base_version", "files"),
            "publish_version": ("slug base_version content title label", "slug base_version content"),
            "declare_capabilities": ("slug base_version capabilities", "slug base_version capabilities"),
            "read_declaration": ("slug", "slug"), "db_list": ("slug collection", "slug collection")}
    wanted = {k: (set(a.split()), set(r.split())) for k, (a, r) in want.items()}
    expect(f"{name}: names with their arguments", got == wanted, got)
    expect(f"{name}: each has a description", all(t["description"] for t in tools), tools)
    publish_tool = next(t for t in tools if t["name"] == "publish_files")
    expect(f"{name}: a new page's title is asked for", "title" in publish_tool["description"], publish_tool)
    kinds = {a: kind["type"] for t in tools for a, kind in t["inputSchema"]["properties"].items()
             if kind["type"] != "string"}
    expect(f"{name}: arguments that are not text",
           kinds == {"files": "array", "capabilities": "object", "paged": "boolean"}, kinds)


LONG_DASH_TITLE = "Ingest review — cycletest 2099-01-01-01"


def publish(server: Server, folder: Path, text: str, **args) -> dict:
    """publish_files with one index.html holding text; the parsed answer."""
    page = folder / "review-page.html"
    page.write_bytes(text.encode("utf-8"))
    ok, answer = server.call("publish_files", files=[{"as": "index.html", "path": str(page)}], **args)
    if not ok:
        raise ValueError(f"publish refused: {answer}")
    return json.loads(answer)


def test_a_published_page_is_found_by_part_of_its_title(server: Server, folder: Path) -> None:
    name = "test_a_published_page_is_found_by_part_of_its_title"
    made = publish(server, folder, "<p>one</p>", title=LONG_DASH_TITLE, icon="list")
    expect(f"{name}: the new page", made["title"] == LONG_DASH_TITLE and made["read"] == "owner"
           and made["url"].startswith("https://claude.ai/artifact/skilltest-")
           and made["history"] == [made["version"]] and not made["url"].endswith(made["slug"]), made)
    listed = json.loads(server.call("list_artifacts", query="INGEST review — cycle")[1])["artifacts"]
    fields = [(p["slug"], p["title"], p["url"], p["version"], p["rel"]) for p in listed]
    want = [(made["slug"], LONG_DASH_TITLE, made["url"], made["version"], "mine")]
    expect(f"{name}: listed", fields == want, listed)
    expect(f"{name}: a query no title holds lists nothing",
           json.loads(server.call("list_artifacts", query="overnight")[1])["artifacts"] == [])
    expect(f"{name}: get_artifact", json.loads(server.call("get_artifact", slug=made["slug"])[1]) == listed[0])


SEEDED = {"slug": "aaaaaaaa-0000-4000-8000-000000000001", "url": "https://claude.ai/artifact/skilltest-290-recorded",
          "title": "Ingest review — seeded", "capabilities": {"db": {}},
          "documents": {"answers": {"row-one": {"choice": "Discuss", "note": "why — ?"},
                                    "row-two": {"choice": "Keep"}}}}


def test_a_new_version_keeps_the_declared_capabilities(server: Server, folder: Path) -> None:
    name = "test_a_new_version_keeps_the_declared_capabilities"
    made = publish(server, folder, "<p>one</p>", title=LONG_DASH_TITLE)
    declared = json.loads(server.call("declare_capabilities", slug=made["slug"], base_version=made["version"],
                                      capabilities={"db": {}})[1])
    second = publish(server, folder, "<p>two</p>", slug=made["slug"], base_version=declared["version"])
    third = json.loads(server.call("publish_version", slug=made["slug"], base_version=second["version"],
                                   content="<p>three</p>", title="Renamed")[1])
    expect(f"{name}: in each answer", [a["capabilities"] for a in (declared, second, third)] == [{"db": {}}] * 3,
           (declared, second, third))
    read = json.loads(server.call("read_declaration", slug=made["slug"])[1])
    expect(f"{name}: as read back", read == {"capabilities": {"db": {}}, "slug": made["slug"],
                                              "version": third["version"], "read": "owner"}, read)
    expect(f"{name}: one page, its history newest first", third["url"] == made["url"] and third["title"] == "Renamed"
           and third["history"] == [a["version"] for a in (third, second, declared, made)]
           and len(set(third["history"])) == 4, third)
    expect(f"{name}: no second page", len(json.loads(server.call("list_artifacts")[1])["artifacts"]) == 1)


def test_a_declaration_replaces_the_one_before(server: Server, folder: Path) -> None:
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED])  # declares db
    current = json.loads(server.call("read_declaration", slug=SEEDED["slug"])[1])["version"]
    server.call("declare_capabilities", slug=SEEDED["slug"], base_version=current, capabilities={"other": {}})
    read = json.loads(server.call("read_declaration", slug=SEEDED["slug"])[1])
    expect("test_a_declaration_replaces_the_one_before", read["capabilities"] == {"other": {}}, read)


def test_a_new_version_gets_a_new_time(server: Server, folder: Path) -> None:
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED])
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    state["pages"][0]["updated_at"] = "2000-01-01T00:00:00Z"
    (folder / "state.json").write_text(json.dumps(state), encoding="utf-8")
    publish(server, folder, "<p>two</p>", slug=SEEDED["slug"], base_version=state["pages"][0]["history"][0])
    listed = json.loads(server.call("list_artifacts")[1])["artifacts"]
    expect("test_a_new_version_gets_a_new_time", listed[0]["updated_at"] > "2026", listed)


def test_a_page_is_reached_by_its_id_its_link_or_its_link_ending(server: Server, folder: Path) -> None:
    name = "test_a_page_is_reached_by_its_id_its_link_or_its_link_ending"
    first_link = "https://claude.ai/artifact/skilltest-1"  # the one a new page would get
    other = {"slug": "bbbbbbbb-0000-4000-8000-000000000002", "url": first_link, "title": "Another"}
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED, other])
    for form in (SEEDED["slug"], SEEDED["url"], "skilltest-290-recorded"):
        ok, answer = server.call("read_declaration", slug=form)
        expect(f"{name}: {form}", ok and json.loads(answer)["slug"] == SEEDED["slug"], answer)
    made = publish(server, folder, "<p>new</p>", title="A second page")
    expect(f"{name}: a new page takes no seeded link", made["url"] not in (SEEDED["url"], first_link), made)


def logged(folder: Path) -> list[dict]:
    return [json.loads(line) for line in (folder / "calls.jsonl").read_text(encoding="utf-8").splitlines()]


def test_each_call_is_one_log_line(server: Server, folder: Path) -> None:
    name = "test_each_call_is_one_log_line"
    guide = server.call("guide", topic="pages")[1]
    made = publish(server, folder, "<p>a — b</p>\r\n", title=LONG_DASH_TITLE)
    declared = server.call("declare_capabilities", slug=made["slug"], base_version=made["version"],
                           capabilities={"db": {}})[1]
    lines = logged(folder)
    expect(f"{name}: in order, with arguments", [(x["tool"], x["arguments"].get("title"), x["ok"]) for x in lines]
           == [("guide", None, True), ("publish_files", LONG_DASH_TITLE, True), ("declare_capabilities", None, True)],
           lines)
    expect(f"{name}: with the answer sent", [lines[0]["answer"], json.loads(lines[1]["answer"]), lines[2]["answer"]]
           == [guide, made, declared], lines)
    sent = "<p>a — b</p>\r\n".encode()
    expect(f"{name}: a publish with the hash and size of the bytes",
           (lines[1].get("sha256"), lines[1].get("size")) == (hashlib.sha256(sent).hexdigest(), len(sent))
           and "sha256" not in lines[0] and "sha256" not in lines[2], lines)
    again = server.call("publish_version", slug=made["slug"], base_version=json.loads(declared)["version"],
                        content="<p>c</p>")
    lines = logged(folder)
    expect(f"{name}: publish_version too, one more line", again[0] and len(lines) == 4
           and (lines[3]["tool"], lines[3].get("size")) == ("publish_version", len(b"<p>c</p>")), lines)


def test_seeded_documents_come_back_from_db_list(server: Server, folder: Path) -> None:
    name = "test_seeded_documents_come_back_from_db_list"
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED])
    head, *rows = server.call("db_list", slug=SEEDED["slug"], collection="answers")[1].splitlines()
    rows = [json.loads(row) for row in rows]
    expect(f"{name}: the count", json.loads(head) == {"count": 2, "nextCursor": ""}, head)
    want = [(k, v, 1) for k, v in SEEDED["documents"]["answers"].items()]
    expect(f"{name}: each row", [(r["id"], r["data"], r["version"]) for r in rows] == want
           and all(r["updatedAt"] for r in rows), rows)
    empty = server.call("db_list", slug=SEEDED["slug"], collection="other")
    expect(f"{name}: an empty collection", empty == (True, json.dumps({"count": 0, "nextCursor": ""})), empty)


def test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged(server: Server, folder: Path) -> None:
    name = "test_a_refused_call_names_what_was_wrong_leaving_the_state_unchanged"
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED], fail={"declare_capabilities": "Storage is off."})
    before = (folder / "state.json").read_bytes()
    slug = SEEDED["slug"]
    current = json.loads(server.call("read_declaration", slug=slug)[1])["version"]
    exact = [("get_artifact", {"slug": "skilltest-9"}, "Artifact not found: skilltest-9"),
             ("declare_capabilities", {"slug": slug, "base_version": current, "capabilities": {}}, "Storage is off.")]
    for tool, args, message in exact:
        got = server.call(tool, **args)
        expect(f"{name}: {message}", got == (False, message), got)
    other = [("publish_version", {"slug": slug, "base_version": "1-old", "content": "x"}, "1-old"),
             ("publish_files", {"files": [{"as": "index.html", "path": str(folder / "none.html")}], "title": "t"},
              "none.html"),
             ("publish_files", {"files": []}, "index.html"),
             ("db_list", {"slug": slug}, "collection"),
             ("delete_artifact", {"slug": slug}, "unknown tool"),
             ("list_artifacts", {"query": 5}, "casefold")]  # an argument of the wrong type
    for tool, args, seen in other:
        ok, answer = server.call(tool, **args)
        expect(f"{name}: {tool} naming {seen}", not ok and answer.startswith(f"{tool}: ") and seen in answer, answer)
    expect(f"{name}: the state", (folder / "state.json").read_bytes() == before)
    refused = [x for x in logged(folder) if not x["ok"]]
    expect(f"{name}: each is logged", [x["tool"] for x in refused] == [t for t, _, _ in exact + other]
           and not any("sha256" in x for x in refused), refused)


def test_a_call_refused_half_way_leaves_the_state_unchanged(server: Server, folder: Path) -> None:
    """A declare with no capabilities is refused only after the page got its new version in memory."""
    name = "test_a_call_refused_half_way_leaves_the_state_unchanged"
    stand_in.seed_artifacts({"artifacts_dir": folder}, pages=[SEEDED])
    before = (folder / "state.json").read_bytes()
    current = json.loads(before)["pages"][0]["history"][0]
    ok, answer = server.call("declare_capabilities", slug=SEEDED["slug"], base_version=current)
    expect(f"{name}: refused", not ok and "capabilities" in answer, answer)
    expect(f"{name}: the state", (folder / "state.json").read_bytes() == before)


def test_the_stand_in_imports_no_network_module(server: Server, folder: Path) -> None:
    """Nothing it can import reaches claude.ai: every import, nested ones included, is on this short list."""
    allowed = {"__future__", "datetime", "hashlib", "itertools", "json", "pathlib", "secrets", "sys", "time", "uuid"}
    nodes = list(ast.walk(ast.parse(STAND_IN.read_text(encoding="utf-8"))))
    found = {alias.name for node in nodes if isinstance(node, ast.Import) for alias in node.names}
    found |= {node.module for node in nodes if isinstance(node, ast.ImportFrom)}
    expect("test_the_stand_in_imports_no_network_module", found <= allowed, found - allowed)


def main() -> int:
    tests = [f for name, f in globals().items() if name.startswith("test_")]
    wanted = sys.argv[1:]
    for test in [t for t in tests if not wanted or t.__name__ in wanted]:
        with tempfile.TemporaryDirectory() as temp:
            server = None
            try:
                stand_in.seed_artifacts({"artifacts_dir": Path(temp)})
                server = Server(Path(temp))
                test(server, Path(temp))
            except (OSError, ValueError, KeyError, TypeError) as e:
                expect(f"{test.__name__}: ran to the end", False, repr(e))
            finally:
                if server:
                    server.close()

    print(f"\n{len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
