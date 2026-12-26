"""
Edit Distance

Minimum number of single-character insertions, deletions and replacements that turn one
string into another (Levenshtein distance). If the last characters of two prefixes are
equal, they stay; otherwise the last operation is a replacement, a deletion or an
insertion, which leads to three neighboring cells of the table. The distance needs only
two rows, the operations are found by a walk back through the full table.

Time:       O(n m), n = len(a), m = len(b)
Space:      distance O(m), operations O(n m)
Code size:  36 lines
Difficulty: 2/5 (easy) - the first row and column are distances to the empty string; the
            walk back continues along the border until both prefixes are empty
"""


def edit_distance(a: str, b: str) -> int:
    """Return the minimum number of operations that turn a into b."""
    row = list(range(len(b) + 1))  # row[j]: distance from a[:i] to b[:j], now i = 0
    for i, x in enumerate(a, 1):
        previous, row = row, [i]
        for j, y in enumerate(b, 1):
            if x == y:
                row.append(previous[j - 1])
            else:
                row.append(1 + min(previous[j - 1], previous[j], row[j - 1]))
    return row[-1]


def edit_operations(a: str, b: str) -> list[tuple[str, int, str]]:
    """Return the operations as (name, index in a, character).

    An insertion goes in front of a[index]. The order is from right to left, so the
    indices stay valid when the operations are carried out one after the other.
    """
    n, m = len(a), len(b)
    # i + j is already the final value in the first row and in the first column
    distance = [[i + j for j in range(m + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                distance[i][j] = distance[i - 1][j - 1]
            else:
                distance[i][j] = 1 + min(
                    distance[i - 1][j - 1], distance[i - 1][j], distance[i][j - 1]
                )
    operations = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and distance[i][j] == distance[i - 1][j - 1] + 1:
            i, j = i - 1, j - 1
            operations.append(("replace", i, b[j]))
        elif i > 0 and distance[i][j] == distance[i - 1][j] + 1:
            i -= 1
            operations.append(("delete", i, a[i]))
        else:
            j -= 1
            operations.append(("insert", i, b[j]))
    return operations


if __name__ == "__main__":
    assert edit_distance("clamp", "lumps") == edit_distance("lumps", "clamp") == 3
    operations = [("insert", 5, "s"), ("replace", 2, "u"), ("delete", 0, "c")]
    assert edit_operations("clamp", "lumps") == operations
