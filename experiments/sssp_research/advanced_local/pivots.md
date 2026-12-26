# A graph that forces many representative changes

We tried to lower the $NDt$ term of the [colored proposal](../colored/refinement.md) by proving that the $O(ND)$ edge charges for group reselections in [Grishin and Zabokritskiy, Appendix E.2](https://arxiv.org/html/2611.26453v2#A5.SS2) were loose. Here $N$ is the number of routing vertices, $D$ is a degree bound and $t$ controls the ratio of consecutive quotas. The following family shows that **the number of reselections can be $\Omega(ND)$** for a legal deterministic source order and the unchanged first-contact rule. The construction starts with one source. It needs no arbitrary initial state.

This is an event-count example. It gives no $\Omega(t)$ comparison lower bound per reselection, says nothing about other processing orders, and does not rule out linear SSSP. In particular, all the visitor edges below are easily rejected from the labels once the relevant roots have been reached. A method that avoids building groups through those rejected edges evades the example.

## Parameters

Use the standard capacities

$$
Q=2^t,\qquad A_i=t^2Q^i,\qquad H_i=t^3Q^i,\qquad M_i=16t Q^{i-1}\quad(i\ge 1).
$$

Choose $t$ a sufficiently large multiple of four satisfying the GZ guards, $k\ge 4$ a power of two, $d\ge 2$ another power of two, $k d <Q$, and $j\ge d$. Set $C=H_j$. The ratio $C/M_{j+1}=t^2/16$ is integral. We use a level-$(j+1)$ root. The actual maximum degree is at most $\max(3,d+1)$.

A concrete asymptotic family uses a size parameter $X$ tending to infinity, $a_X=\log_2 X$, and chooses $d=\Theta(X^{1/4})$, $k=\Theta(X^{3/10}a_X^{-1/5})$, $t=\Theta(X^{9/20}a_X^{1/5})$ with the rounding above and $j=\lfloor X/t\rfloor$. Then $\log_2 N=\Theta(X)$, the parameters have the scales of the refined search at $m/n=\Theta((\log n)^{1/4})$, and $d=o(j)$. The conclusion applies to this admissible parameter schedule. For an implementation that derives routing degree from the mean instead of the maximum, one can choose a larger constant-factor degree bound and pass this already bounded graph directly to the recursion.

## The graph

Make a path of $C$ core vertices $u_0,\ldots,u_{C-1}$ with zero arc lengths, with source $u_0$. Each core $u_i$ has exactly two additional arcs.

* One reaches a private sink called its guard at weight $C-i$.
* The other reaches a distinct data root $v_i$ at weight $R_i=2C+(k+1)(d+1)i$.

In rank order split the data roots into blocks of $M_{j+1}$ consecutive roots. Apply the following construction to each block. Use $d$ generations, starting at generation $g=1$, level $i=j$. Every generation block has $S=M_{i+1}=Q M_i$ roots. Let

$$
p=\frac{S}{k d}.
$$

This is an integer multiple of $M_i$ and exceeds $M_i$. Number the block's roots locally from 0 to $S-1$.

1. Its first $p$ roots are called pilots. Starting at each pilot, make a private chain of $k$ vertices including the pilot, with length $d+1$ on each arc. There are $k-1$ new vertices per pilot. A data root becomes a pilot at most once.
2. For $0\le l<p$ and $1\le z<kd$, the visitor with local index $l+zp$ gets an arc of weight $g$ to chain vertex $\lfloor z/d\rfloor$ of pilot $l$, where the pilot itself has index zero on its chain. Each vertex receives at most $d$ visitor arcs.
3. The $S-p$ visitors form consecutive subblocks of size $M_i$. Recurse on each of them at generation $g+1$ and level $i-1$ until $d$ generations have been used.

A root that remains a visitor in later generations has one contact arc per generation. These arcs point to earlier roots or their private chains. Their increasing weights order contacts by generation, before any private chain arc. The true data-root distances are exactly the $R_i$, and each private chain lies strictly between its pilot and the next root in distance. Indeed every contact arc from a later root offers a strictly worse path to its endpoint. The core and guard distances are zero and $C-i$.

There are at most $C(k-1)/(kd)$ new chain vertices per generation, hence $3C\le N<4C$. The total number of visitor arcs is $\Theta(Cd)$ since a fraction $1-1/(kd)$ of roots continue at each of $d$ generations. Thus $m=\Theta(Nd)$ and $H_{j+1}>N$. The specified level is also $\lceil\log_2 N/t\rceil$.

## Source order

Use the minimum-eligible local search of the colored proposal with first retained contact and a size stop at $k$, including rejected contacts. At level $i$ process the roots designated as pilots at level $i$ before the other sources. This is a deterministic fixed order for the invocation. It can be realized by tagging the generation in integer vertex names and doing a two-way stable partition of the input in linear time. No sorting of distances is required. There is no constraint on the relative order within either part. The rest of the grouping rule can use any of the GZ partitions into connected edge-disjoint pieces with at least $k$ vertices.

## Launch from a single source

The first child of the root has level $j$, infinite bound, and the first core as its only input. It returns all $C$ cores and puts the $C$ guards and $C$ data roots in its residual worklist. The decreasing guard keys ensure that this is a **partial** return.

Here is the induction. In a level-$i$ call during the core stage, at least $H_i$ consecutive unprocessed cores remain. Its inputs consist of the first such core and possibly previously announced guard sinks. The upper bound exceeds the next $H_i$ new guard keys. Any old guard input has a larger key than every newly generated guard. The call returns exactly $H_i$ cores. Its residual keeps old guard inputs at their keys and all newly announced guard and data-root keys below the call bound. No private chain or contact is used at this stage.

At level zero the heap takes exactly $H_0$ zero-distance cores. At a higher level the core's local search stops on $k$ zero-distance vertices, and every old guard search exhausts immediately. The sole initial representative is the core. The first child takes a singleton input with the same upper bound. It returns $H_{i-1}$ cores. If another child is needed, at least $H_{i-1}\ge M_i$ new guard keys below the parent bound came from that chunk. The parent has also scanned any outgoing proposals above the child bound and below its own bound, as required by Algorithm 2. Its next pull thus contains the next core and $M_i-1$ guards. The next cut is another old guard key. It exceeds every guard generated in the following chunk. This proves the child hypotheses successively, including the case where a new guard first enters the parent by the returned-child scan.

After $Q$ chunks the quota is reached. The residual has at least one newly generated guard even if there is no core left. The returned cut is no greater than that new guard's key. All earlier guard inputs are therefore restored, and none enters the extra output from the short searches. This proves the induction. For a final core without a successor, the guard still makes the return partial.

The root has already removed its only group member after that initial child. The root now pulls consecutive batches of $M_{j+1}$ guards, which exhaust in their child calls. Divisibility gives no mixed batch. All data-root labels are already exact. They are pulled in consecutive batches of $M_{j+1}$ in rank order.

## One generation inside the recursion

At the start of a generation call the sources are exactly that block's data roots. Chains belonging to ancestor pilots have already been completed in earlier intervals. Contact arcs to them see heads strictly below the current lower threshold, so they are ignored or already deleted. No descendant chain has been processed. The upper bound is above all private chains of the block and at most the next data root's key if there is such a root.

Each current pilot retains its entire private chain up to the size stop. Each visitor then takes its first remaining contact arc into its own pilot chain, where it stops immediately. The proposal is rejected. Each of the $p$ forest components consists of one pilot chain with its $kd-1$ visitors. No source enters the exhausted set. This remains true when a visitor is itself a pilot at a later generation.

Each component has $kd+k-2$ edges, hence at most $(kd+k-2)/(k-1)$ nonempty groups. The total number of initial representatives in this call is at most

$$
S\,\frac{kd+k-2}{kd(k-1)}.
$$

Consecutive sources in the same component are $p>M_i$ positions apart. Therefore any $M_i+1$ consecutive data roots belong to distinct components, hence distinct groups. Every member of the next such window is the first remaining member of its group. Its current label is constant. A pull returns exactly the next $M_i$ data roots, with a cut at the following data root if one remains. Expanding the representatives introduces no further source below that cut.

All these children return fully. Each has at most $k M_i<H_{i-1}$ vertices below its cut in the target, since each root has at most its own private chain and all contact arcs merely point backward to earlier pilots. Edges leaving a child cannot create other entries in this parent. In particular, if the batch consists of current pilots, each pilot's chain has already been returned by its child. Since $p$ is divisible by $M_i$, the pilot batches all finish before the visitor batches. Each visitor batch thus enters its next generation with the stated hypotheses. At the terminal generation the remaining visitors have only backward contacts. The source order, partition, pull and return properties establish the induction.

Exactly $S$ group placements occur in this call, one per source. Every placement after the first one in its group is a reselection because the preceding representative has been returned alone among the remaining members of its group. The initial count above is strictly below a constant fraction of $S$ for $k\ge 4$. The generation calls collectively see

$$
C\sum_{g=0}^{d-1}\left(1-\frac{1}{kd}\right)^g=\Theta(Cd)
$$

sources. Thus the total number of reselections is $\Omega(Cd)=\Omega(ND)$ for $D=\Theta(d)$. Each such selection issues a genuine new worklist entry with a distinct as-yet unrepresented vertex inside the call.

## Check

Run `python -B -m experiments.sssp_research.advanced_local.check_pivots` from the repository root. The small model uses $Q=16$, $k=4$, $d=2$, scaled capacities and a direct heap for minimum eligible continuation. It counts group placements in the actual recursion and verifies the resulting distances against their closed form. At two generations the graph has 98,592 vertices. The 1,560 relevant calls have 49,920 group placements including 31,200 reselections. The finite test exercises the mechanism. The proof uses the guarded asymptotic capacities.
