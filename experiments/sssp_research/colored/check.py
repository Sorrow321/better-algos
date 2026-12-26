"""Differential tests of color-restricted lookahead and the complete recursion."""
from collections import Counter
from fractions import Fraction
from functools import partial
from itertools import product
from random import Random

from ..batched import finish, ports
from ..check import verify
from ..intermediate.audit import Audit
from ..intermediate.check_forest import check
from .solver import ColorSearch, ColorTables, Lookahead, color_sssp, simplify


class Audited(Audit, ColorSearch):
    def __init__(self, graph, stats, tuning, b, s):
        ColorSearch.__init__(self, graph, stats, tuning, b, s)


def rejected_visits():
    """A search can pay for many visits even if it accepts only its root."""
    j = 13
    graph = [[(v, 20) for v in range(1, j+1)]] + [[] for _ in range(j)]
    for contact in (False, True):
        counts = Counter()
        run = ColorSearch(graph, counts, (16, 15, 138), 4, 2)
        run.d = [(10, 1, 0, -1)] + [(25, 2, v, 0) for v in range(1, j+1)]
        tree, accepted = run.local(0, (10,), (100,), {j} if contact else set())
        assert counts["extractions"] == counts["rejected"] == j
        assert not counts["deleted"]
        if contact:
            assert len(tree) == j+1 and tree[j] == 0 and accepted is None
        else:
            assert tree is None and accepted == [0]


def local_cases():
    rng, totals = Random(40275), Counter()
    for t in range(410):
        n = rng.randrange(7, 49)
        p = rng.choice((0.17, 0.35, 0.8, 1))
        cap = rng.choice((1, 2, 5, 37))
        rows = [sorted((rng.randrange(cap), v) for v in range(n)
                       if u != v and rng.random() < p) for u in range(n)]
        tables = ColorTables(rows, rng.choice((1, 2, 3, 4, 6)), totals)
        for i in range(9):
            root = rng.randrange(n)
            tables.live[:] = [(1 << len(row)) - 1 for row in rows]
            if i == 2:
                tables.live[:] = [r & rng.getrandbits(n) for r in tables.live]
            lo = rng.randrange(3)
            hi = lo + rng.randrange(1, cap * 2 + 4)
            label = [(rng.randrange(10), 1, v, root) if i % 2 else (1000,)
                     for v in range(n)]
            label[root] = (lo, 0, root, -1)
            k = n + 1 if i % 2 == 0 else rng.randrange(2, n + 3)
            stop = {rng.randrange(n)} - {root} if i == 7 else set()
            check(tables, root, label, (lo,), (hi,), stop, k,
                  rng.choice((1, 2, 4, 8)), totals, engine=Lookahead)
    print("Local checks", totals)
    for event in ("translations", "frozen", "binary_merges", "contact", "deleted", "stale"):
        assert totals[event] > 0, event
    assert totals['watch_advances'] > totals['extractions']


def full_cases():
    rng, counts = Random(1961), Counter()
    for weights in product((None, 0, 1), repeat=6):
        g = [[], [], []]
        for (u, v), w in zip(((u, v) for u in range(3) for v in range(3) if u != v), weights):
            if w is not None:
                g[u].append((v, w))
        for source in range(3):
            verify(g, source, None, counts, color_sssp)
    for i in range(180):
        n = rng.randrange(210, 950)
        degree = rng.choice((4, 6, 9, 12))
        tuning = rng.choice(((2, 2, 21), (3, 3, 30), (4, 4, 39), None))
        g = [[((u + 1) % n, rng.randrange(3))] for u in range(n)]
        cap = (1, 2, 15, 1000)[i % 4]
        for u, row in enumerate(g):
            block = u // 24 * 24
            for _ in range(rng.randrange(3, 10)):
                v = (block + rng.randrange(24)) % n if i % 5 else rng.randrange(n)
                w = rng.randrange(cap)
                if i % 11 == 0:
                    w = Fraction(w, rng.randrange(1, 8))
                row.append((v, w))
        source = rng.randrange(n)
        b, s = rng.choice((2, 4)), rng.choice((1, 2, 3))
        solver = partial(color_sssp, degree=degree, b=b, s=s)
        verify(g, source, tuning, counts, solver)
        if i % 9 == 0:
            run = Audited(ports(simplify(g), degree), counts, (2, 2, 21), b, s)
            run.prepare(source)
            finish(run, g, source)
    # Long runs force nonbase partial returns, including stale-key deletion.
    for n in (3500, 4800):
        g = [[(rng.randrange(n), rng.randrange(9)) for _ in range(6)] for _ in range(n)]
        for t in ((2, 2, 21), (3, 3, 30), None):
            verify(g, 0, t, counts, color_sssp)
    for event in ('partial', 'base_partial', 'merge', 'watch_advances', 'binary_merges'):
        assert counts[event] > 0, event
    print("Full and audit checks", counts)


if __name__ == '__main__':
    rejected_visits()
    local_cases()
    full_cases()
