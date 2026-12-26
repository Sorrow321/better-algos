"""Exhaustive, randomized and heap-only checks of localized bands."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import inf
from random import Random

from baselines.dijkstra import dijkstra
from .scaled import BatchHeap, Gap, choose_width, scales, shortest_paths
from .check import mixed, wheel


def heaps(rng):
    for _ in range(150):
        n = rng.randrange(50, 701)
        queue = BatchHeap([inf] * n)
        ref = {}
        for i in range(n):
            value = rng.randrange(10000)
            ref[i] = value
            queue.improve(i, value)
            if i % 10 == 9:
                for _ in range(20):
                    u = rng.randrange(i+1)
                    if u in ref:
                        ref[u] -= rng.randrange(1, 1700)
                        queue.improve(u, ref[u])
                cut = rng.randrange(-2000, 9000)
                expected = {u for u in ref if ref[u] < cut}
                got = queue.take_below(cut)
                assert len(got) == len(expected) and set(got) == expected
                for u in got:
                    del ref[u]
                assert len(ref) == queue.size
                if ref:
                    assert ref[queue.smallest] == min(ref.values())
        assert set(queue.take_below(inf)) == set(ref)
        assert not queue.size


def selection(rng):
    for i in range(360):
        n = rng.randrange(1, 1200)
        maximum = [rng.randrange(2**(i % 40)) for _ in range(n)]
        g = min((x for x in maximum if x), default=1)
        cap = rng.randrange(2**(i % 47))
        if i % 5 == 0:
            off = rng.randrange(2026)
            maximum = [Gap(x+off, off) for x in maximum]
            g = Gap(g+off, off)
        levels = scales(maximum, g, cap, n)
        budget = n * rng.randrange(1, 4)
        ordered = sorted(maximum, reverse=True)
        brute = min(max(g, floor, ordered[a] if a < n else g)
                    for j, floor in levels for a in [4*budget//j])
        assert choose_width(maximum, g, levels, budget) == brute


def verify(g, source, rng):
    best = dijkstra(g, source)[0]
    for split in (False, True):
        result = shortest_paths(g, source, split=split)
        assert result == best, (g, source, split, best, result)
    fixed = Fraction(rng.randrange(1, 50), rng.randrange(1, 9)), rng.randrange(6)
    assert shortest_paths(g, source, split=False, override=fixed) == best


def two_scales():
    from .bands import shortest_paths as old
    k = 4096
    h = (k+11)//12
    g = [[] for _ in range(h+2*k+1)]
    for i in range(h):
        g[i].append((i+1, 1))
    a = list(range(k))
    for u, r in [(0, 0), (h, 1)]:
        Random(181+r).shuffle(a)
        for i, w in enumerate(a):
            g[u].append((h+1+i+r*k, w+(1 if r else 10)*k))
    answer = dijkstra(g, 0)[0]
    before, after = {}, {}
    assert old(g, stats=before) == answer
    assert shortest_paths(g, stats=after, split=False) == answer
    print(len(g), "vertices, prior final trial", before["far"], before["repaired"],
          "after", after)


def main():
    rng = Random(32179)
    two_scales()
    heaps(rng)
    selection(rng)
    count = 0
    arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for mask in product((None, 0, 1, 13), repeat=6):
        g = [[], [], []]
        for (u, v), w in zip(arcs, mask):
            if w is not None:
                g[u].append((v, w))
        for source in range(3):
            verify(g, source, rng)
            count += 1
    for i in range(1600):
        n = rng.randrange(1, 80)
        g = [[] for _ in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(11)):
                v = rng.randrange(n)
                w = rng.randrange(46)
                if i % 4 == 0:
                    w = Fraction(w, rng.randrange(1,7))
                if i % 9 == 0 and rng.random() < .33:
                    w = 1 << 500
                g[u].append((v,w))
        verify(g, rng.randrange(n), rng)
        count += 1
    for g in (mixed(512),wheel(512)):
        verify(g, 0, rng)
        count += 1
    g = [[(i, 100000 + i) for i in range(1, 4097)]] + [[] for _ in range(4096)]
    stats = Counter()
    assert shortest_paths(g, 0, split=False, override=(8192, 1), stats=stats) == dijkstra(g, 0)[0]
    assert stats['max_batch'] == 4096
    print(count, 'graph/source cases in three modes, 150 heaps, 360 scale checks and batch', stats['max_batch'])


if __name__ == '__main__':
    main()
