"""Composite degrees, prescribed trace, and the separate simple zero mod 3."""
from collections import Counter
from random import Random
from spectra import mod, mul, frob, square, inv, trace, char, sturm, S


def gcd(f,g):
    while g:
        f,g = g,mod(f,g)
    return f


def irr(n,f):
    x = 2
    for i in range(1,n+1):
        x = square(x,f)
        if i<=n//2 and n%i==0 and gcd(f,x^2)!=1:
            return False
    return x==2


def solve(n,f,rhs):
    # Solve the binary linear equation y^2+y=rhs by elimination.
    pivots = {}
    for i in range(n):
        y = 1<<i
        b = square(y,f)^y
        while b:
            k = b.bit_length()
            if k not in pivots:
                pivots[k] = (b,y)
                break
            c,v = pivots[k]
            b,y = b^c,y^v
    assert len(pivots)==n-1
    y = 0
    while rhs:
        b,v = pivots[rhs.bit_length()]
        rhs,y = rhs^b,y^v
    return y


def binary(n,total):
    start = (1<<n)+((total&1)<<(n-1))
    f = next(f for f in range(start+1,start+(1<<(n-1)),2) if irr(n,f))
    der = sum(1<<(j-1) for j in range(1,n+1,2) if (f>>j)&1)
    beta = frob(2,f,n-1)^2
    h = inv(mul(der,square(beta,f),f),f,n)
    assert trace(h,f,n)==0
    u = mul(beta,solve(n,f,h),f)
    v = u^beta
    assert mul(u,v,f)==inv(der,f,n)
    a,b = 0,u
    bits = []
    for i in range(n):
        assert trace(b,f,n)==1
        e = trace(mul(2,square(b,f),f),f,n)
        bits.append(e)
        a,b = b,mul(2,b,f)^a^(b if e else 0)
    assert not b and a==v and char(bits)==f
    assert sum(bits)%2==total%2
    return bits


def ternary(n,total):
    v = [1]*n
    if n%3:
        k = next(j for j in range(3) if (-2*(n-1-2*j)-total)%3==0)
        for i in range(1,n):
            v[i] = v[i-1]*(-1 if i<=k else 1)
    else:
        v[:3] = [1,0,-1]
    w = [0]+v+[0]
    g = [(-b*(a+c))%3 for a,b,c in zip(w,w[1:],w[2:])]
    if n%3==0:
        g[1] = (total-sum(g))%3
    assert all((a+b*t+c)%3==0 for a,b,c,t in zip(w,w[1:],w[2:],g))
    assert sum(g)%3==total%3 and sum(i*i for i in v)%3
    return g


def simple_zero(g):
    a,b,da,db = 0,1,0,0
    for t in g:
        a,b,da,db = b,(-t*b-a)%3,db,(b-t*db-da)%3
    return b==0 and db!=0


def main():
    rng = Random(3202)
    runs = roots = 0
    for n in list(range(3,21))+[24,29,33,50,64,65,80,95]:
        cache = {s:binary(n,s) for s in [0,1]}
        for s in range(6):
            bits = cache[s%2]
            trits = ternary(n,s)
            b = 12+s
            D = 1<<(b+8)
            d = n-1
            base = d<<(b+15)
            total = base+(s-base)%6
            tail = []
            for j in range(1,n):
                t = 0 if s<2 else rng.randrange(1<<b)
                x = D*(1+(j%2==0))+6*t
                tail.append(next(y for y in range(x,x+6)
                                 if y%2==bits[j] and y%3==trits[j]))
            g = [total-sum(tail)]+tail
            assert g[0]>=50*sum(tail)
            assert char(g)==char(bits) and simple_zero(g)
            scale = 1<<(b-12)
            import spectra
            spectra.S = S*scale
            for v,mult in Counter(g).items():
                assert sturm(g,v*spectra.S-1)-sturm(g,v*spectra.S+1)==mult
            spectra.S = S
            r = (3*d+4)//5
            assert -(b+3)*r+(b+9)*(d-r)<0
            if d>=64:
                log_lower = b*d-b-3-d.bit_length()-(b+4)*r-n
                assert log_lower*16>=b*d
            runs += 1
            roots += n
    print('CRT matrices',runs,'eigenvalue enclosures',roots,'all six trace classes')
    print('composite dimensions, repeated labels and simple zeros verified')


if __name__=='__main__':
    main()
