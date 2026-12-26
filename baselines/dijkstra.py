"""
Dijkstra's Algorithm (Binary Heap)

Single-source shortest paths in a graph with non-negative edge weights.
Repeatedly takes the closest vertex whose distance is not final yet and relaxes
its outgoing edges. Outdated heap entries are skipped when popped.

Time:       O((V + E) log V)
Space:      O(V + E)
Code size:  27 lines
Difficulty: 2/5 (easy) - skip stale heap entries; wrong with negative weights
"""

import heapq
import math


def dijkstra(
    graph: list[list[tuple[int, int]]], source: int
) -> tuple[list[float], list[int]]:
    """Return (distance, parent); unreachable vertices have distance inf, parent -1."""
    distance = [math.inf] * len(graph)
    parent = [-1] * len(graph)
    distance[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > distance[u]:  # stale entry: u is already final with a smaller distance
            continue
        for v, weight in graph[u]:
            candidate = d + weight
            if candidate < distance[v]:
                distance[v] = candidate
                parent[v] = u
                heapq.heappush(heap, (candidate, v))
    return distance, parent


def restore_path(parent: list[int], source: int, target: int) -> list[int]:
    """Return the vertices of a shortest path, or [] if target is unreachable."""
    path = [target]
    while path[-1] != source:
        if parent[path[-1]] == -1:
            return []
        path.append(parent[path[-1]])
    return path[::-1]


if __name__ == "__main__":
    graph = [[(1, 4), (2, 1)], [], [(1, 2)], []]
    distance, parent = dijkstra(graph, 0)
    assert distance == [0, 3, 1, math.inf]
    assert restore_path(parent, 0, 1) == [0, 2, 1]
    assert restore_path(parent, 0, 3) == []
