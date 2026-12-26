"""
Red-Black Tree

Binary search tree with colored nodes. The root is black, a red node has no red child,
and all paths from the root down to a missing child contain the same number of black
nodes. This keeps the height at 2 log2(n + 1) or less. Insertion and deletion repair the
rules by recoloring on the way up and by at most three rotations.

Time:       insert, delete, search O(log n)
Space:      O(n)
Code size:  101 lines
Difficulty: 5/5 (very hard) - three cases in the insertion fixup, four in the deletion
            fixup, nil sentinel whose parent link the deletion fixup relies on
"""


class Node:
    def __init__(self, key, parent, nil):
        self.key = key
        self.parent = parent
        self.child = [nil, nil]  # left, right; a list lets mirrored cases share code
        self.red = True


class RedBlackTree:
    def __init__(self):
        self.nil = Node(None, None, None)  # black leaf shared by the whole tree
        self.nil.red = False
        self.root = self.nil

    def __contains__(self, key) -> bool:
        return self._find(key) is not self.nil

    def insert(self, key) -> None:
        """Insert a key; an existing key is left unchanged."""
        parent, node = self.nil, self.root
        while node is not self.nil:
            if key == node.key:
                return
            # bool() because the truth values of numpy cannot be used as an index
            parent, node = node, node.child[bool(key > node.key)]
        node = Node(key, parent, self.nil)
        if parent is self.nil:
            self.root = node
        else:
            parent.child[bool(key > parent.key)] = node
        self._fix_insert(node)

    def delete(self, key) -> None:
        """Delete a key if it is present."""
        node = self._find(key)
        if node is self.nil:
            return
        if self.nil not in node.child:  # two children: move the inorder successor here
            successor = node.child[1]
            while successor.child[0] is not self.nil:
                successor = successor.child[0]
            node.key = successor.key
            node = successor
        child = node.child[1] if node.child[0] is self.nil else node.child[0]
        self._replace(node, child)
        if not node.red:
            self._fix_delete(child)

    def _find(self, key):
        node = self.root
        while node is not self.nil and node.key != key:
            node = node.child[bool(key > node.key)]
        return node

    def _fix_insert(self, node):
        """Node is red and its parent may be red as well."""
        while node.parent.red:
            parent = node.parent
            grandparent = parent.parent  # exists, because the root is black
            side = int(parent is grandparent.child[1])
            uncle = grandparent.child[1 - side]
            if uncle.red:  # recolor and continue two levels higher
                parent.red = uncle.red = False
                grandparent.red = True
                node = grandparent
                continue
            if node is parent.child[1 - side]:  # make an inner grandchild an outer one
                self._rotate(parent, side)
                parent = node
            parent.red = False
            grandparent.red = True
            self._rotate(grandparent, 1 - side)
            break
        self.root.red = False

    def _fix_delete(self, node):
        """Paths through node (possibly nil) have one black node too few."""
        while node is not self.root and not node.red:
            parent = node.parent
            side = int(node is parent.child[1])
            sibling = parent.child[1 - side]
            if sibling.red:  # rotate to get a black sibling
                sibling.red = False
                parent.red = True
                self._rotate(parent, side)
                sibling = parent.child[1 - side]
            inner, outer = sibling.child[side], sibling.child[1 - side]
            if not inner.red and not outer.red:  # the deficit moves up to the parent
                sibling.red = True
                node = parent
                continue
            if not outer.red:  # rotate to get a red outer nephew
                inner.red = False
                sibling.red = True
                self._rotate(sibling, 1 - side)
                sibling, outer = inner, sibling
            sibling.red = parent.red
            parent.red = outer.red = False
            self._rotate(parent, side)
            return
        node.red = False

    def _rotate(self, node, side):
        """Move node down to the given side; its other child takes its place."""
        child = node.child[1 - side]
        node.child[1 - side] = child.child[side]
        child.child[side].parent = node
        self._replace(node, child)
        child.child[side] = node
        node.parent = child

    def _replace(self, old, new):
        """Hang new (possibly nil) below the parent of old."""
        new.parent = old.parent
        if old is self.root:
            self.root = new
        else:
            old.parent.child[old is old.parent.child[1]] = new


if __name__ == "__main__":
    tree = RedBlackTree()
    for key in range(1, 9):
        tree.insert(key)
    assert tree.root.key == 4 and not tree.root.red
    tree.delete(4)
    assert 4 not in tree and 5 in tree
