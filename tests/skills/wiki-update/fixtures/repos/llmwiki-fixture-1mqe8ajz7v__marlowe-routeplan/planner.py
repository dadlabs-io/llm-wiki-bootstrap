"""Route planning for delivery stops.

Short routes (up to SMALL_LIMIT stops) are planned here with a greedy tour. Longer routes, and
optimal=True, are planned by the separate marlowe-core package.
"""
import math

try:
    import marlowe_core
except ImportError:  # marlowe-core is licensed separately and is not installed by default
    marlowe_core = None

SMALL_LIMIT = 25


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _greedy_tour(points):
    """From the current point, always go to the closest unvisited one."""
    remaining = list(range(1, len(points)))
    tour = [0]
    while remaining:
        last = points[tour[-1]]
        nxt = min(remaining, key=lambda i: distance(last, points[i]))
        remaining.remove(nxt)
        tour.append(nxt)
    return tour


def plan_route(points, optimal=False):
    if len(points) < 3:
        return list(range(len(points)))
    needs_core = optimal or len(points) > SMALL_LIMIT
    if needs_core:
        if marlowe_core is None:
            raise RuntimeError("marlowe-core is required for optimal planning or for more than 25 stops")
        return marlowe_core.solve(points, mode="optimal" if optimal else "fast")
    return _greedy_tour(points)
