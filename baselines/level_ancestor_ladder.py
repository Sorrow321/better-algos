"""
Level Ancestor (Ladders and Jump Pointers)

K-th ancestor of a vertex in constant time. The tree is cut into long paths: every
vertex continues to its child of greatest height. The ladder of a path with h vertices
is the path and the h vertices above it. A query first jumps the largest power of two
2^j <= k. The vertex reached has at least height 2^j, so its ladder holds the answer.

Time:       build O(n log n), k-th ancestor O(1)
Space:      O(n log n)
Code size:  41 lines
Difficulty: 4/5 (hard) - long paths by height and not by size, ladders of twice their
            length that may end above the root, the jump before the ladder
"""


class LevelAncestor:
    def __init__(self, tree: list[list[int]], root: int = 0):
        n = len(tree)
        # Index -1 reads the extra last entry, so everything above the root is -1.
        parent = [-1] * (n + 1)
        self.depth = [0] * n
        order = [root]
        for u in order:  # also visits the vertices appended inside the loop
            for v in tree[u]:
                if v != parent[u]:
                    parent[v] = u
                    self.depth[v] = self.depth[u] + 1
                    order.append(v)

        self.height = [0] * n  # edges on the longest way down to a leaf
        long_child = [-1] * (n + 1)
        for u in reversed(order[1:]):
            p = parent[u]
            if self.height[u] + 1 > self.height[p]:
                self.height[p] = self.height[u] + 1
                long_child[p] = u

        self.ladder = [None] * n  # from a leaf upwards, shared by a whole long path
        for leaf in range(n):
            if self.height[leaf] == 0:
                ladder = [leaf]
                while long_child[parent[ladder[-1]]] == ladder[-1]:
                    ladder.append(parent[ladder[-1]])
                for u in ladder:
                    self.ladder[u] = ladder  # u has the index height[u]
                for _ in range(len(ladder)):
                    ladder.append(parent[ladder[-1]])

        self.up = [parent]  # up[j][v]: ancestor 2^j levels above v
        for _ in range(max(self.depth).bit_length() - 1):
            row = self.up[-1]
            self.up.append([row[v] for v in row])

    def kth_ancestor(self, v: int, k: int) -> int:
        """Return the vertex k levels above v, -1 if there is none."""
        if k > self.depth[v]:
            return -1
        if k == 0:
            return v
        j = k.bit_length() - 1
        v = self.up[j][v]
        return self.ladder[v][self.height[v] + k - (1 << j)]


if __name__ == "__main__":
    tree = LevelAncestor([[1, 2], [0, 3, 4], [0], [1, 5], [1], [3]])
    assert [tree.kth_ancestor(5, k) for k in range(5)] == [5, 3, 1, 0, -1]
    assert tree.kth_ancestor(4, 2) == 0
