"""
Segment Tree Beats

Range chmin (every element y becomes min(x, y)), range sum and range maximum. Every node
stores its maximum, the number of elements equal to it and the largest value below it.
If this second value is smaller than x, only the maxima change: the sum follows from
their number, and the update ends at the node. Otherwise it continues in both children.
Such extra steps make different values of a segment equal, so there cannot be many.

Time:       build O(n), range chmin O(log n) amortized, O(n) worst case, sum and
            maximum O(log n); O((n + q) log n) for q operations together
Space:      O(n)
Code size:  55 lines
Difficulty: 4/5 (hard) - second value strictly below the maximum, stop only if it is
            below x; the maximum of a node is also the pending update of its children
"""

import math


class SegmentTreeBeats:
    def __init__(self, a: list[int]):
        self.size = 1 << (len(a) - 1).bit_length()  # n rounded up to a power of two
        padding = self.size - len(a)
        self.total = [0] * self.size + list(a) + [0] * padding
        self.maximum = [0] * self.size + list(a) + [-math.inf] * padding
        self.count = [1] * (2 * self.size)  # number of elements equal to the maximum
        self.second = [-math.inf] * (2 * self.size)  # largest value below the maximum
        for node in reversed(range(1, self.size)):
            self._pull(node)

    def range_chmin(self, left: int, right: int, x: int) -> None:
        """Replace every element y of a[left:right] by min(x, y)."""

        def visit(node, start, end):
            if right <= start or end <= left or self.maximum[node] <= x:
                return
            if left <= start and end <= right and self.second[node] < x:
                self._cap(node, x)
                return
            self._push(node)
            middle = (start + end) // 2
            visit(2 * node, start, middle)
            visit(2 * node + 1, middle, end)
            self._pull(node)

        visit(1, 0, self.size)

    def query(self, left: int, right: int) -> tuple[int, float]:
        """Return (sum, maximum) of a[left:right], (0, -inf) for an empty range."""

        def visit(node, start, end):
            if right <= start or end <= left:
                return 0, -math.inf
            if left <= start and end <= right:
                return self.total[node], self.maximum[node]
            self._push(node)
            middle = (start + end) // 2
            total1, maximum1 = visit(2 * node, start, middle)
            total2, maximum2 = visit(2 * node + 1, middle, end)
            return total1 + total2, max(maximum1, maximum2)

        return visit(1, 0, self.size)

    def _cap(self, node, x):
        """Lower the maximum to x if it is larger; all other values are below x."""
        if x < self.maximum[node]:
            self.total[node] -= (self.maximum[node] - x) * self.count[node]
            self.maximum[node] = x

    def _push(self, node):
        """Update the children: they may not exceed the maximum of the node."""
        self._cap(2 * node, self.maximum[node])
        self._cap(2 * node + 1, self.maximum[node])

    def _pull(self, node):
        """Recompute the node from its children."""
        high, low = 2 * node, 2 * node + 1
        self.total[node] = self.total[high] + self.total[low]
        if self.maximum[high] < self.maximum[low]:
            high, low = low, high
        self.maximum[node] = self.maximum[high]
        self.count[node] = self.count[high]
        if self.maximum[high] == self.maximum[low]:
            self.count[node] += self.count[low]
            self.second[node] = max(self.second[high], self.second[low])
        else:
            self.second[node] = max(self.second[high], self.maximum[low])


if __name__ == "__main__":
    tree = SegmentTreeBeats([5, 2, 7, 7, 1])
    assert tree.query(0, 5) == (22, 7)
    tree.range_chmin(0, 4, 4)
    assert tree.query(0, 5) == (4 + 2 + 4 + 4 + 1, 4)
    assert tree.query(1, 3) == (6, 4)
