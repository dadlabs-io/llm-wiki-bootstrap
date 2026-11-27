# Review round 2 — triage (orchestrator, 2026-11-27)

Source: `review-report-round-2.md` (Standards 14, Spec 6, Change risk 7; needs-a-human 0). Ledger ids in brackets.
Mark kept the orchestrator's own ledger edit made during the round (the spec-21 verdict) and the findings were saved.

## Fix round 11 — developer
Behaviour (blocking first):
1. [risk-7] `repo_fetcher_hint` never prints URL text as given: the printed fetcher command is rebuilt from the parsed
   owner and name as `https://github.com/<owner>/<name>` (and the raw path from a path the script made), so no query,
   fragment, `;`, `$`, backtick or newline from the input reaches the command. Test: a `--source-url` with
   `?a=;curl${IFS}x|sh;#` and one with a newline; the printed command holds only the canonical link.
2. [risk-8, risk-13] A repo link written another way (trailing-dot host, `www.`, no scheme, ssh) is stored and keyed as
   the canonical `https://github.com/<owner>/<name>`, so dedup finds it against the plain link; `github.com..` is not a
   repo host. Tests: a trailing-dot entry is found as a duplicate of the plain link; `github.com..` is not a repo link.
3. [risk-9, spec-25] `github_repo_link` also catches `ssh://[git@]github.com/o/r`, `git+ssh://…`, `git+https://…`,
   `//github.com/o/r`, `github.com:443/o/r` and `git://github.com/o/r` on `--source-url`. One test per form.
4. [risk-12] The fetcher refuses (exit 2, nothing written) a `--url` holding a control character, so it never reaches
   the raw's frontmatter. Test.
5. [risk-11] The repo-link rule also checks that the `--raw-path` raw's `repo:`/`source_url` names the same owner/name
   as the link; a fetcher raw of another repo is refused naming both. Test.
Text:
6. [spec-27] `agents/wiki-ingester/AGENT.md:81`, `skills/wiki-update/SKILL.md:25`, `skills/wiki-cycle/SKILL.md:108`,
   `skills/wiki-update/fetchers.md:60`: a repo raw counts when it was made by the repo fetcher (its `type: github-repo`
   with `commit:` and the `## Size summary` heading), not by the type line alone.
7. [standards-35, spec-26, spec-29] docs and docstrings: the count check refuses when the header's count *differs*
   from its list (not "fewer"); the wiki-authoring §3 trim exception list matches the code's; the stale comments the
   finding names.
8. [standards-36] `docs_only_repo_with_a_control_character_path...`: its checks match its name (or the name narrows).
9. [standards-30, standards-38] parse the frontmatter once in `is_github_repo_raw`; one `github_repo_url` call in the hint.
Test seam (Mark, 2026-11-27, "Fix it and re-run"): see `checkpoints.md`. The old copy fetches a bare link's README over
HTTP; a `sitecustomize.py` seam (draft and its free check in the orchestrator's scratchpad, `seam/_fixture_http/` and
`seam_check.py`) answers `https://raw.githubusercontent.com/<fixture owner>/<name>/...` from the sandbox's fixture
folder and passes every other URL through; `build_fixture_repos` adds `PYTHONPATH` (seam folder first, the existing
value kept) and `LLMWIKI_FIXTURE_REPOS` to the env it returns. Test first in `test_wiki_update_fixture_repos.py`:
with `ctx["env"]` a `urlopen` of the seed's raw README URL returns its text; without it, it is not served locally;
a non-fixture URL is not served locally.

## Orchestrator
- [spec-28] plan.md step 2 / Invariants name the control-character rule; step 12 gains the HTTP seam and its done line.

## Back to eval-case-writer — declined for now (suggestions and nits in its files)
- [standards-32, standards-33, standards-34, spec-30]: left open, not blocking; named for a later tidy.

## Declined (noted, not fixed)
- [standards-29, standards-31, standards-40, standards-41, standards-42, standards-37, standards-39, risk-10]: refactors,
  ticket-style comments the prescan does not flag, and reading prose by oid (the clone is the script's own temp copy).
