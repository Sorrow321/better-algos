"""
DSU on Tree (Sack)

Most frequent color in every subtree of a rooted tree. A vertex takes over the counters
of its heavy child, the child with the largest subtree, and adds itself and the subtrees
of its other children. So one table of counters serves a whole heavy path from its leaf
upwards, and a vertex is counted at most log2(n) + 1 times. Fits every statistic that
can be updated when a single vertex is added.

Time:       O(n log n)
Space:      O(n)
Code size:  39 lines
Difficulty: 3/5 (medium) - only the light subtrees are added again, two parts of the
            preorder around the heavy child; every heavy path needs empty counters
"""

from collections import defaultdict


def most_frequent_colors(
    tree: list[list[int]], colors: list[int], root: int = 0
) -> list[int]:
    """Return the most frequent color of every subtree, the smallest one in a tie."""
    n = len(tree)
    parent = [-1] * n
    enter = [0] * n
    order = []  # preorder: the subtree of v is order[enter[v] : enter[v] + size[v]]
    stack = [root]
    while stack:
        u = stack.pop()
        enter[u] = len(order)
        order.append(u)
        for v in tree[u]:
            if v != parent[u]:
                parent[v] = u
                stack.append(v)

    size = [1] * n
    heavy = [-1] * n  # child with the largest subtree
    for u in reversed(order[1:]):
        p = parent[u]
        size[p] += size[u]
        if heavy[p] == -1 or size[u] > size[heavy[p]]:
            heavy[p] = u

    answer = colors[:]  # correct for the leaves
    for leaf in range(n):
        if size[leaf] > 1:
            continue
        count = defaultdict(int, {colors[leaf]: 1})
        best = (-1, colors[leaf])  # (-count, color), the minimum is the best color
        below, u = leaf, parent[leaf]
        while u != -1 and heavy[u] == below:
            # the subtree of below is counted already, add the rest of the subtree of u
            start, end = enter[below], enter[below] + size[below]
            for v in order[enter[u] : start] + order[end : enter[u] + size[u]]:
                count[colors[v]] += 1
                best = min(best, (-count[colors[v]], colors[v]))
            answer[u] = best[1]
            below, u = u, parent[u]
    return answer


if __name__ == "__main__":
    tree = [[1, 2], [0, 3, 4], [0], [1], [1]]
    assert most_frequent_colors(tree, [7, 5, 7, 5, 9]) == [5, 5, 7, 5, 9]
