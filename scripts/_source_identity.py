"""One answer to "is this the same source?" for every duplicate check (task #96, 2026-10-11).

`source_key(url)` is a comparison key, never a URL to fetch or to write into an entry. Filing
(wiki-update.py), the Drive and Gmail steps (url_dedup_key), the queue (wiki-list-add.py) and the
dequeue (wiki-dequeue.py) all compare by it. Before, each had its own rule: the queue compared exact
text, the dequeue cut every query off (so any youtube.com/watch?v= link matched any other and a video
never ingested was moved to done/), and none knew an x.com post from the same twitter.com post.

The platform rules follow Chubby Skills' tools/source_identity.py (MIT; read 2026-10-11, entry in
agentic-design research/tooling/chubby-skills-...): a post or video has one key whatever form its
link takes. Everything else keeps its host and path, lowercased (GitHub's owner/repo is case-blind;
two agentic-design duplicates differed only in case, 2026-09-14), and its query minus tracking tags.
"""
from __future__ import annotations

import re
import urllib.parse

# Query keys that say who shared a link or how, never which source it is. The Drive list
# (2026-09-02, 2026-10-05) plus filing's ref/source (2026-09-14).
TRACKING_KEYS = {
    "shem", "utm_id", "_hsenc", "_hsmi", "_hsq", "si", "fbclid", "gclid", "gbraid", "wbraid", "msclkid",
    "ttclid", "twclid", "igshid", "igsh", "mc_cid", "mc_eid", "ref", "ref_src", "ref_url", "source", "yclid",
    "stkn", "img_index",
}

YOUTUBE_HOSTS = {"youtube.com", "music.youtube.com", "youtube-nocookie.com", "youtu.be"}
YOUTUBE_ID = re.compile(r"^[A-Za-z0-9_-]{6,}$")
X_HOSTS = {"x.com", "twitter.com"}
X_STATUS = re.compile(r"^/(?:[^/]+/status(?:es)?|i/web/status|i/status)/(\d+)(?:/|$)")
ARXIV_ID = re.compile(r"^/(?:abs|pdf|html)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?/?$")
INSTAGRAM_POST = re.compile(r"^/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)")
ARXIV_PAPER = re.compile(r"^/(?:abs|pdf|html)/(\d{4}\.\d{4,5}(?:v\d+)?)(?:\.pdf)?/?$")


def arxiv_pdf_url(url) -> str | None:
    """The PDF of an arXiv paper link (`abs`, `pdf` or `html`, version kept), else None. Discovery's
    arXiv feeds and triage hand over abs links, whose page is the abstract alone (task #104, 2026-10-12)."""
    try:
        parts = urllib.parse.urlsplit(str(url or "").strip())
    except ValueError:
        return None
    host = re.sub(r"^www\.", "", (parts.hostname or "").lower())
    if parts.scheme.lower() not in ("http", "https") or host != "arxiv.org":
        return None
    m = ARXIV_PAPER.match(parts.path)
    return f"https://arxiv.org/pdf/{m.group(1)}" if m else None


# GitHub's alphabet for an owner or a repository name, never only dots
GITHUB_NAME = re.compile(r"(?!\.+$)[A-Za-z0-9._-]+")

# github.com's own top-level paths, never an owner
NOT_REPO_OWNERS = {"orgs", "settings", "marketplace", "topics", "trending", "explore", "notifications", "sponsors"}
GITHUB_REPO_PATH = re.compile(r"^/([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")


def github_repo_url(url) -> tuple[str, str] | None:
    """(owner, repo) of a bare GitHub repository link (`https://github.com/<owner>/<repo>`, with `.git`, a trailing
    slash, `www.`, a query or a fragment), else None: a blob, tree or issues link, a gist, an owner page such as
    /orgs/x, another host. Every GitHub repo link goes through wiki-fetch-repo.py (task #244)."""
    try:
        parts = urllib.parse.urlsplit(str(url or "").strip())
    except ValueError:
        return None
    host = re.sub(r"\.$", "", re.sub(r"^www\.", "", (parts.hostname or "").lower()))   # one trailing dot is the same host
    if parts.scheme.lower() not in ("http", "https") or host != "github.com":
        return None
    m = GITHUB_REPO_PATH.match(parts.path)
    if not m or m.group(1) in NOT_REPO_OWNERS:
        return None
    return m.group(1), m.group(2)


# the other ways a person writes a repo link: the schemes http, https, ssh and git (each also as `git+<scheme>`) or none,
# a leading `//`, the `git@` user, a port, and a colon before the path
GITHUB_ADDRESS_PREFIX = re.compile(r"^(?:(?:git\+)?(?:https?|ssh|git)://|//)?(?:git@)?(?:www\.)?github\.com\.?(?::\d+)?[:/]", re.I)
# the ssh address `git@github.com:<owner>/<repo>`: its colon is the path separator (it has no port), so `:1234/tool` is an
# owner named 1234
GITHUB_SCP_PREFIX = re.compile(r"^git@(?:www\.)?github\.com\.?:", re.I)


def github_repo_link(url) -> tuple[str, str] | None:
    """(owner, repo) of a bare GitHub repository link in any form a `--source-url` is written in: what `github_repo_url`
    takes, plus no scheme (`github.com/<owner>/<repo>`), a `//` start, a port, the `ssh://`, `git://` and `git+` schemes
    and the ssh address (`git@github.com:<owner>/<repo>.git`). Only for a value that names a source address: a `--source`
    may be a local path, which `github_repo_url` leaves alone."""
    text = str(url or "").strip()
    direct = github_repo_url(text)
    if direct:
        return direct
    m = GITHUB_SCP_PREFIX.match(text) or GITHUB_ADDRESS_PREFIX.match(text)
    if m:
        text = "https://github.com/" + text[m.end():]
    return github_repo_url(text)


# a link whose host is github.com, in any form: a scheme (any) or `//`, a user, `www.`, a trailing dot, or none of them
GITHUB_HOST_LINK = re.compile(r"^(?P<scheme>(?:[a-z][a-z0-9+.-]*:)?//)?(?:[^/@\s]*@)?(?:www\.)?github\.com\.?(?=$|[/:?#])", re.I)


def unreadable_github_link(url) -> bool:
    """True when the host of `url` is github.com and it names an `<owner>/<name>` pair that `github_repo_link` cannot read
    (a double slash, a space, a stray colon): a repository link written in a form this module does not know, which is
    refused rather than passed on as a page. False for a link of another host, one `github_repo_link` reads, and a known
    page: an owner's page, a reserved path (`orgs`, `sponsors`...) or a path under a repository (`/blob/`, `/pull/`)."""
    text = str(url or "").strip()
    m = GITHUB_HOST_LINK.match(text)
    if not m or github_repo_link(text):
        return False
    rest = re.split(r"[?#]", text[m.end():], maxsplit=1)[0]
    segments = [s for s in re.split(r"[/:]", rest) if s]
    if m.group("scheme") and rest.startswith(":") and segments and segments[0].isdigit():
        segments = segments[1:]   # a port
    return len(segments) == 2 and segments[0].lower() not in NOT_REPO_OWNERS


# a path or URL holding one cannot sit on one line of a raw's header or frontmatter: the C0 and C1 controls, DEL and the
# two Unicode line and paragraph separators, which with them are every character str.splitlines() breaks a line on
CONTROL_CHARS = re.compile("[\x00-\x1f\x7f-\x9f\u2028\u2029]")
# the sentence after the label when a link holds one
CONTROL_CHAR_PROBLEM = "holds a control character (a line break, tab or line separator would add a line to the raw's frontmatter)"
# the sentence for a link on github.com spelled in a form this module cannot read; it prints no text of the link
UNREADABLE_LINK = ("a link on github.com is written in a form this script cannot read as a repository link or a page. "
                   "Give the repository's own https://github.com/<owner>/<name> link, or the page's own https link.")
# a link on github.com in any spelling: an optional scheme (two letters or more, so a drive letter `C:` is none), the
# slashes, a `user@`, `www.`, the host with one trailing dot; the host ends the link or is followed by `/ \ : ? #`
GITHUB_ANY_LINK = re.compile(r"^(?P<scheme>[a-z][a-z0-9+.-]+:)?(?P<slashes>[/\\]*)(?:[^/\\@\s?#]*@)?(?:www\.)?github\.com\.?(?=$|[/\\:?#])", re.I)


def link_problem(link, label="the link") -> str | None:
    """Why `link` is not clean, as one plain sentence, else None (also for a non-string or an empty string). It tests the
    link exactly as given: nothing is stripped, trimmed or rewritten. Not clean: a control character or any white space
    anywhere in it (a `file://` link may hold white space, a local path may), or a link on github.com spelled oddly: a
    backslash, a scheme not in lower case, other slashes than `//` after a scheme (or than nothing or `//` with none), or an
    empty, `.` or `..` segment in the path; or a github.com link that names an `<owner>/<name>` pair no repository form
    reads (`unreadable_github_link`: a stray colon, a double slash)."""
    if not isinstance(link, str) or not link:
        return None
    if CONTROL_CHARS.search(link) or (not link.startswith("file://") and re.search(r"\s", link)):
        return f"{label} {CONTROL_CHAR_PROBLEM}"
    m = GITHUB_ANY_LINK.match(link)
    if m and _github_link_spelled_oddly(link, m):
        return UNREADABLE_LINK
    return UNREADABLE_LINK if unreadable_github_link(link) else None


def _github_link_spelled_oddly(link: str, m: re.Match) -> bool:
    """True for a github.com link (`m` is its `GITHUB_ANY_LINK` match) with a backslash, a scheme not in lower case, other
    slashes than `//` after a scheme (or than nothing or `//` with none), or an empty, `.` or `..` path segment."""
    scheme, slashes = m.group("scheme"), m.group("slashes")
    has_backslash = "\\" in link
    upper_case_scheme = bool(scheme) and scheme != scheme.lower()
    wrong_slashes = slashes != "//" if scheme else slashes not in ("", "//")
    if has_backslash or upper_case_scheme or wrong_slashes:
        return True
    path = re.split(r"[?#]", link[m.end():], maxsplit=1)[0]
    if path[:1] in ("/", ":"):
        path = path[1:]
    if path.endswith("/") and path != "/":
        path = path[:-1]
    return bool(path) and any(segment in ("", ".", "..") for segment in path.split("/"))


def _youtube_id(host: str, path: str, query: dict) -> str | None:
    if host == "youtu.be":
        vid = path.strip("/").split("/")[0]
    else:
        vid = (query.get("v") or [""])[0]
        if not vid:
            segs = [s for s in path.split("/") if s]
            vid = segs[1] if len(segs) >= 2 and segs[0] in ("shorts", "live", "embed", "v") else ""
    return vid if YOUTUBE_ID.match(vid or "") else None


def source_key(url) -> str:
    """The key two source URLs are compared by. Platform keys (`youtube:<id>`, `x:<id>`,
    `arxiv:<id>`, `instagram:<code>`) keep the id's case; any other http(s) URL becomes
    `<host><path>[?<query>]`, scheme-blind, `www.`/`m.`/`mobile.` dropped, path lowercased,
    GitHub's `blob|tree/<branch>` and `.git` dropped, tracking keys removed and the rest sorted.
    A non-web source (internal://, a file path) is compared as given."""
    u = str(url or "").strip().strip("\"'<>").strip()
    if not u:
        return ""
    try:
        parts = urllib.parse.urlsplit(u)
    except ValueError:
        return u.rstrip("/")
    if parts.scheme.lower() not in ("http", "https") or not parts.netloc:
        return u.rstrip("/")
    host = re.sub(r"\.$", "", (parts.hostname or "").lower())   # one trailing dot is the same host
    host = re.sub(r"^(?:www|m|mobile)\.", "", host)
    path = urllib.parse.unquote(parts.path)
    query = urllib.parse.parse_qs(parts.query, keep_blank_values=True)

    if host in YOUTUBE_HOSTS:
        vid = _youtube_id(host, path, query)
        if vid:
            return f"youtube:{vid}"
    if host in X_HOSTS:
        m = X_STATUS.match(path)
        if m:
            return f"x:{m.group(1)}"
    if host == "arxiv.org":
        m = ARXIV_ID.match(path)
        if m:
            return f"arxiv:{m.group(1)}"
    if host == "instagram.com":
        m = INSTAGRAM_POST.match(path)
        if m:
            return f"instagram:{m.group(1)}"
    if host == "github.com":
        path = re.sub(r"^(/[^/]+/[^/]+)/(?:blob|tree)/[^/]+(?=/|$)", r"\1", path)
        path = re.sub(r"^(/[^/]+/[^/]+?)\.git(?=/|$)", r"\1", path)

    keep = sorted((k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
                  if not k.lower().startswith("utm_") and k.lower() not in TRACKING_KEYS)
    key = host + path.lower().rstrip("/")
    return key + ("?" + urllib.parse.urlencode(keep) if keep else "")
