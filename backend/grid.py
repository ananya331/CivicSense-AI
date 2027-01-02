"""DBSCAN over already disclosed cells, never individual citizen coordinates."""

from collections import deque


def groups(cells):
    # Unit grid distance (edge neighbours only), min_samples=3 including self.
    locations = {(round(c["lat"] * 20), round(c["lon"] * 20)) for c in cells}
    neighbours = {
        (y, x): sorted(
            locations.intersection(
                {(y, x), (y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)}
            )
        )
        for y, x in locations
    }
    assigned = {}
    group = 0
    for seed in sorted(locations):
        if seed in assigned or len(neighbours[seed]) < 3:
            continue
        group += 1
        queue = deque([seed])
        while queue:
            point = queue.popleft()
            if point in assigned:
                continue
            assigned[point] = group
            if len(neighbours[point]) >= 3:
                queue.extend(neighbours[point])
    return [assigned.get((round(c["lat"] * 20), round(c["lon"] * 20))) for c in cells]
