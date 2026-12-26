"""
Centroid Tree (Online Queries)

Marks vertices of a tree and finds the distance to the nearest marked vertex. The
centroid of a part becomes the parent of the centroids of the smaller parts left after
its removal. This tree has depth O(log n), and the path between any two vertices passes
through one of their common ancestors in it, so updates and queries only walk upwards.

Time:       build O(n log n), mark and query O(log n)
Space:      O(n log n)
Code size:  45 lines
Difficulty: 3/5 (medium) - subtree sizes are computed again for every part; each vertex
            keeps its distances to all centroids above it
"""

import math


class CentroidTree:
    def __init__(self, tree: list[list[int]]):
        n = len(tree)
        self.parent = [-1] * n  # in the centroid tree
        self.distances = [[] for _ in range(n)]  # to the centroids above, topmost first
        self.nearest = [math.inf] * n  # to the closest marked vertex of the own part
        removed = [False] * n
        size = [0] * n

        def find_centroid(start):
            order = [(start, -1)]
            for u, parent in order:  # also visits the pairs appended inside the loop
                size[u] = 1
                for v in tree[u]:
                    if v != parent and not removed[v]:
                        order.append((v, u))
            for u, parent in reversed(order):
                if 2 * size[u] >= len(order):  # lowest subtree with half of the part
                    return u
                size[parent] += size[u]

        stack = [(0, -1)]  # (any vertex of a part, centroid above the part)
        while stack:
            start, above = stack.pop()
            centroid = find_centroid(start)
            self.parent[centroid] = above
            queue = [(centroid, -1, 0)]
            for u, parent, distance in queue:
                self.distances[u].append(distance)
                for v in tree[u]:
                    if v != parent and not removed[v]:
                        queue.append((v, u, distance + 1))
            removed[centroid] = True
            stack.extend((v, centroid) for v in tree[centroid] if not removed[v])

    def mark(self, v: int) -> None:
        centroid = v
        for distance in reversed(self.distances[v]):
            self.nearest[centroid] = min(self.nearest[centroid], distance)
            centroid = self.parent[centroid]

    def distance_to_marked(self, v: int) -> float:
        """Return the distance to the nearest marked vertex, inf if none is marked."""
        best = math.inf
        centroid = v
        for distance in reversed(self.distances[v]):
            best = min(best, self.nearest[centroid] + distance)
            centroid = self.parent[centroid]
        return best


if __name__ == "__main__":
    tree = CentroidTree([[1], [0, 2], [1, 3], [2, 4], [3]])
    assert tree.distance_to_marked(0) == math.inf
    tree.mark(4)
    assert [tree.distance_to_marked(v) for v in range(5)] == [4, 3, 2, 1, 0]
    tree.mark(1)
    assert [tree.distance_to_marked(v) for v in range(5)] == [1, 0, 1, 1, 0]
