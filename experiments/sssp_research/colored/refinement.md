# Smaller logarithmic factors with one queue entry per head

This optional refinement of the [colored search](proof.md) retains its proof dependencies, including [GZ Lemma 6.1](https://arxiv.org/html/2611.26453v2#S6). Use the same definitions of $n,m,L,a,D,N,M,h,k,b,s$ and $t$ with the parameter values below. All operations on weights are additions and comparisons. The argument proposes a deterministic bound

$$
O\left(n+m+(n+m/h)L^{3/5}h^{2/5}a^{1/5}\right),\qquad
h=\min\{D,\max(4,\lfloor L^{4/9}/a^{7/9}\rfloor)\}.
$$

For $L^{4/9}/a^{7/9}\le m/n\le L^{1/2}$ this becomes $O(mL^{1/3}a^{2/3})$. The derivation makes no claim of optimality, formal verification or priority.

## Constant-time row-pair lookup with integer tables

Each row has at most $h^2$ same-color partner identifiers, counting only partners with some shared head. The queries for **slot translations** use just one partner lookup and an integer mask translation. The queries for **losing masks** additionally make a binary search with real comparisons, still costing $O(a)$.

Here is one deterministic construction avoiding dynamic or randomized integer dictionaries. Give the routing vertices distinct $w=\lceil\log_2(N+2)\rceil$-bit integer names. For a row with $p$ sorted distinct partner names, build its compressed binary trie. Internal nodes test one bit, with tested positions strictly increasing on each root-to-leaf path, starting at the most significant end. Each leaf identifies a partner's rank in this sorted array. Store each tested position, child index and leaf rank in $O(\log(w+2))$ bits. The entire trie requires $O((p+1)\log(w+2))=o(w)$ bits since $p\le h^2=O(L^{8/9})$ and $w=\Theta(L)$. The actual partner identifiers and pair-record pointers are stored separately in the sorted array.

Build the trie by recursively splitting each non-singleton sorted interval at the first bit where its first and last names differ. A binary search finds the split in $O(\log(p+2))$ operations. For a constant-time first-difference operation, divide the two words into chunks of at most $\lfloor w/4\rfloor$ bits. A universal table on two chunks gives their first unequal bit or reports equality. At most a constant number of chunks is needed for large $w$. The time per row, including construction and bit packing, is $O(1+p\log(p+2))$. Summed over all rows this fits in $O(N+Pa)$ with $P$ the ordered common-head record count.

A second universal table takes the trie encoding, a node index, a chunk position and that chunk of a query name. It follows all successive tests inside this chunk until reaching a leaf or a later chunk. Invalid encodings may have a default response. Simulate the traversal by one lookup per successive chunk. At the final leaf, check the actual identifier against the query and reject a mismatch. Empty tries are handled directly. Thus each partner query uses constant time. The table has at most $2^{w/4+o(w)}$ entries, with at most polynomial in $w$ preparation per entry. Including the first-difference table, this costs $o(N)$ time and space.

All tables use integer indices. Fields can be packed by shifts and additions on disjoint ranges. One may implement chunk extraction by shifts and integer differences, with precomputed offsets, and use universal tables on the short encoded masks for all logical operations. These steps never inspect bits of real weights.

## Announcing row minima

In the [atomic lookahead](proof.md) replace the binary heap of row minima by a Fibonacci heap keyed by head identifier, with a tentative **priority** equal to the smallest proposal ever announced for that unvisited head during this search. The priority is a signature. Keep one watch list per exposed head. Each row currently exposing that head is linked into the list and has a handle for constant-time removal.

1. To expose a row, advance its buffer past any visited heads, refilling atomically as needed. If an eligible front proposal remains, link the row to its head and announce the proposal. Insert a new heap entry for that head if necessary, or decrease its priority if strictly better. Otherwise leave the heap unchanged.
2. Before changing a row's mask at a join, unlink its watch. Leave its previously announced heap priority in place even if no current row exposes that head. Invalidate its buffer and expose the row again after the merge. No extraction occurs during a join.
3. Extract the head of minimum priority. Visit it, remove all its watches, consume their front proposals, then expose those rows again. Activate a newly accepted row, applying any resulting joins, before the next extraction. The visit that ends a search may omit subsequent work. A row cannot expose a head twice without an intervening join or a new search.

The implementation may advance the extracted head's watches immediately before marking it visited. Each advanced row has already erased its unique slot to that head, so none can reannounce it. No other rows are exposed in that short interval. This is equivalent to marking the head visited first.

### Why a detached priority is safe

An announcement is made only for an unvisited non-low head below the bound. Active labels are fixed. Unvisited head labels do not change. Thus every announcement still in the heap corresponds to a valid proposal from an active row, even if its watch was later detached. In particular the low-slot deletion rule cannot remove an announced slot while its head is unvisited.

Let $p$ be the globally minimum eligible live proposal. The group containing its row cannot suppress it, since no better live proposal to that head exists. It is also the least eligible proposal in that row. Between completed steps, every nonempty row has been exposed with visited fronts removed. Hence $p$ has been announced. Every heap priority is at least $p$ and some priority is at most $p$. The priority extracted is exactly $p$. By simplicity of the routing graph and the signature's head and predecessor fields the winning row is unique, so it must be watching the extracted head. An empty heap likewise implies exhaustion. This also explains why a formerly announced priority never needs an increase or an explicit deletion at a join.

### Charging all announcements

Let $r\le k$ count retained vertices in the search prefix, $z_{\rm low}$ count permanent slot deletions, and $G=r/b+s\log_2 b$ bound the number of active groups at any visit. The preceding [buffer accounting](proof.md) bounds all buffered entries consumed because of visits, including stale entries encountered inside an exposure, by $rG$. Each watch advanced at extraction consumes one of these entries. Each announcement follows either a row activation, a new group membership after a join, or a watch advance. Therefore the number of announcements, including those later detached, is

$$
O\left(r(1+\log b)+rG\right).
$$

There are no announcements for low heads or for heads already visited. Each head enters the heap at most once. At most $r$ head extractions occur, and heap size is at most the total number of announcements, including detached ones. The usual Fibonacci-heap bounds give constant amortized time per insertion or decrease and $O(\log(k+2))$ per extraction for the choices below. The standard nonnegative potential also bounds prefixes starting empty. Cleanup can clear all touched handles and unextracted nodes in time linear in the number of announcements. No array proportional to the whole graph is reinitialized inside a search.

Constant-time translations now cost $O(r^2/b)$ in total. The real pair queries still cost $O(rb a)$. Atomic refills, heaps and all auxiliary work therefore take

$$
O\left((1+r)(b a+k/b+s\log(b+2)+s+\log(k+2))+z_{\rm low}\right).
$$

## Balance

Choose

$$
k=\Theta\left((L/(h\sqrt a))^{2/5}\right),\quad
b=\Theta(\sqrt{k/a}),\quad s=\Theta(b),\quad
t=\Theta(k^{3/2}\sqrt a),
$$

with $b$ a power of two. In the stated range $\log b=\Theta(a)$ and $b$ grows as a positive power of $L$ up to logarithmic factors. The local coefficient in GZ (18) is $O(\sqrt{ka})$ and all low-slot deletions cost $O(M)$ over the whole execution. The guard and substitution arguments of the [base proof](proof.md) give

$$
O(NL/k+Nht)=O(NL^{3/5}h^{2/5}a^{1/5}).
$$

The pair setup term is $O(Nh^2a/b)$. Dividing by $Nht$ yields $O(h^{9/5}a^{7/5}/L^{4/5})$, bounded at the chosen degree cap. The greedy coloring cost fits because $s=O(t)$. The other setup terms are smaller. With $N=O(n+m/h)$ this proves the proposed bound under the same imported assumptions. For densities above the cap, substituting $h=\Theta(L^{4/9}/a^{7/9})$ gives $O(mL^{1/3}a^{2/3})$.

The [Python prototype](solver.py) uses a Fibonacci heap with touched handles and one watch collection per exposed head. Python dictionaries simulate the integer lookup interface, so timing that program does not establish the theoretical table bounds.
