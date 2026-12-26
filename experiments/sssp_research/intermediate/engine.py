"""Local search using pairwise common-head masks. See forest.md."""
from collections import Counter
from functools import cmp_to_key
from heapq import heappush, heappop


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def least_bit(mask):
    return (mask & -mask).bit_length() - 1


def arc_key(label, u, slot):
    weight, v = slot
    return label[0] + weight, label[1] + 1, v, u


class Tables:
    def __init__(self, rows, colors=None):
        self.rows = rows
        incoming = {}
        self.live = [(1 << len(row)) - 1 for row in rows]
        for u, row in enumerate(rows):
            assert sorted(row) == row
            assert len({x for w, x in row}) == len(row)
            for i, (w, x) in enumerate(row):
                bucket = x if colors is None else (x, colors[u])
                incoming.setdefault(bucket, []).append((u, i))
        self.translate_map = {}
        for predecessors in incoming.values():
            for u, i in predecessors:
                for v, j in predecessors:
                    if v != u:
                        self.translate_map.setdefault((u, v), {})[j] = i

        self.order = {}
        self.suffix = {}
        for (u, v), mapping in self.translate_map.items():
            def compare(first, second):
                i, j = first
                a, b = second
                left = rows[u][i][0] + rows[v][b][0]
                right = rows[u][a][0] + rows[v][j][0]
                return (left > right) - (left < right)

            ordered = sorted(((i, j) for j, i in mapping.items()), key=cmp_to_key(compare))
            self.order[u, v] = ordered
            suffix = [0] * (len(ordered) + 1)
            for r in range(len(ordered) - 1, -1, -1):
                suffix[r] = suffix[r + 1] | (1 << ordered[r][0])
            self.suffix[u, v] = suffix

    def translate(self, u, v, mask):
        if u == v:
            return mask
        mapping = self.translate_map.get((u, v), {})
        return sum(1 << mapping[j] for j in bits(mask) if j in mapping)

    def losers(self, u, v, label):
        if (u, v) not in self.order:
            return 0
        ordered = self.order[u, v]
        lo, hi = 0, len(ordered)
        while lo < hi:
            r = (lo + hi) // 2
            i, j = ordered[r]
            if arc_key(label[u], u, self.rows[u][i]) > arc_key(label[v], v, self.rows[v][j]):
                hi = r
            else:
                lo = r + 1
        return self.suffix[u, v][lo] & self.translate(u, v, self.live[v])


class Batched:
    def __init__(self, tables, b, label, visited, lower, upper, stats):
        self.T, self.b, self.label, self.visited = tables, b, label, visited
        self.lower, self.upper, self.stats = lower, upper, stats
        self.reps, self.tails, self.heap = [], [], []
        self.mask, self.version = {}, Counter()

    def set_mask(self, u, mask):
        self.version[u] += 1
        self.mask[u] = mask
        if mask:
            i = least_bit(mask)
            key = arc_key(self.label[u], u, self.T.rows[u][i])
            heappush(self.heap, (key, u, self.version[u]))

    def activate(self, u):
        self.tails.append(u)
        residual = self.T.live[u]
        for v, rep in self.reps:
            residual &= ~self.T.translate(u, v, rep)
        saved = group = 0
        for i in bits(residual):
            slot = self.T.rows[u][i]
            if arc_key(self.label[u], u, slot) >= self.upper:
                break
            x = slot[1]
            if x in self.visited:
                group |= 1 << i
                if group.bit_count() == self.b:
                    self.reps.append((u, group))
                    self.stats["representatives"] += 1
                    group = 0
            elif self.label[x] < self.lower:
                self.stats["deleted"] += 1
                self.T.live[u] &= ~(1 << i)
            else:
                saved |= 1 << i
                if saved.bit_count() == self.b + 1:
                    self.stats["truncated"] += 1
                    break
        self.set_mask(u, saved)

    def close(self):
        self.stats["closed"] += 1
        for u in self.tails:
            survivors = self.T.live[u]
            for v in self.tails:
                if u != v:
                    survivors &= ~self.T.losers(u, v, self.label)
            self.set_mask(u, survivors)
        self.tails.clear()

    def best(self):
        while self.heap:
            key, u, version = heappop(self.heap)
            if version != self.version[u]:
                continue
            if key >= self.upper:
                return None
            x = key[2]
            i = least_bit(self.mask[u])
            self.set_mask(u, self.mask[u] & ~(1 << i))
            if x in self.visited:
                self.stats["stale"] += 1
                continue
            if self.label[x] < self.lower:
                self.stats["deleted"] += 1
                self.T.live[u] &= ~(1 << i)
                continue
            return key
        return None
