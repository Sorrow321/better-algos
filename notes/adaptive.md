# Algorithms that adapt to the input

The timings below come from the original experiments on one Windows x64 machine. Both C++ headers require only the C++17 standard library.

## Maximum-sum rectangle

For each column, use stable insertion sort to reorder the vertical prefix sums, starting from the previous column’s order. Treat each row band as initially positive and ignore zeros. When two indices cross, their band changes sign. Its running total has reached an extremum, so the [solver](../methods/turns.py) can update its minimum prefix or test a rectangle.

With the shorter side $m$ and longer side $n$, time is $O(mn+S)$, where $S$ counts sign changes across all bands after dropping zeros. Independent bounded cells with fixed common nonzero mean give linear expected time in the cell count. The first negative sum can add one swap per band, absorbed by the area term. Squares retain a cubic worst case. [General subcubic algorithms](https://www.jstage.jst.go.jp/article/iis/6/2/6_2_99/_article) provide a different guarantee.

On [344 × 403 terrain at threshold 516](../evidence/rectangle.csv), nine-run medians were 18.10 ms for C++ Kadane and 1.24 ms for [the sweep](../methods/turns.hpp). On [768² centered noise](../evidence/scaling.csv), the five-input medians were 181.62 and 220.75 ms respectively.

Source — `experiments/round2/matrix/README.ru.md`.

## Interval edges

One rule connects every vertex in a source interval to every vertex in a destination interval at a single nonnegative cost. The [index](../methods/ranges.py) covers each interval with at most six pieces using two levels of small groups and a sparse table over full blocks. Dijkstra’s queue holds one key per group. The first settled vertex in a source piece is its cheapest departure point, so its outgoing rules fire only once.

For $q$ rules on $n$ vertices, one search including construction takes $O(q+n\log(n+1))$ time and $O(q+n)$ space under the Fibonacci heap and average constant-time dictionary assumptions. This removes the segment-tree approach’s logarithmic cost per rule. For sparse inputs, a reduction with more vertices followed by a [faster directed shortest-path algorithm](https://arxiv.org/abs/2602.07868) can yield a better bound. The original checks covered 104,247 single-rule cases and 3,585 randomized runs.

Sources — `experiments/sweep/graphs/research.ru.md` and `experiments/sweep/checks.txt`.

## Marked vertices

On an unweighted tree, specify the possible sites for permanent marks and the possible query vertices. The [index](../methods/marked.py) finds a smallest set of $\kappa$ vertices meeting every site-to-query path. This count equals both the min-plus factor rank and the tropical rank of the corresponding distance matrix. Compressing the connecting subtree leaves each vertex with at most two entry points.

Construction and storage are linear. Marks and nearest-mark queries take $O(\log(\kappa+2))$ each. The first operation outside the specified sets triggers a linear rebuild.

On a 4,096-vertex path with $\kappa=7$, median operation times were 5.07 ms for incremental BFS and 2.65 ms for compression. Including setup gave 5.09 and 4.85 ms. With both roles allowed everywhere on a binary tree, BFS won the operations comparison, 5.14 to 17.67 ms.

Source — `experiments/round2/structures/README.ru.md`, three Python runs per case.

## Strange Printer

A printer turn paints a single color over any interval, possibly covering earlier paint. Let $C$ denote the minimum turn count. In a string $ATB$, suppose only the first letter of $T$ can also occur in $A$, and only its last letter can occur in $B$. Let $P$ contain those two endpoints, keeping one copy if equal. Then $C(ATB)=C(T)+C(APB)-|P|$.

The [decomposition](../methods/printer.py) tracks arcs between consecutive occurrences with a stack. Contracting eligible blocks leaves subproblems of linear total length. Bounded subproblem size gives linear time, even on chains such as `ABABCBCDCD` with no disjoint-alphabet cut. Repeating `ABC` can leave one large subproblem and preserve the solver’s worst case. Tests covered 142,419 strings up to renaming and run compression, plus 448,899 applications of the identity.

Sources — `experiments/sweep/strings_dp/printer.ru.md` and `experiments/sweep/checks.txt`.

## Sorted pair sums

For two sorted lists, order the implicit sum matrix by sum, then row and column. The [algorithm](../methods/frontier.py) groups each axis into geometrically growing blocks. Sorting the upper-left corners by this same key and accumulating block areas gives a cutoff. A staircase walk recovers every qualifying cell. With the default growth factor of 9/8, the candidate count lies between $K$ and $\lceil81K/64\rceil$ for a requested prefix of $K$ available pairs.

Grouping candidates by sum and extracting groups from a heap costs $O(K+D\log(D+1))$ expected time for $D$ distinct output sums, with $O(K)$ space. For 50,000 pairs from arithmetic progressions the original heap took 32.78 ms and the prototype 5.67 ms. With 49,997 distinct sums, the times were 24.84 and 40.20 ms.

Source — [five-run Python medians](../evidence/pairs.csv) from `experiments/round2/ordered/timing.csv`.

## Rolling median

For a batch of sliding windows, a sample estimates two values bracketing the target rank. The [C++ solver](../methods/rolling.hpp) keeps only values strictly inside that band sorted. Counts at and beyond the boundaries certify each result, including ties. A failed check widens the band or switches to indexed heaps. The sample affects speed only.

For finite IID inputs the expected cost is $O(n)$, including discrete distributions. The sample is evaluated on batches, so the [general comparison with piecewise sorting](https://arxiv.org/abs/1406.1717) still applies to worst-case data. Worst-case time is $O(n\log(k+1))$ for width $k$, with $O(k)$ workspace and up to $9k$ positions of lookahead.

The header accepts at most 200 million items. Use finite doubles for the reported experiments. For even widths the output is the floating-point mean of the two middle values.

On 500,000 Gaussian samples with $k=32{,}769$, Bottleneck 1.3.7 took 37.79 ms and the prototype 3.47 ms. On noisy sine data at $k=4{,}096$, all 16 batches fell back to heaps. Times were 22.77 and 23.68 ms respectively.

Source — [nine-run medians](../evidence/median.csv) from `experiments/practical/median.csv`. The analysis is in `experiments/practical/median.ru.md`.
