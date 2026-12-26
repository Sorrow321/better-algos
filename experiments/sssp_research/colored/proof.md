# Colored local searches for directed shortest paths

This note proposes a deterministic improvement to the [pairwise local search](../intermediate/forest.md). It uses [Grishin and Zabokritskiy (GZ), v2, Lemma 6.1](https://arxiv.org/html/2611.26453v2#S6) as a black box. The imported recursion and this substitution have not been formally verified here. Priority is unverified.

## Claim

Consider a directed graph, a single source, and finite nonnegative real arc weights. Output the exact distances indexed by vertex and a shortest-path tree. We use the GZ comparison-addition model with elementary operations on integer words of logarithmic length. All packing and indexing concern integer metadata. Assume $n\ge 2$ and put

$$
L=\lceil\log_2(n+2)\rceil,\qquad
a=\lceil\log_2(L+2)\rceil,\qquad D=\max(4,\lceil m/n\rceil).
$$

The proposed time bound for $D\le L^{1/2}$ is

$$
O\left(n+m+(n+m/h)L^{3/5}(ha)^{2/5}\right),\qquad
h=\min\{D,\max(4,\lfloor L^{4/9}/a\rfloor)\}.
$$

In particular the cost is $O(mL^{1/3}a)$ when $m/n\ge L^{4/9}/a$. The previous uncolored argument capped the degree at $(L/a)^{3/8}$ and gave $O(mL^{3/8}a^{5/8})$ in this range. A [separate refinement](refinement.md) further reduces the power of $a$.

To compare upper bounds, take $m/n=\Theta(L^\alpha)$ for fixed $0<\alpha<1/2$. [Duan, Mao, Shu and Yin](https://doi.org/10.4230/LIPIcs.ICALP.2026.81) and [C-HD, Theorem 1](https://github.com/spicylemonade/c-hd-proof/blob/main/paper/PAPER.md) give powers $\alpha+1/2$ and $(2+\alpha)/3$ of $L$ after factoring out $n$. Here the power is $3/5+2\alpha/5$ when $\alpha<4/9$, and $\alpha+1/3$ otherwise. It is strictly smaller than both named powers for $1/6<\alpha<1/2$. This comparison excludes both endpoints and makes no optimality claim.

## Preparation with fewer pairs

Use the degree reduction of GZ §5.1. Discard loops, retain the minimum weight per ordered pair, and split the incidences of each vertex into ports of at most $h-2$ incidences each. Connect ports of one vertex by a directed cycle of zero length, omitting singleton cycles. Keep one port even for isolated vertices. The resulting simple graph has $N=O(n+m/h)$ vertices and $M\le Nh$ arcs, with both degrees bounded by $h$. All ports of a vertex have the same distance. Deduplication can use array marks in each original row and takes $O(n+m)$ time. Recover a tree on the original vertices by traversing tight original arcs from the source after computing distances.

Call a tail's sorted outgoing list its row. We give each row one of $s$ colors. For each head $x$, maintain counters $c(x,i)$ of previously colored incoming rows of color $i$. When coloring row $u$, minimize $\sum_{x\in N^+(u)}c(x,i)$ over $i$. Then increment the chosen counters. Every same-color pair at a common head is charged at its later endpoint. For each row the minimum is at most the average over colors. Therefore the total number of **ordered** pair records, counting repetitions at different heads, satisfies

$$
P\le \frac{1}{s}\sum_x\deg^-(x)(\deg^-(x)-1)\le\frac{Mh}{s}.
$$

The greedy pass costs $O((N+M)s)$. Enumerate pairs using incoming buckets by head and color. Stable counting sorts on row identifiers group the records by ordered pair in $O(N+P)$ time.

Use the [pair tables](../intermediate/forest.md) only within a color. For each pair of distinct matching rows $u,v$, store the map from slots of $v$ to slots of $u$ having a common head and the suffix masks of losses of $u$ to $v$. Sort shared heads by the symbolic difference $w(u,x)-w(v,x)$ using cross-addition. A query with fixed tail labels finds the suffix where $u$ loses by binary search on the extended signatures. Tied lengths compare hops and predecessor in the same order at all shared heads. Intersect that suffix with the translation of the current full live slots of $v$. Missing pairs translate to the empty mask and identical rows use identity. The order of each row is by weight and then head identifier.

A map occupies $O(h\log(h+2))=o(L)$ bits with one destination field per slot. Universal tables for integer map application, bit selection and mask updates cost $2^{o(L)}\mathrm{poly}(L)=o(n)$ preprocessing. A sorted partner array per row has at most $h^2$ entries. Including partner search, both translation and loss queries cost $O(\log(h+2))=O(a)$. The preprocessing time is

$$
O\left(n+m+(N+M)s+Ma+P a\right).
$$

## Local semantics

Run the completed comparison execution in GZ §6 on the whole routing graph. At a forest search the root is marked visited, retained and accepted first. Only these forest searches consult the mutable live masks. The complete-tail cursors use the static outgoing lists. A retained vertex is called visited, even if its proposed label is rejected. An accepted vertex becomes an active row with a fixed label for this search. Among proposals from active rows to unvisited, non-low heads below the upper bound $B$, select the minimum using the GZ order of length, hops, head and predecessor. A low head has a current label strictly below the call's lower threshold $A$. Stop on first contact with the earlier forest or on retaining $k$ vertices. On exhaustion output the accepted vertices. There are no extra keyed placements in the recursive worklists.

The global live mask of a row loses a slot only on identifying a low head. This is safe because the true signature of any active tail is at least $A$ by GZ §4.1 and Lemma 4.2. Every proposal through the arc is strictly worse than the head label at deletion, which can only decrease later. Thus no canonical arc is lost. Completion of a root implies completion of every canonical descendant below $B$ on exhaustion. The first unaccepted vertex of such a path has an optimal proposal from its predecessor, and signatures strictly increase along the path even at zero weights. A prior rejection or suboptimal acceptance of a path vertex would contradict minimality at the first such event. This is the same live-slot argument for properties (F) and (F′) as in the [uncolored search](../intermediate/forest.md). Candidate comparisons are pure tests. Selected proposals are handled by the usual GZ publication rule, including equality. External stops are masked and any bookkeeping for a low probe is charged to the deletion.

See the [interface check](interface.md) for the charge for rejected visits, the once-per-run deletion budget and the threshold invariant for all active tails.

## Binary merging with persistent winners

Choose a power of two $b$ with $2\le b\le k$. For each color maintain active groups. A newly activated row forms a singleton. Repeatedly merge two groups of equal size smaller than $b$ until there is at most one group at each smaller power of two. Leave groups of size $b$ intact. Complete these merges before another head is selected.

Each row has a local candidate mask initially equal to its live mask. This local mask can only shrink during the search. To join two groups compare every ordered pair of rows across them using the full live competitors in the loss queries. Remove the union of the resulting losing slots from each private candidate mask. Keep every previous deletion, including the losing slots from earlier joins. Rows keep their fixed labels and no new live slot can appear.

For any eligible head, a group with a live proposal to it keeps exactly its best one. This holds for singletons. At a join the better winner survives and every worse proposal loses to the better row. Previously removed losers are never needed, because a winning proposal can disappear only when the head becomes irrelevant or a still better proposal takes over. In particular, a visited or low head never becomes eligible during this search. An upper-bound failure remains a failure since active labels are fixed. It is also valid to retain no slots at some visited heads.

For a prefix with $r$ retained vertices there are at most $r/b+s\log_2 b$ active groups. A row meets at most $b-1$ other rows in cross-group comparisons because its partners are disjoint over successive joins. A row changes group at most $\log_2 b$ times. The total cost of pair comparisons is $O(rb a)$. Color buckets and per-color level arrays can be initialized only when a color is touched, taking $O(1+\log b)$ per touched color. No prefix charge assumes that the search reaches $k$.

## Atomic lookahead for already visited heads

The difficulty is that a row may be activated long after many of its heads were visited. The search must not spend one heap operation per old visit in every row.

Maintain an append-only list of representatives **per color** for this search. One representative consists of a row identifier and a mask of exactly $b$ of its slots whose heads have already been visited. It describes head identities even when the slots later become inactive. Representatives of a color describe disjoint sets. Each row maintains a cursor into its own color's list.

A row has a buffer of up to $b$ candidates, in increasing order, plus an exhausted flag. A buffer is a prefix of the current local candidate mask after irrelevant slots are skipped. It can be stored as a mask. Preserve buffered slots in the local mask until used or removed. Invalidate the buffer at a join involving its row, and refill from the surviving mask. On activation or after consuming a full buffer, perform the same refill. An exhausted row needs no further refill if its buffer empties.

Perform a refill atomically, without any visit, activation, join or competing refill during it.

1. For every new representative since the cursor, translate its mask to this row and remove those visited heads from the private candidate mask. Advance the cursor.
2. Inspect the remaining slots in order. At $B$ or at row end, mark exhaustion. For a low head remove the slot permanently. For a visited head remove the slot privately and record its slot in a temporary mask. Every time this temporary mask contains $b$ heads, append it as a representative of this color and clear it. The heads are distinct because the graph is simple, and none was previously represented because step 1 removed all such slots. Atomicity keeps that fact true during this scan. Advance the row's cursor over its own representatives.
3. Save each unvisited non-low slot in the buffer. Stop immediately upon saving $b$ of them. Discard any smaller temporary mask of visited slots at the end of the scan.

The buffer is a lookahead, so unexamined slots remain available. Previously saved unvisited slots cannot become low before being visited. Only a visit changes a head's label within this search. Maintain an indexed binary heap of at most one entry per row, its first buffered proposal. A visited heap minimum is consumed and skipped, exposing the next buffered proposal or triggering a refill. For an eligible minimum, visit its head before any new refill. Joins invalidate and replace the heap entries of participating rows. These rules implement the stated local semantics by the winner invariant and the order within each row.

### Prefix accounting

Consider any prefix ending at exhaustion, contact or the $k$-th visit. Write $r$ for its number of retained vertices and $z$ for its permanent slot deletions. Set $G=r/b+s\log_2 b$.

* At most $r/b$ representatives are frozen per color. A row translates each at most once, costing $O(r^2a/b)$ overall. Full temporary masks account for at most $rs$ inspected visited slots.
* At a head's first visit, at most one buffered occurrence of that head exists per active group because the head was eligible just before the visit. Subsequent refills never save that head. Across all rows, at most $rG$ buffered entries can therefore be consumed as winning proposals or later as stale entries. The argument counts the winner itself before removal.
* A buffer lifetime ends by consumption, invalidation, exhaustion or termination. Fully consumed buffers of size $b$ account for at most $rG/b$ refills. A buffer invalidated at a join, left at termination or exhausted with fewer than $b$ entries occurs at most once per row per group lifetime. Their number is $O(r(1+\log b))$. Each refill inspects at most $b$ saved slots and fewer than $b$ visited slots outside the full temporary masks. These inspection costs are $O(rG+rb(1+\log b))$.
* Heap work costs $O((rG+r(1+\log b))\log(k+2))$, since each exposure consumes a buffered item, initializes a row or follows a join. Comparisons at the upper bound cost one per attempted refill. Permanent deletions add $O(z)$.

These bounds also pay for cleanup, including the temporary lists and heap handles. Use direct arrays indexed by routing vertex and reset only touched entries. There is no scan over all colors, slots, or vertices at search start. In particular the argument does not require independent random fingerprints, a favorable distribution of colors among activated rows, or completion of a whole block.

## Parameter choice and total work

Use $k=\Theta((L/(ha))^{2/5})$, take $b$ a power of two within a constant factor of $\sqrt{k}$, $s=\Theta(b/\log(b+2))$ rounded up, and $t=\Theta(kba)$. Here $\log b=\Theta(a)$ and $G=O(b)$. The local bound becomes $O((1+r)b a+z)$. Deletions sum to at most $M$ over the entire run.

Set $P^*=q=N$ for the cap limit and comparison graph size in GZ Lemma 6.1, with the original source at zero, every other initial label infinite, no external forest, and no finite upper bound. Set $\ell=\lceil\log_2 N/t\rceil$. The input guard (17) holds eventually because $k\to\infty$, $a=o(t)$, $t=o(L)$, $k=o(t)$ and $h,\ell,t$ are polynomial in $L$. Use ordinary Dijkstra for the finite prefix where guards fail. Rounded powers of two can implement all parameter choices with integer operations.

Equations (18)–(20) of that lemma apply with $c_s=O(ba)$, $W_{\rm extra}=O(M)$ and degree bound $h$. They give time

$$
O\left(Nba(\ell+1+k(1+h+\ell/t))+M+
N((\ell+1)(t/k+1)+h(t+a)+a)\right)
=O(NL/k+Nht).
$$

The equality uses $t=\Theta(kba)$ and $\ell+1=O(L/t)$. The two terms balance at $O(N L^{3/5}(ha)^{2/5})$. The coloring pass fits since $s=O(t)$. The pair setup term is $O(Nh^2a^2/b)$, absorbed by $O(Nht)$ exactly up to constant factors when $ha=O(L^{4/9})$. The chosen cap enforces this. This proves the proposed bound subject to the imported GZ result and the preceding substitution.

The mathematical parameters differ from the small settings useful for Python tests. A simulation can validate candidate choices against direct scans and final distances against Dijkstra. Such tests do not certify the word-RAM running time.
