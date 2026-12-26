"""Exact directed SSSP by bounded recursion with unordered batches.

Based on Grishin and Zabokritskiy, arXiv:2611.26453v2, Algorithm 2.
This is the simpler ordinary-local-heap variant. No word packing.
"""
from collections import Counter
from heapq import heapify, heappop, heappush
from math import ceil, inf, log2, sqrt

if __package__:
    from .blocks import Blocks
else:
    from blocks import Blocks

TOP = (inf,)
BOTTOM = (-inf,)


def ports(graph, degree=4):
    """Linear-size reduction to indegree and outdegree at most degree."""
    width = degree - 1
    n = len(graph)
    incoming = [0] * n
    for row in graph:
        for v, w in row:
            if not 0 <= v < n or not 0 <= w < inf:
                raise ValueError('expected valid endpoints and finite nonnegative weights')
            incoming[v] += 1
    out = [[] for _ in graph]
    bundles = []
    for v, row in enumerate(graph):
        copies = max(1, (max(len(row), incoming[v]) + width - 1) // width)
        ring = [v] + list(range(len(out), len(out) + copies - 1))
        out.extend([] for _ in range(copies - 1))
        if copies > 1:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                out[a].append((b, 0))
        bundles.append(ring)
    for u, row in enumerate(graph):
        for j, (v, w) in enumerate(row):
            incoming[v] -= 1
            out[bundles[u][j // width]].append((bundles[v][incoming[v] // width], w))
    return out


def pieces(forest, k, *, allow_small=False):
    """Edge-disjoint pieces of size [k,3k). Smaller lists join larger ones."""
    seen = set()
    for root in forest:
        if root in seen:
            continue
        order = [root]
        seen.add(root)
        for u in order:
            for v in forest[u]:
                if v not in seen:
                    seen.add(v)
                    order.append(v)
        if allow_small and len(order) < k:
            yield order
            continue
        pending, owner, emitted = {}, {}, []
        for u in reversed(order):
            part = [u]
            for v in forest[u]:
                if v not in pending:
                    continue
                other = pending.pop(v)
                if len(part) < len(other):
                    part, other = other, part
                part.extend(other)
                if len(part) >= k:
                    for x in part:
                        owner[x] = part
                    emitted.append(part)
                    part = [u]
            pending[u] = part
        rest = pending[root]
        # A nonempty remainder shares a boundary vertex with some emitted piece.
        x = next(u for u in rest if u in owner)
        owner[x].extend(v for v in rest if v != x)
        yield from emitted


class Search:
    def __init__(self, graph, stats, tuning):
        self.g = graph
        self.d = [TOP] * len(graph)
        self.stats = stats
        if tuning is None:
            bits = max(2, len(graph).bit_length())
            t = max(2, ceil(sqrt(bits * log2(bits)) / 4))
            k = max(2, ceil(t / log2(t)))
            base = (1 << t) * t * (3 * k + 1) ** 2
        else:
            t, k, base = tuning  # use small base capacities to exercise recursion
        if not (t >= 2 and 2 <= k <= t and base >= 3 * k + 1):
            raise ValueError('invalid recursion parameters')
        self.t, self.k = t, k
        self.cap = [base]
        while 4 * t * self.cap[-1] < len(graph):
            self.cap.append(self.cap[-1] << t)
        self.stats['depth'] = len(self.cap) - 1

    def edges(self, u):
        distance, hops = self.d[u][:2]
        for v, w in self.g[u]:
            yield v, (distance + w, hops + 1, v, u)

    def band(self, u, start, stop):
        for v, key in self.edges(u):
            if start <= key < stop:
                yield v, key

    def worklist(self, j):
        return Blocks(self.cap[j - 1] // (3 * self.k + 1), self.stats)

    def local(self, x, lo, hi, forest):
        """Return first-retention edges on a stop, or accepted IDs on exhaustion."""
        tree = {x: None}
        active = [(self.d[x], x)]
        accepted = {x: self.d[x]}
        output = []
        while active:
            key, u = heappop(active)
            if key != self.d[u]:
                continue
            output.append(u)
            for v, cand in self.edges(u):
                if cand >= hi or self.d[v] < lo:
                    continue
                if v not in tree:
                    tree[v] = u
                    if len(tree) == self.k or v in forest:
                        self.stats['contact' if v in forest else 'size_stop'] += 1
                        return tree, None
                if cand <= self.d[v] and accepted.get(v) != cand:
                    accepted[v] = self.d[v] = cand
                    heappush(active, (cand, v))
        self.stats['exhaust'] += 1
        return None, output

    def forest_parts(self, forest):
        for part in pieces(forest, self.k):
            assert self.k <= len(part) < 3 * self.k
            yield part

    def group(self, sources, hi):
        lo = min(self.d[v] for v in sources)
        forest, short, unassigned = {}, set(), set(sources)
        for x in sources:
            if x in forest:
                continue
            tree, output = self.local(x, lo, hi, forest)
            if tree is None:
                unassigned.remove(x)
                short.update(output)
            else:
                for v, u in tree.items():
                    forest.setdefault(v, [])
                    if u is not None:
                        forest[v].append(u)
                        forest[u].append(v)
        groups = []
        for part in self.forest_parts(forest):
            group = {}
            for v in part:
                if v in unassigned:
                    unassigned.remove(v)
                    group[v] = None
            if group:
                groups.append(group)
        assert not unassigned
        return groups, short

    def base(self, sources, hi, quota):
        current = {v: self.d[v] for v in sources}
        heap = [(key, v) for v, key in current.items()]
        heapify(heap)
        done = []
        while heap and len(done) < quota:
            key, u = heappop(heap)
            if current.get(u) != key:
                continue
            del current[u]
            done.append(u)
            for v, cand in self.band(u, BOTTOM, hi):
                if cand <= self.d[v] and current.get(v) != cand:
                    current[v] = self.d[v] = cand
                    heappush(heap, (cand, v))
        if not current:
            return hi, done, []
        self.stats['base_partial'] += 1
        return min(current.values()), done, self.convert(current)

    def convert(self, current):
        return [{v: current[v]} for v in sorted(current, key=current.get)]

    def solve(self, sources, hi, j):
        assert 0 < len(sources) <= self.cap[j]
        quota = 4 * self.t * self.cap[j]
        if not j:
            return self.base(sources, hi, quota)

        groups, short = self.group(sources, hi)
        queue = self.worklist(j)
        member, reps = {}, {}

        def choose(i):
            if groups[i]:
                r = min(groups[i], key=self.d.__getitem__)
                reps[r] = i
                queue.put(r, self.d[r])

        def scan(vertices, start):
            for u in vertices:
                for v, cand in self.band(u, start, hi):
                    if cand <= self.d[v]:
                        self.d[v] = cand
                        queue.put(v, cand)

        for i, group in enumerate(groups):
            for v in group:
                member[v] = i
            choose(i)

        lo = min((self.d[r] for r in reps), default=hi)
        done = []
        while queue and len(done) < quota:
            pulled, cut = queue.pull(hi)
            child = {}
            for v in pulled:
                if self.d[v] < lo:
                    self.stats['stale'] += 1
                    continue
                child[v] = None
                if v in reps:
                    for w in groups[reps[v]]:
                        if self.d[w] < cut:
                            child[w] = None
            if not child:
                continue
            lo, batch, residual = self.solve(child, cut, j - 1)
            queue.prepend(residual, cut)
            dirty = []
            for v in batch:
                queue.erase(v)
                if v in member:
                    del groups[member[v]][v]
                    if v in reps:
                        dirty.append(reps.pop(v))
            scan(batch, cut)
            for i in dirty:
                choose(i)
            done.extend(batch)
        if not queue:
            lo = hi
        else:
            self.stats['partial'] += 1
        for v in sources:
            if lo <= self.d[v] < hi:
                queue.put(v, self.d[v])
        short.difference_update(done)
        extra = [v for v in short if self.d[v] < lo]
        scan(extra, lo)
        done.extend(extra)
        assert len(done) < 2 * quota
        return lo, done, queue.export()


def batched_sssp(graph, source, *, stats=None, tuning=None):
    """Return distances and one shortest-path tree. Use exact weights for exact ties."""
    if not 0 <= source < len(graph):
        raise ValueError("invalid source")
    if stats is None:
        stats = Counter()
    run = Search(ports(graph), stats, tuning)
    return finish(run, graph, source)


def finish(run, graph, source):
    run.d[source] = (0, 0, source, -1)
    _, done, residual = run.solve([source], TOP, len(run.cap) - 1)
    assert not residual and len(done) == len(set(done))
    dist = [key[0] for key in run.d[:len(graph)]]
    parent = [-1] * len(graph)
    order = [source]
    for u in order:
        for v, w in graph[u]:
            if v != source and parent[v] == -1 and dist[u] + w == dist[v]:
                order.append(v)
                parent[v] = u
    return dist, parent
