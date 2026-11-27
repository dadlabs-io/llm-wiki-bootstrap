"""Test seam for the skill suites: answer a fixture repo's raw README URL from the local fixture folder.

A session's Python finds this module through PYTHONPATH, which the suite's setup sets only inside the sandbox.
`https://raw.githubusercontent.com/<owner>/<name>/HEAD/README*` is served from `$LLMWIKI_FIXTURE_REPOS/<owner>__<name>/README*`
when that folder is a seed folder directly under the root (the old copy of wiki-update.py fetched a bare repo link's README
at that URL). Any other path under a seed owner is a 404 and no file is read, as GitHub answers for a repository that does not
exist. Every other URL goes out unchanged. This lets that old copy reach the same fixture that the repo fetcher reaches
through git's insteadOf mapping. With the variable unset, importing this module does nothing.
"""
import os

_ROOT = os.environ.get("LLMWIKI_FIXTURE_REPOS", "")

if _ROOT:
    import email.message
    import io
    import re
    import urllib.error
    import urllib.parse
    import urllib.request
    import urllib.response
    from pathlib import Path

    _NAME = re.compile(r"(?!\.+$)[A-Za-z0-9._-]+")   # an owner or name: no separator, no colon, never only dots

    class _FixtureRawHandler(urllib.request.HTTPSHandler):
        def https_open(self, req):
            parts = urllib.parse.urlsplit(req.full_url)
            segs = [s for s in parts.path.split("/") if s]
            if parts.hostname == "raw.githubusercontent.com" and len(segs) >= 4 and all(_NAME.fullmatch(s) for s in segs[:2]):
                root = Path(_ROOT).resolve()
                folder = root / f"{segs[0]}__{segs[1]}"
                if folder.is_dir() and folder.resolve().parent == root:
                    headers = email.message.Message()
                    is_readme = len(segs) == 4 and segs[2] == "HEAD" and _NAME.fullmatch(segs[3]) and segs[3].startswith("README")
                    target = folder / segs[3] if is_readme else None
                    if target is None or not target.is_file() or folder.resolve() not in target.resolve().parents:
                        raise urllib.error.HTTPError(req.full_url, 404, "Not Found", headers, io.BytesIO(b"404: Not Found"))
                    body = target.read_bytes()
                    headers["Content-Type"] = "text/plain; charset=utf-8"
                    headers["Content-Length"] = str(len(body))
                    resp = urllib.response.addinfourl(io.BytesIO(body), headers, req.full_url, 200)
                    resp.msg = "OK"
                    return resp
            return super().https_open(req)

    urllib.request.install_opener(urllib.request.build_opener(_FixtureRawHandler))
