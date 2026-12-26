"""Checks for both recognition and the surrounding recursive search."""
from collections import Counter
from random import Random

from ..check import verify
from ..sparse.clipped import nearest
from .solver import Guards, Guarded, guarded_sssp


def ladder(n):
    # x_i = i, y_i = n+i, u_i = 2*n+i.
    g = [[] for _ in range(3*n)]
    for i in range(n):
        g[i] = [(2*n+i, 0), (n+i, 1)]
        if i+1 < n:
            g[i].insert(0, (i+1, 3))
            g[n+i].append((i+1, 1))
            g[2*n+i].append((2*n+i+1, 0))
        else:
            g[n+i].append((2*n+i, 1))
            g[2*n+i].append((0, 100*n))
    return g


def test_machine(g, limit):
    machine = Guards(g, limit)
    dist = machine.dist
    tree = {}
    for x, row in enumerate(dist):
        tree[x, x] = (x,)
        for p in sorted(row, key=row.get):
            if x != p:
                prior = min(u for u in row for v, w in g[u] if v == p and
                            (row[u][0] + w, row[u][1]+1) == row[p])
                tree[x, p] = tree[x, prior] + (p,)
    steps = 0
    for (x, p), path in tree.items():
        for v, w in g[p]:
            result = machine.step[x, p][v]
            longest = (v, v)
            blocked = False
            for i in reversed(range(len(path))):
                start = path[i]
                row = dist[start]
                offer = (row[p][0]+w, row[p][1]+1, p)
                choices = [(row[u][0]+wt, row[u][1]+1, u)
                           for u in row for z, wt in g[u] if z == v]
                if start == v or (choices and min(choices) < offer):
                    blocked = True
                if tree.get((start, v)) == path[i:] + (v,):
                    longest = (start, v)
            assert result == (None if blocked else longest)
            steps += 1
    return steps


def omitted_example(k):
    # Remote dead-end chains poison both the forward and reverse lists.
    n = 4 + 4*k
    g = [[] for _ in range(n)]
    g[0] = [(1, 5), (2, 5), (4, 0)]
    g[1] = [(3, 2)]
    g[2] = [(3, 1)]
    for i in range(4, 4+2*k-1):
        g[i].append((i+1, 0))
    for i in range(4+2*k, n):
        g[i].append((i-1 if i > 4+2*k else 1, 0))
    return g


if __name__ == '__main__':
    rng = Random(17561)
    stats, steps = Counter(), 0
    for i in range(140):
        n = rng.randrange(3, 24)
        g = [[(v, rng.randrange(5)) for v in range(n) if u != v and rng.random() < .28]
             for u in range(n)]
        steps += test_machine(g, rng.randrange(2, 10))
    for i in range(140):
        n = rng.randrange(160, 560)
        g = [[((u+1) % n, rng.randrange(3))] +
             [(rng.randrange(n), rng.randrange(6)) for _ in range(rng.randrange(6))]
             for u in range(n)]
        k = rng.choice([2, 3, 4])
        verify(g, rng.randrange(n), (k, k, 3*k+1), stats, guarded_sssp)
    for k in (5, 7, 10):
        g = ladder(260)
        verify(g, 0, (k,k,3*k+1), stats, guarded_sssp)
        run = Guarded(g, Counter(), (k,k,3*k+1))
        run.d[0] = (0,0,0,-1)
        for x in range(1, 260-2*k):
            run.d = [(float('inf'),)] * len(g)
            for i in range(260):
                run.d[520+i] = (0, i+1, 520+i, 519+i)
            run.d[x] = (2*x,2*x,x,260+x-1)
            run.group([x], (2*x+4,))
        assert run.stats['exception'] == 0
        assert run.stats['blocked'] > 0
        print('Ladder small components', k, run.stats)
    print('Transition checks', steps)
    print('Full recursive comparisons', stats)
    k = 6
    g = omitted_example(k)
    run = Guarded(g, Counter(), (k,k,3*k+1))
    assert 1 not in run.guards.dist[0]
    run.d[4] = (0,1,4,9)
    run.d[0] = (1,1,0,9)
    run.group([0], (10,))
    assert run.stats['exception'] == 1
    print('Uncovered diamond detected')
