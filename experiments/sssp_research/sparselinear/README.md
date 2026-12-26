# Suppressing dominated paths using two nearest lists

This is a proposed sparse directed SSSP bound under a source-independent local condition. It combines the DFS preparation step of [Grishin and Zabokritskiy, §3](https://arxiv.org/html/2611.29660v1#S3) with the nearest lists of [Kawarabayashi and Kohara, §5.1](https://arxiv.org/html/2612.03886v2#S5.SS1). The part investigated here is a finite automaton for rejecting nonoptimal suffixes in constant time. We rely on the two preprints and the recursive accounting in [Grishin and Zabokritskiy, v2](https://arxiv.org/html/2611.26453v2). The claim has not been independently verified.

## Candidate bound

Start with a simple routing graph of bounded in- and out-degree, with $N$ vertices, nonnegative real lengths and a single source. Let $L=\lceil\log_2(N+2)\rceil$, $T=\Theta(\sqrt L)$ and $P=\Theta(T)$ with the constants and guards of the DFS preparation algorithm. Write $K=2P$. A pair $(x,v)$ is **listed** if $v$ is among the $K$ nearest endpoints from $x$, or if $x$ is among the $K$ nearest endpoints from $v$ on the reversed graph. Both lists include their own root and use the lexicographic order of length, hop count and endpoint ID. Take all reachable vertices if there are fewer than $K$.

A short diamond consists of two distinct internally vertex-disjoint directed paths from a fork $x$ to a head $h\ne x$, with fewer than $P$ distinct vertices in their union. A fork is exceptional if there exists such a diamond and an internal vertex $z$ on either arm for which $(x,z)$ is missing from the lists. Write $X$ for the number of exceptional forks. The algorithm never has to identify this set.

Our proposed time is

$$
O(N\sqrt L + XL).
$$

In particular $X=O(N/\sqrt L)$ suffices for $O(N\sqrt L)$ time. This permits arbitrarily many overlapping short cycles. The two directions in the definition of a listed pair may be useful on different arms of the same diamond. Since $N=O(n+m)$ after the standard port reduction, this gives $O(n\sqrt{\log n})$ on sparse inputs satisfying the condition on their **routing** graph. The condition can also be applied directly without any port reduction on bounded-degree graphs.

Computing both sets of lists takes $O(NP)$ time using the small integer dictionaries of the cited nearest-list paper, or expected time with its hashing variant. The deterministic sparse-set alternative assumes constant-time access to uninitialized quadratic addressable space. The additional state transitions fit in $O(NP)$ words. A list truncated by the number of vertices still contains its final listed vertex.

## Automaton

The canonical path from $x$ to $v$ minimizes length, hop count, and then the reversed vertex sequence lexicographically. Its subpaths are canonical by substitution. A crucial property is that every canonical subpath of a listed pair is also listed.

Indeed, suppose $v$ is in the forward list of $x$. Every canonical prefix ending at $z$ is earlier than $v$ unless $z=v$. For a subpath $y$ to $z$, any vertex ranked before $z$ from $y$ can be reached by prepending the prefix from $x$ to $y$. Its distance-hop-ID key from $x$ precedes that of $z$ from $x$. Thus the rank of $z$ from $y$ cannot increase. Apply the same argument on the reverse graph for a reverse-listed pair. Only length and hop optimality of the path are needed for this rank argument. In particular the reverse lists need not share the same canonical tie break.

Use one state per listed pair $(x,p)$. It represents the canonical path from $x$ to $p$. On a DFS path ending at $p$ keep the longest suffix represented by a state, initially $(p,p)$ at a search root. Every shorter suffix of a represented path is represented. The *failure link* of a nontrivial state drops its first arc. Construct these links and all transitions in order of increasing hop count. All represented paths have fewer than $K$ hops.

To recover the canonical predecessor of $p$, choose the smallest incoming neighbor that realizes its length-hop pair from $x$ using a listed prefix. There is at least one by the subpath property. The first step from $x$ is then known from that prefix, or is $p$ on a single arc. Dropping this first step gives the failure link. Constant degree makes this constant work per state.

For an outgoing arc $p\to h$ perform the following computation once for the transition of $(x,p)$. Compare the offered route through $p$ to the following alternatives, using length, hop count and predecessor ID.

* The canonical path from $x$ to $h$ if listed.
* The canonical path from $x$ to any incoming neighbor $t$ of $h$ with $(x,t)$ listed, followed by $t\to h$.

Block the transition if any alternative strictly wins, or if the transition from the failure link was blocked. When unblocked, move to $(x,h)$ if the offer realizes that listed canonical path. Otherwise use the transition from the failure link, or the trivial state $(h,h)$ if the old state is trivial. Because any represented extension has a represented prefix, no longer untested suffix could have been missed. The simple-graph assumption and the canonical predecessor tie break make the equality test sufficient.

The union of the lists has at most $2NK$ pairs. Each transition takes constant time given pair lookup. If an individual forward bucket gains many entries from the reverse lists, one can keep the original two dictionaries separate. A pair test needs one lookup in each. For the additional preprocessing, all pair lookups can alternatively be batched by radix sorting: the predecessor and alternative tests are fixed pairs known in advance, and the dependency on the immediate predecessor is resolved after those lookups. Links to the first-step suffix can also be resolved with a dictionary. The prototype uses Python dictionaries.

## Substitution into DFS preparation

Use Algorithm 3 in the cited DFS paper, replacing its certificate tests by the transition test and omitting Learn. A discovery stores the new state at the claimed endpoint. It is fixed until the preparation returns. Both the claim scan and the deviation test at an arc use the same stored state of its tail. Every source is marked as its own owner up front. A DFS starts in its trivial state and claims unclaimed endpoints when the candidate is below the bound, no larger than the current label, and unblocked.

Each block certifies that a suffix can be replaced by a strictly better walk. Hence no canonical proposal is blocked. The proof of admissibility in the DFS paper carries over. In particular, at a component smaller than $P$ all outgoing arcs were scanned. A source entered by a passing deviation can retire, since, if complete, it has a different complete source ancestor along that deviation. Otherwise all nondeviating sources can retire. Every canonical continuation below the bound of a complete nondeviating source must have been claimed by that source, since the first missing step would have passed both the scan and the final deviation test. Put the component into the completion set only when a retirement occurs. These are the same retirement rules and the same size bounds as in that paper. Large components use its ordinary tree pieces. No worklist entry is created by preparation.

For a small component without a retirement, the first source in its processing order has a deviation $t\to h$ into its own claim tree. Indeed, the deviation does not enter a source, and at scan time an unclaimed endpoint would have been claimed. An earlier owner would lie in the same component, contradicting the processing order. No relevant test can become more permissive between that scan and the deviation test. The tail path and state are unchanged, and the endpoint label can only decrease. The paths from the lowest common ancestor $x$ of $t,h$ to $h$ by the discovery edge and by the deviation form a short diamond. Strict growth of signatures excludes the case of a deviation up to a proper ancestor. The distinct final predecessors make the deviation strictly better.

If $x$ were not exceptional, every proper prefix of both arms starting at $x$ would be listed. Inductively each such prefix used by the DFS is canonical. The induction step uses the direct listed alternative at the new endpoint, which would have blocked a noncanonical extension. The failure links ensure the test at $x$ is included even if the stored suffix starts earlier. At the discovery edge into $h$ the second type of alternative through $t$ would therefore block that edge, a contradiction.

Thus each unresolved small component contains an exceptional fork. At a fixed recursive level all full-call claimed vertices belong to disjoint target outputs. Consequently there are at most $X$ such components at that level. Each costs $O(T)$ for its group beyond the usual linear claim scans. Partial calls already pay $T|S|$ via their output. Retired sources and large components are paid exactly as in the proof of Theorem 3.9 of the DFS paper. That proof uses disjoint short cycles only to count exceptional groups, which the fork argument replaces. Summing over $O(L/T)$ levels proves the displayed candidate estimate.

## Optional strengthening for very short cycles

A second, independent guard can remove every diamond for which both arms have at most $H=\lfloor\log_{\max(2,D)} P\rfloor$ arcs, where $D$ bounds the routing out-degree. Enumerate all walks of at most $H$ arcs from each vertex in a separate trie. The total number of records is $O(NP)$ by geometric summation. For each fixed start, store the least length-hop-predecessor triple for each reached endpoint in a reusable direct array, resetting only the touched entries. Mark every strictly losing walk at that endpoint. An empty walk beats every nonempty walk returning to the same start.

Failure links dropping one arc can be constructed in increasing hop order by extending the failure link of the parent with the same final arc. Propagate each losing mark to every state with a marked suffix. On each DFS extension keep the last at most $H$ arcs, first taking a failure link if necessary. Block the arc if its new state is marked. This is constant extra work per test. If the two arms of an unresolved diamond both had length at most $H$ in arcs, the losing arm would have caused a block. With this additional guard one can count only forks with at least one arm longer than $H$ in the definition of $X$. This optional refinement is analytical and is not used in the prototype or its obstruction test.

## Checks and limits

Run from the repository root with Python assertions enabled.

~~~powershell
python -B -m experiments.sssp_research.sparselinear.check
~~~

The prototype checked 50,505 transitions against explicit suffix scans, 143 recursive shortest-path runs against the catalogue algorithm, 733 synthetic calls on the ladder below and a case with a genuine unresolved small component. The finite test parameters differ from those in the asymptotic argument.

For a separation from forward clipping take two chains $x_i,u_i$ and auxiliary $y_i$ for $0\le i<q$. The lower chain has zero-length forward arcs. Each $x_i$ has a zero-length arc to $u_i$. Each upper step is either a direct arc of length three or two arcs of length one via $y_i$. The final $x$ also has a two-arc detour to the final $u$ via the last $y$. Add a large return arc from the final $u$ to $x_0$ to make the graph strongly connected. Take $x_0$ as the source. Consecutive triangles share vertices. For $q$ much larger than $P$, linearly many upper roots see only themselves and lower-ranked vertices in their first $2P$ forward entries. At the same time a diamond fork is an $x_i$. Its proper prefixes on the upper chain are reverse-listed because the previous $P$ upper steps have at most $2P$ vertices that can precede their fork in reverse order, counting the endpoint and using the strict size bound on the diamond. A lower-arm prefix before the two paths meet is reached by going directly down and along the zero chain, hence is forward-listed. A path through the return arc cannot create a new simple diamond with an earlier meeting point. Thus no exceptional fork is required.

For the obstruction, attach a sufficiently long zero-cost outward chain at a fork of a four-vertex diamond. Attach a zero-cost incoming chain to an internal vertex of its losing arm. Positive lengths on both arms can now exclude that internal vertex in both directions. The test exhibits this failure explicitly. Repeating disjoint constant-size diamonds with common long outward and inward chains connected at separate positions permits linearly many omitted forks. The argument therefore does not prove an unrestricted improvement or a linear-time algorithm.
