"""Scratchpad compaction."""
from .windows import merge_windows  # noqa: F401


def compact_scratchpad(lines, keep="decisions", target_ratio=0.3):
    # TODO: classify each line, drop chatter, keep decisions
    return list(lines)
