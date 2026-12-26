"""Illustrative timings only. Graph construction and verification are excluded."""
from collections import Counter
from random import Random
from statistics import median
from time import perf_counter

from baselines.dijkstra import dijkstra
from .adaptive.repair import shortest_paths
from .batched import batched_sssp
from .colored.solver import color_sssp
from .linearclasses.bands import shortest_paths as bands
from .intermediate.solver import pair_sssp


def run(g):
    source = 0
    exact = dijkstra(g, source)[0]
    for name, solver in [('heap', dijkstra), ('repair', shortest_paths),
                         ('explicit', batched_sssp), ('pair', pair_sssp),
                         ('colored', color_sssp), ('bands', bands)]:
        samples = []
        for _ in range(5):
            start = perf_counter()
            result = solver(g, source)
            samples.append(perf_counter() - start)
            assert (result if name in ('repair', 'bands') else result[0]) == exact
        print(f'{name:10s} {1000*median(samples):8.2f} ms')
    stats = Counter()
    pair_sssp(g, source, stats=stats)
    print('pair search depth', stats['depth'], 'closed blocks', stats['closed'])


if __name__ == '__main__':
    rng = Random(23813)
    n = 5000
    print("5000 vertices, 20000 arcs, unit ring plus three random arcs per vertex")
    graph = [[((u + 1) % n, 1)] + [(rng.randrange(n), rng.randrange(100)) for _ in range(3)]
             for u in range(n)]
    run(graph)
