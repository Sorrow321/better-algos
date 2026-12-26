"""
Shortest Paths With Range Edges

Shortest paths when one edge may lead from a vertex to a whole range of vertices or
from a whole range to one vertex; weights are not negative. Two segment trees over the
vertices share their leaves, with edges of weight 0 down in the first tree and up in
the second one. A range edge is attached to the O(log n) nodes that make up its range,
then Dijkstra's algorithm runs on the trees.

Time:       build O(n), add an edge O(log n), shortest paths O((n + q log n) log n),
            q = number of range edges
Space:      O(n + q log n)
Code size:  43 lines
Difficulty: 3/5 (medium) - numbering with shared leaves; edges into a range use the tree
            directed downwards, edges out of a range the tree directed upwards
"""

import heapq
import math


class RangeEdgeGraph:
    """Bottom-up segment trees: vertex v is leaf n + v, node i has children 2i, 2i + 1.

    Inner node i has number i in the downward tree and 2n + i in the upward tree.
    """

    def __init__(self, n: int):
        self.n = n
        self.graph = [[] for _ in range(3 * n)]
        for i in range(1, n):
            for child in (2 * i, 2 * i + 1):
                self.graph[i].append((child, 0))
                self.graph[self._upward(child)].append((self._upward(i), 0))

    def add_edge_to_range(self, u: int, left: int, right: int, weight: int) -> None:
        """Add an edge from u to every vertex of [left, right)."""
        for node in self._cover(left, right):
            self.graph[self.n + u].append((node, weight))

    def add_edge_from_range(self, left: int, right: int, v: int, weight: int) -> None:
        """Add an edge from every vertex of [left, right) to v."""
        for node in self._cover(left, right):
            self.graph[self._upward(node)].append((self.n + v, weight))

    def shortest_paths(self, source: int) -> list[float]:
        """Return the distances from source to all vertices, inf if unreachable."""
        distance = [math.inf] * len(self.graph)
        distance[self.n + source] = 0
        heap = [(0, self.n + source)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > distance[u]:
                continue
            for v, weight in self.graph[u]:
                if d + weight < distance[v]:
                    distance[v] = d + weight
                    heapq.heappush(heap, (d + weight, v))
        return distance[self.n : 2 * self.n]

    def _upward(self, node):
        return node if node >= self.n else 2 * self.n + node

    def _cover(self, left, right):
        """Yield the nodes of the segment tree whose leaves make up [left, right)."""
        left += self.n
        right += self.n
        while left < right:
            if left & 1:
                yield left
                left += 1
            if right & 1:
                right -= 1
                yield right
            left >>= 1
            right >>= 1


if __name__ == "__main__":
    graph = RangeEdgeGraph(6)
    graph.add_edge_to_range(0, 2, 5, 4)
    graph.add_edge_from_range(3, 6, 1, 2)
    graph.add_edge_to_range(1, 2, 3, 1)  # a single edge is a range of length 1
    assert graph.shortest_paths(0) == [0, 6, 4, 4, 4, math.inf]
    assert graph.shortest_paths(5) == [math.inf, 2, 3, math.inf, math.inf, 0]
