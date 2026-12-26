# Indexes, exact cuts and shorter code

## Range MEX

The MEX of a slice is its smallest missing nonnegative integer. For a static array, a value missing from `[l,r)` either never appeared before `r`, never appears from `l` onward, or has consecutive occurrences at positions `p < l` and `t ≥ r`. The first two cases use prefix and suffix MEX arrays. The third asks for a minimum among points $(p,t)$ weighted by the repeated value.

The [online index](../methods/tile_mex.py) divides both axes into blocks of about half a machine word in positions. It covers occupied squares with $C$ chains, each nondecreasing in both coordinates. Within one chain, whole squares that qualify form a contiguous range. Only the boundary row and column require extra work. Their point sets fit in word masks. A precomputed extraction table aligns the two masks on their shared square in constant time. Thus the index takes $O(n(1+C))$ time and space to build and $O(1+C)$ time per query.

A large $C$ makes the index expensive. For online use, construct `TileIndex` and check `ready` before calling `query`. The batch function can switch to an [offline fallback](../methods/offline_mex.py) if the chain budget is exceeded. The [catalogue code](../baselines/range_mex.py) also requires the queries in advance.

Source — `experiments/sweep/core/tile_mex.py` and `experiments/faster/offline_queries/range_mex/claude_mex.py`.

## Exact edit distance

[Certified cuts](../methods/aligned.py) split a Levenshtein alignment only at exact matches that can coexist in an optimal solution. Partition the first string into disjoint words. Chain words that occur uniquely in the second string and merge consecutive matches into islands. Let $c_i$ count selected words on island $i$. In gap $j$, let $d_j$ be the exact local edit cost and $m_j$ the number of complete grid words absent from the entire second string. Put $p_j=d_j-m_j$.

Keep every island $i$ for which every interval $[l,r]$ containing it satisfies

$$
\sum_{u=l}^{r} c_u \ge \sum_{j=l}^{r+1} p_j.
$$

An alignment that skips a whole interval of islands has to damage each skipped word and each absent word. Disjointness makes these edits distinct. The inequality pays for replacing the skipped stretch by matched islands and optimal gap alignments at no extra cost. Two passes compute the minimum margin at each island. Recompute the gaps joined by uncertified islands.

The [reference wavefront](../methods/reference.py) took 34.37 ms on a synthetic log with 360 edits. The hybrid took 3.83 ms. A periodic shift took 0.54 and 0.55 ms respectively, while cuts alone took 16.54 ms. The hybrid tries a wavefront of up to eight edits first. General worst-case time stays quadratic for fixed word and grid sizes. Related work includes [locally consistent decompositions](https://arxiv.org/abs/2302.04475) and [edit-distance algorithms parameterized by the score](https://arxiv.org/abs/2302.04229).

Source — `experiments/round2/text/`, with local solvers from `experiments/sweep/strings_dp/strings_dp.py`. Times are archived three-run Python medians.

## Sorted walks

The [catalogue algorithm](../baselines/k_shortest_walks.py) pops each vertex up to $K$ times. The [variant](../methods/ranked.py) starts from [Eppstein’s sidetracks](https://www.ics.uci.edu/~eppstein/pubs/Epp-SJC-98.pdf). It returns lengths in sorted order, counting parallel arcs separately and allowing repeated vertices. All weights must be nonnegative. Unordered selection has different guarantees.

Each proposed length joins the first queue with a final key at most that length. Remember the tail even when the queue empties. Queue tails are strictly decreasing, so binary search finds the destination. Only nonempty queue heads compete in the global heap. The number of queues equals the length $R$ of the longest strictly decreasing subsequence of **inserted** keys. A decreasing subsequence needs separate queues, and each insertion in queue $i$ extends a witness from queue $i-1$.

With $n$ vertices and $m$ edges, preprocessing costs $O(m+n\log(n+1))$ under the heap assumptions. The next $K$ outputs take $O(K\log(R+2))$. Neighbor order and tie breaking affect $R$, which can grow with $K$. In the original three-vertex test, 262,657 distinct costs required only two heap heads. All other queued items still occupy space. The contribution here is the application of [queue decomposition](https://arxiv.org/abs/2207.02476) to the ordered enumeration step.

Source — `experiments/sweep/graphs/{ranked,paths,walks}.py`.

## Ancestor snapshots

The [compact index](../methods/level_ancestor.py) saves the last $3\,\mathrm{lowbit}(t)$ stack entries after each event of a depth-first traversal. For an ancestor $k>0$ edges up, round the entry time down to a multiple of $b=2^{\lfloor\log_2 k\rfloor}$. Fewer than $b$ events separate that snapshot from entry. The wanted ancestor was already on the stack, and its distance from the snapshot top is below $3b$. The saved tail contains it. Store the depth at each vertex to index the answer directly.

The sum of snapshot lengths is $O(n\log n)$ because the number of timestamps with low bit $2^j$ is $O(n/2^j)$. The [ladder implementation](../baselines/level_ancestor_ladder.py) has the same build and query bounds. The measured saving is 41 to 28 lines.

Source — `experiments/sweep/structures/compact.py`.

## Segment Tree Beats

The [variant](../methods/beats.py) keeps the maximum, second distinct maximum, maximum multiplicity and sum at each node. A cap strictly between the two maxima changes the sum by the drop in the maximum times its multiplicity. The same traversal now handles caps and read queries. It pushes the parent cap to each child before descent and recomputes the parent on return. Reads can change the internal representation.

The [original](../baselines/segment_tree_beats.py) and the variant both take amortized $O(\log n)$ per range cap and $O(\log n)$ per range sum/maximum query. One cap can still cost linear time. The measured saving is 55 to 43 lines.

Source — `experiments/sweep/structures/compact.py`.

## Strassen

The [compact multiplier](../methods/strassen.py) encodes seven products and four output combinations as tuples of signed quadrant indices. A single helper interprets each tuple. This removes separate addition, subtraction and block unpacking helpers from the [original](../baselines/strassen.py).

For maximum dimension $n$, padding and a fixed cutoff leave $O(n^{\log_2 7})$ arithmetic operations. Code falls from 43 to 25 lines, although the table of signs is harder to inspect than explicit formulas. [The regression suite](../verify.py) lowers the cutoff to force recursive execution even on small matrices.

Source — `experiments/sweep/core/simple.py`.
