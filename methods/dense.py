"""Exact counts of nonattacking kings close to maximum on ordinary rectangles.

No obstacles, no weights. Positive dimensions, nonnegative defect d.
For two even sides, subset sums improve the exponential strip transfer.
"""
from functools import lru_cache
from itertools import combinations, product
from math import comb


def _small_column(height, width, d):
    """Return answers for all heights 1,3,...,2*height-1 at this physical width.

    Bits of an integer store the deficit polynomial. The unit of the exponent
    is a missing king, relative to the current number of 2-by-2 macroblocks.
    """
    bits = (2*height-1)*width+1
    mask = (1 << ((d+1)*bits))-1
    ways = {0: 1}
    answers = []
    for row in range(2*height-1):
        # low width bits: previous row shifted by 1-column, high: new prefix.
        states = {prev << 1: v for prev, v in ways.items()}
        for col in range(width):
            nxt = {}
            for state, value in states.items():
                old = state & ((1 << (width+1))-1)
                prefix = state >> (width+1)
                base = old >> 1 | prefix << (width+1)
                start = not (row & 1 or col & 1)
                skip = value << bits if start else value
                ends = col & 1 or col == width-1
                if ends:
                    skip &= mask
                if skip:
                    nxt[base] = nxt.get(base, 0)+skip
                if not (old & 7 or prefix << 1 & (1 << col)):
                    key = base | (1 << (width+1+col))
                    take = value if start else value >> bits
                    if take:
                        nxt[key] = nxt.get(key, 0)+take
            states = nxt
        ways = {}
        for state, value in states.items():
            key = state >> (width+1)
            ways[key] = ways.get(key, 0)+value
        if not row & 1:
            answers.append((sum(ways.values()) & mask) >> (bits*d))
    return answers


def _differences(values):
    row = list(values)
    while row:
        yield row[0]
        row = [b-a for a,b in zip(row, row[1:])]


@lru_cache(maxsize=16)
def coefficients(d):
    """Newton coefficients C[i,j] about e=max(1,d-2), total degree <=3d."""
    if d < 0:
        raise ValueError("negative defect")
    e = max(1,d-2)
    rows = [[0]*(min(2*d, 3*d-i)+1) for i in range(2*d+1)]
    for j in range(3*d//2+1):
        top = min(2*d, 3*d-j)
        values = _small_column(e+top, 2*(e+j)-1, d)
        for i in range(j, top+1):
            rows[i][j] = rows[j][i] = values[e+i-1]
    rows = [list(_differences(row)) for row in rows]
    for j in range(2*d+1):
        values = [row[j] for row in rows if len(row)>j]
        for i, value in enumerate(_differences(values)):
            rows[i][j] = value
    return tuple(map(tuple, rows))


def odd(a, b, d):
    """Count ab-d kings on the (2a-1) by (2b-1) board."""
    if min(a,b) < 1:
        raise ValueError("a,b must be positive")
    if not 0 <= d <= a*b:
        return 0
    if d == 0:
        return 1
    if d == 1:
        return a*b*(a+b)//2
    a,b = max(a,b), min(a,b)
    e = max(1,d-2)
    if b < e:
        top = min(a, e+2*d)
        values = _small_column(top, 2*b-1, d)
        if a == top:
            return values[-1]
        return sum(c*comb(a-e,i) for i,c in enumerate(_differences(values[e-1:])))
    # Avoid generating a larger table than needed if the board itself is small.
    if a <= e+2*d and b <= e+3*d//2:
        return _small_column(a, 2*b-1, d)[-1]
    rows = coefficients(d)
    x = [comb(a-e,i) for i in range(2*d+1)]
    y = [comb(b-e,j) for j in range(2*d+1)]
    return sum(c*x[i]*y[j] for i,row in enumerate(rows) for j,c in enumerate(row))


def _power_entry(matrix, exponent):
    """Entry (0,3) of a 4 by 4 power."""
    def multiply(a,b):
        return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
    out = [[1,0,0,0]]
    while exponent:
        if exponent & 1:
            out = multiply(out, matrix)
        exponent >>= 1
        if exponent:
            matrix = multiply(matrix, matrix)
    return out[0][-1]


def mixed_one(a, b):
    """Count ab-1 kings on the (2a-1) by 2b board."""
    r = b+1
    count = a*comb(b+2,3)*r**(a-1)
    for c in range(1,b+1):
        p,q = b+1-c,c
        count += _power_entry([[r,p,q,0], [0,p,1,p], [0,1,q,q], [0,0,0,r]], a)
    return count


def _paths(width, blocked, d):
    """Independent subsets in the gaps, indexed by shortfall from the gap capacity."""
    end = capacity = 0
    ways = [1]
    for x in [*blocked, width+1]:
        length = max(0,x-1-end)
        end = x+2
        if length:
            high = (length+1)//2
            capacity += high
            use = [comb(length-high+t+1, high-t) for t in range(min(high,d)+1)]
            new = [0]*min(d+1, len(ways)+len(use)-1)
            for i,c in enumerate(ways):
                for j,w in enumerate(use[:len(new)-i]):
                    new[i+j] += c*w
            ways = new
    return capacity, ways


def _pairs(width, d):
    b = (width+1)//2
    outcomes = [(x,y) for x in (-1,0,1) for y in (-1,0,1) if (x,y) != (-1,-1)]
    for r in range(min(b,d)+1):
        for cols in combinations(range(b),r):
            for offsets in product(outcomes, repeat=r):
                masks = []
                for side in (0,1):
                    positions = tuple(2*j+t[side] for j,t in zip(cols,offsets) if t[side] >= 0)
                    if positions and (positions[-1] >= width or
                                      any(y-x<2 for x,y in zip(positions, positions[1:]))):
                        break
                    masks.append(positions)
                if len(masks) < 2:
                    continue
                first, last = masks
                cap, coeff = _paths(width, sorted(set(first+last)), d)
                shift = b-len(last)-cap
                if shift+len(last) <= d:
                    yield first, last, shift, coeff[:d+1-shift-len(last)]


def strip(a, width, d):
    """Direct transfer for (2a-1) by width via sparse even-numbered rows."""
    b = (width+1)//2
    if not 0 <= d <= a*b:
        return 0
    if a == 1:
        return comb(width-b+d+1, b-d)
    moves = list(_pairs(width,d))
    dp = {(): [1]+[0]*d}
    for row in range(a):
        nxt = {}
        for first,last,shift,coeff in moves:
            if row == a-1 and last:
                continue
            if first not in dp:
                continue
            if last not in nxt:
                nxt[last] = [0]*(d+1)
            target = nxt[last]
            for t,c in enumerate(dp[first]):
                if c:
                    for j,v in enumerate(coeff[:max(0,d+1-t-shift-len(last))]):
                        target[t+shift+j] += c*v
        dp = nxt
    return dp.get((),[0]*(d+1))[d]


def _templates(b,h):
    """Horizontal placements in one strip, with b-h occupied macrocolumns."""
    size = b-h
    for positions in combinations(range(2*b-size+1), size):
        left = right = 0
        for i,pos in enumerate(positions):
            col = i+pos
            if col%2:
                right |= 1 << (col//2)
            else:
                left |= 1 << (col//2)
        yield left,right


def _zeta(row, b):
    values = row[:]
    for j in range(b):
        step = 1 << j
        for start in range(step, len(values), 2*step):
            for i in range(start,start+step):
                values[i] += values[i-step]
    return values


def even(a, b, d=0):
    """Count ab-d kings on 2a by 2b. Runs exponentially in the short side."""
    if not 0 <= d <= a*b:
        return 0
    a,b = max(a,b), min(a,b)
    limit = 1 << b
    shapes = [list(_templates(b,h)) for h in range(min(d,b)+1)]
    # A dummy empty strip above the board with zero cost.
    dp = {(0,0,0): [1]+[0]*(limit-1)}
    for r in range(a):
        nxt = {}
        for (left,right,cost), row in dp.items():
            sums = _zeta(row,b)
            for h in range(max(0,d-cost-(a-1-r)*b), min(b,d-cost)+1):
                for x,y in shapes[h]:
                    key = x,y,cost+h
                    if key not in nxt:
                        nxt[key] = [0]*limit
                    new = nxt[key]
                    occupied = x|y
                    lower = occupied
                    while True:
                        upper = occupied ^ lower
                        # Old lower kings may be in any subset of 'allowed'.
                        forbidden = upper | (right & ((upper & x) >> 1)) | (left & ((upper & y) << 1))
                        allowed = (left | right) & ~forbidden
                        new[lower] += sums[allowed]
                        if not lower:
                            break
                        lower = (lower-1)&occupied
        dp = nxt
    return sum(map(sum,dp.values()))


def count(n, m, k):
    """Nonattacking placements of exactly k kings. Intended for small deficits."""
    if min(n,m)<1:
        raise ValueError("positive dimensions required")
    if not n%2:
        n,m = m,n
    a,b = (n+1)//2,(m+1)//2
    d = a*b-k
    if not 0 <= d <= a*b:
        return 0
    if k == 0:
        return 1
    if not n%2:
        return even(a,b,d)
    if m%2:
        return odd(a,b,d)
    if not d:
        return (b+1)**a
    if d == 1:
        return mixed_one(a,b)
    return strip(a,m,d)
