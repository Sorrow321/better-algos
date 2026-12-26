def strassen(a, b, cutoff=64):
    """Describe seven block products by signed indices. Blocks are 1,2,3,4 in row order."""
    def linear(blocks, terms):
        result = blocks[terms[0]-1]
        for term in terms[1:]:
            sign = 1 if term > 0 else -1
            part = blocks[abs(term)-1]
            result = [[x+sign*y for x,y in zip(u,v)] for u,v in zip(result,part)]
        return result

    def rec(x,y):
        m = len(x)//2
        if len(x) <= cutoff:
            return [[sum(p*q for p,q in zip(row,col)) for col in zip(*y)] for row in x]
        def split(z):
            return [[r[j:j+m] for r in z[i:i+m]] for i in (0,m) for j in (0,m)]
        x,y = split(x),split(y)
        recipe = [((1,4),(1,4)), ((3,4),(1,)), ((1,),(2,-4)), ((4,),(3,-1)),
                  ((1,2),(4,)), ((3,-1),(1,2)), ((2,-4),(3,4))]
        prod = [rec(linear(x,left),linear(y,right)) for left,right in recipe]
        tl,tr,bl,br = [linear(prod, rule) for rule in [(1,4,-5,7),(3,5),(2,4),(1,-2,3,6)]]
        return [u+v for u,v in zip(tl+bl,tr+br)]

    cols = len(b[0]) if b else 0
    size = 1 << (max(1,len(a),len(b),cols)-1).bit_length()
    def pad(x):
        return [list(r)+[0]*(size-len(r)) for r in x] + [[0]*size]*(size-len(x))
    return [r[:cols] for r in rec(pad(a),pad(b))[:len(a)]]
