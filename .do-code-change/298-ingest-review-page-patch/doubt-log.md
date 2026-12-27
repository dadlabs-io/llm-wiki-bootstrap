# Doubt log: 298-ingest-review-page-patch

## Steps 1 to 4 (slice A)

no non-trivial decision

## Fix round A-1 (standards-1, standards-2, spec-2, risk-1, risk-2, around-1)

no non-trivial decision

## Step 6, the scoring script

CLAIM: "`rescore.py.txt` leaves the saved sessions untouched and reaches the verdict the runner would."
Cycle 1: email and drive token checks pass by construction, since the values are read at scoring time — trade-off (no step of this plan scores an email or drive case; do not use the script for those); `started` is the fixture commit's time, seconds after the session's — trade-off (the plan says the commit's); `fixture_files` holds names with no size or time, so the `unfinished` kind, or a new check that compares them, fails here though it passes live — trade-off (the plan says they cannot be rebuilt; it shows as a failure, never a pass); the checkout read is the current folder's — noise (the plan has it run from the repo root, and the output prints the paths); a clone holds committed files only — trade-off (the plan prescribes the clone; the output says so); `.gitkeep` files hidden by `.gitignore` are absent in a clone — noise (absent from both sides of every comparison).
STOP: trivial findings

## Fix round C-1 (standards-4, standards-5, spec-3)

no non-trivial decision
