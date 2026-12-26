"""MEX of a Subarray, offline: O(n + q) if few gaps matter, else O((n + q) log log n)."""

DEPTH = 4  # linear time for up to about (n + q) ** (1 - 1 / DEPTH) useful gaps


def range_mex(a: list[int], queries: list[tuple[int, int]]) -> list[int]:
    """Return the smallest non-negative integer not in a[left:right] for every query."""
    n = len(a)
    answers = [0] * len(queries)
    by_right: list[list[int]] = [[] for _ in range(n + 1)]
    for q, (left, right) in enumerate(queries):
        if left < right:
            by_right[right].append(q)

    total = n + len(queries) + 1
    fan = 2
    while fan**DEPTH < total:
        fan += 1

    pre = _prefix_mex(a)  # pre[r] = mex of a[:r]
    suf = _prefix_mex(a[::-1])[::-1]  # suf[l] = mex of a[l:]
    m = pre[n]

    start = [0] * n  # start[s] = L if the gap [L, s) of a[s] is a candidate, else 0
    opens = bytearray(n)  # opens[p] = 1 if a candidate gap starts right after p
    seen = [-1] * m
    for s, x in enumerate(a):
        if 0 <= x < m:
            p = seen[x]
            seen[x] = s
            if 0 <= p < s - 1 and pre[s] > x and suf[p + 1] > x:
                start[s] = p + 1
                opens[p] = 1

    useful = _useful_gaps(a, start, opens, m, fan, total // fan)
    if useful is None:
        index = _Staircase(n, m)
    else:
        start = useful
        index = _PrefixMinTree(start, fan, m)

    for r in range(n, 0, -1):
        if r < n and start[r]:
            index.add(start[r], a[r])
        for q in by_right[r]:
            left = queries[q][0]
            answers[q] = min(pre[r], suf[left], index.get(left))
    return answers


def _prefix_mex(a: list[int]) -> list[int]:
    n = len(a)
    seen = bytearray(n + 2)
    mex = 0
    result = [0]
    for x in a:
        if 0 <= x <= n:
            seen[x] = 1
        while seen[mex]:
            mex += 1
        result.append(mex)
    return result


def _useful_gaps(a, start, opens, m, fan, limit):
    """Keep only non-dominated gaps; return None if there are more than limit."""
    n = len(a)
    powers = [fan**i for i in range(DEPTH)]
    # last[x] = n means "no open gap"; indices from m on are list sentinels.
    last = [n] * (m + m // fan + 1)
    # On level i, block b keeps its open values in a ring ordered by last;
    # newer[i][m + b] is the oldest one.
    newer = [[]]
    older = [[]]
    for width in powers[1:]:
        ring = list(range(m + m // width + 1))
        newer.append(ring)
        older.append(ring[:])

    def find(z, bound):
        """Smallest open value >= z with last < bound, or m."""
        level = 0
        while z * powers[level] < m:
            oldest = newer[level][m + z] if level else z
            if last[oldest] < bound:
                if level == 0:
                    return z
                level -= 1
                z *= fan
            else:
                z += 1
                while level < DEPTH - 1 and z % fan == 0:
                    z //= fan
                    level += 1
        return m

    result = [0] * n
    is_record = bytearray(m + 1)
    is_record[m] = 1  # sentinel
    before = [-1] * (m + 1)  # previous record by value
    front = m  # smallest record
    created = 0
    for s, x in enumerate(a):
        if start[s]:  # the gap of x closes
            for i in range(1, DEPTH):
                p, t = older[i][x], newer[i][x]
                newer[i][p] = t
                older[i][t] = p
            last[x] = n
            if is_record[x]:
                result[s] = start[s]
                is_record[x] = 0
                p = before[x]
                z = find(x + 1, last[p] if p >= 0 else n)
                if p < 0:
                    front = z
                while not is_record[z]:
                    created += 1
                    if created > limit:
                        return None
                    is_record[z] = 1
                    before[z] = p
                    p = z
                    z = find(z + 1, last[z])
                before[z] = p
        if opens[s]:  # a new gap of x opens
            last[x] = s
            for i in range(1, DEPTH):
                b = m + x // powers[i]
                p = older[i][b]
                newer[i][p] = x
                older[i][x] = p
                newer[i][x] = b
                older[i][b] = x
            if x < front:
                created += 1
                if created > limit:
                    return None
                is_record[x] = 1
                before[x] = -1
                before[front] = x
                front = x
    return result


class _PrefixMinTree:
    """Prefix minimum over the ranks of L: add O(DEPTH * fan), get O(DEPTH)."""

    def __init__(self, start, fan, m):
        n = len(start)
        self.fan = fan
        self.rank = [0] * (n + 1)
        for left in start:
            if left:
                self.rank[left] = 1
        for i in range(1, n + 1):
            self.rank[i] += self.rank[i - 1]
        size = self.rank[n] + 1
        self.levels = []
        for _ in range(DEPTH):
            self.levels.append([m] * size)
            size = (size - 1) // fan + 1

    def add(self, left, x):
        i = self.rank[left]
        for row in self.levels:
            end = min(len(row), (i // self.fan + 1) * self.fan)
            j = i
            while j < end and row[j] > x:
                row[j] = x
                j += 1
            i //= self.fan

    def get(self, left):
        i = self.rank[left]
        best = self.levels[0][i]
        for level in range(1, DEPTH):
            i //= self.fan
            if i % self.fan:
                best = min(best, self.levels[level][i - 1])
        return best


class _Staircase:
    """Keys L increase, values x strictly decrease; add and get in O(log log n)."""

    def __init__(self, n, m):
        self.n = n
        self.value = [m] * (n + 1)
        self.next = [n + 1] * (n + 1)
        self.keys = _Veb(n.bit_length())
        self.keys.insert(0)

    def add(self, left, x):
        p = self.keys.pred(left)
        if self.value[p] <= x:
            return
        t = self.next[p]
        while t <= self.n and self.value[t] >= x:
            self.keys.delete(t)
            t = self.next[t]
        self.next[p] = left
        self.next[left] = t
        self.value[left] = x
        self.keys.insert(left)

    def get(self, left):
        return self.value[self.keys.pred(left)]


class _Veb:
    """van Emde Boas tree; at most 32 keys are stored as a bit mask."""

    __slots__ = ("low", "bits", "lo", "hi", "summary", "parts")

    def __init__(self, width):
        self.low = width // 2 if width > 5 else 0
        self.bits = 0
        self.lo = self.hi = -1  # lo is not stored in parts
        if self.low:
            self.summary = _Veb(width - self.low)
            self.parts = [None] * (1 << (width - self.low))

    def min(self):
        return self.lo if self.low else (self.bits & -self.bits).bit_length() - 1

    def max(self):  # -1 if empty
        return self.hi if self.low else self.bits.bit_length() - 1

    def insert(self, x):  # x is absent
        if not self.low:
            self.bits |= 1 << x
            return
        if self.lo < 0:
            self.lo = self.hi = x
            return
        if x < self.lo:
            x, self.lo = self.lo, x
        if x > self.hi:
            self.hi = x
        h, rest = x >> self.low, x & ((1 << self.low) - 1)
        part = self.parts[h]
        if part is None:
            part = self.parts[h] = _Veb(self.low)
        if part.max() < 0:
            self.summary.insert(h)
        part.insert(rest)

    def delete(self, x):  # x is present
        if not self.low:
            self.bits ^= 1 << x
            return
        if self.lo == self.hi:
            self.lo = self.hi = -1
            return
        if x == self.lo:
            h = self.summary.min()
            x = self.lo = (h << self.low) | self.parts[h].min()
        h, rest = x >> self.low, x & ((1 << self.low) - 1)
        self.parts[h].delete(rest)
        if self.parts[h].max() < 0:
            self.summary.delete(h)
        if x == self.hi:
            h = self.summary.max()
            self.hi = self.lo if h < 0 else (h << self.low) | self.parts[h].max()

    def pred(self, x):  # largest key <= x, or -1
        if not self.low:
            return (self.bits & ((2 << x) - 1)).bit_length() - 1
        if self.lo < 0 or x < self.lo:
            return -1
        if x >= self.hi:
            return self.hi
        h, rest = x >> self.low, x & ((1 << self.low) - 1)
        part = self.parts[h]
        if part is not None and 0 <= part.min() <= rest:
            return (h << self.low) | part.pred(rest)
        h = self.summary.pred(h - 1) if h else -1
        return self.lo if h < 0 else (h << self.low) | self.parts[h].max()


if __name__ == "__main__":
    import random

    a = [1, 0, 3, 1, 2, 0]
    assert range_mex(a, [(0, 6), (0, 3), (2, 5), (3, 3)]) == [4, 2, 0, 0]
    assert range_mex([], [(0, 0)]) == [0]

    def brute(b, left, right):
        present = set(b[left:right])
        return next(x for x in range(len(b) + 1) if x not in present)

    for step in range(3000):
        n, k = random.randint(0, 90), random.randint(1, 12)
        if step % 2:
            a = [i % k for i in range(n)]  # many useful gaps: van Emde Boas branch
        else:
            a = [random.randint(-1, k) for _ in range(n)]
        qs = [
            tuple(sorted((random.randint(0, n), random.randint(0, n))))
            for _ in range(random.randint(0, 40))
        ]
        assert range_mex(a, qs) == [brute(a, *query) for query in qs]
