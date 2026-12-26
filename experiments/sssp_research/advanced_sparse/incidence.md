# A local obstruction for pairwise suppression

This concerns [the colored lookahead implementation](../colored/solver.py) with a fixed order of the input sources. It does not imply a lower bound for SSSP, for the total cost of that recursion on a complete graph input, or for other local searches. In particular the construction describes one admissible preparation under the usual entry conditions. It does not assert that a particular top-level scheduler produces that preparation.

For a prime $p\ge3$, set $q=p^2$ and $k=4q$. Use $q$ distinct line tails $(a,b)$ and $q$ point heads $(x,y)$, with coordinates in the field of $p$ elements. Line $(a,b)$ has an outgoing arc to $(x,ax+b)$ for each $x$, of weight either one or two. There are $p^3$ such arcs. Two distinct lines share at most one point, since two different affine functions agree at most once.

## One preparation with many searches

Connect a zero-cost full binary supply tree to $q$ sources, with the last incoming arc to each source of cost one. The original source reaches the supply root at zero cost. Process the input sources in order $i=0,\ldots,q-1$. Give source $i$ an arc of weight $q-i$ to its own entry in a zero-cost balanced binary fan-in tree. Connect the tree's center to the root of a second binary tree of zero-cost arcs pointing down to the line tails. The point heads are sinks.

Two extra chains illustrate a limitation of nearest lists. A zero-cost chain reached at distance zero has $2q+2k$ vertices. Give every input source and every line tail a zero-cost arc to its own position among the first $2q$ vertices. A second zero-cost chain has $q+2k$ vertices and starts at distance $100q$. Its final $q$ vertices each have a zero arc to a distinct point. Both degrees are at most $p+1$. Start with the snapshot after relaxing all zero-distance vertices and use upper bound $10q$. All positive-distance vertices below the bound are targets of one of the input sources. All input sources are complete. The remaining vertices below the bound are complete too.

The first chain is low. Every subsequent input source improves the labels it encounters on its way to the common center and throughout the line-point graph. Reaching the leaves costs at most $q+1$, so all point offers are below the bound. There are $3q+O(\log q)$ retained vertices per search, fewer than $k$ for the stated range of primes. Every search exhausts. No forest is formed, and the same core is searched $q$ times. The retained mass is $\Theta(p^4)$.

## Why the local cost is high

Every incidence slot starts live in every search. No low deletion can remove it. By exhaustion all line rows have an empty private mask. In the colored implementation each of the following operations can remove at most one of these slots.

* A direct scan of a visited slot or the consumption of one buffered candidate.
* A losing-mask query against a different row. Two lines share at most one point, and a non-line row shares at most one point.
* A translation of a frozen visited representative. Representatives drawn from a row itself are skipped by the cursor, and every other row shares at most one point.

No upper-bound truncation removes any point slot. Therefore the local work is at least $qp^3=p^5$ regardless of block size and coloring. The ratio to retained mass is $\Omega(\sqrt k)$. Here $M=O(p^3)$, so even a separate additive allowance of $O(M\,\mathrm{polylog}(k))$ cannot account for this local cost. At degree allowance $D=(\log n)^{1/4}$ and $k$ of order $(\log n)^{3/10}$ up to iterated logarithms, the required gadget degrees fit. The obstruction concerns the local coefficient in a proof using arbitrary valid preparations. Padding a graph to get the desired global parameters does not give a global lower bound.

## What can beat this example

Each line's forward $2k$ nearest entries lie at distance zero, excluding its points. Each point's reverse $2k$ nearest entries lie at distance zero, excluding its lines. Moreover every ancestor of a line along the downward tree reaches at least $2k$ zero-cost endpoints through that line. Thus no nontrivial ancestor-to-point pair is listed either. A suffix guard from [the bidirectional method](../sparselinear/README.md) might still use listed paths to *other line tails* to reject particular offers. Missing the incidence pairs alone does not prove that guard ineffective. Even if it rejected many proposals, testing guards one slot at a time in the current implementation still costs one step per slot. No claim here excludes a new mechanism that skips many dominated slots at once.

A shared core whose labels differ by a common shift also invites caching. Randomizing the source order changes the descending cost pattern. The [component proposal](components.md) tries to make such reordering useful despite search stops.

Run the following command from the repository root.

~~~powershell
python -B -m experiments.sssp_research.advanced_sparse.incidence
~~~

The script uses the actual lookahead code, verifies exhaustion and private-mask emptiness, and compares four settings at each of $p=3,5,7,11$. For $p=11$, it counted 44,888 retained vertices and forced 161,051 incidence slot removals. The latter count follows from the number of searches and the verified empty masks, not an instrumented wall-clock measurement. For $p=3,5$ the script additionally verifies the missing nearest-list pairs directly.
