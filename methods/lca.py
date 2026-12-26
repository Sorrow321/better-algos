class LCA:
    """RMQ on parent preorder numbers. Each bit mask is a monotone stack."""
    def __init__(self, tree, root=0):
        n = len(tree)
        self.depth, self.number = [0] * n, [-1] * (n + 1)
        self.order, self.above = [], []
        stack = [(root, -1)]
        while stack:
            u, p = stack.pop()
            self.number[u] = len(self.order)
            self.order.append(u)
            self.above.append(self.number[p])
            for v in tree[u]:
                if v != p:
                    self.depth[v] = self.depth[u] + 1
                    stack.append((v, u))
        self.order.append(-1)
        self.width = w = n.bit_length()
        self.masks, minima = [], []
        for start in range(0, n, w):
            mask = 0
            for j, x in enumerate(self.above[start:start+w]):
                while mask and self.above[start + mask.bit_length() - 1] >= x:
                    mask ^= 1 << (mask.bit_length() - 1)
                mask |= 1 << j
                self.masks.append(mask)
            minima.append(min(self.above[start:start+w]))
        self.table = [minima]
        size = 1
        while 2 * size <= len(minima):
            row = self.table[-1]
            self.table.append(list(map(min, row, row[size:])))
            size *= 2

    def _block(self, l, r):
        bits = self.masks[r] >> (l % self.width)
        return self.above[l + (bits & -bits).bit_length() - 1]

    def _lca(self, i, j):
        l, r, w = i + 1, j, self.width
        a, b = l // w, r // w
        if a == b:
            return self._block(l, r)
        best = min(self._block(l, (a + 1) * w - 1), self._block(b * w, r))
        if b - a > 1:
            k = (b - a - 1).bit_length() - 1
            best = min(best, self.table[k][a + 1], self.table[k][b - (1 << k)])
        return best

    def lca(self, u, v):
        if u == v:
            return u
        return self.order[self._lca(*sorted((self.number[u], self.number[v])))]
