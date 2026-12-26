"""Exact alignment by certifying cuts in a sparse chain of equal substrings.

The companion align_dp.py provides bit-parallel local solvers.
Coordinates count Python str code points. All intervals are half-open.
"""
from bisect import bisect_right
from pathlib import Path
from runpy import run_path


DP = run_path(str(Path(__file__).with_name("align_dp.py")))


def _masks(text):
    """Keep masks for an entire small text alphabet, including ASCII source."""
    alphabet = set(text)
    if len(alphabet) > 256:
        return _original_masks(text)
    arrays = {x: bytearray((len(text)+7)//8) for x in alphabet}
    for i, ch in enumerate(text):
        arrays[ch][i//8] |= 1 << (i % 8)
    masks = {ch: int.from_bytes(data, "little") for ch, data in arrays.items()}
    return lambda ch: masks.get(ch, 0)


# run_path returns a copy. Patch only the private run's live globals so both
# the baseline and our local solves use the same cutoff (256 instead of 64).
_original_masks = DP["_masks"]
DP["edit_distance"].__globals__["_masks"] = _masks


def _anchors(a, b, q):
    """Return a monotone chain plus counts of absent grid words in the gaps."""
    words = [a[i:i+q] for i in range(0, len(a)-q+1, q)]
    seen = dict.fromkeys(words, -1)
    for j in range(len(b)-q+1):
        w = b[j:j+q]
        if w in seen:
            seen[w] = j if seen[w] == -1 else -2

    # Longest monotone chain of non-overlapping matches. For each attained
    # length store the smallest possible last start position in b.
    tails, last = [], []
    prev = [-1]*len(words)
    for k, word in enumerate(words):
        j = seen[word]
        if j < 0:
            continue
        if not tails or tails[-1]+q <= j:
            prev[k] = last[-1] if last else -1
            tails.append(j)
            last.append(k)
        else:
            length = bisect_right(tails, j-q)
            if j < tails[length]:
                prev[k] = last[length-1] if length else -1
                tails[length] = j
                last[length] = k
    chosen = bytearray(len(words))
    k = last[-1] if last else -1
    while k >= 0:
        chosen[k] = 1
        k = prev[k]

    islands = []  # (start in a, start in b, length, unique grid words)
    missing = [0]
    x = y = 0
    for k, word in enumerate(words):
        i, j = k*q, seen[word]
        if j == -1:
            missing[-1] += 1
        if not chosen[k]:
            continue
        if islands and i-x == j-y and a[x:i] == b[y:j]:
            # These may include uncounted words that also occur elsewhere.
            u, v, _, c = islands[-1]
            islands[-1] = (u, v, i+q-u, c+1)
        else:
            islands.append((i, j, q, 1))
            missing.append(0)
        x, y = i+q, j+q
    return islands, missing


def _margins(capacity, demand):
    """Minimum margin among all nonempty intervals containing each island.

    Island i is between gaps i and i+1. Extending through another island
    incurs its capacity and subtracts the demand of just one new gap.
    """
    margins = []
    left = 0
    for i, c in enumerate(capacity):
        margins.append(left + c - demand[i] - demand[i+1])
        left = min(0, left + c - demand[i])
    right = 0
    for i in reversed(range(len(capacity))):
        margins[i] += right
        right = min(0, right + capacity[i] - demand[i+1])
    return margins


def _local_lcs(a, b, limit=24):
    """Myers' indel diagonals with traceback, switching to bit DP after limit."""
    n, m = len(a), len(b)
    if min(n, m) <= 1:
        return a if a in b else b if b in a else ""
    if abs(n-m) > limit:
        return DP["hirschberg"](a, b)
    paths = {1: 0}
    trace = []
    for d in range(limit+1):
        trace.append(paths)
        row = {}
        for k in range(-d, d+1, 2):
            if k == -d or (k < d and paths[k-1] < paths[k+1]):
                x = paths[k+1]
            else:
                x = paths[k-1]+1
            y = x-k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            row[k] = x
            if k == n-m and x >= n:
                pieces = []
                for h in range(d, 0, -1):
                    prev = trace[h]
                    if k == -h or (k < h and prev[k-1] < prev[k+1]):
                        k += 1
                        pieces.append(a[prev[k]:x])
                    else:
                        k -= 1
                        pieces.append(a[prev[k]+1:x])
                    x = prev[k]
                pieces.append(a[:x])
                return "".join(reversed(pieces))
        paths = row
    return DP["hirschberg"](a, b)


def _solve(a, b, x, y, u, v, mode, stats):
    """Cost and witness for a[x:u] versus b[y:v]. Cancel common ends."""
    start = x
    while x < u and y < v and a[x] == b[y]:
        x += 1
        y += 1
    end = u
    while x < u and y < v and a[u-1] == b[v-1]:
        u -= 1
        v -= 1
    s, t = a[x:u], b[y:v]
    if stats is not None:
        stats["area"] += len(s)*len(t)
        stats["largest"] = max(stats["largest"], len(s), len(t))
    if mode == "distance":
        cost = DP["edit_distance"](s, t) if s and t else len(s)+len(t)
        return cost, None
    if mode == "operations":
        ops = DP["edit_operations"](s, t)
        return len(ops), [(kind, i+x, ch) for kind, i, ch in ops]
    common = _local_lcs(s, t)
    return len(s)+len(t)-2*len(common), a[start:x]+common+a[u:end]


def _align(a, b, mode, q, stats):
    if q < 1:
        raise ValueError("q must be positive")
    if stats is not None:
        stats.clear()
        stats.update(area=0, largest=0)
    islands, missing = _anchors(a, b, q)
    gaps = []
    x = y = 0
    for i, j, length, _ in islands:
        gaps.append(_solve(a, b, x, y, i, j, mode, stats))
        x, y = i+length, j+length
    gaps.append(_solve(a, b, x, y, len(a), len(b), mode, stats))

    margins = _margins([c for _, _, _, c in islands],
                       [d-m for (d, _), m in zip(gaps, missing)])
    if stats is not None:
        stats.update(islands=len(islands), certified=sum(r >= 0 for r in margins),
                     missing=sum(missing), tentative=sum(d for d, _ in gaps))
    x = y = start = total = 0
    out = []
    for k in range(len(islands)+1):
        if k < len(islands):
            if margins[k] < 0:
                continue
            i, j, length, _ = islands[k]
        else:
            i, j, length = len(a), len(b), 0
        if start == k:
            cost, witness = gaps[k]
        else:
            cost, witness = _solve(a, b, x, y, i, j, mode, stats)
        total += cost
        if mode == "operations":
            out.append(witness)
        elif mode == "common":
            out.extend((witness, a[i:i+length]))
        x, y, start = i+length, j+length, k+1
    if mode == "operations":
        return [op for group in reversed(out) for op in group]
    if mode == "common":
        return "".join(out)
    return total


def edit_distance(a: str, b: str, *, q=12, stats=None) -> int:
    return _align(a, b, "distance", q, stats)


def edit_operations(a: str, b: str, *, q=12, stats=None) -> list[tuple[str, int, str]]:
    return _align(a, b, "operations", q, stats)


def longest_common_subsequence(a: str, b: str, *, q=12, stats=None) -> str:
    return _align(a, b, "common", q, stats)


def shortest_common_supersequence(a: str, b: str, *, q=12, stats=None) -> str:
    common = longest_common_subsequence(a, b, q=q, stats=stats)
    out = []
    i = j = 0
    for ch in common:
        ai, bj = a.index(ch, i), b.index(ch, j)
        out.extend((a[i:ai], b[j:bj], ch))
        i, j = ai+1, bj+1
    return "".join(out)+a[i:]+b[j:]


_wavefront = run_path(str(Path(__file__).with_name("reference.py")))["wavefront"]


def hybrid_distance(a: str, b: str, *, q=12) -> int:
    """Try a bounded exact wavefront before building the substring index."""
    if abs(len(a)-len(b)) <= 8:
        small = _wavefront(a,b,limit=8)
        if small is not None:
            return small
    return edit_distance(a,b,q=q)
