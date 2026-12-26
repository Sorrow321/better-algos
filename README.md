# Algorithm research highlights

Eighteen results from a review of [724 Python algorithms](https://github.com/Sorrow321/algos/tree/5de088be0a3282f95ed35ed513f59da947daa095). Each row links to the original code, an explanation of the change and a runnable implementation. All three are available in this repository.

**How to read the ranking.** The order reflects our judgment of how much new algorithmic work each result contains. We give the most weight to a distinct construction with a general guarantee, then to results that exploit a measurable property of the input, then to shorter implementations of established methods. The first four are our strongest candidates for a literature review. Publication priority remains unverified.

[Verification guide](evidence/README.md) · [Pinned source files](baselines/README.md) · [Limits of the kings result](notes/kings.md#recurrence-barrier)

## Results by novelty

| Rank | Original algorithm | What changed | Result and scope |
| ---: | --- | --- | --- |
| 1 | [Nonattacking kings](baselines/row_mask_dp.py) · one state per legal row | [Compress row compatibility](notes/kings.md#compressed-rows) and stream the next row in reverse. | [Exact counts](methods/packed.py) for every rectangle and every $k$. The exponential base in the shorter side drops from $\varphi\approx1.618034$ for cell DP to $\rho\approx1.543689$. |
| 2 | [DSU on tree](baselines/dsu_on_tree.py) · subtree mode | [Merge same-color groups](notes/structure.md#subtree-frequency-thresholds) with two threshold updates per merge. Each query chooses its own $k$. | [C++](methods/cf375d.cpp) · [Python](methods/frequencies.py) · $O(n+q)$ time and space for offline queries on a static tree with dense colors on a word RAM. |
| 3 | [Kings near maximum occupancy](baselines/row_mask_dp.py) · width-based row DP | [Encode holes and shift runs](notes/kings.md#near-saturation) and interpolate in the board dimensions. | [Odd-by-odd solver](methods/dense.py) takes $2^{O(d)}\operatorname{poly}(\log(n+m+2))$ bit time for deficit $d$. Eventual polynomial of total degree $3d$. |
| 4 | [Maximum-sum rectangle](baselines/maximum_sum_rectangle.py) · $O(m^2n)$ band scan | [Track sign changes](notes/adaptive.md#maximum-sum-rectangle) by watching pairs of column prefixes exchange order. | [Python](methods/turns.py) · [C++](methods/turns.hpp) · $O(mn+S)$ for $S$ band sign changes, $m\le n$. Expected linear time in the area for bounded IID entries of fixed nonzero mean. |
| 5 | [Range-edge shortest paths](baselines/range_edge_graph.py) · point-to-range and reverse | [Cover both endpoints](notes/adaptive.md#interval-edges) with a constant number of pieces and queue whole groups. | [Interval-to-interval solver](methods/ranges.py) takes $O(q+n\log n)$ time and $O(q+n)$ space for $q$ nonnegative rules. Linear when $q\ge n\log n$. |
| 6 | [Nearest marked vertex](baselines/centroid_tree.py) · $O(n\log n)$ build | [Compress a minimum separator](notes/adaptive.md#marked-vertices) of size $\kappa$ between possible sites and clients. | [Index](methods/marked.py) builds in $O(n)$ with $O(\log(\kappa+2))$ per operation for declared endpoints and permanent marks. |
| 7 | [Burst Balloons](baselines/burst_balloons.py) and [matrix chains](baselines/matrix_chain_multiplication.py) · cubic interval DP | [Contract equal runs](notes/structure.md#run-contraction) with two endpoint bits per interval to recover the missing triangle weights. | [Shared solver](methods/triangles.py) takes $O(n+r^3)$ time and $O(n+r^2)$ space for $r$ runs. Handles signed balloon weights and reconstructs multiplication order. |
| 8 | [Strange Printer](baselines/strange_printer.py) · cubic DP | [Prove an exact contraction](notes/adaptive.md#strange-printer) when a block interacts with the outside through its two endpoint letters. | [Decomposition](methods/printer.py) costs $O(n+\sum_i T(h_i))$ including a solver of cost $T$ on cores of length $h_i$. Linear for bounded core sizes. |
| 9 | [Exact edit distance](baselines/edit_distance.py) · quadratic DP | [Certify simultaneous cuts](notes/extensions.md#exact-edit-distance) in a chain of matches, then realign the unresolved parts. | [Hybrid](methods/aligned.py) on a 360-edit log reduced [wavefront](methods/reference.py) time from 34.37 to 3.83 ms. Worst case stays quadratic. |
| 10 | [Range MEX](baselines/range_mex.py) · offline queries | [Group consecutive occurrences](notes/extensions.md#range-mex) into $C$ monotone chains of occupied grid squares. | [Online index](methods/tile_mex.py) builds in $O(n(1+C))$ and answers in $O(1+C)$. Large $C$ can make the batch fallback preferable. |
| 11 | [Sliding median](baselines/sliding_window_median.py) · two lazy heaps | [Sort a narrow value band](notes/adaptive.md#rolling-median), certify ranks by counting, and fall back to heaps. | [C++ kernel](methods/rolling.hpp) takes expected $O(n)$ on finite IID data, worst-case $O(n\log(k+1))$, with up to $9k$ lookahead. |
| 12 | [Smallest pair sums](baselines/k_smallest_pair_sums.py) · merge sorted rows | [Bound the candidate set](notes/adaptive.md#sorted-pair-sums) by $\lceil81K/64\rceil$ and group equal sums. | [Sorted output](methods/frontier.py) in expected $O(K+D\log(D+1))$ for $K$ pairs with $D$ distinct sums. Uses $O(K)$ space. |
| 13 | [Sparse matrix product](baselines/sparse_matrix_multiplication.py) · match nonzero factors | [Choose difference orders](notes/structure.md#sparse-differences) for each factor and recover the product by prefix sums. | [Integer product](methods/differences.py) in expected $O(n^2)$ arithmetic operations for square inputs with bounded affine pieces per left column and right row. |
| 14 | [K shortest walks](baselines/k_shortest_walks.py) · repeated Dijkstra pops | [Group sidetrack candidates](notes/extensions.md#sorted-walks) into monotone queues, keeping only their heads in the heap. | [Sorted lengths](methods/ranked.py) in $O(K\log(R+2))$ after preprocessing. $R$ is the longest strictly decreasing subsequence length of inserted keys. |
| 15 | [Level ancestor](baselines/level_ancestor_ladder.py) · ladders and jumps | [Save short DFS stack tails](notes/extensions.md#ancestor-snapshots) at power-of-two boundaries. | [41 → 28 lines](methods/level_ancestor.py). Same $O(n\log n)$ build and space, $O(1)$ queries. |
| 16 | [Red-black ordered set](baselines/red_black_tree.py) · rotations and recoloring | [Use one regrouping rule](notes/structure.md#regrouping-an-ordered-set) for insertion and deletion in a leaf-oriented 2–3 tree. | [101 → 53 lines](methods/regroup_tree.py). Membership and updates stay worst-case $O(\log n)$. Updates allocate temporary nodes. |
| 17 | [Segment Tree Beats](baselines/segment_tree_beats.py) · separate traversals | [Unify traversal](notes/extensions.md#segment-tree-beats) for range caps, sums and maxima. | [55 → 43 lines](methods/beats.py). Amortized $O(\log n)$ caps and $O(\log n)$ queries. |
| 18 | [Strassen multiplication](baselines/strassen.py) · explicit block formulas | [Encode signed quadrants](notes/extensions.md#strassen) in a table and reuse a linear-combination helper. | [43 → 25 lines](methods/strassen.py). Same seven recursive products and $O(n^{\log_2 7})$ arithmetic cost. |

## What the headline numbers mean

**Kings.** The original file enumerates compatible row pairs. The stronger comparison in row 1 uses the number of legal masks in a cell-by-cell DP. At width 20 there are 17,711 legal masks. The compatibility matrix has rank 6,290, and the [implementation](methods/packed.py) carries 7,497 coordinates between rows. Packed integers grow with the board and the requested degree. General polynomial time remains open in this project.

**Subtree queries.** The catalogue computes a mode. Row 2 extends the task to counting all colors that meet a query-specific frequency threshold. A comparable DSU implementation takes $O(n\log n+q)$. On a [100,000-node test with 12 colors](evidence/thresholds.csv), it was faster than the linear prototype, 2.31 versus 10.35 ms.

**Evidence.** The ranking separates algorithm design from code size. A faster time on one input supports a performance claim only for that experiment. A proof sketch describes the intended guarantee, and tests cover finite cases. The [measurement notes](evidence/README.md) identify comparison programs, losses and the scope of formal verification.

## Run locally

Use Python 3.10 or later. The following commands require only the standard library.

```sh
python -B verify.py
python -B checks/lines.py
python -B methods/packed.py 8 8 8
```

The final command prints `119138166`. The [verification guide](evidence/README.md) also covers the optional C++17 and Lean checks.

[MIT license](LICENSE)
