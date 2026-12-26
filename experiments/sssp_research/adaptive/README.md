# Exact SSSP by repairing a filtered graph

The goal is to output distances in vertex order for a directed multigraph with finite nonnegative real weights. A final traversal of tight arcs can also return a shortest-path tree. Vertex indices use ordinary array operations. The mathematical cost model counts comparisons and additions of weights at unit cost.

**Result.** Let $C$ range over nontrivial strongly connected components (SCCs) of the filtered graph defined below. Inside $C$, only vertices with at least two internal incoming arcs are roots. On a simple directed cycle, choose one arbitrary root instead. Write $g(v)$ for the entry estimate when we start processing $C$ and $\delta(v)$ for the true distance. Put

$$
k_C = |\{r\text{ a root of } C : \delta(r)<g(r)\}|.
$$

The algorithm extracts exactly $k_C$ roots from the priority queue in $C$. If $h_C$ is the maximum number of live heap entries in $C$, total time and auxiliary space are

$$
O\!\left(n+m+\sum_C k_C\log(1+h_C)\right),
\qquad O(n+m).
$$

The more conservative bound replacing $h_C$ by $k_C$ also holds. One can bound $k_C$ by the root count immediately after filtering, before computing the final distances. In particular, linear time follows if every filtered SCC has a bounded number of merge vertices. The original graph and the filtered graph can each have an SCC of linear size. Many distinct weights and many inaccurate initial labels are allowed.

Worst-case time remains $O(n+m+n\log n)$. The example below forces sorting in this algorithm. This is an adaptive result. The individual techniques have precedents, and priority for their combination is unverified.

## 1. Bound the distances using breadth-first layers

Discard unreachable vertices from subsequent processing and assign them infinity in the output. Let $\ell(v)$ be the unweighted distance from the source $s$. An arc advances if $\ell(v)=\ell(u)+1$. Every other arc has $\ell(v)\le\ell(u)$ by the BFS property.

* Compute $U(v)$, the cheapest cost among minimum-hop paths, by relaxing advancing arcs in BFS order. These paths witness $U(v)\ge\delta(v)$.
* For $i\ge1$, let $a_i$ be the minimum weight crossing from layer $i-1$ to layer $i$. Set $A_0=0$ and $A_i=A_{i-1}+a_i$. Any walk reaching layer $i$ must pay for every such crossing at least once. All weights are nonnegative, so $A_{\ell(v)}\le\delta(v)$.
* Initialize $L=U$. For every non-advancing arc $u\to v$, take the minimum of $L(v)$ and $A_{\ell(u)}+w(u,v)$. Then relax advancing arcs once in BFS order with the current $L$.

To see $L(v)\le\delta(v)$, pick a shortest path. If all its arcs advance, $U(v)$ is exact. Otherwise look at its **last** non-advancing arc. The lower estimate at the head of that arc is at most the cost of the corresponding prefix. All later arcs advance, so the final sweep propagates that estimate along the entire suffix. All three steps take linear time.

## 2. Keep only arcs that could strictly improve the head

Form $H$ from reachable vertices and non-loop arcs satisfying

$$
L(u)+w(u,v)<U(v).
$$

Give every vertex $v$ its own initial label $U(v)$, equivalently an incoming arc of that weight from a virtual source. Distances in this augmented $H$ equal the original distances.

Every augmented walk expands to an original walk using a witness for its first label. Conversely, take a simple shortest path and choose its last vertex $x$ with $U(x)=\delta(x)$. At least $s$ qualifies. Each subsequent arc $u\to v$ on this path satisfies

$$
L(u)+w(u,v)\le\delta(u)+w(u,v)=\delta(v)<U(v).
$$

The entire suffix survives. This also proves that equality may be discarded, including in a zero-weight cycle. Keeping the initial labels is essential. For example, even the sole arc of a one-edge path may disappear.

Process SCCs of $H$ in topological order. At the start of $C$, each $g(v)$ is the minimum of $U(v)$ and all proposals from already solved predecessor components. Every augmented walk entering $C$ stays in $C$ until its last visit. Thus it suffices to solve the internal multi-source problem with labels $g$, then send final proposals down outgoing arcs. A singleton requires no internal work.

## 3. Isolate exactly the roots that need repair

Remove arcs entering roots from a nontrivial $C$. What remains is a directed forest growing outward from the roots. Indeed every nonroot has exactly one internal predecessor, and a cycle consisting solely of nonroots could have no incoming arc from the rest of $C$, contradicting strong connectivity. If there were no merge vertices, $C$ was itself a simple cycle and our chosen root breaks it.

Let $r(u)$ be the root of the tree containing $u$, and $t(u)$ the cost from that root to $u$ along tree arcs. A forward traversal computes the best labels $f(u)$ using the entry estimates and tree arcs only. Set $f(r)=g(r)$ at a root and

$$
f(v)=\min\{g(v), f(p)+w(p,v)\}
$$

at a nonroot with unique internal predecessor $p$. Any optimal walk to $u$ either comes down the tree from its root or starts within that tree. Consequently

$$
\delta(u)=\min\{f(u),\delta(r(u))+t(u)\}.
$$

For the proof, imagine a graph on the roots. For each removed arc $u\to b$ entering a root, add a shortcut $r(u)\to b$ with weight $t(u)+w(u,b)$. Also offer $f(u)+w(u,b)$ to $b$ as an initial candidate. Keep all $g(b)$ as upper estimates. These candidates cover every way to reach the first root through one removed arc. After a root, shortcuts cover every segment to the next root. All candidates expand to walks and all shortcut weights are nonnegative.

Only candidates strictly below $g(b)$ enter the heap. This suffices because **every** root's original estimate has already been propagated through its tree and across its outgoing shortcuts via the first traversal. In particular, the initial label at $b$ is at most $g(r(u))+t(u)+w(u,b)$ for every shortcut into it.

For a formal Dijkstra argument, take a root with $\delta(b)<g(b)$ that remains unextracted. Choose an optimal walk to it. If that walk encounters a root with an exact entry label, start again at the last such root. The first subsequent root with an incorrect entry label has an exact initial proposal as shown above. If there was no such exact root, the first root is reached from a nonroot entry and receives its exact initial proposal as well. From that point on all roots on the walk have incorrect entry labels. Assuming previous extractions were exact, the first unextracted root on this suffix has its exact key in the heap. That key is at most $\delta(b)$. All heap keys are walk costs, so the heap minimum is exact and can never improve again. This proves the induction, including ties. Every incorrect root is extracted, and an exact root never enters the heap.

The implementation avoids materializing shortcuts. It first computes all $f$ values, postponing root proposals until the traversal ends. When a root is extracted, it propagates its new label through its tree and sends improvements to the next roots. An unchanged tree label stops that branch, since the first traversal already propagated that same value. Disjoint trees and one extraction per root imply at most two internal scans per arc. The final labels on nonroots satisfy the formula above.

## 4. Cost and implementation

BFS, both bounds, filtering, SCC decomposition, tree traversals and intercomponent propagation all cost $O(n+m)$. There are $O(n+m)$ heap insertions and decreases in total. The implementation uses an indexed [Fibonacci heap](https://doi.org/10.1145/28869.28874) with array-based child lists. Swapping the last child into a removed position keeps a cut constant-time amortized. Roots are scanned only during extraction, when consolidation already scans them. The usual root-count and marked-node potential pays for this scan and cascading cuts. Degrees are $O(\log(1+h_C))$ by the Fibonacci subtree-size bound. The heap empties between components. This proves the stated costs.

For a coarse graph-only corollary, let $e_C$ count internal arcs after filtering. In any nontrivial component $\sum_v(\mathrm{indeg}_C(v)-1)=e_C-|C|$, so at most $e_C-|C|$ vertices can merge. If the sum of those surpluses is $R$, time is $O(n+m+R\log(1+R))$. The extra root on each simple cycle costs only constant time. A separate bound uses the number $K$ of wrong initial $U$ values, since $\sum_C k_C\le K$.

Use [repair.py](repair.py) with a list of outgoing adjacency lists. Each arc is a pair of target and weight. Use integers or Python fractions for exact tests. Arbitrary-precision arithmetic adds its own bit costs, and ordinary floats can round or overflow. The routines are iterative. A dictionary passed as the third argument collects the SCC triples $(|C|,\text{root count},k_C)$, peak queue sizes and aggregate counts.

~~~python
from repair import shortest_paths, shortest_path_tree

graph = [[(1, 9), (2, 1)], [(2, 0)], [(1, 2)]]
stats = {}
d = shortest_paths(graph, 0, stats)
assert d == [0, 3, 1]
assert shortest_path_tree(graph, d, 0) == [None, (2, 0), (0, 1)]
~~~

A tight-arc BFS on the original graph returns parent vertices and local edge indices. First discovery avoids cyclic parent pointers, even with zero-weight ties.

## 5. A linear family and a matched obstruction

For $k\ge3$, use vertices $s,a,p,v_0,\ldots,v_{k-1}$. Let $t_i=(i+1)/(k+1)$ and choose any distinct $x_i\in(1,2)$. Indices on the ring are cyclic.

| Arc | Weight |
| --- | --- |
| $s\to a,\ s\to p,\ p\to s$ | $20,\ 28,\ 12$ respectively |
| $s\to v_i$ | $27+t_i$ |
| $a\to v_0,\ v_0\to p$ | $1/10,\ 1/5$ respectively |
| $p\to v_i$ | $x_i$ |
| $v_i\to p$ for $i>0$ | $3+t_i$ |
| $v_i\to v_{i+1}$ | $9+t_i$ in the linear family, $4+t_i$ in the obstruction |

The input graph is strongly connected, sparse, and has distinct weights. Every nonsource vertex is in layer one. The upper labels are the direct costs from $s$. In both variants, $\delta(v_0)=20.1$, $\delta(p)=20.3$ and $\delta(v_i)=20.3+x_i$ for $i>0$. Thus $k+1$ initial estimates are wrong. An algorithm that outputs all vertices sorted by distance must distinguish $(k-1)!$ orders, costing $\Omega(k\log k)$ comparisons in the worst case.

The filter keeps both directions of each spoke in both variants. The hub and leaves form one SCC. For the first variant, $L(v_i)\ge20$ and every ring arc is discarded. Only $p$ is a root and it is extracted once. Time is linear. In the second, $L(v_i)\le20+x_i<22$ and each ring weight is below $5$, so all ring arcs survive. Every vertex in the SCC is a root. The entry at $v_0$ is exact, and $p$ is the first extraction. The remaining leaves then have their exact, arbitrarily ordered keys in the heap. This implementation extracts them in sorted order and incurs a worst-case $\Omega(k\log k)$ comparisons. The shortest distances themselves are unchanged.

Run [check.py](check.py) from this directory with the following command.

~~~text
python -B check.py
~~~

It compares against independent binary-heap Dijkstra, checks both bounds, verifies a tight spanning tree and all Bellman inequalities, and stress-tests the heap separately. The suite covers 12,288 exhaustive three-vertex graph/source cases, 2,000 seeded random multigraph cases, one 4,000-vertex example and six wheel variants. For 512 leaves the two variants yielded respectively one and 512 heap extractions. This measures algorithmic work. No wall-clock advantage over optimized library implementations is asserted.

## 6. Relation to earlier work

* [Saunders and Takaoka](https://ir.canterbury.ac.nz/bitstream/10092/14775/1/tcs.pdf) use graph decomposition and selected trigger vertices to reduce delete-min operations on nearly acyclic graphs. The forest above is a deliberately simple special kind of acyclic region. Here the decomposition runs after a source- and weight-dependent filter, and only roots with an erroneous entry estimate pay for extraction.
* [Ramalingam and Reps](https://doi.org/10.1006/JAGM.1996.0046) give a precedent for restricting shortest-path updates to affected areas. Here the starting estimates come entirely from the static input.
* [Duan et al.](https://arxiv.org/abs/2504.17033) give a sub-sorting worst-case bound for general directed SSSP. The result above provides a family-specific guarantee and an explicit obstruction to obtaining that kind of worst-case improvement with this algorithm.
