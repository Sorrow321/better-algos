"""Run with python -B check.py. Only the standard library is used."""

from fractions import Fraction as F
from heapq import heappop, heappush
from itertools import product
from math import inf
from random import Random

if __package__:
    from .repair import _Queue, _bounds, shortest_paths, shortest_path_tree
else:
    from repair import _Queue, _bounds, shortest_paths, shortest_path_tree


def reference(graph, source):
    d = [inf] * len(graph)
    d[source] = 0
    heap = [(0, source)]
    while heap:
        distance, u = heappop(heap)
        if distance == d[u]:
            for v, w in graph[u]:
                candidate = distance + w
                if candidate < d[v]:
                    d[v] = candidate
                    heappush(heap, (candidate, v))
    return d


def verify(graph, source):
    stats = {}
    d = shortest_paths(graph, source, stats)
    assert d == reference(graph, source), (graph, source, d)
    _, lower, upper = _bounds(graph, source)
    assert all(lo <= x <= hi for lo, x, hi in zip(lower, d, upper))
    assert stats["extractions"] <= stats["wrong_initial"]
    for (size, roots, pops), peak in zip(stats["cyclic_components"], stats["queue_peaks"]):
        assert 0 <= peak <= pops <= roots <= size

    # A tight spanning tree plus all Bellman inequalities certify optimality.
    parents = shortest_path_tree(graph, d, source)
    children = [[] for _ in graph]
    for v, entry in enumerate(parents):
        if v == source or d[v] == inf:
            assert entry is None
        else:
            u, i = entry
            target, w = graph[u][i]
            assert target == v and d[u] + w == d[v]
            children[u].append(v)
    order = [source]
    for u in order:
        order.extend(children[u])
        for v, w in graph[u]:
            assert d[v] <= d[u] + w
    assert len(order) == sum(x != inf for x in d)
    return stats


def wheel(k, *, hard=False):
    """k leaves, one hub, a cheap entry, and a source with large direct costs.

    Switching only the ring weights makes every leaf an internal merge.
    """
    assert k >= 3
    s, a, p = 0, 1, 2
    leaves = list(range(3, 3 + k))
    graph = [[] for _ in range(3 + k)]
    graph[s] = [(a, 20), (p, 28)]
    graph[a] = [(leaves[0], F(1, 10))]
    graph[p] = [(s, 12)]
    ranks = list(range(1, k + 1))
    Random(922).shuffle(ranks)
    for i, v in enumerate(leaves):
        t = F(i + 1, k + 1)
        graph[s].append((v, 27 + t))
        graph[p].append((v, 1 + F(ranks[i], k + 1)))
        graph[v] = [
            (p, 3 + t if i else F(1, 5)),
            (leaves[(i + 1) % k], (4 if hard else 9) + t),
        ]
    return graph


def check_queue():
    """Stress cascading cuts, equal keys, and delayed insertions."""
    rng = Random(127)
    for _ in range(100):
        n = 160
        q = _Queue([inf] * n)
        live = {}
        for i in range(n):
            live[i] = rng.randrange(500)
            q.improve(i, live[i])
            if i % 3 == 0:
                expected = min(live.values())
                assert live.pop(q.pop()) == expected
            for _ in range(6):
                if live:
                    v = rng.choice(list(live))
                    live[v] -= rng.randrange(1, 300)
                    q.improve(v, live[v])
        while live:
            expected = min(live.values())
            assert live.pop(q.pop()) == expected
        assert not q.roots


def main():
    check_queue()
    count = 0
    arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for values in product((None, 0, 1, 3), repeat=len(arcs)):
        graph = [[], [], []]
        for (u, v), w in zip(arcs, values):
            if w is not None:
                graph[u].append((v, w))
        for s in range(3):
            verify(graph, s)
            count += 1

    rng = Random(716)
    for i in range(2000):
        n = rng.randrange(1, 55)
        graph = [[] for _ in range(n)]
        for _ in range(rng.randrange(12 * n)):
            w = rng.randrange(20)
            if i % 7 == 0:
                w = F(w, rng.randrange(1, 14))
            graph[rng.randrange(n)].append((rng.randrange(n), w))
        verify(graph, rng.randrange(n))
        count += 1

    # A cycle forced through a single cheap entry, beyond recursion limits.
    n = 4000
    graph = [[] for _ in range(n)]
    graph[0] = [(1, 1)] + [(v, 10**1000) for v in range(2, n)]
    graph[1] = [(2, 1)]
    for v in range(2, n):
        graph[v] = [(v + 1 if v < n - 1 else 2, v % 2)]
    assert verify(graph, 0)["cyclic_components"] == [(n - 2, 1, 0)]
    count += 1

    for k in (3, 40, 512):
        for hard in (False, True):
            stats = verify(wheel(k, hard=hard), 0)
            roots = k + 1 if hard else 1
            extractions = k if hard else 1
            assert stats["cyclic_components"] == [(k + 1, roots, extractions)]
            assert stats["queue_peaks"] == [k - 1 if hard else 1]
            assert stats["wrong_initial"] == k + 1
            print(f"k={k}, hard={hard}, {stats}")
            count += 1
    print(f"Passed {count} graph/source cases and 100 heap stress tests.")


if __name__ == "__main__":
    main()
