# Doubt log

## Step 1: the suite's index clean-up (a delete under the home folder)

CLAIM: "`_clear_index` removes exactly the four files of the index the new-wiki suite names, never another index's, so no collection outlives a case."
Cycle 1: an unlink that fails on a held file raises `PermissionError`, uncaught in the reset and in teardown — noise (no held file has been seen; the raise is the loud catch-all, so no case runs on an uncleared index); a `-wal` left after the main file is deleted could be picked up by the next database — noise (only after the unseen failure above); that qmd keeps a named index only in these two folders was unconfirmed — contract misread (the listing of both real folders in this run shows `<name>.sqlite`, `-wal`, `-shm` in `~/.cache/qmd` and `<name>.yml` in `~/.config/qmd`); two runner invocations at once would share the index names — noise (not seen; the plan wants a name with no run stamp).
STOP: trivial findings

## Step 3: `_register_in_search` (new branching, a call across to qmd)

CLAIM: "Phase B adds the new wiki folder to qmd's index, counts 'already exists' as done only for this folder, and never fails the scaffold over the add."
Cycle 1: a kill at the 120 s limit leaves the collection in qmd's config (qmd saves it before indexing), so the command in `fix` would then answer "already exists" — noise (no add has been seen to hang; the plan's catch-all gives this command for a timeout); qmd's spelling of the path could differ from `wiki.resolve()` and miss the "already exists" match — noise (no such difference seen; the path passed in is already resolved); qmd's second message, "A collection already exists for this path and pattern", does not quote the folder, so a folder added by hand under another name is reported as not added — noise (not seen; the script never passes `--name`, and the plan counts only a message that names this folder); reviewer could not settle whether the call follows the registry write — contract misread (the artifact left it out; in `phase_b` the registry is written before the config, and the call follows both).
STOP: trivial findings
