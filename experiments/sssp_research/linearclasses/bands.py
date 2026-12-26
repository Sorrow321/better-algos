"""Two active distance bands, bounded propagation and exact local repair.

Use exact weights (integers or fractions) for the comparison-addition model.
The optional auto schedule chooses the scale without knowing any distances.
"""
from math import inf
from ..adaptive.repair import _Queue, _bounds, shortest_path_tree
from ..blocks import select


class _Far(_Queue):
    """A Fibonacci heap with constant time minimum lookup."""
    smallest = -1

    def improve(self, v, value):
        super().improve(v, value)
        if self.smallest == -1 or value < self.key[self.smallest]:
            self.smallest = v

    def take_below(self, end):
        while self.size and self.key[self.smallest] < end:
            yield self.pop()

    def pop(self):
        v = super().pop()
        self.smallest = min(self.roots, key=self.key.__getitem__, default=-1)
        return v


def _prepare(graph, source):
    n = len(graph)
    if not 0 <= source < n:
        raise ValueError("invalid source")
    for row in graph:
        for v, w in row:
            if not 0 <= v < n or not 0 <= w < inf:
                raise ValueError("expected valid endpoints and finite nonnegative weights")
    order, lower, upper = _bounds(graph, source)
    edges = [[] for _ in graph]
    maximum = [0] * n
    least = inf
    for u in order:
        for v, w in graph[u]:
            # Equality preserves every edge of a simple shortest path.
            if u != v and v != source and lower[u] + w <= upper[v]:
                edges[u].append((v, w))
                maximum[v] = max(maximum[v], w)
                if w > 0:
                    least = min(least, w)
    return edges, maximum, (1 if least == inf else least)


def _scale(maximum, least, allowed):
    n = len(maximum)
    if allowed >= n:
        return least
    pivot, _ = select([(x, v) for v, x in enumerate(maximum)], n - 1 - allowed)
    return max(pivot, least)


def _run(edges, source, width, rounds, limit, stats, *, far_type=_Far, cap=inf):
    """Abort if the total bit-length charge of repair extractions exceeds limit."""
    n = len(edges)
    d = [inf] * n
    d[source] = 0
    far = far_type([inf] * n)
    local = _Queue(d)
    proposed = [inf] * n
    start = 0
    seeds = [(source, 0)]
    total = work = 0
    while seeds or far.size:
        if not seeds:
            start = far.key[far.smallest]
        end = start + width
        if end == start:
            raise ArithmeticError("band width lost to rounding")
        following = end + width
        if far.size and far.key[far.smallest] < end:
            for u in far.take_below(end):
                seeds.append((u, far.key[u]))
        active = [u for u, key in seeds if d[u] == key]
        seeds = []
        if not active:  # only stale keys
            start = end
            continue
        in_band = active.copy()
        for _ in range(rounds):
            if not active:
                break
            changed = []
            for u in active:
                for v, w in edges[u]:
                    x = d[u] + w
                    if x <= cap and x < end and x < d[v] and x < proposed[v]:
                        if proposed[v] == inf:
                            changed.append(v)
                        proposed[v] = x
            for v in changed:
                if d[v] >= end:
                    in_band.append(v)
                d[v], proposed[v] = proposed[v], inf
            active = changed
        # The only possible violations begin at the final changed frontier.
        # Each improved head goes into the local queue exactly once.
        wrong = []
        local.peak = 0

        def propagate(u):
            for v, w in edges[u]:
                x = d[u] + w
                if x <= cap and x < end and x < d[v]:
                    if d[v] >= end:
                        in_band.append(v)
                    local.improve(v, x)

        for u in active:
            propagate(u)
        while local.size:
            work += local.size.bit_length()
            if work > limit:
                if stats is not None:
                    stats["failed"].append((width, rounds, sum(far.inserted), total))
                return None
            u = local.pop()
            total += 1
            wrong.append(u)
            propagate(u)
        if stats is not None:
            stats["bands"].append((start, end, len(in_band), wrong, local.peak))
        # Each settled tail offers its future labels exactly once.
        for u in in_band:
            for v, w in edges[u]:
                x = d[u] + w
                if x <= cap and x < d[v]:
                    assert x >= end
                    d[v] = x
                    if x < following:
                        seeds.append((v, x))
                    else:
                        far.improve(v, x)
        start = end
    if stats is not None:
        stats.update(width=width, rounds=rounds, repaired=total,
                     far=sum(far.inserted), repair_charge=work)
    return d


def shortest_paths(graph, source=0, *, width=None, rounds=None, stats=None):
    """Return distances. Supply width or rounds to try one fixed schedule.

    With both omitted, increase the repair budget geometrically. An explicit
    width must be positive. An explicit round count must be nonnegative.
    """
    if width is not None and not 0 < width < inf:
        raise ValueError("expected finite positive width")
    if rounds is not None and (not isinstance(rounds, int) or rounds < 0):
        raise ValueError("expected nonnegative integer round count")
    edges, maximum, least = _prepare(graph, source)
    n = len(graph)
    size = n + sum(map(len, edges))
    auto = width is None and rounds is None
    multiplier = 1
    if stats is not None:
        stats["failed"] = []
    while True:
        budget = min(n, multiplier * size // n.bit_length())
        scale = width if width is not None else _scale(maximum, least, budget)
        hops = rounds if rounds is not None else 4 * multiplier
        if stats is not None:
            stats.update(bands=[], attempts=multiplier.bit_length())
        limit = multiplier * size if auto else inf
        result = _run(edges, source, scale, hops, limit, stats)
        if result is not None:
            return result
        multiplier *= 2
