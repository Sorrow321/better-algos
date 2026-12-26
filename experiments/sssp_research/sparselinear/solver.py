"""Short-diamond guards based on canonical suffixes from two nearest lists."""
from collections import Counter
from math import ceil, log2, sqrt

from ..batched import Search, finish, pieces, ports
from ..sparse.clipped import nearest
from ..intermediate.solver import simplify


class Guards:
    def __init__(self, g, limit):
        incoming = [[] for _ in g]
        for u, row in enumerate(g):
            for v, w in row:
                incoming[v].append((u, w))

        # Keys of dist[x] need not all be close in the forward direction.
        dist = self.dist = nearest(g, limit)
        for v, row in enumerate(nearest(incoming, limit)):
            for x, value in row.items():
                assert dist[x].get(v, value) == value
                dist[x][v] = value

        layers = [[] for _ in range(limit)]
        pred, first, suffix = {}, {}, {}
        for x, row in enumerate(dist):
            pred[x, x] = -1
            for p, (d, h) in row.items():
                layers[h].append((x, p))
                if h:
                    pred[x, p] = min(t for t, w in incoming[p] if t in row
                                     and (row[t][0] + w, row[t][1] + 1) == (d, h))

        self.step = step = {}
        for layer in layers:
            for x, p in layer:
                s = (x, p)
                d, h = dist[x][p]
                if h:
                    prior = pred[s]
                    y = first[s] = p if prior == x else first[x, prior]
                    suffix[s] = (y, p)
                transitions = step[s] = {}
                for v, w in g[p]:
                    shorter = step[suffix[s]][v] if h else (v, v)
                    if shorter is None:
                        transitions[v] = None
                        continue
                    offered = (d + w, h + 1, p)
                    blocked = any((dist[x][t][0] + wt, dist[x][t][1] + 1, t) < offered
                                  for t, wt in incoming[v] if t in dist[x])
                    if v in dist[x]:
                        key = (*dist[x][v], pred[x, v])
                        blocked |= key < offered
                        if offered == key:
                            shorter = (x, v)
                    transitions[v] = None if blocked else shorter


class Guarded(Search):
    def __init__(self, g, stats, tuning=None):
        if tuning is None:
            t = max(2, ceil(sqrt(log2(len(g)+2))))
            k = max(2, t // 1024)
            tuning = (t, k, max(3*k+1, t*t))
        super().__init__(g, stats, tuning)
        self.guards = Guards(g, 2*self.k)

    def group(self, sources, hi):
        owner = {x: x for x in sources}
        state = {x: (x, x) for x in sources}
        parent = {}
        index = {x: i for i, x in enumerate(sources)}

        def passes(u, v, key):
            if key >= hi or key > self.d[v]:
                return False
            if self.guards.step[state[u]][v] is None:
                self.stats['blocked'] += 1
                return False
            return True

        for x in sources:
            active = [(x, iter(self.edges(x)))]
            size = 1
            while active and size < self.k:
                u, adj = active[-1]
                nxt = next(adj, None)
                if nxt is None:
                    active.pop()
                    continue
                v, key = nxt
                if v not in owner and passes(u, v, key):
                    self.d[v] = key
                    state[v] = self.guards.step[state[u]][v]
                    owner[v], parent[v] = x, u
                    active.append((v, iter(self.edges(v))))
                    size += 1

        support = {u: [] for u in owner}
        for u in owner:
            for v, _ in self.g[u]:
                if v in owner:
                    support[u].append(v)
                    support[v].append(u)
        seen, short, groups = set(), set(), []
        for x in sources:
            if x in seen:
                continue
            comp = [x]
            tree = {x: []}
            seen.add(x)
            for u in comp:
                for v in support[u]:
                    if v not in seen:
                        seen.add(v)
                        tree[u].append(v)
                        tree[v] = [u]
                        comp.append(v)
            roots = {u for u in comp if u in index}
            if len(comp) >= self.k:
                for part in pieces(tree, self.k):
                    group = {v: None for v in part if v in roots}
                    if group:
                        roots.difference_update(group)
                        groups.append(group)
                assert not roots
                continue

            dev = []
            for u in comp:
                for v, key in self.edges(u):
                    if v in owner and parent.get(v) != u and passes(u, v, key):
                        dev.append((u, v))
            retired = set()
            for u, v in dev:
                if v in roots:
                    retired.add(v)
                    break
            if not retired:
                retired = roots.difference(owner[u] for u, v in dev)
            if retired:
                short.update(comp)
                self.stats['retired'] += len(retired)
            else:
                self.stats['exception'] += 1
                x = min(roots, key=index.get)
                u, v = next((u, v) for u, v in dev if owner[u] == x)
                assert owner[v] == x
                # Audit the existence of an omitted pair on this diamond.
                assert self.omitted(parent, x, u, v)
            if roots - retired:
                groups.append(dict.fromkeys(roots - retired))
        return groups, short

    def omitted(self, parent, x, u, v):
        def path(y):
            result = [y]
            while y != x:
                y = parent[y]
                result.append(y)
            return result[::-1]
        a, b = path(u), path(v)
        fork = x
        for p, q in zip(a, b):
            if p != q:
                break
            fork = p
        assert fork != v
        row = self.guards.dist[fork]
        return any(z not in row for z in a[a.index(fork):] + b[b.index(fork):-1])


def guarded_sssp(g, source, *, stats=None, tuning=None):
    if stats is None:
        stats = Counter()
    if not 0 <= source < len(g):
        raise ValueError("invalid source")
    run = Guarded(ports(simplify(g)), stats, tuning)
    return finish(run, g, source)
