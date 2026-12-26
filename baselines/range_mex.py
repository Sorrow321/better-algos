"""
MEX of a Subarray

Smallest non-negative integer that is missing in a range of a static array (minimum
excluded value). The queries are answered by increasing right end, and a segment tree
over the values stores the last occurrence so far of every value, with the minimum in
the inner nodes. The answer is the smallest value whose last occurrence is before left.
One descent from the root finds it.

Time:       O((n + q) log n + q log q), q = number of queries
Space:      O(n + q)
Code size:  22 lines
Difficulty: 3/5 (medium) - a value that has not occurred gets the position -1; ignore
            negative and too large values; more leaves than elements, so one is missing
"""


def range_mex(a: list[int], queries: list[tuple[int, int]]) -> list[int]:
    """Return the smallest non-negative integer not in a[left:right] for every query."""
    size = 1 << len(a).bit_length()  # more than len(a)
    last = [-1] * (2 * size)  # leaf size + x: last occurrence of x, inner node: minimum
    answers = [0] * len(queries)
    end = 0
    for q in sorted(range(len(queries)), key=lambda q: queries[q][1]):
        left, right = queries[q]
        while end < right:
            if 0 <= a[end] < size:
                node = size + a[end]
                last[node] = end
                while node > 1:
                    node //= 2
                    last[node] = min(last[2 * node], last[2 * node + 1])
            end += 1
        node = 1
        while node < size:
            node *= 2
            if last[node] >= left:  # no value of the left half is missing
                node += 1
        answers[q] = node - size
    return answers


if __name__ == "__main__":
    a = [1, 0, 3, 1, 2, 0]
    assert range_mex(a, [(0, 6), (0, 3), (2, 5), (3, 3)]) == [4, 2, 0, 0]
