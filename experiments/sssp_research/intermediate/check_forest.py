"""Differential check of the local engine in forest.md with integer examples.

This tests the local data structure, not the GZ outer recursion or a RAM bound.
Masks are Python integers. The simulator evaluates a slot translation directly
and uses Python dicts instead of materializing the proposed RAM lookup tables.
"""

from collections import Counter
from itertools import product
from math import isqrt
from random import Random

if __package__:
    from .engine import Tables, Batched, arc_key
else:
    from engine import Tables, Batched, arc_key


def check(tables, root, initial, lower, upper, stop_set, k, b, stats, *, engine=Batched):
    label, visited, active = list(initial), {root}, [root]
    queue = engine(tables, b, label, visited, lower, upper, stats)
    initial_live = tables.live.copy()
    queue.activate(root)
    stats["searches"] += 1
    while len(visited) < k:
        if len(visited) % b == 0:
            queue.close()
        expected = min(
            (arc_key(label[u], u, slot)
             for u in active for i, slot in enumerate(tables.rows[u])
             if (initial_live[u] >> i) & 1 and slot[1] not in visited
             and label[slot[1]] >= lower),
            default=upper,
        )
        expected = expected if expected < upper else None
        got = queue.best()
        assert got == expected, (tables.rows, initial, root, lower, upper,
                                 stop_set, k, b, active, visited, got, expected)
        stats["comparisons"] += 1
        if got is None:
            stats["exhausted"] += 1
            return
        x = got[2]
        visited.add(x)
        accepted = got <= label[x]
        if accepted:
            label[x] = got
        else:
            stats["rejected"] += 1
        if x in stop_set or len(visited) == k:
            stats["contact" if x in stop_set else "at_limit"] += 1
            return
        if accepted:
            active.append(x)
            queue.activate(x)


def run():
    stats = Counter()
    # Every simple three-vertex digraph with each arc absent, zero or one.
    for weights in product((None, 0, 1), repeat=6):
        rows = [[] for _ in range(3)]
        for (u, v), w in zip(((u, v) for u in range(3) for v in range(3) if u != v), weights):
            if w is not None:
                rows[u].append((w, v))
        tables = Tables([sorted(row) for row in rows])
        for root in range(3):
            for cap in (0, 1, 5):
                for upper in (1, 3):
                    for b in (1, 2, 3):
                        label = [(cap, 1, v, 0) for v in range(3)]
                        label[root] = (0, 0, root, -1)
                        check(tables, root, label, (0,), (upper,), set(), 4, b, stats)
    rng = Random(20261226)
    for _ in range(650):
        n = rng.randrange(4, 37)
        p = rng.choice((0.15, 0.5, 0.9, 1.0))
        rows = [sorted((rng.randrange(5), v) for v in range(n)
                       if v != u and rng.random() < p) for u in range(n)]
        tables = Tables(rows)
        for _ in range(7):
            root = rng.randrange(n)
            k = rng.randrange(2, n + 3)
            b = rng.choice((1, 2, isqrt(k - 1) + 1))
            cap = rng.choice((4, 8, 100))
            lower = rng.randrange(3)
            label = [(rng.randrange(cap), rng.randrange(n), v, rng.randrange(n))
                     for v in range(n)]
            label[root] = (lower, 0, root, -1)
            upper = (lower + rng.randrange(1, 12),)
            stop = {rng.randrange(n)} - {root} if rng.random() < 0.3 else set()
            # Each test starts on an independently chosen live subgraph.
            tables.live = [(1 << len(row)) - 1 for row in rows]
            if rng.random() < 0.25:
                tables.live = [mask & rng.getrandbits(n) for mask in tables.live]
            check(tables, root, label, (lower,), upper, stop, k, b, stats)
    print(dict(stats))


if __name__ == "__main__":
    run()
