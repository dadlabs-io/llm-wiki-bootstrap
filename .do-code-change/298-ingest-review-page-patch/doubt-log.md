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

## Steps 13 and 14, the stand-in and its wiring

CLAIM: "The stand-in serves a session over its pipes, refuses without crashing or changing the state, and the runner wires it to artifact cases only."
Cycle 1: an argument of the wrong type raises AttributeError, which the catch-all missed, so the server died — actionable (seen red with `list_artifacts` query 5, then fixed); a nameless or non-object `tools/call` crashes — noise (Claude Code's own client, unseen); the catch-all shows the exception's name, not a plain sentence — contract misread (the plan asks that it names the tool and what it saw); state write and log line are not atomic together — noise (no kill seen mid-write, and a torn state fails loudly); a server outliving a timed-out session could log after the copy — noise (unseen); no check's `prompt()` seeds yet — contract misread (the case writer adds those).
Cycle 2: a lone surrogate, very deep nesting, or a nameless call crashes — noise (unseen, and each fails loudly); a missing or torn state file — noise (the runner writes it before every such case); `KeyError: 'slug'` says too little — contract misread (it names the tool and the missing argument); U+2028 in the log splits under `splitlines()` — noise (the runner splits on newline alone, pinned by the runner test); a non-string title is stored and breaks later listing — noise (the schema declares a string, unseen).
STOP: trivial findings

## Fix round D-1 (standards-14 to 24, spec-10 to 13)

no non-trivial decision

## Fix round E-1, the page after a failed `db` declaration

CLAIM: "After a failed declare, the published page shows the failure too, at the same link, and a run that published nothing still sends nothing."
Cycle 1: the paragraph does not say that the Fallbacks line replaces `none`, or that it takes the section's own form — actionable (both added); its Needs you line can stand beside the plain link line — actionable (it now takes its place); a failed second send is not recorded — noise (never seen; the sentence written for it was removed); a rebuild whose declare later works leaves "will not save" — noise (never seen, older than this change; parked); the paragraph is reached from more places than the contract said — contract misread (contract corrected).
Cycle 2: an earlier "not published" or "could not check" line can stay beside the new one — noise (never seen; one word changed anyway, "any other line about the page"); the rebuild's pointer names only "the lines" — actionable (now "follow"); which `base_version` the second send uses is not spelled out — noise (a stale one is refused loudly; the paid case shows what a session does).
STOP: trivial findings

## Slice F, steps 19 to 21

no non-trivial decision

## Slice G, steps 22 to 25 and 27

no non-trivial decision (a merge of stored results compared by script, a mutation pass, docs)
