# Counting nonattacking kings on rectangles

Let $K(n,m,k)$ count sets of $k$ squares on an empty $n\times m$ board. Two kings attack if their coordinates differ by at most one along both axes. Rotations and reflections count separately whenever they change the set. Pairing adjacent rows and columns partitions the board into blocks of at most four squares, each holding at most one king. Occupying all odd–odd coordinates attains the bound

$$M=\lceil n/2\rceil\lceil m/2\rceil.$$

The research question is whether exact counting takes polynomial time in the **numerical values** of $n,m,k$. It remains open in this project. The results below come from internal research notes. Scientific priority and independent peer review have yet to be established.

## Compressed rows

Write $w=\min(n,m)$ and $h=\max(n,m)$. The [row-mask baseline](../baselines/row_mask_dp.py) keeps a count for each legal final row. There are $F_{w+2}$ such rows, since a legal word of length at least two ends in either 0 or 01. [Counting Kings](https://www.math.clemson.edu/~kevja/PAPERS/Kings1-2005REU.pdf) describes a row transfer for the sum over all cardinalities. Here an occupied cell contributes a factor $z$, so the coefficient of $z^k$ recovers the requested count.

The next row only needs the sums of counts compatible with each possible choice. Let $A_s$ be the compatibility matrix of two length-$s$ words, including zero rows and columns for illegal words. Let $B_s$ impose the additional condition that both first bits are zero. Let $r_s$ be the rank of $A_s$ and $c_s$ the rank of the matrix formed by placing $A_s$ and $B_s$ side by side. Set $A_0=B_0=(1)$. Splitting by first bit gives

$$
A_s=\begin{pmatrix}A_{s-1}&B_{s-1}\\ B_{s-1}&0\end{pmatrix},
\qquad B_s=\begin{pmatrix}A_{s-1}&0\\0&0\end{pmatrix}.
$$

Block elimination gives $c_s=c_{s-1}+r_{s-2}$ and $r_s=2c_{s-2}$ for $s\ge2$. Hence

$$
(r_0,r_1,r_2,r_3)=(1,2,2,4),\qquad r_{s+4}=r_{s+3}+2r_s.
$$

Thus $r_s,c_s=\Theta(\rho^s)$, where $\rho^4=\rho^3+2$ and $\rho\approx1.543689$. The algorithm must also **apply** the compressed transfer cheaply. The [implementation](../methods/packed.py) consumes the old suffix while building the new prefix in reverse, switching direction each row. After $i$ columns the intermediate array has $c_i c_{w-i}=O(\rho^w)$ entries. Recursive additions and copies apply the two coordinate maps in time linear in this array size.

This gives $O(hw\rho^w)$ operations on packed integers for all coefficients through $k$. Each integer uses $O((k+1)(hw+1))$ bits. [Bicliques.lean](../methods/Bicliques.lean) proves a complementary result. Exactly $r_w$ Cartesian products of row sets suffice to cover the compatible pairs, even allowing overlap. A family of witnesses forces this many products because crossing any two witnesses creates an incompatible pair. This lower bound concerns an interface representing every row pair. It leaves open faster ways to compute a single board count.

Provenance in the original workspace is `experiments/kings_polynomial/night/N001/`.

## Near saturation

On an odd-by-odd board define $f_d(a,b)=K(2a-1,2b-1,ab-d)$. For each fixed deficit $d\ge0$, once $a,b\ge e=\max(1,d-2)$, the function is a polynomial of degree **exactly $2d$ in each variable and $3d$ in total**. Its coefficients in the basis $\binom{a-e}{i}\binom{b-e}{j}$ are nonnegative integers. For instance, $f_1(a,b)=ab(a+b)/2$.

Exactly $d$ blocks are empty. Within a continuous occupied stretch of a block column, the bit indicating a downward shift can only increase. The singleton bottom row forces the last stretch to have no shifts. Thus every run of downward shifts ends just before a hole. The same holds horizontally.

Mark the hole rows and vertical run starts, giving $p\le2d$ marked rows. Mark columns analogously. Relative order determines the shifts. Only gaps following a row containing a doubly shifted king need a distinction between zero and positive length. Such a row needs a hole to its right and at least two holes farther down to avoid a diagonal attack. Hence at most $\max(0,d-2)$ rows need this distinction.

For a fixed pattern with $R$ forced zero gaps and $S$ forced positive gaps, distributing the remaining rows gives $\binom{a-R-S}{p-R}$ choices. The column factor is analogous. A hole receiving both shift runs forces an adjacent zero gap in at least one direction. Repeated charges to the same gap correspond to holes sharing a row or column, already reducing the number of marked coordinates. This bounds total degree by $3d$. Choosing $2d$ ordered row positions in successive pairs and $d$ columns for vertical runs and their holes gives the matching lower bound $\binom{a}{2d}\binom{b}{d}$.

[Brown’s work on maximum arrangements](https://arxiv.org/abs/2111.10331) concerns even square boards at maximum occupancy. Here the two odd dimensions can vary independently.

The [solver](../methods/dense.py) reconstructs the polynomial by finite differences on boards of side $O(d+1)$ in $2^{O(d)}(\log(n+m+2))^{O(1)}$ bit time. Short sides need separate treatment. At $d=4,a=1,b=4$, extrapolation gives $-2$ while the empty placement gives $1$.

Provenance in the original workspace is `experiments/kings_polynomial/dense/`.

## Recurrence barrier

Fix $w,d$ and vary height. Set $a_d(h)=K(2w,2h-1,wh-d)$. Define the order $t$ as the smallest lag admitting a nonzero polynomial over $\mathbb C(h)$ in $a_d(h),\ldots,a_d(h+t)$ that vanishes for every sufficiently large integer $h$. Polynomial degree is unrestricted.

For $64\le d\le(w+1)/2^{27}$, put $b=\lfloor\log_2((w+1)/d)\rfloor-15$. The manuscript derives

$$
t\ge 2^{bd/16},\qquad \log t=\Theta\!\left(d\log((w+1)/d)\right).
$$

The earlier project bound was $\exp(\Omega(w^{1/4}))$ for a chosen deficit. Taking $d=\lfloor(w+1)/2^{27}\rfloor$ gives exponential order in $w$. The transfer expresses the scalar count as a sum of terms $P_j(h)\lambda_j^h$. The argument identifies eigenvalues that survive cancellation and bounds how many are multiplicatively independent. Linear combinations of shifts recover the corresponding pure exponentials, which are algebraically independent over $\mathbb C(h)$. A first polynomial dependence among consecutive shifts makes all later shifts algebraic over the first $t$, limiting that independent family to size $t$.

The [spectral checks](../methods/spectra.py) and [matrix tests](../methods/all_degrees.py) examine finite examples. [Defects.lean](../methods/Defects.lean) verifies four arithmetic lemmas. This repository includes a proof sketch and the checks. The full manuscript has yet to receive independent verification. The bound leaves open algorithms tailored to a finite height, unrestricted bit operations, and the central-density square case $k=\lfloor n^2/8\rfloor$.

The original argument spans `experiments/kings_polynomial/transfer/`, `experiments/kings_polynomial/night/N018/`, and `experiments/kings_polynomial/night/N032/core/`.
