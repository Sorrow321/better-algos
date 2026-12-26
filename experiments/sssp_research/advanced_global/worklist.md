# What a selectable heap changes in the bounded recursion

We tried to reduce the $Dt$ term of the [colored proposal](../colored/refinement.md). Here $D$ is the routing degree, $t$ the rank-growth parameter and $N$ the number of routing vertices. This note gives two barriers to specific queue substitutions. Both use abstract queue traces. Neither proves that a graph realizes the whole trace, nor that a superlinear bound is necessary for shortest paths.

## When the replacement is easy

For one active, non-pausing call use a [Sandlund–Zhang selectable Fibonacci heap](https://arxiv.org/abs/2011.11772). Insertion, decrease-key by handle and melding are amortized constant time. Extracting the smallest $M$ records and exposing the new minimum costs amortized $O(M\log(2+p/M))$ at size $p\ge M$. Exhausting a smaller heap costs linear time in its size. Under the placement ceilings of [GZ Appendix E.2](https://arxiv.org/html/2611.26453v2#A5.SS2), the logarithm is $O(t)$ for a full pull. Thus many decreases **within the same call** are cheap.

There are two separate issues.

1. A child may insert a vertex with a key strictly below its bound while the paused parent still holds a larger key for that vertex. Transferring ownership by decreasing the parent key alone does not place the item in the child's heap. The old parent copy needs cancellation, possibly across several paused ancestors. A single global heap would replace the local $p$ in the logarithm by a potentially much larger number.
2. Fewer comparisons for decreases do not reduce the number of actual pulls or the total cost of local searches. [GZ equation (44)](https://arxiv.org/html/2611.26453v2#A5.SS1) allows each repeated small exhausted root to be charged to a distinct incoming edge. The bound on that count is still $O(ND+N\ell/t)$ at depth $\ell$. The colored method pays up to order $t$ for an exhausted search of size close to $k$. Improving the queue alone leaves this second $NDt$ term.

## Eager batch deletion by exposing children

Take $M$ as the parent's pull size. Suppose a paused parent must cancel $x=DM$ old records on a child's return. This is within the numerical output budget of a level-$j-1$ child in GZ, since $H_{j-1}/M=t^2/16$ and $D=o(t^2)$ at the density of interest. Consider a parent holding $p$ records where $p/M=2^{\Theta(t)}$.

In a consolidated forest of exact binomial trees there are precisely $\lfloor p/2^r\rfloor$ nodes of degree at least $r$. A tree of rank $i\ge r$ contains $2^{i-r}$ such nodes, by induction on $i$, and all trees of lower rank together hold fewer than $2^r$ nodes. Choose the $x$ highest-degree nodes, breaking ties arbitrarily. They form an ancestor-closed set because degree strictly increases up parent edges. Their minimum degree is at least $r=\lfloor\log_2(p/x)\rfloor$. At most $x-1$ child links stay inside the set. At least $x(r-1)$ distinct surviving children must therefore be exposed as new roots by an implementation that emits each boundary child.

This is $\Omega(xt)$ work when $D$ is polynomial in $t$. The same calculation tolerates extra unconsolidated low-rank root lists as long as at most half the vertices reside in trees below the chosen rank. For instance, a polynomial-in-$t$ number of extra roots per rank merely reduces the usable rank by $O(\log t)$.

This configuration can recur in the abstract data structure. Insert $p_0=M2^t$ items, alternate genuine $M$-pulls with cancellation batches of size $x$, and take the highest-degree set immediately after each pull. Use ordinary consolidation after the removals, linking equal-rank roots. A genuine prefix in heap order and the prescribed cancellation set are both ancestor-closed. Neither cuts any surviving interior subtree, so all surviving trees remain binomial. Until the size drops below $p_0/2$, each cancellation costs $\Omega(xt)$ and there are $\Theta(p_0/x)$ such batches. Total work is $\Omega(p_0t)$ even though only $O(p_0/D)$ items were genuinely pulled. This argument concerns explicit child exposure. A data structure that splices whole child lists and avoids inspecting their members need not incur that cost.

## Leaving ghosts and physically extracting them in order

Consider a queue that finds the live prefix by repeatedly extracting consecutive batches of $M$ smallest **physical** records, discarding stale records after extraction. Mark $x=DM$ records stale for each future live batch of size $M$. Let $J=2^{\lfloor t/2\rfloor}$ be the number of such batches. Place the live batches at fixed ordered keys and interleave exactly $x$ distinct stale keys immediately before each batch. Randomly permute the $Jx$ stale key values among the known stale identifiers. No randomization of the algorithm is needed.

One trace of the physical extractions determines which stale identifiers were in each of the $J$ blocks. It allows at most $(x!)^J$ assignments of the stale values. Hence the worst-case number of bounded-branch comparisons is at least

$$
\Omega\left(\log\frac{(Jx)!}{(x!)^J}\right)=\Omega(Jx\log J)=\Omega(Jxt).
$$

One can spread the invalidations over a preliminary phase of $J$ pulls of live records smaller than every other record, canceling $x$ fixed identifiers per pull. The order of these invalidations is independent of the permutation. The obstruction persists. A structure that filters stale pointers before selecting the next physical prefix avoids this particular argument. For example, one bulk rebuild after the preliminary phase would suffice for this trace.

Both obstructions concern approaches to amortization. A successful replacement would need cheaper transfer across paused frames, or a stronger restriction on cancellations realized by shortest-path executions, together with a better source-origin or exhausted-search bound.

## Reproduction

Run `python -B -m experiments.sssp_research.advanced_global.check_worklist` from the repository root. The script represents exact binomial forests by their rank histograms. It checks the boundary count, the degree sum and the reconsolidated representation after each cancellation batch. At $D=4$ and $t=10,12,14,16$, the average numbers of boundary children exposed per canceled record were respectively 7.5, 9.5, 11.5 and 13.5. It does not simulate SSSP.
