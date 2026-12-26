# Two distance bands with exact repair

This is an adaptive exact SSSP algorithm for arbitrary directed multigraphs with finite nonnegative real weights. It improves the bound for a class of instances on which our earlier [filtered repair algorithm](../adaptive/README.md) sorts a linear number of keys. The unrestricted worst case of this method remains $O(m+n\log(n+1))$.

The design combines distance bands, bounded synchronous relaxations and a correction heap. Related methods include [Meyer and Sanders' Δ-stepping](https://doi.org/10.1016/S0196-6774(03)00076-2), [Goldberg's expected-time algorithm](https://doi.org/10.1137/070698774) and [Ramalingam and Reps' incremental repair](https://doi.org/10.1006/JAGM.1996.0046). The result under investigation is an instance bound using final same-band suffixes, local overlap, long-edge heads and automatic choice of parameters. Priority has not been established.

## Main result

Use [the BFS-based lower and upper estimates](../adaptive/README.md) $L,U$. Discard unreachable tails, loops, arcs entering the source and arcs satisfying $L(u)+w(u,v)>U(v)$. This takes linear time and preserves every **simple** shortest path. Equality is retained. Write $M$ for $n$ plus the number of surviving arcs and $g$ for their minimum strictly positive weight, or one if none exists. Use exact real comparison and addition, and ordinary logarithmic-size integer words for indices and counters.

Consider any width $\Delta\ge g$ and any integer $K\ge0$. Define the following quantities on the retained graph.

* $F_\Delta$ counts distinct **heads** of arcs longer than $\Delta$.
* $Q_{\Delta,K}$ is the set of reachable vertices for which every simple shortest path uses at least $K+1$ edges and its final $K+1$ edges have total weight strictly less than $\Delta$.
* For $v\in Q_{\Delta,K}$, let $c(v)$ count vertices $u$ in that same set whose distances differ from $\delta(v)$ by strictly less than $\Delta$. Include $v$ itself. Set $P_{\Delta,K}=\sum_{v\in Q_{\Delta,K}}\log_2(1+c(v))$.

The algorithm needs no distance estimates from the caller and does not evaluate $Q$ or $P$. The proposed deterministic time and space bounds are

$$
O\left(n+m+\min_{\Delta\ge g,\, K\ge0}\left\{
KM+F_\Delta\log_2(n+1)+P_{\Delta,K}\right\}\right),
\qquad O(n+m).
$$

**Linear-time corollary.** For some constant $K$, suppose at most $O((m+n)/\log(n+1))$ heads have long incoming edges, and all but $O((m+n)/\log(n+1))$ reachable vertices have a shortest path with fewer than $K+1$ edges or final $K+1$ edges of cost at least $\Delta$. Then the algorithm runs in linear time. The second condition can be weakened to $P_{\Delta,K}=O(m+n)$. Even $Q$ of linear size is allowed if its vertices have bounded overlap at scale $\Delta$.

These conditions permit many zero edges, unboundedly large outliers, arbitrary degrees, and very long shortest paths. The claim is structural and requires no random distribution. It is enough to witness the path condition using a single shortest-path tree. In particular, a long light run elsewhere in the graph is harmless if there is a shortest path to the endpoint that avoids such a suffix.

## One fixed run

A band covers $[a,b)$ with $b=a+\Delta$, initially $a=0$. Keep an unsorted list of candidate tickets for this band, another for the next band, and a single indexed Fibonacci heap for more distant proposals. Store the best known path length $d(v)$ globally, initially zero at the source and infinity elsewhere. A ticket stores the immutable proposal as well as its vertex.

1. Start with the source ticket. At each band, move far-heap minima below $b$ into its ticket list. Ignore any ticket whose stored length is no longer $d(v)$. Strict updates ensure at most one valid ticket per vertex.
2. Perform $K$ synchronous waves from the valid tickets, relaxing only improvements strictly below $b$. After the first wave only tails changed in the preceding wave need scanning. Collect all proposals of one wave before applying them.
3. Scan the last changed tails once more, or the initial valid tickets if $K=0$. Put each strict improvement below $b$ into a second, local Fibonacci heap. Repeatedly extract its minimum and propagate improvements below $b$ using this heap until empty.
4. All vertices first reached below $b$ in this band are now final. Scan their outgoing arcs. For a strict improvement of length $x$ we have $x\ge b$. Append a ticket to the next band if $x<b+\Delta$. Otherwise insert or decrease its far-heap entry. A superseded far ticket can remain in the far heap. Its key is validated when popped.
5. Move to the next band. If its list is empty, jump directly to the far heap's minimum as the new $a$, or terminate if the heap is empty. A stale minimum may cause an empty band. Charge that band to its discarded ticket.

All decisions on weights are comparisons and additions. No floor on real weights, division, scaling of arbitrary reals, or addressing by a real weight is required.

## Correctness and the exact repair count

Inductively assume all reachable vertices of distance less than $a$ have been finalized. The globally best pending label among vertices outside the finalized region equals the next true distance. Indeed a first unfinalized vertex on an optimal path has an exact proposal from a finalized predecessor, or is the source. All tentative labels witness walks. This proves that jumps cannot skip unsettled reachable vertices, even if caused by stale tickets.

Call a vertex with true distance in $[a,b)$ a band vertex. Every band vertex has a shortest path made of an exact entry proposal and some number of internal edges. This follows by entering the band for the first time on that path, using nonnegativity. The entry is the source or a vertex reached across a band boundary from a finalized predecessor. Once in the band, every prefix on the remaining shortest path stays below $b$. Every newly accepted proposal below $b$ is to a band vertex, since finalized vertices have exact distances and cannot strictly improve.

After $K$ synchronous waves a band vertex has its exact label if and only if some shortest path has at most $K$ internal edges after first entry. This follows from the usual bounded-edge dynamic program, including exact initialization for entry vertices. A shortest walk found by the waves can be made simple by eliminating zero-cost cycles, which never increases its internal length. The converse follows by relaxing that path. The last changed frontier covers every remaining violating internal arc, since unchanged tails have already propagated their same labels and head labels only decreased.

Call the inaccurate band vertices *wrong*. For each wrong vertex take a shortest path and consider its last exact band vertex after the waves. There is at least one such vertex, the entry. The arc immediately following it has an exact proposal strictly improving its head and is handled by the last frontier scan. Along the remaining wrong suffix, the first unextracted vertex always has its exact key in the local heap once previous exact vertices were extracted. Thus the heap minimum is exact and cannot improve later, even with zero weights. In-place decreases during frontier initialization preserve these proposals. Every wrong vertex is eventually extracted. No accurate vertex ever enters this heap. This proves both correctness and the **exact** local extraction count.

For every wrong vertex, each shortest path has at least $K+1$ final internal edges. Their cost is strictly less than $\Delta$, so every wrong vertex belongs to $Q_{\Delta,K}$. If a band has $k_i$ wrong vertices, $c(v)\ge k_i$ for every such $v$. In particular

$$
\sum_i k_i\log_2(1+k_i)\le P_{\Delta,K}.
$$

The minimizing path need not be unique. The proof needs only one exact proposal among ties. A final traversal of tight arcs in the original graph constructs a shortest-path tree even with zero-cost cycles.

## Cost and automatic selection

For fixed parameters, the unsorted waves cost $O((K+1)M)$. Every scanned wave tail belongs to this band, and occurs at most once in a wave. The number of nonempty bands is at most $n$ and the total number of stale tickets and final scans is $O(M)$. Local heaps have $O(M)$ insertions and decreases in total. The amortized cost of extracting a minimum from an indexed [Fibonacci heap](https://doi.org/10.1145/28869.28874) of current size $h$ is $O(\log(1+h))$. Charge the integer bit length of $h$ per extraction, which lies between $\log_2(1+h)$ and $2\log_2(1+h)$ and is tabulatable for $h\le n$ in linear time. This bounds the aggregate local charge by $2P_{\Delta,K}$.

An offer reaching the far heap satisfies $\delta(u)+w\ge b+\Delta$ with $\delta(u)<b$. Thus $w>\Delta$. There is one handle per head. After a far ticket has been popped, its vertex is settled in or before that band, even if the ticket was stale. Hence there are at most $F_\Delta$ far extractions. No near entry can move back to the far heap because the near upper boundary never decreases and labels only improve. These facts give the fixed-run bound. The same argument bounds a prefix of the run if a local charge limit interrupts it, since Fibonacci-heap potential is nonnegative.

For automatic selection, try multipliers $t=1,2,4,\ldots$. In a trial let $B=tM$, $A=\lfloor B/\lceil\log_2(n+1)\rceil\rfloor$ and $K'=4t$. Compute the maximum incoming weight at each vertex, using zero for missing arcs. If $A<n$, choose $\Delta'$ as the larger of $g$ and the $(A+1)$-st largest of these $n$ values. Use [median-of-medians selection](../blocks.py) with vertex identifiers breaking ties. Otherwise set $\Delta'=g$. Thus $F_{\Delta'}\le A$. Abort a trial just before its local bit-length charges would exceed $B$. The wave, queue and abort costs are $O(B)$, even when it fails.

For comparison take any $(\Delta,K)$ from the theorem. Once $t$ is large enough that $K'\ge K$, $A\ge F_\Delta$ and $B\ge 2P_{\Delta,K}$, the trial width satisfies $\Delta'\le\Delta$. Shrinking the width and increasing the wave count can only remove vertices from $Q$ and shrink their overlap neighborhoods. Thus the trial finishes. Geometric growth bounds all trial costs together by $O(M+KM+F_\Delta\log(n+1)+P_{\Delta,K})$. Initial setup on the original graph is paid once. The same space is reused on restarts. Taking $K=0$ and $P\le n\log(n+1)$ recovers the conventional worst-case time bound.

## Examples and limit

* On the [earlier hard wheel](../adaptive/README.md), the alternative paths to the leaves have at most four edges. Taking $\Delta$ at least the maximum weight and $K=4$ proves linear time, regardless of how the distinct leaf weights are permuted. The previous implementation extracts them in sorted order. For 512 leaves, the old run extracted 512 heap keys and the new run extracted zero, including restarts.
* For an example with large shortest-path depth, take a long directed chain with repeating weights $0,0,1$. Add arbitrary arcs of weights in $[0,1]$ directed from later to earlier chain vertices. At $\Delta=1$, $K=2$, $F=0$ and $Q$ is empty. Any chain prefix of length at least three ends in three edges of total cost one. Arbitrary zero-cost cycles and merges are allowed.
* A counterexample to a universal linear bound for this implementation is `mixed(k)` in [check.py](check.py). Attach $k$ leaves to the source with arbitrarily permuted distinct real weights in $[10k,11k)$. Also take a unit chain of length $k$ from the source to a hub which has $k$ other leaves at arbitrarily permuted weights in $[k,2k)$. In any successful trial of width at most $5k$, the source leaves are extracted in sorted order by the far heap. Above $5k$ the whole hub branch is in the initial band. For sufficiently large $k$ the automatic schedule always terminates with $K'=O(\log k)<k$, since even the maximum possible local charge is $O(n\log n)$. Therefore the hub leaves are extracted in sorted order by the local heap. Both sets of weights may vary independently. There are $(k!)^2$ order pairs, and each comparison trace determines at least one whole ordering. Thus at least $k!$ traces are required and a worst case takes $\Omega(k\log k)$ comparisons. This is a DAG, so ordinary topological processing solves it in linear time. It is an obstruction only for the algorithm here.

## Reproduction

Run from the repository root with assertions enabled.

~~~powershell
python -B -m experiments.sssp_research.linearclasses.check
~~~

The deterministic suite includes 12,288 exhaustive cases on three vertices, 2,800 seeded random multigraph runs including exact rational weights, and the two contrasting examples above. In all 15,090 cases the distances agreed with the catalogue Dijkstra solver. A second oracle traverses the tight graph inside each band and checks that the exact set of vertices extracted for repair coincides with those whose shortest final suffix requires more than the allotted number of waves.

~~~python
from experiments.sssp_research.linearclasses.bands import shortest_paths, shortest_path_tree

graph = [[(1, 4), (2, 1)], [(3, 2)], [(1, 2)], [], []]
stats = {}
dist = shortest_paths(graph, 0, stats=stats)
parent = shortest_path_tree(graph, dist, 0)
# dist = [0, 3, 1, 5, inf]
~~~

The code assumes exact arithmetic. Use integers or `fractions.Fraction` for numerical experiments. Extremely different floating-point magnitudes can invalidate strict comparisons or make the width disappear on addition. Supply `width` and `rounds` to run one fixed trial. When both are omitted the automatic schedule is used. Stats record failed trials separately from the successful one. No practical wall-clock speedup or unrestricted improvement over the best known general SSSP bounds is claimed.
