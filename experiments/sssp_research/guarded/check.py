"""Tests for guarded DFS, including short-group returns and forced collisions."""
from collections import Counter
from fractions import Fraction
from functools import partial
from itertools import product
from random import Random

from ..batched import finish, TOP
from ..check import verify
from ..intermediate.audit import Audit, canonical
from .solver import GuardedSearch, Index, guarded_sssp, simplify, tree_ports


class Audited(Audit, GuardedSearch):
    def valid_stop(self, tree, forest):
        if super().valid_stop(tree, forest):
            return True
        # The additional reason for stopping must have produced a graph
        # cycle or a second edge to a previously retained endpoint.
        return any(v in tree and tree[v] != u and tree[u] != v
                   for u in tree for v, _ in self.g[u])


def check_index(rng):
    count = 0
    for n in range(2, 35):
        graph = [[(v, rng.randrange(5)) for v in range(n) if v != u and rng.random() < .33]
                 for u in range(n)]
        rows = [sorted((w, v) for v, w in row) for row in graph]
        for limit in (1, 3, 7):
            index = Index(rows, limit, Counter())
            for source in range(n):
                labels, order = canonical(graph, source)
                assert list(index.near[source]) == order[:limit]
                states = {source: (source, source)}
                for v in order[1:]:
                    p = labels[v][-1]
                    slot = next(i for i, (_, x) in enumerate(rows[p]) if x == v)
                    state = states[p]
                    assert index.mask[state] >> slot & 1
                    assert index.short[p, p] >> slot & 1
                    if p != source:
                        assert index.short[labels[p][-1], p] >> slot & 1
                    states[v] = index.step[state][slot]
                    assert states[v] is not None
                    count += 1
    print('Canonical edge tests', count)


def incidence(p):
    # A leading tree with p^2 leaves followed by p^2 point sinks.
    g = [[] for _ in range(3*p*p-1)]
    for u in range(p*p-1):
        g[u] = [(2*u+1, 0), (2*u+2, 0)]
    for i in range(p*p):
        a, b = divmod(i, p)
        g[p*p-1+i] = [(2*p*p-1+p*x+(a*x+b) % p, 1) for x in range(p)]
    return g


def check_incidence():
    for p in (3, 5, 7, 11):
        graph = incidence(p)
        k = len(graph)+1
        tuning = (k, k, 3*(3*k+1))
        stats = Counter()
        run = GuardedSearch(graph, stats, tuning)
        run.d[0] = (0, 0, 0, -1)
        tree, out = run.local(0, run.d[0], TOP, {})
        assert tree is None and len(out) == len(graph)
        assert stats['tested_slots'] == len(graph)-1
        print('p', p, 'incidences', p**3, 'point proposals after setup',
              stats['tested_slots'] - (2*p*p-2))


def check_obstructions():
    g = [[(1, 0), (2, 1)], [(3, 0)], [(4, 0)], [(5, 9)], [(5, 0)], []]
    g += [[] for _ in range(2600)]
    for limit in (1, 20):
        stats = Counter()
        d, _ = guarded_sssp(g, 0, stats=stats, limit=limit, tuning=(7, 7, 66))
        assert d[5] == 1
        assert bool(stats["small_groups"]) == (limit == 1)
    # The low chain takes all 2k nearest slots. The two-hop table
    # handles a short diamond, while a longer one can still collide.
    k = 7
    for size in (4, 6):
        g = [[(1, 1), (2, 2), (size, 0)]]
        if size == 6:
            g += [[(3, 0)], [(4, 0)]]
        g += [[(size-1, 5)], [(size-1, 0)], []]
        g += [[(u+1, 0)] for u in range(size, size+2*k)] + [[]]
        run = GuardedSearch(g, Counter(), (k, k, 3*(3*k+1)))
        run.d[0] = (12, 1, 0, -1)
        for v in range(size, len(g)):
            run.d[v] = (0, v, v, v-1)
        assert 1 not in run.table.near[0] and 2 not in run.table.near[0]
        tree, out = run.local(0, run.d[0], TOP, {})
        if size == 6:
            assert tree is not None and out is None and run.stats['collision']
            blocks = [0]*size + list(range(1, len(g)-size+1))
            run = GuardedSearch(g, Counter(), (k, k, 3*(3*k+1)), blocks=blocks)
            run.d[0] = (12, 1, 0, -1)
            for v in range(size, len(g)):
                run.d[v] = (0, v, v, v-1)
            tree, out = run.local(0, run.d[0], TOP, {})
            assert tree is None and len(out) == size and run.d[5][0] == 14
        else:
            assert tree is None and len(out) == size and run.d[3][0] == 14
    print('Short group and hidden two- and three-hop diamond tests passed')


def check_supports(counts):
    rng = Random(921983)
    for trial in range(48):
        n = rng.randrange(160, 481)
        edges = {(0 if trial % 2 else rng.randrange(v), v) for v in range(1, n)}
        if trial >= 24:
            while len(edges) < 2*n:
                edges.add(tuple(sorted(rng.sample(range(n), 2))))
        g = [[] for _ in range(n)]
        for u, v in sorted(edges):
            bits = 3 if trial % 3 == 0 else rng.randrange(1, 4)
            if bits & 1:
                g[u].append((v, rng.randrange(7)))
            if bits & 2:
                g[v].append((u, rng.randrange(7)))
        degree = 3 + trial % 5
        routed = tree_ports(g, degree)
        support = [set() for _ in routed]
        for u, row in enumerate(routed):
            for v, _ in row:
                support[u].add(v)
                support[v].add(u)
        assert max(map(len, support)) <= degree
        assert sum(map(len, support)) == 2*(len(edges) + len(routed) - n)
        stats = Counter()
        verify(g, rng.randrange(n), (5, 5, 48), stats,
               partial(guarded_sssp, degree=degree, limit=1))
        if trial < 24:
            assert stats['collision'] == 0
            # Turn off the path index and inspect an entire reachable tree.
            k = len(routed)+1
            run = GuardedSearch(routed, Counter(), (k, k, 3*(3*k+1)), 1)
            run.d[0] = (0, 0, 0, -1)
            tree, reached = run.local(0, run.d[0], TOP, {})
            assert tree is None and set(reached) == set(canonical(routed, 0)[1])
            if trial % 3 == 0:
                assert run.stats['backtracks'] == len(routed)-1
        counts.update(stats)
    print('Paired port tests passed on 24 trees and 24 cyclic supports')


def check_blocks(counts):
    rng = Random(48315)
    for i in range(32):
        # Internal arcs are adversarial. Cross-block edges first form a
        # tree, then become unrestricted in the last 16 instances.
        width = 3 + i % 4
        num_blocks = 256 if i % 4 == 1 else 108
        n = num_blocks*width
        blocks = [u//width for u in range(n)]
        g = [[] for _ in blocks]
        for u in range(n):
            for v in range(u//width*width, (u//width+1)*width):
                if u != v and (i % 2 or rng.random() < .7):
                    g[u].append((v, rng.randrange(4)))
        for b in range(1, num_blocks):
            u = rng.randrange(b*width) if i % 3 else 0
            v = b*width + rng.randrange(width)
            g[u].append((v, rng.randrange(4)))
            g[v].append((u, rng.randrange(4)))
        if i >= 16:
            for u in range(n):
                for _ in range(2):
                    g[u].append((rng.randrange(n), rng.randrange(5)))
        params = (width, width, 3*(3*width+1))
        degree = width + 1
        stats = Counter()
        verify(g, 0, params, stats, partial(guarded_sssp, degree=degree,
                                           blocks=blocks, limit=1))
        if i in (3, 8, 19, 24):
            verify(g, n-1, None, counts, partial(guarded_sssp, blocks=blocks))
        if i % 4 == 1:
            assert stats['root'] > 0
            run = Audited(tree_ports(simplify(g), degree, blocks), counts,
                          params, 1, blocks)
            run.prepare(0)
            finish(run, g, 0)
        if i < 16:
            assert not stats['collision']
            routed = tree_ports(simplify(g), degree, blocks)
            k = len(routed)+1
            run = GuardedSearch(routed, Counter(), (k, k, 3*(3*k+1)), 1, blocks)
            run.d[0] = (0, 0, 0, -1)
            tree, out = run.local(0, run.d[0], TOP, {})
            assert tree is None and set(out) == set(canonical(routed, 0)[1])
        counts.update(stats)
    print('Block tests passed on 16 tree quotients and 16 cyclic quotients')


def main():
    rng = Random(862123)
    check_index(rng)
    check_incidence()
    check_obstructions()
    counts = Counter()
    check_supports(counts)
    check_blocks(counts)
    arcs = [(u, v) for u in range(3) for v in range(3) if u != v]
    for weights in product((None, 0, 1), repeat=6):
        g = [[], [], []]
        for (u, v), w in zip(arcs, weights):
            if w is not None:
                g[u].append((v, w))
        for source in range(3):
            verify(g, source, None, counts, guarded_sssp)
    for i in range(126):
        n = rng.randrange(155, 521)
        g = [[((u+1) % n, rng.randrange(3))] for u in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(1, 8)):
                v = rng.randrange(n) if i % 3 else (u+rng.randrange(9)) % n
                w = rng.randrange((1, 4, 13, 500)[i % 4])
                if i % 17 == 0:
                    w = Fraction(w, rng.randrange(1, 9))
                g[u].append((v, w))
        d = rng.choice((4, 5, 8))
        k = rng.choice((2, 3, 4, 5))
        params = k, k, 3*(3*k+1)
        s = rng.randrange(n)
        limit = rng.choice((1, 2, 2*k))
        verify(g, s, params, counts, partial(guarded_sssp, degree=d, limit=limit))
        if i % 7 == 0:
            run = Audited(tree_ports(simplify(g), d), counts, params, limit)
            run.prepare(s)
            finish(run, g, s)
    for cost in (0, 13, 51):
        n = 4110
        g = [[] for _ in range(n)]
        for x in range(0, n, 6):
            g[x] = [(x+1, 0), (x+2, 1)]
            g[x+1] = [(x+3, 0)]
            g[x+2] = [(x+4, 0)]
            g[x+3] = [(x+5, cost)]
            g[x+4] = [(x+5, 0)]
            g[x+5] = [((x+6) % n, 3)]
        # Keep the first collision inside a small tree and test both long
        # chains of diamonds and a single isolated diamond.
        if cost == 51:
            g[5] = []
        params = (7, 7, 66)
        verify(g, 0, params, counts, partial(guarded_sssp, degree=4, limit=1))
        run = Audited(tree_ports(g, 4), counts, params, 1)
        run.prepare(0)
        finish(run, g, 0)
    for name in ('partial', 'base_partial', 'collision', 'low_deletions', 'small_groups'):
        assert counts[name] > 0, name
    print('Full solver checks', counts)


if __name__ == '__main__':
    main()
