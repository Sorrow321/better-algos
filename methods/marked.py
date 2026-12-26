"""Nearest active site on an unweighted tree, with predicted endpoint sets.

The prediction describes possible sites and possible query points. It does
not predict the order, subset activated, or times of any operations.
"""
from math import inf


def _traverse(tree, root):
    n = len(tree)
    order, parent, depth = [root], [-1]*n, [0]*n
    for v in order:
        for u in tree[v]:
            if u != parent[v]:
                parent[u] = v
                depth[u] = depth[v] + 1
                order.append(u)
    return order, parent, depth


def separator(tree, roles):
    """Bit 1 means potential mark, bit 2 means potential query."""
    order, parent, _ = _traverse(tree, 0)
    uncovered = bytearray(roles)
    chosen = []
    for x in reversed(order):
        if uncovered[x] == 3:
            chosen.append(x)
        elif parent[x] != -1:
            uncovered[parent[x]] |= uncovered[x]
    return chosen


def _compress(tree, chosen):
    """Retain selected vertices and branching points, along with true depths."""
    n = len(tree)
    # A singleton dummy core also handles an empty set of admissible pairs.
    root = chosen[0] if chosen else 0
    order, parent, depth = _traverse(tree, root)
    retain = bytearray(n)
    retain[root] = 1
    for x in chosen:
        retain[x] = 1

    # If x is not kept but lies on the hull, below[x] is the lower endpoint
    # of the contracted edge. Outside the hull it is -1.
    below, vertices = [-1]*n, []
    for x in reversed(order):
        if retain[x]:
            below[x] = x
            vertices.append(x)
        p = parent[x]
        if p != -1 and below[x] != -1:
            if below[p] != -1:
                retain[p] = 1
            below[p] = below[x]

    index = [-1]*n
    vertices.reverse()
    for i, x in enumerate(vertices):
        index[x] = i
    up = [-1]*n
    parents = [-1]*len(vertices)
    ports = [None]*n
    for x in order:
        p = parent[x]
        if retain[x]:
            if p != -1:
                parents[index[x]] = index[up[p]]
            up[x] = x
            ports[x] = ((index[x], 0),)
        elif below[x] >= 0:
            hi, lo = up[p], below[x]
            up[x] = hi
            ports[x] = ((index[hi], depth[x]-depth[hi]), (index[lo], depth[lo]-depth[x]))
        else:
            ports[x] = tuple((i, d+1) for i, d in ports[p])
    return parents, [depth[x] for x in vertices], ports


class _Paths:
    """Biased chain search. Parent IDs precede child IDs, root ID is zero."""
    def __init__(self, parents, depth, initial=None):
        self.parent, self.depth = parents, depth
        n = len(parents)
        size, heavy = [1]*n + [0], [-1]*n
        for i in range(n-1, 0, -1):
            p = parents[i]
            size[p] += size[i]
            if size[i] > size[heavy[p]]:
                heavy[p] = i

        self.head, self.root = [-1]*n, [-1]*n
        self.left, self.right = [-1]*n, [-1]*n
        self.side = [inf]*n if initial is None else [0 if x else inf for x in initial]
        self.down, self.up = [inf]*(n+1), [inf]*(n+1)
        priority = [0]*n
        # Descending head order ensures that all the light subtrees of a
        # chain have already contributed when rebuilding after a missed hint.
        for head in range(n-1, -1, -1):
            if head and heavy[parents[head]] == head:
                continue
            stack, start, x = [], 0, head
            while x != -1:
                self.head[x] = head
                y = heavy[x]
                end = start + size[x] - size[y]
                priority[x] = (start ^ end).bit_length()
                start = end
                while stack and priority[stack[-1]] < priority[x]:
                    self.left[x] = stack.pop()
                if stack:
                    self.right[stack[-1]] = x
                stack.append(x)
                x = y
            top = self.root[head] = stack[0]
            if initial is not None:
                nodes = [top]
                for x in nodes:
                    nodes.extend(c for c in (self.left[x], self.right[x]) if c != -1)
                for x in reversed(nodes):
                    l, r = self.left[x], self.right[x]
                    self.down[x] = min(self.side[x]+depth[x], self.down[l], self.down[r])
                    self.up[x] = min(self.side[x]-depth[x], self.up[l], self.up[r])
                if head:
                    p = parents[head]
                    self.side[p] = min(self.side[p], self.down[top]-depth[p])

    def add(self, x, offset):
        while offset < self.side[x]:
            self.side[x] = offset
            head = self.head[x]
            root = v = self.root[head]
            hi, lo = offset+self.depth[x], offset-self.depth[x]
            while True:
                if hi < self.down[v]:
                    self.down[v] = hi
                if lo < self.up[v]:
                    self.up[v] = lo
                if v == x:
                    break
                v = self.left[v] if x < v else self.right[v]
            x = self.parent[head]
            if x < 0:
                break
            offset = self.down[root] - self.depth[x]

    def get(self, x, offset, best):
        base = self.depth[x] + offset
        while x >= 0 and base-self.depth[x] < best:
            head = self.head[x]
            v = self.root[head]
            extra = base - 2*self.depth[x]
            while True:
                if v <= x:
                    best = min(best, base+self.up[self.left[v]], base+self.side[v]-self.depth[v])
                if v >= x:
                    best = min(best, extra+self.down[self.right[v]], extra+self.side[v]+self.depth[v])
                if v == x:
                    break
                v = self.left[v] if x < v else self.right[v]
            x = self.parent[head]
        return best


class _Small:
    """Eager updates are cheap on a fixed-size contracted tree."""
    def __init__(self, parents, depth):
        self.best = [inf]*len(parents)
        self.edges = [[] for _ in parents]
        for x in range(1, len(parents)):
            p = parents[x]
            weight = depth[x]-depth[p]
            self.edges[p].append((x, weight))
            self.edges[x].append((p, weight))

    def add(self, x, offset):
        if offset >= self.best[x]:
            return
        self.best[x] = offset
        todo = [x]
        for v in todo:
            for u, w in self.edges[v]:
                if self.best[v]+w < self.best[u]:
                    self.best[u] = self.best[v]+w
                    todo.append(u)


class CentroidTree:
    """API-compatible replacement with an optional forecast. Marks are permanent."""
    def __init__(self, tree, *, sites=None, clients=None):
        n = len(tree)
        self.tree = tree
        self.marked = bytearray(n)
        self.roles = bytearray(n)
        for v in range(n) if sites is None else sites:
            self.roles[v] = 1
        for v in range(n) if clients is None else clients:
            self.roles[v] |= 2
        chosen = separator(tree, self.roles)
        self.kappa = len(chosen)
        parents, depth, self.ports = _compress(tree, chosen)
        self.core_size = len(parents)
        if self.core_size <= 16:
            self.engine = _Small(parents, depth)
            self.small = self.engine.best
        else:
            self.engine = _Paths(parents, depth)
            self.small = None
        self.rebuilt = False

    def _full(self):
        n = len(self.tree)
        order, parent, depth = _traverse(self.tree, 0)
        index = [0]*n
        for i, x in enumerate(order):
            index[x] = i
        self.ports = [((i, 0),) for i in index]
        self.engine = _Paths([-1] + [index[parent[x]] for x in order[1:]],
                             [depth[x] for x in order],
                             [self.marked[x] for x in order])
        self.core_size = n
        self.roles = bytearray([3])*n
        self.rebuilt = True
        self.small = None

    def mark(self, v):
        if self.marked[v]:
            return
        self.marked[v] = 1
        if not self.roles[v] & 1:
            self._full()
            return
        for node, offset in self.ports[v]:
            self.engine.add(node, offset)

    def distance_to_marked(self, v):
        if not self.roles[v] & 2:
            self._full()
        if self.marked[v]:
            return 0
        if self.small is not None:
            ports = self.ports[v]
            a, d = ports[0]
            best = self.small[a] + d
            if len(ports) == 1:
                return best
            b, e = ports[1]
            return min(best, self.small[b]+e)
        best = inf
        for node, offset in self.ports[v]:
            best = self.engine.get(node, offset, best)
        return best

    query = distance_to_marked
