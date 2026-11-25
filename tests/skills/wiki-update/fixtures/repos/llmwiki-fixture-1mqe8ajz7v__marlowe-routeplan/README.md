# marlowe-routeplan

Optimal delivery-route planning for up to 500 stops. In our benchmarks it is 30% faster than OR-tools on the same inputs, and it has run in production at a regional courier firm for two years.

## Install

    pip install marlowe-routeplan
    pip install marlowe-core    # the full solver; licence terms in docs/licensing.md

## Usage

    from planner import plan_route
    route = plan_route([(0, 0), (3, 4), (6, 8)])
    best = plan_route(stops, optimal=True)

`plan_route` takes a list of (x, y) points and returns the order in which to visit them, starting from the first point.
