# Name review — 255-repo-link-gaps

## Step 1 (one doubt-reviewer, briefed with `check-freeze.py names` output only)

Over-claims reported, and what was done (assertions strengthened, no test renamed, nothing loosened; each re-frozen with `--unfrozen-reason "name review round 1: ..."`):
- `unreadable_sentence_constant_is_the_text_wiki_update_always_printed`: compared two constants only; now also runs `wiki-update.py` on `https:github.com/o/r` and checks `Refusing: ` + `UNREADABLE_LINK` on stderr, exit 2.
- `link_matching_an_existing_entry_still_prints_the_dedup_skip`: both runs used the same `--source` file; the second run now uses another file, so the skip can only come from the link.
- `empty_source_url_is_filed_as_without_one`: now reads the entry and checks its `source_url:` is the local file's.
- `existing_local_source_file_whose_path_the_rule_would_refuse_is_filed_not_refused`: now asserts `link_problem(<that path>)` is not None.
- `source_that_is_no_file_with_a_space_or_control_character_is_refused_writing_nothing`: the second input held the raw U+2028 the editing tool had inserted (shown as a space in the dump); it is written as the escape ` ` and the first-fault was a tool artefact, not a missing case.
- `control_chars_class_holds_every_code_point_a_line_split_breaks_on`: now also derives the break points from `str.splitlines()` over U+0000-U+2FFF and checks each is in the class.
- `odd_github_source_url_is_refused_with_the_unreadable_sentence_printing_no_link_text`: now removes the sentence from the output and requires no `github` in the rest, and counts the sentence once.
- `control_character_in_source_url_is_refused_writing_nothing`: raw U+2028 in the source replaced by the escape (same value), re-frozen with that reason.
- `github_link_with_the_wrong_slashes_after_its_scheme_gets_the_unreadable_sentence` (minor): one of its four links (`/github.com/o/...`) has no scheme; accepted as a trade-off, the name says "after its scheme" for three of four and the fourth is the plan's own listed form (plan step 1 Expected).
Could not judge: none.

## Steps 2, 3 and 4 (one doubt-reviewer over the three steps' `names` output together, not one per step)

- `page_url_that_is_clean_reaches_the_fetch_slot`: only a call count was checked; the fake render now records the link, which must equal the link as given, and the run must go on to it (exit 1, "could not fetch the page"). Re-frozen with a name-review reason.
- `pdf_url_that_is_unclean_is_refused_before_any_download_or_folder`, `youtube_url_that_is_unclean_is_refused_before_any_transcript_or_folder`: "folder" was checked for `raw/` only; both now compare the whole notebook tree before and after. Re-frozen.
- `gmail_email_candidate_with_an_unclean_link_is_skipped_loudly_while_the_clean_one_after_it_is_queued`: the raw check now names the one raw (`2026-11-30-mail-2.md`). Re-frozen. The "after it" order is the candidates' order in the step file (bad first), and the clean one is the one queued.
- `repo_fetcher_refusal_for_a_control_character_prints_the_text_it_always_printed`: the literal in the test is the sentence copied from `git show HEAD:scripts/wiki-fetch-repo.py`; "always" is not checked against history by a test. Trade-off accepted, nothing in the plan says otherwise.
- `gmail_candidate_not_approved_or_of_link_kind_is_not_checked_here` (minor): "not checked" for the link kind is shown by the absence of this script's sentence and of its stderr line; accepted as a trade-off.

## Step 5 (the writer's `test_wiki_update_gap_words.py`; one doubt-reviewer)

The tests are the `eval-case-writer`'s text, saved unchanged, so the editing session did not strengthen them (never the editing session's pen). The reviewer's over-claim findings, all parenthetical or stem wording in names the writer chose, are handed back for a writer replay if the orchestrator wants them closed:
- `test_neg_accepts_overstated` and `test_gap_words_drops_overstat`: the `overstat\w*` stem is shown by one word each (`overstated`, `overstates`).
- `test_gap_words_drops_absent` and `test_gap_words_drops_unlike`: "(it is in _NEG now)" is shown by the sibling `test_neg_accepts_*` tests, not by these.
- `test_neg_rejects_only_as_the_sole_gap_word` and `test_neg_rejects_a_sentence_with_no_gap_word`: checked against `_NEG` alone, not `_GAP_WORDS`.
- `test_gap_words_keeps_only`: `bool(gap_hit(S_ONLY))` passes for any word of `_GAP_WORDS` that matches the sentence, and does not call `_gap_detail`.
- `test_every_sentence_is_lowercase`: the "as check() lowercases" half is not checked.
Could not settle: `test_gap_detail_flags_a_failed_sentence_with_only` (`"only" in out` may be satisfied by the quoted sentence). The writer's own harness reports failures through `main()`'s exit code, which the freeze witness and the run itself used.

## Follow-up round (coordinator, 2026-11-30)
- Mine, closed: `github_link_with_the_wrong_slashes_after_its_scheme_...` lost its scheme-less row, now `github_link_with_a_leading_slash_without_a_scheme_gets_the_unreadable_sentence` (re-frozen, green-reason bite M12); `repo_fetcher_refusal_..._prints_the_text_it_always_printed` renamed `repo_fetcher_refusal_for_a_control_character_equals_the_old_literal` (old entry retired); `gmail_candidate_not_approved_or_of_link_kind_is_not_checked_here` split into `gmail_unapproved_email_candidate_with_an_unclean_link_is_skipped_as_not_approved` and `gmail_link_kind_candidate_gets_no_link_sentence_from_the_queue_step` (old entry retired; the second claims only the absence of this script's sentence and stderr line).
- The writer's, closed by a second replay (`writer-reply-step5b.md`, saved whole, its text applied unchanged to `tests/scripts/test_wiki_update_gap_words.py`): every over-claim finding strengthened, no name changed, one new test `test_neg_rejects_a_gap_word_inside_a_longer_word` for M72. 11 tests re-frozen with a reason, the new one frozen green with its bite.
- Writer's question 1 (brittle read of check.py's source in `test_every_sentence_is_lowercase`): left as returned; the writer's call to Mark if wanted.
