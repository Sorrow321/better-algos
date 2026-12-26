"""
Strange Printer (Matching Ends)

Fewest turns to print a string if one turn prints a single character repeatedly over any
range and may cover what was printed before. The first character of a range either gets
a turn of its own, or it shares the turn of an equal character further to the right;
the part between the two is then printed on top of that turn.

Time:       O(n^3)
Space:      O(n^2)
Code size:  11 lines
Difficulty: 3/5 (medium) - the shared turn is already counted in the range that begins
            with the equal character, so the sum needs neither + 1 nor - 1
"""


def strange_printer(s: str) -> int:
    """Return the minimum number of turns."""
    n = len(s)
    turns = [[0] * (n + 1) for _ in range(n + 1)]  # turns[left][right]: s[left:right]
    for left in reversed(range(n)):
        for right in range(left + 1, n + 1):
            best = 1 + turns[left + 1][right]
            for k in range(left + 1, right):
                if s[k] == s[left]:
                    best = min(best, turns[left + 1][k] + turns[k][right])
            turns[left][right] = best
    return turns[0][n]


if __name__ == "__main__":
    assert strange_printer("referee") == 4  # rrrrr, eee, f, then ee at the end
    assert strange_printer("aabbcab") == 4
