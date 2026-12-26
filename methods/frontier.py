from collections import defaultdict
from heapq import heapify, heappop


def _blocks(n, d):
    i=0
    while i<n:
        j=min(n,i+1+(i+1)//d)
        yield i,j-i
        i=j


def candidate_rows(n,m,k,value,*,d=8):
    """Yield (row,length) for a downset of K..ceil((1+1/d)^2 K) cells.

    K=min(k,n*m). Ordering key = (value(i,j),i,j). The matrix can be virtual.
    """
    if not n or not m or k<=0:
        return
    if d<1:
        raise ValueError("positive integer d required")
    k=min(k,n*m)
    n,m=min(n,k),min(m,k)
    target=(k*(d+1)**2+d*d-1)//(d*d)
    if target>=n*m:
        for i in range(n):
            yield i,m
        return
    horizontal=list(_blocks(m,d))
    corners=[(value(i,j),i,j,h*w) for i,h in _blocks(n,d)
             for j,w in horizontal]
    for v,u,z,size in sorted(corners):
        target-=size
        if target<=0:
            break
    end=m
    for i in range(n):
        while end and (value(i,end-1),i,end-1)>(v,u,z):
            end-=1
        if not end:
            break
        yield i,end


def k_smallest_pair_sums(a,b,k,*,stats=None):
    """Stable order even when the boundary sum is repeated."""
    groups=defaultdict(list)
    candidates=0
    for i,length in candidate_rows(len(a),len(b),k,lambda i,j:a[i]+b[j]):
        candidates+=length
        x=a[i]
        for j in range(length):
            y=b[j]
            groups[x+y].append((x,y))
    sums=list(groups)
    heapify(sums)
    result=[]
    levels=0
    while sums and len(result)<k:
        group=groups[heappop(sums)]
        levels+=1
        take=k-len(result)
        result.extend(group if len(group)<=take else group[:take])
    if stats is not None:
        stats.update(candidates=candidates,levels=levels,unique=len(groups))
    return result
