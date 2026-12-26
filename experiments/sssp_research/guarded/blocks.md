# Random links between arbitrary small blocks

The [guarded search](README.md) can tolerate a large number of adversarial short cycles. The only random objects in this version are the links **between** blocks. The result is conditional on the same recursion and time analysis. It needs a known partition. The algorithm does not infer a partition.

## Statement

Write $L=\lceil\log_2(n+2)\rceil$. Fix the degree cap $D=\Theta(L^{1/4})$ and the guarded parameter $k=\Theta(L^{3/8})$ in advance. Partition the vertices into sets of size at most $b\le k$. The partition is fixed before sampling. Sample $r=\Theta(nL^{1/4})$ **distinct unordered vertex pairs** uniformly without replacement from the pairs crossing between blocks.

After seeing the sample, one can make all the following choices.

* Give each sampled pair one or both orientations.
* Install any simple directed graph inside each block, subject to at most $D-2$ distinct internal neighbors per vertex. When $b\le D-1$, even a bidirected clique is allowed.
* Choose arbitrary finite nonnegative real weights, possibly different for opposite directions, and any source.

Under the proposed analysis, simultaneously for all those choices the running time is

$$
O(nL^{5/8})
$$

except on an event of probability at most $\exp(-\Omega(nL^{5/8}))$. The expected time has the same order as an upper bound. In particular, partitioning into sets of size $\Theta(D)$ permits $\Theta(nL^{1/4})$ adversarial internal arcs. This can be a constant fraction of all arcs. The internal degree condition keeps the total arc count in the stated regime.

## Protecting paths inside a block

Route both orientations of a pair at the same port pair, as in the [main construction](README.md#setting-and-result). Allocate internal incidences at the original vertex first, so **every edge between members of one block joins their original centers**. Zero-cost bidirectional port paths carry any overflow of cross-block incidences. The degree condition leaves room for routing. During search, give every extra port its own singleton block.

For each possible entry $z$ into a block, compute the canonical shortest-path tree from $z$ in the subgraph induced by this block. At each reachable $u$ store the mask of the outgoing slots leading to tree children, together with all slots leaving the block. Keep the most recent block entry on the current DFS path. Entering another block resets this entry to the arriving vertex. Intersect the ordinary masks with the mask for the current entry and tail. One lookup suffices using block-local integer IDs. Reserve a square array for each block. Its total size is $O(Nk)$. Search inside a block uses at most $k$ extractions per start, so setup costs $O(Nk(D+\log(k+2)))$, within the original budget. The Python implementation uses a dictionary for these records.

A canonical global path passes this test. Its subpath starting at the latest entry and staying inside the block is canonical even among all paths in the routing graph. Thus it is canonical in the induced block as well. Suppression preserves the exhaustion property for complete roots. No relaxation is performed just because it wins a mask test.

## Which collisions remain

Use $X_{\mathrm{cross}}$ in place of $X$ in the [small-piece charge](README.md#charging-the-extra-pieces). Count only vertex-disjoint witnesses whose underlying cycle uses a cross-block edge of the original graph. The unfiltered packing can be large in this model.

To see why the restricted packing suffices, take a repeated head responsible for a small component. Its two arms, or its directed return, give a simple undirected routing cycle. If that cycle uses no original cross-block edge, delete all cross-block edges of the routing graph. The port paths are now attached trees. Every edge of such a path is a bridge, so the entire cycle must lie at original centers in a single block.

In that case both arms inherit the same latest entry from their fork. Every edge of both arms passed the mask of a **single tree** from that entry. This includes the first proposal to the repeated head even when the head rejected it. The tree cannot contain the two arms. The same reasoning forbids a return to an ancestor. This proves that every small component provides a witness counted by $X_{\mathrm{cross}}$. The deterministic time bound becomes

$$
O(nL^{5/8}+L X_{\mathrm{cross}}).
$$

## Counting cross-block cycles

Contract each block and all port paths of its vertices into one vertex. Keep each sampled pair as a distinct edge in the undirected quotient multigraph. A witness above projects to a nonempty closed trail of distinct edges. It contains a simple cycle of length between two and $k$, including length two when two blocks are joined by different pairs. Disjoint witnesses project to edge-disjoint cycles, even when they visit some of the same blocks. This implication holds pointwise for all the choices made after sampling.

For blocks $C_i$ put $S=\sum_i |C_i|^2\le nb$ and $p=2r/(n^2-S)$. There are $(n^2-S)/2$ possible cross-block pairs. The probability of including $j$ specified distinct pairs is at most $p^j$. To describe an ordered cycle of length $j$ in the quotient, choose the entering and leaving original endpoint at each visited block. There are at most $S^j$ such descriptions. Count only descriptions with distinct required pairs. This also covers the two-edge case. Thus the expected number of candidate cycles is at most

$$
\mu=\sum_{j=2}^k (Sp)^j=n^{o(1)},
$$

since $Sp=O(bL^{1/4})$ and $k\log L=o(L)$. For an unordered set of $h$ edge-disjoint cycles, multiply the inclusion bounds for the distinct required pairs, sum over ordered tuples and divide by $h!$. As in the [directed case](README.md#random-supports-arbitrary-lengths-and-orientations), the probability that any post-sampling choices yield $X_{\mathrm{cross}}\ge h$ is at most $(e\mu/h)^h$. Taking $h=\lfloor n/L^{3/8}\rfloor+1$ proves the claim. The expectation bound follows by domination by the number of cycles. An additional $O(n/L^{3/8})$ arbitrary changes of cross-block pairs also fit, since each inserted edge accounts for at most one additional edge-disjoint cycle.

## Reproduction and scope

In [solver.py](solver.py) supply one integer block ID per original vertex via `blocks=`. The defaults increase the degree limit to cover the internal degrees and the search quota to cover the largest block. When overriding them, choose `degree=` at least two more than the maximum internal degree and choose the search quota $k$ at least as large as every block. Routing ports are assigned automatically. Omitting the partition disables the additional test.

[Tests](check.py) include a fork hidden behind cheap decoys. Two arms of length two are resolved by the complete two-hop test. Two arms of length three can still collide. Placing the six vertices of the latter example in one block resolves the collision. The suite also checks 16 tree quotients and 16 cyclic quotients, with cliques, missing arcs, asymmetric lengths and high-degree centers. For a tree quotient there can be no cross-block witness. The test traverses the entire reachable routing tree of canonical choices with nearest lists reduced to a single vertex and checks the absence of collisions.

The proof does not extend to a partition chosen after sampling by the same counting argument. Arbitrary cross-block links might contain a linear number of disjoint short cycles. This is a restricted input model.
