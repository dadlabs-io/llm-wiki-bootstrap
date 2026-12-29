# Parked: outside this change

- for the task list: `scripts/wiki-cycle-scope.py:176` `min_minutes()` and `:186` `checker_setting()`: an unreadable or wrong setting in `wiki-checker-config.json` falls back to the default with no message. Not seen in evidence (review round 1, nearby).
- for the task list: `scripts/wiki-cycle-scope.py:423` `_session_cost()`: an unreadable session file is skipped, so an older session's total could be shown as this one's. Not seen in evidence (review round 1, nearby).
- for the task list: `agents/wiki-checker/AGENT.md:3`: the description says `/wiki-cycle` spawns one checker per qualifying staged entry, with no word on entries already checked (docs reader, 2026-12-29). Outside this change's scope.
