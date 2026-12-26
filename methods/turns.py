"""Exact maximum-sum rectangle via changes of prefix order, for integer matrices.

Result is (sum, top, left, bottom, right), the last two indices are exclusive.
Time O(m*n + S) with m the shorter side, S the number of sign changes in
nonzero sums of all row bands in that orientation. See notes/adaptive.md.
"""
from itertools import accumulate
from operator import add


def _steps(a, transpose, height, area, record):
    # The k-th entry of levels is the sum over rows [0,k) to the left.
    # A pair that changes its relative order gives exactly one turning point.
    columns = iter(a) if transpose else zip(*a)
    order = list(range(height+1))
    levels = [0]*(height+1)
    minima = [[0]*j for j in order]
    starts = [[0]*j for j in order]
    score = 0
    best = None
    work = swaps = 0
    width = 0
    for x,col in enumerate(columns):
        width = x+1
        prefix = list(accumulate(col, initial=0))
        for z in range(1,height+1):
            j = order[z]
            val = prefix[j]
            p = z
            while p and prefix[order[p-1]] > val:
                i = order[p-1]
                # The crossing is between band endpoints i and j.
                if i < j:  # new sign is negative, boundary x is a maximum
                    gain = levels[j]-levels[i]-minima[j][i]
                    if gain > score:
                        score = gain
                        best = i,starts[j][i],j,x
                else:      # new sign is positive, boundary x is a minimum
                    low = levels[i]-levels[j]
                    if low < minima[i][j]:
                        minima[i][j] = low
                        starts[i][j] = x
                order[p] = i
                p -= 1
            order[p] = j
            swaps += z-p
        levels = list(map(add,levels,prefix))
        work += height
        # One entire column has cost at most O(area) for the allowed shapes.
        if work+swaps >= area*2 and x+1 < area//height:
            record['swaps'] = record.get('swaps',0)+swaps
            swaps = work = 0
            yield None

    record['swaps'] = record.get('swaps',0)+swaps
    # Every band also has the right boundary of the matrix as a candidate.
    for j in range(1,height+1):
        for i in range(j):
            gain = levels[j]-levels[i]-minima[j][i]
            if gain > score:
                score = gain
                best = i,starts[j][i],j,width
    if best is None:
        value,i,j = max((x,i,j) for i,row in enumerate(a) for j,x in enumerate(row))
        yield value,i,j,i+1,j+1
    else:
        i,l,j,r = best
        yield (score,l,i,r,j) if transpose else (score,i,l,j,r)


def dense(a):
    """Strong scalar baseline: use short axis, accumulate rows, inline Kadane."""
    transpose=len(a)>len(a[0])
    b=list(zip(*a)) if transpose else a
    height,width=len(b),len(b[0])
    score=b[0][0]
    best=0,0,1,1
    for i in range(height):
        row=[0]*width
        for j in range(i,height):
            row=list(map(add,row,b[j]))
            s=l=0
            for r,x in enumerate(row):
                if s<=0:
                    s,l=x,r
                else:
                    s+=x
                if s>score:
                    score=s
                    best=i,l,j+1,r+1
    i,l,j,r=best
    return (score,l,i,r,j) if transpose else (score,i,l,j,r)


def maximum_sum_rectangle(a, *, stats=None, dual=True, fallback=True):
    """Exact maximum, including all-negative matrices. Ties need not be unique."""
    h,w=len(a),len(a[0])
    short,long=min(h,w),max(h,w)
    area=h*w
    if stats is None:
        stats={}
    stats.update(mode='turns',swaps=0)
    def make(reverse):
        return _steps(a,reverse,w if reverse else h,area,stats)
    passes=[(h>w,make(h>w))]
    if dual and long<=2*short:
        passes.append((h<=w,make(h<=w)))
    cutoff=max(4*area,short*area//12)
    while True:
        for flipped,scan in passes:
            answer=next(scan)
            if answer is not None:
                stats['direction']='columns' if flipped else 'rows'
                return answer
        if fallback and stats['swaps']>=cutoff:
            stats.update(mode='dense',direction='short')
            for _,scan in passes:
                scan.close()
            return dense(a)
