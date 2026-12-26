"""Exact maximum product triangulation of a polygon given in runs.

One selected incident edge per vertex pays for the removed copies of that
vertex. A negative dimension changes sign of each triangle in a matrix chain.
"""
from itertools import groupby


def _plain(weights, witness):
    """Ordinary cubic DP for inputs with little repetition."""
    n = len(weights)
    dp = [[0]*n for _ in range(n)]
    split = {} if witness else None
    for i in reversed(range(n-2)):
        for j in range(i+2, n):
            edge = weights[i]*weights[j]
            best = None
            for k in range(i+1, j):
                val = dp[i][k]+dp[k][j]+edge*weights[k]
                if best is None or val > best:
                    best, arg = val, k
            dp[i][j] = best
            if witness:
                split[i, j] = arg
    return dp[0][-1], split


def _triangulate(vertices, witness, *, adaptive=True):
    w, first, last = [], [], []
    n = 0
    for x, group in groupby(vertices):
        w.append(x)
        first.append(n)
        n += sum(1 for _ in group)
        last.append(n-1)
    r = len(w)
    if r == 1:
        value = (n-2)*w[0]**3
        return value, {(0, j): j-1 for j in range(2, n)} if witness else None
    if adaptive and 2*r >= n:
        return _plain([x for i, x in enumerate(w) for _ in range(last[i]-first[i]+1)], witness)

    def bonus(i, j):
        removed = last[i]-first[i]
        if not removed:
            return 0
        return w[i]**2 * (w[j] + (removed-1)*max(w[i], w[j]))

    # For [i,j], mask 2 means i's bonus has been assigned, 1 means j's.
    # Each interior vertex already has exactly one incident edge selected.
    dp = [[None]*r for _ in range(r)]
    for i in reversed(range(r-1)):
        for j in range(i+1, r):
            a, b = bonus(i, j), bonus(j, i)
            if i+1 == j:
                dp[i][j] = (0, b, a, a+b)
                continue
            values = [None]*4
            for k in range(i+1, j):
                left, right = dp[i][k], dp[k][j]
                base = w[i]*w[j]*w[k]
                for state in range(4):
                    u, v = state & 2, state & 1
                    value = base + max(left[u+1]+right[v], left[u]+right[v+2])
                    if values[state] is None or value > values[state]:
                        values[state] = value
            # Either endpoint may select the closing edge (i,j) instead.
            values[1] = max(values[1], values[0]+b)
            values[2] = max(values[2], values[0]+a)
            values[3] = max(values[3], values[1]+a, values[2]+b)
            dp[i][j] = values
    optimum = dp[0][-1][3]
    if not witness:
        return optimum, None

    # Trace an optimal triangulation of the contracted polygon. The best
    # incident neighbor can be reselected independently afterwards.
    faces = []
    stack = [(0, r-1, 3)]
    while stack:
        i, j, state = stack.pop()
        if i+1 == j:
            continue
        values = dp[i][j]
        if state & 2 and values[state] == values[state-2]+bonus(i, j):
            state -= 2
        if state & 1 and values[state] == values[state-1]+bonus(j, i):
            state -= 1
        for k in range(i+1, j):
            base = w[i]*w[j]*w[k]
            for t in (0, 1):
                a, b = (state & 2)+t, (state & 1)+2*(1-t)
                if values[state] == base + dp[i][k][a] + dp[k][j][b]:
                    stack.extend(((i, k, a), (k, j, b)))
                    faces.append((i, k, j))
                    break
            else:
                continue
            break

    chosen = [(i+1) % r for i in range(r)]
    for face in faces:
        for i in face:
            for j in face:
                if i != j and w[j] > w[chosen[i]]:
                    chosen[i] = j

    def representative(i, j):
        # Sweeping neighbors cyclically after i, switch endpoints on
        # the edge to chosen[i]. On a mutual choice use first--first.
        return last[i] if (j-i) % r < (chosen[i]-i) % r else first[i]

    split = {}

    def triangle(a, b, c):
        lo, mid, hi = sorted((a, b, c))
        split[lo, hi] = mid

    for i, j, k in faces:
        triangle(representative(i, j), representative(j, k), representative(k, i))
    for i, j in enumerate(chosen):
        lo, hi = first[i], last[i]
        if lo == hi:
            continue
        z = representative(j, i)
        if w[j] >= w[i]:
            for x in range(lo, hi):
                triangle(x, x+1, z)
        else:
            triangle(lo, hi, z)
            for x in range(lo+1, hi):
                triangle(lo, x, x+1)
    return optimum, split


def burst_balloons(nums: list[int]) -> int:
    return _triangulate([1, *nums, 1], False)[0]


def matrix_chain_multiplication(dims: list[int], *, adaptive=True) -> tuple[int, int | tuple]:
    optimum, split = _triangulate((-x for x in dims), True, adaptive=adaptive)
    todo, ready = [(0, len(dims)-1)], []
    while todo:
        edge = todo.pop()
        if edge is None:
            right, left = ready.pop(), ready.pop()
            ready.append((left, right))
        else:
            i, j = edge
            if i+1 == j:
                ready.append(i)
            else:
                k = split[i, j]
                todo.extend((None, (k, j), (i, k)))
    return -optimum, ready[0]
