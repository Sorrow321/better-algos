"""
K Pairs With Smallest Sums

The k pairs (x, y) with the smallest sums, x from a and y from b, both lists sorted. For
a fixed i the sum a[i] + b[j] grows with j, so the pair (i, j + 1) enters the heap only
when (i, j) leaves it. The heap holds at most one candidate for each i.

Time:       O(k log(min(n, k))), n = len(a)
Space:      O(min(n, k))
Code size:  12 lines
Difficulty: 2/5 (easy) - every pair has a single predecessor, otherwise it would enter
            the heap twice; only the first k elements of a are needed
"""

import heapq


def k_smallest_pair_sums(a: list[int], b: list[int], k: int) -> list[tuple[int, int]]:
    """Return min(k, len(a) * len(b)) pairs in ascending order of their sums."""
    if not b:
        return []
    heap = [(x + b[0], i, 0) for i, x in enumerate(a[:k])]  # sorted, so it is a heap
    pairs = []
    while heap and len(pairs) < k:
        _, i, j = heapq.heappop(heap)
        pairs.append((a[i], b[j]))
        if j + 1 < len(b):
            heapq.heappush(heap, (a[i] + b[j + 1], i, j + 1))
    return pairs


if __name__ == "__main__":
    pairs = k_smallest_pair_sums([-2, 0, 6], [3, 8, 9], 5)
    assert pairs == [(-2, 3), (0, 3), (-2, 8), (-2, 9), (0, 8)]  # sums 1, 3, 6, 7, 8
