"""
Fibonacci Heap

Heap as a loose collection of trees. A push adds a root, and a node whose key drops
below its parent's key is cut off and becomes a root as well. Only the next pop cleans
up: it links roots of equal degree until all degrees differ. A node that loses a second
child is cut off, too (cascading cut), which keeps the degrees logarithmic.

Time:       push O(1), decrease key O(1) amortized, pop O(log n) amortized,
            decrease key and pop O(n) worst case
Space:      O(n)
Code size:  48 lines
Difficulty: 4/5 (hard) - consolidation by degree; marks and cascading cuts; parent links
            and marks have to be cleared whenever a node becomes a root
"""


class Node:
    def __init__(self, key):
        self.key = key
        self.parent = None
        self.children = set()
        self.marked = False  # not a root and has already lost a child


class FibonacciHeap:
    def __init__(self):
        self.roots = []
        self.smallest = None

    def push(self, key) -> Node:
        """Insert a key and return its node, which is needed for decrease_key."""
        node = Node(key)
        self.roots.append(node)
        if self.smallest is None or key < self.smallest.key:
            self.smallest = node
        return node

    def pop(self):
        """Remove and return the smallest key."""
        top = self.smallest
        self.roots.remove(top)
        by_degree = {}  # consolidated trees, their degrees are distinct
        for tree in [*self.roots, *top.children]:
            tree.parent, tree.marked = None, False
            while len(tree.children) in by_degree:
                other = by_degree.pop(len(tree.children))
                if other.key < tree.key:
                    tree, other = other, tree
                tree.children.add(other)
                other.parent = tree
            by_degree[len(tree.children)] = tree
        self.roots = list(by_degree.values())
        self.smallest = min(self.roots, key=lambda root: root.key, default=None)
        return top.key

    def decrease_key(self, node: Node, key) -> None:
        """Lower the key of a node in this heap."""
        node.key = key
        if key < self.smallest.key:
            self.smallest = node
        parent = node.parent
        if parent and key < parent.key:
            self._cut(node)
            while parent.marked:
                grandparent = parent.parent
                self._cut(parent)
                parent = grandparent
            parent.marked = parent.parent is not None  # roots are never marked

    def _cut(self, node: Node) -> None:
        node.parent.children.remove(node)
        node.parent, node.marked = None, False
        self.roots.append(node)


if __name__ == "__main__":
    heap = FibonacciHeap()
    nodes = [heap.push(x) for x in [5, 1, 4, 8, 9]]
    assert heap.pop() == 1
    heap.decrease_key(nodes[4], 2)
    heap.decrease_key(nodes[3], 3)
    assert [heap.pop() for _ in range(4)] == [2, 3, 4, 5]
