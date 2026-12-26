from math import inf
from operator import add
from .fibonacci_heap import FibonacciHeap


def scan(graph, d, extend=add, blocked=(), banned=()):
    heap = FibonacciHeap()
    p = [-1] * len(d)
    order = []
    handles = [heap.push((cost, u)) if cost < inf else None for u, cost in enumerate(d)]
    while heap.smallest is not None:
        cost, u = heap.pop()
        order.append(u)
        for v, w in graph[u]:
            value = extend(cost, w)
            if value < d[v] and v not in blocked and (len(order) > 1 or v not in banned):
                d[v], p[v] = value, u
                if handles[v] is None:
                    handles[v] = heap.push((value, v))
                else:
                    heap.decrease_key(handles[v], (value, v))
    return d, p, order


def seed(graph, source, cost=0):
    d = [inf] * len(graph)
    d[source] = cost
    return d


def meld(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] > b[0]:
        a, b = b, a
    w, v, left, right, _ = a
    right = meld(right, b)
    if left is None or right[-1] > left[-1]:
        left, right = right, left
    return w, v, left, right, 1 + (0 if right is None else right[-1])
