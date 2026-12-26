# Checking the interface with bounded recursion

This note records two specific proof obligations raised during a review with Claude Opus 5.6. Both concern the substitution into [Grishin and Zabokritskiy v2, §§4 and 6](https://arxiv.org/html/2611.26453v2#S6). We take their general recursion lemma and counting lemmas as hypotheses. The argument covers the single completed run on the full graph, with infinite initial caps except for the source. It does not need a claim about running the replacement inside a prematurely interrupted outer search.

## Retention includes rejections

Let $r_i$ denote the number of vertices **retained** during local search $i$. Count its root, every distinct selected non-low head including a rejected head, the contact endpoint if any, and the head causing a size stop. Merely testing a slot is not a visit. A stopped tree contains all these retained vertices. An exhausted search contributes only its accepted vertices to $W$. The two counts can be very different. If a root of label 10 proposes 30 to $j$ distinct heads already at 25, with thresholds 10 and 100, none is low, and the search can cost $j+1$ visits while returning a single accepted vertex. This possibility must be paid for.

In [GZ Appendix E.3](https://arxiv.org/html/2611.26453v2#A5.SS3) and equations (18)–(20), the local mass is measured using $r_i$. The separate $r$ in the same lemma counts the **output of the whole run**. To check the use of that distinction, let $q=N$, $E$ be the number of arcs leaving these $r$ vertices, and $\ell$ be the root level.

* At each level, stopped searches in full calls together retain at most $2q$ vertices with multiplicities. The fixed ranks place even foreign rejected leaves in the call's handled interval. The full-call intervals at one level are disjoint. Within one call each stopped tree shares at most its contact endpoint with the old forest. The number of contacts is at most the number of fresh roots.
* Every exhausted search retains fewer than $k$ vertices. Count these searches in full calls by their roots in $Q_X$. The source-origin argument in GZ Appendix E.1 bounds $\sum_X |Q_X|$ by $O(r+E+\ell r/t)$. Overlap between their discarded trees is allowed.
* Partial calls make at most one search per source and retain at most $k$ vertices per search. Their total source count is at most $\ell r/t$ by the output guarantee.

Since every $r_i\ge1$, these contributions give

$$
\sum_i (1+r_i) = O\left((\ell+1)q+k(r+E+\ell r/t)\right).
$$

This charges the rejected visits in the example. Our local heap never directly adds a source or a keyed placement to a recursion worklist. The memory and time for the local heap are in the local search charge. Local slot masks persist throughout the one completed run, so a total of at most $M$ low-slot deletions enters the additive term of (18) once. Complete-tail cursors use the original static lists independently of these deletions.

## Why the threshold controls all active tails

For a call with source set $S$, upper bound $B$ and threshold $A$, write $\pi(v)$ for the optimal signature. Its target consists of vertices below $B$ whose canonical path visits $S$. By the entry conditions in [GZ §4.1](https://arxiv.org/html/2611.26453v2#S4.SS1), every target has a complete ancestor in $S$, and every vertex below $B$ outside the target is already complete. Thus $A$, the smallest **current** source signature, equals the smallest optimal source signature. Every target has optimal signature at least $A$ by monotonicity along canonical paths.

A search starts at a target. Each accepted extension from a target tail below $B$ is again a target by GZ Lemma 4.2. Otherwise the head would already be complete, acceptance would require an optimal proposal, and its canonical predecessor would place it in the target. The equal-signature case here uses the legitimate-history rule of GZ Lemma 3.1. Induction now gives $\pi(u)\ge A$ for **every** active row $u$.

If a current head label is below $A$, each future proposal through this row's arc is strictly above the head's present label. Indeed even an extension from $\pi(u)$ strictly increases its signature, and the head label cannot increase. Therefore the arc can never become canonical and can safely be omitted from later local searches. This does not require lower thresholds to increase between calls. A purported counterexample with a future tail optimum of 3 in a search of threshold 10 violates the active-tail invariant.
