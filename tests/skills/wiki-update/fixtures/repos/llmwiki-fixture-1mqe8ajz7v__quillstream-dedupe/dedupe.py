"""Drop events whose id was already seen."""

_seen = set()


def offer(event_id):
    """Return True the first time event_id is offered, False after that."""
    if event_id in _seen:
        return False
    _seen.add(event_id)
    return True


def reset():
    _seen.clear()
