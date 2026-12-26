from itertools import groupby


def _prefix_costs(width):
    # For each pair of masks find min_k popcount(up[:k])-popcount(down[:k]).
    count = 1 << (width - 1)
    table = [[0] * count for _ in range(count)]
    for x in range(count):
        for y in range(count):
            delta = best = 0
            for i in range(width - 1):
                delta += ((x >> i) & 1) - ((y >> i) & 1)
                best = min(best, delta)
            table[x][y] = best
    return table


def strange_printer(s):
    s = ''.join(c for c, _ in groupby(s))
    n = len(s)
    if n <= 1:
        return n
    width = max(2, n.bit_length() // 2)
    table = _prefix_costs(width)
    cost = [[0] * (n + 1) for _ in range(n + 1)]
    up = [[0] * (n // width + 1) for _ in range(n + 1)]
    for j in range(1, n + 1):
        down = [0] * (j // width + 1)
        for i in reversed(range(j)):
            row = cost[i]
            if j == i + 1:
                row[j] = 1
            elif s[i] == s[j - 1]:
                row[j] = row[j - 1]
            else:
                best = row[j - 1] + 1
                k = i + 1
                while k < j and k % width:
                    best = min(best, row[k] + cost[k][j])
                    k += 1
                while k + width <= j:
                    t = k // width
                    extra = table[up[i][t]][down[t]]
                    best = min(best, row[k] + cost[k][j] + extra)
                    k += width
                while k < j:
                    best = min(best, row[k] + cost[k][j])
                    k += 1
                row[j] = best

            # Append each edge difference once, excluding cross-block edges.
            if j % width:
                up[i][j // width] |= (row[j] - row[j - 1]) << (j % width - 1)
            if i % width != width - 1:
                down[i // width] |= (row[j] - cost[i + 1][j]) << (i % width)
    return cost[0][n]
