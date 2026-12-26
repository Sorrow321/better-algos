"""Check the two lower-bound constructions at small recursion parameters."""
from collections import Counter
from random import Random
from ..batched import finish
from .solver import ColorSearch


class Trace(ColorSearch):
    def solve(self, sources, hi, j):
        if not hasattr(self, 'levels'):
            self.levels = [[] for _ in self.cap]
        beta, done, q = super().solve(sources, hi, j)
        self.levels[j].append((len(sources), done))
        return beta, done, q


def cores(q, rng):
    g = [[] for _ in range(q * 4)]
    rank = list(range(q * 3))
    rng.shuffle(rank)
    for i in range(q):
        if i:
            g[i - 1].append((i, 0))
    # Multiply all weights by a common factor for exact integer tests.
    scale = 3 * q + 1
    for i, r in enumerate(rank):
        g[i // 3].append((q+i, scale + r + 1))
        g[q+i].append((0 if i == 3*q-1 else i // 3, 3 * scale))
    return g


def chain(q):
    g = [[] for _ in range(4*q)]
    for i in range(1, len(g)):
        g[i - 1].append((i, 0))
        if i < 3*q:
            g[i].append((i - 1, 3))
    g[-1].append((0, 3))
    return g


def check_connected(g):
    out, rev = [[] for _ in g], [[] for _ in g]
    for u, row in enumerate(g):
        for v, _ in row:
            out[u].append(v)
            rev[v].append(u)
    for adj in (out, rev):
        assert max(map(len, adj)) <= 4
        reached, order = {0}, [0]
        for u in order:
            for v in adj[u]:
                if v not in reached:
                    reached.add(v)
                    order.append(v)
        assert len(reached) == len(g)


def run():
    rng = Random(63)
    for q in (275, 1041, 3107):
        for t, k, base in [(2, 2, 21), (3, 3, 30)]:
            a = cores(q, rng)
            b = chain(q)
            check_connected(a)
            check_connected(b)
            assert sum(map(len, a)) == sum(map(len, b)) == 7*q-1
            tree = Trace(a, Counter(), (t,k,base))
            d, _ = finish(tree, a, 0)
            leafkeys = [d[v] for _, batch in tree.levels[-2] for v in batch if v >= q]
            assert len(leafkeys) == 3*q
            previous = 0
            for _, batch in tree.levels[-2]:
                keys = [d[v] for v in batch if v >= q]
                if keys:
                    assert min(keys) > previous
                    previous = max(keys)
            path = Trace(b, Counter(), (t,k,base))
            assert finish(path, b, 0)[0] == [0] * len(b)
            for level in path.levels:
                assert all(size == 1 for size, _ in level)
                assert [v for _, batch in level for v in batch][:4*q-k] == list(range(4*q-k))
            print("N", 4*q, "depth", len(path.levels)-1, "leaf family root batches",
                  len(tree.levels[-2]), "path appearances", sum(len(batch)
                  for level in path.levels for _, batch in level))


if __name__ == "__main__":
    run()
