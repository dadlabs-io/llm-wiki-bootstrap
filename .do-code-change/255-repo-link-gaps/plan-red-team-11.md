# Red-team round 11 — 255-repo-link-gaps (plan.md at e9f58de)

Run by a fresh `architect` instance with `strategy-red-team` and one `red-team-reviewer`, under Mark's scope rule. Read-only. Round 10's fixes landed: `queue_entries_into_topic` is the only route a typed Drive link takes to a ticket (one caller, `wiki-fetch-drive-folder.py:1196`); a refused entry stays in Drive and is re-flagged each cycle (`:357`); the Drive `vault` seam works; Gmail placement, counting and the scratch cwd/config/registry resolution are right (`test_gmail_fetch.py:108-136` does the same). Written by the orchestrator from the report, 2026-11-30.

## Kill-assumptions (plan errors in test-setup text; both fail loudly in the implementer's own run)

1. **Gmail test setup incomplete (plan.md:115).** `cmd_queue` also needs `email-review.json` with a `recommend`/`skip` decision for every candidate (`wiki-fetch-gmail.py:751-760`), a valid `--approve` (`:761-764`), and for `email` candidates the `emails[]` fields and the email file `_raw_for` reads (`:724-742`). Fix: name them in the setup sentence.
2. **Drive pairs must use distinct clean URLs.** A repeated URL hits "Already present" (`wiki-list-add.py:220-232`), counted queued with no new ticket. Fix: say each clean entry has its own URL.

## What holds up
- Every odd and clean link example traced by hand; the `file://` exception is consistent.
- The repo gate and arXiv refusal run before the planned call site; no frozen test feeds a changed writer a refused form.

VERDICT: KILL-ASSUMPTIONS FOUND — two small test-setup corrections, no choices; the project was not changed.
