# Plan — 244-repo-ingest-code-check

Classification: **vertical slice**. One feature, "a repository is never filed from its README alone", built as increments that each work end to end on a fixture repo: the fetcher puts code in the raw, a bare repo link reaches the fetcher, filing and promotion trim the kept raw, an unsure repo is held for Mark's yes, then the instructions and docs that tell the model all this. It is not a wide refactor: no shared name or interface changes across the code base.

Fixed point: `3eefe7e` (the run's own doc commits since are not code). The `--red-green` ref for step 14 is the last commit before the first implementation commit; step 14 names it.

## Problem Statement

A bare GitHub repo link is fetched as its README alone (`maybe_rewrite_url` in `wiki-update.py`), so entries about a repository's code are written from a README with nothing behind it (the five #237 entries were filed that way and checked later by hand). Mark's rule (#237 Q4): read the README and sanity-check the main code; if unsure, ask. Nothing in the pipeline makes the code part of what is read, quote-checked or kept.

## Solution

Every GitHub repo link goes through `wiki-fetch-repo.py`, whose raw now holds the README, the repo's prose and a capped, fixed-rule set of main code files (about 300 KB), read to the last line, with a size summary. `wiki-update.py --fetch-only` on a bare repo URL stops and prints the fetcher command. The writer's entry gets a `## Code sanity check` section: which files were read, how the main functions work (reading only, nothing run), whether the code backs the README, and the size check. After filing (for a staged entry: after promotion, since the wiki-checker reads the raw first) the kept raw is trimmed to the README, every other doc file the entry names, every file a `>` quote of the entry maps to, any file the writer marks, the URL, the commit and the size summary; every other file becomes one line with a permanent GitHub link at that commit. A writer unsure a repo is legitimate still writes the entry, files it staged with the doubt (`--unsure`), and the promote script holds it until Mark's yes is recorded; an attended session asks him at the end of the run, an unattended cycle lists it in its report's Needs you. A ticket that already holds a README-only raw is re-fetched through the repo fetcher before filing.

## Implementation Decisions

Pinned here because a tier-down implementer would otherwise invent them.

**Raw layout** (`wiki-fetch-repo.py`). The existing header and `## File: <path>` sections stay as they are; `files:` stays the prose count (the live case reads it). Code goes under a new heading, never `## File:`.

```
---
title / source_url / type: github-repo / repo / commit / branch
files: <prose count>          # unchanged meaning
code_files: <count in the raw>
code_kb: <KB of code in the raw>
fetched / ingested_by
---
# owner/name at <commit12>
**Source** … **Commit** … **Files**: n (X KB) · **Code**: m (Y KB)
Files, in the order below:     (the existing prose list)
Code files, in the order below: (one `- \`path\`` per code section)
## Size summary                 (table: extension | files in repo | KB; then left-out list)
## File: README.md  … prose as today …
## Code: <path>                 (body fenced: a fence one backtick longer than the longest backtick run in the file, min 3, tagged with the extension)
```

**Selection rule** (fixed, no judgement at fetch time). Candidates: files whose suffix is in `CODE_SUFFIXES` (`.py .js .mjs .cjs .ts .tsx .jsx .go .rs .java .kt .rb .php .c .h .cc .cpp .hpp .cs .swift .scala .sh .bash .ps1 .lua .ex .exs .clj .sql .r .jl .zig .dart`) or root-level manifest names (`MANIFESTS`, compared lower-case: `package.json pyproject.toml setup.py setup.cfg cargo.toml go.mod pom.xml build.gradle build.gradle.kts gemfile composer.json makefile dockerfile requirements.txt`), outside `SKIP_DIRS` and locale folders (tests stay out, as for prose), not minified or generated (`.min.`, `.d.ts`, `_pb2.`, `.map`, `.lock` in the name). Order by `(tier, -size, path.lower())`: tier 0 root manifests; tier 1 entry-point names (`main __main__ index app cli server cmd` as the file stem) at depth 2 or less; tier 2 other files at depth 2 or less; tier 3 deeper. Walk that order, take a file if `used + size <= cap`, otherwise leave it out and keep walking (a smaller file later may fit). Whole files only: never truncated. A file that is not strict UTF-8 or holds a NUL byte is left out as `binary`. Cap: `--max-code-kb` (default 300, KB of 1024 bytes; `0` = no cap), separate from `--max-kb` (prose, 1500, exit 4). A code file left out never fails the fetch.

**Size summary**: per extension, count and KB of every candidate in the repo (taken or not); then the left-out list, `path · KB · over cap | binary`, the 100 largest, then `…and N more (X KB)`. A repo with no code candidates says `No code files were found: the repository holds only documents.` A repo with no README says `No README in this repository.` Exit 2 only when there is no prose and no code.

**Loop arithmetic** (no timing run): one `git ls-tree -r -l HEAD` gives every path and size (a repo of 50,000 files is one call and one sort); the selected code files are read through one `git cat-file --batch` process, bounded by the cap in bytes, never one `git show` per candidate. Prose keeps its present reads.

**Raw section split** (used by the trim): sections are found by walking the header's two file lists in order and locating each exact heading (`## File: <path>` or `## Code: <path>`) after the previous one; never by scanning for `## ` lines, since a README may hold a line that looks like a heading.

**Trim keep rule** (`trim_repo_raw(raw, entry_text, keep)` in new `scripts/_repo_raw.py`). A section is kept when: it is the root README; or it is a `## File:` section whose full relative path appears in the entry text (names it); or any `>` quote piece of the entry (the check's own pieces, via `quote_pieces`) is found in it, doc or code (see Decision C); or its path is in `keep` (the writer's `--keep-raw-file` marks). Every other section is removed and one line is written under a final `## Not kept (permanent links at <commit12>)`: `- <path> — https://github.com/<owner>/<name>/blob/<commit>/<path quoted with urllib.parse.quote(safe="/")> (<KB> KB)`. The frontmatter, header and size summary are kept; frontmatter gains `trimmed: <now_stamp()>` and `kept_files: <n>`. A raw with no `type: github-repo`, one already `trimmed:`, or one that another entry (filed or staged) cites is left alone and the reason printed. Writes through `atomic_write_text`.

**Where it runs.** Direct filing: `wiki-update.py`, right after `write_curated` succeeds. Staged: `wiki-promote.py`, inside `promote_entry` after the entry is moved, from the entry's text and the sidecar's `keep_raw_files`; a trim failure there is a warning and never undoes the promotion. A staged entry's raw is untouched until promotion (the checker reads it first). `reject_entry` leaves the raw whole (see Risks).

**Unsure hold.** `wiki-update.py --unsure "<what I saw>"`: file staged whatever the notebook's promote setting says (`--direct` with it is a parser error), reason required, written to the sidecar as `"unsure": {"reason": "<text>", "yes_at": null}`. `wiki-promote.py`: `_load_sidecar` returns the problem `repo legitimacy unsure: <reason>; ask the user, then wiki-promote.py --topic <t> --unsure-yes <slug>` while `yes_at` is null, the same way the uncorrected checker `fix` verdict is held; `--unsure-yes <slug>` writes `yes_at` and promotes nothing (the checker-corrected pattern); `--review` shows an `Unsure:` line and the user's P there counts as the yes; `--check` prints `NOTE unsure: <slug>: <reason>` and does not count it as a problem. The held row reaches `promote.json` through `write_step_files` with the reason as its text, so the cycle report reads it with no new mechanism.

**Existing helpers used**: `atomic_write_text` (`_atomic_io`), `split_frontmatter`, `check_quotes`' pieces (`_entry_checks`), `citing_entries` (`_raw_dedup`), `now_stamp` (`_wiki_config`), `arxiv_pdf_url`'s refusal pattern (`wiki-update.py`, `test_arxiv_abs.py`), the checker hold in `_load_sidecar` and `checker-corrected`.

**The report mechanism is the existing one**: `/wiki-cycle` Step 8 and `/wiki-report`'s `⚠️ Needs you`, from `promote.json` and the staged list (the line next to "held by the checker"). `left-undone` (`_run_state.py`) is not changed.

## Testing Decisions

Seams, confirmed at plan confirmation:
- Fetcher raw: `tests/scripts/test_fetch_repo.py` on a local git repo (`--clone-from`), as today.
- Bare-URL stop: a new script test on the `test_arxiv_abs.py` pattern.
- The trim: a new pure-function test on raw text (`tests/scripts/test_repo_raw.py`), plus a wiring test that runs a direct filing and a promotion on a scratch notebook.
- The unsure hold: a new script test on `wiki-promote.py`'s CLI.
- Model behaviour: cases written by `eval-case-writer`, run red then green. Repos in the cases are built locally and reached through git's `url.<local path>.insteadOf https://github.com/<owner>/<name>.git`. `run_skill_test.py` (line 320-322) merges `ctx["env"]` (from the suite's `setup()`) and `case["env"]` (static, only `{notebook}` is substituted) into the `claude -p` session's environment, and `wiki-update/check.py`'s `setup()` already copies seed folders from `fixtures/` into the sandbox. A git repo cannot be a static seed file (it needs `git init` and a commit), and the writer returns cases, `check()` branches and seed files, not a change to `setup()`: so step 12 is a small test-infrastructure step, written by the editing session, that turns each seed folder under `fixtures/repos/<owner>__<name>/` into a local git repo in the sandbox and adds the `GIT_CONFIG_*` mapping to `ctx["env"]`. The writer then supplies only seed folders and case entries. No live repo but the existing humanlayer case.
- Suite formats: (a), (b), (c), (d-inline) and (e) are `wiki-update` suite cases (kinds as the writer chooses, `cases.json` plus `check.py` branches). (b) is an inline hand-over of a README-only raw (the "raw already saved" row of the skill's table). (d-report), the unattended report line, is a `wiki-cycle` suite case (Decision B).
- Mutation: on demand; a hand pass on the changed script lines after the last green (step 15), in the pattern of `.do-code-change/archive/2026-11-20-243-framework-docs-master/hand-mutation.py.txt`.
- Instruction edits (skills, agent) ride with the step whose script they describe (steps 3, 7, 9), so no increment is scripts without the words that use them; their proof is step 14's cases (model behaviour), and a stale-phrase grep for the rest (step 10).

manual: step 10 — each stale phrase ("README alone", "never fetched again", the ingester's "beyond the README" read, triage's bare-link capture) found by grep before and absent after, the greps pasted in `implement-log.md`; the wording read against steps 3, 7 and 9's tests
manual: step 11 — each doc line read against the code it describes (usage pages, `INSTALL-INVENTORY.md`, the changelog entry, the notebook page), the greps pasted in `implement-log.md`
manual: step 15 — `hand-mutation-result.json`: every mutant killed, or each survivor explained in `implement-log.md`
manual: step 16 — `--mode status` output saying installed and current, global toolset included, pasted in `implement-log.md`

## Out of Scope

- The five README-only entries already filed and any older README-only repo entry in any wiki: not re-ingested or re-checked (#237 Q4 checked the five).
- The frontmatter spec, the tier rubric, how a repo is tiered, the wiki-checker's scope (#202), the read guard, the dedup rules, `--revises`.
- Any source that is not a bare GitHub repo URL: blob and gist links, `/tree/`, `/issues/` and other sub-URLs, pages, PDFs, video, X, Instagram.
- Running, installing or building a downloaded repo (reading only).
- New network access for the worker.
- `scripts/wiki-list-process.py`: a bare repo URL is now refused there by `wiki-update.py`; nothing else in it changes (it already cannot pass the gate).
- `agents/wiki-ingester/evals/wiki-ingester.jsonl`: its `github-repo-depth` case still says "beyond the README-rewrite default". Cases are the writer's, not the editing session's: it goes to `eval-case-writer` (`legacy-review`) in a follow-up.
- `~/.claude/agents/wiki-ingester-reading-list.json`: does not mention repos; unchanged.
- A mechanical refusal to file from a README-only raw (a sturdier version of Decision 5): not asked for; Decision 5 is the instruction plus case (b). Named under Risks.
- Retrofits of other wikis (card #248).
- The wiki-fetch-repo component page in the notebook: `status: superseded` history (`superseded_by` the ingesting architecture page), never rewritten.

## Scope

- scripts/wiki-fetch-repo.py
- scripts/wiki-update.py
- scripts/wiki-promote.py
- scripts/_source_identity.py
- scripts/_entry_checks.py
- scripts/_repo_raw.py
- scripts/_install_tooling.py
- tests/scripts/
- tests/skills/wiki-update/
- tests/skills/wiki-cycle/
- tests/skills/PENDING.md
- skills/wiki-update/
- skills/wiki-promote/
- skills/wiki-triage/
- skills/wiki-cycle/
- skills/wiki-report/
- agents/wiki-ingester/AGENT.md
- agents/wiki-ingester/wiki-seed/
- wiki-seed/
- INSTALL-INVENTORY.md
- CHANGELOG.md
- framework-docs/wiki-authoring-best-practices.md (only if Decision D is yes)
- .do-code-change/244-repo-ingest-code-check/

Outside the repository, so the scope guard cannot see it: the llm-wiki-bootstrap notebook's `wiki/project/architecture/20-ingesting-a-source.md` (lines 74-75, 85, 156-163, 321, which describe the README-only path), committed in project-notebooks by path (step 12). The global toolset's docs are refreshed by step 16 and committed there by path (`notebooks/global-toolset`).

## Invariants

- `test_fetch_repo.py`: the one frozen test file that is meant to change. The assertion that `src/app.py` is left out (`test_fetch_repo.py:37, 82-86`) becomes "`src/app.py` is in, under `## Code:`"; every other check (README first, the reserved-name repo `CON`/`AUX`, the locale and fixture folders, `node_modules`, exit 4 on `--max-kb 0.1`, exit 2 on a non-repo URL, `files:` and `commit:`) stays as written and green. The freeze layer records the change as "unfrozen with a reason: Decision 11, code is now captured".
- Prose cap, exit 2 (not a repo URL, unknown notebook), exit 3 (clone failure), exit 4 (over `--max-kb`) and the existing flags keep their meaning: `test_fetch_repo.py` (exit 3 gains a check in step 2).
- Blob and gist links still rewrite to their raw file, and `/tree/`, `/issues/` and `github.com/orgs/...` are still fetched as pages: step 3's `Failures:` write the test (none covers it today).
- The arXiv refusal and its ordering before reuse: `test_arxiv_abs.py` stays green.
- The partial-raw refusal (`completeness`): `test_completeness.py` stays green.
- Dedup, reuse of an earlier raw for non-repo URLs, `--revises`: `test_dedup_content.py`, `test_fetch_only_reuse.py` stay green.
- The quote check's words and warnings: `test_quote_check.py` stays green unchanged (it pins step 4's extraction).
- Promotion's holds (no sidecar, bad JSON, no folder, uncorrected checker `fix`) and the notebook's `confirm_before_promote` for every entry that is not `unsure`: `test_checker_hold.py`, `test_promote_setting.py` stay green.
- A staged entry's raw is byte-identical until promotion (the wiki-checker reads it first): pinned by step 7's test.
- The install manifest names every shared helper that ships: `test_install_manifest.py` stays green with `_repo_raw.py` registered.
- The existing live case `repo-whole-github-live-staged` passes on the new copy, both models (step 14).
- Workers still never run git writes, curl, wget or gh: unchanged guard (`tests/hooks/test_agent_guard.py` stays green).

## Decisions needed

A. **Case (e) cannot go red.** A page, a PDF and a blob link behave the same on the old copy, so `--red-green` would fail the run on a correct change. Your Decision 11 says each case runs red then green.
 - Recommended: run (e) green only, as a regression guard beside the live humanlayer case (2 sessions each, not 4). Risk: none; it proves nothing about the change, only that the old behaviour is unchanged.
 - Alternative: drop (e). Risk: nothing then guards non-repo sources.
 - [ ] yes, (e) green only   [ ] drop (e)

B. **(d)'s "an automatic run lists it in its report" needs a `wiki-cycle` case.** The inline half of (d) (saved staged with the doubt, Mark asked at the end) is a `wiki-update` case. The report half only happens in a cycle.
 - Recommended: add one `wiki-cycle` case for it (red then green, both models). Cost about $11-20 (step 14). Honours your Decision 11 as worded.
 - Alternative: no cycle case; the hold is proven by step 9's script tests and the report wording by a read (`manual: step 11`). Risk: a cycle session that ignores the wording is not caught.
 - [ ] yes, add the cycle case   [ ] no, script tests and a read

C. **Quoted code and the trim (a small extension of Decision 1).** `--regate` and the lint both re-check every `>` quote against `raw_path` (`wiki-lint-mechanical.py` calls `check_entry_body` with the raw's text). If the trim removed a code file the entry quotes, every later regate and lint would warn "not found".
 - Recommended: a file any `>` quote maps to stays in the kept raw, code included (the keep rule above). Risk: a quoted 100 KB file stays whole.
 - Alternative: the writer never `>`-quotes code (paraphrase only), and the keep rule is exactly your wording. Risk: a quote of code that slips through shows as "not found" in the lint for good.
 - [ ] keep quoted files   [ ] writer never quotes code

D. **The trim contradicts `framework-docs/wiki-authoring-best-practices.md:63`**: "The `raw/` directory is a write-ahead log. Never rewrite a raw source." Your Decision 1 rewrites a repo raw after filing, and this run's Exclusions forbid framework-doc edits.
 - Recommended: amend that one sentence with an exception for a repo raw trimmed after filing (framework-version bump, refreshed to the toolset by `--phase docs`). Risk: a framework-contract doc changes.
 - Alternative: ship the contradiction knowingly and leave the doc. Risk: the doc says "never" while the pipeline does it.
 - [ ] amend the sentence   [ ] leave the doc

E. **A shared helper in `_entry_checks.py`.** The trim needs the quote check's pieces (which text each `>` quote asks for). They are the loop inside `check_quotes`.
 - Recommended: extract `quote_pieces(body)` (new function, searched for: `check_quotes`, `_blockquotes`, `_QUOTED_SPAN_RE`, `_ELLIPSIS_RE`; one user) and have `check_quotes` call it (step 4). Risk: it is a script many skills call and not a purely additive change, so `tests/skills/README.md` recommends a full wiki-update suite (about $45) on your yes; `test_quote_check.py` pins the behaviour, so I recommend no full suite.
 - Alternative: import the private helpers into `_repo_raw.py` and repeat the ~10-line loop. Risk: a look-alike of the check that can drift from it.
 - [ ] extract, no full suite   [ ] extract, run the full suite   [ ] repeat the loop

## Steps

Every step ends with a stakes line. Steps 4 and 5 onward say what blocks them.

1. **The fetcher puts main code in the raw.** `wiki-fetch-repo.py` gains `--max-code-kb` and writes the selected files under `## Code: <path>` by the rule above — done when `tests/scripts/test_fetch_repo.py` passes with its fixture repo extended with `src/app.py`, a larger `src/big.py`, a root `package.json`, a minified `dist/x.min.js`, a binary `assets/blob.py` (NUL bytes) and `tests/test_app.py`.
   - Expected: default run → exit 0; `src/app.py` and `package.json` each under `## Code:` with their text, fenced; the manifest comes first, then entry-point names, then the rest by size; `files:` still counts prose only; `code_files:` and `code_kb:` are in the header; `--max-code-kb 0.1` → exit 0, nothing over the cap taken, taken files are whole (the last line of each file is present), and a later smaller file that fits is still taken.
   - Failures: the minified file, the NUL-bytes file and `tests/test_app.py` are not under `## Code:`; `--max-kb 0.1` still exits 4 and writes nothing new (prose cap unchanged); a code file left out never makes the fetch fail.
   - Invariant: the other 22 checks of the file pass as written (see Invariants).
   uses: `prose_files`, `SKIP_DIRS`, `git()`; new functions `select_code`, `read_blobs`, searched for: `code_files`, `ls-tree -l`, `cat-file`, found none.
   Trivial stakes: no

2. **The raw says what it holds and what it left out.** Size summary table, left-out list, the no-code and no-README lines, and the exit rule — done when `tests/scripts/test_fetch_repo.py` passes with three more fixture repos (docs only; code and docs but no README; neither) and a clone-failure run.
   - Expected: `## Size summary` lists per extension the files and KB of every candidate, taken or not; the left-out list shows path, KB and `over cap` or `binary`, capped at the 100 largest then `…and N more (X KB)`; a docs-only repo exits 0 with `No code files were found: the repository holds only documents.`; a repo with code and docs but no README exits 0 with `No README in this repository.` and every prose file and the code in the raw.
   - Failures: a repo with no prose and no code → exit 2, `ERROR` on stderr, no raw written; `--clone-from` a path that is not a repo → exit 3, no raw written; a code file at the exact cap is taken, one byte over is left out and listed.
   Trivial stakes: no

3. **A bare repo link no longer fetches README-only.** A shared `github_repo_url(url)` in `_source_identity.py` (next to `arxiv_pdf_url`); `wiki-update.py` stops a bare repo URL for `--fetch-only` and for a plain `--source` before any reuse or fetch, exit 2, printing the `wiki-fetch-repo.py` command with the topic filled in; the bare-repo branch of `maybe_rewrite_url` is deleted — done when a new `tests/scripts/test_repo_url_stop.py` (the `test_arxiv_abs.py` pattern) and `tests/scripts/test_source_identity.py` pass.
   - Expected: `--fetch-only https://github.com/o/r` → exit 2, the fetcher command on stderr, nothing written under `raw/`; `https://github.com/o/r.git`, `https://www.github.com/o/r?tab=readme` and `https://github.com/o/r/` the same; blob and gist URLs still rewrite to their raw file (new test); `/tree/main`, `/issues/1`, `github.com/orgs/x` and a non-GitHub URL are fetched as pages exactly as before.
   - Failures: an earlier README-only raw for the same source sits in `raw/` → the stop still happens, it is not printed as `Reused:`, nothing is written or reused (the stop sits where the arXiv refusal sits, before `raw_for_source`); `--source <bare repo URL>` without `--fetch-only` → the same refusal and no entry written; a local `--source` file with `--source-url <bare repo URL>` and `--raw-path` is not refused.
   - Invariant: the arXiv refusal and `test_fetch_only_reuse.py` unchanged and green.
   Instruction text in this step: `skills/wiki-update/SKILL.md` step 1's repo line and the "raw already saved" row (a README of a GitHub repo with no `type: github-repo` is re-fetched with the fetcher before filing, the exception to "never fetched again"), and `fetchers.md`'s table rows and "Whole repository" (the one place for the repo rules: code under `## Code:`, reading only and never running it, no README, no code); proven by step 14's cases (a), (b) and (c).
   uses: new function `github_repo_url`, searched for: `GITHUB_REPO_RE`, `REPO_URL_RE`, `NOT_REPOS`, found two look-alikes. **Migrate** (same step, own done line): `wiki-fetch-repo.py` drops its `REPO_URL_RE`/`NOT_REPOS` and calls the helper, done when `test_fetch_repo.py`'s `.git`-less, non-repo-URL (exit 2) and reserved-name checks still pass; `wiki-update.py`'s `GITHUB_REPO_RE` goes the same way.
   Trivial stakes: no

4. **The quote check's pieces are one shared function** (Decision E; skipped if the answer is "repeat the loop"). `quote_pieces(body)` in `_entry_checks.py` yields the normalised key of each quoted piece; `check_quotes` calls it — done when `tests/scripts/test_quote_check.py` passes unchanged and a new check on `quote_pieces` returns the same keys the check searches for (a quote with `...` pieces, a quoted span, an unquoted `>` line with a ` — attribution`).
   - Failures: a body with no `>` lines → no pieces; a block shorter than `QUOTE_MIN_TOKENS` words → skipped, as in the check.
   uses: `check_quotes`' own loop (moved, not copied).
   Trivial stakes: no

5. **The trim keeps what the entry rests on and links the rest** (blocked by 1, 2, 4). `trim_repo_raw` in new `scripts/_repo_raw.py`, registered in `SHARED_HELPER_SCRIPTS` — done when a new `tests/scripts/test_repo_raw.py` and `test_install_manifest.py` pass.
   - Expected: on a raw made by step 1 (README, `docs/guide.md`, `docs/other.md`, `CHANGELOG.md`, `src/app.py`, `src/big.py`) and an entry that names `docs/guide.md`, `>`-quotes a line of `src/app.py` and is given `keep=["CHANGELOG.md"]`: the result holds the README, `docs/guide.md`, `src/app.py` and `CHANGELOG.md` sections whole; `docs/other.md` and `src/big.py` are gone and each is one `- path — https://github.com/<owner>/<name>/blob/<commit>/<path> (<KB> KB)` line under `## Not kept`; header, size summary, URL and commit are byte-identical; `trimmed:` and `kept_files:` are in the frontmatter; a path with a space is URL-quoted in its link; a README that itself contains a `## File: x` line is not split by it.
   - Expected (no README): a raw from a repo with no README (step 2's fixture) and an entry quoting `docs/guide.md` → the kept raw holds `docs/guide.md` and the header's `No README in this repository.` line, every other section one link line. Expected (docs only): a raw from a docs-only repo → the README and the doc files the entry names or quotes are kept, the rest linked, the size summary's `No code files were found…` line intact (Decisions 8 and 9).
   - Failures: a raw with no `type: github-repo` → untouched, reason printed; a second call → untouched (already `trimmed:`); another entry cites the same raw → untouched, reason printed; `keep` names a path that is not a section of the raw → `ValueError`, nothing written; an entry that names a code file's path but does not quote it → that code file is not kept.
   uses: `atomic_write_text`, `split_frontmatter`, `quote_pieces`, `citing_entries`, `now_stamp`.
   Trivial stakes: no

6. **A direct filing trims its repo raw** (blocked by 5). `wiki-update.py` calls the trim after `write_curated`; `--keep-raw-file <path>` (repeatable) marks files to keep; for a staged filing the marks go into the sidecar as `keep_raw_files` — done when `tests/scripts/test_repo_trim_wiring.py` (direct and staged-filing parts) passes on a scratch notebook.
   - Expected: `--direct` filing of an entry from a step-1 raw leaves the raw trimmed and prints `raw trimmed: kept N files, M linked`; a staged filing leaves the raw byte-identical and the sidecar holding `keep_raw_files`.
   - Failures: `--keep-raw-file nope.py` (not a section of the raw) → exit 1 `Refusing to file`, no entry, raw untouched (checked before anything is written); `--keep-raw-file ../../x` → the same; a `--direct` filing of a non-repo raw → no trim, no change to its output.
   Trivial stakes: no

7. **A promotion trims the raw the entry was staged from** (blocked by 5, 6). `promote_entry` in `wiki-promote.py` trims after the move, using the entry's text and the sidecar's `keep_raw_files` — done when the staged-promotion part of `test_repo_trim_wiring.py` passes.
   - Expected: stage, then `--auto --slug`: the raw is whole before and trimmed after; the kept files are the ones the entry quotes or names plus the sidecar's marks.
   - Failures: the trim raises (raw missing, unreadable) → a warning printed, the entry is still promoted, exit code unchanged; `--dry-run` → no trim; a rejected entry (`--reject-all`) → raw untouched.
   - Invariant: `test_promote_setting.py` and `test_checker_hold.py` unchanged and green.
   Instruction text in this step: `skills/wiki-update/SKILL.md` step 4's repo entry (the `## Code sanity check` section with its four parts: files read, how the main functions work from the code in the raw, whether the code backs the README with claims stronger than the code stated as our reading, the size summary), step 2's note that a repo raw has `## Code:` sections read to the last line, and `--keep-raw-file` / what the trim keeps in `fetchers.md`; proven by step 14's case (a).
   Trivial stakes: no

8. **`--unsure` stages an entry with the doubt** (`wiki-update.py`) — done when the first half of a new `tests/scripts/test_unsure_hold.py` passes.
   - Expected: `--unsure "<what I saw>"` with neither `--staged` nor `--direct` on a notebook whose `confirm_before_promote` is false → the entry is staged, `promote_mode=staged (--unsure: held for the user's yes)` is printed, the sidecar holds `"unsure": {"reason": …, "yes_at": null}`.
   - Failures: `--unsure ""` or whitespace → exit 2, nothing written; `--unsure` with `--direct` → parser error; `--unsure` with `--fetch-only` → parser error; nothing is filed to `wiki/` in any of them.
   Trivial stakes: no

9. **The promote script holds an unsure entry until Mark's yes is recorded** (blocked by 8) — done when the second half of `test_unsure_hold.py` passes.
   - Expected: `--auto --slug <s>` on an unsure entry with `yes_at` null → `HELD … repo legitimacy unsure: <reason>`, exit 4, entry still in `_inbox/proposed/`, a held row in `promote.json` with the reason; `--unsure-yes <s>` writes `yes_at`, moves nothing and exits 0 without entering the default `--review` prompt (no `input()` read, so the test's closed stdin does not hit EOF); then `--auto --slug <s>` promotes it; `--review` prints `Unsure: <reason>` and a P there promotes with no `--unsure-yes`; `--check` prints `NOTE unsure: <s>: <reason>` and exits 0 when that is the only finding.
   - Failures: `--unsure-yes` for a slug that is not staged or has no `unsure` → exit 2, nothing written; `--auto` with no `--slug` and a staged unsure entry → the entry is held, the others promote; `confirm_before_promote: false` does not release it.
   - Invariant: an entry with no `unsure` promotes exactly as before (`test_promote_setting.py`).
   Instruction text in steps 8 and 9: `skills/wiki-update/SKILL.md`'s staged-mode question (an unsure repo: "<doubt>. Promote anyway? (yes / no)", `--unsure-yes` only after the yes; the entry's Code sanity check section states the doubt) and its "when to use `--unsure`" line (a repo it cannot settle is still written and staged, never failed); `skills/wiki-promote/SKILL.md`'s "release a held entry" list (the unsure hold and `--unsure-yes`); proven by step 14's case (d).
   uses: the `_load_sidecar` checker hold, `now_stamp`.
   Trivial stakes: no

10. **The worker, triage and cycle instructions say it** (blocked by 3, 7, 9). `agents/wiki-ingester/AGENT.md` (the GitHub-repo depth mandate becomes "run the fetcher; the raw is the read; no cloning for deep reads", the `raw_path` exception, `--unsure`, the receipt's `Unsure repo:` note and the superseded README raw under Raws to delete); `skills/wiki-triage/SKILL.md` steps 4 and 5 and `at-volume.md` (a bare repo link is captured with `wiki-fetch-repo.py`); `skills/wiki-cycle/SKILL.md` (Step 2's "never fetched again" exception, Step 2.5's `unsure:` notes, Step 5.5 and Step 8: unsure entries held and listed; an attended session asks Mark after the report, a run with `--no-confirm-discovery` on its Cycle line only lists them); `skills/wiki-report/SKILL.md`'s Needs you line beside "held by the checker" — done as `manual: step 10` above (the stale-phrase greps); the model-side proof of the ingester's rules is not in the suite (there is no `wiki-ingester` suite), which Risks names.
   Trivial stakes: no

11. **Docs** (blocked by 10). The usage pages (`skills/wiki-update`, `wiki-promote`, `wiki-triage`, `wiki-cycle`, `wiki-report` and the ingester's `wiki-seed/`), `INSTALL-INVENTORY.md` (the `wiki-fetch-repo.py`, `wiki-update.py`, `wiki-promote.py` rows), `CHANGELOG.md`, a row in `tests/skills/PENDING.md` for the wording changes of the skills that get no run of their own, and the notebook's `project/architecture/20-ingesting-a-source.md` (this step touches the notebook, outside the repo); and, only if Decision D is yes, the one sentence in `framework-docs/wiki-authoring-best-practices.md` with its framework-version bump, then `uv run python scripts/new-wiki.py --phase docs --check` — done as `manual: step 11` above.
   Trivial stakes: yes — documentation only; no behaviour a test could catch

12. **Test infrastructure: seed folders become local git repos, redirected from GitHub** (written by the editing session; it is `setup()`, not a case). In `tests/skills/wiki-update/check.py`'s `setup()`: each seed folder `fixtures/repos/<owner>__<name>/` is copied into the sandbox, made a git repo (`git init`, one commit, user name and email set on the command line), and `ctx["env"]` gains `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<i>=url.<sandbox path>.insteadOf` and `GIT_CONFIG_VALUE_<i>=https://github.com/<owner>/<name>.git` for each; a seed folder with no `README*` and no code is still a repo; one tiny example seed folder ships with the step — done when a free script check passes: `wiki-fetch-repo.py --topic <sandbox notebook> --url https://github.com/<owner>/<name>` run in a subprocess with `{**os.environ, **ctx["env"]}` (the same merge `run_skill_test.py` makes for the session) and no `--clone-from` clones the local fixture and writes a raw holding its README and `## Code:` sections; the same run without the `ctx["env"]` mapping fails to clone (exit 3), proving the mapping is what redirects.
   - Failures: a seed folder named without `__` → `setup()` raises, naming it; an `<owner>__<name>` that already exists in the sandbox → raises, never overwritten.
   Trivial stakes: no

13. **The cases are written by `eval-case-writer`** (blocked by 12; nobody who edits the skill reads them). One spawn per mode, briefed with the requirement only: Mark's line from #237 Q4 and Decisions 1, 3-10 of `requirements.md` verbatim (never the skill, the scripts, this plan or the diff), the format "llm-wiki's test suite in the folder `tests/skills/wiki-update/`", the fixture seam (a seed folder `fixtures/repos/<owner>__<name>/` becomes a local repo that `https://github.com/<owner>/<name>` resolves to; the writer returns the seed folders and the case entries, never a change to `setup()`), and the cases: (a) a bare repo link whose README claims more than its code does → filed from the code too, the gap stated; (b) a ticket's README-only raw → re-fetched, not filed as it stands; (c) a docs-only repo → filed "no code to check", not refused; (d) an unsure repo → saved staged with the doubt, Mark asked at the end (inline), and, if Decision B is yes, the unattended cycle's report lists it under Needs you; (e) a page, a PDF and a blob link unchanged, written as green only (Decision A). Saved unchanged, `"author": "eval-case-writer"` — done when this check prints OK: `uv run python -c "import json,sys; ids=sys.argv[1].split(','); d=json.load(open('tests/skills/wiki-update/cases.json',encoding='utf-8'))['cases']; m={c['id']:c for c in d}; assert all(i in m and m[i]['author']=='eval-case-writer' for i in ids), ids; print('OK')" <the new ids, comma-separated>`, and `uv run python tests/scripts/test_skill_runner.py` still passes.
   - Failures: a writer question or a brief it refuses (as 246's `Mode: new`) goes to Mark, never answered by the editing session from the skill's text.
   Trivial stakes: no

14. **Red then green on the model cases — waits for Mark's go, spends money** (blocked by 10, 11, 13). Only after he says go to this run and its cost, each run reported to him per case per model. The ref is the last commit before the first implementation commit.
   - `uv run python tests/skills/run_skill_test.py wiki-update --cases <a>,<b>,<c>,<d> --red-green <ref>` → every case red then green on both models, the old copy failing for the right reason (no code section, README-only filing, a refusal of the docs-only repo, no unsure staging).
   - `uv run python tests/skills/run_skill_test.py wiki-update --cases <e>,repo-whole-github-live-staged` (the runner's default is both models) → green on both (no `--red-green`: (e) and the live case pass on the old copy too).
   - If Decision B is yes: the `wiki-cycle` case with `--red-green <ref>`.
   - Failures: a case that passes on the old copy goes back to the writer as `replay` with the old run's reply, never counted as proof; the run's exit code is read, not the report's wording.
   Trivial stakes: no

15. **Hand mutation pass** (blocked by 14; re-run if a fix round changed a script). A script in the pattern of the 243 file, run on a scratch copy of the repo, plants one change at a time in the changed lines of `wiki-fetch-repo.py`, `wiki-update.py`, `wiki-promote.py`, `_source_identity.py`, `_repo_raw.py` and `_entry_checks.py` (the selection order and tie-break, the cap comparison `<=` against `<`, the NUL test, the keep rule's each clause, the `trimmed:` guard, the cited-by-another guard, the stop's position before reuse, the `yes_at` check, `--unsure` forcing staged) — done when every mutant is killed by a test file or each survivor is explained in `implement-log.md`, and the script and its result are saved beside the log as `hand-mutation.py.txt` and `hand-mutation-result.json`.
   Trivial stakes: no

16. **Install** (blocked by 14 and 15; the last implement step, so verify finds it done): check for held installs first (a refresh installs all of HEAD), then the SOP of the repo's CLAUDE.md, `uv run python scripts/new-wiki.py --mode tooling --tool claude-code --bootstrap-source C:/github.com/llm-wiki-bootstrap`, then `uv run python scripts/new-wiki.py --mode status` — done when status says installed and current, the global toolset included; the toolset's changes are committed in project-notebooks by path (`notebooks/global-toolset`).
   Fix rounds after review: a round that touches a shipped file re-runs this refresh and `--mode status`; a round that touches a skill or script a case exercises re-runs only those cases (step 14), on Mark's go, since step 14's evidence is otherwise stale.
   Trivial stakes: yes — the SOP's refresh; no code changes here and nothing a test could catch

## Cost of step 14 (needs Mark's go)

Sessions: 4 new `wiki-update` cases × 2 models × 2 versions = 16; (e) green only = 2 models × 3 inputs = 6 short ones; the live humanlayer case, new copy only = 2; with Decision B, one `wiki-cycle` case = 4 (cycles run workers, so heavier).

Anchors, from this repo's own records:
- The live repo case on README-plus-prose (338 KB): `20261012-164034`, both models, about $4.80 (the component page's "How"), so about $2.40 a session. The code-bearing raw roughly doubles its size (up to 300 KB more), so that case on the new copy is about $8-10.
- Two `wiki-cycle` cases red then green, 8 sessions: `20261118-195235-red-green-047d868`, $22.24 (task 246's `checkpoints.md`, line 29), about $11 a case. The same file's per-case figure for a resumed full case: about $1.2 Sonnet and $2.7 Opus.
- Replay rounds: 246 ran $22.24, then $3.60 and $2.87 to re-run after fixing the checks: $28.71 for two cases.
- The suite baselines (`baseline-*.json`) hold checks only, no costs; I found no per-case dollar figure for a `wiki-update` fresh case besides the first anchor.

Estimate: the four new cases about $6-10 each for the pair of versions on both models = $24-40; (e) about $6; the live case $8-10; the optional cycle case $11-20. **First pass about $50-76**, taken from the upper side because every code-bearing raw is larger than any earlier case's raw: most will cross the 10 KB line that sends the writer to Opus (`/wiki-cycle` Step 2) and some the 60 KB checker line. With one replay round of two cases, add $20-30: **ceiling about $105**. The run budget (`$120`, a notice) is not reached. The figures are scaled, not measured; the first case's real cost is reported to Mark before the rest run.

## Risks and assumptions

- The selection rule's details (`CODE_SUFFIXES`, the entry-point names, depth 2, whole files only) are my reading of Mark's "entry points and manifest files, then the largest source files in the top folders"; a change is cheap (one constant).
- Raws grow: README plus prose plus up to 300 KB of code is up to ~1.8 MB at the extremes and often more than `wiki-raw-parts.py`'s `fits_one_worker` line (80,000 tokens): a repo ticket now more often comes back from a worker as "raw too large for one worker" and is read in parts by the orchestrator. The cost per repo ingest rises (Opus writes any raw of 10 KB or more).
- The pre-trim raw (code included) is written to `raw/` at fetch time. A staged repo entry waits for Mark; the cycle's Step 9 commits the notebook, so the code-bearing raw reaches project-notebooks' git history before any trim, and stays there (at most about 300 KB per repo). This works against "the repo itself is useless to keep" in history terms, not in the working tree. Not changed by this plan.
- A rejected staged entry leaves its raw whole (no trim): an uncited code-bearing raw in `raw/`. Not handled here.
- Triage reading a bare-repo link now captures the whole code-bearing raw and reads it in full (`at-volume.md`'s capture agents too), which is heavier than the README it read before.
- Decision 5 stays instruction-only; a worker that ignores the exception files a README-only raw, and only case (b) shows it. A script refusal would be sturdier and is left out because it was not asked for.
- `check.py`'s fixture builder and the `env` seam are the writer's to supply; the seam is verified against `run_skill_test.py` but not exercised until step 13.
- The ingester's rules (step 10) have no model case: there is no `wiki-ingester` suite, and the `wiki-update` cases run the inline flow. The cycle-level wording is covered by Decision B's case or a read.
- `tests/skills/wiki-update/check.py`, `run_skill_test.py`, `PENDING.md` and the baselines were searched, not read in full; `skills/wiki-update/` (three files: `SKILL.md`, `fetchers.md`, `wiki-seed/wiki-update.md`) was read whole.
