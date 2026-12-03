# name-review.md — 268-pdf-title-match

One `doubt-reviewer` (haiku, foreground, no name, no team_name) read all 13 tests of steps 1 to 4 once, at the end, instead of one spawn per step: the brief held each test's assertions as a list plus the module-level data they load, with the repeated `setup`, `run_triage`, `ticket`, `front` and `check` helpers described in a sentence instead of printed (the `check-freeze.py names` output of steps 1 and 2 was about 24 KB of mostly the same helper source). Contract: "each test's name claims nothing its assertions do not check". The launch notice came back despite `run_in_background: false`; the verdicts are from the completion notification.

## Steps 1 to 4 (round 1)
- test_medium_pdf_attaches_by_its_page_one_title — over-claims (mild): the assertions show an attach, not that the match came from page 1. Noise: the fixture's other pages (body, tags) hold no title word, so only page 1 can match; tests 5 and 6 show tags alone do not. Name stands.
- test_split_title_medium_pdf_attaches_by_its_page_one_title — over-claims: no check that the split title was read. Fixed: an assertion that the raw holds "mcp is dead" and "dropping mcp"; re-frozen with `--unfrozen-reason "name review round 1: ..."`.
- test_dry_run_reports_the_text_match_without_writing — over-claims (mild): "without writing" checked for raw/, raw_path and the PDF only. Fixed: an assertion that every notebook file is byte for byte as before; re-frozen with a reason.
- test_a_wrong_ticket_sharing_the_tags_does_not_take_the_pdf — fine.
- test_tag_only_overlap_leaves_the_pdf_unmatched — fine.
- test_tag_only_overlap_leaves_the_split_title_pdf_unmatched — fine.
- test_a_ticket_taken_by_name_is_not_offered_to_the_text_fallback — over-claims (mild): "not offered" is a mechanism, only the outcome is asserted. Renamed test_a_ticket_taken_by_name_leaves_a_text_match_unmatched; the old entry retired, the new one frozen with a green reason. The plan does not name this test, so the rename needs no plan amendment.
- test_a_name_ambiguous_pdf_stays_ambiguous_whatever_its_text_says — over-claims: one text tested. Renamed test_a_name_ambiguous_pdf_stays_ambiguous_though_its_text_names_one_ticket; same freeze handling.
- test_a_text_tie_between_two_tickets_is_listed_ambiguous — fine.
- test_unmatched_line_reports_the_tickets_compared_with_the_closest — fine.
- test_a_tag_only_miss_names_the_ticket_sharing_the_most_words — over-claims (mild): "most" not checked against all tickets. Renamed test_a_tag_only_miss_names_the_closest_ticket_with_its_shared_words; same freeze handling.
- test_an_unreadable_pdf_is_listed_with_that_reason — fine.
- test_no_waiting_tickets_reads_no_closest_ticket — fine.

Could not settle (reviewer): whether setup's four tickets share words with the Medium texts in tests 10 to 13 (settled by the passing run: each asserted line reads as the test says); whether the "closest" tie-break is deterministic (it is: the first ticket of the sorted list that reaches the maximum; `_closest` takes `>`).

## Four tests added after the mutation pass (round 1, one more spawn)
- test_the_opening_lines_stop_at_forty — fine.
- test_the_better_of_two_text_matches_takes_the_pdf — over-claims (the reviewer: "last candidate wins" would pass). Noise by a run: M0 and M1 (unsorted and worst-first ranking) are killed by this test (`52/53 passed` each, run 2).
- test_a_ticket_takes_one_pdf_when_two_texts_match_it — over-claims (the premise and which PDF are unasserted). Noise by a run: M5 (`taken.add` removed) is killed by it (`52/53 passed`); the premise holds because the counts `attached: 1 ... unmatched: 1` with one ticket can only come from two matching texts competing for it.
- test_a_medium_pdf_attaches_without_pdftotext — over-claims (no assertion that the PATH filter hid pdftotext). Noise by a run: M15 (the pypdf fallback disabled) is killed by it (`52/53 passed`), which it could not be if pdftotext were still found. Name stands, assertions not added; named here for the review.

No second round: the fixes changed assertions or names only, and the full file ran `48/48 passed` after them.
