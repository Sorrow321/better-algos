# Why tuning this recursion alone cannot give linear time

This is a lower bound for a **specific implementation strategy**. It says nothing superlinear about the SSSP problem itself. It applies to a single comparison run of the [bounded recursion](https://arxiv.org/html/2611.26453v2#S4) on the original bounded-degree graph, with its standard guarded capacities, explicit processing of child outputs, and our exact local search. In particular the algorithm does not first recognize the easy families below. A different scheduler, a preliminary simplification or an unrelated algorithm can escape this argument.

Take $N=4q$ and write $L=\log_2 N$. Suppose the integer $t$ is a function of size and density, $2\le k\le t/16$, $t=O(L)$, $A_j=t^2 2^{jt}$ and $H_j=tA_j$. Use a starting level with $H_j>N$. Assume the bounds and prefix properties of GZ Theorem 4.1. Processing the child outputs costs at least one operation per returned vertex per level, as in the loops in [batched.py](../batched.py). The proof still works with $A_0$ polynomial in $t$, $H_j/A_j=\Theta(t)$ and a constant factor change in the growth exponent. For readability we give the standard formulas.

## Construction

Take a zero-length chain of $q$ cores, with the source at its first vertex. Give each core three private leaves. The edge to each leaf has an arbitrary distinct weight in $(1,2)$ and each leaf has a return edge of cost 3. All but one return to their own core. The last leaf of the final core returns to the first core, closing a directed cycle through the chain. This is a strongly connected simple graph with both degrees at most four and $7q-1$ arcs. All cores precede all leaves in canonical order. The leaf order realizes every permutation of $3q$ names. The distances are trivial to compute directly.

The only accepted witness at a vertex is its simple tree path. Every proposal through a leaf is made after reaching its own core, and the first core already has distance zero, so no return arc can ever be accepted. At any time the known finite core labels form an initial segment. A local search starting at a leaf cannot accept another vertex.

## Large t forces many comparisons

Let $j$ be the smallest level with $H_j\ge N$. For sufficiently large $N$, $j\ge1$ since $H_0=t^3=o(N)$. Starting at any higher level simply sends the single source to its first child with infinite bound until this level is reached. A lone search from the source stops by size, and a child with quota at least $N$ returns fully. Consequently the level-$j$ call receives the single source, returns all vertices, and contributes no small exhausted search of its own.

Its children partition the output into successive blocks in canonical order. This is where the prefix theorem matters. The child interval contains the optimal keys of its returned vertices, and successive intervals are disjoint and ordered. The inside of a block can be an arbitrary permutation.

Set $B=N/\sqrt t$. Keep as one block each child returning at most $B$ vertices. For a larger child, use its own children as the blocks and omit just the leaf outputs added by its small exhausted searches. Such a large child cannot be at level zero. Each grandchild returns fewer than $2H_{j-2}<2N/2^t\le B$ vertices. The grandchildren again occur in increasing order.

A large child can omit at most $A_{j-1}+3k$ leaves. An exhausted search from a leaf accounts for at most its own source. A search from a core that outputs any leaf has a bound above all core keys. It must then cover the remaining chain to its end by property (F), since every finite source is complete here. With fewer than $k$ retained vertices this is possible only from one of the last $k$ cores. Their private leaves number at most $3k$ in total. Since $A_{j-1}<N/t$ and there are at most $\sqrt t$ large children, the total omitted is $O(N/\sqrt t+t^{3/2})=o(N)$ when $t$ grows.

Suppose one execution trace leaves $p$ leaf identities in the ordered blocks, whose leaf counts are $b_i\le B$. The trace determines those identities and the membership of each block, so it is compatible with at most

$$
\frac{(3q)!}{p!}\prod_i b_i!
$$

of the $(3q)!$ possible leaf permutations. The first factor allows the omitted identities arbitrary positions and ordering. The comparisons have bounded branching, and integer operations cannot inspect real weights. Using $p=(3/4-o(1))N$ and $\prod b_i!\le B^p$, the worst-case comparison count is at least

$$
\Omega\left(\log(p!)-p\log B\right)=\Omega(N\log t).
$$

In particular for $t\ge\sqrt L$ the cost is $\Omega(N\log\log N)$. This argument does not require globally sorted output.

## Small t forces repeated processing

For the second family use $N$ vertices in a zero-weight directed chain and add exactly $3q$ backward arcs of weight 3. In one-based numbering, take $v_i\to v_{i-1}$ for $2\le i\le3q$ and $v_N\to v_1$. This strongly connected graph has the same $7q-1$ arcs and the same number of vertices as the first family, with bounded degrees. Every backward candidate is rejected.

A call on a remaining chain suffix receives its first vertex only and has infinite bound. When at least $k$ vertices remain, its initial search stops by size. The first child inherits this singleton and the same bound. A partial child returns a prefix, and the only pending vertex is the first vertex of the residual suffix. This follows at level zero by direct inspection, and at higher levels by induction since there is no additional forward edge, the input source has been removed, and no new edge lies above the infinite child bound. A retained backward endpoint is never eligible at the start of a suffix since its key is below the threshold. A full exhausted local search can bypass deeper recursion only in the final $k-1$ positions of the entire chain.

Thus the first $N-k$ vertices pass through every level, costing $\Omega(NL/t)$ for $t\le\sqrt L$. A path with no extra arcs suffices if the parameter at that different density is also small. The added arcs make the densities coincide.

Together the examples force worst-case $\Omega(N\log\log N)$ for any such choice of $t=O(L)$ depending only on size and density, with $2\le k\le t/16$. They rule out obtaining a uniform linear bound by merely selecting a different size-dependent $t$ in this recursion. The proof uses neither a lower bound for general queue-free SSSP nor an assumption that returning distances requires sorting them.

## Reproduction

Run `python -B -m experiments.sssp_research.colored.check_barrier` from the repository root. The script verifies strong connectivity by two reachability scans, checks the degree and edge counts, and examines the ordered root batches and chain appearances. Its scaled-down test capacities differ from the asymptotic guards. For 12,428 vertices and depth four it observed 62,140 path appearances. Tests illustrate the mechanism, while the comparison count above is a separate analytical argument.
