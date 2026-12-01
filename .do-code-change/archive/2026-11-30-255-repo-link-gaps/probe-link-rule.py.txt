import re
CC = re.compile("[\x00-\x1f\x7f-\x9f\u2028\u2029]")
GH = re.compile(r"^(?P<scheme>[a-z][a-z0-9+.-]+:)?(?P<slashes>[/\\]*)(?:[^/\\@\s?#]*@)?(?:www\.)?github\.com\.?(?=$|[/\\:?#])", re.I)


def lp(link):
    if not isinstance(link, str) or not link:
        return None
    if CC.search(link):
        return "CTRL"
    if not link.startswith("file://") and re.search(r"\s", link):
        return "CTRL"
    m = GH.match(link)
    if not m:
        return None
    if "\\" in link:
        return "ODD"
    sch, sl = m.group("scheme"), m.group("slashes")
    if sch:
        if sl != "//":
            return "ODD"
        if sch != sch.lower():
            return "ODD"
    elif sl not in ("", "//"):
        return "ODD"
    rest = re.split(r"[?#]", link[m.end():], maxsplit=1)[0]
    if rest[:1] in ("/", ":"):
        rest = rest[1:]
    if rest == "":
        return None
    if rest.endswith("/") and rest[:-1] != "":
        rest = rest[:-1]
    return "ODD" if any(s in ("", ".", "..") for s in rest.split("/")) else None


odd = [r"https://github.com\o\r", r"github.com\o\r", "https:github.com/o/r", "https:/github.com/o/r",
       "https:///github.com/o/r/blob/main/x.md", "/github.com/o/r/blob/main/x.md", "HTTPS://github.com/o/r/blob/main/x.md",
       "https://github.com/./o/r", "https://github.com/o/../r", "https://github.com/o/r/blob//main/x.md",
       "https://github.com//o/r/blob/main/x.md", "https://github.com//", "https://github.com/o/r//",
       "https://github.com/o/r//x", "https://github.com/orgs/x//", "https://github.com/o/r/./", "mailto:x@github.com"]
clean = ["https://github.com/o/r/blob/main/x.md", "https://github.com/o/r/issues/", "https://github.com/o/r/",
         "https://github.com/", "https://github.com", "https://github.com/orgs/x", "https://www.github.com/o/r/blob/main/x.md",
         "https://example.com?ref=a@github.com//x", "https://example.com#a@github.com//x", "https://gist.github.com/o/abc",
         "https://github.com.example.org/o/r", "https://github.community/t5", "https://example.com/a?b=c",
         "C:/github.com/x/y.md", r"C:\github.com\x\y.md", "file:///home/a b/x.pdf", "git@github.com:o/r.git",
         "https://github.com/o/r/compare/a...b", "https://github.com:443/o/r", "https://github.com./o/r", "github.com/o/r",
         "//github.com/o/r", "https://github.com/o/r?tab=readme", "https://user@github.com/o/r/blob/x", "https://github.com/o/r#readme"]
ctrl = ["https://example.com/a b", "file:///home/a b/x\u2028.pdf", "https://x.org/a\n", " https://x.org", "https://x.org/\x00",
        "https://x.org/\x7f", "https://x.org/\x85", "https://x.org/\u2029"]
bad = ([(l, lp(l)) for l in odd if lp(l) != "ODD"] + [(l, lp(l)) for l in clean if lp(l) is not None]
       + [(repr(l), lp(l)) for l in ctrl if lp(l) != "CTRL"])
print("mismatches:", bad or "none", "| rows:", len(odd) + len(clean) + len(ctrl))
