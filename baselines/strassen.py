"""
Strassen's Algorithm

Multiplies two matrices with fewer than n^3 multiplications. Both are split into four
quarters, and seven products of sums of quarters replace the obvious eight. Matrices of
any size are first padded with zeros to a power of two. Below the cutoff the additions
cost more than the saved product, so the schoolbook method takes over.

Time:       O(n^log2(7)) = O(n^2.81), n = largest dimension
Space:      O(n^2)
Code size:  43 lines
Difficulty: 4/5 (hard) - the seven products and the signs in the four sums cannot be
            derived on the spot, they have to be known exactly
"""

from operator import add, mul, sub

Matrix = list[list[int]]
CUTOFF = 64


def plus(a: Matrix, b: Matrix) -> Matrix:
    return [list(map(add, p, q)) for p, q in zip(a, b)]


def minus(a: Matrix, b: Matrix) -> Matrix:
    return [list(map(sub, p, q)) for p, q in zip(a, b)]


def quarters(a: Matrix) -> tuple[Matrix, Matrix, Matrix, Matrix]:
    half = len(a) // 2
    top, bottom = a[:half], a[half:]
    return (
        [row[:half] for row in top],
        [row[half:] for row in top],
        [row[:half] for row in bottom],
        [row[half:] for row in bottom],
    )


def multiply(a: Matrix, b: Matrix) -> Matrix:
    """Return a * b for square matrices whose size is a power of two."""
    if len(a) <= CUTOFF:
        columns = list(zip(*b))
        return [[sum(map(mul, row, column)) for column in columns] for row in a]
    a11, a12, a21, a22 = quarters(a)
    b11, b12, b21, b22 = quarters(b)
    m1 = multiply(plus(a11, a22), plus(b11, b22))
    m2 = multiply(plus(a21, a22), b11)
    m3 = multiply(a11, minus(b12, b22))
    m4 = multiply(a22, minus(b21, b11))
    m5 = multiply(plus(a11, a12), b22)
    m6 = multiply(minus(a21, a11), plus(b11, b12))
    m7 = multiply(minus(a12, a22), plus(b21, b22))
    c11 = plus(minus(plus(m1, m4), m5), m7)
    c12 = plus(m3, m5)
    c21 = plus(m2, m4)
    c22 = plus(plus(minus(m1, m2), m3), m6)
    return [p + q for p, q in zip(c11, c12)] + [p + q for p, q in zip(c21, c22)]


def strassen(a: Matrix, b: Matrix) -> Matrix:
    """Return a * b for an n x m matrix a and an m x k matrix b."""
    n, m = len(a), len(b)
    k = len(b[0]) if b else 0
    size = 1
    while size < max(n, m, k):
        size *= 2
    a = [row + [0] * (size - m) for row in a] + [[0] * size] * (size - n)
    b = [row + [0] * (size - k) for row in b] + [[0] * size] * (size - m)
    return [row[:k] for row in multiply(a, b)[:n]]


if __name__ == "__main__":
    assert strassen([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert strassen([[1, 2, 3]], [[1], [0], [2]]) == [[7]]
    a = [[i * j % 7 for j in range(100)] for i in range(100)]
    identity = [[int(i == j) for j in range(100)] for i in range(100)]
    assert strassen(a, identity) == a  # larger than the cutoff
