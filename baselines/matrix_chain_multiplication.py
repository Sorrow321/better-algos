"""
Matrix Chain Multiplication

Finds the order in which a product of several matrices takes the fewest scalar
multiplications. The last step multiplies the product of the matrices left..split-1 by
the product of the matrices split..right-1. Both are independent smaller problems, and
every split is tried.

Time:       O(n^3), n = number of matrices
Space:      O(n^2)
Code size:  13 lines
Difficulty: 2/5 (easy) - n matrices have n + 1 dimensions; the last step costs
            dims[left] * dims[split] * dims[right]; a range needs all ranges inside it
"""


def matrix_chain_multiplication(dims: list[int]) -> tuple[int, int | tuple]:
    """Return the lowest cost and the order as nested pairs of matrix indices.

    Matrix i has dims[i] rows and dims[i + 1] columns. There is at least one matrix.
    """
    n = len(dims) - 1
    cost = [[0] * (n + 1) for _ in range(n + 1)]  # cost[left][right]: [left, right)
    order = [[None] * (n + 1) for _ in range(n + 1)]  # nested pairs share their parts
    for left in reversed(range(n)):
        order[left][left + 1] = left
        for right in range(left + 2, n + 1):
            cost[left][right], split = min(
                (cost[left][k] + cost[k][right] + dims[left] * dims[k] * dims[right], k)
                for k in range(left + 1, right)
            )
            order[left][right] = (order[left][split], order[split][right])
    return cost[0][n], order[0][n]


if __name__ == "__main__":
    dims = [30, 35, 15, 5, 10, 20, 25]  # 30 x 35, 35 x 15, 15 x 5, ...
    cost, order = matrix_chain_multiplication(dims)
    assert cost == 15125
    assert order == ((0, (1, 2)), ((3, 4), 5))
