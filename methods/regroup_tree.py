"""
Leaf-oriented 2-3 tree with local regrouping.

Store distinct keys in the leaves. Each update descends one path. On the way
back, regroup the children of all siblings under two- or three-child parents.
Only the top level can grow or shrink. Keys must support < and == with a
consistent total order.

Time:       insert, delete, search O(log n) worst case
Space:      O(n) stored, O(log n) temporary space during an update
Code size:  53 lines excluding the checks and test driver
"""

class Node:
    """A leaf has no children; an inner node has two or three."""

    def __init__(self, largest, children):
        self.largest = largest  # largest key in the subtree; in a leaf, its key
        self.children = children


class RegroupTree:
    def __init__(self):
        self.top = []  # children of an imaginary root

    def __contains__(self, key) -> bool:
        nodes = self.top
        while nodes:
            node = choose(nodes, key)
            if node.largest == key:
                return True
            nodes = node.children
        return False

    def insert(self, key) -> None:
        """Insert a key; an existing key is left unchanged."""
        if key not in self:
            self._update(key, [Node(key, [])])

    def delete(self, key) -> None:
        """Delete a key if it is present."""
        if key in self:
            self._update(key, [])

    def _update(self, key, new_leaves):
        self.top = replace(self.top, key, new_leaves)
        if len(self.top) > 3:  # the tree grows by one level
            self.top = group(self.top)
        if len(self.top) == 1 and self.top[0].children:  # it shrinks by one level
            self.top = self.top[0].children


def choose(nodes, key):
    """Return the only node whose subtree may contain the key."""
    for node in nodes:
        if not node.largest < key:
            return node
    return nodes[-1]


def replace(nodes, key, new_leaves):
    """Return the nodes that take the place of these siblings."""
    if not nodes or not nodes[0].children:  # empty tree or leaves
        smaller = [leaf for leaf in nodes if leaf.largest < key]
        greater = [leaf for leaf in nodes if leaf.largest > key]
        return smaller + new_leaves + greater
    chosen = choose(nodes, key)
    grandchildren = []
    for node in nodes:
        if node is chosen:
            grandchildren += replace(node.children, key, new_leaves)
        else:
            grandchildren += node.children
    return group(grandchildren)


def group(nodes):
    """Put the nodes under new parents: two each, the last takes two or three."""
    parents = []
    while len(nodes) > 3:
        pair = nodes[:2]
        parents.append(Node(pair[-1].largest, pair))
        nodes = nodes[2:]
    parents.append(Node(nodes[-1].largest, nodes))
    return parents


def check(tree, expected):
    level = tree.top
    assert len(level) <= 3
    if level and level[0].children:
        assert len(level) >= 2
    while level and level[0].children:
        for node in level:
            assert len(node.children) in (2, 3)
            assert node.largest == node.children[-1].largest
        level = [child for node in level for child in node.children]
    assert not any(leaf.children for leaf in level)
    assert [leaf.largest for leaf in level] == sorted(expected)


if __name__ == "__main__":
    import random

    for seed in range(200):
        rng = random.Random(seed)
        span = rng.choice([4, 10, 30, 300])
        tree, expected = RegroupTree(), set()
        for _ in range(600):
            key = rng.randrange(span)
            if rng.random() < 0.5:
                tree.insert(key)
                expected.add(key)
            else:
                tree.delete(key)
                expected.discard(key)
            check(tree, expected)
            assert (key in tree) == (key in expected)
    print("OK")
