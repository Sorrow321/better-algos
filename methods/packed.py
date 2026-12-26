"""Exact signed-free rank transform for nonattacking kings on full rectangles.

All ordinary polynomial coefficients are computed in parallel by evaluating
at a power of two. A different direction is used on alternating rows.
No precomputed large transition table. Python 3.10+.
"""
from functools import lru_cache
from math import comb


@lru_cache(None)
def r(n):
    """Rank of the compatibility matrix A."""
    return (1,2,2,4)[n] if n<4 else r(n-1)+2*r(n-4)


@lru_cache(None)
def c(n):
    """Rank of the horizontally concatenated matrix [A B]."""
    return r(n+2)//2


def add(x,y):
    assert len(x)==len(y)
    return [a+b for a,b in zip(x,y)]


def add_prefix(x,y):
    assert len(x)>=len(y)
    return [a+b for a,b in zip(x,y)]+x[len(y):]


def inclusion(n,x):
    """I_n, from the U basis to the C basis."""
    if n<2:
        return x
    if n==2:
        return [x[0],x[1],x[1]]
    middle = c(n-2)
    y = x[middle:]
    return x[:middle]+dual(n-3,y[:c(n-3)])+dual(n-2,y)


def inclusion_t(n,x):
    """Transpose of I_n."""
    if n<2:
        return x
    if n==2:
        return [x[0],x[1]+x[2]]
    u,v = c(n-2), c(n-1)
    return x[:u]+add_prefix(dual_t(n-2,x[v:]), dual_t(n-3,x[u:v]))


def dual(n,x):
    """D_n. The matrix of A in C coordinates is I_n D_n."""
    if n==0:
        return x
    if n==1:
        return [x[0]+x[1],x[0]]
    if n==2:
        return [sum(x),x[0]]
    u,v = c(n-2), c(n-1)
    top = x[:u]
    combined = add(inclusion_t(n-2,top),x[v:])
    return add_prefix(dual_t(n-2,combined),dual_t(n-3,x[u:v]))+top


def dual_t(n,x):
    """Transpose of D_n."""
    if n<=1:
        return dual(n,x)
    if n==2:
        return [x[0]+x[1],x[0],x[0]]
    u = c(n-2)
    top = x[:u]
    z = dual(n-2,top)
    return add(inclusion(n-2,z),x[u:])+dual(n-3,top[:c(n-3)])+z


def apply(n,x):
    return inclusion(n,dual(n,x))


def contract(w,vector,shift,mask):
    """Compute C^T diag(z^|row|) C with reversal at the output."""
    mat = [vector]
    for i in range(w):
        j = w-i
        left,right = max(i-1,0),max(j-2,0)
        u,v = c(left),c(j-1)
        # Place a zero. The restriction to zero is an initial subvector.
        new = [row[:v] for row in mat]
        # Place a one. The two contributions live in disjoint row blocks.
        small = [inclusion(right,row[v:]) for row in mat[:u]]
        trans = [inclusion_t(left,list(col)) for col in zip(*small)]
        pad = [0]*(v-c(right))
        new.extend([((a << shift) & mask) for a in row]+pad for row in zip(*trans))
        mat = new
    return [row[0] for row in mat]


def coefficients(height,width,k=None):
    """All counts from 0 to k. With k omitted, stop at the maximum."""
    if min(height,width)<0 or (k is not None and k<0):
        raise ValueError("nonnegative arguments required")
    h,w = max(height,width),min(height,width)
    cap = ((h+1)//2)*((w+1)//2)
    end = cap if k is None else k
    k = min(cap,end)
    if not k:
        return [1]+[0]*end
    # Only final coefficients need fit the stride. Arithmetic is exact
    # modulo 2**((k+1)*stride) even if intermediate expressions carry.
    area = h*w
    stride = comb(area,min(k,area//2)).bit_length()
    mask = (1<<((k+1)*stride))-1
    field = (1<<stride)-1
    vector = apply(w,[1]+[0]*(c(w)-1))
    for row in range(h):
        accumulator = contract(w,vector,stride,mask)
        vector = [a & mask for a in apply(w,accumulator)]
    value = vector[0]
    return [(value>>(i*stride)) & field for i in range(k+1)]+[0]*(end-k)


def count(n,m,k):
    if min(n,m,k)<0:
        raise ValueError("nonnegative arguments required")
    if k>((n+1)//2)*((m+1)//2):
        return 0
    return coefficients(n,m,k)[k]


if __name__=="__main__":
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    for arg in ("n","m","k"):
        parser.add_argument(arg,type=int)
    print(count(**vars(parser.parse_args())))
