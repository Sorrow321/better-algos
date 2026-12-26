"""Adaptive, sorted enumeration of walk lengths. See notes/extensions.md for the bound."""
from bisect import bisect_left
from collections import deque
from heapq import heapify, heappop, heappush
from itertools import count
from math import inf

from .walk_helpers import scan, seed, meld


class Chains:
    """The i-th queue is nondecreasing. Only its head participates in the heap."""
    def __init__(self):
        self.tails = []  # negated final keys, including keys in exhausted queues
        self.rows = []
        self.heads = []
        self.peak = 0

    def push(self, x, item):
        i = bisect_left(self.tails, -x)
        if i == len(self.tails):
            self.rows.append(deque())
            self.tails.append(-x)
        else:
            self.tails[i] = -x
        if not self.rows[i]:
            heappush(self.heads, (x, i))
            self.peak = max(self.peak, len(self.heads))
        self.rows[i].append((x, item))

    def pop(self):
        x, i = heappop(self.heads)
        _, item = self.rows[i].popleft()
        if self.rows[i]:
            heappush(self.heads, (self.rows[i][0][0], i))
        return x, item


class Plain:
    """Control arm. Store every candidate separately with the same heap construction."""
    def __init__(self):
        self.heads = []
        self.serial = count()
        self.peak = 0

    def push(self, x, item):
        heappush(self.heads, (x, next(self.serial), item))
        self.peak = max(self.peak, len(self.heads))

    def pop(self):
        x, _, item = heappop(self.heads)
        return x, item


def enumerate_lengths(graph, source, target, frontier):
    """Yield costs online. No limit is needed. Cycles may make this generator infinite."""
    rev = [[] for _ in graph]
    for u, row in enumerate(graph):
        for v, w in row:
            rev[v].append((u, w))
    d, parent, order = scan(rev, seed(graph, target))
    if d[source] == inf:
        return
    local = [[] for _ in graph]
    roots = [None] * len(graph)
    for u in order:
        # For each tail, store all alternative edge choices in one binary heap.
        selected = parent[u]
        for v, w in graph[u]:
            if d[v] == inf:
                continue
            delta = w + d[v] - d[u]
            if v == selected and not delta:
                selected = -1  # remove one tree arc, not all parallel copies
            else:
                local[u].append((delta, v))
        heapify(local[u])
        # Persistent heap of just the local roots along the shortest suffix.
        prev = roots[parent[u]] if u != target else None
        first = (local[u][0][0], (u, 0), None, None, 1) if local[u] else None
        roots[u] = meld(prev, first)

    yield d[source]
    if roots[source] is not None:
        frontier.push(d[source] + roots[source][0], roots[source])
    while frontier.heads:
        length, (cost, (u, i), left, right, _) = frontier.pop()
        yield length
        base = length - cost
        # Replace final sidetrack with another tail or with a local sibling choice.
        for child in (left, right):
            if child is not None:
                frontier.push(base + child[0], child)
        for j in (2*i+1, 2*i+2):
            if j < len(local[u]):
                delta = local[u][j][0]
                frontier.push(base + delta, (delta, (u, j), None, None, 1))
        # Append a new sidetrack, retaining the current one.
        v = local[u][i][1]
        if roots[v] is not None:
            frontier.push(length + roots[v][0], roots[v])


def k_shortest_walks(graph, source, target, k):
    stream = enumerate_lengths(graph, source, target, Chains())
    return [length for _, length in zip(range(k), stream)]
