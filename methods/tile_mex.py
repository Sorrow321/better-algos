"""Static range MEX via chains of occupied grid cells. No external dependencies."""


def _compress_table(width):
    # T[mask][word] keeps the selected bits in increasing order, with no gaps.
    size = 1 << width
    table = [[0] * size]
    for mask in range(1, size):
        prev = table[mask >> 1]
        keep = mask & 1
        table.append([(prev[w >> 1] << keep) | (w & keep) for w in range(size)])
    return table


def _prefix(a):
    seen = bytearray(len(a) + 1)
    ans = [0]
    v = 0
    for x in a:
        if 0 <= x < len(a):
            seen[x] = 1
        while seen[v]:
            v += 1
        ans.append(v)
    return ans


def _tiles(a, limit, width, adjacent=False):
    # Point (p,t) of weight x for successive occurrences p,t of x.
    # Radix order by row ascending and column ascending, stable within ties.
    n = len(a)
    by_end = [None] * n
    previous = [-1] * limit
    for t, x in enumerate(a):
        if 0 <= x < limit:
            p, previous[x] = previous[x], t
            if 0 <= p < t - 1 + int(adjacent):
                by_end[t] = (p, t, x)
    rows = [[] for _ in range(n // width + 1)]
    for point in by_end:
        if point:
            rows[point[0] // width].append(point)
    for i, row in enumerate(rows):
        last = -1
        for p, t, x in row:
            j = t // width
            if j != last:
                group = []
                yield i, j, group
                last = j
            group.append((p, t, x))


def _partition(a, limit, width, cap, adjacent=False):
    # The generator fills each group before starting the next one.
    chains = []
    tails = []  # nonincreasing last columns
    for i, j, tile in _tiles(a, limit, width, adjacent):
        k = 0
        while k < len(tails) and tails[k] > j:
            k += 1
        if k == len(tails):
            if k == cap:
                return None
            tails.append(j)
            chains.append([])
        tails[k] = j
        chains[k].append((i, j, tile))
    return chains


def _read(values, mask, default):
    return values[(mask & -mask).bit_length() - 1] if mask else default


class _Chain:
    def __init__(self, n, limit, width, chain, table):
        self.width = width
        self.limit = limit
        self.extract = table
        blocks = n // width + 1
        self.row = [[] for _ in range(blocks)]
        self.col = [[] for _ in range(blocks)]
        self.cut_x, self.cut_y = [0] * (blocks + 1), [0] * (blocks + 1)
        self.xmask, self.ymask = [0] * n, [0] * (n + 1)
        self.in_row = [0] * len(chain)
        self.in_col = [0] * len(chain)
        self.local = [[] for _ in chain]
        by_value = [[] for _ in range(limit)]
        for k, (i, j, points) in enumerate(chain):
            self.cut_x[i + 1] += 1
            self.cut_y[j + 1] += 1
            for p, t, x in points:
                by_value[x].append((k, p, t))
        # The same stable tie order within a tile on all three lists is essential.
        for x, points in enumerate(by_value):
            for k, p, t in points:
                i, j, _ = chain[k]
                a = 1 << len(self.row[i])
                b = 1 << len(self.col[j])
                self.xmask[p], self.ymask[t] = a, b
                self.in_row[k] |= a
                self.in_col[k] |= b
                self.row[i].append(x)
                self.col[j].append(x)
                self.local[k].append(x)
        for i in range(blocks):
            self.cut_x[i + 1] += self.cut_x[i]
            self.cut_y[i + 1] += self.cut_y[i]
        for p in range(n):
            if p % width:
                self.xmask[p] |= self.xmask[p - 1]
        for t in reversed(range(n)):
            if (t + 1) % width:
                self.ymask[t] |= self.ymask[t + 1]

        # Within a row keep columns strictly after k. Within a column keep
        # rows strictly before k. These arrays exclude the common tile.
        self.after = [0] * len(chain)
        self.before = [0] * len(chain)
        for k in range(1, len(chain)):
            if chain[k][1] == chain[k - 1][1]:
                self.before[k] = self.before[k - 1] | self.in_col[k - 1]
        for k in reversed(range(len(chain) - 1)):
            if chain[k][0] == chain[k + 1][0]:
                self.after[k] = self.after[k + 1] | self.in_row[k + 1]

        self.prefix = [0]
        for cell in self.local:
            self.prefix.append(self.prefix[-1] + len(cell))
        self.rmq = [[xs[0] for xs in self.local]]
        span = 1
        while 2 * span <= len(chain):
            old = self.rmq[-1]
            self.rmq.append([min(old[i], old[i + span]) for i in range(len(old) - span)])
            span *= 2

    def query(self, p, t, counts=None):
        # Select points with previous occurrence <= p and next occurrence >= t.
        i, j = p // self.width, t // self.width
        x0, x1 = self.cut_x[i], self.cut_x[i + 1]
        y0, y1 = self.cut_y[j], self.cut_y[j + 1]
        xbits, ybits = self.xmask[p], self.ymask[t]
        if y1 <= x0:
            # Two independent partial boundaries, with whole tiles between.
            if counts is not None:
                return self.prefix[x0] - self.prefix[y1] + counts[xbits] + counts[ybits]
            ans = min(_read(self.row[i], xbits, self.limit),
                      _read(self.col[j], ybits, self.limit))
            length = x0 - y1
            if length:
                h = length.bit_length() - 1
                ans = min(ans, self.rmq[h][y1], self.rmq[h][x0 - (1 << h)])
            return ans
        k = max(x0, y0)
        # One coordinate block may be empty, even inside the other cut.
        if counts is not None:
            size = 0
            if x1 > y1:
                size += counts[xbits & self.after[y1-1]]
            if y0 < x0:
                size += counts[ybits & self.before[x0]]
            if k < min(x1,y1):
                size += counts[self.extract[self.in_row[k]][xbits]
                               & self.extract[self.in_col[k]][ybits]]
            return size
        best = self.limit
        if x1 > y1:
            best = _read(self.row[i], xbits & self.after[y1 - 1], self.limit)
        if y0 < x0:
            best = min(best, _read(self.col[j], ybits & self.before[x0], self.limit))
        if k < min(x1, y1):
            common = (self.extract[self.in_row[k]][xbits]
                      & self.extract[self.in_col[k]][ybits])
            best = min(best, _read(self.local[k], common, self.limit))
        return best


class TileIndex:
    """Try to construct an online index. 'ready' is false when width exceeds cap."""
    def __init__(self, a, cap=4):
        n = len(a)
        self.width = max(1, (n.bit_length() - 1) // 2)
        self.pre = _prefix(a)
        self.suf = _prefix(a[::-1])[::-1]
        limit = self.pre[-1]
        chains = _partition(a, limit, self.width, cap)
        self.ready = chains is not None
        self.chains = []
        if chains:
            table = _compress_table(self.width)
            self.chains = [_Chain(n, limit, self.width, c, table) for c in chains]

    def query(self, left, right):
        if not self.ready:
            raise ValueError("The requested chain budget was exceeded")
        if left == right:
            return 0
        ans = min(self.pre[right], self.suf[left])
        if not ans or not left or right == len(self.pre) - 1:
            return ans
        for chain in self.chains:
            ans = min(ans, chain.query(left - 1, right))
        return ans


def range_mex(a, queries, cap=4):
    index = TileIndex(a, cap)
    if index.ready:
        return [index.query(l, r) for l, r in queries]
    # Reuse the checked fallback from the earlier offline experiment.
    from .offline_mex import range_mex as fallback
    return fallback(a, queries)


class DistinctIndex:
    """The counting version includes adjacent equal positions, for every value."""
    def __init__(self, a, cap=4):
        n = len(a)
        rename = {}
        ids = [rename.setdefault(x, len(rename)) for x in a]
        d = len(rename)
        width = max(1, (n.bit_length()-1)//2)
        chains = _partition(ids, d, width, cap, adjacent=True)
        self.ready = chains is not None
        if not self.ready:
            return
        table = _compress_table(width)
        self.counts = [x.bit_count() for x in range(1 << width)]
        self.chains = [_Chain(n, d, width, c, table) for c in chains]
        # Prefix counts for inclusion-exclusion.
        self.first = [0]*(n+1)
        self.second = [0]*(n+1)
        prev = [-1]*d
        for t,x in enumerate(ids):
            if prev[x] != -1:
                self.first[prev[x]+1] = 1
                self.second[t+1] = 1
            prev[x] = t
        for i in range(n):
            self.first[i+1] += self.first[i]
            self.second[i+1] += self.second[i]

    def query(self, l, r):
        if not self.ready:
            raise ValueError("The requested chain budget was exceeded")
        if l == r:
            return 0
        crossing = 0
        if l and r < len(self.first)-1:
            crossing = sum(c.query(l-1, r, self.counts) for c in self.chains)
        repeated = self.second[r] - self.first[l] + crossing
        return r-l-repeated
