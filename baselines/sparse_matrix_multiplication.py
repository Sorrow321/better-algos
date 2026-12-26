"""
Sparse Matrix Multiplication

A vector with many zeros is stored as a list of its non-zero entries (index, value) by
ascending index, a matrix as a list of such rows. The dot product of two vectors scans
both lists synchronously. Row i of the matrix product a * b is the sum of the rows k of
b, each multiplied by a[i][k], so only pairs of non-zero entries are multiplied.

Time:       conversion O(length); dot product O(p + q) for vectors with p and q entries;
            matrix product O(n + p + s log s) if a has n rows and p entries, s = number
            of products a[i][k] * b[k][j] with both factors non-zero
Space:      dot product O(1), matrix product O(m), m = number of columns of b
Code size:  27 lines
Difficulty: 1/5 (very easy) - go through rows of b, not through its columns; sums can
            cancel to 0
"""

from collections import defaultdict

SparseVector = list[tuple[int, int]]


def sparse_vector(values: list[int]) -> SparseVector:
    return [(i, value) for i, value in enumerate(values) if value]


def dot_product(a: SparseVector, b: SparseVector) -> int:
    i = j = total = 0
    while i < len(a) and j < len(b):
        if a[i][0] == b[j][0]:
            total += a[i][1] * b[j][1]
            i += 1
            j += 1
        elif a[i][0] < b[j][0]:
            i += 1
        else:
            j += 1
    return total


def sparse_matrix_multiplication(
    a: list[SparseVector], b: list[SparseVector]
) -> list[SparseVector]:
    """Return a * b; all matrices are lists of sparse rows."""
    product = []
    for row in a:
        sums = defaultdict(int)  # column -> value in this row of the product
        for k, x in row:
            for j, y in b[k]:
                sums[j] += x * y
        product.append(sorted((j, value) for j, value in sums.items() if value))
    return product


if __name__ == "__main__":
    a = [sparse_vector(row) for row in [[0, 3, -1, 0], [5, 0, 4, 2]]]
    b = [sparse_vector(row) for row in [[0, 0, 4], [1, 2, 0], [3, 0, 6], [0, 0, 0]]]
    assert a == [[(1, 3), (2, -1)], [(0, 5), (2, 4), (3, 2)]]
    product = sparse_matrix_multiplication(a, b)  # 3 * 1 - 1 * 3 = 0 leaves no entry
    assert product == [[(1, 6), (2, -6)], [(0, 12), (2, 44)]]
    assert dot_product(a[0], a[1]) == -4
