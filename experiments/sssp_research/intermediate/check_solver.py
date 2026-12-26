"""Full recursion, pair masks, lazy merges and shortest-path tree checks."""
from collections import Counter
from fractions import Fraction
from functools import partial
from itertools import product
from random import Random

from ..check import verify
from .solver import pair_sssp


def main():
    rng = Random(47712)
    counts = Counter()
    fast = (2, 2, 21)
    for weights in product((None, 0, 1), repeat=6):
        g = [[], [], []]
        for (u, v), w in zip(((u, v) for u in range(3) for v in range(3) if u != v), weights):
            if w is not None:
                g[u].append((v, w))
        for s in range(3):
            verify(g, s, fast, counts, pair_sssp)
    for i in range(280):
        degree = rng.choice((4, 5, 6, 8, 11))
        tuning = rng.choice([fast, (3, 3, 30), (4, 4, 39), (5, 5, 48), None])
        n = rng.randrange(240, 720)
        weight_range = rng.choice((1, 2, 7, 10000))
        g = [[] for _ in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(11)):
                v, w = rng.randrange(n), rng.randrange(weight_range)
                if i % 19 == 0:
                    w = Fraction(w, rng.randrange(1, 8))
                g[u].append((v, w))
                if i % 17 == 0:
                    g[u].append((v, w + 1))
            if i % 3 == 0:
                g[u].append(((u + 1) % n, 1))
        verify(g, rng.randrange(n), tuning, counts, partial(pair_sssp, degree=degree))
    for n in (2400, 4800):
        graphs = [
            [[((u + j) % n, j % 2) for j in range(1, 8)] for u in range(n)],
            [[(i, n - i) for i in range(1, n)]] + [[(0, 0)] for _ in range(n - 1)],
            [[(rng.randrange(n), rng.randrange(4)) for _ in range(5)] for _ in range(n)],
            [[((u + 1) % n, 0)] for u in range(n)],
        ]
        for g in graphs:
            for tuning in (fast, (4, 4, 39)):
                verify(g, 0, tuning, counts, pair_sssp)
    for event in ('contact', 'replace', 'split', 'merge', 'closed', 'truncated',
                  'deleted', 'partial', 'base_partial', 'stale_removed'):
        assert counts[event] > 0, event
    print("End-to-end checks passed", counts)


if __name__ == "__main__":
    main()
