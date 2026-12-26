"""Local checks for clipped trees. The list oracle uses ordinary Dijkstra.

This exercises forest search inside synthetic legal intervals, not worklists,
asymptotic preprocessing, or an implementation of the full SSSP recursion.
"""

from collections import Counter
from heapq import heappop, heappush
from random import Random


def key(path):
    length, hops, rev = path
    return length, hops, rev[0], rev[1] if hops else -1


def extend(path, dest, weight):
    length, hops, rev = path
    return length + weight, hops + 1, (dest,) + rev


def local_tree(graph, x):
    heap = [(0, 0, (x,))]
    paths = {}
    while heap:
        route = heappop(heap)
        u = route[2][0]
        if u in paths:
            continue
        paths[u] = route
        for v, w in graph[u].items():
            heappush(heap, extend(route, v, w))
    return paths


def trial(graph, trees, rng, p, lo, hi, counts):
    exact = trees[0]
    order = list(exact)
    a = key(exact[order[lo]])
    b = key(exact[order[hi]]) if hi < len(order) else (float("inf"),)
    target = set(order[lo:hi])
    labels = {v: exact[v] for v in order[:lo]}
    sources = set()
    for v in target:
        path = exact[v][2]
        if len(path) == 1 or path[1] not in target:
            labels[v] = exact[v]
            sources.add(v)
    # Add optional legal relaxations. Some extra sources can be incomplete.
    for _ in range(3 * len(graph)):
        u = rng.choice(list(labels))
        if not graph[u]:
            continue
        v = rng.choice(list(graph[u]))
        offer = extend(labels[u], v, graph[u][v])
        if v not in labels or offer <= labels[v]:
            labels[v] = offer
            if v in target and key(offer) < b and rng.randrange(2):
                sources.add(v)

    roots = list(sources)
    rng.shuffle(roots)
    forest, small, outputs, singleton = set(), set(), set(), set()
    counts["calls"] += 1
    for x in roots:
        if x in forest:
            continue
        counts["roots"] += 1
        wx = labels[x]
        counts["incomplete"] += int(wx != exact[x])
        local = trees[x]
        near = list(local)[:2 * p]
        children = {v: [] for v in near}
        for v in near[1:]:
            children[local[v][2][1]].append(v)
        closed = all(w in children for v in near for w in graph[v])
        retained, accepted = {x}, {x}
        stack = [(x, wx, True)]
        stopped = False
        while stack and not stopped:
            u, wu, active = stack.pop()
            for v in children[u]:
                wv = extend(wu, v, graph[u][v])
                if key(wv) >= b or (v in labels and key(labels[v]) < a):
                    counts["clipped"] += 1
                    continue
                assert a <= key(exact[v]) < b
                retained.add(v)
                take = active and (v not in labels or key(wv) <= key(labels[v]))
                if take:
                    assert v not in labels or wv <= labels[v]
                    labels[v] = wv
                    accepted.add(v)
                elif not active:
                    counts["below rejection"] += 1
                if v in forest or len(retained) == p:
                    counts["contact" if v in forest else "size"] += 1
                    stopped = True
                    break
                stack.append((v, wv, take))
        if stopped:
            forest.update(retained)
            continue
        last = near[-1]
        length, hops, rev = local[last]
        last_key = key((wx[0] + length, wx[1] + hops, rev[:-1] + wx[2]))
        if closed or last_key >= b:
            counts["small"] += 1
            small.add(x)
            outputs.update(accepted)
            if wx == exact[x]:
                for v in target:
                    if x in exact[v][2]:
                        assert v in accepted and labels[v] == exact[v]
        else:
            counts["singleton"] += 1
            singleton.add(x)
            protected = sum(
                all(key(exact[u]) >= key(exact[x]) for u in local[v][2])
                for v in near
            )
            assert protected < p
    pivots = sources - small
    assert pivots <= forest | singleton
    assert outputs <= target
    for v in target:
        ancestors = pivots.intersection(exact[v][2])
        if ancestors:
            assert any(labels[x] == exact[x] for x in ancestors)
        else:
            assert v in outputs and labels[v] == exact[v]


def main():
    rng = Random(1234)
    counts = Counter()
    for _ in range(350):
        n = rng.randrange(7, 23)
        graph = [{} for _ in range(n)]
        for u in range(n):
            for _ in range(rng.randrange(1, 5)):
                v = rng.randrange(n)
                if v != u:
                    graph[u][v] = rng.randrange(4)
            if u + 1 < n:
                graph[u][u + 1] = rng.randrange(3)
        trees = [local_tree(graph, u) for u in range(n)]
        for _ in range(45):
            lo = rng.randrange(n)
            hi = rng.randrange(lo + 1, n + 1)
            trial(graph, trees, rng, rng.randrange(2, 7), lo, hi, counts)
    # Two chains show that list exhaustion alone is unsafe.
    h = 35
    graph = [{} for _ in range(2 * h + 1)]
    graph[0] = {1: 0, h + 1: 1}
    for i in range(h):
        graph[h + 1 + i][1 + i] = 0
        if i + 1 < h:
            graph[1 + i][2 + i] = 0
            graph[h + 1 + i][h + 2 + i] = 1
    trees = [local_tree(graph, u) for u in range(len(graph))]
    p = 5
    x = h + 1
    assert x in trees[0][x + 1][2]
    assert x + 1 not in list(trees[x])[:2 * p]
    trial(graph, trees, rng, p, x, len(graph), counts)
    for name in ("contact", "size", "singleton", "small", "below rejection"):
        assert counts[name]
    print(dict(counts))


if __name__ == "__main__":
    main()
