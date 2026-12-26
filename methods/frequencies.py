"""Offline subtree frequency thresholds via adjacent occurrences and packed deltas.

Vertices are numbered 0..n-1. The tree is nonempty, root arbitrary.
All colors are integers. Dense codes in 0..n-1 avoid hashing altogether.
"""
from .lca import LCA


def _merges(row, lca):
    """Yield (LCA, left multiplicity, right multiplicity) in Cartesian postorder."""
    stack = []
    depth = lca.depth
    for i in range(1, len(row)+1):
        if i < len(row):
            x = lca.lca(row[i-1], row[i])
            h = depth[x]
        else:
            h = -1
        start = i-1
        while stack and depth[stack[-1][0]] >= h:
            node, mid, start = stack.pop()
            yield node, mid-start, i-mid
        if h != -1:
            stack.append((x, i, start))


def _classes(colors, lca):
    n = len(colors)
    if all(0 <= c < n for c in colors):
        rows = [None]*n
        for v in lca.order[:-1]:
            c = colors[v]
            if rows[c] is None:
                rows[c] = []
            rows[c].append(v)
        return (row for row in rows if row and len(row) > 1)
    rows = {}
    for v in lca.order[:-1]:
        rows.setdefault(colors[v], []).append(v)
    return (row for row in rows.values() if len(row) > 1)


def profile(tree, colors, root=0):
    """Smallest mode, multiplicity, sum of tied modes and distinct count at each vertex."""
    lca = LCA(tree, root)
    n = len(colors)
    mode, frequency, total, distinct = list(colors), [1]*n, list(colors), [1]*n

    def offer(x, f, first, weight):
        if frequency[x] < f:
            frequency[x], mode[x], total[x] = f, first, weight
        elif frequency[x] == f:
            mode[x] = min(mode[x], first)
            total[x] += weight

    for row in _classes(colors, lca):
        c = colors[row[0]]
        for x, a, b in _merges(row, lca):
            distinct[x] -= 1
            offer(x, a+b, c, c)
    for i in range(n-1, 0, -1):
        p, x = lca.order[lca.above[i]], lca.order[i]
        distinct[p] += distinct[x]
        offer(p, frequency[x], mode[x], total[x])
    return mode, frequency, total, distinct


def most_frequent_colors(tree, colors, root=0):
    return profile(tree, colors, root)[0]


def distinct_in_subtrees(tree, values, root=0):
    return profile(tree, values, root)[3]


class _Thresholds:
    """Range +/- 1 and point read. Operand t=k-1 is zero-based."""

    def __init__(self, n):
        w = n.bit_length()
        self.s = s = w.bit_length()
        self.B = B = ((w+s-1)//s)*s
        self.width = width = (2*s).bit_length()
        self.mask = (1 << width)-1
        self.pattern = [0]
        for _ in range(s):
            self.pattern.append((self.pattern[-1] << width) | 1)
        self.base = s*self.pattern[-1]
        blocks = (n+s-1)//s
        self.packed = [self.base]*blocks
        self.touches = [0]*blocks
        self.whole = [0]*((n+B-1)//B)
        self.middle = [0]*blocks
        self.values = [0]*(s*blocks)

    def _partial(self, block, start, end, delta):
        self.packed[block] += delta * (self.pattern[end-start] << (self.width*start))
        self.touches[block] += 1
        if self.touches[block] == self.s:
            bits = self.packed[block]
            for i in range(block*self.s, (block+1)*self.s):
                self.values[i] += (bits & self.mask)-self.s
                bits >>= self.width
            self.packed[block] = self.base
            self.touches[block] = 0

    def add(self, left, right, delta):
        if right == left+1:
            self.values[left] += delta
            return
        s, B = self.s, self.B
        if left % s:
            end = min(right, left+s-left%s)
            self._partial(left//s, left%s, left%s+(end-left), delta)
            left = end
        if left == right:
            return
        if right % s:
            self._partial(right//s, 0, right%s, delta)
            right -= right%s
        while left < right and left % B:
            self.middle[left//s] += delta
            left += s
        while left+B <= right:
            self.whole[left//B] += delta
            left += B
        while left < right:
            self.middle[left//s] += delta
            left += s

    def read(self, i):
        block, pos = divmod(i, self.s)
        field = (self.packed[block] >> (self.width*pos)) & self.mask
        return self.values[i] + self.middle[block] + self.whole[i//self.B] + field-self.s


def at_least(tree, colors, queries, root=0):
    """Number of colors occurring >= k times for each (vertex,k), k>=1."""
    n = len(colors)
    lca = LCA(tree, root)
    size = [1]*n
    for i in range(n-1, 0, -1):
        size[lca.above[i]] += size[i]

    events = [[] for _ in range(n)]
    for row in _classes(colors, lca):
        for x, a, b in _merges(row, lca):
            if a > b:
                a, b = b, a
            events[lca.number[x]].append((a, b))

    pending = [[] for _ in range(n+1)]
    answers = [0]*len(queries)
    for j, (v, k) in enumerate(queries):
        if k < 1:
            raise ValueError("k must be positive")
        i = lca.number[v]
        if k <= size[i]:
            pending[i].append((j, k-1, -1))
            pending[i+size[i]].append((j, k-1, 1))
            if k == 1:
                answers[j] = size[i]   # each vertex contributes one singleton

    counts = _Thresholds(n)
    for i, batch in enumerate(pending):
        for j, t, sign in batch:
            answers[j] += sign*counts.read(t)
        if i < n:
            for a, b in events[i]:
                counts.add(0, a, -1)
                counts.add(b, a+b, 1)
    return answers
