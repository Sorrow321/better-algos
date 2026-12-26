"""Executable model of the proposed pair-mask algorithm in forest.md.

Small practical capacities force the recursion to run on test inputs. This
program tests semantics. Its Python data structures do not certify RAM costs.
"""
from collections import Counter
from math import ceil, inf, isqrt, log2

from ..batched import Search, finish, ports
from .engine import Batched, arc_key
from .packed import PackedTables
from .lazy import Lazy


def simplify(graph):
    out = []
    for u, row in enumerate(graph):
        best = {}
        for v, w in row:
            if not 0 <= v < len(graph) or not 0 <= w < inf:
                raise ValueError('expected valid endpoints and finite nonnegative weights')
            if v != u and w < best.get(v, inf):
                best[v] = w
        out.append(list(best.items()))
    return out


class PairSearch(Search):
    local_queue = Batched

    def __init__(self, graph, stats, tuning, table_type):
        super().__init__(graph, stats, tuning)
        if self.cap[0] < 3 * (3 * self.k + 1):
            raise ValueError("a nonbase batch must hold at least three entries")
        self.live = [None] * len(graph)
        self.cursor = [0] * len(graph)
        rows = [sorted((w, v) for v, w in row) for row in graph]
        self.table = table_type(rows)
        self.b = isqrt(self.k - 1) + 1

    def worklist(self, j):
        return Lazy(self.cap[j - 1] // (3 * self.k + 1), self.stats, self.live)

    def convert(self, current):
        queue = Lazy(1, self.stats, self.live)
        for v, key in current.items():
            queue.put(v, key)
        return queue

    def band(self, u, start, stop):
        """One static cursor across all scans of a completed tail."""
        row = self.table.rows[u]
        i = self.cursor[u]
        while i < len(row):
            key = arc_key(self.d[u], u, row[i])
            if key >= stop:
                break
            i += 1
            if start <= key:
                yield key[2], key
        self.stats['passed_arcs'] += i - self.cursor[u]
        self.cursor[u] = i

    def local(self, x, lo, hi, forest):
        tree = {x: None}
        accepted = [x]
        queue = self.local_queue(self.table, self.b, self.d, tree, lo, hi, self.stats)
        queue.activate(x)
        while True:
            if len(tree) % self.b == 0:
                queue.close()
            key = queue.best()
            if key is None:
                self.stats['exhaust'] += 1
                return None, accepted
            v, parent = key[2:]
            assert v not in tree
            tree[v] = parent
            ok = key <= self.d[v]
            if ok:
                self.d[v] = key
            else:
                self.stats['rejected'] += 1
            if v in forest or len(tree) == self.k:
                self.stats['contact' if v in forest else 'size_stop'] += 1
                return tree, None
            if ok:
                queue.activate(v)
                accepted.append(v)


def pair_sssp(graph, source, *, degree=None, tuning=None, stats=None, table_type=PackedTables):
    """Directed nonnegative adjacency lists to (distances, parents)."""
    if stats is None:
        stats = Counter()
    g = simplify(graph)
    n = len(g)
    if not 0 <= source < n:
        raise ValueError("invalid source")
    L = (n + 1).bit_length()
    a = (L + 1).bit_length()
    if degree is None:
        d = max(4, ceil(sum(map(len, g)) / n))
        degree = min(d, max(4, int((L / a) ** 0.375)))
    if degree < 4:
        raise ValueError("degree must be at least four")
    if tuning is None:
        # Scaled down for small graphs. The proof uses GZ's guarded capacities.
        k = max(3, ceil((L / (degree * a)) ** 0.4))
        t = max(k, ceil(k * (isqrt(k - 1) + 1) * a / 16))
        tuning = (t, k, max(3 * (3 * k + 1), t * t))
    run = PairSearch(ports(g, degree), stats, tuning, table_type)
    ans = finish(run, graph, source)
    assert not any(run.live)
    assert all(i == len(row) for i, row, key in zip(run.cursor, run.g, run.d)
               if key[0] < inf)
    return ans
