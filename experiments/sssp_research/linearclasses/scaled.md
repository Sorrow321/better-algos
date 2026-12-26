# Batch extraction and a separate scale in each component

Claude Opus 5.6 proposed the batching and scale-selection argument below in a review of [two distance bands](README.md). We implemented it in [scaled.py](scaled.py), added a bound on tentative keys, and tested it against the catalogue solver. The general heap-selection bound has prior art in [Selectable Heaps and Optimal Lazy Search Trees, SODA 2022](https://doi.org/10.1137/1.9781611977073.78). The parameterized SSSP bound here is a research proposal. No claim of priority is made.

## What improves

Use the same adjacency lists, deterministic comparison-addition model and notation as for the [earlier algorithm](README.md). In one run let $r$ be the number of vertices, $M$ the number of vertices plus arcs, $g$ the least strictly positive weight or 1 if all are zero, and $D$ an upper bound on all finite distances that we can obtain from a rooted BFS tree. Keep the same definitions of $F_\Delta$ (distinct heads of long arcs) and $P_{\Delta,K}$ (a sum of local overlap charges for vertices with cheap final path segments). Put

$$
L=\lceil\log_2(r+2)\rceil,\qquad
\lambda(\Delta)=\min\{L,\lceil\log_2(2+D/\Delta)\rceil\}.
$$

For the automatic width choice only, replace $\lambda$ by $L$ if $D>2^M g$. This avoids assuming that large powers of two can be formed in constant time. The algorithm has the proposed bound

$$
O\left(M+\min_{\Delta\ge g,\ K\ge0}
\{KM+F_\Delta\lambda(\Delta)+P_{\Delta,K}\}\right).
$$

The old charge for distant proposals was $F_\Delta L$. Now a **linear** number of heavy heads is affordable if the far tickets occupy only a bounded number of bands. The remaining local-repair term still matters. There is no general linear-time claim.

## A threshold operation on a Fibonacci heap

Maintain one far handle per head. Given a threshold, remove all $f$ entries below that threshold and return them in arbitrary order. A cached minimum handles the case $f=0$ in constant time. Otherwise use a stack of roots. Remove each encountered node below the cut and put its children on the stack. Any other encountered node is a root of a surviving subtree by heap order. Clear its mark and consolidate the surviving roots by rank once at the end.

For a heap of size $R$, this costs $O(f\log(4R/f))$ amortized when $f>0$. To check this bound put $\rho=3/2$. For a subtree rooted at $v$ with $S$ nodes, let $d(u)$ be current child count. Then

$$
\sum_{u\text{ in the subtree}}\rho^{d(u)}\le 4S-3\rho^{d(v)}.
$$

For a leaf this is equality. For a node of rank $p\ge1$, list its current children in link order for the analysis. The $i$-th child has rank at least $\max(0,i-2)$ since at most one child can be lost while attached. The sum of the children's rank powers is consequently at least $(4/3)\rho^p-1$. Inserting that bound into the inductive estimates for the child subtrees proves the inequality. The physical child arrays do not have to stay in link order.

The rank powers of all nodes thus sum to at most $4R$. Concavity of logarithms bounds the total rank of any $f$ removed nodes by $f\log_\rho(4R/f)$. The usual Fibonacci-heap potential pays for scanning the old roots. Newly exposed roots number at most the total removed rank. Consolidation leaves $O(\log(R+1))$ roots and cannot increase the number of marks. This last logarithmic charge fits in the stated bound also for $f=1$. The ordinary insert and decrease-key costs remain constant amortized.

## Why the distance spread pays

Use the earlier unsorted waves and local repair unchanged. Include a candidate only when it is at most $D$. All optimal paths have all prefixes below or equal to the cap because lengths are nonnegative. A path used to compute the cap guarantees one such path to every reachable vertex. In particular this guard also bounds obsolete far keys, which cannot be bounded using final distances alone.

A band beginning at $b$ takes every far ticket below $b+\Delta$ by one threshold operation. All such tickets belong to that band or are stale. The band begins a new search at the least remaining far key if there is no near ticket. The set of starting labels and all correctness arguments for the original bands therefore carry over. The cap preserves all optimal witnesses. The initial and final scans, bounded waves and total local-heap charges are still bounded by $O((1+K)M+P_{\Delta,K})$.

If $f_i$ tickets leave the far heap in each of $J$ nonempty batches and $F'=\sum_i f_i$, there are never more than $F'$ entries at once, and $F'\le F_\Delta$. For an interrupted attempt use the total number ever inserted in that attempt as an upper bound on heap size, and regard remaining tickets as one unused batch. Concavity gives

$$
\sum_i f_i\log(4F'/f_i)\le F'\log(4J)
$$

for the completed case with $J>0$. A run with no far ticket costs no extraction work. Disjoint intervals of width $\Delta$ containing far tickets start in $[0,D]$, so $J\le1+D/\Delta$ and $J\le r$. This proves the new far charge.

## Choosing the width without division of weights

Try integer budgets $B=tM$ for $t=1,2,4,\ldots$ and use $K'=4t$. Abort a trial when its bit-length charges for local repair would exceed $B$, as in the earlier algorithm.

By doubling $g$ at most $M$ times, find the least $q$ with $2^qg\ge D$, storing the powers. Let $j_*$ be the smallest power of two at least $L$. Try $j=1,2,4,\ldots,j_*$. If the doubling test fails, try only $j_*$. For every tried $j$ compute

* $A_j=\lfloor4B/j\rfloor$ using integer indices.
* $t_j$ equal to the $(A_j+1)$-st largest per-head maximum incoming weight, or $g$ if $A_j\ge r$. Missing incoming lists have maximum zero.
* $p_j=2^{\max(0,q-j)}g$ for $j<j_*$, and $p_{j_*}=g$.

Use $\Delta'=\min_j\max(g,t_j,p_j)$. Select the needed ranks in linear total time by breaking ties on vertex index and retaining just the larger $A_j$ entries after each selection. Subsequent selected ranks decrease geometrically.

At the minimizing $j$ at most $A_j$ heads are heavy. For $j<j_*$ we have $D\le2^j\Delta'$, so their total cost is $O(A_jj)=O(B)$. At $j_*$ the bound follows from $L\le j_*$. Thus even an aborted trial costs $O(B)$.

For a competitor $\Delta$ with $F_\Delta\lambda(\Delta)\le B$ choose $j_*$ if $\lambda=L$, otherwise the least power of two at least $\lambda+1$. Then $j\le 3\lambda$, so $t_j\le\Delta$. If $p_j>g$, minimality of $q$ gives $p_j<2^{1-j}D\le\Delta$. Thus $\Delta'\le\Delta$. Once $K'\ge K$ and $B\ge2P_{\Delta,K}$ as well, the monotone overlap bound from the earlier argument ensures success. Summation over doubling budgets gives the claimed time. Arrays and heaps take $O(M)$ space.

## Local components and arithmetic

Use the earlier BFS filter and compute strongly connected components of the retained graph in topological order. A singleton simply propagates its best incoming label. For a larger component $C$, let $e(v)$ be the best offer from already settled components, and let $a_0$ be the minimum offer, attained at $x$. From $x$ obtain path lengths $U_C(v)$ inside the component in BFS order. Discard any incoming offer above $a_0+U_C(v)$. Use $D_C=\max_v U_C(v)$ as the local cap.

Introduce a virtual source with one arc per remaining finite offer of formal weight $e(v)-a_0$. This is nonnegative. No path can leave a component and reenter it. Thus the final distance to a vertex of $C$ is $a_0$ plus its virtual-source distance. A formal difference is a pair of real numbers, added componentwise and compared by cross-addition. Every local path uses exactly one virtual arc, so its stored second coordinate equals $a_0$. Its first coordinate already is the desired absolute distance. No subtraction on reals is necessary.

The total cost is $O(n+m)$ plus the sum of the optimized nonconstant terms for the virtual-source graphs. The sum of the local graph sizes is linear in $n+m$. The component version can incur extra long virtual arcs. The global version is also available with `split=False`. The implementation chooses the component version by default.

## Example and checks

In [mixed(k)](check.py) shorten the unit chain to $\lceil k/\log_2 k\rceil$ steps while retaining the two independently permutable sets of $k$ leaves. The prior single-scale implementation still pays for sorting one set. At width at most $5k$ the source leaves enter the far heap. Above $5k$ the other branch fits inside the first band and its leaves require local repair after the automatic $O(\log k)$ waves. Either outcome reveals one of the independent orders.

For the new **global** bound choose $\Delta=k$, $K=1$. Only chain vertices can have a cheap two-edge suffix. There are $O(k/\log k)$ of them. The overlap charge is $O(k)$ and $D\le11k$, so the far cost is linear as well. This example isolates the batching improvement. Topological order alone would also solve the example.

For $k=4096$ the [test](check_scaled.py) has 8,535 vertices. The previous implementation made three attempts. In its final attempt it removed 4,096 far tickets individually and extracted 3,299 local repair keys. With component splitting disabled the new solver removed 8,192 far tickets in 32 batches and extracted 333 local repair keys in its only attempt. These are operation counts, not elapsed time.

Run `python -B -m experiments.sssp_research.linearclasses.check_scaled`. The suite checks 13,890 graph/source cases in three modes, 150 randomized heaps, 360 automatic width selections against direct order statistics and one extraction of 4,096 tickets. Exact rational weights, zero cycles, parallel edges and an extreme length ratio are included. Experimental checks cannot establish the bound or novelty.
