# Batched local forest searches for directed SSSP

Research note, 26 December 2026. This is a proposed proof by substitution into an existing recursion, subject to independent verification. In particular it uses the completed-run result of Grishin and Zabokritskiy (GZ), [arXiv 2611.26453v2](https://arxiv.org/pdf/2611.26453v2), Lemma 6.1 and its lazy-worklist hypotheses. It does not give a formal verification of that result.

## Proposed bound

Write $L=\lceil\log_2(n+2)\rceil$, $a=\lceil\log_2(L+2)\rceil$, and $D=\max(4,\lceil m/n\rceil)$. For $D\le L^{1/2}$, the proposed bound for deterministic exact directed nonnegative real SSSP in the GZ comparison–addition word RAM is

$$
 O\left(n+m+nD^2 a + nL^{3/5}(Da)^{2/5}\right).
$$

At $D=\Theta(L^{1/4})$ this gives $O(n L^{7/10}a^{2/5})$. In comparison, [Duan et al. 2026](https://doi.org/10.4230/LIPIcs.ICALP.2026.81) and the public [C-HD manuscript](https://github.com/spicylemonade/c-hd-proof/blob/main/paper/PAPER.md) both give $O(nL^{3/4})$ there. The final section optimizes the routing degree and obtains a smaller order than the minimum of the two named expressions throughout the fixed-power interval $D=\Theta(L^\alpha)$, $1/6<\alpha<7/16$. The endpoints are excluded. This comparison makes no claim of priority.

## Preparation

For large enough $n$, use GZ §5.1 to obtain a simple graph with $N=\Theta(n)$, $M=O(nD)$, both degrees at most $D$. Explicitly, deduplicate directed arcs and discard loops, then split each vertex into ports for successive blocks of at most $D-2$ incidences and join its ports in a zero-weight directed cycle, omitting singleton cycles. Isolated vertices may keep one port. This gives $N\le n+2m/(D-2)$. Retain all original records for output. Equal-distance routes are ordered as in GZ §3, using hop count then reverse vertex identifiers. For a simple graph the constant-size signature of a nonempty label is length, hops, last vertex and predecessor. GZ Lemma 3.1 and Appendix A justify accepting an equal signature. An extension strictly increases the signature, even for a zero-length arc.

Sort each tail's outgoing slots by weight and then head identifier. Maintain its live mask for local searches, initially all slots. Complete-tail scans in the main recursion always use separate sorted static lists with persistent cursors, as in GZ §4.4.

For each ordered pair of distinct tails $u,v$ having a common head, make a table. Generate one record per ordered pair of incoming slots at each head. Since each indegree is at most $D$, the record count is $\sum_x \deg^-(x)(\deg^-(x)-1)\le MD$. Group records by ordered tail pair using two stable counting-sort passes. Store pair records in a sorted array at each first tail, with at most $D^2$ second tails, supporting lookup in $O(\log(D+2))$.

* Store the partial bijection taking outgoing slots of $v$ to outgoing slots of $u$ with the same head. A packed code of $D$ fields, each $\lceil\log_2(D+1)\rceil$ bits, with zero for missing, suffices. It need not be initialized individually in $D$ steps. Begin with one zero word and append updates by shifts and additions for the common heads only. A small universal table converts any mask on $v$'s slots to the corresponding mask on $u$. An absent pair has the empty mapping. For an identical pair use identity.
* Sort the common heads by the symbolic difference $w(u,x)-w(v,x)$. Compare $x,y$ using only $w(u,x)+w(v,y)$ versus $w(u,y)+w(v,x)$. Store one slot mask on $u$ per prefix or suffix of this ordered list by setting one bit at a time. Given current labels on $u,v$, binary search for the segment on which the extension via $u$ loses to the extension via $v$. The runtime test directly compares the two extended signatures. For equal length the hop counts and predecessor identifiers break ties uniformly across the common heads. Thus the losing segment is a suffix. The mask of losing slots on $u$ against **live** slots of $v$ is this suffix mask intersected with the translation of $\mathrm{Live}(v)$.

All encoded maps with masks have $O(D\log(D+2))=o(L)$ bits. Enumerating all encodings, detecting invalid fields, and translating by elementary loops costs $2^{o(L)}\mathrm{poly}(L)=o(n)$ total time and space. The same applies to tables for union, intersection, difference, and least-set-bit. Every input involves integer indices only. Computing bit offsets incrementally or precomputing offsets by slot avoids unit-cost multiplication. Total setup takes $O(n+m+n D^2\log(D+2))$ time and $O(n+m+nD^2)$ cells.

## Local search semantics

Consider one forest search in a call $X$ with threshold $A=a_X$, bound $B$, old forest $F$, and retention limit $k$. Start from its root outside $F$, retained and accepted. A retained vertex contributes to the set $Z$ of visited heads. An accepted vertex additionally becomes an active tail with a fixed label for this search. Among all live edges from active tails to heads outside $Z$ whose candidate signature is below $B$, process a least extended signature. Heads whose pre-write label is below $A$ are called low. Low slots can be removed permanently from the local live mask whenever inspected, in any order, with no change to labels. Otherwise retain the head with its actual parent edge, test the GZ update including equality, and, if accepted, activate it. Stop at the first contact with $F$ or the $k$-th retained vertex, before activating a new tail for further exploration. If no eligible candidate remains, output all accepted vertices and report exhaustion. A rejected non-low head is visited and never processed again in this particular search.

All minima here are over live slots. A future call may have a lower threshold, making a previously deleted head non-low. The earlier deletion still guarantees rejection of that particular edge. Ignoring it can change the retained tree or the time of contact with the old forest. The recursion only requires properties (F) and (F′) in GZ §4.1, proved next.

1. Every activated tail is a target of the current call, starting with the source. GZ Lemma 4.2 proves preservation on acceptance. At a low-slot deletion the optimal tail signature is at least $A$, and the head's label stays strictly below $A$ thereafter. Thus every future proposal through this slot fails and no canonical edge is lost. A low head may simply be ignored for this local search, and other slots to it need not be deleted. Structural retention, contact and size satisfy (F′).
2. Suppose the root was complete. Each canonical path from it below $B$ has a first unaccepted vertex if it is unfinished. The next canonical arc from the accepted prefix gives an eligible optimal proposal, since its head is at least $A$ in optimal signature and the whole path is below $B$. To rule out an earlier rejection or noncanonical acceptance of a path vertex, take the first such bad event over all these paths. The first unaccepted vertex on that path is still unvisited just before the event. Its proposal is strictly smaller than any proposal to a later path vertex by strict growth. If the event concerns this first unaccepted vertex, the canonical proposal wins, including a comparison of the predecessor on equal lengths and hops. A tie at this head with the same predecessor uses the identical unique arc and accepted prefix. The canonical proposal passes the update guard. Both cases contradict the bad event. Consequently exhaustion includes every such path vertex, complete, among the accepted outputs. This proves (F).

These searches do not create recursive worklist entries or group memberships directly. Local priority-queue entries are private to the search. The inspection of a slot or the comparison of two tentative candidates is a pure test. Process a selected eligible edge with the usual GZ retention observer and accepted publication. If a low-slot deletion is counted as a probe, run the observer before deletion too. The only extra effect is on the enclosing invocation's record of retained endpoints. It takes constant time per deletion. The completed comparison run masks all outward stops and never consults this record to choose work, and all charges use $q=N$ regardless of how much of that record is filled.

## A faster implementation of that search

Put $b=\lceil\sqrt{k}\rceil$. Start a new block every $b$ retained endpoints, including the initial root and counting rejections. A block has at most $b$ accepted tails. Each tail has a private ordered mask of candidate slots, and the search keeps an indexed binary heap with at most one key per tail, its first remaining candidate. One handle per active tail permits arbitrary heap deletion or key replacement at closure. When the heap minimum is visited, skip that slot and advance the tail. When low, permanently clear the corresponding live bit and advance. When at least $B$, terminate if it is the global minimum. Heap keys use exact extended signatures. Retain the eligible minimum as above. A tail's private mask is replaced once when its block closes. The following two rules construct its masks.

### Open block

Maintain a list of disjoint sets of visited endpoints, each of exactly $b$ heads, represented by a previous tail and a mask of its slots. The sets remain frozen for the search. Their masks describe head identities, independent of any changes to liveness.

On activating $u$, use the pair maps to exclude every represented endpoint from a copy of $\mathrm{Live}(u)$. Scan the remaining slots in order, stopping at the bound, exhaustion, or after saving $b+1$ unvisited non-low slots. Delete any unvisited low slot encountered. Collect the uncovered visited slots encountered during this scan in groups of $b$, adding every full group to the list, with tail $u$ representing it. Discard the final incomplete group. These new sets are mutually disjoint and disjoint from all previous sets because the graph is simple and previously represented heads were filtered out. The saved slots form the initial private mask of $u$.

Before this block closes, at most $b$ more heads can become visited. An initially unvisited, non-low head cannot become low before becoming visited, since labels change during this search only at retention. At least one of any $b+1$ saved heads therefore remains available throughout the open block. Every unsaved eligible head is heavier in this row than every saved candidate. Thus the truncated prefix suffices until closure.

If the whole search retains $r\le k$ heads, at most $r/b$ sets are created. All full groups together consume at most $r$ visited slots, and each activation consumes fewer than $b$ extra visited slots in its last incomplete group. Candidate initialization costs $O(r b+(r^2/b)\log(D+2))$ plus permanent deletions. At most $r(b+1)$ open-block saved slots are ever advanced.

### Closed blocks

Once $b$ heads have been retained in a block, discard its private masks and rebuild them **from the full live masks** of its accepted tails. For each ordered pair of distinct tails in this block, compute the losing mask using the static difference ordering with the current fixed tail labels. Intersect the losing suffix with the translation of the other tail's full live mask. Remove the union of all losing masks from each row. The comparisons always use the full live masks, even if a competing candidate loses to another row. The surviving slots contain exactly one best live proposal for each head with any proposal in the block.

The best proposal to a fixed head cannot change within a closed block. If the head is visited, all proposals to it cease to matter. If a winning slot is deleted for being low, the head remains low. A suppressed loser can never be needed. Thus lazy skipping of visited slots suffices without materializing all winners. If the heap minimum of a row is at least $B$ the row can be left in place or dropped.

Each closed block costs $O(b^2\log(D+2))$ to build, paid by its $b$ retained heads. There are at most $r/b$ closed blocks. Across all closed rows at most $r^2/b$ slots are advanced for visited heads, as a given head wins at most once in each closed block. Successful visits cost $O(r)$ and low-slot advances are charged to permanent deletions. Each heap operation takes $O(\log(k+2))$ time, including the indexed changes at closure. No per-search initialization depends on $N$ or $D$. Use timestamped vertex arrays for the local masks, membership flags, and heap handles, and allocate the list of frozen sets as created.

Since $r\le k\le b^2$, the total cost per search is

$$
 O\left((1+r)b\log(k+D+2) + z\log(k+D+2)\right),
$$

where $z$ counts permanent slot deletions in this search. There are at most $M$ such deletions in the entire run. Searches need not discover heads in advance of the first-contact or retention stop.

## Substitution into GZ Lemma 6.1

Use a single completed comparison run of the GZ recursion on the entire routing graph with $q=P=N$, $B^*=\infty$, $L^*$ the initial source key, no external forest, the initial source witness and all other entry labels infinite. Outward stops are masked, as required by that lemma. The call's canonical continuation paths are ordinary shortest routing paths. This substitution uses the generic forest assumptions in §6 and the lazy worklist of §4.4 and Appendices C–E. The walk enumeration and the packed parameter tests of §7 are specific to the original engine and are unnecessary here.

Choose

$$
 k=\Theta((L/(Da))^{2/5}),\quad b=\lceil\sqrt k\rceil,\quad
 t=\Theta(k b a),\quad \ell=\lceil\log_2 N/t\rceil .
$$

Take fixed constants so that $16(3k+1)\le t$. For all sufficiently large $n$ in this density range $k\to\infty,\ t=\omega(a),\ t=o(L),\ t^2\le N,\ D\le N$. In particular the remaining guards (17), including $J(D+\ell+2)+6J(t+2)\le t/4$, hold. One may use rounded powers of two for the parameters by taking integer logarithms and rounding the resulting exponents. Their preparation costs at most a polynomial in $L$. Use ordinary Dijkstra for the finite range in which a guard fails.

The search proof above supplies $c_s=O(ba)$ and $W_{\rm extra}=O(Ma)$ in GZ (18). In GZ (19), the number of feasible outputs is at most $N$, and $E\le ND$. Hence total local-search time is

$$
 O\big(N b a (\ell+1 + k(1+D+\ell/t))+Ma\big).
$$

Equation (20) adds $O(N((\ell+1)(t/k+1)+D(t+a)+a))$. Since $kba=\Theta(t)$ and $\ell+1=O(L/t)$, the sum is $O(NL/k+NDt)=O(nL^{3/5}(Da)^{2/5})$. Adding setup proves the displayed estimate subject to GZ's generic recursion lemma. Restore the original distances from the ports and traverse tight original arcs from the source to obtain an acyclic predecessor tree even with zero-weight cycles.

One can also bound all storage by the running time. The pair masks use $O(nD^2)$ words and are the main extra space expense relative to GZ's lazy worklist. The proof uses no subtraction, multiplication, division, or indexing on real weights. In particular the symbolic differences above are represented only by two original edge identifiers.

## Optimized routing degree

Let $h=\min\{D,\max(4,\lfloor(L/a)^{3/8}\rfloor)\}$. Use degree $h$ in the routing reduction, the tables and the recursion parameters. Then $N=O(n+m/h)$, $M\le Nh$ and $\log N=\Theta(L)$ throughout the stated range. Every preceding calculation remains valid with $N,h$ replacing $n,D$ in the search and setup costs. Since $h^2 a=O(L^{3/5}(ha)^{2/5})$, we obtain

$$
 O\left(n+m + (n+m/h)L^{3/5}(ha)^{2/5}\right).
$$

For $m/n\ge(L/a)^{3/8}$ this is $O(mL^{3/8}a^{5/8})$. For $m/n=\Theta(L^\alpha)$ the resulting exponent on $L$ is $3/5+2\alpha/5$ for $0<\alpha<3/8$, and $\alpha+3/8$ for $3/8\le\alpha\le1/2$. Comparing with the lower envelope of $\alpha+1/2$ and $(2+\alpha)/3$ yields strict improvement for $1/6<\alpha<7/16$, with any fixed positive exponent gap absorbing the powers of $a$.

## Local checks

Run `python check_forest.py` in this directory for a differential test against a fresh full scan of candidates at each selection. This tests the two block rules and the mask comparisons on integer instances. It does not test the outer recursion or the asymptotic time claim. The simulator uses ordinary dictionaries and directly evaluates slot translations. A versioned heap models indexed replacements. The deterministic test includes all simple three-vertex inputs with absent, zero or unit edges and additional seeded random inputs. In one run, all 122,373 candidate checks in 43,916 searches agreed.

## Full recursion checks and limits

[solver.py](solver.py) combines the local search with [packed translations](packed.py) and a [lazy ordered family](lazy.py). The test version uses small quotas to make partial returns observable, including on modest graphs. The analysis above uses the guarded GZ parameter schedule. The test version uses Python containers in place of the deterministic RAM dictionaries, and stale heap versions in place of indexed updates.

The [end-to-end suite](check_solver.py) compared 2,483 graph/source pairs with binary-heap Dijkstra and checked a tight rooted tree and Bellman inequalities. It exercised 377 lazy merges and 77 partial nonbase returns. The [separate audit](audit.py) computed canonical paths on 48 routing graphs using a heap oracle. In 9,696 recursive calls it checked the entry assumptions, exact returned target prefix, disjointness at each level, residual key bounds and representation of unreturned sources and crossing canonical edges. It also checked that no permanently deleted arc was a canonical tree arc. These checks give evidence about the proposed semantics. They cannot establish the time bound, the general recursion lemma or priority. See the [experiment guide](../README.md) for commands and timings.
