"""Color-restricted lookahead for general directed, nonnegative real SSSP.

Executable model of proof.md and refinement.md. Use exact weights. Integer
maps use Python dictionaries instead of static RAM dictionaries.
"""
from collections import Counter, defaultdict
from math import ceil, inf
from ..batched import TOP, ports, finish
from ..adaptive.repair import _Queue
from ..intermediate.engine import arc_key, bits, least_bit
from ..intermediate.packed import PackedTables
from ..intermediate.solver import PairSearch, simplify


class TouchedHeap(_Queue):
    """Same Fibonacci heap, with on-demand handles for one short search."""
    def __init__(self):
        self.key = {}
        self.parent = defaultdict(lambda: -1)
        self.children = defaultdict(list)
        self.position = {}
        self.marked = defaultdict(bool)
        self.inserted = defaultdict(bool)
        self.roots = []
        self.size = self.peak = 0


def color_rows(rows, s):
    """Greedily minimize new same-color pairs with common heads."""
    counts = [[0] * s for _ in rows]
    colors = []
    for row in rows:
        score = [0] * s
        for _, v in row:
            for c in range(s):
                score[c] += counts[v][c]
        c = min(range(s), key=score.__getitem__)
        colors.append(c)
        for _, v in row:
            counts[v][c] += 1
    return colors


class ColorTables(PackedTables):
    def __init__(self, rows, s, stats):
        assert s >= 1
        self.colors = color_rows(rows, s)
        super().__init__(rows, self.colors)
        incoming = [0] * len(rows)
        for row in rows:
            for _, v in row:
                incoming[v] += 1
        total = sum(d * (d - 1) for d in incoming)
        kept = sum(map(len, self.order.values()))
        assert s * kept <= total
        stats['possible_pairs'] += total
        stats['stored_pairs'] += kept


class Lookahead:
    """Each activated row has a shrinking mask and a short, ordered prefix."""

    def __init__(self, tables, b, label, visited, lower, upper, stats):
        assert b >= 1 and b & (b - 1) == 0
        self.T, self.b, self.d = tables, b, label
        self.visited = visited
        self.lo, self.hi, self.stats = lower, upper, stats
        self.pending = defaultdict(dict)   # color -> size -> block of rows
        self.reps = defaultdict(list)      # color -> frozen groups of old heads
        self.offset = Counter()            # next representative to apply to a row
        self.keep, self.buf = {}, {}
        self.front = {}                    # row -> exposed target
        self.watch = defaultdict(set)      # target -> rows exposing it
        self.heap = TouchedHeap()

    def refill(self, u):
        """One uninterrupted scan. No search steps interleave its slot tests."""
        color = self.T.colors[u]
        reps = self.reps[color]
        mask = self.keep[u]
        i = self.offset[u]
        while i < len(reps):
            v, group = reps[i]
            mask &= ~self.T.translate(u, v, group)
            i += 1
            self.stats['translations'] += 1
        saved = group = 0
        for j in bits(mask):
            bit = 1 << j
            slot = self.T.rows[u][j]
            if arc_key(self.d[u], u, slot) >= self.hi:
                mask &= bit - 1
                break
            x = slot[1]
            if x in self.visited:
                mask ^= bit
                group |= bit
                if group.bit_count() == self.b:
                    reps.append((u, group))
                    group = 0
                    self.stats['frozen'] += 1
            elif self.d[x] < self.lo:
                mask ^= bit
                self.T.live[u] &= ~bit
                self.stats['deleted'] += 1
            else:
                saved |= bit
                if saved.bit_count() == self.b:
                    break
        self.offset[u] = len(reps)
        self.keep[u], self.buf[u] = mask, saved
        self.stats['refills'] += 1

    def expose(self, u):
        """Register a row minimum for a head, skipping already visited heads."""
        while self.keep[u]:
            if not self.buf[u]:
                self.refill(u)
                if not self.buf[u]:
                    assert not self.keep[u]
                    return
            i = least_bit(self.buf[u])
            slot = self.T.rows[u][i]
            x = slot[1]
            if x in self.visited:
                self.buf[u] ^= 1 << i
                self.keep[u] ^= 1 << i
                self.stats['stale'] += 1
                continue
            key = arc_key(self.d[u], u, slot)
            self.front[u] = x
            self.watch[x].add(u)
            if key < self.heap.key.get(x, TOP):
                self.heap.improve(x, key)
            return

    def merge(self, left, right):
        """Compare cross pairs using full live slots. Never restore removed bits."""
        for a, b in ((left, right), (right, left)):
            for u in a:
                for v in b:
                    self.keep[u] &= ~self.T.losers(u, v, self.d)
                    self.stats['pair_queries'] += 1
        block = left + right
        for u in block:
            if u in self.front:
                x = self.front.pop(u)
                self.watch[x].remove(u)
                if not self.watch[x]:
                    self.stats['detached'] += 1
            self.buf[u] = 0
            self.expose(u)
        self.stats['binary_merges'] += 1
        return block

    def activate(self, u):
        self.keep[u], self.buf[u] = self.T.live[u], 0
        self.expose(u)
        pending = self.pending[self.T.colors[u]]
        block = [u]
        while len(block) < self.b and len(block) in pending:
            block = self.merge(pending.pop(len(block)), block)
        if len(block) < self.b:
            pending[len(block)] = block
        else:
            self.stats['sealed'] += 1

    def close(self):
        # The parent driver's fixed-size ticks do not close these color blocks.
        pass

    def best(self):
        if not self.heap.roots:
            return None
        x = self.heap.pop()
        key = self.heap.key[x]
        # A detached proposal cannot be strictly ahead of every current front.
        assert x not in self.visited and key[3] in self.watch[x]
        assert self.lo <= self.d[x] and key < self.hi
        watchers = self.watch.pop(x)
        self.stats['extractions'] += 1
        self.stats['watch_advances'] += len(watchers)
        for u in watchers:
            del self.front[u]
            i = least_bit(self.buf[u])
            assert self.T.rows[u][i][1] == x
            self.buf[u] ^= 1 << i
            self.keep[u] ^= 1 << i
            self.expose(u)
        return key


class ColorSearch(PairSearch):
    local_queue = Lookahead

    def __init__(self, graph, stats, tuning, b=None, s=None):
        # Scale down the parameters to test multi-level recursion on small inputs.
        L = (len(graph) + 1).bit_length()
        a = (L + 1).bit_length()
        if b is None:
            b = 1 << max(1, ceil((tuning[1] / a) ** 0.5 - 1).bit_length())
        if s is None:
            s = b
        super().__init__(graph, stats, tuning, lambda rows: ColorTables(rows, s, stats))
        self.b = b


def color_sssp(graph, source, *, stats=None, degree=None, tuning=None, b=None, s=None):
    """SSSP with the same adjacency-list and output conventions as dijkstra.py."""
    if stats is None:
        stats = Counter()
    n = len(graph)
    if not 0 <= source < n:
        raise ValueError('invalid source')
    g = simplify(graph)
    L = (n + 1).bit_length()
    a = (L + 1).bit_length()
    if degree is None:
        d = max(4, ceil(sum(map(len, g)) / n))
        degree = min(d, max(4, int(L ** (4/9) / a ** (7/9))))
    if degree < 4:
        raise ValueError('degree must be at least four')
    if tuning is None:
        k = max(3, ceil((L / (degree * a ** 0.5)) ** 0.4))
        t = max(k, ceil(k ** 1.5 * a ** 0.5 / 12))
        tuning = t, k, max(t * t, 3 * (3 * k + 1))
    run = ColorSearch(ports(g, degree), stats, tuning, b, s)
    ans = finish(run, graph, source)
    assert not any(run.live)
    assert all(i == len(row) for i, row, key in zip(run.cursor, run.g, run.d)
               if key[0] < inf)
    return ans
