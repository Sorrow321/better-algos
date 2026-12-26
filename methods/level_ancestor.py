class LevelAncestor:
    """Store the last 3*lowbit(t) stack entries at time t of the Euler tour."""
    def __init__(self, tree, root=0):
        self.entry = [0] * len(tree)
        self.depth = [0] * len(tree)
        self.tail = [[]]  # one-based Euler time
        path, stack = [], [root]
        while stack:
            u = stack.pop()
            i = len(self.tail)
            if u >= 0:
                self.entry[u] = i
                self.depth[u] = len(path)
                parent = path[-1] if path else -1
                stack.append(~u)
                stack.extend(v for v in tree[u] if v != parent)
                path.append(u)
            else:
                path.pop()
            self.tail.append(path[-3*(i & -i):])

    def kth_ancestor(self, v, k):
        if k > self.depth[v]:
            return -1
        if not k:
            return v
        block = 1 << (k.bit_length()-1)
        path = self.tail[self.entry[v] // block * block]
        target = self.depth[v] - k
        return path[target - self.depth[path[-1]] - 1]
