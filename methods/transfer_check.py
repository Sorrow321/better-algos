"""Exact consistency checks for the recurrence argument. No third-party dependencies."""
from collections import defaultdict
from itertools import combinations
from math import comb, gcd


def subsets(values, proper=False):
    for k in range(len(values)+1-proper):
        yield from combinations(values,k)


def gaps(a,w):
    return [r-l for l,r in zip((0,)+a, a+(w+1,))]


def apply(a,b,v,w):
    result = []
    for left,right in zip((0,)+a,a+(w+1,)):
        i = sum(x<=left for x in b)
        val = v[i]*(right-left)
        if left in b:
            val = val+v[i-1]
        if right in b:
            val = val+v[i+1]
        result.append(val)
    return result


def rows(w):
    states = [a for a in range(1<<(2*w)) if not (a & (a<<1))]
    return states,{a:[b for b in states if not (b & (a | (a<<1) | (a>>1)))]
                   for a in states}


def mask(a,j):
    return sum(1 << (2*(p-1)+(i>=j)) for i,p in enumerate(a))


def check_blocks():
    cells = coefficients = 0
    for w in range(1,8):
        states,adj = rows(w)
        # Test the first possible coefficient by expanding the original transfer.
        # The only initial and final external rows are empty.
        family = [a for a in subsets(tuple(range(2,w)))
                  if all(y-x>=2 for x,y in zip(a,a[1:]))]
        lim = max(map(len,family))
        for a in family:
            for b in subsets(a):
                for k in range(len(b)+1):
                    values = [int(i==k) for i in range(len(b)+1)]
                    expected = apply(a,b,values,w)
                    for j,value in enumerate(expected):
                        s,t = mask(a,j),mask(b,k)
                        assert value == sum(c.bit_count()==w-len(a) and t in adj[c]
                                            for c in adj[s])
                        cells += 1

        dp = {(0,0):1}
        leading = {a:[int(not a)]*(len(a)+1) for a in family}
        for _ in range(5):
            for _ in range(2):
                nxt = defaultdict(int)
                for (s,power),v in dp.items():
                    for t in adj[s]:
                        exponent = power + w - s.bit_count()-t.bit_count()
                        if exponent<=lim:
                            nxt[t,exponent] += v
                dp = nxt
            for s,power in dp:
                assert power>=s.bit_count()
            new = {}
            for a in family:
                values = [0]*(len(a)+1)
                for b in subsets(a):
                    terms = apply(a,b,leading[b],w)
                    values = [x+y for x,y in zip(values,terms)]
                for j,value in enumerate(values):
                    assert value==dp.get((mask(a,j),len(a)),0)
                    coefficients += 1
                new[a] = values
            leading = new
    print("Physical 2-row transfer, entries",cells,"leading coefficients",coefficients)


def check_arbitrary_blocks():
    """No spacing restriction. Compare every constant block of U to X X^T."""
    blocks = entries = 0
    for w in range(1,8):
        states,adj = rows(w)
        neighbor = {s:set(adj[s]) for s in states}
        for b in subsets(tuple(range(1,w+1))):
            p = len(b)
            masks = [mask(b,i) for i in range(p+1)]
            rows_x = [set() for _ in masks]
            for cut in range(w+1):
                left = sum(i<=cut for i in b)
                rows_x[left].add(cut-left)
            assert sum(map(len,rows_x))==w+1
            for i,s in enumerate(masks):
                for j,t in enumerate(masks):
                    xxt = len(rows_x[i] & rows_x[j])
                    direct = sum(c.bit_count()==w-p for c in neighbor[s] & neighbor[t])
                    assert direct==xxt
                    if i==j:
                        assert xxt==gaps(b,w)[i]
                    else:
                        assert xxt in (0,1)
                        if abs(i-j)==1:
                            assert xxt==1
                    entries += 1
            blocks += 1
        # Any nonmonotone row has no compatible full partner.
        for s in states:
            b = tuple(i+1 for i in range(w) if (s>>(2*i))&3)
            if all(mask(b,j)!=s for j in range(len(b)+1)):
                assert not any(t.bit_count()==w-len(b) for t in adj[s])
    print("Arbitrary constant blocks",blocks,"entries",entries)


def independent_rows(vectors,modulus=None):
    """Modular elimination only certifies a lower bound over the rationals."""
    basis = {}
    for v in vectors:
        row = v[:]
        for p in sorted(basis):
            if row[p]:
                old = basis[p]
                row = [old[p]*u-row[p]*t for u,t in zip(row,old)]
                if modulus:
                    row = [a%modulus for a in row]
                else:
                    factor = gcd(*row)
                    if factor>1:
                        row = [a//factor for a in row]
        if not any(row):
            if modulus:
                break
            continue
        pivot = next(i for i,v in enumerate(row) if v)
        basis[pivot] = row
    return len(basis)


def order_bounds(w):
    """Upper bound by reflection-invariant compatibility rank; lower by Krylov."""
    width = 2*w
    groups = defaultdict(list)
    for a in range(1<<width):
        if a & (a<<1):
            continue
        shadow = (a | (a<<1) | (a>>1)) & ((1<<width)-1)
        reflected = int(format(shadow,f'0{width}b')[::-1],2)
        groups[min(shadow,reflected)].append(a)
    n = len(groups)
    def matrix(x):
        # x^w times T after diagonal similarity, compressed by equal or mirrored shadows.
        return [[sum(x**(2*w-2*b.bit_count()) for b in block if not s & b)
                 for block in groups.values()] for s in groups]

    mod = 65537
    def krylov(x):
        mat = matrix(x)
        v = [1]+[0]*(n-1)
        for _ in range(n):
            for _ in range(2):
                v = [sum(t*b for t,b in zip(row,v))%mod for row in mat]
            yield v

    upper = independent_rows(matrix(1))
    lows = [independent_rows(krylov(x),mod) for x in (1,2)]
    assert max(lows)<=upper
    return upper,lows


def defect_order(w,ell,adj):
    """Exact eventual recurrence order for [x^(2 ell)] (U(x)^h)[0,0]."""
    mirror = {a:int(format(a,f"0{2*w}b")[::-1],2) for a in adj}
    index = {}
    for q in range(2*ell+1):
        for a in adj:
            k = a.bit_count()
            if k<=min(q,2*ell-q) and (k-q)%2==0 and a<=mirror[a]:
                index[a,q] = len(index)
    mat = []
    for a,q in index:
        out = defaultdict(int)
        for c in adj[a]:
            if q+w-a.bit_count()-c.bit_count()>2*ell:
                continue
            for b in adj[c]:
                j = q+2*w-a.bit_count()-2*c.bit_count()-b.bit_count()
                dest = index.get((min(b,mirror[b]),j))
                if dest is not None:
                    out[dest] += 1
        mat.append(tuple(out.items()))
    dim = len(mat)
    row = [0]*dim
    row[index[0,0]] = 1
    terms = []
    for _ in range(3*dim+1):
        terms.append(row[index[0,2*ell]])
        nxt = [0]*dim
        for x,out in zip(row,mat):
            for j,value in out:
                nxt[j] += x*value
        row = nxt
    # After dim steps the zero eigenvalue contributes nothing. A square Hankel
    # section of order dim realizes the entire rank by Cayley-Hamilton.
    rank = independent_rows(terms[h:h+dim] for h in range(dim,2*dim))
    return rank,terms[:4]


def check_defects():
    for w in range(1,8):
        states,adj = rows(w)
        observations = [defect_order(w,ell,adj) for ell in range(3)]
        assert observations[0][0]==1
        # Independent full polynomial DP using actual one-row placements.
        dp = {0:[1]}
        for height in range(1,6):
            new = {}
            for a,vals in dp.items():
                for b in adj[a]:
                    if b not in new:
                        new[b] = [0]*(w*((height+1)//2)+1)
                    row = new[b]
                    off = b.bit_count()
                    for k,x in enumerate(vals):
                        if x:
                            row[k+off] += x
            dp = new
            if height%2:
                h = (height+1)//2
                for ell,(_,terms) in enumerate(observations):
                    expected = sum(row[w*h-ell] for row in dp.values()) if w*h>=ell else 0
                    assert terms[h]==expected
        print(2*w,"deficit 0,1,2 exact orders",[p for p,_ in observations])


# Closed intervals [lo/S,hi/S]. Python's // rounds towards -infinity.
S = 1<<512


class Interval:
    __slots__ = ('lo','hi')

    def __init__(self,lo,hi=None):
        self.lo,self.hi = lo,lo if hi is None else hi
        assert self.lo<=self.hi

    def __add__(self,b):
        if isinstance(b,int):
            b = Interval(S*b)
        return Interval(self.lo+b.lo,self.hi+b.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi,-self.lo)

    def __sub__(self,b):
        return self+(-b)

    def __mul__(self,b):
        if isinstance(b,int):
            b = Interval(S*b)
        ps = (self.lo*b.lo,self.lo*b.hi,self.hi*b.lo,self.hi*b.hi)
        return Interval(min(ps)//S,-((-max(ps))//S))

    __rmul__ = __mul__

    def inv(self):
        assert self.lo*self.hi>0
        return Interval(S*S//self.hi,-((-S*S)//self.lo))

    def __truediv__(self,b):
        assert b.lo*b.hi>0
        # Do not round the reciprocal separately. Some numerators are huge.
        low = [x*S//y for x in (self.lo,self.hi) for y in (b.lo,b.hi)]
        high = [-((-x*S)//y) for x in (self.lo,self.hi) for y in (b.lo,b.hi)]
        return Interval(min(low),max(high))


def pf_interval(diagonal):
    # For s in [D,D+1] all tail eigenvalues are strictly smaller than D.
    def determinant(n):
        d,e = 1,0
        for g in diagonal:
            d,e = (n-S*g)*d-S*S*e,d
        return d
    lo = diagonal[0]*S
    hi = lo+S
    assert determinant(lo)<0 and determinant(hi)>0
    while hi-lo>1:
        mid = (lo+hi)//2
        if determinant(mid)<0:
            lo = mid
        else:
            hi = mid
    return Interval(lo,hi)


def amplitude(a,w,mu,prefix_only):
    """Use interval Gaussian elimination in (1). Do not divide by the final pole."""
    solution = {():[(mu-(w+1)).inv()]}
    for b in subsets(a):
        if not b or (prefix_only and b!=a[:len(b)]):
            continue
        v = [Interval(0)]*(len(b)+1)
        previous = [b[:-1]] if prefix_only else subsets(b,proper=True)
        for c in previous:
            v = [x+y for x,y in zip(v,apply(b,c,solution[c],w))]
        diag = gaps(b,w)
        h = [Interval(0)]*(len(b)+2)
        for i in range(len(b),0,-1):
            h[i] = (mu-diag[i]-h[i+1]).inv()
            v[i] = v[i]*h[i]
            v[i-1] = v[i-1] + v[i]
        if b==a:
            return v[0]
        denominator = mu-diag[0]-h[1]
        assert denominator.hi<0
        v[0] = v[0]/denominator
        for i in range(1,len(b)+1):
            v[i] = v[i]+v[i-1]*h[i]
        solution[b] = v


def check_poles():
    for d in range(1,8):
        w = 103*d-1
        D = w+1-2*d-d//2
        intervals = []
        for places in combinations(range(d),d//2):
            indices,at = [],D
            for i in range(d):
                indices.append(at)
                at += 2+(i in places)
            a = tuple(indices)
            assert at==w+1
            pole = pf_interval(gaps(a,w))
            intervals.append((pole.lo,pole.hi))
            main = amplitude(a,w,pole,True)*((-1)**d)
            full = amplitude(a,w,pole,False)*((-1)**d)
            assert main.lo>0 and full.lo>0
            other = full-main
            assert 20*max(abs(other.lo),abs(other.hi))<main.lo
        intervals.sort()
        assert all(r<s for (_,r),(s,_) in zip(intervals,intervals[1:]))
        assert len(intervals)==comb(d,d//2)
        print("Certified poles and amplitudes for d",d,"width",2*w,"count",len(intervals))


if __name__ == "__main__":
    check_blocks()
    check_arbitrary_blocks()
    check_defects()
    check_poles()
    print("Even board widths 2..14, odd heights, after any finite prefix")
    for w in range(1,8):
        upper,lows = order_bounds(w)
        assert lows == [upper,upper]
        print(2*w, "upper",upper,"lower z=1,1/4",lows)
