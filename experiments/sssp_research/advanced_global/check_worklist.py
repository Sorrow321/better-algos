"""Abstract cancellation trace for the eager-exposure barrier in worklist.md."""
from collections import Counter


def expose(p, x):
    # A binomial tree of rank r has one child tree of each rank 0,...,r-1.
    roots = Counter(i for i in range(p.bit_length()) if (p >> i) & 1)
    old_roots = roots.copy()
    degree_sum = 0
    left = x
    for rank in range(p.bit_length() - 1, -1, -1):
        remove = min(left, roots[rank])
        left -= remove
        degree_sum += remove * rank
        roots[rank] -= remove
        old_roots[rank] = max(0, old_roots[rank] - remove)
        for j in range(rank):
            roots[j] += remove
    assert not left
    assert sum(num << rank for rank, num in roots.items()) == p-x
    assert degree_sum == sum(min(x, p >> i) for i in range(1, p.bit_length()))
    frontier = sum(roots.values()) - sum(old_roots.values())
    assert frontier >= x * ((p//x).bit_length() - 2)
    # Equal-rank linking restores the unique binomial representation of p-x.
    for r in range(p.bit_length()):
        carry, roots[r] = divmod(roots[r], 2)
        roots[r+1] += carry
        assert roots[r] == ((p-x) >> r) & 1
    return frontier


if __name__ == "__main__":
    for t in (10, 12, 14, 16):
        m, d = 16*t, 4
        start = p = m << t
        x = d*m
        batches = touched = 0
        while p-m >= start//2:
            p -= m
            touched += expose(p, x)
            batches += 1
            p -= x
        print("t", t, "canceled", x*batches, "boundary children", touched,
              "per canceled", round(touched / (x*batches), 2))
