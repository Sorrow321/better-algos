from math import inf


class SegmentTreeBeats:
    def __init__(self, a, l=0, r=None):
        self.l, self.r = l, len(a) if r is None else r
        self.top, self.second, self.count, self.total = -inf, -inf, 0, 0
        if self.r-l == 1:
            self.top = self.total = a[l]
            self.count = 1
        elif self.r-l > 1:
            m = (l+self.r)//2
            self.children = (SegmentTreeBeats(a,l,m), SegmentTreeBeats(a,m,self.r))
            self._pull()

    def _pull(self):
        a, b = self.children
        self.total = a.total + b.total
        self.top = max(a.top, b.top)
        self.count = sum(c.count for c in self.children if c.top == self.top)
        self.second = max(c.second if c.top == self.top else c.top for c in self.children)

    def _lower(self, x):
        if self.top > x:
            self.total += (x - self.top) * self.count
            self.top = x

    def _visit(self, l, r, x):
        if self.r <= l or r <= self.l or l >= r:
            return 0, -inf
        if x is not None and x >= self.top:
            return 0, -inf  # update callers ignore the returned pair
        if l <= self.l and self.r <= r and (x is None or self.second < x):
            if x is not None:
                self._lower(x)
            return self.total, self.top
        total, best = 0, -inf
        for child in self.children:
            child._lower(self.top)
            value, high = child._visit(l, r, x)
            total += value
            best = max(best, high)
        self._pull()
        return total, best

    def range_chmin(self, left, right, x):
        self._visit(left, right, x)

    def query(self, left, right):
        return self._visit(left, right, None)
