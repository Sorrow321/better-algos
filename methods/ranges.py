"""Range edges. O(q + n log n) total including index construction.

A single Dijkstra queue entry per group, with small local tables for all intervals.
Use repository cost conventions for the heap. All weights must be nonnegative.
"""
from math import inf, isqrt
from .fibonacci_heap import FibonacciHeap


class _Group:
    def __init__(self, vertices):
        size = len(vertices)
        self.vertices = vertices
        self.alive = (1 << size) - 1
        self.slots = []
        self.handle = None

    def slot(self, left, right):
        """Return a reference that survives per-group deduplication."""
        ref = [left, right]
        self.slots.append(ref)
        return ref

    def compact(self):
        # Only one group's quadratic equivalence table exists at a time.
        size = len(self.vertices)
        index = [-1] * (size*size)
        self.masks = []
        for ref in self.slots:
            left, right = ref
            pair = left*size + right - 1
            if index[pair] == -1:
                index[pair] = len(self.masks)
                self.masks.append((1 << right) - (1 << left))
            ref[:] = [index[pair]]
        self.slots.clear()
        self.fire = [None] * len(self.masks)
        self.costs = [inf] * len(self.masks)


class RangeEdgeGraph:
    def __init__(self, n):
        self.n = n
        self.edges = []

    def add_edge_to_range(self, u, left, right, weight):
        self.add_range_to_range(u, u+1, left, right, weight)

    def add_edge_from_range(self, left, right, v, weight):
        self.add_range_to_range(left, right, v, v+1, weight)

    def add_range_to_range(self, l1, r1, l2, r2, weight):
        """Every vertex in [l1,r1) can reach each in [l2,r2) for weight."""
        self.edges.append((l1, r1, l2, r2, weight))

    def shortest_paths(self, source):
        n = self.n
        b = max(2, isqrt(max(1, n.bit_length()-1)) + 1)
        groups, arcs, singles = [], [], []

        def new_row(size, width=b):
            row = []
            for begin in range(0, size, width):
                ids = list(range(len(arcs), len(arcs) + min(width, size-begin)))
                group = _Group(ids)
                gid = len(groups)
                groups.append(group)
                for i in range(len(ids)):
                    singles.append((gid, group.slot(i, i+1)))
                    arcs.append([])
                row.extend(ids)
            return row

        def connect(u, v):
            arcs[u].append((*singles[v], 0))

        vertices = new_row(n)
        levels = [(vertices, vertices)]
        for _ in range(2):
            down, up = levels[-1]
            size = (len(down)+b-1)//b
            parent, collector = new_row(size), new_row(size)
            for i in range(len(down)):
                connect(parent[i//b], down[i])
                connect(up[i], collector[i//b])
            levels.append((parent, collector))

        # Sparse table only over blocks of b^2 original vertices.
        sparse = [levels[-1]]
        half = 1
        total = len(sparse[0][0])
        while half * 2 <= total:
            down, up = sparse[-1]
            size = total - 2*half + 1
            parent, collector = new_row(size, 1), new_row(size, 1)
            for i in range(size):
                for j in (i, i+half):
                    connect(parent[i], down[j])
                    connect(up[j], collector[i])
            sparse.append((parent, collector))
            half *= 2

        def piece(row, left, right):
            g = singles[row[left]][0]
            start = left % b
            return g, groups[g].slot(start, start + right-left)

        def cover(left, right, out):
            direction = 0 if out else 1
            for level in levels[:2]:
                if left >= right:
                    return
                row = level[direction]
                if left//b == (right-1)//b:
                    yield piece(row, left, right)
                    return
                if left % b:
                    mid = (left//b + 1)*b
                    yield piece(row, left, mid)
                    left = mid
                if right % b:
                    mid = (right//b)*b
                    yield piece(row, mid, right)
                    right = mid
                left, right = left//b, right//b
            if left < right:
                rank = (right-left).bit_length()-1
                row = sparse[rank][direction]
                yield singles[row[left]]
                last = right - (1 << rank)
                if last != left:
                    yield singles[row[last]]

        rules = []
        for l1, r1, l2, r2, w in self.edges:
            targets = [(g, i, w) for g, i in cover(l2, r2, True)]
            for g, i in cover(l1, r1, False):
                rules.append((g, i, targets))
        for group in groups:
            group.compact()
        for g, (i,), targets in rules:
            if groups[g].fire[i] is None:
                groups[g].fire[i] = []
            groups[g].fire[i].extend(targets)

        heap = FibonacciHeap()
        distance = [inf] * len(arcs)

        def offer(g, ref, cost):
            group = groups[g]
            i = ref[0]
            if cost >= group.costs[i] or not group.alive & group.masks[i]:
                return
            group.costs[i] = cost
            if group.handle is None:
                group.handle = heap.push((cost, g))
            elif cost < group.handle.key[0]:
                heap.decrease_key(group.handle, (cost, g))

        offer(*singles[source], 0)
        while heap.smallest is not None:
            d, g = heap.pop()
            group = groups[g]
            group.handle = None
            for i, mask in enumerate(group.masks):
                active = mask & group.alive
                if active and group.costs[i] == d:
                    bit = active & -active
                    break
            else:
                raise AssertionError("Missing tentative distance")
            group.alive ^= bit
            u = group.vertices[bit.bit_length()-1]
            distance[u] = d
            next_cost = inf
            for i, mask in enumerate(group.masks):
                if mask & bit and group.fire[i] is not None:
                    arcs[u].extend(group.fire[i])
                    group.fire[i] = None
                if mask & group.alive:
                    next_cost = min(next_cost, group.costs[i])
            if next_cost < inf:
                group.handle = heap.push((next_cost, g))
            for other, i, w in arcs[u]:
                offer(other, i, d+w)
        return distance[:n]
