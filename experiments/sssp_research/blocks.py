"""Batched priority queue for the bounded recursion. See README for the cost model.

Keys are immutable signatures with a unique vertex field. Blocks have disjoint
ordered ranges, but there is no order inside a block. Holes are allowed.
"""


def select(keys, i):
    """Deterministic linear-time selection using median-of-five groups."""
    while len(keys) > 32:
        groups = [sorted(keys[j:j + 5]) for j in range(0, len(keys), 5)]
        medians = [g[len(g) // 2] for g in groups]
        pivot = select(medians, len(medians) // 2)
        low = [x for x in keys if x < pivot]
        if i < len(low):
            keys = low
        elif i == len(low):  # all keys are distinct
            return pivot
        else:
            keys = [x for x in keys if x > pivot]
            i -= len(low) + 1
    return sorted(keys)[i]


def split(block, count):
    pivot = select(list(block.values()), count)
    left, right = {}, {}
    for v, key in block.items():
        (left if key < pivot else right)[v] = key
    return left, right, pivot


class Blocks:
    """The first separator is unused. Other separators are inclusive lower bounds."""

    def __init__(self, size, stats):
        self.size = size
        self.stats = stats
        self.rows = []  # (separator, {vertex: immutable key})
        self.loc = {}   # vertex -> containing dictionary

    def __bool__(self):
        return bool(self.loc)

    def erase(self, v):
        # Explicit worklists may leave completed entries for the pull filter.
        pass

    def put(self, v, key):
        old = self.loc.get(v)
        if old is not None:
            if old[v] <= key:
                return
            del old[v]
        if not self.rows:
            self.rows.append((None, {}))
        lo, hi = 0, len(self.rows)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.rows[mid][0] <= key:
                lo = mid
            else:
                hi = mid
        sep, row = self.rows[lo]
        row[v] = key
        self.loc[v] = row
        if len(row) == 4 * self.size:
            a, b, pivot = split(row, 2 * self.size)
            self.rows[lo:lo + 1] = [(sep, a), (pivot, b)]
            for block in (a, b):
                for u in block:
                    self.loc[u] = block
            self.stats['split'] += 1

    def pull(self, bound):
        """Return up to size IDs and the first unpulled key, or bound if empty."""
        count = min(self.size, len(self.loc))
        out = []
        i = 0
        while len(out) < count:
            row = self.rows[i][1]
            need = count - len(out)
            if len(row) <= need:
                out.extend(row)
                i += 1
            else:
                a, b, pivot = split(row, need)
                out.extend(a)
                self.rows[i] = (pivot, b)
                for v in b:
                    self.loc[v] = b
        for v in out:
            del self.loc[v]
        while i < len(self.rows) and not self.rows[i][1]:
            i += 1
        if i:
            del self.rows[:i]
        if not self.rows:
            return out, bound
        self.stats['finite_cut'] += 1
        return out, min(self.rows[0][1].values())

    def prepend(self, residual, cut):
        """Child rows precede every surviving parent key, including duplicates."""
        if not residual:
            return
        self.stats['merge'] += 1
        prefix, buf = [], {}
        for row in residual:
            assert len(row) <= self.size
            for v, key in row.items():
                assert key < cut
                old = self.loc.get(v)
                if old is not None:
                    assert cut <= old[v]
                    del old[v]
                self.loc[v] = buf
                buf[v] = key
            if len(buf) >= self.size:
                prefix.append((min(buf.values()), buf))
                buf = {}
        if buf:
            prefix.append((min(buf.values()), buf))
        if self.rows:
            self.rows[0] = (cut, self.rows[0][1])
        self.rows[:0] = prefix

    def export(self):
        return [row for _, row in self.rows if row]
