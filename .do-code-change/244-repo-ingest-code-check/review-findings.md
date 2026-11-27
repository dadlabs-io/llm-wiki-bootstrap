# Review round 4 — 244-repo-ingest-code-check (focused round, the last the retry cap allows)

Fixed point 3eefe7e (resolves); HEAD 290dea5; the fix round is commit 033798a (`git diff 6d5702f 033798a`). Round 3's report and the fix round's instructions (`review-triage-round-3.md`, items 1-8) were the scope. The fix diff is about 520 changed lines in 16 files, one part per axis. Files the fix did not touch are out of the round and nothing new is raised in them. Declined earlier and not raised again: standards-44, 45, 46, 47, 52, 53. The prescan's classes (review ids, round and Q numbers and dates in Python comments, line width) were not raised.

The lenses ran in the foreground by flag and came back as launch notices; their reports were taken from their completion messages. The brief asked for no skipped lens. No lens needed a retry.

## Standards

- [important] `scripts/wiki-fetch-repo.py:215-229` — T6 / G3: the dot-only owner or name refusal was added only to `repo_fetcher_hint` in `wiki-update.py`; the fetcher accepts it.
  Quote: `owner, name = repo_id` then `dest = Path(td) / name`; `GITHUB_REPO_PATH` (`_source_identity.py:52`) accepts `..` and `.`. Fix: apply the same `GITHUB_NAME` test to owner and name in `fetch_repo` (exit 2, no clone) and add a fetcher test beside `owner_or_name_made_only_of_dots_gets_a_refusal_with_no_command`, which covers only the wiki-update route. Read, not run.
- [important] `scripts/_repo_raw.py:60-62` — G2 / S5 / PY3: on a mismatch `raw_repo` returns a diagnostic sentence in a slot typed `str | None` as an owner/name.
  Quote: `return f"{repo} (repo:) and {linked} (source_url)"`. Its callers treat the string as a repo name (`wiki-update.py:959-960` prints it, `:996` compares it). Fix: return the two values as a pair (or None) and build the message at the caller; call `raw_repo` once per raw.
- [suggestion] `scripts/wiki-fetch-repo.py:72` — G16: two members of the class are literal, invisible U+2028 and U+2029 characters (`CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f-\x9f  ]")`); the same literals are in `tests/scripts/test_fetch_repo_code.py` (about lines 620, 637-638, 646). An editor that strips them silently drops the check. Fix: write them as ` ` and ` `.
- [suggestion] `scripts/wiki-update.py:935` and `tests/skills/_fixture_http/sitecustomize.py:24` — S2: the same GitHub-name rule `(?!\.+$)[A-Za-z0-9._-]+` is written twice (`GITHUB_NAME`, `_NAME`); the seam folder path is also written twice (`check.py:148`, `test_wiki_update_fixture_repos.py:266`). Fix: define the name rule beside `NOT_REPO_OWNERS` in `_source_identity.py` and import it, or pin the two seam copies equal by a test (the seam may need to stay standalone: judgement call).
- [suggestion] `scripts/_source_identity.py:96` and `:112` — S2 / G33: `GITHUB_HOST_LINK` repeats the host rule of `GITHUB_ADDRESS_PREFIX` and `github_repo_url:63`; the reserved-owner test is case-blind in `unreadable_github_link` (`segments[0].lower() not in NOT_REPO_OWNERS`) and case-sensitive in `github_repo_url:67`. Fix: one host predicate and one casing rule for the owner test.
- [suggestion] `scripts/wiki-update.py:1001` — G28 / G19: `elif any(unreadable_github_link(u) for u in ((source_url_override, source) if is_url else (source_url_override,))):` carries a named idea inline. Fix: `links = (source_url_override, source) if is_url else (source_url_override,)` first.
- [suggestion] `tests/scripts/test_wiki_update_fixture_repos.py:311-314` — PY9: the "loads nothing" test imports `sitecustomize` by name; if the interpreter already loaded a system `sitecustomize`, `hasattr(...)` is False whatever the seam does. Fix: load the file by path with `importlib.util.spec_from_file_location` and assert its `__file__` is under `SEAM`. Not run.
- [suggestion] `agents/wiki-ingester/AGENT.md:81` — R3: a bare `fetchers.md` does not resolve from an installed agent; `skills/wiki-cycle/SKILL.md:108` names `skills/wiki-update/fetchers.md`. Fix: use the same path.
- [nit] `tests/scripts/test_repo_link_forms.py:314` — PY9: the expected link is computed by a branch (`"https://arxiv.org/pdf/2401.12345" + ("v2" if "v2" in source else "")`). Fix: a literal per source.
- [nit] `skills/wiki-update/SKILL.md:25` — C3: the "Whole repository" fetchers.md link is cited twice in one cell. Fix: cite once.
- [nit] `tests/scripts/test_fetch_repo_code.py:625-632` — R14: the final "no raw" check does not say which character wrote a raw. Fix: check each label's raw inside the loop.

Unverified:
- Whether the fetcher with a dot-only name clones outside its temp folder (read from `Path(td) / name` and git semantics, not run).
- Whether `AGENT.md` has other bare `fetchers.md` references (not searched).
- The Standards brief's diff text and the working tree disagreed on a trailing comment of `CONTROL_CHARS` and on `<U+2028>` placeholders in the tests (my brief's rendering of the literals); the tree was used.

Checks made:
- The prescan classes were not raised in `.py` files; `(task #244)` in changed `.md` lines was judged a link to the issue, not metadata (C1 clear).

Read depth: all changed ranges read; "in part" rows are the changed hunks and their neighbours (see the file table).

| Rule | Verdict | Search |
|---|---|---|
| S1 Mysterious Name | clear | every added name read in context |
| S2 Duplicated Code | found | Grep of `GITHUB_NAME`, `_NAME`, the alphabet and `x00-\x1f` across scripts and tests |
| S3 Feature Envy | clear | `raw_repo`, `unreadable_github_link` read |
| S4 Data Clumps | clear | Grep `"/".join(` |
| S5 Primitive Obsession | found | `raw_repo` return value |
| S6 Repeated Switches | clear | Grep of the prefix regexes |
| S7 Shotgun Surgery | clear | each change local |
| S8 Divergent Change | clear | no new responsibility |
| S9 Speculative Generality | clear | no hook or interface added |
| S10 Message Chains | clear | only `fm.get`, `parts.hostname` |
| S11 Middle Man | clear | none added |
| S12 Refused Bequest | n/a | no subclass |
| G25 Magic numbers | clear | `0x100` named in the docstring |
| F3 Flag Argument | clear | none added |
| R1 Answers and mutates | clear | new functions pure |
| N7 Hidden Side Effect | clear | no writes in new functions |
| C5 Commented-out code | clear | added comments read |
| R26 New code nothing uses | clear | Grep: every new name has a caller |
| C1-C3, R2 | found (C3) | `SKILL.md:25` double link |
| Names N2, N3, N5, N6 | clear | read; R3 found (`AGENT.md:81`) |
| Functions section (S13, G34, S14, G19, G28, G29, R4, G31, G16, S15) | found | G19/G28 `wiki-update.py:1001`; G16 literal U+2028/9 |
| Classes section (S16, G8, G7, G17, G18, G13, S17, S18, R5, R6, G35, G1) | clear | no class added; constants only |
| Error handling (R7-R11, G4) | clear | explicit `elif`, exit 2 kept, nothing silenced |
| Boundary (G3, G33, G26, G2) | found | G3 fetcher dot names; G33 host rule thrice; G2 `raw_repo` |
| Tests (T1, T3, T5, T6, R12-R15, T4) | found (T6, R14) | fetcher neighbour; loop check |
| Python (PY1-PY11) | found (PY3, PY9) | `raw_repo`; seam test; PY4-6 n/a (no async) |

Well built: the link refusal is fail-closed, the arXiv refusal rebuilds its link from the paper id, and the refusal tests assert exact command lines and the absence of the link's text.

## Spec

- [important] `scripts/_source_identity.py:96` and `:108-112` — item 3: the fail-closed rule has bypass forms; a github.com repo link is filed as a page.
  Intent: "Fail closed instead of one more pattern ... a `--source` or `--source-url` whose host (any scheme, ssh `git@host:` form or scheme-less form, any port, trailing dot) is github.com ... is refused". The doubt log for round 12 itself names `https://github.com\o\r` and `https:github.com/o/r` as read by neither function.
  Implemented: `GITHUB_HOST_LINK = re.compile(r"^(?P<scheme>(?:[a-z][a-z0-9+.-]*:)?//)?(?:[^/@\s]*@)?(?:www\.)?github\.com\.?(?=$|[/:?#])", re.I)` and `segments = [s for s in re.split(r"[/:]", rest) if s]`. Hand-traced, not run: `https://github.com\o\r`, `https://github.com o/r`, `https:github.com/o/r`, `https:/github.com/o/r` fail the host match; `https://github.com/./o/r` (3 segments) and `https://github.com/o\r` (1 segment) also return False. Each passes `wiki-update.py:1001-1006`; with a local `--source` the value is written verbatim at `wiki-update.py:788`. The tests at `test_repo_link_forms.py:350-376` pin none of these forms.
  Affected: anyone filing a summary with a repo `--source-url`: no repo raw, the README-only route the change exists to stop.
  Fix: normalise before deciding (read `\` as `/`, whitespace as a break, drop `.` segments, refuse `..` or empty ones under a github.com host) and add one test per form.
- [important] `scripts/wiki-fetch-repo.py:215` and `:228` — item 6 / item 4 sibling: the fetcher accepts dot-only and backslash names.
  Intent: item 6, "An owner or name made only of dots is refused (no command printed)"; `implement-log.md` names "Sibling named, not fixed: `wiki-fetch-repo.py` clones into `Path(td) / name` with name `..`".
  Implemented: `repo_id = github_repo_url(url)` (no alphabet check), `dest = Path(td) / name`; `GITHUB_REPO_PATH` accepts `.`, `..`, `\`. By path arithmetic: `..` gives the non-empty parent of the temp folder (git refuses, exit 3); `.` is the temp folder itself; on Windows `..\..\x` is two levels above it.
  Affected: direct callers; `skills/wiki-triage/SKILL.md:36` sends a repo link to the fetcher straight from a ticket URL, so the hint-only check does not cover it.
  Fix: move `GITHUB_NAME` into `_source_identity.py` and apply it in `fetch_repo` after `github_repo_url` (exit 2, no clone).
- [important] `scripts/wiki-update.py:788` and `:851`, `scripts/wiki-fetch-pdf.py:243` and `:293` — item 2: no control-character check on `--source-url` or on the arXiv PDF path ("Search the change for the same check elsewhere ... and apply it there too").
  Implemented: `final_source_url = source_url_override or source_url` (`wiki-update.py:1104`) is written verbatim at `:788` and in the footer at `:851`. The reader splits on U+2028 (`_entry_checks.py:124` `for line in m.group(1).splitlines():`) while the block match at `:93` uses `\n`, so a `--source-url` holding U+2028 then `title: x` adds a line the writer did not write and can override `title` or `date`. `wiki-fetch-pdf.py:293` writes `source_url: {source_url}` from `--source` as given. The implement log calls this "outside the change, not touched" although `wiki-update.py` is in the diff.
  Affected: entries filed from a non-GitHub `--source-url` (feeds and triage supply these).
  Fix: one shared check on `--source-url` in `add_to_wiki` (exit 2) and the same in `wiki-fetch-pdf.py`. Grep only, not traced: `wiki-fetch-page.py:297`, `wiki-fetch-youtube.py:209`, `wiki-fetch-drive-folder.py:852` also write `source_url:` unchecked.
- [suggestion] `scripts/wiki-update.py:1057-1059` — plan intent for the arXiv `source_url`: the printed command now keeps the PDF link as the raw's `source_url`, which three documents contradict.
  Intent: `skills/wiki-update/fetchers.md:46` "An arXiv `abs` or `html` link is fetched as its PDF and kept as the raw's `source_url`"; `scripts/wiki-fetch-pdf.py:22` "# the PDF; source_url stays abs"; `tests/scripts/test_arxiv_abs.py:9` "keeps the abs link as `source_url`".
  Implemented: `--source {paper}` with `paper` the pdf link. Dedup is safe (see Checks made). The printed sentence "keeps this link as source_url" is accurate for the command it prints.
  Affected: the three documents, and a reader who expects the abs link.
  Fix: rebuild `https://arxiv.org/abs/<id>` from the same `ARXIV_PAPER` match (`wiki-fetch-pdf.py:244` still downloads the PDF), or correct the three documents.

Unverified:
- Whether git on Windows leaves a directory for a backslash name (not run).
- Whether urllib or http.client rejects U+2028 or U+0085 in a page URL before `wiki-update.py:253` writes `source: {source}` into the raw header (not run).
- A README-link route outside the rule: `--source https://raw.githubusercontent.com/o/r/HEAD/README.md` is not a github.com host and is filed as a page; outside the rule as written, for the intent's owner.
- Pre-existing, not changed this round: `NOT_REPO_OWNERS` is short, so `github.com/collections/x`, `/features/x`, `/apps/x` read as repos and are refused with the fetcher command.
- `tests/scripts/test_repo_url_stop.py` was not read by the Spec lens (see file table).

Checks made:
- Point 1 (arXiv printed command). Dedup does not break: `_source_identity.py:31` `ARXIV_ID` matches `abs`, `pdf` and `html`, and `source_key` (lines 154-157) returns `arxiv:<id>` for all three, so `find_existing_by_url` and `raw_for_source` compare equal for an abs link already filed and a raw whose `source_url` is the pdf link. The plan (`plan.md` line 123) asks only that the arXiv refusal and its ordering before reuse stay green; it does not name `source_url`. The defect is the contradiction with three documents (finding 4), a suggestion, not a break of dedup.
- Point 2 (fetcher name). The fetcher itself accepts `..` and `.`: `wiki-fetch-repo.py:215-228` has no alphabet check and `GITHUB_REPO_PATH` accepts them; see the Spec finding 2 and the Change risk finding 1.
- Fail-closed rule, false refusals: the Spec lens traced `/orgs/x`, `/sponsors/x`, `/o/r/blob/...`, `/o/r/pull/5`, `gist.github.com` and `github.com.example.org`: all pass as pages. The new refusals are two-segment github.com paths with an unreadable character, plus `https://github.com/example/demo//` (a trailing double slash), which the Change risk lens found refused although a person means the repo; one suggestion in Change risk. Links that still get past: finding 1 above, and a non-URL or upper-case-scheme `--source` (Change risk finding 2).
- Entry points: `add_to_wiki` is the only caller of `write_curated` and is called only from `main`; `wiki-promote.py:502` only gates the trim; `wiki-fetch-repo.py`, `wiki-list-add.py`, `wiki-dequeue.py` and `wiki-fetch-page.py` take links without either rule (Change risk lens).
- test_repo_url_stop.py: the fix diff changes two check labels there (`the topic and the link` to `the topic and the canonical link`, at the two places shown in the diff); I read both hunks in the diff myself.

| Item | Verdict | Search |
|---|---|---|
| 1 arXiv printed link | found | `wiki-update.py:1055-1059` rebuilds from `paper`; `test_repo_link_forms.py:306-320` uses shell text and a newline |
| 2 control chars | found, gap at siblings | `wiki-fetch-repo.py:72,211,253`; per-character tests `test_fetch_repo_code.py:618-653`; gap: finding 3 |
| 3 fail closed | found, gap | tests cover `git@github.com:1234`, `https://github.com:/o/r`, unparseable forms; gap: finding 1 |
| 4 seam | found | `sitecustomize.py:24-45`; `test_wiki_update_fixture_repos.py:274-305` |
| 5 raw_repo mismatch | found | `_repo_raw.py:49-62`; `wiki-update.py:959-962`; `test_repo_link_forms.py:405-427` |
| 6 dot-only | found in hint, gap in fetcher | `wiki-update.py:935,942`; fetcher: finding 2 |
| 7 fetchers.md rule | found | `fetchers.md:60`; `AGENT.md:82`; `wiki-cycle/SKILL.md:108`; `wiki-update/SKILL.md:25` |
| 8 text | found | `wiki-authoring-best-practices.md:65`; `_repo_raw.py` comment; `_source_identity.py:72-73`; `check.py:116-122`; test labels in the diff |
| P1 arXiv | found, suggestion | finding 4; dedup clear |
| P2 fetcher name | found, gap | finding 2 |
| fail-closed (a) false refusals | clear for pages; `demo//` noted | traced forms above |
| fail-closed (b) bypass | found | finding 1 |

Well built: the seam's containment and 404 path are tested per form, and the printed arXiv and repo commands are rebuilt from the parsed match, not the typed text.

## Change risk

- [important] `scripts/wiki-fetch-repo.py:228` — `dest = Path(td) / name` with `name` taken unchecked from `owner, name = repo_id` (line 220).
  Quote: `dest = Path(td) / name`. `GITHUB_NAME` guards only the hint in `wiki-update.py`. Effect, traced by hand (not run): `.` clones into the fresh temp dir (harmless); `..` makes `dest` the temp dir's non-empty parent, git refuses, exit 3 with an unhelpful message; on Windows `https://github.com/o/..\..\x` escapes the temp dir to `Local\x`. The escape is mostly transient because `src` is built from the same name and no such repo exists, so the clone fails and git removes what it made; it persists through the hidden `--clone-from` flag (`argparse.SUPPRESS`), which accepts any source. Attacker: whoever puts a URL into a queue item, ticket or pasted link a worker feeds to the fetcher (hard remotely), or a local user with `--clone-from` (easy). Fix: `dest = Path(td) / "repo"`, so the URL never reaches a path. Not auth.
- [suggestion] `scripts/wiki-update.py:1001` — the fail-closed gate runs only `if is_url`, and `is_url` is case-sensitive (line 990): a non-URL `--source github.com//o/r` or `HTTPS://github.com//o/r` clears the repo rule (`github_repo_url` needs the full scheme) and this gate. Fix: test `source` unconditionally.
- [suggestion] `scripts/_source_identity.py:112` — `return len(segments) == 2 and ...` refuses a repo link with a trailing double slash (`https://github.com/example/demo//` is refused; `GITHUB_REPO_PATH` at line 52 also rejects it): a false refusal. Fix: allow `/*` before `$` in the path regex.
- [suggestion] `scripts/wiki-update.py:1057-1058` — the printed command uses the rebuilt pdf link and `wiki-fetch-pdf.py:243` sets `source_url = source`, while the usage line at `wiki-fetch-pdf.py:22` says "source_url stays abs". Dedup still works. Fix: correct the usage text, or print the abs link.
- [suggestion] `tests/skills/_fixture_http/sitecustomize.py:33` — `if folder.is_dir() and folder.resolve().parent == root:` has no else, so a missing seed folder falls through to `return super().https_open(req)` (line 45) and goes to the real network, while the docstring says other paths are a 404. Fix: return the 404 when the owner is seed-shaped.

Unverified:
- Git behaviour for `..`, `.` and the backslash path is reasoned, not run.
- What `add_to_wiki` does with a non-URL `--source` before it fails is unchecked.
- `https://user:pw@github.com/o/r` is accepted and `wiki-fetch-repo.py:289` writes the full URL, credentials included, into `source_url:`; that line is unchanged this round.
- The upper-case-scheme arXiv link is not refused (`wiki-update.py:1055`, `is_url` is case-sensitive): pre-existing.

Checks made:
- Q1 (fetcher name): finding 1; nothing removes the `..` path; the fetcher's only guards are the control-character check and `github_repo_url`.
- Q2 (fail-closed): refused: `https://github.com/example/demo//`, `https://github.com//o/r`, `https://github.com/o//r`, `https://github.com/o/r with space`. Passed as a repo link: `features/copilot` (owner not in `NOT_REPO_OWNERS`, pre-existing), `example/demo/`, `?tab=readme`, `.git/`, `HTTPS://`, `GitHub.com`, `:443`, `%2F`. Passed as a page: `//o/r/blob/main/x`. Callers of `github_repo_link`: `_repo_raw.py:58`, `wiki-update.py:941, 992, 994`, `wiki-promote.py:502`; `unreadable_github_link` has one caller; `wiki-fetch-repo.py`, `wiki-list-add.py`, `wiki-dequeue.py`, `wiki-fetch-page.py` skip both rules.
- Q3 (arXiv): nothing breaks; `source_key` maps abs, pdf and html to `arxiv:<id>`; `find_existing_by_url` (`wiki-update.py:629`) and `raw_for_source` (`wiki-update.py:111`) compare by that key.
- Q4 (seam): traversal is closed; `_NAME` excludes separators, colons and dot-only names; only `HEAD/README*` is served, as a regular file inside the seed folder after a `resolve()` check; `README.md::$DATA` and `README..` give a 404 or a missing file; inert unless both variables are set.
- Q5 (`raw_repo`): callers are `wiki-update.py:959, 960, 996`; the composite string holds spaces and a link name never does, so the `!=` checks always refuse; for a fetcher raw whose `source_url` is a non-repo link, `github_repo_link` returns None and the result is unchanged. (The Standards finding on the same function is about its typing, not a bypass.)

Regressions: none found — searched: the history of the 78 removed lines of the four MEDIUM/HIGH files (70 searched, 2 too short), the removed lines of this round (`repo = str(fm.get("repo")...`, `if is_url and not skip_raw_copy and arxiv_pdf_url(source):`, the old `CONTROL_CHARS`) and the FIX-marked lines of 033798a in `wiki-update.py` (982-984).

| Function | Risk | Not covered by a test |
|---|---|---|
| `fetch_repo` name handling | MEDIUM | `..`, `.`, backslash and colon names |
| `unreadable_github_link` | MEDIUM | `demo//`, `https://github.com/o/r:8080`, non-URL `--source` |
| `raw_repo` composite | LOW | a caller using the composite string |
| sitecustomize fall-through | LOW | a missing seed owner |

Well built: the `GITHUB_NAME` guard in the hint, the composite `raw_repo` that can never match a link, and the seam's `_NAME` and `resolve()` checks.

Limits: no shell; no execution. Test bodies, `wiki-promote.py` beyond line 502 and `wiki-fetch-pdf.py` beyond grep were not read.

## File table (triage and read depth)

| File | Risk | Part | Standards | Spec | Change risk |
|---|---|---|---|---|---|
| scripts/wiki-fetch-repo.py | HIGH (external call, a URL into frontmatter) | 1 | in part (changed hunks) | in part (changed hunks) | in full |
| scripts/wiki-update.py | HIGH (routes external fetches, refusal gate) | 1 | in part (changed hunks) | in part (changed hunks) | in part (105-127, 610-640, 930-1014, 1036-1065) |
| scripts/_source_identity.py | MEDIUM (link parsing) | 1 | in full | in full | in full |
| scripts/_repo_raw.py | MEDIUM | 1 | in full | in part (1-91, changed hunks) | in part (1-75) |
| tests/skills/_fixture_http/sitecustomize.py | LOW (network seam, read for traversal) | 1 | in full | in full | in full |
| agents/wiki-ingester/AGENT.md | LOW | 1 | in part (76-85) | in part (72-86) | — |
| framework-docs/wiki-authoring-best-practices.md | LOW | 1 | in part (58-66) | in part (58-66) | — |
| skills/wiki-cycle/SKILL.md | LOW | 1 | in part (108) | in part (100-110) | — |
| skills/wiki-update/SKILL.md | LOW | 1 | in part (25) | in part (22-27, 44-69) | — |
| skills/wiki-update/fetchers.md | LOW | 1 | in part (48-60) | in full | — |
| tests/scripts/test_arxiv_abs.py | LOW | 1 | in part (110-125) | in part (106-127) | — |
| tests/scripts/test_fetch_repo_code.py | LOW | 1 | in part (600-675) | in part (606-697) | — |
| tests/scripts/test_repo_link_forms.py | LOW | 1 | in part (280-458) | in part (280-468) | — |
| tests/scripts/test_repo_url_stop.py | LOW | 1 | in part (the two changed labels) | not read (I read its two changed hunks in the diff) | — |
| tests/scripts/test_wiki_update_fixture_repos.py | LOW | 1 | in part (255-332) | in part (263-335) | — |
| tests/skills/wiki-update/check.py | LOW | 1 | in part (115-150) | in part (113-152) | — |

"In part" for the Standards and Spec lenses are the ranges around the changed hunks, which cover every changed line the lenses reported reading; the one row not read by a lens is `test_repo_url_stop.py` for Spec (a two-label reword).

## needs-a-human

None. No finding sits in auth, authz, tokens or sessions, or a production-data migration. (The fetcher's `..` path escape and the unchecked `--source-url` are input-validation findings, listed on their axes.)

## Summary

Standards: 11 findings (2 important, 6 suggestion, 3 nit). Worst: the fetcher accepts a dot-only owner or name that the hint refuses, and `raw_repo` returns a sentence where an owner/name is typed. Spec: 4 findings (3 important, 1 suggestion). Worst: the fail-closed rule still passes backslash, colon-less-scheme and dot-segment forms, and the control-character check was not applied to `--source-url` or the PDF fetcher, which the fix item named. Change risk: 5 findings (1 important, 4 suggestion). Worst: `Path(td) / name` in the fetcher.

The axes agree on one root cause: the owner/name alphabet check lives only in the `wiki-update.py` hint and not in the fetcher (Standards 1, Spec 2, Change risk 1). The orchestrator's two points: the arXiv pdf link does not break dedup (all arXiv forms key to `arxiv:<id>`), but it changes the stored `source_url` against three documents and a docstring; the fetcher does not refuse `..` or `.`. These findings are worth fixing, but this is the last review the retry cap allows, so a person decides what is fixed and what is carried.

VERDICT: Standards FINDINGS · Spec FINDINGS · Change risk FINDINGS · needs-a-human 0
