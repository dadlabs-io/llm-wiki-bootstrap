"""Remember tool results, keyed by the tool name and the exact arguments."""
import json


class ToolCache:
    def __init__(self):
        self._entries = {}

    def _key(self, tool, args):
        return tool + "|" + json.dumps(args, sort_keys=True)

    def store(self, tool, args, result):
        self._entries[self._key(tool, args)] = result

    def lookup(self, tool, args):
        """Return the stored result for exactly these arguments, or None."""
        return self._entries.get(self._key(tool, args))

    def clear(self):
        self._entries.clear()
