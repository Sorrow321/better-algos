"""
Sliding Window Median

Returns the median of every window of k consecutive elements. A max-heap holds the
smaller half of the window and a min-heap the larger half, so the median is found at the
tops. Both are heaps with lazy deletion: an element that leaves the window is only
registered as removed and thrown away when it reaches the top.

Time:       O(n log n)
Space:      O(n), removed elements may stay in the heaps
Code size:  36 lines
Difficulty: 3/5 (medium) - find out which half the leaving element is in, balance by the
            elements that still count, clean the top of a heap before every access
"""

import heapq


class LazyDeletionHeap:
    def __init__(self):
        self.heap = []
        self.removed = []  # items that are still in self.heap but do not count

    def __len__(self) -> int:
        return len(self.heap) - len(self.removed)

    def push(self, item) -> None:
        heapq.heappush(self.heap, item)

    def remove(self, item) -> None:
        """Remove one copy of an item that is in the heap."""
        heapq.heappush(self.removed, item)

    def peek(self):
        """Return the smallest item."""
        while self.removed and self.removed[0] == self.heap[0]:
            heapq.heappop(self.removed)
            heapq.heappop(self.heap)
        return self.heap[0]

    def pop(self):
        """Remove and return the smallest item."""
        self.peek()  # afterwards the top is not a removed item
        return heapq.heappop(self.heap)


def sliding_window_median(a: list[int], k: int) -> list[float]:
    """Return the median of every window; for even k the mean of the middle two."""
    low, high = LazyDeletionHeap(), LazyDeletionHeap()  # low: smaller half, negated
    medians = []
    for i, x in enumerate(a):
        low.push(-x)  # through low into high, so no element of low exceeds one of high
        high.push(-low.pop())
        if i >= k:
            old = a[i - k]
            if old >= high.peek():  # if equal, both may hold a copy: remove this one
                high.remove(old)
            else:
                low.remove(-old)
        if len(high) > len(low):  # low keeps as many elements as high or one more
            low.push(-high.pop())
        if i >= k - 1:
            medians.append(-low.peek() if k % 2 else (high.peek() - low.peek()) / 2)
    return medians


if __name__ == "__main__":
    assert sliding_window_median([8, 0, -1, 9, -1, 9], 3) == [0, 0, -1, 9]
    assert sliding_window_median([1, 4, 2, 2], 2) == [2.5, 3, 2]
