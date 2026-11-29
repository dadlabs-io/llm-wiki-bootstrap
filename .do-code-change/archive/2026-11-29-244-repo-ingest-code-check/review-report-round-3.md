# Review report, round 3 (focused), run 244-repo-ingest-code-check

Fixed point 3eefe7e (merge-base confirmed: `git merge-base 3eefe7e HEAD` = 3eefe7e); HEAD cb00418. Focused round on fix round 11 (commit 7e59857, `git diff 45f2d25 7e59857`), 16 files, about 600 changed lines: one part per axis. No untracked files; `git diff 7e59857 HEAD` (code) is empty, so cb00418 moved no code and the working tree equals 7e59857. Lenses ran in the foreground as `code-reviewer-lens`; the Change-risk lens was raised to the `sonnet` tier for the Windows path question (the other two ran at the default tier). Removed-line history was gathered with `--base 45f2d25` (not the fixed point) because the round is focused; its FIX marks come from the run's own "fix round N" commit subjects and were resolved by the lens against the round-1/2 findings.

Out of round: files the earlier rounds reviewed and fix round 11 did not touch are not reviewed here and nothing new is raised in them. Known-and-decided items were not re-raised.

## Triage / file table

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| scripts/wiki-update.py | HIGH (repo-link gate for a fetch rewritten: validation condition replaced; hint prints a command) | 1 | in part (930-1010, 1043-1050; every changed hunk read) | in part (130-230, 930-1080; changed hunks read) | in full (hunks + 128-165, 910-1000) |
| tests/skills/_fixture_http/sitecustomize.py | HIGH (process-wide HTTPS opener, serves files from disk) | 1 | in full | in full | in full |
| scripts/_repo_raw.py | MEDIUM | 1 | in full | in part (1-20, 60-170, diff) | in full |
| scripts/_source_identity.py | MEDIUM | 1 | in part (30-140, diff) | in part (40-144, diff) | hunks + 40-139 |
| scripts/wiki-fetch-repo.py | MEDIUM (external clone; validation added) | 1 | in part (205-305, diff) | in part (200-300, diff) | hunk + 200-300 |
| agents/wiki-ingester/AGENT.md | LOW | 1 | in full (changed lines) | in part (changed hunk) | in full |
| framework-docs/wiki-authoring-best-practices.md | LOW | 1 | in full (changed lines) | in part (changed hunk) | in full |
| skills/wiki-cycle/SKILL.md, skills/wiki-update/SKILL.md, skills/wiki-update/fetchers.md | LOW | 1 | in full (changed lines) | in part (changed lines via diff) | in full |
| tests/scripts/test_fetch_repo_code.py, test_repo_raw.py, test_repo_url_stop.py | LOW | 1 | in part (changed hunks; context for url_stop 40-60) | in part (changed hunks) | in full |
| tests/scripts/test_wiki_update_fixture_repos.py (150-290) | LOW | 1 | in full | in part (150-289) | in full |
| tests/scripts/test_repo_link_forms.py (new) | LOW | 1 | in full | in full | in full |
| tests/skills/wiki-update/check.py (`build_fixture_repos` only) | LOW | 1 | in part (110-155, hunk) | in part (100-149) | hunk + 112-147 |

Read depth: the "in part" rows are the changed hunks read in full plus the context lines listed; no changed line is recorded as not read. The strict retry for a file not `in full` was not spawned for these (every changed line of each was read; the part is the unchanged context). Say so if a full-file read is wanted.

## Standards

- [important] `scripts/wiki-update.py:1047` — G2 (judgement call), sibling of round-2 risk-7 — the arXiv refusal prints the caller's URL verbatim into a command the user is told to run, the pattern fix round 11 removed from `repo_fetcher_hint`; `arxiv_pdf_url` checks only the path, so a query or fragment passes into the printed text.
  quote: `f"  wiki-fetch-pdf.py --topic {topic} --source {source} --ingested-by <who>\n"`
  fix: print the paper's link rebuilt from the `ARXIV_PAPER` match, as `repo_fetcher_hint` rebuilds `shown`.
- [suggestion] `scripts/_repo_raw.py:59` — R8 absence sentinel (judgement call) — `raw_repo` returns None for "not a repo raw" and for "names no repository"; the message at `wiki-update.py:956` reads correctly only because `is_github_repo_raw` ran first.
  quote: `return repo.lower() or None` and `is {raw_repo(given) or 'no repository'}`
  fix: return "" (or a tuple) for "names no repository" and keep the raw-kind test as the predicate.
- [suggestion] `scripts/wiki-update.py:943` — S5 / S2 / G25 (judgement call) — the `owner/name` identity is re-joined and re-lowered in five expressions across two modules, the canonical link is built in two places, and the GitHub-alphabet regex at line 939 is inline.
  quotes: `shown = f"https://github.com/{owner_repo[0]}/{owner_repo[1]}"`; `if raw_repo(given) != "/".join(owner_repo).lower():`; `link_repo = "/".join(github_repo_link(repo_link))`; `source_url_override = f"https://github.com/{link_repo}"`; `_repo_raw.py:58` `repo = "/".join(link) if link else ""`
  fix: one helper in `_source_identity.py` returning the canonical link and the lowered slug; name the alphabet as a constant beside `GITHUB_REPO_PATH`.
- [suggestion] `tests/skills/_fixture_http/sitecustomize.py:429` — S17 / N7 (judgement call) — the seam installs a process-wide opener at import and `check.py:145` puts its folder first on PYTHONPATH, so it shadows any other `sitecustomize` on the path.
  fix: install per call, or name the shadowing in the docstring.
- [suggestion] `scripts/_source_identity.py:43` — S2 (judgement call) — `arxiv_pdf_url` drops `www.` but not the trailing dot that `github_repo_url` (line 63) and `source_key` (line 115) now drop; `_feeds.py:111` strips every dot, `_pdf_match.py:72` uses `removeprefix("www.")`.
  fix: one shared host normaliser (one trailing dot, `www.` removed) for all four.
- [suggestion] `skills/wiki-update/fetchers.md:303`, `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-cycle/SKILL.md:277`, `skills/wiki-update/SKILL.md:290`, `scripts/_repo_raw.py:31` — S2 / S7 (judgement call) — the three fetcher marks are restated in five places that must agree; they agree today.
  fix: state the marks once in fetchers.md "Whole repository" and point the others at it.
- [nit] `scripts/_source_identity.py:72` — C2/C3 — the comment says "any scheme" but the list and regex cover http, https, ssh, git and `git+` only.
  fix: name the four schemes.
- [nit] `tests/skills/wiki-update/check.py:116` — C2 — the `build_fixture_repos` docstring describes only the git mapping, not the two seam variables it now returns.
  fix: add a sentence naming `PYTHONPATH` and `LLMWIKI_FIXTURE_REPOS` and when they are set.
- [nit] `tests/scripts/test_repo_url_stop.py:357` — C2 — the label "names wiki-fetch-repo.py with the topic and the link" is stale; the assertion now checks the canonical `REPO` (same at line 367).
  fix: rename to "...with the canonical link".
- [nit] `scripts/wiki-update.py:991` — G28 — the compound condition's intent ("the raw is not this repo's own raw") is unnamed.
  fix: `own_raw = raw_repo(...) == link_repo.lower()` above the `if`.
- [nit] `tests/scripts/test_repo_link_forms.py:32` — S2 — `notebook`, `update` and `files_under` repeat `test_repo_url_stop.py:43-56`; the repo already duplicates per test file, so this is convention more than defect.
  fix: leave, or import one shared helper.

Unverified:
- `scripts/wiki-fetch-repo.py:215` echoes the URL as text in an error, and `wiki-fetch-repo.py:313` and `wiki-update.py:1077` print `source_url=` verbatim as machine-readable lines; not confirmed that any caller builds a shell command from them.
- `wiki-update.py:945` puts `--topic {topic}` unquoted into the printed command (not a link; left out).
- `wiki-update.py:939` accepts owner or name `..`; see the Change-risk nit.
- `sitecustomize.py:423` uses `urllib.response.addinfourl` (PY8): not checked whether the installed Python deprecates it.
- `framework-docs/wiki-authoring-best-practices.md:10` still reads `framework-version: 18` although its content changed; whether the repo SOP needs a bump was not in the brief.

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every new identifier read; the None sentinel is in the R8 finding |
| S2 Duplicated Code | found | `"/".join`, `github.com/{`, `re.sub(r"\.$"` in scripts |
| S3 Feature Envy | clear | `raw_repo`, `repo_fetcher_hint` read |
| S4 Data Clumps | clear | `owner_repo[0]`/`[1]` only in the hint and the canonical link |
| S5 Primitive Obsession | found | the `owner/name` string |
| S6 Repeated Switches | clear | no new mode branch |
| S7 Shotgun Surgery | found | three-mark rule in five texts |
| S8 Divergent Change | clear | touched hunks read |
| S9 Speculative Generality | clear | one handler class, one use |
| S10 Message Chains | clear | none |
| S11 Middle Man | clear | none |
| S12 Refused Bequest | clear | `super()` used for other URLs |
| G25 Magic numbers | found | inline alphabet regex |
| F3 Flag Argument | clear | no new boolean parameter |
| R1 Answers and mutates | clear | `raw_repo`, `_fetcher_frontmatter` read only |
| N7 Hidden Side Effect | found | seam install at import |
| C5 Commented-out Code | clear | every added comment read |
| R26 New code nothing uses | clear | `raw_repo`, `AmbiguousRaw`, `GITHUB_ADDRESS_PREFIX`, `_fetcher_frontmatter`, the seam all have callers |
| Comments | found | stale or inexact comments, three nits |
| Names | clear | R3 link_repo/link_url is round-2 standards-41, declined |
| Functions | found | G28 nit; S15 clear: `GITHUB_BARE_HOST_LINK`/`GITHUB_SSH_LINK` searched, none remain |
| Classes and modules | found | S17 (seam) |
| Error handling | found | R8 |
| Boundary | clear | `len(segs) >= 4` and containment read |
| Tests | clear | each new behaviour has a test; labels in nit |
| Python | clear | PY8 not looked at beyond one call (Unverified) |
| Sibling (a) printed echo of a user URL | found | grep `\{url\}`, `\{source\}`, `--source \{`, `source_url=\{`, `\{raw_path\}` over scripts/ |
| Sibling (b) host normalisers | found | grep `rstrip\(`, `hostname` over scripts/ |
| Sibling (c) docs treating the type line alone as a repo raw | clear | grep `type: github-repo`, `README alone` over agents, skills, wiki-seed, INSTALL-INVENTORY |

Well built: the seam's containment check and 404 path; `repo_fetcher_hint` rebuilds the link from the parsed owner and name, and `test_repo_link_forms.py` pins the exact command.

## Spec

- [important] `scripts/wiki-fetch-repo.py:70` — the control-character refusal matches only `[\x00-\x1f\x7f]`, so a `--url` holding U+0085, U+2028 or U+2029 still reaches the raw's frontmatter, where the reader breaks lines.
  Intent: "the fetcher refuses (exit 2, nothing written) a `--url` holding a control character, so it never reaches the raw's frontmatter" (review-triage-round-2.md, item 4). Implemented: `CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f]")` (:70), `if CONTROL_CHARS.search(url.strip()):` (:209), `f"source_url: {url.strip()}"` (:287), and `for line in m.group(1).splitlines():` (`scripts/_entry_checks.py:124`), which splits on those characters. Affected: any repo raw whose `--url` came from a ticket or feed can carry a line the parser reads as a top-level key. Fix: refuse `[\x00-\x1f\x7f-\x9f\u2028\u2029]` and add a test for U+0085 and U+2028 beside the LF/tab/CR one.
- [important] `scripts/wiki-update.py:1046` — sibling of item 1: the arXiv refusal prints the source as typed inside a "Run:" command.
  Intent: "`repo_fetcher_hint` never prints URL text as given; the printed command is rebuilt from the parsed owner and name" (triage item 1; the same defect class at a sibling site). Implemented: `print(f"Refusing to fetch: {source} is an arXiv paper; ... Run:\n" f"  wiki-fetch-pdf.py --topic {topic} --source {source} --ingested-by <who>\n"` (:1046-1047). Affected: an agent that runs the printed line with a source URL from a ticket or feed. Fix: print the link rebuilt from `arxiv_pdf_url(source)`.
- [suggestion] `scripts/_repo_raw.py:90` — the link check compares the `repo:` line only; `source_url` is read only when `repo:` is empty.
  Intent: "checks that the `--raw-path` raw's `repo:`/`source_url` names the same owner/name as the link" (triage item 5). Implemented: `repo = str(fm.get("repo") or "").strip()` then `if not repo:` (:90-93). Affected: a hand-edited raw whose `repo:` matches but whose `source_url` names another repo is filed. Fix: compare both when both are present, or record that `repo:` wins.
- [suggestion] `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-update/SKILL.md:25`, `skills/wiki-cycle/SKILL.md:108` — the same-repository requirement is missing; only `skills/wiki-update/fetchers.md:60` states it.
  Intent: fetchers.md:60 "of that same repository (`repo: owner/name`)". Implemented: `raw_repo(...) != link_repo.lower()` (wiki-update.py:991-992). Affected: a worker told "file from that raw" gets exit 2 and recovers. Fix: add the phrase to the three lines.
- [suggestion] `framework-docs/wiki-authoring-best-practices.md:27` — the section's list of leave-whole reasons omits "already trimmed", which the code prints.
  Intent: "the wiki-authoring §3 trim exception list matches the code's" (triage item 7). Implemented: `print(f"raw not trimmed: {raw.name} is already trimmed")` (`_repo_raw.py:133-135`). Fix: add "when it is already trimmed" to the list.
- [suggestion] `tests/skills/_fixture_http/sitecustomize.py` (with `build_fixture_repos`, check.py:144) — the seam also changes the NEW copy's blob route, which the plan says it does not.
  Intent: plan step 12: "The new copy never fetches that URL for a bare link (it refuses, then clones), so the seam changes only the old route". Implemented: `maybe_rewrite_url` still rewrites blob links to `raw.githubusercontent.com/<user>/<repo>/<branch>/<path>` (wiki-update.py:144-147) and the seam serves any such URL for a fixture owner, ignoring the ref. Affected: any blob-link case on a fixture repo (the Change-risk lens found none in cases.json today). Fix: state the scope in the plan, or restrict the seam to `HEAD/README.md`.
- [nit] `scripts/_repo_raw.py:84-85` — the comment says "a list that came out shorter was cut", but the check at :89 is `!=`.
  Fix: say "differs from".

Checks made:
- `git diff 7e59857 HEAD -- . ':!.do-code-change'` is empty: cb00418 moved no code.
- The old copy (2044b6b) fetches with `urllib.request.urlopen(req, timeout=30)` on a `Request`, no `context=`/`cafile=`, no api.github.com call, `HEAD/README.md` for a bare link (read in the saved file at line 158-161), so `install_opener` reaches it.
- No untracked files exist outside `.do-code-change/`.

Unverified:
- The old copy reaching the fixture: `.git` and case are kept by the old copy, so a `.git` link maps to `<owner>__<name>.git`, not a seed; the plan's "old copy reaches the fixture" check exists only in the scratchpad; `cases.json` was not read by this lens (the Change-risk lens read the fixture owner and the case links: no `.git`, no query).
- ProxyHandler-versus-seam order and any other `sitecustomize.py` on the path: not run (the Change-risk lens traced ProxyHandler by reading).
- A newline in `--source` reaching wiki-update.py:1046 through argv: not run.
- `_pdf_match.py:72` and `_feeds.py:111` compare hosts differently; not repo-link sites, not assessed.
- Not read by this lens: requirements.md, checkpoints.md, doubt-log.md, review-ledger.json, review-report-round-2.md beyond a grep.

| Claim | Verdict | Search / evidence |
|---|---|---|
| C1 hint prints no URL text | found (arXiv sibling); hint clear | grep print/stderr with url/source/raw_path over scripts/; hint at wiki-update.py:938-963 |
| C2 trailing-dot / canonical key | clear | grep hostname, source_key, github_repo_url/link; stored at :996 and :1093, dedup :1029 |
| C3 address prefix forms | clear | `_source_identity.py:74`; tests at test_repo_link_forms.py:211-238 (the Change-risk section has a numeric-owner and an empty-port gap) |
| C4 control characters | found | wiki-fetch-repo.py:70,209,287; _entry_checks.py:124 |
| C5 raw names same repo | found (suggestion) | _repo_raw.py:87-94; wiki-update.py:955-961 |
| C6 instruction texts | found | grep `github-repo` repo-wide; no wiki-seed hit |
| C7 count text, section list, stale comments | found | grep `fewer`; section vs `_repo_raw.py:133-160` |
| C8 control-character test name | clear | test_fetch_repo_code.py:599-617 |
| C9 parse once, one link call | clear | _repo_raw.py:31-81; wiki-update.py:938 |
| C10 test seam | found | plan step 12 vs sitecustomize.py, check.py:144-146, test_wiki_update_fixture_repos.py:196-227 |
| C11 scope against triage | clear | items 1-9 mapped to the diff; no unasked behaviour |

Well built: the printed command is rebuilt from the parsed owner and name; the raw match is case-insensitive and fail-closed; the seam keeps the existing PYTHONPATH with no empty entry and has a traversal guard; its tests match the plan's done line.

## Change risk

- [important] `scripts/_source_identity.py:74` — GITHUB_ADDRESS_PREFIX reads the digits of an all-digit owner in an scp-form link as a port, so `git@github.com:1234/tool.git` is no repo link and skips the one rule.
  Evidence: `(?:git@)?(?:www\.)?github\.com\.?(?::\d+)?[:/]` on `git@github.com:1234/tool.git`: the greedy `(?::\d+)?` takes `:1234`, `[:/]` takes `/`, the text becomes `https://github.com/tool.git`, `github_repo_url` finds one path segment and returns None. The removed `GITHUB_SSH_LINK = ^(?:ssh://)?git@github\.com[:/]` returned `("1234","tool")`: a regression of the round-1 item-3 widening (`git@github.com:`). A README-only raw is then filed as an ordinary source. All-digit usernames are rare; no numeric-owner test exists. Fix: allow a port only after a `scheme://`, and read the colon after `git@github.com` or a bare `github.com` as the path separator.
- [important] `scripts/wiki-update.py:990` and `:938` — `"/".join(github_repo_link(...))` raises TypeError when `github_repo_url` accepts a `--source` that `github_repo_link` rejects, e.g. `https://github.com:/o/r`.
  Evidence: line 988 takes `repo_link` from `(source, github_repo_url)`; `urlsplit("https://github.com:/o/r")` gives host `github.com`, path `/o/r`, so `github_repo_url` accepts it; the prefix regex matches `https://github.com:` with an empty port and the rebuilt `https://github.com//o/r` gives None. The old hint used `github_repo_url(url) or github_repo_link(url)` and did not crash. A traceback replaces the exit-2 refusal; nothing is written first, so not a bypass; no test. Fix: use `github_repo_url(x) or github_repo_link(x)` in both places, or have `github_repo_link` try `github_repo_url` first.
- [important] `scripts/wiki-fetch-repo.py:209` — CONTROL_CHARS is `[\x00-\x1f\x7f]`, so U+0085, U+2028 and U+2029 pass, yet the frontmatter reader splits on them (same root as the Spec finding at :70).
  Evidence: `_entry_checks.py:124` `for line in m.group(1).splitlines():`; the fetcher writes `f"source_url: {url.strip()}"` (:287) before `type:`, `repo:` and `commit:`; a link `https://github.com/o/r?x<U+2028>trimmed: 1` passes `github_repo_url` (the regex checks only the path) and adds a frontmatter key; `split_frontmatter` keeps the last duplicate, so it can forge `trimmed:` or replace `source_url`. Feed URLs are outside data. The test covers only `\n`, `\t`, `\r`. Fix: refuse `len(url.splitlines()) > 1` or add `\x85\u2028\u2029`; better, write the canonical `https://github.com/{owner}/{name}` as `source_url`.
- [suggestion] `tests/skills/_fixture_http/sitecustomize.py:26` — on Windows, `segs[0]` and `segs[1]` are not checked, so a backslash or drive letter moves `folder` outside `_ROOT`.
  Evidence: `folder = Path(_ROOT) / f"{segs[0]}__{segs[1]}"`, containment tested relative to that `folder`; a URL with `C:\Users\mark\proj\src\` in the first segment makes `folder` `C:\Users\mark\proj\src\__pycache__`, so any existing directory whose name contains `__` (`__pycache__`, `__tests__`, `__snapshots__`) can be read. POSIX is not affected (`/` cannot appear in a segment). The attacker would be a prompt-injected sandbox session, which already runs with broad permissions. Fix: require `re.fullmatch(r"[A-Za-z0-9._-]+", seg)` for `segs[0]` and `segs[1]`, and assert `folder.resolve().parent == Path(_ROOT).resolve()`.
- [nit] `tests/skills/_fixture_http/sitecustomize.py:9-16` — the stdlib imports and the class run in every Python start that inherits PYTHONPATH, not only when `_ROOT` is set.
  Fix: move the imports and the class under `if _ROOT:`.
- [nit] `scripts/wiki-update.py:939` — the alphabet `[A-Za-z0-9._-]+` accepts an owner or name of `.` or `..`, and a command is printed.
  Evidence: `wiki-fetch-repo.py:226` has `dest = Path(td) / name`, so name `..` puts the clone target at the temp dir's parent; likely harmless, since git refuses a non-empty destination (not run). Fix: reject all-dot names.

Regressions: the numeric-owner scp form (finding 1) re-opens what the removed `GITHUB_SSH_LINK` handled. (a) `.rstrip(".")` to a one-dot strip: fixes the round-2 nit (`github.com..` was accepted), the one-trailing-dot case of round 1 is still covered, not a re-introduction. (c) the rebuilt command removes the path that printed the link's query text, not a re-introduction. (d)/(e) none found, searched `raw_repo|is_github_repo_raw|FRONTMATTER_BLOCK`: `raw_repo` is not None only when `_fetcher_frontmatter` passes, so no raw that was refused now passes; newly refused: a fetcher raw of another repo, and one naming none (the developer's decided choice).

Untested changes:

| function | risk | what no test covers |
|---|---|---|
| github_repo_link / GITHUB_ADDRESS_PREFIX | HIGH | numeric owner, empty port, `github.com:o/r` (scp without `git@`, newly accepted), `https://github.com:80@x/r` |
| add_to_wiki rule (wiki-update.py:990) | HIGH | a `--source` that `github_repo_link` rejects, an uppercase `HTTPS://` scheme |
| fetch_repo control check | MEDIUM | U+0085, U+2028, U+2029, NUL, DEL |
| sitecustomize containment | MEDIUM | `%2e%2e`, backslash or drive in `segs[0:2]` (tests cover 200, 404, pass-through only) |
| raw_repo | MEDIUM | `.git` or `www` forms in `source_url` (only the plain `source_url` is tested) |

Unverified:
- Whether an uppercase-scheme `--source HTTPS://github.com/o/r` with a matching `--raw-path` passes the rule (`is_url` is case-sensitive), overwrites `source_url_override` with the canonical link, and then fails reading the source as a file; not traced past line 1042.
- A pre-existing `sitecustomize` in the sandbox interpreter's site-packages would be shadowed (PYTHONPATH first); the interpreter was not visible.
- A `python -I` or `-S` child skips the seam; no use of `-I` found in tests or scripts (only the literal was searched); the effect is a real network call.
- A very long Windows path may raise OSError from `is_file` (3.13 behaviour not checked).

| Row | Risk | Read depth | History read | Tests checked | Note |
|---|---|---|---|---|---|
| scripts/wiki-update.py | HIGH | hunks + 128-165, 910-1000 | yes | yes | findings 2; sibling arXiv line is in Standards/Spec |
| tests/skills/_fixture_http/sitecustomize.py | HIGH | in full | yes | yes | findings 4, 5 |
| scripts/_repo_raw.py | MEDIUM | in full | yes | yes | old and new frontmatter test equivalent |
| scripts/_source_identity.py | MEDIUM | hunks + 40-139 | yes | yes | finding 1; `source_key` about 21 calls in 9 files (HIGH radius); the others 4-6 (LOW) |
| scripts/wiki-fetch-repo.py | MEDIUM | hunk + 200-300 | yes (no removed lines) | yes | finding 3 |
| tests/skills/wiki-update/check.py | LOW | hunk + 112-147 | n/a | yes | the wiki-cycle suite reuses `build_fixture_repos`, so it gets the seam too |
| the .md files, three scripts-tests | LOW | in full | n/a | n/a | match the new rule |
| test_wiki_update_fixture_repos.py, test_repo_link_forms.py | LOW | in full | n/a | n/a | gaps in the untested table |
| Q1 seam path escape | finding | `segs[3:]` clear (`%2e%2e` rejected by containment, `target == folder` is not a file so 404, CON/NUL `is_file` False, symlink resolves outside so 404, ADS stays inside); `segs[0:2]` finding 4 | | | |
| Q2 seam cannot change the new copy | clear | `urlopen` callers: wiki-update.py:154 (no context), wiki-fetch-pdf.py:219, both seamed; `_feeds.py:166` builds its own opener (bypass); `requests` in the drive and gmail fetchers (bypass); a blob-route URL for a fixture owner would be served from disk, no case uses one | | | |
| Q3 other HTTPS calls | clear apart from finding 5 | `build_opener` skips the default HTTPSHandler for a subclass and builds it with no arguments as the default did; `context=`/`cafile=` and `_feeds.py:166` bypass `install_opener`; `ProxyHandler.proxy_open` returns None for https over an http proxy, `full_url` and hostname unchanged | | | |
| Q4 reaches the old copy | clear | old `urlopen(req, timeout=30)` reads `https://raw.githubusercontent.com/<fixture owner>/<name>/HEAD/README.md`: 4 segments, folder `<owner>__<name>` | | | |
| Q5 rule trace | finding 2; (i) unverified | canonical link replaces `--source-url` only when `repo_link` came from `--source` (needs an uppercase scheme or a leading space); the fetcher always writes `repo: owner/name` without `.git` | | | |
| Q6 prefix | finding 1 | `github.com.evil.com`, `github.com@evil.com`, `https://github.com:80@evil.com/o/r` not accepted; newly accepted: `git://`, `git+...`, `//`, ports, `ssh://github.com/`, `github.com:o/r`; no link text reaches the printed command in the three hint branches | | | |
| Q7 control-character refusal | finding 3 | class includes NUL and DEL, excludes U+0085/2028/2029; runs first in `fetch_repo` | | | |

Well built: the hint is rebuilt from the parsed owner and name behind an alphabet check, with a test using shell metacharacters in the query and fragment.
Limits: the Change-risk lens had no shell, so nothing was run (regex behaviour and ProxyHandler order traced by reading); eval-case-writer's files (cases.json, fixtures, check() branches) were not reviewed.

## needs-a-human

None: no finding in auth, authz, token or session handling, or a production-data migration. (The spec exists; no no-spec line.)

## Summary

Standards: 11 findings (worst: important, the arXiv refusal printing the typed URL into a command). Spec: 7 findings (worst: important, the control-character refusal missing U+0085/U+2028/U+2029, and the arXiv sibling). Change risk: 6 findings (worst: three important: numeric-owner scp link not recognised, a TypeError on `https://github.com:/o/r`, the same line-separator gap). The axes agree on two points: the arXiv refusal at `wiki-update.py:1046-1047` and the U+0085/U+2028 gap at `wiki-fetch-repo.py:70` (reported by Spec and Change risk). On the seam's purpose, the lenses found it reaches the old copy's real call, does not alter what the new copy does apart from the blob route, and passes other URLs through, with a Windows-only containment gap at `segs[0:2]` and shadowing of another `sitecustomize` unverified. Acting on the important findings of each axis is advised before the paid re-run. Files read in part: see the file table (changed hunks read in full; context lines partial).

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
