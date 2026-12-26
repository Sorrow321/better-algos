"""Differential and certificate checks. Run from any directory with python -B."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from baselines.dijkstra import dijkstra
if __package__:
    from .batched import batched_sssp
    from .blocks import Blocks
else:
    from batched import batched_sssp
    from blocks import Blocks


def verify(g, s, tuning, totals, solver=batched_sssp):
    stats = Counter()
    d, p = solver(g, s, tuning=tuning, stats=stats)
    assert d == dijkstra(g, s)[0], (s, tuning, d, g)
    children = [[] for _ in d]
    for u, row in enumerate(g):
        for v, w in row:
            assert d[v] <= d[u] + w
            if p[v] == u and d[u] + w == d[v]:
                children[u].append(v)
    seen, q = {s}, [s]
    for u in q:
        for v in children[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    assert p[s] == -1 and d[s] == 0
    assert all((i in seen) == (d[i] < float('inf')) for i in range(len(g)))
    assert all(p[i] == -1 for i in range(len(g)) if i not in seen)
    totals.update(stats)
    totals["cases"] += 1


def check_blocks(rng):
    stats = Counter()
    for m in (1, 3, 8, 32, 73):
        q = Blocks(m, stats)
        ref = {}
        for i in range(12000):
            v = rng.randrange(600)
            key = (rng.randrange(-5000, 5000), v)
            q.put(v, key)
            ref[v] = min(key, ref.get(v, key))
            if len(ref) > 500 or rng.random() < 0.5 / m:
                pulled, cut = q.pull((10000,))
                assert set(pulled) == set(sorted(ref, key=ref.get)[:m])
                for u in pulled:
                    del ref[u]
                assert cut == min(ref.values(), default=(10000,))
                if rng.random() < 0.4:
                    pre = {}
                    for _ in range(rng.randrange(m * 2)):
                        w = rng.randrange(600)
                        pre[w] = (cut[0] - rng.randrange(1, 100), w)
                    q.prepend([{w: pre[w]} for w in sorted(pre, key=pre.get)], cut)
                    ref.update(pre)
        while ref:
            pulled, cut = q.pull((10000,))
            assert set(pulled) == set(sorted(ref, key=ref.get)[:m])
            for v in pulled:
                del ref[v]
        assert not q.loc
    print("Queue checks passed", stats)


def main():
    rng = random.Random(12871)
    check_blocks(rng)
    totals = Counter()
    tiny = (2, 2, 7)
    arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for mask in product((None, 0, 1), repeat=len(arcs)):
        g = [[], [], []]
        for (u, v), w in zip(arcs, mask):
            if w is not None:
                g[u].append((v, w))
        for s in range(3):
            verify(g, s, tiny, totals)
    for i in range(750):
        tuning = [tiny, (2, 2, 14), (3, 3, 10), (4, 4, 13)][i % 4]
        n = rng.randrange(61, 400)
        g = [[] for _ in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(1, 10)):
                v = rng.randrange(n)
                w = rng.randrange([1, 2, 11, 10000][i // 4 % 4])
                if i % 37 == 0:
                    w = Fraction(w, rng.randrange(1, 14))
                g[u].append((v, w))
        verify(g, rng.randrange(n), tuning, totals)
    for n in (4100, 9000):
        path = [[((u+1) % n, u % 4)] for u in range(n)]
        star = [[(v, n - v) for v in range(1, n)]] + [[(0, 0)] for _ in range(1, n)]
        for g in (path, star):
            for tuning in (tiny, None):
                verify(g, 0, tuning, totals)
    print("Shortest-path and tree checks passed", totals)
    for event in ('partial', 'base_partial', 'split', 'merge', 'finite_cut', 'contact', 'stale'):
        assert totals[event] > 0, event


if __name__ == '__main__':
    main()
