"""
Row-by-Row Bitmask DP

Counts the ways to fill a board on which only cells of the same row and of neighboring
rows influence each other. A row is a bitmask. The rows that are valid on their own and
the pairs of rows that may lie next to each other are found once, then the board grows
row by row. Example: placing k kings so that no king attacks another one.

Time:       O(2^m n k) additions + O(2.62^m), m = shorter and n = longer side of the
            board; there are O(1.62^m) valid rows and O(2^m) pairs of rows that fit
            together
Space:      O(2^m + 1.62^m k)
Code size:  17 lines
Difficulty: 2/5 (easy) - a king at bit j rules out bits j - 1, j and j + 1 of the next
            row; the number of kings so far is a second index of the table
"""


def count_king_placements(n: int, m: int, k: int) -> int:
    """Return the number of ways to place k non-attacking kings on an n x m board."""
    n, m = max(n, m), min(n, m)  # a row is the shorter side
    rows = [row for row in range(1 << m) if not row & row << 1]
    compatible = {
        row: [x for x in rows if not row & (x | x << 1 | x >> 1)] for row in rows
    }
    # ways[row][count]: placements of count kings in which row is the newest row
    ways = {row: [0] * (k + 1) for row in rows}
    ways[0][0] = 1  # an empty row in front of the board
    for _ in range(n):
        new_ways = {row: [0] * (k + 1) for row in rows}
        for row in rows:
            kings = row.bit_count()
            for previous in compatible[row]:
                for count in range(kings, k + 1):
                    new_ways[row][count] += ways[previous][count - kings]
        ways = new_ways
    return sum(ways[row][k] for row in rows)


if __name__ == "__main__":
    assert count_king_placements(3, 3, 2) == 16
    assert count_king_placements(8, 8, 16) == 281571
