"""Run python -B -m experiments.sssp_research.linearclasses.check."""
from collections import deque
from fractions import Fraction as F
from itertools import product
from math import inf
from random import Random

from baselines.dijkstra import dijkstra
from ..adaptive.repair import shortest_paths as old_repair
from .bands import _prepare, shortest_paths, shortest_path_tree


def verify(g, s, **opts):
    stats = {}
    d = shortest_paths(g, s, stats=stats, **opts)
    assert d == dijkstra(g, s)[0], (g, s, d)
    parents = shortest_path_tree(g, d, s)
    edges, maximum, _ = _prepare(g, s)
    assert stats["far"] <= sum(x > stats["width"] for x in maximum)
    # Independently recover the minimum number of final same-band edges
    # on a shortest path using BFS of the tight subgraph in each band.
    label = [-1] * len(g)
    internal = [inf] * len(g)
    internal[s] = 0
    for i, (a, b, size, wrong, peak) in enumerate(stats["bands"]):
        vertices = [u for u in range(len(g)) if a <= d[u] < b]
        assert len(vertices) == size and peak <= len(wrong)
        for u in vertices:
            assert label[u] == -1
            label[u] = i
    by_band = [[] for _ in stats["bands"]]
    for u, row in enumerate(edges):
        if d[u] == inf:
            continue
        assert label[u] >= 0 and (u == s or parents[u] is not None)
        by_band[label[u]].append(u)
        for v, w in row:
            if d[u] + w == d[v] and label[u] != label[v]:
                internal[v] = 0
    for i, vertices in enumerate(by_band):
        q = deque(v for v in vertices if internal[v] == 0)
        while q:
            u = q.popleft()
            for v, w in edges[u]:
                if label[v] == i and internal[v] == inf and d[u] + w == d[v]:
                    internal[v] = internal[u] + 1
                    q.append(v)
        assert all(internal[u] < inf for u in vertices)
        expected = {u for u in vertices if internal[u] > stats["rounds"]}
        assert expected == set(stats["bands"][i][3])
    return stats


def wheel(k):
    g = [[(1, 20), (2, 28)], [(3, F(1, 10))], [(0, 12)]] + [[] for _ in range(k)]
    ranks = list(range(1, k + 1))
    Random(922).shuffle(ranks)
    for i in range(k):
        t = F(i + 1, k + 1)
        g[0].append((3 + i, 27 + t))
        g[2].append((3 + i, 1 + F(ranks[i], k + 1)))
        g[3+i] = [(2, 3 + t if i else F(1, 5)), (3 + (i+1) % k, 4+t)]
    return g


def mixed(k):
    # A chain and two independent sets of leaves at conflicting scales.
    s = 0
    n = 3*k + 1
    g = [[] for _ in range(n)]
    perm = list(range(k))
    Random(725).shuffle(perm)
    for i, x in enumerate(perm):
        g[i].append((i + 1, 1))
        g[k].append((k + 1 + i, k + x))
        g[s].append((2*k + 1 + i, 10*k + x))
    return g


def report(g):
    stats = verify(g, 0)
    print(len(g), "vertices", {k:v for k, v in stats.items() if k != 'bands'})
    return stats


def main():
    rng = Random(20261226)
    count = 0
    arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for weights in product((None, 0, 1, 4), repeat=6):
        g = [[], [], []]
        for (u, v), w in zip(arcs, weights):
            if w is not None:
                g[u].append((v, w))
        for s in range(3):
            verify(g, s, width=(1, 2, 4)[s], rounds=s)
            count += 1
    for i in range(1400):
        n = rng.randrange(1, 70)
        g = [[] for _ in range(n)]
        for _ in range(rng.randrange(10 * n)):
            w = rng.choice((0, 1, 2, 3, 7, 12, 50, 10**100))
            if i % 5 == 0:
                w = F(w, rng.randrange(1, 20))
            g[rng.randrange(n)].append((rng.randrange(n), w))
        s = rng.randrange(n)
        verify(g, s)
        verify(g, s, width=rng.randrange(1, 11), rounds=rng.randrange(5))
        count += 2
    g = wheel(512)
    old = {}
    old_repair(g, 0, old)
    print("Prior heap extractions", old["extractions"])
    stats = report(g)
    assert old["extractions"] == 512 and not stats["repaired"] and not stats["far"]
    obstacle = report(mixed(512))
    assert obstacle["attempts"] > 1
    print(count + 2, "distance and exact repair-set checks passed")


if __name__ == "__main__":
    main()
