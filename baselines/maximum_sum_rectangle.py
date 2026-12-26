"""
Maximum Sum Rectangle (2D Kadane)

Finds the non-empty rectangle of a matrix with the largest sum. For every top row the
bottom row moves down and is added to a list of column sums. With both rows fixed, the
best rectangle is the maximum subarray of this list, which Kadane's algorithm finds. If
there are more rows than columns, transpose the matrix first.

Time:       O(rows^2 * cols)
Space:      O(cols)
Code size:  14 lines
Difficulty: 2/5 (easy) - new column sums for every top row; a running sum that is not
            positive is dropped, and the left border moves with it
"""


def maximum_sum_rectangle(matrix: list[list[int]]) -> tuple[int, int, int, int, int]:
    """Return (sum, top, left, bottom, right) for a non-empty matrix.

    The rectangle consists of the rows top..bottom-1 and the columns left..right-1.
    """
    best = (matrix[0][0], 0, 0, 1, 1)
    for top in range(len(matrix)):
        column_sums = [0] * len(matrix[0])
        for bottom in range(top, len(matrix)):
            total = left = 0
            for col, x in enumerate(matrix[bottom]):
                column_sums[col] += x
                if total <= 0:
                    total, left = 0, col
                total += column_sums[col]
                if total > best[0]:
                    best = (total, top, left, bottom + 1, col + 1)
    return best


if __name__ == "__main__":
    matrix = [[1, -9, 2], [-3, 8, 4], [2, 5, -1]]
    assert maximum_sum_rectangle(matrix) == (16, 1, 1, 3, 3)  # 8 + 4 + 5 - 1
    assert maximum_sum_rectangle([[-5, -2], [-3, -9]]) == (-2, 0, 1, 1, 2)
