"""Localized distance bands and threshold extraction in a Fibonacci heap.

Developed from a review and proposal by Claude Opus 5.6. The comparison-addition
analysis is in scaled.md. Use exact integers or fractions for numerical tests.
"""
from collections import Counter
from functools import total_ordering
from math import inf

from ..adaptive.repair import _bounds, _components, shortest_path_tree
from ..blocks import select
from .bands import _Far, _prepare, _run


class BatchHeap(_Far):
    """Find and remove the whole downward-closed range of keys below the cut."""
    def take_below(self, end):
        if not self.size or self.key[self.smallest] >= end:
            return []
        keep, removed = [], []
        todo = self.roots
        while todo:
            u = todo.pop()
            if self.key[u] < end:
                removed.append(u)
                todo.extend(self.children[u])
                self.children[u].clear()
            else:
                self.parent[u] = -1
                self.marked[u] = False
                keep.append(u)
        self.size -= len(removed)
        self._consolidate(keep)
        self.smallest = min(self.roots, key=self.key.__getitem__, default=-1)
        return removed


@total_ordering
class Gap:
    """An offset represented by two reals. Comparisons use cross-addition."""
    __slots__ = ('left', 'right')

    def __init__(self, left, right=0):
        self.left, self.right = left, right

    def __add__(self, other):
        if isinstance(other, Gap):
            return Gap(self.left + other.left, self.right + other.right)
        return Gap(self.left + other, self.right)

    __radd__ = __add__

    def __lt__(self, other):
        if isinstance(other, Gap):
            return self.left + other.right < other.left + self.right
        return other == inf or self.left < other + self.right

    def __eq__(self, other):
        if isinstance(other, Gap):
            return self.left + other.right == other.left + self.right
        return other != inf and self.left == other + self.right


def scales(maximum, least, cap, size):
    """Precompute multiples of the smallest positive weight using additions."""
    powers = [least]
    while powers[-1] < cap and len(powers) <= size:
        powers.append(powers[-1] + powers[-1])
    n = len(maximum)
    last = 1 << ((n+1).bit_length() - 1).bit_length()
    levels, j = [], 1
    if powers[-1] >= cap:
        while j < last:
            levels.append((j, powers[max(0, len(powers) - 1 - j)]))
            j *= 2
    levels.append((last, least))
    return levels


def choose_width(maximum, least, levels, budget):
    """A geometric sequence of ranks. Keep only the prefix required next."""
    pool = [(w, i) for i, w in enumerate(maximum)]
    best = inf
    for j, floor in levels:
        allowed = (4 * budget) // j
        if allowed >= len(pool):
            threshold = least
        else:
            item = select(pool, len(pool) - 1 - allowed)
            threshold = item[0]
            pool = [z for z in pool if z > item]
        best = min(best, max(least, threshold, floor))
    return best


def solve_band(g, source, cap, stats, override=None):
    size = len(g) + sum(map(len, g))
    maximum, least = [0] * len(g), inf
    for row in g:
        for v, w in row:
            maximum[v] = max(maximum[v], w)
            if w > 0:
                least = min(least, w)
    if least == inf:
        least = 1
    levels = scales(maximum, least, cap, size)
    mult = 1

    class MeasuredHeap(BatchHeap):
        def take_below(self, end):
            removed = super().take_below(end)
            stats['far_tickets'] += len(removed)
            stats['batches'] += 1
            stats['max_batch'] = max(stats['max_batch'], len(removed))
            return removed

    while True:
        budget = mult * size
        width = choose_width(maximum, least, levels, budget)
        rounds, limit = 4 * mult, budget
        if override is not None:
            width, rounds = override
            if not 0 < width < inf or not isinstance(rounds, int) or rounds < 0:
                raise ValueError('expected positive width and nonnegative integer rounds')
            limit = inf
        trace = {'bands': [], 'failed': []}
        out = _run(g, source, width, rounds, limit, trace, far_type=MeasuredHeap, cap=cap)
        stats['trials'] += 1
        if out is not None:
            stats['local_pops'] += trace['repaired']
            return out
        stats['local_pops'] += trace['failed'][0][-1]
        stats['aborts'] += 1
        mult *= 2


def _reachable(graph, source):
    seen, q = {source}, [source]
    for u in q:
        for v, _ in graph[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return q


def shortest_paths(graph, source=0, *, split=True, stats=None, override=None):
    """Return distances by vertex. Use split=False for one global schedule.

    override=(width, rounds) is for a fixed global schedule. The default
    picks parameters separately on each strongly connected component.
    """
    if override is not None and split:
        raise ValueError('fixed schedules require split=False')
    if stats is None:
        stats = Counter()
    else:
        for field in ('far_tickets', 'batches', 'max_batch', 'local_pops',
                      'aborts', 'trials', 'components'):
            stats[field] = 0
    edges, _, _ = _prepare(graph, source)
    order = _reachable(edges, source)
    if not split:
        _, _, upper = _bounds(edges, source)
        cap = max(upper[v] for v in order)
        return solve_band(edges, source, cap, stats, override)

    group, parts = _components(edges, order)
    d, index = [inf] * len(graph), [0] * len(graph)
    d[source] = 0
    for c, part in enumerate(parts):
        stats['components'] += 1
        if len(part) > 1:
            for i, v in enumerate(part):
                index[v] = i
            local = [[(index[v], w) for v, w in edges[u] if group[v] == c] for u in part]
            root = min(part, key=d.__getitem__)
            offset = d[root]
            assert offset < inf
            _, _, upper = _bounds(local, index[root])
            cap = max(upper)
            # A path from the virtual source uses exactly one shifted edge.
            local.append([(i, Gap(d[v], offset)) for i, v in enumerate(part)
                          if d[v] <= offset + upper[i]])
            solved = solve_band(local, len(part), cap, stats)
            for i, v in enumerate(part):
                assert solved[i].right == offset
                d[v] = solved[i].left
        for u in part:
            for v, w in edges[u]:
                if group[v] != c:
                    d[v] = min(d[v], d[u] + w)
    return d
