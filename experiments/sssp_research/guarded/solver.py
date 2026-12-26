"""Bounded recursion with precomputed path tests and no local priority queues.

Python tests exercise semantics. See README.md for the theoretical schedule,
including how to bound the per-vertex bookkeeping and preprocessing.
"""
from collections import Counter
from math import ceil, sqrt

from ..batched import TOP, finish, pieces
from ..colored.solver import TouchedHeap
from ..intermediate.engine import arc_key, least_bit
from ..intermediate.solver import PairSearch, simplify


def tree_ports(g, degree, blocks=None):
    """Attach both directions of a neighbor pair at the same two ports."""
    assert degree >= 3
    out = [[] for _ in g]
    ports = [{} for _ in g]
    for u, row in enumerate(g):
        for v, _ in row:
            ports[u][v] = ports[v][u] = None
    for u, neighbors in enumerate(ports):
        width = degree if len(neighbors) <= degree else degree - 2
        port = u
        order = neighbors
        if blocks is not None and len(neighbors) > degree:
            inside = [v for v in neighbors if blocks[u] == blocks[v]]
            if len(inside) > width:
                raise ValueError("increase degree to fit the internal neighbors")
            order = inside + [v for v in neighbors if blocks[u] != blocks[v]]
        for j, v in enumerate(order):
            if j and j % width == 0:
                child = len(out)
                out[port].append((child, 0))
                out.append([(port, 0)])
                port = child
            neighbors[v] = port
    for u, row in enumerate(g):
        for v, w in row:
            out[ports[u][v]].append((ports[v][u], w))
    return out


def first_keys(rows, start, count):
    """Truncated Dijkstra. Signature order includes hop count and predecessor."""
    q = TouchedHeap()
    q.improve(start, (0, 0, start, -1))
    settled = {}
    while q.roots and len(settled) < count:
        u = q.pop()
        key = settled[u] = q.key[u]
        for slot in rows[u]:
            candidate = arc_key(key, u, slot)
            v = candidate[2]
            if candidate < q.key.get(v, TOP):
                assert v not in settled
                q.improve(v, candidate)
    return settled


class BlockIndex:
    """One shortest-path tree per entry in each specified induced block."""
    def __init__(self, rows, blocks, k):
        if len(blocks) > len(rows) or max(Counter(blocks).values(), default=0) > k:
            raise ValueError("a block can have at most k vertices")
        # Extra vertices introduced by routing have singleton blocks.
        group = self.group = list(blocks) + [object() for _ in range(len(rows)-len(blocks))]
        internal = [[(w, v) for w, v in row if group[u] == group[v]]
                    for u, row in enumerate(rows)]
        self.mask = {}
        for x in range(len(rows)):
            labels = first_keys(internal, x, k)
            for u in labels:
                self.mask[x, u] = sum(
                    1 << i for i, (_, v) in enumerate(rows[u])
                    if group[u] != group[v] or labels[v][-1] == u)


class Index:
    """One state per listed source/endpoint pair. Only integer masks are packed."""
    def __init__(self, rows, limit, stats):
        self.rows = rows
        self.live = [(1 << len(row)) - 1 for row in rows]
        self.short = {}
        for x, row in enumerate(rows):
            # Compare all paths with one or two arcs, even through a
            # neighbor outside the nearest list. Returns are skipped by DFS.
            root = (0, 0, x, -1)
            prefixes = [root] + [arc_key(root, x, slot) for slot in row]
            best = {}
            for key in prefixes:
                u = key[2]
                for slot in rows[u]:
                    cand = arc_key(key, u, slot)
                    v = cand[2]
                    if cand < best.get(v, TOP):
                        best[v] = cand
            for key in prefixes:
                u = key[2]
                self.short[x, u] = sum(
                    1 << i for i, slot in enumerate(rows[u])
                    if slot[1] == x or best[slot[1]] == arc_key(key, u, slot))
        self.near = [first_keys(rows, x, limit) for x in range(len(rows))]
        self.start = [(x, x) for x in range(len(rows))]
        self.mask = {}
        self.step = {}
        layers = [[] for _ in range(limit)]
        for x, row in enumerate(self.near):
            winners = {x: row[x]}
            for u, key in row.items():
                layers[key[1]].append((x, u))
                for slot in rows[u]:
                    cand = arc_key(key, u, slot)
                    v = cand[2]
                    if cand < winners.get(v, TOP):
                        winners[v] = cand
            for u, key in row.items():
                allowed = 0
                for i, slot in enumerate(rows[u]):
                    cand = arc_key(key, u, slot)
                    if winners[cand[2]] == cand:
                        allowed |= 1 << i
                self.mask[x, u] = allowed

        # Shorter suffix states have fewer hops. The nearest lists are closed
        # under taking a subpath of a listed canonical path.
        first = {}
        for layer in layers:
            for x, u in layer:
                state = (x, u)
                if x != u:
                    p = self.near[x][u][-1]
                    y = first[state] = u if p == x else first[x, p]
                    suffix = (y, u)
                    self.mask[state] &= self.mask[suffix]
                transitions = []
                for i, (_, v) in enumerate(rows[u]):
                    if not self.mask[state] >> i & 1:
                        target = None
                    elif v in self.near[x]:
                        assert self.near[x][v][-1] == u
                        target = (x, v)
                    elif x != u:
                        target = self.step[suffix][i]
                    else:
                        target = (v, v)
                    transitions.append(target)
                self.step[state] = transitions
        stats['states'] += len(self.mask)


class GuardedSearch(PairSearch):
    def __init__(self, graph, stats, tuning, limit=None, blocks=None):
        k = tuning[1]
        if limit is None:
            limit = 2*k
        if limit < 1:
            raise ValueError("nearest-list limit must be positive")
        super().__init__(graph, stats, tuning,
                         lambda rows: Index(rows, min(limit, len(rows)), stats))
        self.block = None if blocks is None else BlockIndex(self.table.rows, blocks, k)

    def forest_parts(self, forest):
        for part in pieces(forest, self.k, allow_small=True):
            assert 1 <= len(part) < 3*self.k
            if len(part) < self.k:
                self.stats['small_groups'] += 1
            yield part

    def local(self, x, lo, hi, forest):
        tab = self.table
        tree, accepted = {x: None}, [x]
        stack = []
        entry = {}

        def push(u, state):
            mask = tab.mask[state] & tab.live[u] & tab.short[u, u]
            if tree[u] is not None:
                mask &= tab.short[tree[u], u]
            if self.block is not None:
                p, group = tree[u], self.block.group
                entry[u] = entry[p] if p is not None and group[p] == group[u] else u
                mask &= self.block.mask[entry[u], u]
            stack.append((u, state, mask))

        push(x, tab.start[x])
        self.stats['root'] += 1
        while stack:
            u, state, mask = stack.pop()
            if not mask:
                continue
            i = least_bit(mask)
            key = arc_key(self.d[u], u, tab.rows[u][i])
            self.stats['tested_slots'] += 1
            if key >= hi:
                continue  # all remaining slots in this row are beyond the cut
            stack.append((u, state, mask & (mask-1)))
            v = key[2]
            p = tree[u]
            if p is not None and (v == p or v == tree[p] or
                                  (tree[p] is not None and v == tree[tree[p]])):
                # Returns of length 2, 3 or 4 are never canonical.
                self.stats['backtracks'] += 1
                continue
            if self.d[v] < lo:
                tab.live[u] &= ~(1 << i)
                self.stats['low_deletions'] += 1
                continue
            if v in tree:
                # Do not guess which path wins. Keep the first-retention tree
                # as a group and let the main recursion settle all distances.
                self.stats['collision'] += 1
                return tree, None
            tree[v] = u
            self.stats['new'] += 1
            if len(tree) == self.k or v in forest:
                self.stats['contact' if v in forest else 'size_stop'] += 1
                return tree, None
            if key <= self.d[v]:
                self.d[v] = key
                accepted.append(v)
                push(v, tab.step[state][i])
            else:
                self.stats['rejected'] += 1
        self.stats['exhaust'] += 1
        return None, accepted


def guarded_sssp(graph, source, *, tuning=None, degree=None, limit=None, stats=None,
                 blocks=None):
    """Exact distances on general nonnegative graphs. Faster bound is conditional."""
    if stats is None:
        stats = Counter()
    g = simplify(graph)
    n = len(graph)
    if not 0 <= source < n:
        raise ValueError("invalid source")
    if blocks is not None and len(blocks) != n:
        raise ValueError("supply one block ID per original vertex")
    if degree is None:
        degree = max(4, ceil(sum(map(len, g))/n))
        if blocks is not None:
            internal = [set() for _ in g]
            for u, row in enumerate(g):
                for v, _ in row:
                    if blocks[u] == blocks[v]:
                        internal[u].add(v)
                        internal[v].add(u)
            degree = max(degree, 2 + max(map(len, internal)))
    if degree < 3:
        raise ValueError("degree must be at least three")
    if tuning is None:
        k = max(3, ceil(sqrt((n+1).bit_length()/degree)))
        if blocks is not None:
            k = max(k, max(Counter(blocks).values()))
        tuning = (k, k, max(3*(3*k+1), k*k))
    run = GuardedSearch(tree_ports(g, degree, blocks), stats, tuning, limit, blocks)
    ans = finish(run, graph, source)
    assert not any(run.live)
    return ans
