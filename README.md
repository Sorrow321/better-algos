# Algorithm research highlights

We selected 18 results from [724 catalogue algorithms](https://github.com/Sorrow321/algos/tree/5de088be0a3282f95ed35ed513f59da947daa095). The table ranks them by our assessment of novelty, starting with new constructions, then input-specific improvements and shorter implementations. Scientific priority remains unverified.

[Before and after](#before-and-after) · [Shortest paths](#shortest-paths-under-investigation) · [Measured runtimes](#measured-runtimes) · [Verification](evidence/README.md) · [Run locally](#run-locally)

## Before and after

Each problem links to the reasoning. **Before** and **After** link to the code being compared. Bounds describe running time unless the row names another metric. The last four rows measure code size.

| # | Problem | Before | After | What changed |
| ---: | --- | --- | --- | --- |
| 1 | [Nonattacking kings](notes/kings.md#compressed-rows) | [Row masks](baselines/row_mask_dp.py)<br>$\Theta(\varphi^w)$ masks<br>$\varphi\approx1.618034$<br>17,711 at $w=20$ | [Compressed rows](methods/packed.py)<br>$\Theta(\rho^w)$ coordinates<br>$\rho\approx1.543689$<br>7,497 at $w=20$ | The exponent $w=\min(n,m)$ is the shorter side of the board. At width 20, the solver carries **58% fewer entries** from one row to the next. |
| 2 | [Subtree frequency thresholds](notes/structure.md#subtree-frequency-thresholds) | [DSU on tree](checks/thresholds.cpp)<br>$O(n\log n+q)$ | [C++](methods/cf375d.cpp) · [Python](methods/frequencies.py)<br>$O(n+q)$ | Two updates per merge remove the log factor. Each of the $q$ offline queries can set its own threshold. Requires a static tree and dense color IDs on a word RAM. |
| 3 | [Kings near maximum occupancy](notes/kings.md#near-saturation) | [Row DP](baselines/row_mask_dp.py)<br>$2^{O(w)}N^{O(1)}$ | [Interpolation](methods/dense.py)<br>$2^{O(d)}(\log N)^{O(1)}$ | On odd-by-odd boards, the exponential term depends on the deficit $d$ from maximum occupancy instead of the shorter side $w$. Bit time, with $N=n+m+2$. |
| 4 | [Maximum-sum rectangle](notes/adaptive.md#maximum-sum-rectangle) | [Band scan](baselines/maximum_sum_rectangle.py)<br>$O(m^2n)$ | [Sweep](methods/turns.py) · [C++](methods/turns.hpp)<br>$O(mn+S)$ | Process sign changes $S$ across row bands. Expected linear time in the area for bounded IID entries of fixed nonzero mean, with $m\le n$. |
| 5 | [Range-edge shortest paths](notes/adaptive.md#interval-edges) | [Segment trees](baselines/range_edge_graph.py)<br>$O((n+q\log n)\log n)$ | [Grouped Dijkstra](methods/ranges.py)<br>$O(n\log n+q)$ | One search with $q$ nonnegative rules. Grouping removes logarithmic work per rule and also supports intervals at both ends. |
| 6 | [Nearest marked vertex](notes/adaptive.md#marked-vertices) | [Centroid tree](baselines/centroid_tree.py)<br>Build $O(n\log n)$<br>Operation $O(\log n)$ | [Compressed tree](methods/marked.py)<br>Build $O(n)$<br>Operation $O(\log(\kappa+2))$ | Operations depend on the minimum separator size $\kappa$ between declared mark and query sites. Marks are permanent. |
| 7 | [Triangulation](notes/structure.md#run-contraction) | [Burst Balloons](baselines/burst_balloons.py) · [Matrix chains](baselines/matrix_chain_multiplication.py)<br>$O(n^3)$ | [Run contraction](methods/triangles.py)<br>$O(n+r^3)$ | Only $r$ runs of equal weights enter the cubic step. Linear when $r^3\le n$. Preserves matrix-chain reconstruction. |
| 8 | [Strange Printer](notes/adaptive.md#strange-printer) | [One interval DP](baselines/strange_printer.py)<br>$O(n^3)$ | [Split into cores](methods/printer.py)<br>$O(nH^2)$ | Run the same cubic solver on smaller strings of length at most $H$. For fixed $H\ge1$, total time is linear. |
| 9 | [Exact edit distance](notes/extensions.md#exact-edit-distance) | [Wavefront](methods/reference.py)<br>34.37 ms | [Hybrid](methods/aligned.py)<br>3.83 ms | **8.97× faster** on a synthetic log with 360 edits. Certified matches split the alignment. Worst-case time stays quadratic. |
| 10 | [Range MEX](notes/extensions.md#range-mex) | [Offline batch](methods/offline_mex.py)<br>$O((n+q)\log\log(n+4))$ | [Online index](methods/tile_mex.py)<br>$O((n+q)(1+C))$ | Total for $q$ queries including construction. A bounded number $C$ of monotone chains gives linear setup and constant time per query. |
| 11 | [Sliding median](notes/adaptive.md#rolling-median) | [Lazy heaps](baselines/sliding_window_median.py)<br>Time $O(n\log n)$<br>Space $O(n)$ | [Band and heaps](methods/rolling.hpp)<br>Time $O(n\log(k+1))$<br>Space $O(k)$ | Worst-case bounds for width $k$, excluding output. Expected time drops to $O(n)$ for finite IID data. The method looks ahead up to $9k$ positions. |
| 12 | [Smallest pair sums](notes/adaptive.md#sorted-pair-sums) | [Merge rows](baselines/k_smallest_pair_sums.py)<br>$O(K\log(L+1))$ | [Group equal sums](methods/frontier.py)<br>$O(K+D\log(D+1))$ | For $K$ pairs, $L$ is the smaller of $K$ and the first list length. The variant groups by $D$ distinct output sums. Expected time, $O(K)$ space. |
| 13 | [Sparse matrix product](notes/structure.md#sparse-differences) | [Sparse rows](baselines/sparse_matrix_multiplication.py)<br>2,985,984 products | [Finite differences](methods/differences.py)<br>1,251 products | Scalar multiplications on a 144 × 144 piecewise-affine input. Including recovery, the Python variant ran **4.88× faster**. |
| 14 | [K shortest walks](notes/extensions.md#sorted-walks) | [One heap](methods/ranked.py#L39)<br>$O(K\log(K+1))$ | [Queue heads](methods/ranked.py#L11)<br>$O(K\log(R+2))$ | Sorted output after identical preprocessing. $R$ is the longest strictly decreasing subsequence length of inserted costs. |
| 15 | [Level ancestor](notes/extensions.md#ancestor-snapshots) | [Ladders](baselines/level_ancestor_ladder.py)<br>41 lines | [DFS snapshots](methods/level_ancestor.py)<br>28 lines | **13 lines saved.** Same $O(n\log n)$ build and space, $O(1)$ queries. |
| 16 | [Ordered set](notes/structure.md#regrouping-an-ordered-set) | [Red-black tree](baselines/red_black_tree.py)<br>101 lines | [Regrouped 2–3 tree](methods/regroup_tree.py)<br>53 lines | **48 lines saved.** One rule for insertion and deletion. Membership and updates remain worst-case $O(\log n)$. |
| 17 | [Segment Tree Beats](notes/extensions.md#segment-tree-beats) | [Two traversals](baselines/segment_tree_beats.py)<br>55 lines | [Shared traversal](methods/beats.py)<br>43 lines | **12 lines saved.** Range caps stay amortized $O(\log n)$ and queries stay $O(\log n)$. |
| 18 | [Strassen multiplication](notes/extensions.md#strassen) | [Block formulas](baselines/strassen.py)<br>43 lines | [Signed table](methods/strassen.py)<br>25 lines | **18 lines saved.** Same seven recursive products and $O(n^{\log_2 7})$ arithmetic cost. |

## Shortest paths under investigation

For directed graphs with nonnegative real weights take $L=\log_2(n+2)$ and $m=\Theta(nL^{1/4})$. These are proposed time bounds in the comparison-addition model with integer indexing. We list them separately from the 18 highlights because the analysis depends on a recent preprint and has not been independently verified in full.

| Problem | Before | After | What changed |
| --- | --- | --- | --- |
| [All distances from one source](experiments/sssp_research/README.md) | [Duan et al.](https://doi.org/10.4230/LIPIcs.ICALP.2026.81) $O(nL^{3/4})$ | [Colored search](experiments/sssp_research/colored/solver.py) $O(nL^{7/10}(\log L)^{1/5})$ | [Compare competing paths in groups](experiments/sssp_research/colored/refinement.md) and keep one heap entry per destination. |
| [Same task with few local conflicts](experiments/sssp_research/guarded/README.md) | [Colored search](experiments/sssp_research/colored/solver.py) $O(nL^{7/10}(\log L)^{1/5})$ | [Guarded search](experiments/sssp_research/guarded/solver.py) $O(nL^{5/8})$ | Requires a bound on disjoint conflicts. It holds with high probability for [random links between prescribed small blocks](experiments/sssp_research/guarded/blocks.md), even with adversarial orientations and weights. |

[Run the checks](experiments/sssp_research/README.md#reproduce) · [Reference Dijkstra](baselines/dijkstra.py) · [Limits of the approach](experiments/sssp_research/README.md#what-obstructs-a-general-improvement)

## Measured runtimes

Each row compares two implementations on the **same input**. Times are archived medians in milliseconds. A speedup above 1× means the variant finished faster. Ratios use the values in the linked CSV files before display rounding.

| Workload | Before (ms) | After (ms) | Speedup |
| --- | ---: | ---: | ---: |
| [Subtree thresholds · DSU vs. packed counters, 100,000 nodes, 12 colors](evidence/thresholds.csv) | 2.314 | 10.349 | 0.22× |
| [Rectangle · Kadane vs. sweep, 344 × 403 terrain at threshold 516](evidence/rectangle.csv) | 18.101 | 1.243 | **14.57×** |
| [Rectangle · Kadane vs. sweep, 768 × 768 noise, mean -3](evidence/scaling.csv) | 150.666 | 6.601 | **22.82×** |
| [Rectangle · Kadane vs. sweep, 768 × 768 noise, mean 0](evidence/scaling.csv) | 181.618 | 220.754 | 0.82× |
| [Balloons · optimized cubic DP vs. contraction, 168 balloons in 12 runs](evidence/selected.csv) | 58.153 | 0.384 | **151.44×** |
| [Edit distance · wavefront vs. hybrid, synthetic log with 360 edits](evidence/selected.csv) | 34.370 | 3.830 | **8.97×** |
| [Edit distance · wavefront vs. hybrid, periodic shift](evidence/selected.csv) | 0.540 | 0.550 | 0.98× |
| [Median · indexed heaps vs. band, Gaussian noise, width 32,769](evidence/median.csv) | 41.610 | 3.469 | **11.99×** |
| [Median · indexed heaps vs. band, noisy sine, width 4,096](evidence/median.csv) | 21.791 | 23.681 | 0.92× |
| [50,000 pairs · heap vs. grouping, arithmetic progressions](evidence/pairs.csv) | 32.776 | 5.667 | **5.78×** |
| [50,000 pairs · heap vs. grouping, scattered values](evidence/pairs.csv) | 24.836 | 40.202 | 0.62× |
| [Product · sparse rows vs. differences, piecewise-affine data](evidence/products.csv) | 139.837 | 28.635 | **4.88×** |
| [Product · sparse rows vs. differences, random sparse data](evidence/products.csv) | 0.442 | 1.179 | 0.37× |

## Comparison notes

- **Kings.** Row 1 measures the number of entries carried between rows. The bases satisfy $\varphi=(1+\sqrt{5})/2$ and $\rho^4=\rho^3+2$, with $\rho>1$. For a board of height $h\ge w$ and a target of $k$ kings, the baseline checks $\Theta(\varphi^{2w})$ pairs of masks during setup and performs $O(h(k+1)2^w)$ additions. The [compressed solver](notes/kings.md#compressed-rows) uses $O(hw\rho^w)$ operations on packed integers whose bit length grows with board area and $k$. [General polynomial time remains open](notes/kings.md#recurrence-barrier).
- **Matching the task.** The [original subtree code](baselines/dsu_on_tree.py) finds a mode. Row 2 compares two implementations of the same threshold queries. Rows 9, 10 and 14 use more specific controls than the catalogue’s [edit-distance DP](baselines/edit_distance.py), [offline MEX sweep](baselines/range_mex.py) and [repeated Dijkstra](baselines/k_shortest_walks.py).
- **Shared assumptions.** Row 5 compares the supported point-to-range and range-to-point rules. Even with a Fibonacci heap on both sides, the segment-tree method takes $O((n+q)\log n)$ against $O(n\log n+q)$ for the grouped method. Row 14 charges both methods the same $O(m+n\log(n+1))$ preprocessing for $m$ edges and $n$ vertices. Dictionary operations use the expected constant-time model.
- **Code size.** The [line counter](checks/lines.py) includes imports and required helpers. It excludes tests, examples, comments, docstrings and blank lines. See the [pinned originals](baselines/README.md) and [verification guide](evidence/README.md).

## Run locally

Use Python 3.10 or later. The following commands require only the standard library.

```sh
python -B verify.py
python -B checks/lines.py
python -B methods/packed.py 8 8 8
```

The final command prints `119138166`. The [verification guide](evidence/README.md) also covers the optional C++17 and Lean checks.

[MIT license](LICENSE)
