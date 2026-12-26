# How input structure changes the work

## Subtree frequency thresholds

For each query `(v, k)`, count the colors occurring at least `k` times in the subtree rooted at `v`. The tree and colors stay fixed, and all queries arrive together. Each query can choose its own positive threshold. [Subtree Mode and Applications](https://arxiv.org/abs/2511.01376) gives linear algorithms for mode and a fixed number of top colors. The output here counts all colors meeting a threshold.

List each color’s occurrences in depth-first order. Adjacent occurrences meet at their lowest common ancestor. A stack processes these boundaries from descendants to ancestors. Merging groups of sizes `a ≤ b` subtracts one from thresholds `1…a` and adds one to `b+1…b+a`. Assign both changes to the ancestor. Two prefix readings isolate a subtree’s changes. For `k = 1`, also count the original singleton vertices.

Each time an occurrence belongs to the smaller group, its group size at least doubles. This gives `Σ min(a,H) = O(n log(H+1))`. Applying the bound at `H = n` and `H = Θ(log n)` pays for blocks of size `Θ(log n)` and subblocks of size `Θ(log log n)`. A partial subblock update changes several packed counters with a single addition. Flushing after a subblock’s worth of updates keeps the fields from overflowing and amortizes the unpacking cost. Dense integer colors and constant-time word operations give **O(n+q) time and space**.

On a nearly complete binary tree with 100,000 vertices, as many queries and 12 colors, [C++ medians](../evidence/thresholds.csv) were 10.35 ms for this method and 2.31 ms for DSU on tree. Both excluded shared tree preparation.

[C++](../methods/cf375d.cpp) and [Python](../methods/frequencies.py) come from `experiments/final_pass/thresholds/cf375d.cpp` and `experiments/final_pass/structures/frequencies.py`.

## Run contraction

Burst Balloons maximizes the sum of triangle weight products after adding a unit vertex at each end. Negating every matrix dimension turns minimum-cost matrix-chain multiplication into the same maximization. The construction also works for signed weights.

Contract each maximal run of equal weights to one vertex. If a run contains `p ≥ 2` copies of `x`, let `y` be its heaviest neighbor in the contracted triangulation. The lost triangles contribute at most `x²(y + (p−2) max(x,y))`. The last contraction needs an outside neighbor. The other triangles can use the run itself. A fan to the chosen neighbor attains the bound when `y ≥ x`. Otherwise, use one outside triangle and a fan inside the run.

Two bits per interval record which endpoints have received their bonuses. At a split, exactly one child pays the shared vertex. With `r` runs among `n` vertices this takes **O(n+r³) time and O(n+r²) space**, including reconstruction of the multiplication order. The worst case remains cubic.

For 168 balloons in 12 runs before padding, Python medians were 0.384 ms versus 58.153 ms for optimized cubic DP. This benchmark covers balloons only. For positive matrix dimensions, [Hu–Shing and related algorithms](https://arxiv.org/abs/2104.01777) already give faster general bounds.

[Implementation](../methods/triangles.py) from `experiments/final_pass/sequences/triangles.py`.

## Sparse differences

Suppose a dense column increases by a fixed amount across thousands of rows. Its second differences vanish throughout that stretch. The same observation applies to rows of the right factor. For integer matrices `A` and `B`, taking differences down columns of `A` and across rows of `B` gives the corresponding mixed differences of `AB`. Prefix sums recover the product exactly.

Try orders zero, one and two independently on each side. For each of the nine choices, sum the product of the two nonzero counts at each shared index. This predicts the exact number of scalar multiplications. Order zero on both sides includes the ordinary sparse product among the choices.

If the answer has `Z` nonzeros, each completed recovery stage has at most `9Z` entries because each output value affects at most three positions per axis. With bounded numbers of affine pieces per column and row, square inputs take **O(n²) expected arithmetic operations** under standard dictionary assumptions.

On [144×144 piecewise-affine inputs](../evidence/products.csv), multiplier pairs fell from 2,985,984 to 1,251. Python medians were 139.84 ms for ordinary sparse multiplication and 28.63 ms here. SciPy took 2.28 ms on prebuilt int64 CSR matrices. On random sparse inputs the extra preparation increased Python time from 0.44 to 1.18 ms.

[Implementation](../methods/differences.py) from `experiments/final_pass/core/differences.py`.

## Regrouping an ordered set

Store distinct keys in the leaves of a 2–3 tree. Each internal node stores its largest descendant key. Search follows the first child whose maximum reaches the target. Insertion beyond the current maximum follows the last child.

Insertion and deletion use one rebuilding rule. After editing the leaves, collect the replacement children and the children of the untouched siblings in order. Take pairs while more than three remain, then give the last two or three to one parent. Only the top level needs a separate size check. If it has four or five nodes, group them once more. Replace a lone internal node with its children.

At the leaf level an edit replaces two or three siblings with one to four leaves. Higher up, the changed child returns at most five nodes and two untouched siblings contribute at most six more. Grouping at most eleven nodes produces at most five parents, preserving the bound. Each level therefore costs constant work. Membership, insertion and deletion take **O(log n) worst-case time**. Updates allocate O(log n) temporary nodes.

Excluding tests, comments, docstrings and blank lines, the implementation uses 53 lines against 101 for the red-black set. The comparison measures code size. No timing was recorded.

[Implementation](../methods/regroup_tree.py) from `experiments/simpler/balanced_trees/ordered_set/regroup_tree.py`.
