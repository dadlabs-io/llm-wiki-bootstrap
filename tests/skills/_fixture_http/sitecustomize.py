"""Test seam for the skill suites: answer a fixture repo's raw README URL from the local fixture folder.

A session's Python finds this module through PYTHONPATH, which the suite's setup sets only inside the sandbox.
`https://raw.githubusercontent.com/<owner>/<name>/<ref>/<path>` is served from
`$LLMWIKI_FIXTURE_REPOS/<owner>__<name>/<path>` when that folder exists (a missing file is a 404, as on GitHub).
Every other URL goes out unchanged. This lets a copy of wiki-update.py that fetches a bare repo link's README over HTTP
reach the same fixture that the repo fetcher reaches through git's insteadOf mapping.
"""
import email.message
import io
import os
import urllib.error
import urllib.parse
import urllib.request
import urllib.response
from pathlib import Path

_ROOT = os.environ.get("LLMWIKI_FIXTURE_REPOS", "")


class _FixtureRawHandler(urllib.request.HTTPSHandler):
    def https_open(self, req):
        parts = urllib.parse.urlsplit(req.full_url)
        segs = [s for s in parts.path.split("/") if s]
        if _ROOT and parts.hostname == "raw.githubusercontent.com" and len(segs) >= 4:
            folder = Path(_ROOT) / f"{segs[0]}__{segs[1]}"
            if folder.is_dir():
                target = folder.joinpath(*[urllib.parse.unquote(s) for s in segs[3:]])
                headers = email.message.Message()
                if not target.is_file() or folder.resolve() not in target.resolve().parents:
                    raise urllib.error.HTTPError(req.full_url, 404, "Not Found", headers, io.BytesIO(b"404: Not Found"))
                body = target.read_bytes()
                headers["Content-Type"] = "text/plain; charset=utf-8"
                headers["Content-Length"] = str(len(body))
                resp = urllib.response.addinfourl(io.BytesIO(body), headers, req.full_url, 200)
                resp.msg = "OK"
                return resp
        return super().https_open(req)


if _ROOT:
    urllib.request.install_opener(urllib.request.build_opener(_FixtureRawHandler))
