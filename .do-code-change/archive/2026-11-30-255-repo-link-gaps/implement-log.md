# implement-log — 255-repo-link-gaps

Baseline: `scope-baseline.json` at a02efca (captured before the first red). Freeze file: `test-freeze.json` here (step 1 to 5 entries).

## Step 1 — `link_problem` and wiki-update
- Search before writing: Grep over `scripts/` for `link_problem|def .*clean_link|control character|CONTROL_CHARS`: only the repo fetcher's class (migrated in step 2). new function, searched for: link_problem, clean_link, control character, CONTROL_CHARS, found none (the repo fetcher's own CONTROL_CHARS was moved onto the shared one in step 2).
- Stub first (`link_problem` raised `NotImplementedError`; `CONTROL_CHARS` a never-matching regex, the two sentence constants empty), then the red run `uv run python tests/scripts/test_link_problem.py`: 0/80 passed, each failure at the call or the assertion. Green after the implementation: 146/146, then 165/165 with the subprocess tests, then 185/185 after the name-review strengthening.
- Doubt cycle on `link_problem`: `doubt-log.md`.
- Wiring in `add_to_wiki`: after the arXiv refusal, before `raw_for_source` (so after the repo gate and dedup, as the plan's Solution says); `UNREADABLE_LINK` printed by the old unreadable branch too.
- The editing tools turned ` ` written in a tool call into the raw character in three files (`_source_identity.py`, two test files). All were found by a scan for raw U+2028/U+2029/U+0085 and rewritten as escapes (same values); the affected frozen tests were re-frozen with that reason. Final scan over every changed file: no raw invisible character.

## Step 2 — repo fetcher
- Migrated: imports `CONTROL_CHARS` and `CONTROL_CHAR_PROBLEM`, own class (and its two literal U+2028 and U+2029 characters, finding standards-56) removed, message printed as `ERROR: the URL ` + the constant. `test_fetch_repo.py` 27/27, `test_fetch_repo_code.py` 142/142 unchanged; the new test is green before and after (green-reason).

## Step 3 — PDF, page, YouTube
- Red: 6/30 passed (the unclean tests failed because the fake download, fetch slot and transcript fetch were reached). Green 30/30, then 38/38 with Gmail.
- Page check is the first statement of `run`, before the topic is resolved.

## Step 4 — Gmail
- Red: the bad candidate was queued and copied (`exit 0, completed`). Green: skipped into `deferred`, `failed += 1`, a stderr line naming the candidate number and the sentence, not the link.

## Step 5 — `_NEG`
- Written by `eval-case-writer` (mode replay), saved unchanged: `writer-reply-step5.md`; its check text applied verbatim to `tests/skills/wiki-update/check.py`, its test and replay files saved as `tests/scripts/test_wiki_update_gap_words.py` and `tests/scripts/replay_wiki_update_gap_words.py`. Red witness through a one-test runner (`run_one.py` in the scratchpad) because the writer's harness prints messages, not test names; 7 red, 9 guards frozen with green-reasons.
- Free replay: 64 sessions, 2 verdict flips (both FAIL to pass, a sentence with `absent`), 4 sentence flips, listed in `writer-reply-step5.md` and `step5-replay-output.txt`. The writer expected none.
- Name-review over-claims in the writer's tests are handed back, not edited: `name-review.md`.

## Step 6 — docs
- `fetchers.md`, `wiki-seed/wiki-update.md`, `CHANGELOG.md`, `tests/skills/PENDING.md` row, and the notebook page `project/architecture/20-ingesting-a-source.md` (rule paragraph, the open-gaps bullet, the `_NEG` bullet; committed in project-notebooks by path, not by this run). `INSTALL-INVENTORY.md` row 123 lists helper names, not what each holds: no edit.

## Step 7 — hand mutation pass
- `hand-mutation.py` and `hand-mutation-result.json` here; table in the hand-back.

## Known gaps carried (plan Risks, not closed)
- A frozen-test failure outside this change: `tests/scripts/test_wiki_update_fixture_repos.py` is 32/33 on a02efca and now (the seed README URL check); unrelated.

## Step 7 result (`hand-mutation-result.json`; script `hand-mutation.py`, run on a scratch copy, test files run in order until one kills)
50 mutants, 49 killed, 1 survivor. Mutants M0 (canary), M1-M26 in `link_problem` and its constants (each CONTROL_CHARS member group, the white-space test, the `file://` exemption widened to control characters and to every scheme, backslash, slashes after a scheme, scheme case, the no-scheme leading-slash branch, all leading slashes after the host, the trailing-slash allowance, `.`, `..`, empty segment, a one-letter scheme, `user@` running into a query, the non-string guard, the label, the bare host, both sentences, the host boundary, the leading colon), M30-M36 in `wiki-update.py` (call before the repo gate, before the arXiv refusal, before dedup; `--source` check dropped; existing-file exemption dropped; `--source-url` check dropped; the old unreadable text changed), M40-M44 Gmail (no `failed += 1`, link kind checked, no `continue`, not deferred, not loud), M50-M56 PDF, page and YouTube (check applied to local paths, moved after the first write or fetch, exit code 1), M57 the repo fetcher's sentence, M70-M72 `_NEG` (`only` re-added, the `overstat\w*` stem dropped, the left word boundary dropped).
- First run survivors M25 (host boundary), M26 (leading colon), M36 (old unreadable text) were real gaps: three tests were added (`host_that_only_starts_with_github_com_is_no_github_link`, `colon_then_slash_after_the_github_host_gets_the_unreadable_sentence`, `double_slash_repo_link_prints_the_unreadable_sentence_exactly_as_before`, frozen with green-reasons naming the mutant) and the three are now killed (rerun).
- First M53 was mis-specified (the block moved to a place still before the fetch slot: no change of behaviour, an equivalent mutant); respecified to move it after the slot is taken: killed by `fetcher_link_checks`.
- M31 is named "before the arXiv refusal" and is killed by `repo_link_forms`, M32 (before dedup) by `link_problem`.
- Survivor M72 (the left `\b` of `_NEG` dropped, `tests/skills/wiki-update/check.py`): no test of the writer's `test_wiki_update_gap_words.py` has a sentence where a gap word sits inside a longer word on its left (such as `cannot` for `not`), so it passes. Not a behaviour of this change's lines the editing session may fix (the writer's tests are saved unchanged); handed back for an `eval-case-writer` replay (one more must-reject sentence with a gap word inside a longer word) together with the name-review over-claims in `name-review.md`.

## Full suite (every `tests/scripts/test_*.py`, 78 files, final run)
All exit 0 except two, both pre-existing: `test_wiki_update_fixture_repos.py` 32/33 (also on a02efca: the seed README URL check) and `test_dedup_content.py` 14/15 in some runs ("partial overlap" case; flaky on a02efca too: 2 failures in 16 runs of a copy of HEAD, 4 in about 20 on the changed tree, none of the fails reach changed code). Not touched.

## Follow-up round (coordinator)
Name fixes and the second writer replay as in `name-review.md`. `_GAP_WORDS` question: Mark's ruling relayed by the coordinator, absent/unlike/overstat leave it (as applied). M72 rerun and the last full-suite run: see the hand-back.
M72 rerun after the writer's second replay: killed by `wiki_update_gap_words` ("_NEG rejects a claim sentence whose only gap-like word, 'cannot', ..."). Rerun of M12, M41, M57, M70, M71, M72 on the renamed tests: all killed. Final table: 50 mutants, 50 killed, 0 survived (`hand-mutation-result.json`, rerun detail in `hand-mutation-result-followup.json`).

## Prescan follow-up
`review-prescan.py --diff-base a02efca` flagged the review id `standards-28` in two comments. Both reworded in plain words (`tests/scripts/test_wiki_update_gap_words.py` docstring line 9 and the comment above `_GAP_WORDS` in `tests/skills/wiki-update/check.py`): "the earlier #244 fix that took it out". This is a comment-only divergence from the eval-case-writer's returned text (`writer-reply-step5.md` and `writer-reply-step5b.md` keep the original wording); the pattern text is byte for byte the writer's. No test hash changed, so no re-freeze. Prescan now exit 0.

## Fix round 1 (review round 1)
- standards-1: the #244 pair rule is `link_problem`'s last rule (`unreadable_github_link` kept as the function it calls: `test_repo_link_forms.py` still calls it directly, so it is not dead); the early branch in `wiki-update.py` and its imports are gone. No frozen test pinned the old before-dedup order; none moved. Red first: `github_owner_colon_name_link_gets_the_unreadable_sentence` and `odd_two_segment_github_link_matching_an_existing_entry_prints_the_dedup_skip`. New outcomes: `github.com/o:r` refused by the PDF, page, YouTube and Gmail writers too; a non-URL `--source` is now checked by the pair rule (it was only for http(s) before).
- standards-2/10: `_github_link_spelled_oddly` with named clauses; `link_refusal` helper in `wiki-update.py`.
- standards-9: `link_refusal_of_a_source_holding_a_null_character_gets_the_sentence_instead_of_raising` shows `Path.exists()` does not raise for NUL or an invalid name, so the try/except is removed.
- standards-4/5: writer replay, `writer-reply-fix1.md`, applied unchanged; `test_neg_accepts_overstated` retired (merged). standards-6: `_GAP_WORDS` comment states the rule. Writer-text divergence: none beyond the earlier comment rewording.
- spec-1/2/3: docs, CHANGELOG list, U+0085 and U+2029 in the bad-link lists and the `--source-url` case (frozen tests re-frozen).
- Hand mutants: 24 rerun on the moved code plus M80-M82 new (pair rule dropped, every github link odd, `--source-url` sentence lost); all killed (`hand-mutation-result.json`). Full suite: all exit 0 except the pre-existing `test_wiki_update_fixture_repos.py` 32/33.
