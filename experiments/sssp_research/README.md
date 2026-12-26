# Can exact SSSP beat Dijkstra?

**Yes on sparse directed graphs.** The main new result under investigation is a [colored local search](colored/proof.md) with [one heap entry per destination](colored/refinement.md). The [interface check](colored/interface.md) spells out the dependence on a recent preprint. Priority is unverified and the argument has not been formalized.

**Can we lower the exponent from 0.7?** At $m=\Theta(n(\log n)^{1/4})$ our [guarded search](guarded/README.md) proposes an exponent of $5/8=0.625$ when few disjoint short path conflicts survive. The [block extension](guarded/blocks.md) allows arbitrary internal graphs in prescribed small blocks with uniformly sampled cross-block edges. In that model the guarantee holds with high probability, simultaneously for every source, orientation and nonnegative weight assignment. The unrestricted worst-case candidate is unchanged.

**Can the time be linear?** We do not have a general linear-time solution. The [localized two-band method](linearclasses/scaled.md) gives linear time on a family defined by the spread of distances, heavy incoming edges and short cheap paths. We also found a [barrier for changing the parameters of the recursion alone](colored/barrier.md). It does not imply a lower bound for SSSP in general.

## What changes

Take arbitrary directed graphs with finite nonnegative real weights. Return the distance to every vertex in vertex order and one shortest-path tree. No assumption of integer weights, planarity, randomness, positive minimum weight, or unique shortest paths is required. The theory counts real comparisons and additions and allows operations on logarithmic-size **integer** words. Put $L=\log_2(n+2)$ and $a=\log_2(L+2)$.

The most informative example has $m=\Theta(nL^{1/4})$. The table compares **time bounds** in this same regime.

| Method | Upper bound | Main idea |
| --- | --- | --- |
| [Catalogue Dijkstra](../../baselines/dijkstra.py) | $O(nL^{5/4})$ | Binary heap with stale entries |
| Dijkstra with a Fibonacci heap | $O(nL)$ | Constant amortized time for decrease-key |
| [Duan, Mao, Shu and Yin, ICALP 2026](https://doi.org/10.4230/LIPIcs.ICALP.2026.81) | $O(nL^{3/4})$ | Substitute this density in $O(n+m\sqrt L+\sqrt{mnLa})$ |
| [C-HD, Theorem 1](https://github.com/spicylemonade/c-hd-proof/blob/main/paper/PAPER.md) | $O(nL^{3/4})$ | The dominant term here is $m^{1/3}(nL)^{2/3}$ |
| [First local search with pairwise masks](intermediate/forest.md) | $O(nL^{7/10}a^{2/5})$ | Cache the ordering of edge-weight differences and remove dominated proposals in batches |
| [Proposed colored search with head queues](colored/refinement.md) | $O(nL^{7/10}a^{1/5})$ | Compare rows within a color, merge groups by doubling and extract each head once per local search |

The ratio of the last expression to the ICALP and C-HD bounds here is $a^{1/5}/L^{1/20}$, which tends to zero very slowly. For fixed $\alpha$ and $m/n=\Theta(L^\alpha)$ the proposed calculation improves on the smaller of those two named bounds for $1/6<\alpha<1/2$. This compares upper bounds only.

At the high end of this range, $L^{4/9}/a^{7/9}\le m/n\le L^{1/2}$, the previous candidate took $O(m L^{3/8}a^{5/8})$. The new calculation gives $O(mL^{1/3}a^{2/3})$. Both use the same comparison-addition model with integer word operations. See the [parameter calculation](colored/refinement.md#balance).

For $m=\Theta(n)$, [Grishin and Zabokritskiy, v2](https://arxiv.org/abs/2611.26453) give $O(n\sqrt L\,a^{1/4})$. The pairwise method does **not** improve this sparse bound. [Duan et al. 2025](https://arxiv.org/abs/2504.17033) had already broken the sorting barrier for directed SSSP. At the other extreme, $m=\Omega(n\log n)$ makes Fibonacci-heap Dijkstra linear in the input size. An asymptotic speedup for *every* density is impossible for ordinary explicit graph inputs. Even a dense block of edges from equally reachable vertices to terminal vertices can require inspecting every weight to detect a single cheaper edge.

## A separate bound for graphs with few unresolved conflicts

The [guarded variant](guarded/README.md) replaces the local heap with depth-first search and tests each extension against previously computed paths. A repeated destination that survives these tests ends the search early. The outer recursion handles the unfinished work. At the same density $m=\Theta(nL^{1/4})$, the calculation gives $O(nL^{5/8}+XL)$ where $X$ bounds the number of vertex-disjoint short conflict patterns. No estimate of $X$ is needed to run the algorithm.

| Input condition | Proposed time bound | Qualification |
| --- | --- | --- |
| [Few disjoint conflicts](guarded/README.md#setting-and-result) | $O(nL^{5/8})$ | Deterministic when $X=O(n/L^{3/8})$ |
| [Uniform support](guarded/README.md#random-supports-arbitrary-lengths-and-orientations) | $O(nL^{5/8})$ | In expectation and with high probability for the sampled topology |
| [Prescribed blocks](guarded/blocks.md) | $O(nL^{5/8})$ | Same probabilistic guarantee when only cross-block links are random |

There can be linearly many unresolved conflicts. In that case the extra term reaches $O(nL)$ in this analysis. A comparison with general bounds must retain this distinction.

### What obstructs a general improvement

* [Overlapping rows](advanced_sparse/incidence.md) give a sparse incidence example that defeats a family of pairwise filters.
* [Persistent small components](advanced_sparse/components.md) suggest a way to bound accepted activations, with the cost of rejected candidates still unresolved.
* [Changing representatives](advanced_local/pivots.md) can cause a linear number of reselections in the number of arcs, even starting from a single source.
* [Worklist experiments](advanced_global/worklist.md) identify expensive operation sequences for two queue designs. Their realization by graphs is open.

These are limits of specific approaches. They give no lower bound for SSSP itself.

## Where the candidate saving comes from

Consider a local search with several active tails, each offering a path to the same neighbor $x$. For two tails $u,v$ the preferred parent of $x$ is determined by comparing $d(u)+w(u,x)$ with $d(v)+w(v,x)$. Sort the **common neighbors** once according to the symbolic differences $w(u,x)-w(v,x)$. Two such differences can be ordered by cross-addition. The preferred parent changes at most once along this list, so a binary search can suppress a whole set of losing proposals at once. Only integer slot numbers and flags go into packed words.

The search groups $b=\lceil\sqrt{k}\rceil$ newly visited vertices at a time, with $k$ the local search limit. In each closed group only one proposal per head survives. The active group keeps short prefixes of outgoing lists. Masks of visited heads prevent repeatedly walking long discarded prefixes. A local search retaining $r\le k$ vertices costs $O((1+r)\sqrt{k}\,a)$ plus permanently deleted slots. See [the analysis](intermediate/forest.md) for the charging argument, degree reduction, setup cost and treatment of equal distances.

The **new part under investigation** is that local search and its parameter choice. The outer machinery is shared with [Grishin and Zabokritskiy, Algorithm 2 and Lemma 6.1](https://arxiv.org/html/2611.26453v2#S6). The argument uses a single completed run on the whole routing graph with external stops disabled. It relies on their recursion, accounting of worklist operations, and fixed-rank argument. An independent audit of those imported results and the substitution would be valuable.

## Implementations

* [Guarded search](guarded/solver.py) accepts an optional partition for the block variant. Its [tests](guarded/check.py) include a small counterexample to relying on nearest lists alone.
* [Colored search](colored/solver.py) is the general prototype. With $s$ colors the greedy assignment keeps at most a $1/s$ fraction of all common-head records. A Fibonacci heap retains one tentative priority per head. The [proof](colored/refinement.md) explains why a priority whose original row has since been superseded still cannot win incorrectly.
* [Localized bands](linearclasses/scaled.py) implement a suggestion from Claude Opus 5.6. Extract far tickets in groups below a threshold and optionally choose the scale in each strongly connected component. The [analysis](linearclasses/scaled.md) includes a family on which this removes a logarithmic cost even without component splitting.
* [Adaptive bands](linearclasses/bands.py) choose the band width and number of unsorted waves automatically. On the 515-vertex wheel that forced 512 extractions in the earlier filtered algorithm, this version needs zero. A separate [two-scale counterexample](linearclasses/README.md#examples-and-limit) still forces sorting.
* [Bidirectional nearest lists](sparselinear/README.md) give a separate proposed route toward the sparse bound on graphs with few local exceptions.

* [Pairwise search](intermediate/solver.py) uses [local masks](intermediate/engine.py), [packed slot translations](intermediate/packed.py), [a shared lazy worklist](intermediate/lazy.py), and a cursor per completed vertex. Open groups use truncated candidate lists. Closed groups discard losing candidates. The lazy queue joins linked lists when a recursive call stops early.
* [Reference recursion](batched.py) implements a simpler variant with ordinary local heaps and [explicit unordered blocks](blocks.py). Large blocks split by deterministic median selection. It provides a comparison point for the other variants.
* [Clipped nearest-vertex trees](sparse/README.md) give a separate candidate $O(N\sqrt{\log N}+X\log N)$ on bounded-degree routing graphs. The note defines the source-dependent exception count $X$ and shows an example with $X=\Theta(N)$.
* [Filtered graph repair](adaptive/README.md) computes bounds using BFS layers, removes arcs unable to improve their heads, then repairs the remaining strongly connected components. The worst-case bound remains $O(m+n\log n)$. On one 515-vertex example it extracts a single heap key despite 513 wrong initial distances.

The Python programs exercise the logic using small, adjustable capacities. The asymptotic argument specifies different guarded parameters, direct indexing, sorted pair dictionaries and an indexed heap. The simulator uses Python dictionaries, a versioned heap, and sometimes several short table lookups per pair. Its wall-clock timings do not certify the theoretical bound. Use exact weights such as integers or fractions for exact tie handling. Floating-point rounding or overflow can invalidate the ordering used in the proof.

## Reproduce

Run the example and checks from the repository root with Python 3.11 or later. The scripts use only the standard library.

~~~python
from experiments.sssp_research.intermediate.solver import pair_sssp

graph = [[(1, 4), (2, 1)], [(3, 2)], [(1, 2)], [], []]
distance, parent = pair_sssp(graph, 0)
# distance = [0, 3, 1, 5, inf]
# parent   = [-1, 2, 0, 1, -1]
~~~

| Command from the repository root | What it checks |
| --- | --- |
| `python -B -m experiments.sssp_research.guarded.check` | 38,955 canonical edges, 2,400 graph/source cases, 5,737 audited recursive calls and targeted collision tests |
| `python -B -m experiments.sssp_research.advanced_local.check_pivots` | A 98,592-vertex graph with 31,200 representative reselections |
| `python -B -m experiments.sssp_research.advanced_sparse.incidence` | 16 configurations of the overlapping-row example |
| `python -B -m experiments.sssp_research.advanced_global.check_worklist` | Scaling of two abstract worklist examples |
| `python -B -m experiments.sssp_research.colored.check` | 70,991 local choices, 2,373 graph/source cases and 1,344 audited recursive calls |
| `python -B -m experiments.sssp_research.colored.check_barrier` | The two constructions in the recursion barrier on graphs of up to 12,428 vertices |
| `python -B -m experiments.sssp_research.linearclasses.check_scaled` | 13,890 cases in three modes, randomized heap and scale checks, and a two-scale example |
| `python -B -m experiments.sssp_research.linearclasses.check` | 15,090 checks of distances and the exact set of vertices repaired |
| `python -B -m experiments.sssp_research.intermediate.check_solver` | 2,483 graph/source cases against the catalogue algorithm, all arc inequalities, and reachability through tight parent arcs |
| `python -B -m experiments.sssp_research.intermediate.audit` | 9,696 recursive calls on 48 larger graphs, checking target prefixes, residual keys and canonical paths |
| `python -B -m experiments.sssp_research.intermediate.check_forest` | 122,373 next-candidate decisions against direct scans |
| `python -B -m experiments.sssp_research.intermediate.packed` | 119,286 slot translations and 7,200 losing masks |
| `python -B -m experiments.sssp_research.check` | Reference recursion on 2,945 cases, plus a separate block-queue stress test |
| `python -B -m experiments.sssp_research.bench` | Median of five timed runs, including preprocessing and excluding graph construction |

The end-to-end suites include exhaustive three-vertex graphs, which exercise the base case. Larger tests use deliberately small capacities to force nontrivial recursion, ties, zero cycles, multigraphs, partial returns and stale entries. Keep Python assertions enabled. The two other variant notes include their own commands.

On one local Python 3.11.11 run of the benchmark (5,000 vertices, 20,000 arcs, random seed 23813), binary-heap Dijkstra took 4.15 ms, filtered repair 34.25 ms, explicit recursion 43.81 ms, the original pairwise prototype 299.02 ms, the colored prototype 205.31 ms and two-band repair 39.73 ms. None beat the catalogue algorithm at this size. Both recursive prototypes use small experimental parameters. These timings describe one test graph and cannot establish an asymptotic bound.
