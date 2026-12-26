from collections import defaultdict


def delta(row, size):
    out=[]
    previous=-2
    value=0
    for i,x in row:
        if i==previous+1:
            change=x-value
        else:
            if value:
                out.append((previous+1,-value))
            change=x
        if change:
            out.append((i,change))
        previous,value=i,x
    if value and previous+1<size:
        out.append((previous+1,-value))
    return out


def integral(row, size):
    out=[]
    prev=value=0
    for i,x in row:
        if value:
            out.extend((j,value) for j in range(prev,i))
        value+=x
        prev=i
    if value:
        out.extend((j,value) for j in range(prev,size))
    return out


def change(rows, size, order, op):
    for _ in range(order):
        rows=[op(row,size) for row in rows]
    return rows


def transpose(rows, size):
    out=[[] for _ in range(size)]
    for i,row in enumerate(rows):
        for j,x in row:
            out[j].append((i,x))
    return out


def products(a,b):
    return sum(len(x)*len(y) for x,y in zip(a,b))


def choose(a,b,n,m):
    # Try (0,0) first, then lower total difference order in case of ties.
    left=[a]
    right=[b]
    for t in range(2):
        left.append(change(left[-1],n,1,delta))
        right.append(change(right[-1],m,1,delta))
    cost,_,p,q=min((products(x,y),i+j,i,j) for i,x in enumerate(left)
                   for j,y in enumerate(right))
    return cost,p,q,left[p],right[q]


def sparse_matrix_multiplication(a,b,*,orders=None,stats=None):
    n=len(a)
    m=1+max((row[-1][0] for row in b if row),default=-1)
    at=transpose(a,len(b))
    plain=products(at,b)
    if orders is None:
        cost,p,q,x,y=choose(at,b,n,m)
    else:
        p,q=orders
        if p not in (0,1,2) or q not in (0,1,2):
            raise ValueError('difference orders must be 0, 1 or 2')
        x=change(at,n,p,delta)
        y=change(b,m,q,delta)
        cost=products(x,y)
    if stats is not None:
        stats.update(orders=(p,q),plain=plain,cost=cost)
    # Compute just one row of the doubly differenced product at a time.
    columns=defaultdict(list)
    for i,row in enumerate(transpose(x,n)):
        sums=defaultdict(int)
        for t,u in row:
            for j,v in y[t]:
                sums[j]+=u*v
        for j,v in sums.items():
            if v:
                columns[j].append((i,v))

    # Sparse vertical integration, then sparse horizontal integration.
    # Iterating in j order makes every row sorted without sorting its entries.
    result=[[] for i in a]
    order=(range(m) if m<=len(columns)*max(2,len(columns).bit_length())
           else sorted(columns))
    for j in order:
        if j not in columns:
            continue
        col=columns[j]
        for _ in range(p):
            col=integral(col,n)
        for i,v in col:
            result[i].append((j,v))
    return change(result,m,q,integral)
