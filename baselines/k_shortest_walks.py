"""
K Shortest Walks

Lengths of the k shortest walks from source to target in a graph with non-negative
edge weights; vertices and edges may repeat. Dijkstra's algorithm with a counter per
vertex instead of a distance: the i-th time a vertex leaves the heap gives its i-th
shortest walk, and after k times the vertex is ignored.

Time:       O(V + k E log(k E))
Space:      O(V + k E)
Code size:  18 lines
Difficulty: 2/5 (easy) - count the vertex when it is popped, not when it is pushed, and
            skip it after k times
"""

import heapq


def k_shortest_walks(
    graph: list[list[tuple[int, int]]], source: int, target: int, k: int
) -> list[int]:
    """Return the lengths in ascending order, fewer than k if there are fewer walks.

    Walks of equal length are listed separately; parallel edges give different walks.
    """
    popped = [0] * len(graph)
    lengths = []
    heap = [(0, source)]
    while heap and len(lengths) < k:
        d, u = heapq.heappop(heap)
        if popped[u] == k:
            continue
        popped[u] += 1
        if u == target:
            lengths.append(d)
        for v, weight in graph[u]:
            if popped[v] < k:
                heapq.heappush(heap, (d + weight, v))
    return lengths


if __name__ == "__main__":
    graph = [[(1, 1), (2, 3)], [(0, 1), (2, 2)], [], []]
    assert k_shortest_walks(graph, 0, 2, 5) == [3, 3, 5, 5, 7]
    assert k_shortest_walks(graph, 2, 2, 5) == [0]
    assert k_shortest_walks(graph, 0, 3, 5) == []
