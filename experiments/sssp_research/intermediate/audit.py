"""Check intermediate states against canonical paths, not just final distances.

The oracle and the assertions are deliberately expensive. They are never
called by the actual solver. Run python -B -m experiments.sssp_research.intermediate.audit
"""
from collections import Counter
from heapq import heappush, heappop
from random import Random

from ..batched import TOP, finish, ports
from .solver import PairSearch, PackedTables, simplify


def canonical(g, s):
    keys = [TOP] * len(g)
    keys[s] = (0, 0, s, -1)
    heap, order = [keys[s]], []
    while heap:
        key = heappop(heap)
        d, h, u, _ = key
        if keys[u] != key:
            continue
        order.append(u)
        for v, w in g[u]:
            candidate = (d + w, h + 1, v, u)
            if candidate < keys[v]:
                keys[v] = candidate
                heappush(heap, candidate)
    return keys, order


class Audit(PairSearch):
    def prepare(self, source):
        self.opt, self.order = canonical(self.g, source)
        self.sons = [[] for _ in self.opt]
        for u in self.order[1:]:
            self.sons[self.opt[u][-1]].append(u)
        self.level_output = [set() for _ in self.cap]

    def valid_stop(self, tree, forest):
        return len(tree) == self.k or next(reversed(tree)) in forest

    def local(self, x, lo, hi, forest):
        self.stats['audit_local'] += 1
        assert self.opt[x] >= lo and x not in forest
        complete = self.d[x] == self.opt[x]
        tree, output = super().local(x, lo, hi, forest)
        if tree is not None:
            assert len(tree) <= self.k
            assert self.valid_stop(tree, forest)
            for v, p in tree.items():
                assert lo <= self.opt[v] < hi
                if p is not None:
                    assert any(z == v and (self.d[p][0] + w, self.d[p][1]+1, z, p) < hi
                               for z, w in self.g[p])
        elif complete:
            self.stats['audit_exhausted'] += 1
            required = [x]
            for u in required:
                assert u in output and self.d[u] == self.opt[u]
                required.extend(v for v in self.sons[u] if self.opt[v] < hi)
        return tree, output

    def solve(self, sources, hi, j):
        self.stats['audit_calls'] += 1
        opt = self.opt
        lo = min(self.d[v] for v in sources)
        assert lo == min(opt[v] for v in sources)
        targets, covered = set(), set()
        for u in self.order:
            if opt[u] >= hi:
                break
            p = opt[u][-1]
            if u in sources or p in targets:
                targets.add(u)
                assert p in covered or (u in sources and self.d[u] == opt[u])
                covered.add(u)
            else:
                assert self.d[u] == opt[u]
        beta, done, q = super().solve(sources, hi, j)
        assert lo < beta <= hi
        assert set(done) == {v for v in targets if opt[v] < beta}
        assert all(self.d[v] == opt[v] for v in done)
        assert self.level_output[j].isdisjoint(done)
        self.level_output[j].update(done)
        if beta < hi:
            assert len(done) >= 4 * self.t * self.cap[j]
        else:
            assert not q
        pending = {}
        if q:
            ent = q.root.next
            while ent is not q.root:
                assert self.live[ent.v] is ent and ent.v not in pending
                pending[ent.v] = ent.key
                ent = ent.next
        boundary = {v for u in done for v, w in self.g[u]}
        assert pending.keys() <= targets & (set(sources) | boundary)
        assert all(beta <= key < hi and key >= self.d[v] for v, key in pending.items())
        for v in set(sources).difference(done):
            assert pending[v] == self.d[v]
        for u in done:
            for v in self.sons[u]:
                if beta <= opt[v] < hi:
                    assert pending[v] == opt[v] == self.d[v]
        return beta, done, q


if __name__ == '__main__':
    rng, totals = Random(91734), Counter()
    for i in range(48):
        n = rng.randrange(350, 1250)
        deg = (4, 7, 11)[i % 3]
        tune = ((2, 2, 21), (3, 3, 30), (4, 4, 39), (5, 5, 48))[i % 4]
        k = (2, 8, 64)[i // 4 % 3]
        g = [[((u + 1) % n, rng.randrange(k))] for u in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(3, 11)):
                v = rng.randrange(n) if i % 2 else (u // 20 * 20 + rng.randrange(20)) % n
                g[u].append((v, rng.randrange(k)))
        s = rng.randrange(n)
        run = Audit(ports(simplify(g), deg), totals, tune, PackedTables)
        run.prepare(s)
        finish(run, g, s)
        for u, row in enumerate(run.table.rows):
            for j, (_, v) in enumerate(row):
                if not (run.table.live[u] >> j) & 1:
                    assert run.opt[v][-1] != u
    print("Canonical path audit passed", totals)
