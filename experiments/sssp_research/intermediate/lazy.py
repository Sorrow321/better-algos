"""Lazy ordered family following Grishin and Zabokritskiy, Appendix C.

All levels share one live handle per vertex. A block owns a raw linked
list, which may contain stale handles. A queue separately tracks its live
entries in a circular list so a child can hand them off in constant time.
"""
from ..blocks import select


class Entry:
    __slots__ = ('v', 'key', 'prev', 'next', 'raw')

    def __init__(self, v, key):
        self.v, self.key = v, key
        self.prev = self.next = self
        self.raw = None

    def unlink(self):
        self.prev.next = self.next
        self.next.prev = self.prev
        self.next = self.prev = None

    def join(self, first, last):
        """Insert the live segment [first,last] immediately after self."""
        last.next = self.next
        self.next.prev = last
        first.prev = self
        self.next = first


class Row:
    __slots__ = ('lo', 'head', 'tail', 'size')

    def __init__(self, lo):
        self.lo, self.head, self.tail, self.size = lo, None, None, 0

    def put(self, ent):
        if not self.size:
            self.tail = ent
        ent.raw = self.head
        self.head = ent
        self.size += 1

    def splice(self, row):
        if row.size:
            if not self.size:
                self.tail = row.tail
            row.tail.raw = self.head
            self.head = row.head
            self.size += row.size


def divide(items, count):
    pivot = select([e.key for e in items], count)
    left, right = [], []
    for ent in items:
        (left if ent.key < pivot else right).append(ent)
    return left, right, pivot


class Lazy:
    def __init__(self, size, stats, live):
        self.size, self.stats, self.live = size, stats, live
        self.root = Entry(-1, None)
        self.rows = [Row(None)]  # descending separators, None is minus infinity

    def __bool__(self):
        return self.root.next is not self.root

    def erase(self, v):
        old = self.live[v]
        if old is not None:
            old.unlink()
            self.live[v] = None

    def put(self, v, key):
        old = self.live[v]
        if old is not None:
            if old.key <= key:
                return
            self.erase(v)
            self.stats['replace'] += 1
        lo, hi = 0, len(self.rows) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if self.rows[mid].lo > key:
                lo = mid + 1
            else:
                hi = mid
        ent = self.live[v] = Entry(v, key)
        self.root.join(ent, ent)
        self.rows[lo].put(ent)

    def pull(self, bound):
        buf = []
        while self.rows and len(buf) <= self.size:
            row = self.rows.pop()
            items = []
            e = row.head
            while e is not None:
                nxt = e.raw
                e.raw = None
                if self.live[e.v] is e:
                    items.append(e)
                else:
                    self.stats['stale_removed'] += 1
                e = nxt
            while len(items) > 2 * self.size + 1:
                items, rest, pivot = divide(items, len(items) // 2)
                back = Row(pivot)
                for e in rest:
                    back.put(e)
                self.rows.append(back)
                self.stats['split'] += 1
            buf.extend(items)
        front = Row(None)
        cut = bound
        if len(buf) > self.size:
            buf, rest, cut = divide(buf, self.size)
            for e in rest:
                front.put(e)
            self.stats['finite_cut'] += 1
        self.rows.append(front)
        for e in buf:
            self.erase(e.v)
        return [e.v for e in buf], cut

    def prepend(self, child, cut):
        if not child:
            return
        assert 3 * child.size <= self.size
        self.stats['merge'] += 1
        if len(self.rows) > 1:
            assert cut < self.rows[-2].lo
        if self.rows[-1].size:
            self.rows[-1].lo = cut
        else:
            self.rows.pop()
        chunks = []
        buf = None
        for row in reversed(child.rows):
            if buf is None:
                buf = Row(row.lo)
                chunks.append(buf)
            buf.splice(row)
            if 3 * buf.size + 2 >= self.size:
                buf = None
        self.rows.extend(reversed(chunks))
        self.root.join(child.root.next, child.root.prev)
        child.root.prev = child.root.next = child.root
        child.rows.clear()

    def export(self):
        return self
