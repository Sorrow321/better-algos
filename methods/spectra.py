"""Exact tests for the exponential algebraic order bound.
No external packages. Binary polynomial coefficients are packed from degree zero.
"""
from collections import Counter
from functools import cache
from itertools import accumulate, product
from random import Random

D = 2**20
S = 2**16
Q = 2**27


def mod(a,f):
    while a.bit_length() >= f.bit_length():
        a ^= f << (a.bit_length()-f.bit_length())
    return a


def mul(a,b,f):
    c = 0
    while b:
        if b&1:
            c ^= a
        b >>= 1
        a <<= 1
    return mod(c,f)


def square(a,f):
    return mul(a,a,f)


def frob(a,f,i):
    for _ in range(i):
        a = square(a,f)
    return a


def inv(a,f,p):
    assert a
    v = 1
    for _ in range(p-1):
        v = square(mul(v,a,f),f)
    assert mul(a,v,f)==1
    return v


def trace(a,f,p):
    v = 0
    for _ in range(p):
        v ^= a
        a = square(a,f)
    assert v in (0,1)
    return v


def char(d):
    a,b = 0,1
    for bit in d:
        a,b = b,(b<<1)^(b if bit%2 else 0)^a
    return b


def irreducible(p,f):
    # p is an odd prime. Factors of X^(2^p)-X have degree 1 or p.
    return (f.bit_length()==p+1 and f%2==1 and f.bit_count()%2 and frob(2,f,p)==2)


def lanczos(p,f):
    assert irreducible(p,f)
    derivative = sum(1<<(i-1) for i in range(1,p+1,2) if (f>>i)&1)
    root = frob(2,f,p-1)
    beta = 2^root
    target = inv(derivative,f,p)
    h = mul(target,inv(square(beta,f),f,p),f)
    assert trace(h,f,p)==0
    # For trace zero and odd p, sum h^(4^j) solves x^2+x=h.
    sol,b = 0,h
    for _ in range((p+1)//2):
        sol ^= b
        b = square(square(b,f),f)
    u = mul(sol,beta,f)
    v = u^beta
    assert mul(u,v,f)==target and trace(u,f,p)==1
    a,b = 0,u
    out = []
    for i in range(p):
        assert trace(b,f,p)==1
        if i+1<p:
            assert trace(mul(v,b,f),f,p)==0
        c = trace(mul(root,b,f),f,p)
        out.append(c)
        a,b = b,mul(2,b,f)^a^(b if c else 0)
    assert b==0 and a==v
    assert char(out)==f
    return out


@cache
def word(p,total):
    f = next(v for v in range((1<<p)+1,1<<(p+1),2) if irreducible(p,v))
    data = lanczos(p,f)
    if (sum(data)-total)%2:
        data = [1-b for b in data]
    assert irreducible(p,char(data))
    return data


def jacobi(p,w,t):
    bits = word(p,(w+1)%2)
    d = p-1
    assert len(t)==d and p*Q<=w
    tail = [D*(1+(i%2==0))+2*t[i-1]+bits[i] for i in range(1,p)]
    g = [w+1-sum(tail)]+tail
    assert sum(tail)*51<=w+1 and [a%2 for a in g]==bits
    return g


def sturm(g,x):
    # Number of eigenvalues above x/S, zeros in the chain ignored.
    sign = 1
    a,b = 0,1
    count = 0
    for t in g:
        a,b = b,(x-t*S)*b-S*S*a
        if b:
            new = 1 if b>0 else -1
            count += new!=sign
            sign = new
    assert b
    return count


def run():
    rng = Random(320041)
    fields = sums = blocks = roots = 0
    for p in (3,5,7,11,13,17,19,23,29,31,47,61):
        for f in range(2**p+1,2**(p+1),2):
            if irreducible(p,f):
                lanczos(p,f)
                fields += 1
                if p>11:
                    break
        for r in range(6):
            w = p*Q+(r%2)
            if r<2:
                tail = [127]*(p-1)
            else:
                tail = [rng.randrange(256) for _ in range(p-1)]
            g = jacobi(p,w,tail)
            for label,frequency in Counter(g).items():
                assert sturm(g,label*S-1)-sturm(g,label*S+1)==frequency
                roots += frequency
            blocks += 1
        d = p-1
        b = (3*d+4)//5
        assert 21*(d-b)-15*b<0
        assert 8*d-10*b-p-9>=d-20
        sums += 1
    print('Irreducible polynomials',fields,'Jacobi matrices',blocks,
          'enclosed eigenvalues with multiplicity',roots,'parameter checks',sums)
    # Independent enumeration of all diagonals over F_2 in the small cases.
    for p in (3,5,7,11,13):
        cnt = Counter(char(v) for v in product((0,1),repeat=p))
        polys = [f for f in range(2**p+1,2**(p+1),2) if irreducible(p,f)]
        assert all(cnt[f]>=1 for f in polys) and len(polys)==(2**p-2)//p
        print('p',p,'binary diagonals',1<<p,'all irreducibles represented',len(polys))


def residues():
    import transfer_check as lib
    # A series coefficient at large width requires more than the default precision.
    lib.S = 1<<3000
    for p in (3,5,7):
        for parity in (0,1):
            w = p*Q+parity
            g = jacobi(p,w,[0]*(p-1))
            a = tuple(accumulate(g[:-1]))
            assert lib.gaps(a,w)==g or list(lib.gaps(a,w))==g
            mu = lib.pf_interval(g)
            assert 0<mu.lo-g[0]*lib.S<lib.S//S
            main = lib.amplitude(a,w,mu,True)
            full = lib.amplitude(a,w,mu,False)
            assert full.lo>0 and main.lo>0
            err = full-main
            assert 20*max(abs(err.lo),abs(err.hi))<main.lo
            print('nonvanishing residue','d',p-1,'w',w)


if __name__=='__main__':
    run()
    residues()
