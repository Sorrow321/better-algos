"""Deterministic cross-checks for the selected Python implementations.

Run with python -B verify.py from the repository root. No installed packages
or parent checkout required. This is a regression suite, not a benchmark.
"""
from collections import Counter
from itertools import product
from math import inf
from random import Random

from baselines import (burst_balloons, edit_distance, k_shortest_walks,
                       k_smallest_pair_sums, level_ancestor_ladder,
                       matrix_chain_multiplication, maximum_sum_rectangle,
                       range_mex, red_black_tree, row_mask_dp, segment_tree_beats,
                       sparse_matrix_multiplication as sparse, strange_printer,
                       strassen as original_strassen)
from methods import (aligned, beats, dense, differences, frequencies,
                     frontier, level_ancestor, marked, packed, printer, ranges,
                     ranked, regroup_tree, strassen, tile_mex, triangles, turns)


def kings():
    cases = 0
    for h in range(1, 10):
        for w in range(1, min(7, h + 1)):
            cap = ((h+1)//2) * ((w+1)//2)
            answers = packed.coefficients(h, w, cap+1)
            assert answers == packed.coefficients(w, h, cap+1)
            for k in range(cap+2):
                expected = row_mask_dp.count_king_placements(h, w, k)
                assert answers[k] == expected, (h, w, k)
                if 0 <= cap-k <= 2:
                    assert dense.count(h, w, k) == expected, (h, w, k)
                cases += 1
    assert packed.count(8, 8, 8) == 119_138_166
    assert dense.odd(101, 103, 1) == 101*103*102
    print(f"Kings: {cases} coefficients, small deficits and two spot checks")


def trees(rng):
    thresholds = distances = ancestors = 0
    for n in (1, 2, 5, 19, 64, 201):
        for _ in range(6):
            tree = [[] for _ in range(n)]
            parent = [-1] + [rng.randrange(v) for v in range(1, n)]
            for v in range(1, n):
                tree[v].append(parent[v])
                tree[parent[v]].append(v)
            colors = [rng.randrange(min(n, 7)) for _ in tree]
            freq = [Counter([color]) for color in colors]
            for v in reversed(range(1, n)):
                freq[parent[v]].update(freq[v])
            queries = [(v, k) for v in range(n) for k in (1, 2, 3, 7, n+1)]
            counts = [sum(c >= k for c in freq[v].values()) for v, k in queries]
            assert frequencies.at_least(tree, colors, queries) == counts
            thresholds += len(queries)

            original = level_ancestor_ladder.LevelAncestor(tree)
            compact = level_ancestor.LevelAncestor(tree)
            for v in range(n):
                u = v
                for k in range(n+1):
                    assert compact.kth_ancestor(v, k) == original.kth_ancestor(v, k) == u
                    ancestors += 1
                    if u == -1:
                        break
                    u = parent[u]

            sites = list(range(0, n, 2))
            clients = list(range(1, n, 2)) or [0]
            index = marked.CentroidTree(tree, sites=sites, clients=clients)
            dist = [inf]*n
            for step in range(40):
                v = rng.choice(sites) if step < 36 else rng.randrange(n)
                index.mark(v)
                dist[v] = 0
                todo = [v]
                for u in todo:
                    for x in tree[u]:
                        if dist[x] > dist[u]+1:
                            dist[x] = dist[u]+1
                            todo.append(x)
                for x in clients if step < 36 else range(n):
                    assert index.query(x) == dist[x]
                    distances += 1
    print(f"Trees: {thresholds} threshold, {distances} distance and {ancestors} ancestor queries")


def graphs(rng):
    for _ in range(180):
        n = rng.randint(1, 18)
        start, target = rng.randrange(n), rng.randrange(n)
        index = ranges.RangeEdgeGraph(n)
        graph = [[] for _ in range(n)]
        edges = []
        for _ in range(rng.randrange(28)):
            l, r = sorted(rng.sample(range(n+1), 2))
            a, b = sorted(rng.sample(range(n+1), 2))
            cost = rng.randrange(9)
            index.add_range_to_range(l, r, a, b, cost)
            edges.extend((u, v, cost) for u in range(l, r) for v in range(a, b))
            graph[l].append((a, cost))
        dist = [inf]*n
        dist[start] = 0
        for _ in range(n-1):
            changed = False
            for u, v, cost in edges:
                if dist[u]+cost < dist[v]:
                    dist[v] = dist[u]+cost
                    changed = True
            if not changed:
                break
        assert index.shortest_paths(start) == dist
        args = graph, start, target, 15
        assert ranked.k_shortest_walks(*args) == k_shortest_walks.k_shortest_walks(*args)
    print("Graphs: 180 interval graphs and 180 ordered walk lists")


def sequence_checks(rng):
    cases = 0
    for n in range(7):
        for word in product("abc", repeat=n):
            s = "".join(word)
            assert printer.strange_printer(s) == strange_printer.strange_printer(s)
            cases += 1
    for _ in range(200):
        a = "".join(rng.choices("abcde", k=rng.randrange(45)))
        b = a[:9] + "".join(rng.choices("abcde", k=rng.randrange(17))) + a[17:]
        d = edit_distance.edit_distance(a, b)
        assert aligned.edit_distance(a, b, q=3) == aligned.hybrid_distance(a, b, q=3) == d
        assert len(aligned.edit_operations(a, b, q=3)) == d

        nums = [rng.randint(-2, 4) for _ in range(rng.randint(1, 7))]
        nums = [x for x in nums for _ in range(rng.randint(1, 5))]
        assert triangles.burst_balloons(nums) == burst_balloons.burst_balloons(nums)
        dims = [1]+[abs(x)+1 for x in nums]
        cost, plan = triangles.matrix_chain_multiplication(dims, adaptive=False)
        assert cost == matrix_chain_multiplication.matrix_chain_multiplication(dims)[0]

        def replay(node):
            if isinstance(node, int):
                return node, node+1, 0
            i, j, x = replay(node[0])
            mid, end, y = replay(node[1])
            assert j == mid
            return i, end, x+y+dims[i]*dims[j]*dims[end]

        assert replay(plan) == (0, len(nums), cost)
    print(f"Sequences: {cases} printer strings, 200 alignments, 200 balloon scores and 200 plans")


def matrices(rng):
    for _ in range(120):
        n, m, w = [rng.randint(1, 9) for _ in range(3)]
        a = [[rng.randint(-6, 5) for _ in range(m)] for _ in range(n)]
        b = [[rng.randint(-4, 4) for _ in range(w)] for _ in range(m)]
        val, i, j, h, k = turns.maximum_sum_rectangle(a)
        assert 0 <= i < h <= n and 0 <= j < k <= m
        assert val == sum(sum(row[j:k]) for row in a[i:h])
        assert val == maximum_sum_rectangle.maximum_sum_rectangle(a)[0]
        assert val == turns.maximum_sum_rectangle(a, dual=False, fallback=False)[0]
        arrays = [sparse.sparse_vector(row) for row in a], [sparse.sparse_vector(row) for row in b]
        expected = sparse.sparse_matrix_multiplication(*arrays)
        for orders in [None, *product(range(3), repeat=2)]:
            assert differences.sparse_matrix_multiplication(*arrays, orders=orders) == expected
        assert strassen.strassen(a, b, cutoff=2) == original_strassen.strassen(a, b)
    print("Matrices: 120 rectangles, 1,200 sparse products and 120 recursive products")


def queries(rng):
    total = 0
    for _ in range(120):
        n = rng.randint(1, 48)
        arr = [rng.randrange(8) for _ in range(n)]
        queries = [tuple(sorted(rng.choices(range(n+1), k=2))) for _ in range(60)]
        expected = range_mex.range_mex(arr, queries)
        index = tile_mex.TileIndex(arr, cap=n)
        assert [index.query(l, r) for l, r in queries] == expected
        assert tile_mex.range_mex(arr, queries, cap=0) == expected
        total += len(queries)
        a = sorted(arr)
        b = sorted(rng.choices(range(-12, 20), k=n+3))
        k = rng.randrange(1, n*(n+3)+1)
        stats = {}
        pairs = frontier.k_smallest_pair_sums(a, b, k, stats=stats)
        assert pairs == k_smallest_pair_sums.k_smallest_pair_sums(a, b, k)
        assert k <= stats["candidates"] <= (81*k+63)//64
    print(f"Queries: {total} MEX answers with index and fallback, 120 pair lists and caps")


def updates(rng):
    rb, grouped, expected = red_black_tree.RedBlackTree(), regroup_tree.RegroupTree(), set()
    arr = [rng.randrange(300) for _ in range(81)]
    before, after = segment_tree_beats.SegmentTreeBeats(arr[:]), beats.SegmentTreeBeats(arr[:])
    for _ in range(1500):
        key = rng.randrange(90)
        if rng.randrange(2):
            rb.insert(key)
            grouped.insert(key)
            expected.add(key)
        else:
            rb.delete(key)
            grouped.delete(key)
            expected.discard(key)
        regroup_tree.check(grouped, expected)
        assert (key in rb) == (key in grouped) == (key in expected)
        l, r = sorted(rng.sample(range(len(arr)+1), 2))
        x = rng.randrange(-20, 250)
        before.range_chmin(l, r, x)
        after.range_chmin(l, r, x)
        arr[l:r] = [min(x, y) for y in arr[l:r]]
        a, b = sorted(rng.sample(range(len(arr)+1), 2))
        assert before.query(a, b) == after.query(a, b) == (sum(arr[a:b]), max(arr[a:b]))
    print("Updates: 1,500 ordered-set operations and 1,500 range caps with queries")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions by removing -O")
    rng = Random(281571)
    kings()
    trees(rng)
    graphs(rng)
    sequence_checks(rng)
    matrices(rng)
    queries(rng)
    updates(rng)
    print("All Python comparisons passed.")
