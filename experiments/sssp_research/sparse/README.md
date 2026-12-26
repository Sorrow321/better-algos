# Clipping precomputed nearest-vertex trees in a bounded shortest-path call

This note proposes a conditional improvement for a source-dependent class of
directed graphs. The worst case over all graphs is still open for this approach.

## Claim and assumptions

Use the **outer** recursion, explicit worklists, route order, and notation of
[Grishin and Zabokritskiy, v2, §§3–5 and Appendices D–E](https://arxiv.org/pdf/2611.26453v2).
On its simple routing graph take bounded in- and out-degree, say 3.
Write $N$ for its vertex count, $L=\lceil\log_2(N+2)\rceil$,
$T=\lceil\sqrt L\rceil$, $P=\lfloor T/1024\rfloor$,
$e=\lceil \log_2(N)/T\rceil$. Use Dijkstra on the finite prefix of sizes
where the outer guards of §§4–5 fail. No inner recursion is needed.

Let $r(v)$ be the signature of the canonical route from the global source,
ordered by length, hops, terminal identifier and penultimate identifier.
Use full reversed identifier sequences to define the canonical routes.
At each vertex $x$ store its first $2P$ nearest vertices, including itself,
in order of distance, hops, terminal identifier, or all reachable vertices
if there are fewer. Store their local canonical paths as a tree $A_x$.
Every ancestor is present since each edge strictly increases the distance-hop pair.
Call a list closed if no outgoing edge leaves it. For a reachable $x$,
let $p(x)$ count vertices $v$ of $A_x$ for which **every** vertex
$u$ on the tree segment from $x$ to $v$ satisfies $r(u)\ge r(x)$.
Let $X$ be the number of reachable roots with a nonclosed list and $p(x)<P$.
The algorithm needs no access to $r,p,X$.

The proposed running time on the routing graph is

$$
O(N\sqrt L + X L).
$$

In particular $X=O(N/\sqrt L)$ suffices for $O(N\sqrt L)$ time.
The original input reduction and the final traversal of the tight edges
take $O(n+m)$. For a sparse graph $N=O(n)$.
All weight operations are comparisons and additions.

For preprocessing use [Kawarabayashi and Kohara, v2, §5.1](https://arxiv.org/pdf/2612.03886v2)
with $k=2P$. Their deterministic $O(NP)$-time, $O(NP)$-space variant
assumes a word RAM with constant-time small integer dictionaries on identifier
keys. Their sparse-set variant needs constant-time uninitialized allocation
and $O(N^2)$ addressable space. Their hash-table variant has expected time.
These model choices matter. The proof below only assumes availability of
the ordered lists and distance-hop pairs after that preprocessing.
Build each tree in time linear in its list by marking the vertices in a
reusable direct-address array. For each nonroot vertex choose the least-ID
incoming neighbor realizing its distance-hop pair. Any qualifying neighbor
must have been listed earlier. Clear only touched slots. This rule realizes
the reversed-identifier tie break by induction. Check closure in the same pass.

## Replacement for the outer forest

Keep the usual shared labels. At a call with upper bound $B$, source set
$S$ and lower signature $a$, process the sources in the prescribed order.
Skip those already covered by the stopped forest $F$. From any remaining
$x$, take the current witness $w_x$ and walk $A_x$ depth first.
The hypothetical witness at $v$ is $w_x$ followed by the stored tree path.
One addition and a constant number of integer operations give its signature.

1. Retain $x$. For each tested child $v$, prune its whole subtree if
   its hypothetical signature is at least $B$ or the current global
   signature at $v$ is less than $a$. Otherwise retain $v$.
2. Publish the ordinary one-edge relaxation from the parent only if the
   whole path so far was accepted, including equality, and the new
   signature passes the usual guard. After a rejection keep traversing for
   **grouping only**. No writes occur farther down that branch. Keep the
   vertex set of accepted prefixes separately.
3. Stop on reaching $P$ retained vertices or meeting $F$, and add this
   stopped tree to $F$ as usual. Otherwise the walk exhausts with fewer
   than $P$ retained vertices.
4. On exhaustion, if the list is closed or the hypothetical signature of
   its last entry is at least $B$, add $x$ to $Q$, add the accepted
   prefixes to $W$, and discard the tree. In every other exhaustion
   discard the tree and keep $x$ as a singleton group in $S\setminus Q$.
   This last case is called an exception. The label writes persist.

After all searches, form the usual connected pieces of the stopped forest.
Assign sources other than those in $Q$ and the singleton groups to their
pieces, even if they were first encountered on a rejected branch. A singleton
source can later occur in $F$ as a vertex and still belongs only to its own
group. Discard empty groups. All worklists and recursive calls stay unchanged.

## Why this preserves the outer proof

This modifies the forest interface. The original active-tail hypothesis for
retained vertices does **not** hold on rejected branches. The following
arguments replace its uses, and rely on the global, uncapped outer context.

* Published edges are ordinary legal relaxations. A parent that accepted its
  path keeps that label throughout this tree walk since no vertex occurs twice.
  The outer containment argument in Lemma 4.2 still applies to accepted edges
  from target tails. In particular every accepted vertex is a target. A
  complete vertex stays complete by the legitimate-update lemma of §3.
* Every retained vertex has $a\le r(v)<B$. For the upper bound, even an
  unpublished hypothetical witness is a real source walk. For the lower
  bound, a target has rank at least $a$. A nontarget below $B$ is
  complete by (I2), and its current label passed the lower test. Thus even
  internal nontarget vertices have the fixed ranks needed in Appendix E.
  The stopped trees remain connected, first-contact-only trees of actual
  routing edges. Their components have size at least $P$. The tail of a
  retained edge need no longer be a target. Charge distinct crossing edges
  to **all** $O(N)$ physical routing edges, which suffices in this outer run.
* If a complete $x$ enters $Q$, every target below $B$ on a canonical
  route through $x$ occurs in the list. The suffix is the local canonical
  path by replacement of an inferior suffix. When the list is nonclosed,
  each omitted endpoint has a strictly later distance-hop-ID triple than
  the last entry. Adding the common prefix preserves this order. Such an
  endpoint would be outside $B$. All canonical prefixes through $x$
  have rank at least $a$ and below $B$, so none is clipped or rejected.
  Each enters $W$ complete. This proves property (F). The proof of
  (8)–(10) therefore applies. Singleton sources remain in the pivot set
  regardless of later writes.
* All groups still partition $S\setminus Q$, have fewer than $3P$
  members and use a minimum-current-key representative. The bounds
  $|W|\le P|Q|$ and the expansion bound for the child are unchanged.
  Forest operations create no worklist placements. Appendix D's invariants
  (J1)–(J6), output and termination arguments depend only on these
  facts, (8)–(10) and legitimate updates, so its outer induction goes through.
  The persistent-root count for $Q$ in Appendix E.1 uses the same
  source-origin property.

## The cost of exceptions

Every exception is a root counted in $X$. Its last hypothetical key is
below $B$, hence no tree vertex is clipped by the upper test. Since $x$
is a source, $a\le r(x)$. Every path counted by $p(x)$ passes all lower
tests because common labels dominate the true ranks. A rejection does not
stop traversal. There was no contact or size stop, so $p(x)<P$.

Across full calls, output sets at a fixed level are disjoint and include
their sources. There are at most $(e+1)X$ full-call exceptions. Across
partial calls the source sum is at most $Ne/T$ by the partial-output
guarantee. Each exceptional search, singleton insertion and associated
group work costs $O(P+T)$, apart from pulls into partial children already
charged to the partial source sum. A full child pulling a live singleton
permanently removes it.

At bounded degree the depth-first searches test $O(1)$ children per
retained vertex, including the rejected and pruned tests. The usual
fixed-rank bound pays $O(N(e+1))$ for stopped full-call forests and
the partial source sum pays $O(PNe/T)$ for partial forests. Ordinary
exhaustions cost $O(P(N+Ne/T))$ by Appendix E.1. There are
$O(N(e+1)/P)$ ordinary pieces from full calls. A physical edge joins
distinct child colors in at most one full call by the nested handled
intervals and the fixed ranks. The remaining group, merge, scan and
worklist terms follow §5.3 with constant local coefficient. In total,

$$
O\left(NP + N(e+1)(1+T/P)+ NT + T((e+1)X+Ne/T)\right)
=O(N\sqrt L+XL).
$$

The bound can be combined with the unrestricted sparse algorithm by
running the two computations alternately and taking the first answer.
This yields the smaller asymptotic bound under compatible model assumptions.

## Limit of the method

Take a source $s$, a zero-length chain $s\to u_0\to\cdots\to u_{h-1}$,
and another chain $s\to x_0\to\cdots\to x_{h-1}$ of unit edges.
Add $x_i\to u_i$ of weight zero. Many $x_i$ see only themselves and
earlier-ranked $u$'s in their first $2P$ vertices. Their clipped
tree has size one, but $x_{i+1}$ is a genuine canonical descendant.
This gives $X=\Theta(N)$ for $P=o(N)$ and shows why declaring every
clipped search exhausted is invalid. It does not establish a running-time
lower bound. Conversely one can insert arbitrary bounded-degree edges of
weight greater than the whole unit chain inside a unit-chain graph. Every
root except the last $O(P)$ roots keeps its first $2P$ forward vertices,
even with many overlapping short cycles in the unweighted support.

## Checks

Run from the repository root with assertions enabled.

~~~powershell
python -B experiments/sssp_research/sparse/check.py
python -B -m experiments.sssp_research.sparse.clipped
~~~

The first script exercises 15,751 synthetic call intervals and 45,818 local
searches, with Dijkstra supplying nearest lists. It checks the coverage,
rank and exception arguments, including a two-chain counterexample.
The second script implements Report and Run with Python dictionaries, checks
its lists against Dijkstra on 120 graphs, then uses the shared bounded recursion
on 140 graphs with small parameters and checks distances and parent arcs.
Its class overrides the forest of the shared Search implementation. Both
scripts use exact integer weights. The prototypes are tests of the logic.
The Python container costs and the tuned recursion sizes differ from those
assumed in the analytical bound.
