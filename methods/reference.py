def wavefront(a, b, *, indel=False, limit=None):
    """Return the Levenshtein score, or the indel score if substitutions are disabled."""
    n, m = len(a), len(b)
    x = 0
    while x < n and x < m and a[x] == b[x]:
        x += 1
    if x == n == m:
        return 0
    neg = -2*(n+m)-1
    prev = [neg, neg, x, neg, neg]
    stop=n+m if limit is None else min(n+m,limit)
    for d in range(1, stop+1):
        row = [neg] * (2*d+5)
        for t in range(0, 2*d+1, 2 if indel else 1):
            k = t-d
            # Previous diagonal k-1 (delete), k+1 (insert), k (replace).
            if indel:
                x = max(prev[t]+1, prev[t+2])
            else:
                x = max(prev[t]+1, prev[t+2], prev[t+1]+1)
            y = x-k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            if x >= n and y >= m and k == n-m:
                return d
            row[t+2] = x
        prev = row
    if limit is not None:
        return None
    raise AssertionError("unreachable")
