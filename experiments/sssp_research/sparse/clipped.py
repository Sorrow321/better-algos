"""Experimental clipped outer recursion. Run from the repository root with
python -m experiments.sssp_research.sparse.clipped

Uses the shared Python worklists and dictionaries, not a RAM implementation.
"""
from collections import Counter
from math import ceil, log2, sqrt

from ..batched import TOP, Search, finish, pieces, ports


def nearest(graph, limit):
    """Ordered lists from the Report and Run algorithm, arXiv:2612.03886v2."""
    n = len(graph)
    incoming = [[] for _ in graph]
    for x, row in enumerate(graph):
        for y, _ in row:
            incoming[y].append([x, 0])
    dist = [{} for _ in graph]
    done = [{} for _ in graph]  # keys retain the settlement order
    pending = [[] for _ in graph]

    def settle(x, v, pair):
        done[x][v] = pair
        d, h = pair
        for w, weight in graph[v]:
            offer = d + weight, h + 1
            if offer < dist[x].get(w, TOP):
                dist[x][w] = offer
        while pending[x] and pending[x][-1][1] in done[x]:
            pending[x].pop()
        order[x].append(v)

    order = [[] for _ in graph]
    for x in range(n):
        dist[x][x] = (0, 0)
        settle(x, x, (0, 0))
    for _ in range(1, min(limit, n)):
        todo = list(range(n))
        while todo:
            y = todo.pop()
            for cursor in incoming[y]:
                x, i = cursor
                while i < len(order[y]) and order[y][i] in done[x]:
                    i += 1
                cursor[1] = i
                if i < len(order[y]):
                    v = order[y][i]
                elif pending[y]:
                    v = pending[y][-1][1]
                else:
                    continue
                if v not in dist[x]:
                    continue
                assert v not in done[x]
                candidate = dist[x][v], v
                if not pending[x] or candidate < pending[x][-1]:
                    pending[x].append(candidate)
                    todo.append(x)
        for x in range(n):
            if pending[x]:
                pair, v = pending[x][-1]
                settle(x, v, pair)
    return done


def make_tree(graph, x, row):
    """Recover the reversed-ID tie break among optimal suffixes."""
    children = {v: [] for v in row}
    parent = {}
    closed = True
    for u, (d, h) in row.items():
        for v, w in graph[u]:
            if v not in row:
                closed = False
            elif (d + w, h + 1) == row[v] and u < parent.get(v, len(graph)):
                parent[v] = u
    for v in row:
        if v != x:
            children[parent[v]].append(v)
    last = next(reversed(row))
    assert last != x or closed
    return children, parent, closed, last, row


class Clipped(Search):
    def __init__(self, graph, stats, tuning=None):
        if tuning is None:
            t = max(2, ceil(sqrt(log2(len(graph) + 2))))
            p = max(2, t // 1024)
            tuning = t, p, t * (3 * p + 1) ** 2
        super().__init__(graph, stats, tuning)
        self.trees = [
            make_tree(graph, x, row)
            for x, row in enumerate(nearest(graph, 2 * self.k))
        ]

    def clip(self, x, lo, hi, forest):
        children, parent, closed, last, row = self.trees[x]
        dx, hx = self.d[x][:2]
        tree = {x: None}
        accepted = {x}

        def signature(v):
            length, hops = row[v]
            return dx + length, hx + hops, v, parent[v]

        stack = list(children[x])
        while stack:
            v = stack.pop()
            key = signature(v)
            if key >= hi or self.d[v] < lo:
                self.stats["prune"] += 1
                continue
            u = parent[v]
            tree[v] = u
            if u in accepted and key <= self.d[v]:
                accepted.add(v)
                self.d[v] = key
            elif u not in accepted:
                self.stats["below_rejection"] += 1
            if len(tree) == self.k or v in forest:
                self.stats["contact" if v in forest else "size_stop"] += 1
                return tree, None
            stack.extend(children[v])
        if closed or signature(last) >= hi:
            self.stats["exhaust"] += 1
            return None, accepted
        self.stats["singleton"] += 1
        return None, None

    def group(self, sources, hi):
        lo = min(self.d[x] for x in sources)
        forest, short, unassigned = {}, set(), set(sources)
        groups = []
        for x in sources:
            if x in forest:
                continue
            tree, output = self.clip(x, lo, hi, forest)
            if tree is None:
                unassigned.remove(x)
                if output is None:
                    groups.append({x: None})
                else:
                    short.update(output)
            else:
                for v, u in tree.items():
                    forest.setdefault(v, [])
                    if u is not None:
                        forest[v].append(u)
                        forest[u].append(v)
        for part in pieces(forest, self.k):
            group = {v: None for v in part if v in unassigned}
            if group:
                unassigned.difference_update(group)
                groups.append(group)
        assert not unassigned
        return groups, short


def clipped_sssp(graph, source, *, stats=None, tuning=None):
    if not 0 <= source < len(graph):
        raise ValueError("invalid source")
    if stats is None:
        stats = Counter()
    run = Clipped(ports(graph), stats, tuning)
    return finish(run, graph, source)


def check():
    from random import Random
    from .check import local_tree
    from heapq import heappush, heappop

    rng = Random(203)
    stats = Counter()
    for i in range(120):
        n = rng.randrange(3, 32)
        g = [{rng.randrange(n): rng.randrange(4) for _ in range(5)}
             for _ in range(n)]
        k = rng.randrange(1, n + 1)
        for x, row in enumerate(nearest([list(r.items()) for r in g], k)):
            expected = list(local_tree(g, x).items())[:k]
            assert list(row.items()) == [(v, p[:2]) for v, p in expected]
    for i in range(140):
        n = rng.randrange(150, 600)
        g = [[(rng.randrange(n), rng.randrange(4)) for _ in range(rng.randrange(7))]
             for _ in range(n)]
        if i % 3 == 0:
            for u in range(n - 1):
                g[u].append((u + 1, 1))
        s = rng.randrange(n)
        tuning = rng.choice([(2, 2, 7), (3, 3, 10), (4, 4, 13)])
        dist, parent = clipped_sssp(g, s, stats=stats, tuning=tuning)
        best = [float("inf")] * n
        best[s] = 0
        q = [(0, s)]
        while q:
            d, u = heappop(q)
            if d != best[u]:
                continue
            for v, w in g[u]:
                if d + w < best[v]:
                    best[v] = d + w
                    heappush(q, (d + w, v))
        assert dist == best
        for v, u in enumerate(parent):
            if u == -1:
                assert v == s or dist[v] == float("inf")
            else:
                assert any(z == v and dist[u] + w == dist[v] for z, w in g[u])
    print("120 nearest-list graphs and 140 recursive SSSP graphs passed")
    print(dict(stats))


if __name__ == "__main__":
    check()
