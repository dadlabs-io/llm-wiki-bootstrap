# Review round 3 — triage (orchestrator, 2026-11-27)

Source: `review-report-round-3.md` (Standards 11, Spec 7, Change risk 6; needs-a-human 0). Ledger ids in brackets.
readonly-guard check PASS. Retry 3 of 3: the review after this fix round is the last within the cap.

## Fix round 12 — developer
Behaviour (blocking first):
1. [standards-43, spec-32] The arXiv refusal's printed "Run:" command uses the link rebuilt from the `ARXIV_PAPER`
   match, never the typed `--source`. Test with shell text in the query.
2. [spec-31, risk-16] The fetcher's control-character refusal also covers every character `str.splitlines()` breaks
   on (U+0085, U+2028, U+2029, U+001C-U+001E) and the C1 range U+0080-U+009F. Search the change for the same check
   elsewhere (any URL or path written into a frontmatter or header line) and apply it there too. Tests per character.
3. [risk-14, risk-15] Fail closed instead of one more pattern. Every round so far found a GitHub link form the parser
   missed. The rule becomes: a `--source` or `--source-url` whose host (any scheme, ssh `git@host:` form or
   scheme-less form, any port, trailing dot) is github.com, and which is not one of the known non-repo paths (blob,
   tree, issues, pulls, gist host, orgs, sponsors, the other reserved names `github_repo_url` already knows), but
   that the parser cannot turn into a canonical `https://github.com/<owner>/<name>`, is refused, exit 2, with no
   fetcher command and none of the link's text. Never a traceback. Tests: `git@github.com:1234/tool.git` (an
   all-digit owner is recognised as a repo), `https://github.com:/o/r`, and one unparseable GitHub form refused.
4. [risk-17, risk-18, spec-36] The seam: owner and name must match the GitHub alphabet (no `\`, `:`, `..`) and
   `folder.resolve().parent` must equal the resolved root, else pass through; it answers only the old copy's
   `HEAD/README*` path (so the new copy's blob route is untouched); its imports and class sit under `if _ROOT:`.
   Tests: a backslash or `..` segment is not served; a blob-style `main/docs/x.md` path is not served.
5. [spec-33] `raw_repo`: when a raw has both `repo:` and a repo link in `source_url`, both must name the same repo
   as the link; a mismatch between them is refused. Test.
6. [risk-19] An owner or name made only of dots is refused (no command printed). Test.
Text:
7. [spec-34, standards-48] The fetcher-made rule (the marks, and the same repository as the link) is written once,
   in `skills/wiki-update/fetchers.md`; AGENT.md, wiki-update SKILL.md and wiki-cycle SKILL.md point there instead
   of restating the marks.
8. [spec-35, spec-37, standards-49, standards-50, standards-51] wiki-authoring §3 list gains "already trimmed";
   `_repo_raw.py` comment says "differs"; `_source_identity.py` comment names the schemes it covers; the
   `build_fixture_repos` docstring names the two seam variables; the stale labels in `test_repo_url_stop.py`.

## Declined (noted, not fixed)
- [standards-44, standards-45, standards-46, standards-47, standards-52, standards-53]: refactors and sentinel style
  beyond the change (the host normalisers in `_feeds.py` and `_pdf_match.py` are outside its scope).
