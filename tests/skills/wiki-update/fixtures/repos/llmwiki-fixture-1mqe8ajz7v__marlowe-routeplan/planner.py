import math


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def nearest_neighbour(points):
    """Greedy tour: from the current point, always go to the closest unvisited one."""
    remaining = list(range(1, len(points)))
    tour = [0]
    while remaining:
        last = points[tour[-1]]
        nxt = min(remaining, key=lambda i: distance(last, points[i]))
        remaining.remove(nxt)
        tour.append(nxt)
    return tour


def two_opt(points, tour, passes=3):
    """Try reversing stretches of the tour; keep a reversal when it shortens the route."""
    best = tour[:]
    for _ in range(passes):
        improved = False
        for i in range(1, len(best) - 2):
            for j in range(i + 1, len(best)):
                a, b = points[best[i - 1]], points[best[i]]
                c = points[best[j]]
                d = points[best[(j + 1) % len(best)]]
                if distance(a, c) + distance(b, d) < distance(a, b) + distance(c, d):
                    best[i:j + 1] = reversed(best[i:j + 1])
                    improved = True
        if not improved:
            break
    return best


def plan_route(points):
    if len(points) < 3:
        return list(range(len(points)))
    return two_opt(points, nearest_neighbour(points))
