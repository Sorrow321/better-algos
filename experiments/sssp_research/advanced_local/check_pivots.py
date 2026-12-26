"""Exercise the nested pivot construction with reduced capacities."""
from collections import Counter
from heapq import heappop, heappush

from ..batched import Search, TOP, finish
from ..blocks import Blocks


def graph_family(k, d, depth, q, m1, t):
    # M_i = m1 * q**(i-1), A_i = m1 * (3k+1) q**i, H_i = 4t A_i.
    assert depth <= d and q % (k*d) == 0 and q > k*d
    span = m1 * q**depth
    c = 4 * t * (3*k + 1) * span
    graph = [[] for _ in range(3*c)]
    rank = [0]*c + list(range(c, 0, -1)) + [2*c + (k+1)*(d+1)*i for i in range(c)]
    tag = {}
    for i in range(c):
        if i+1 < c:
            graph[i].append((i+1, 0))
        graph[i].extend([(c+i, rank[c+i]), (2*c+i, rank[2*c+i])])

    def gadget(first, count, j):
        if not j:
            return
        m = m1 * q**(j-1)
        p = count // (k*d)
        assert p > m and p % m == 0
        for i in range(p):
            v = first+i
            tag[v] = j
            backbone = [v]
            for _ in range(k-1):
                x = len(graph)
                graph[backbone[-1]].append((x, d+1))
                graph.append([])
                rank.append(rank[backbone[-1]]+d+1)
                backbone.append(x)
            for z in range(1, k*d):
                u = first+i+z*p
                # Positive tie-breaking weights prioritize ancestor contacts.
                graph[u].append((backbone[z//d], depth-j+1))
        for v in range(first+p, first+count, m):
            gadget(v, m, j-1)

    for start in range(2*c, 3*c, span):
        gadget(start, span, depth)
    return graph, rank, tag, c


class CountBlocks(Blocks):
    def __init__(self, size, stats, charge):
        super().__init__(size, stats)
        self.charge = charge
        self.pulled = set()

    def pull(self, bound):
        batch, cut = super().pull(bound)
        if self.charge:
            assert len(batch) == self.size and self.pulled.isdisjoint(batch)
            self.pulled.update(batch)
        return batch, cut

    def put(self, v, key):
        if self.charge:
            self.stats['placements'] += 1
        super().put(v, key)


class Check(Search):
    def __init__(self, g, tag, c, k, depth, q, m1, t):
        self.g, self.d, self.stats = g, [TOP]*len(g), Counter()
        self.tag, self.c, self.t, self.k = tag, c, t, k
        self.cap = [m1*(3*k+1)*q**j for j in range(depth+2)]

    def local(self, x, lo, hi, forest):
        # Minimum eligible continuation, including a rejected first contact.
        tree, accepted, heap = {x: None}, [x], []
        for v, key in self.edges(x):
            heappush(heap, key)
        while heap:
            key = heappop(heap)
            v, u = key[2:]
            if key >= hi:
                break
            if v in tree or self.d[v] < lo:
                continue
            tree[v] = u
            ok = key <= self.d[v]
            if ok:
                self.d[v] = key
            if v in forest or len(tree) == self.k:
                return tree, None
            if ok:
                accepted.append(v)
                for w, proposal in self.edges(v):
                    heappush(heap, proposal)
        return None, accepted

    def solve(self, sources, hi, j):
        self.j = j
        self.is_gadget = j > 0 and all(2*self.c <= v < 3*self.c for v in sources)
        charge = self.is_gadget and any(self.tag.get(v) == j for v in sources)
        self.charge = charge
        if charge:
            self.stats['sources'] += len(sources)
            self.stats['gadget_calls'] += 1
        result = super().solve(sources, hi, j)
        if charge:
            assert result[0] == hi
        return result

    def group(self, sources, hi):
        # A legal fixed order based on the depth tag, independent of labels.
        leaders = [v for v in sources if self.tag.get(v) == self.j]
        others = [v for v in sources if self.tag.get(v) != self.j]
        groups, short = super().group(leaders+others, hi)
        if self.charge:
            assert not short
            self.stats['initial_reps'] += len(groups)
        return groups, short

    def worklist(self, j):
        return CountBlocks(self.cap[j-1]//(3*self.k+1), self.stats, self.charge)


if __name__ == '__main__':
    k, d, q, m1, t = 4, 2, 16, 1, 2
    for depth in (1, 2):
        g, expected, tag, c = graph_family(k, d, depth, q, m1, t)
        model = Check(g, tag, c, k, depth, q, m1, t)
        got, _ = finish(model, g, 0)
        assert got == expected
        stats = model.stats
        count = sum(c*(k*d-1)**j//(k*d)**j for j in range(depth))
        assert stats['sources'] == stats['placements'] == count, (stats, count)
        extra = stats['placements'] - stats['initial_reps']
        assert stats['initial_reps']*(k-1)*k*d <= count*(k*d+k-2)
        print('depth', depth, 'vertices', len(g), 'reselections', extra, stats)
