# Doubt log

## Step 1: the suite's index clean-up (a delete under the home folder)

CLAIM: "`_clear_index` removes exactly the four files of the index the new-wiki suite names, never another index's, so no collection outlives a case."
Cycle 1: an unlink that fails on a held file raises `PermissionError`, uncaught in the reset and in teardown — noise (no held file has been seen; the raise is the loud catch-all, so no case runs on an uncleared index); a `-wal` left after the main file is deleted could be picked up by the next database — noise (only after the unseen failure above); that qmd keeps a named index only in these two folders was unconfirmed — contract misread (the listing of both real folders in this run shows `<name>.sqlite`, `-wal`, `-shm` in `~/.cache/qmd` and `<name>.yml` in `~/.config/qmd`); two runner invocations at once would share the index names — noise (not seen; the plan wants a name with no run stamp).
STOP: trivial findings
