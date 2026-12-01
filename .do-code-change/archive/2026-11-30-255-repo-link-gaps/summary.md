# 2026-11-30 255-repo-link-gaps — one shared check refuses a link holding a hidden character or an oddly spelled GitHub address, in every writer that stores it

## TL;DR
Task #255 closes the repo-link gaps carried from the #244 review (spec-38, spec-40 and the `_NEG` word list). One function, `link_problem()` in `scripts/_source_identity.py`, says whether a link is clean; `wiki-update.py`, the repo, PDF, page and YouTube fetchers and Gmail's `email` candidates call it, and a link holding a control character, white space or an oddly spelled github.com address is refused loudly with nothing written and nothing tidied. The eval check's `_NEG` list gained `absent`, `unlike` and `overstat*`. Verify passed on every layer except bar-unmoved (four `# noqa: E402` import lines, a named FAIL Mark approved, real fix is task #257), with tests-bite off by the project's setting. It ended as a pull request to main, merged with a merge commit.

## What changed
- `wiki-update.py` refuses an unclean link
- The repo fetcher uses the shared class and sentence
- The PDF, page and YouTube fetchers refuse an unclean link
- Gmail skips an `email` candidate whose link is unclean, loudly
- `_NEG` knows `absent`, `unlike` and `overstat\w*` (not `only`)
- Docs
- Hand mutation pass

New tags: none.

## Why: decisions and exclusions
Decisions:

(Settled with Mark at Requirements confirmation, 2026-11-30, one question each; answers verbatim in `checkpoints.md`.)

1. Which writers get the control-character check. Decided (Mark, recommended): all five the card names (`wiki-update.py --source-url`, `wiki-fetch-pdf.py`, `wiki-fetch-page.py`, `wiki-fetch-youtube.py`, `wiki-fetch-drive-folder.py`), plus `wiki-update.py`'s `--source` URL (raw header, line 253), and `wiki-fetch-gmail.py` too if its `q()` helper does not already neutralise a line break (the planner reads it and says which). Alternative was only `wiki-update.py` and `wiki-fetch-pdf.py`. Revised at Plan confirmation after the Ponytail review (Mark: "ok drop both"): `wiki-fetch-drive-folder.py` and Gmail's `link`-kind candidates get no check (they only queue a ticket, refused when filed); Gmail's `email` kind keeps it (it writes a raw).
2. What happens on a bad URL. Decided (Mark, recommended): `wiki-update.py` and every single-URL fetcher: exit 2, nothing written, one plain sentence. `wiki-fetch-drive-folder.py`: skip that item, a loud line naming its title, carry on with the rest. Alternatives were abort the whole folder, or escape the character and write. Revised (Ponytail review): Drive has no check now; the skip-loudly-and-carry-on rule applies to Gmail email candidates.
3. The `--source` gate on a non-URL or upper-case-scheme `--source`. Decided (Mark, recommended): test `--source` whatever its scheme or case, except when it names an existing local file. Alternatives were test always, or leave `--source` alone.
4. Mangled GitHub links. First decided as "tidy the obvious mistakes" (Mark, requirements confirmation); revised by Mark at Plan confirmation 2026-11-30 ("why cant we just write 1 link cleaner function and if it for now just checks if the link is clean and if not it reports an error and we see if that is an issue we can fix automatically in the future?"): nothing is tidied. One shared function says whether a link is clean; a GitHub link spelled oddly (a backslash, a `.` or `..` segment, an empty segment, trailing `//` included, an upper-case scheme, `https:` without `//`) is not clean and is refused loudly, nothing written. Real use: of 414 GitHub `source_url` values filed, none has an odd spelling, so the refusal is a flag for a case that has not happened yet.
5. "only" in `_NEG` (would reverse #244 standards-28). Decided (Mark, recommended): add `absent`, `unlike` and `overstat\w*`; "only" stays out, covered by the shipped "may be a false fail" flag. Written by `eval-case-writer`, saved unchanged. Alternatives were "only" in claim-term context, or all four.
6. Paid run after widening `_NEG`. Decided (Mark, at Plan confirmation 2026-11-30, revising his requirements answer once the red-team showed a red-green run of the repo cases cannot test `_NEG`): the free replay over saved sessions only, plus must-pass and must-fail sentences; no paid red-green run of the repo cases. (Separately, Plan confirmation added one new model case for the mangled-link refusal, run red then green, about USD 3-4; dropped after the Ponytail review, Mark: "ok drop both", a `tests/skills/PENDING.md` row in its place.)
7. Wording of the new refusals. Decided (Mark, recommended): the repo fetcher's control-character sentence reused for a control character, naming the flag; an oddly spelled GitHub link gets the existing unreadable-link sentence. No new sentence per writer or form.
8. What is stored for a mangled link: nothing; it is refused (Decision 4 as revised). A tidied link is never stored.
9. (Folded into Decision 4.)
10. Test layout: moved to the decided-by-the-run list (not visible to a user): one test per form the card names, a "stays a page" test per known page form, one control-character test per writer (U+0085, U+2028, U+2029 and a line break); new tests added, frozen ones untouched.

Exclusions:

- No change to how a clean repo link is routed or tiered, to the fetcher's code-reading, the trim, `--unsure`, or anything else #244 built.
- No tidying or normalising of any link (Decision 4 as revised); no escaping of Drive file names or Gmail subjects and senders (dropped with it).
- `wiki-fetch-repo.py` is not changed for link reading (it already fails closed on an odd spelling). Its control-character check stays as is. The two literal U+2028 and U+2029 characters inside its `CONTROL_CHARS` class (open finding standards-56) are not rewritten here unless the shared check moves the class (the planner's call, no visible effect).
- `wiki-list-add.py`, `wiki-dequeue.py` and the queue/triage tools take links without either rule today; they get neither the link normaliser nor the control-character check here.
- No change to the arXiv printed command or `source_url` (open findings spec-41 / risk-23), the fixture seam's missing-folder fall-through (risk-24), `NOT_REPO_OWNERS` (a short list), the `raw.githubusercontent.com` README route, credentials in a URL written to `source_url`, or any other open #244 finding not named in the card.
- No new GitHub name or alphabet rule: owner and name checks stay as `GITHUB_NAME` already makes them.
- No paid model run of any skill test beyond the one new mangled-link case Mark agreed at Plan confirmation; no full suite.
- No re-ingest or repair of entries or raws already written with an odd `source_url`; no hunt for such entries.
- `wiki-cycle`'s `check.py` is not changed (it holds no `_NEG`).

## What the review found
Three review rounds; the ledger ended `met` (no open blocking item). 33 findings. Verdicts: `addressed` was fixed in a fix round, `open` is a non-blocking suggestion or nit left unfixed (47 older suggestions of #244 are not counted here).

- standards-1 (important): two overlapping GitHub-link rules (`unreadable_github_link` and `link_problem`) — `wontfix` as worded, fp-check `FALSE POSITIVE` (`review-report-fp-check-round-1.md`); its amendment (one function, the pair test as its last rule) was applied in fix round 1
- standards-2: dense compound conditions with no named intermediate — addressed
- standards-3: `wiki-fetch-repo.py:208` re-implements the first test of `link_problem` on a stripped copy — open
- standards-4: two near-identical `overstates`/`overstated` tests — addressed
- standards-5: a source-text regex assertion in the gap-words test — addressed
- standards-6: a comment narrating change history in `check.py` — addressed
- standards-7: `overstat` in both `_NEG` and `_DOUBT` — open
- standards-8: two test files copy the two sentences — open
- standards-9: the `except (OSError, ValueError)` branch had no test — addressed
- standards-10: a seven-line refusal block grew `add_to_wiki` inline — addressed
- standards-11: a test replaces a module-level function by assignment — open
- standards-12: the same refusal rule written three ways in docs — open
- standards-13: two patterns for one github.com host grammar — open
- standards-14: `link_refusal`'s signature — open
- standards-15: `exists()` called outside a handler — addressed
- standards-16: `startswith(("http://", "https://"))` repeated in the PDF fetcher — open
- standards-17: a test string built a `:` where it meant a NUL — addressed
- standards-18: vague module-level name `ALL` — open
- standards-19: `None` selects the GitHub sentence in a test table — open
- standards-20: a test name says only "null character" though the body covers `~` forms — open
- standards-21: the four odd-name cases assert only that nothing raises — open
- standards-22: the control-character set written out in four lists — open
- spec-1: `fetchers.md` says the repo fetcher refuses "an upper-case scheme" — addressed
- spec-2: `CHANGELOG.md` "Newly refused" omits two forms — addressed
- spec-3: per-writer control-character tests cover fewer code points than Decision 10 asks — addressed
- spec-4: spec-3 only partly fixed — addressed
- spec-5: `link_refusal` calls `exists()` outside any handler — addressed (RuntimeError caught, amendment recorded in `checkpoints.md`)
- spec-6: spec-1 fixed in substance, wording left — addressed
- spec-7: the repo-fetcher writer test omits U+2029 — open
- spec-8: `except (OSError, ValueError, RuntimeError)` is wider than the plan text — open
- spec-9: docs say the repo fetcher "strips first" without naming U+0085, U+2028, U+2029 — open
- spec-10: `fetchers.md:22` names one second message where the fetcher has two — open
- spec-11: the `~` forms assert only "does not raise" — open

## What was verified
tests: PASS — all 78 `tests/scripts/test_*.py` files exit 0 ("SUMMARY: 78 files, 0 non-zero: []"), including `test_wiki_update_fixture_repos.py` 33/33 (it was 32/33, a named FAIL, at `a02efca` and at `64b55c9`), `test_link_problem.py` 209/209, `test_fetcher_link_checks.py` 71/71.
diff-contains-fix: PASS — every file the plan's steps name is in `git diff a02efca --stat` (16 files outside the run folder at `64b55c9`, plus at `355dc9a` the one-line `test_wiki_update_fixture_repos.py` fix, 17 touched files), nothing untracked, tree clean.
findings-addressed: PASS — `review-ledger.py query` exit 0, "review-ledger: met - no open blocking item, every verdict current (1 closed, 32 non-blocking), 3 round(s)".
frozen-tests-unmodified: PASS — `check-freeze.py` exit 0, "frozen-tests layer: PASS — 67 entries checked (+ 494 from earlier changes), all match or unfrozen with a reason (30 retired: deleted on purpose) (276 frozen green, each with its reason)"; the five re-frozen probe tests read "matches the hash it was unfrozen at — verify fix (Mark: fix, not excuse): the probe child wrote the body in text mode, so a CRLF checkout …".
coverage: PASS — every plan step's done criterion maps to an `existing` test or a `manual:` line the plan declared (map below); two open review nits noted beside it.
bar-unmoved: FAIL — `floor-guard.py` exit 1, "floor-guard: exit 1 - FAIL: a move lowers the bar (the violations are above); fix the code or route it through a tracked exception" (the same four `# noqa: E402` lines as at `64b55c9`). Named exception, approved: Mark, Discord 2026-12-01, "ok so yes for both for now, but lets create a card so we can do 2.", recorded at the end of `checkpoints.md` ("Verify FAIL, Mark's question"); task #257 carries the package layout. The layer stays FAIL; what the approval means is the gate's to decide.
in-scope: PASS — `scope-guard.py check` exit 0, "scope-guard: exit 0 - PASS: every touched file is inside the declared scope" (17 touched files; the new one is `tests/scripts/test_wiki_update_fixture_repos.py`, inside `tests/scripts/`).
tests-bite: off — on demand by project setting (Mark, 2026-11-20): `prove_tests_bite.py --check` exit 4, "tests-bite layer: OFF - mutation testing is on demand in this project (.claude/do-code-change.json: decided by Mark, 2026-11-20); no pass runs with each change (exit 4)". The hand pass stands beside it: 50 mutants, 50 killed.

## Working files
Unchanged copies in the notebook's raw folder; the same files are archived in the code repository at `.do-code-change/archive/2026-11-30-255-repo-link-gaps/`.

- [budget.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/budget.json)
- [checkpoints.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/checkpoints.md)
- [doubt-log.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/doubt-log.md)
- [hand-mutation-result-followup.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/hand-mutation-result-followup.json)
- [hand-mutation-result.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/hand-mutation-result.json)
- [hand-mutation.py](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/hand-mutation.py)
- [implement-log.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/implement-log.md)
- [name-review.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/name-review.md)
- [plan-ponytail-review.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-ponytail-review.md)
- [plan-red-team-10.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-10.md)
- [plan-red-team-11.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-11.md)
- [plan-red-team-12.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-12.md)
- [plan-red-team-13.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-13.md)
- [plan-red-team-14.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-14.md)
- [plan-red-team-15.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-15.md)
- [plan-red-team-2.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-2.md)
- [plan-red-team-3.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-3.md)
- [plan-red-team-4.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-4.md)
- [plan-red-team-5.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-5.md)
- [plan-red-team-6.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-6.md)
- [plan-red-team-7.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-7.md)
- [plan-red-team-8.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-8.md)
- [plan-red-team-9.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team-9.md)
- [plan-red-team.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan-red-team.md)
- [plan.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/plan.md)
- [probe-link-rule.py](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/probe-link-rule.py)
- [readonly-red-team.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/readonly-red-team.json)
- [readonly-review.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/readonly-review.json)
- [requirements.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/requirements.md)
- [review-findings.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-findings.md)
- [review-ledger.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-ledger.json)
- [review-report-fp-check-round-1.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-report-fp-check-round-1.md)
- [review-report-round-1.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-report-round-1.md)
- [review-report-round-2.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-report-round-2.md)
- [review-report-round-3.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/review-report-round-3.md)
- [run.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/run.json)
- [run_one.py](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/run_one.py)
- [scope-baseline.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/scope-baseline.json)
- [step5-replay-output.txt](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/step5-replay-output.txt)
- [step5-replay.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/step5-replay.md)
- [test-freeze.json](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/test-freeze.json)
- [verification-result.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/verification-result.md)
- [writer-reply-fix1.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/writer-reply-fix1.md)
- [writer-reply-step5.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/writer-reply-step5.md)
- [writer-reply-step5b.md](../../../raw/code-changes/2026-11-30-255-repo-link-gaps/writer-reply-step5b.md)

## Related
- [code-changes/ — the folder and its tags](README.md)
- [2026-11-29 244-repo-ingest-code-check](2026-11-29-244-repo-ingest-code-check-the-wiki-now-reads-a-github-repo-s-code-no.md) — the change whose spec-38 and spec-40 findings this one closes (not a revision of it)
- [20 Ingesting a source](../architecture/20-ingesting-a-source.md) — the living page this change updated
