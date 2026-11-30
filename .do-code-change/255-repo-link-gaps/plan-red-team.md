# Red-team — 255-repo-link-gaps (plan.md as committed 31f5f0e)

Run by a fresh `architect` instance with the `strategy-red-team` skill and one `red-team-reviewer`; read-only guard PASS (790 files, HEAD unchanged). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (ranked)

### K1 — No model case for the new refusals (Fix class: choice)
- **Claim:** Testing Decisions: "Named trade-off, no model case ... a model never types a malformed link ... A `tests/skills/PENDING.md` row tells the next full run to look."
- **Fails if:** the README rule applies. `tests/skills/README.md` line 3: "A behavioural change to a skill (or to a script it calls) is installed once its new cases run red then green, on both models. Red then green always; anything more is asked first (Mark, 2026-10-17)". Line 5 exempts only a small change (wording, a clarified flag, a typo). `wiki-update.py` is the script the skill calls; steps 4 and 8 change what it refuses and an exit code; step 18 installs it. requirements.md Decision 10 and Exclusions settle script tests and the `_NEG` paid run only; nothing waives model cases for the new refusals.
- **Evidence to get now:** README lines 3, 5, 20, 43; requirements.md Decisions 6 and 10; no Decisions-needed row for it.
- **Kill criterion:** without Mark's waiver, step 18 cannot install until new cases run red then green.
- **Cheapest test:** ask Mark. Option (a): one `fresh` case for the link gate (a mangled repo link refused with the fetcher command), written by `eval-case-writer`, red then green vs `2044b6b`, about USD 3-4. Option (b): waive for this change, recorded, PENDING.md row as planned.

### K2 — The paid run cannot show anything about `_NEG` (Fix class: choice; one plan error inside)
- **Claim:** step 15 `--red-green 2044b6b`; Decision 6, Mark chose a paid red-green run (about USD 10-15).
- **Fails if:** the run tells nothing new about `_NEG`. The old copy at `2044b6b` goes red because it has no `## Code sanity check` and no repo raw (#244 archive: "Old copy failed for the right reason (filed from the README-only raw ...)"), independent of `_NEG`. On the new copy a wider list can only pass more often; a pass cannot show the list is right. The same three cases already ran red then green against the same ref on both models in #244 (archive `checkpoints.md` ~45-61, 165-182; `verification-result.md` 122-126); since then only `check.py` changes.
- **Plan error inside:** the stated reason for not using `HEAD` ("this change alters nothing in the skill those sessions use") is inaccurate: `wiki-update.py` changes. The accurate reason: these three cases file via a clean `--source-url` plus `--raw-path`, which the new refusals leave alone.
- **Kill criterion:** if the run cannot fail for a `_NEG` reason, it does not buy what Mark chose it for.
- **Cheapest test:** put it to Mark again with the numbers: free replay only (USD 0; it is what tests the list), green-only on the new tree (about half), or the full red-green as planned (USD 12-14).

### K3 — Tidy order leaves repo spellings filed as pages (Fix class: plan error)
- **Claim:** `tidy_github_link` steps 2-4 (scheme repair counting only `/`, then `\` read as `/`, then "a final `.` is kept").
- **Fails if:** a repo link is still filed as a page:
  - `https:\\github.com\o\r` and `https:\github.com/o/r`: the scheme repair counts only `/`; after `\` becomes `/` the link is `https://\github…` / `https:/github.com/o/r`, no host link, returned unchanged, filed as a page.
  - `https://github.com/o/r/.`: the keep-final-dot rule is written for any final `.`; three segments, so `unreadable_github_link` (exactly two) is False: filed as a page. The frozen test (`test_repo_link_forms.py:393-395`) pins only `https://github.com/example/.`.
  - Shown for Mark (follows his "drop dot segments"): `https://github.com/./demo`, refused today by the name rule, becomes `/demo`, an owner page, filed as typed; no test pins it.
- **Fix:** read `\` as `/` in the whole link before the scheme repair; keep a final `.` only when it is the owner or name segment, otherwise drop it (or refuse as unreadable). Add these forms to `test_repo_link_tidy.py`.

### K4 — "Not obvious → refused" only partly met (Fix class: plan error for whitespace and strip; choice for long-path empties)
- **Claim:** `unreadable_github_link` gains two refusals; segment counting stays (refuse only when exactly two remain) — against requirements Decision 4 (a `..`, an empty segment inside the path, whitespace inside the path are refused).
- **Fails if:** `https://github.com/example/demo//x` (three segments once empties are dropped) and `https://github.com/example/demo/x y` (whitespace not directly after the host) are filed as pages.
- **Plan error:** whitespace anywhere in a github.com link's path is refused as unreadable, as the host-then-space case already is. Also one sentence: whether the stripped value is applied to a local path in `wiki-fetch-pdf.py` (`source` is used as given for `os.path.exists`); safe reading: paths are checked but not rewritten.
- **Choice:** interior empty segments in a path of three or more segments: refusing them could refuse a page link that works today; Mark's examples were two-segment forms.

### K5 — Drive and Gmail: the checked value is not the exposed one (Fix class: choice)
- **Claim:** Drive checks `item["url"]` in `save_file_raw`; Gmail checks a candidate's url in `cmd_queue`.
- **Fails if:** the control characters that can reach frontmatter are in values not checked. Drive's `item["url"]` is `drive_link(f["id"])` (`wiki-fetch-drive-folder.py:947-948, 975-981`): built from the Drive id, it cannot hold one, so the check never fires on a real file. What can: `item['file']` (the file name), written as `title:` and `drive_file:` through `json.dumps(..., ensure_ascii=False)` (`:852-853`), which leaves U+2028 and U+0085 raw. Gmail: `title: {q(email['subject'])}` and `author:` in `_raw_for` (`wiki-fetch-gmail.py:739-741`). The entry reader's `splitlines()` (`_entry_checks.py:124`) would add a frontmatter line.
- **Kill criterion:** a Drive or Gmail raw with U+2028 in the file name or subject written with an extra frontmatter line.
- **Options:** (a) leave as is, record the exposure as a follow-up; (b) also check or escape the name and subject at those two writers.

## What holds up
- Gate order; `--source-url` read first so `source_url_decides_the_refused_link_when_source_plus_source_url_are_both_repo_links` (`test_repo_link_forms.py:593`) still names it (`wiki-update.py:994`).
- Exit-code change 1→2 for a nonexistent github-shaped `--source`: disclosed, fits the design page's exit list; frozen local-path tests build files relative to the subprocess cwd, matching `names_existing_file`.
- Control check after the repo and arXiv refusals, before `raw_for_source` and `acquire_source` (`wiki-update.py:1042-1081`).
- YouTube: `td["url"]` is the input URL; the check precedes the 429 fallback.
- Gmail `email`: `cand['url']` is checked and written; the `q()` claim holds.
- The moved class and sentence are the same set; code points close standards-56.
- New tests in new files; no frozen file edited (494 entries over 19 files).
- Callers outside Scope (`wiki-triage.py:372-378`, Drive's call of the PDF fetcher `:856-863`, `wiki-update.py:1061`) read no exit 1 specifically.
- `_NEG` +3 words, "only" out; the must-reject replay pins #244 standards-28.

## Could not assess
- No standing rule found: final `.` kept; query and fragment untouched; strip-before-check; three-or-more-slash scheme not repaired; check after dedup and after the repo/arXiv refusals; Gmail kind `email` only, the Drive entries path, `wiki-transcribe.py` direct runs.
- No standing rule found: `# noqa: E402` as a named floor-guard FAIL. #244's `verification-result.md` 150-158 shows floor-guard flagged extended import lines too, so the four extended lines will be flagged, not "may"; there is no `[tool.ruff]` in `pyproject.toml`, so an import line without the suppression is also an option.
- `canonical_instagram`'s rewrite of the url vs the check on `args.url` (not read).
- Whether a Drive file name reaches the PDF fetcher's `--source` path, and `wiki-triage.py attach-pdfs` (a PDF named with U+2028 would now be refused, a counted failure; not in the caller list).
- A `--source` naming an existing directory passes the gate then fails at `read_text` (exit 1, nothing written): noise.
- `test-freeze.json` not scanned test by test; `check-freeze.py` at verify decides.

VERDICT: KILL-ASSUMPTIONS FOUND — one reviewer run, five ranked kill-assumptions, each attack re-checked against the code by the red-team instance (three added by it); floor-guard not run, test-freeze.json not read entry by entry.
