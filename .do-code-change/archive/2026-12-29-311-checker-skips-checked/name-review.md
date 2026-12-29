## Step 1 (one doubt-reviewer, `check-freeze.py names` output)
- checker_leaves_out_entries_already_checked: ok
- checker_recheck_lists_checked_entries: ok
- checker_stops_on_an_unreadable_sidecar: ok
- checker_reads_a_utf8_sidecar: over-claims (the only assertion is that the passed entry is left out; a latin-1 read would pass too). Renamed to checker_leaves_out_a_passed_entry_whose_sidecar_holds_curly_quotes, old name retired, new one frozen. The new name states the input and the asserted outcome; it was not sent to a second reviewer.
