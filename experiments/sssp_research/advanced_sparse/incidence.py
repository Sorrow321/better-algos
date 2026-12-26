"""Exercise an admissible preparation that has many repeated small full trees."""
from collections import Counter
from heapq import heappop, heappush

from ..batched import TOP
from ..colored.solver import ColorSearch, Lookahead
from ..sparse.clipped import nearest


def instance(p):
    """p is prime. Name lines by (slope,intercept), points by (x,y)."""
    assert p >= 3 and all(p % q for q in range(2, p))
    m, k = p*p, 4*p*p
    g = []

    def nodes(n):
        out = list(range(len(g), len(g)+n))
        g.extend([] for _ in out)
        return out

    def connect(u, v, w=0):
        g[u].append((v, w))

    def tree(leaves, down):
        while len(leaves) > 1:
            nxt = []
            for i in range(0, len(leaves), 2):
                if i+1 == len(leaves):
                    nxt.append(leaves[i])
                    continue
                a = nodes(1)[0]
                nxt.append(a)
                for v in leaves[i:i+2]:
                    connect(a, v) if down else connect(v, a)
            leaves = nxt
        return leaves[0]

    s = nodes(1)[0]
    sources = nodes(m)
    gates = nodes(m)
    connect(s, tree(gates, True))
    for u, x in zip(gates, sources):
        connect(u, x, 1)

    # Descending costs make every subsequent invocation improve the entire core.
    entries = nodes(m)
    for i, x in enumerate(sources):
        connect(x, entries[i], m-i)
    center = tree(entries, False)
    lines, points = nodes(m), nodes(m)
    connect(center, tree(lines, True))
    for i, u in enumerate(lines):
        a, b = divmod(i, p)
        for x in range(p):
            connect(u, points[p*x+(a*x+b) % p], 1 + (x+a+b) % 2)

    # Low outward decoys and high inward decoys can hide all incidence pairs.
    early = nodes(2*m+2*k)
    late = nodes(m+2*k)
    connect(s, early[0])
    connect(s, late[0], 100*m)
    for row in (early, late):
        for u, v in zip(row, row[1:]):
            connect(u, v)
    for u, z in zip(sources+lines, early):
        connect(u, z)
    for y, x in zip(late[2*k:], points):
        connect(y, x)

    # Legitimate snapshot after relaxing the fully processed vertices at cost zero.
    d = [TOP] * len(g)
    d[s] = (0, 0, s, -1)
    heap = [d[s]]
    while heap:
        key = heappop(heap)
        cost, hops, u, _ = key
        if cost > 0:
            break
        if key != d[u]:
            continue
        for v, w in g[u]:
            new = (cost+w, hops+1, v, u)
            if new < d[v]:
                d[v] = new
                heappush(heap, new)
    assert all(d[v][0] == 1 for v in sources)
    return g, d, k, sources, set(lines), set(points)


class Checked(Lookahead):
    def best(self):
        result = super().best()
        if result is None:
            assert not any(self.keep.values())
        return result


class Experiment(ColorSearch):
    local_queue = Checked

    def local(self, x, lo, hi, forest):
        assert not forest
        before = self.d[self.representative]
        tree, done = super().local(x, lo, hi, forest)
        assert tree is None and 3*self.k//4 <= len(done) < self.k
        assert self.d[self.representative] < before
        self.stats['retained'] += len(done)
        return tree, done


def check(p):
    g, d, k, roots, lines, points = instance(p)
    m = len(lines)
    assert max(map(len, g)) <= p+1
    assert all(len({v for v, _ in g[u]} & {v for v, _ in g[w]} & points) <= 1
               for u in lines for w in lines if u != w)
    if p <= 5:
        rev = [[] for _ in g]
        for u, row in enumerate(g):
            for v, weight in row:
                rev[v].append((u, weight))
        forward, reverse = nearest(g, 2*k), nearest(rev, 2*k)
        for u in lines:
            for v, _ in g[u]:
                if v in points:
                    assert v not in forward[u] and u not in reverse[v]
    for b, s in ((1, 1), (4, 2), (8, p), (16, 1)):
        stats = Counter()
        run = Experiment(g, stats, (k, k, 3*(3*k+1)), b, s)
        run.representative = next(iter(points))
        run.d = d.copy()
        groups, _ = run.group(roots, (10*m,))
        assert not groups and stats['exhaust'] == m
        print('p', p, 'b', b, 'colors', s, 'mass', stats['retained'],
              'forced incidence slot removals', p**5,
              'pair queries', stats['pair_queries'],
              'watch advances', stats['watch_advances'])


if __name__ == '__main__':
    for prime in (3, 5, 7, 11):
        check(prime)
