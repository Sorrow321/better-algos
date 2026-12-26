"""Exact SSSP by filtering possible improvements and repairing merge vertices.

An adjacency list contains (target, weight) pairs. Vertices are numbered from
zero. Use integers or fractions.Fraction for exact numerical experiments.
The theorem assumes exact comparisons and additions on nonnegative reals.
"""

from math import inf


class _Queue:
    """Fibonacci heap with vertex handles and swap-delete child arrays.

    Each vertex is inserted at most once. No find-min operation is needed,
    so a scan of the root list is deferred until extract-min.
    """

    def __init__(self, labels):
        n = len(labels)
        self.key = labels
        self.parent = [-1] * n
        self.children = [[] for _ in range(n)]
        self.position = [0] * n
        self.marked = [False] * n
        self.inserted = [False] * n
        self.roots = []
        self.size = self.peak = 0

    def improve(self, v, value):
        """Insert v or decrease its key to a strictly smaller value."""
        self.key[v] = value
        if not self.inserted[v]:
            self.inserted[v] = True
            self.roots.append(v)
            self.size += 1
            self.peak = max(self.peak, self.size)
            return

        p = self.parent[v]
        if p == -1 or self.key[p] <= value:
            return
        while True:
            siblings = self.children[p]
            last = siblings.pop()
            if last != v:
                i = self.position[v]
                siblings[i] = last
                self.position[last] = i
            self.parent[v] = -1
            self.marked[v] = False
            self.roots.append(v)
            v, p = p, self.parent[p]
            if p == -1:
                return
            if not self.marked[v]:
                self.marked[v] = True
                return

    def pop(self):
        self.size -= 1
        best = min(self.roots, key=self.key.__getitem__)
        for child in self.children[best]:
            self.parent[child] = -1
            self.marked[child] = False
            self.roots.append(child)
        self.children[best].clear()
        self._consolidate(a for a in self.roots if a != best)
        return best

    def _consolidate(self, roots):
        table = []
        for a in roots:
            degree = len(self.children[a])
            while degree < len(table) and table[degree] != -1:
                b, table[degree] = table[degree], -1
                if self.key[b] < self.key[a]:
                    a, b = b, a
                self.parent[b] = a
                self.position[b] = degree
                self.children[a].append(b)
                degree += 1
            while degree >= len(table):
                table.append(-1)
            table[degree] = a
        self.roots = [v for v in table if v != -1]


def _bounds(graph, source):
    """Bounds from minimum-hop paths and the last non-advancing arc."""
    n = len(graph)
    upper = [inf] * n
    upper[source] = 0
    level = [-1] * n
    level[source] = 0
    order = [source]
    crossing = [0]
    for u in order:
        i = level[u] + 1
        for v, w in graph[u]:
            if level[v] == -1:
                level[v] = i
                order.append(v)
                if i == len(crossing):
                    crossing.append(inf)
            if level[v] == i:
                crossing[i] = min(crossing[i], w)
                upper[v] = min(upper[v], upper[u] + w)

    for i in range(1, len(crossing)):
        crossing[i] += crossing[i - 1]

    # Every walk either advances at each step or has a last arc that
    # does not advance. Bound the prefix before that arc by crossing[].
    lower = upper.copy()
    for u in order:
        for v, w in graph[u]:
            if level[v] <= level[u]:
                lower[v] = min(lower[v], crossing[level[u]] + w)
    for u in order:
        for v, w in graph[u]:
            if level[v] > level[u]:
                lower[v] = min(lower[v], lower[u] + w)
    return order, lower, upper


def _components(edges, order):
    """Iterative Kosaraju decomposition in source-to-sink order."""
    n = len(edges)
    reverse = [[] for _ in range(n)]
    for u in order:
        for v, _ in edges[u]:
            reverse[v].append(u)
    seen = [False] * n
    finish = []
    for start in order:
        if seen[start]:
            continue
        stack = [(start, iter(edges[start]))]
        seen[start] = True
        while stack:
            u, row = stack[-1]
            for v, _ in row:
                if not seen[v]:
                    seen[v] = True
                    stack.append((v, iter(edges[v])))
                    break
            else:
                finish.append(u)
                stack.pop()
    group = [-1] * n
    parts = []
    for start in reversed(finish):
        if group[start] != -1:
            continue
        group[start] = len(parts)
        part = [start]
        for u in part:
            for v in reverse[u]:
                if group[v] == -1:
                    group[v] = len(parts)
                    part.append(v)
        parts.append(part)
    return group, parts


def _repair(part, edges, group, indegree, queue):
    """Relax internal edges, using the heap only for improved roots."""
    c = group[part[0]]
    roots = [u for u in part if indegree[u] > 1]
    if not roots:  # A directed cycle. Break it at one arbitrary vertex.
        roots = [part[0]]
        indegree[part[0]] = 2

    d = queue.key
    # First propagate all entry labels down the disjoint trees. Hold
    # messages to roots until all trees have used their original values.
    scan = roots.copy()
    messages = []
    for u in scan:
        for v, w in edges[u]:
            if group[v] != c:
                continue
            cost = d[u] + w
            if indegree[v] == 1:
                d[v] = min(d[v], cost)
                scan.append(v)
            elif cost < d[v]:
                messages.append((v, cost))
    for v, cost in messages:
        if cost < d[v]:
            queue.improve(v, cost)

    count = 0
    while queue.roots:
        count += 1
        scan = [queue.pop()]
        for u in scan:
            for v, w in edges[u]:
                if group[v] != c:
                    continue
                cost = d[u] + w
                if cost >= d[v]:
                    continue
                if indegree[v] == 1:
                    d[v] = cost
                    scan.append(v)
                else:
                    queue.improve(v, cost)
    return len(roots), count


def shortest_paths(graph, source=0, stats=None):
    """Return distances indexed by vertex, with math.inf for unreachable ones.

    Supply a dictionary to stats to record the sizes of the reduced graph
    and the number of priority queue extractions in each cyclic component.
    """
    n = len(graph)
    if not 0 <= source < n:
        raise ValueError("invalid source")
    for row in graph:
        for v, w in row:
            if not 0 <= v < n or not 0 <= w < inf:
                raise ValueError("expected valid endpoints and finite nonnegative weights")

    order, lower, upper = _bounds(graph, source)
    edges = [[] for _ in range(n)]
    for u in order:
        for v, w in graph[u]:
            if u != v and lower[u] + w < upper[v]:
                edges[u].append((v, w))
    group, parts = _components(edges, order)
    indegree = [0] * n
    for u in order:
        for v, _ in edges[u]:
            if group[u] == group[v]:
                indegree[v] += 1

    d = upper.copy()
    queue = _Queue(d)
    summary = []
    peaks = []
    for part in parts:
        if len(part) > 1:
            queue.peak = 0
            root_count, count = _repair(part, edges, group, indegree, queue)
            summary.append((len(part), root_count, count))
            peaks.append(queue.peak)
        for u in part:
            for v, w in edges[u]:
                if group[v] != group[u]:
                    d[v] = min(d[v], d[u] + w)

    if stats is not None:
        stats.update(
            reachable=len(order),
            kept_edges=sum(map(len, edges)),
            wrong_initial=sum(d[v] < upper[v] for v in order),
            cyclic_components=summary,
            queue_peaks=peaks,
            extractions=sum(k for _, _, k in summary),
        )
    return d


def shortest_path_tree(graph, distances, source=0):
    """Find a tree on tight arcs, even in zero-cost cycles.

    Each non-source reachable vertex is assigned (parent, outgoing arc
    index at parent). Other entries are None.
    """
    parent = [None] * len(graph)
    order = [source]
    for u in order:
        for i, (v, w) in enumerate(graph[u]):
            if v != source and parent[v] is None and distances[u] + w == distances[v]:
                parent[v] = (u, i)
                order.append(v)
    return parent
