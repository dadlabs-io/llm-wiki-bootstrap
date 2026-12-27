#!/usr/bin/env python3
"""The stand-in for Claude's artifact publishing tools, used only by the skill tests (#298). Never shipped.

A local tool server: one JSON message per line on standard input and output. It offers the real tools' names and
argument names, answers from a state file in the folder it is given and records each call there. It has no network code.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import secrets
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

SERVER = "skilltest-artifacts"
LINK = "https://claude.ai/artifact/skilltest-"
TOOLS = {  # name: (what it does, required arguments, optional arguments)
    "guide": ("How a page is made.", "", "topic intent"),
    "describe_capabilities": ("What a page can be given.", "", "capability slug"),
    "list_artifacts": ("List pages, optionally those whose title holds the query.", "", "query paged"),
    "get_artifact": ("One page's fields.", "slug", ""),
    "publish_files": ("Publish files as a new page (title needed) or, with slug and base_version, as a new version.",
                      "files", "title icon label slug base_version"),
    "publish_version": ("Publish content as a new version of a page.", "slug base_version content", "title label"),
    "declare_capabilities": ("Replace what a page declares.", "slug base_version capabilities", ""),
    "read_declaration": ("What a page declares.", "slug", ""),
    "db_list": ("The documents in one of a page's collections.", "slug collection", ""),
}
FIXED = {
    "guide": "A page is one complete HTML document. New pages are private.",
    "describe_capabilities": "db lets a page save what a reader marks; it is declared with declare_capabilities.",
}
TYPES = {  # an argument not named here is a string
    "files": {"type": "array", "items": {"type": "object", "properties": {"as": {"type": "string"},
                                                                         "path": {"type": "string"}},
                                         "required": ["as", "path"]}},
    "capabilities": {"type": "object"},
    "paged": {"type": "boolean"},
}


def tool_list() -> list[dict]:
    return [{"name": name, "description": does,
             "inputSchema": {"type": "object", "required": required.split(),
                             "properties": {a: TYPES.get(a, {"type": "string"})
                                            for a in f"{required} {optional}".split()}}}
            for name, (does, required, optional) in TOOLS.items()]


class Refused(Exception):
    """A call the stand-in turns down, with the one sentence the session is answered."""


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def new_version() -> str:
    return f"{int(time.time())}-{secrets.token_hex(2)}"


def page_fields(page: dict) -> dict:
    return {"slug": page["slug"], "title": page["title"], "version": page["history"][0], "rel": "mine",
            "updated_at": page["updated_at"], "url": page["url"]}


def find_page(state: dict, ref: str) -> dict:
    """The page a slug names: its id, its link or the last part of its link."""
    for page in state["pages"]:
        if ref in (page["slug"], page["url"], page["url"].rsplit("/", 1)[-1]):
            return page
    raise Refused(f"Artifact not found: {ref}")


def new_page(state: dict, slug: str, url: str | None, title: str) -> dict:
    if url is None:
        taken = {p["url"] for p in state["pages"]}
        url = next(f"{LINK}{n}" for n in itertools.count(1) if f"{LINK}{n}" not in taken)
    page = {"slug": slug, "url": url, "title": title, "capabilities": {}, "documents": {},
            "history": [new_version()], "updated_at": now()}
    state["pages"].append(page)
    return page


def saved_answer(page: dict) -> dict:
    declared = {"capabilities": page["capabilities"]} if page["capabilities"] else {}
    return {"slug": page["slug"], "title": page["title"], "url": page["url"], "version": page["history"][0],
            "history": page["history"], "read": "owner", **declared}


def document_list(page: dict, collection: str) -> list[str]:
    documents = page["documents"].get(collection, {})
    head = json.dumps({"count": len(documents), "nextCursor": ""})
    rows = "\n".join(json.dumps({"data": data, "id": row, "updatedAt": page["updated_at"], "version": 1},
                                ensure_ascii=False) for row, data in documents.items())
    return [head, rows] if rows else [head]


def answer_to(state: dict, name: str, args: dict, sent: dict) -> list[str]:
    """One tool's answer, as text blocks. The state is changed in place; ``sent`` gets a published page's hash."""
    if name in ("guide", "describe_capabilities"):
        return [FIXED[name]]
    if name == "list_artifacts":
        query = args.get("query", "").casefold()
        found = [page_fields(p) for p in state["pages"] if query in p["title"].casefold()]
        return [json.dumps({"artifacts": found, "note": "Your pages."}, ensure_ascii=False)]
    if name == "get_artifact":
        return [json.dumps(page_fields(find_page(state, args["slug"])), ensure_ascii=False)]
    if name not in TOOLS:
        raise ValueError("unknown tool")
    if name == "read_declaration":
        page = find_page(state, args["slug"])
        return [json.dumps({"capabilities": page["capabilities"], "slug": page["slug"], "version": page["history"][0],
                            "read": "owner"})]
    if name == "db_list":
        return document_list(find_page(state, args["slug"]), args["collection"])
    content = None
    if name == "publish_files":
        content = {f["as"]: Path(f["path"]).read_bytes() for f in args["files"]}["index.html"]
    elif name == "publish_version":
        content = args["content"].encode("utf-8")
    if content is not None:
        sent.update(sha256=hashlib.sha256(content).hexdigest(), size=len(content))
    if name == "publish_files" and not args.get("slug"):
        page = new_page(state, str(uuid.uuid4()), None, args["title"])
    else:  # a new version of an existing page
        page = find_page(state, args["slug"])
        if args["base_version"] != page["history"][0]:
            raise ValueError(f"base_version {args['base_version']!r} is not the current version {page['history'][0]!r}")
        page.update(history=[new_version(), *page["history"]], updated_at=now(),
                    title=args.get("title") or page["title"])
        if name == "declare_capabilities":
            page["capabilities"] = args["capabilities"]
    return [json.dumps(saved_answer(page), ensure_ascii=False)]


def call(folder: Path, name: str, args: dict) -> dict:
    """The result of one tool call. The state is saved only when the call worked; every call is logged, both before the
    reply goes out, since the session may kill the server."""
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    sent: dict = {}
    ok = False
    try:
        if name in state["fail"]:
            raise Refused(state["fail"][name])
        texts = answer_to(state, name, args, sent)
        ok = True
    except Refused as refusal:
        texts = [str(refusal)]
    except (AttributeError, KeyError, TypeError, ValueError, OSError) as err:  # everything else
        texts = [f"{name}: cannot do this, nothing changed ({type(err).__name__}: {err})"]
    if ok:
        (folder / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    line = {"tool": name, "arguments": args, "ok": ok, "answer": "\n".join(texts), **(sent if ok else {})}
    with (folder / "calls.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(line, ensure_ascii=False) + "\n")
    return {"content": [{"type": "text", "text": text} for text in texts], "isError": not ok}


def reply_to(folder: Path, method: str, params: dict) -> dict:
    """The body of the reply to one request."""
    if method == "initialize":
        return {"result": {"protocolVersion": params.get("protocolVersion"), "capabilities": {"tools": {}},
                           "serverInfo": {"name": SERVER, "version": "1"}}}
    if method == "tools/list":
        return {"result": {"tools": tool_list()}}
    if method == "tools/call":
        return {"result": call(folder, params["name"], params.get("arguments") or {})}
    if method == "ping":
        return {"result": {}}
    return {"error": {"code": -32601, "message": f"Method not found: {method}"}}


def serve(folder: Path) -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for line in sys.stdin:
        message = json.loads(line)
        if "id" not in message:
            continue  # a notification
        reply = {"jsonrpc": "2.0", "id": message["id"],
                 **reply_to(folder, message["method"], message.get("params") or {})}
        sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def seed_artifacts(ctx: dict, pages: list[dict] | None = None, fail: dict[str, str] | None = None) -> None:
    """Set the scene for a case: the pages that already exist and the tools that must fail, with their messages.

    ctx["artifacts_dir"] is the case's state folder. A page is {"slug", "url", "title"} and, when it has them,
    "capabilities" and "documents" ({collection: {row id: data}}).
    """
    state: dict = {"pages": [], "fail": dict(fail or {})}
    for given in pages or []:
        page = new_page(state, given["slug"], given["url"], given["title"])
        page["capabilities"] = given.get("capabilities", {})
        page["documents"] = given.get("documents", {})
    (Path(ctx["artifacts_dir"]) / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    serve(Path(sys.argv[1]))
