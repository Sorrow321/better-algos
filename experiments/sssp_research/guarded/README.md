# Reducing the logarithmic exponent when few local path conflicts survive

The previous [colored search](../colored/refinement.md) gives a proposed general bound $O(n L^{7/10}(\log L)^{1/5})$ at $m=\Theta(nL^{1/4})$, with $L=\lceil\log_2(n+2)\rceil$. This variant aims for **$O(n L^{5/8})$ at that same density**. It computes exact distances for arbitrary nonnegative weights, but the faster time bound has an additional condition on the graph. The improvement in the exponent from $0.7$ to $0.625$ does not apply to the unrestricted worst case.

The [implementation](solver.py) and [tests](check.py) are research prototypes. The proof below uses [Grishin and Zabokritskiy (GZ), v2, Algorithm 2, §6 and Appendices C–E](https://arxiv.org/html/2611.26453v2). Their [paper on random supports and DFS exceptions](https://arxiv.org/abs/2611.29660) motivates looking for rare local obstructions. Our changes are a degree-dependent choice of parameters, a local search that stops at the first unresolved repeated endpoint, and precomputed tests for competing paths. A [separate extension](blocks.md) allows arbitrary graphs inside prescribed small blocks and random edges between them. We give the accounting for this extra stopping condition explicitly. This is a proposed argument with imported assumptions, without independent formal verification or a priority claim.

## Setting and result

Let $D=\max(4,\lceil m/n\rceil)$, with $D=\Theta(L^{1/4})$ in the main application. Use the comparison-addition model on real weights and logarithmic-size integer words for indices, masks and tables. Output all distances by vertex ID and one shortest-path tree. As in the earlier notes we discard loops and keep a cheapest arc per ordered pair.

Replace each vertex by a **path of ports** with its original ID at one end. Vertices of undirected degree at most $D$ need only the original vertex. For higher degrees put a block of at most $D-2$ distinct neighbors at each port. Link consecutive ports by zero-cost arcs in both directions. For each neighbor pair use the same pair of ports for all of its original orientations, retaining their separate weights. One can allocate ports in linear time by scanning the incoming and outgoing incidences of each vertex together, using a reusable neighbor array with timestamps.

The result has $N\le n+2m/(D-2)=O(n)$ vertices, $M=O(nD)$ arcs and undirected degree at most $D$. Every original arrival can reach every subsequent departure. Contracting the internal arcs of a routing path gives an original walk of the same length. Distances at original IDs are therefore exact. Traverse tight original arcs from the source to recover a tree. The routing reduction also works with unreachable vertices.

Choose the inner recursion parameters

$$
t=\Theta(\sqrt{L/D}),\qquad k=\Theta(t),\qquad
16(3k+1)\le t,\qquad \ell=\lceil(\log_2 N)/t\rceil .
$$

The implicit constants are fixed and $k\ge2$. At the stated density the other guards of GZ (17) hold eventually. Use ordinary Dijkstra for the finite prefix on which a guard fails. For each routing vertex $x$ compute its first $2k$ nearest vertices, or all reachable vertices if fewer. Include $x$ and order by distance, hop count and endpoint identifier. Denote the set by $A_x$.

A **witness** is one of the following structures on fewer than $k$ routing vertices.

1. Two distinct internally vertex-disjoint directed paths from $x$ to the same endpoint, with at least one internal vertex outside $A_x$ and at least one path of three or more arcs.
2. A directed simple cycle of length at least five starting and ending at $x$ with at least one internal vertex outside $A_x$.

Write $X$ for the maximum number of vertex-disjoint witnesses in the routing graph. No algorithm for computing $X$ is needed. A set of vertices hitting every witness also upper-bounds $X$ by its cardinality. Our proposed bound is

$$
O\left(n+m+N\sqrt{DL}+XL\right).
$$

In particular, $X=O(n/L^{3/8})$ suffices for the desired $O(nL^{5/8})$ bound. There is no requirement that all vertices have small degree before routing, and a dense cluster may have many cycles and still produce no witnesses.

## Index of useful path extensions

Use the GZ order on paths with equal length, comparing hop counts and then vertex sequences from the end backward. Stored label signatures are (length, hop count, endpoint ID, predecessor ID). Only the proof refers to longer witness sequences. For each $x$, use truncated Dijkstra with a Fibonacci heap and at most $2k$ extractions. Store the canonical path to each listed vertex by its predecessor. An unsettled head can be updated by comparing lengths, hops and predecessor IDs because proposals to the same head with the same predecessor use the same settled prefix.

For each listed pair $(x,u)$ form a state representing the canonical path from $x$ to $u$. For every $x$, scan arcs from all its listed vertices together. To every possible head $v$, keep only the best extension of a listed canonical path, breaking ties by predecessor. In this comparison the zero-edge path to $x$ always wins over any return to $x$. This step also handles heads **outside** $A_x$. One reusable direct-index array per sweep, with a touched list, avoids clearing the whole graph. Store winning slots as masks in the corresponding states.

A subpath of a listed canonical path is itself listed from its own start. For a prefix this follows because signatures strictly increase on extension, even at zero weight. For a suffix from $y$ to $u$, any endpoint ranked before $u$ from $y$ would also rank before $u$ from $x$, by prepending the fixed $x$ to $y$ prefix. Canonical paths have canonical subpaths. The bound on the number of earlier endpoints follows.

Process states in increasing hop count. The failure link of a nontrivial state $(x,u)$ goes to $(y,u)$ where $y$ is the second vertex of its path. Intersect the state's winning mask with the suffix state's mask. For a surviving arc to $v$, if $v\in A_x$ use $(x,v)$ as next state. Otherwise inherit the suffix state's transition, or go to $(v,v)$ when $x=u$. The winning test implies that an extension to a listed head equals its canonical listed path. By the subpath property, this automaton always tracks the longest listed canonical suffix, and each surviving slot has passed every applicable suffix test. An arc on a canonical path can never be suppressed by a competing valid extension.

**Construction cost.** Truncated Dijkstra costs $O(Nk(D+\log(k+2)))$. A heap touches at most $1+2kD$ handles per start and may be discarded by visiting just those handles. Its extraction cost $O(\log(kD+2))$ is absorbed in $O(D+\log(k+2))$. The mask and transition passes cost $O(NkD)$. For deterministic constant-time indexing, the predecessor and first-child relations are available in each truncated tree. Materialize suffix-link queries and candidate next-state queries as ordered vertex pairs. Join these records with the list of states by two counting-sort passes, then resolve the failure transitions in hop order. The number of records is $O(NkD)$. Integer slot masks need only $D$ bits. Boolean operations and least-set-slot lookup can use tables of $2^{O(D)}=o(N)$ entries. In the main regime $D=\Theta(L^{1/4})$, the whole preparation costs $O(N\sqrt{DL})$ time and that many words. Python dictionaries and integers in the prototype simulate these operations.

### Complete two-hop test

Cheap decoys at $x$ can exclude important neighbors from $A_x$. In a separate pass, compare **all** one- and two-arc paths from $x$ to each head other than $x$, using the same signature order. Keep the winner per head. Store one mask for the one-arc choices at $x$ and one for the second arc via each possible neighbor $u$. For a path expanded at $u$ intersect the row with the direct mask at $u$ and, if its tree parent is $x$, the second-arc mask for $(x,u)$. The latter mask can be accessed through the incoming tree arc. No two distinct competing paths of one or two arcs have identical signatures. Again, a canonical path passes every test by optimality of its subpaths. The time is $O(ND^2)=O(nL^{1/2})$ by two scans of the candidates from each start, absorbed in preparation. Each mask fits in an integer word.

The [optional block test](blocks.md) is independent of both indexes. With no supplied partition, omit it.

## The local search

In a call with lower signature $A$ and upper bound $B$, start from a single input root outside the current forest. Mark the root retained and accepted. Use a depth-first stack, a first-retention tree and a state of the extension index for each accepted vertex. For each expanded row, take only the slots passing its state mask and a persistent row mask. Slots are ordered by weight and head. End the row at the first proposal at or above $B$. Skip any arc back to one of the last three ancestors of the expanded vertex. Such a return can never be canonical because removing it reduces the length or the hop count. If the head label is below $A$, delete that slot permanently from the row mask for local search and continue. Static scans of complete tails use their own unmodified lists.

* On the first non-low proposal to a head below the bound, attach the head to the tree even if it already has a better label. Stop at the $k$-th retained vertex or on first contact with the old forest. Otherwise accept the update precisely when it does not increase the signature, including equality, and expand the head only on acceptance.
* **On encountering an already retained head**, stop immediately and export the existing tree. No label is changed by that proposal. This tree need not have reached size $k$. The repeated edge is excluded from the tree.
* If the search exhausts, put its root in $Q$ and its accepted vertices in $W$ as in GZ. A stopped search contributes its tree to the forest. At the end of preparation use ordinary pieces for components of size at least $k$ and one whole piece for each smaller component. The group contains the input sources assigned to that piece outside $Q$.

### Correctness of the extra stop

Permanent deletion is safe by the same [active-tail invariant](../colored/interface.md) used for the colored search. Every accepted tail is a target, so its optimal rank is at least $A$. A head with label below $A$ can never benefit from this arc. Each new retention satisfies the candidate and head inequalities of GZ Lemma 4.2. All tree edges come from accepted tails. A search that stops on a repeated head makes no claim of completion and leaves its root represented.

Suppose an exhausted search started at a complete root. Every edge of a canonical descendant path below $B$ passes the tests when reached along that path. Its canonical proposal is accepted, including the case of an existing identical signature. If its head had already been reached by a different branch, the search would have stopped on a repeated head. Thus, by induction on the canonical path, every such descendant is complete in $W$. This proves the exhaustion property (F). All stopped trees meet the old forest at most at their last endpoint. Exhaustions still retain fewer than $k$ vertices.

These facts give GZ (8)–(10) by considering a complete source ancestor of each target. The only changes to the structural condition (F′) are the extra stop and the possible smaller components. The correctness argument in GZ Appendix D uses coverage, accepted updates, membership in the target, group representatives, deletion on completion and the **upper** bound on the group size. These are unchanged. In particular expansion still gives at most $(3k+1)M_j$ child sources and the final small-search contribution is at most $k|S|$. The lower bound on piece size is needed for counting representatives below.

### Why a small component contains a witness

Its first stopped tree cannot have stopped on size or contact, so it ended on a repeated head. The tree path to the proposing tail followed by the extra edge either closes a directed simple cycle to an ancestor or meets the tree path to the head after a fork. In the latter case take the last common vertex $x$ and the two disjoint arms after it. If all internal vertices on both arms belong to $A_x$, each of these paths is tracked as a listed canonical suffix up to its penultimate vertex, by induction from the trivial state at $x$. Both final incoming slots passed the extension test at $x$, which is impossible for two distinct predecessors. For a cycle the zero-edge path at $x$ rules out the return in exactly the same way. A missing internal vertex is therefore necessary. Returns of length at most four were skipped. For a fork, if both arms had at most two arcs, their final slots would both have passed the complete two-hop test from the fork, contradicting uniqueness. Parallel arcs were removed before routing. All vertices of this witness belong to the small component.

## Charging the extra pieces

This is a modification of the argument of [GZ Appendix E](https://arxiv.org/html/2611.26453v2#A5), not a direct invocation of the unmodified stopping rule.

* In a full call, every retained tree vertex has fixed canonical rank within the handled interval. This includes rejected endpoints by GZ Lemma 4.2. At any one level the handled intervals of full calls are pairwise disjoint. The small components of all those calls therefore yield vertex-disjoint witnesses, at most $X$ at that level. Large components still yield $O(N/k)$ pieces per level by the usual tree partition. Use a linked list for a residual tree piece, as in GZ Appendix B, for linear partition cost.
* Every stopped search retains a root not in the earlier forest and repeats at most one old vertex upon contact. The duplicate that ends a collision search is not inserted twice into the tree. Thus stopped searches of full calls retain at most $2N$ vertices per level, with multiplicity. Other local searches of full calls have fewer than $k$ retained vertices and their roots in $Q$. The placement and source-origin counts of GZ (43)–(45) use that each group is nonempty, has at most $3k$ members and a representative permanently removed before reselection. Small pieces meet these conditions. They do not create new sources. Thus $\sum |Q|\le O(N+M+\ell N/t)$ and partial calls still have total input size $O(\ell N/t)$.
* One local probe either retains a fresh vertex, ends a row, skips one of at most three short returns in that row, causes a single terminal collision or deletes a low slot. There is at most one expansion per accepted vertex. A permanent deletion is charged once over the entire run, giving total local time $O(N(\ell+1)+k(N+M+\ell N/t)+M)$. Indexing the state of a retained vertex and finding the next set slot both take constant time. Forest preparation uses no keyed placements in the recursive worklist.
* The initial representative and the first removal color of each connected piece cost $O(t)$ together. Every additional removal color requires an actual forest edge between two different child intervals. This follows from connectivity even for a small piece. A physical edge cannot pay in a descendant, where both its endpoints would have to be in the same ancestor child interval. It also cannot pay in incomparable full calls with disjoint intervals. Thus the additional charges are $O(Mt)$ in total, including group scans. Partial calls pay via $t|S|\le |U|$. The new cost above the ordinary piece budget is just $O((\ell+1)Xt)$.
* A raw placement bound still follows by counting at most one initial placement per group, at most one reselection per removed representative, source restorations at most once per input and at most one insertion per scanned complete-tail arc. In particular the subtree placement ceiling used in GZ Appendix E.2 does not require a lower limit on the group size. The lazy queue, base conversion and complete-tail cursor bounds from GZ Appendix E.3 are unchanged.

Substitution in the cost calculation of (19)–(20), with the new small-piece charge and $a_0=1+\log_2(2+tD)$, gives the following time, including preprocessing:

$$
O\left(
n+m+ND^2+Nk(D+\log(k+2))+
N\left((\ell+1)(1+t/k)+D(t+a_0)+a_0\right)
+k(N+M+\ell N/t)+X(\ell+1)t
\right).
$$

Here $t=\Theta(k)=\Theta(\sqrt{L/D})$, $D=\Theta(L^{1/4})$, and $\ell+1=O(\sqrt{DL})$. Thus the bound simplifies to $O(nL^{5/8}+XL)$. Running the guarded and the earlier colored algorithms in alternating unit steps and taking the first completed result gives the smaller of their proposed bounds up to constants. No knowledge of $X$ is needed. The standalone Python function runs only the guarded version.

## Random supports, arbitrary lengths and orientations

Claude Opus 5.6 reviewed the counting argument for directed sampling conditional on the algorithmic bound and suggested using edge-disjointness to strengthen the tail estimate. The shared port construction above extends it to both models below. This review did not cover the recursion proof.

Sample $r=\Theta(nL^{1/4})$ distinct elements uniformly without replacement in either model.

1. Choose directed arcs from the $n(n-1)$ ordered pairs of distinct vertices.
2. Choose undirected edges from the $\binom n2$ unordered pairs. Give **each edge any one or both orientations**. The two directions can have different weights. The resulting number of arcs satisfies $r\le m\le 2r$.

**Simultaneously for all sources, allowed orientations and nonnegative real weight assignments**, the proposed time is $O(nL^{5/8})$ with failure probability at most

$$
\exp\left(-\Omega(nL^{5/8})\right).
$$

The same bound on time holds in expectation. The choices can depend on the entire sampled support. [GZ on random graphs, Theorem 1.1](https://arxiv.org/html/2611.29660v1#S1) studies the constant-density case $r=\Theta(n)$ and obtains $O(n\sqrt L)$. The estimate here concerns the growing density above.

Every witness includes a simple undirected cycle of length at least three and at most $k$ in the routing support. Contract the port paths. A cycle uses at least one external edge since the internal support is a forest. Its external edges form a nonempty closed trail of distinct undirected edges, because opposite orientations use the same pair of ports. There are no loops. Select a simple cycle in this trail. **Vertex-disjoint routing witnesses give edge-disjoint projected cycles**, though they may share original vertices. The implication holds for every routing and does not require independence from weights or routing choices. Fix a uniform upper bound $K=O(L^{3/8})$ on $k$ for these densities.

In the directed model, certify each projected edge by one sampled orientation. For a specified set of $j$ distinct arcs the probability of inclusion is at most $p^j$ with $p=r/(n(n-1))$, by multiplying the without-replacement conditional probabilities. There are at most $(2n)^j$ possible cycles of length $j$ with these orientation choices. In the undirected model there are at most $n^j$ cycles and the inclusion probability is at most $(2p)^j$. The same upper bound on the expected number of eligible cycles works in both cases.

$$
\mu=\sum_{j=3}^{K}(2np)^j=n^{o(1)}.
$$

Indeed $K\log(2np)=O(L^{3/8}\log L)=o(L)$. For any $b$ edge-disjoint cycles, the same probability estimate applies to the union of their required sampled elements. Sum over unordered sets of $b$ such cycles by counting ordered tuples and dividing by $b!$. Bounding the sum of products by the full product of sums yields

$$
\Pr[X\ge b]\le\mu^b/b!\le(e\mu/b)^b.
$$

The left side can even use the maximum of $X$ over all permitted choices. The same sample-dependent cycle packing bounds each value. Put $b=\lfloor n/L^{3/8}\rfloor+1$. Then $\log(b/(e\mu))=\Theta(\log n)$ and $b\log n=\Theta(nL^{5/8})$. The expectation claim follows from $\mathbb E[X]\le\mu$.

**Robustness.** The event also allows adversarial deletion and insertion of $O(n/L^{3/8})$ edges or arcs after sampling. An edge-disjoint packing in the edited graph has at most one additional cycle per inserted edge, and deletions create no new cycles in the input support. Use a uniform $K$ for this range of densities. This argument allows rebuilding the port paths after editing.

## Limitations and experiments

With the block test disabled, take a fork with two three-arc branches reaching a common endpoint. Attach a zero-cost outgoing chain of at least $2k$ vertices to the fork, and make the branch lengths positive. All four internal vertices can fall outside the fork's list even though a real search has already settled the chain and marked it low. A chain shared by many forks, with one separate entry position per fork, permits linearly many disjoint missed diamonds with bounded degree. For the target density one can add a disjoint regular graph on half the vertices. This establishes that $X$ can be linear. It does not establish a time lower bound on these inputs.

The [test program](check.py) checks canonical paths, terminal collisions, all short directed three-vertex graphs over absent, zero or unit arcs, random multigraphs and recursive invariants. It also uses $p^2$ line vertices, $p^2$ point sinks and $p^3$ arcs of incidence after a zero-cost binary tree. With the tree in the nearest list, only one winning proposal per point passes the precomputed mask. The local search at $p=11$ inspects 121 point proposals instead of 1,331. This count excludes index construction. [A more difficult example](../advanced_sparse/incidence.md) includes cheap decoys, so this is not a universal solution to dense overlaps.

Run `python -B -m experiments.sssp_research.guarded.check` from the repository root. The seeded run checked 38,955 canonical edges, 2,400 end-to-end graph/source instances and 5,737 audited recursive calls. The suite includes 24 trees and 24 cyclic supports with one or both orientations. Even with lists of size one the trees must produce no collisions. An additional 36 cases exercise the optional block test. The scaled test quotas exercise partial calls at small graph sizes. The code reuses the existing Python list-based tree partition and dictionaries, while the asymptotic argument uses linked residual pieces and indexed arrays. The tests check functionality, not the time bound.
