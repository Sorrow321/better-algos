# Random roots with persistent small components

This is a proposal for bounding **accepted activations in one preparation**. It changes the stopping rule. It does not establish a faster SSSP bound. We rely on the witness conventions and the forward greedy search of [GZ §§3–4](https://arxiv.org/html/2611.26453v2#S3) and the admissibility interface of [GZ, DFS variant §3](https://arxiv.org/html/2611.29660v1#S3).

## Why a naive random permutation can fail

An early source with a promising route to a chosen vertex $v$ may fill its size quota on a different branch. Later searches can lower labels on that branch, making the same branch cheaper to explore. A record-minimum proof that silently treats eligible sources as a fixed set misses this change.

Here is a family illustrating the issue for the rule that discards every exhausted tree. Give $g$ layers decreasing positive offer prices to a common sink $v$. Each layer contains $\Theta(g\log g)$ copies of its offer root. All input sources have the same distance and independent uniform permutation times. Each copy has a private binary tree of $b=\Theta(g^2\log g)$ tester leaves $t$. An independent input source $y_t$ can reach its own tester at cost zero, while the copy reaches it at cost one. A tester has a private descending zero-cost chain of $h$ vertices. All tester and chain proposals precede the expensive offer. The offer goes through a common balanced binary fan-in tree with fewer than $h$ vertices on each root-to-sink path, for $h=\Theta(\log g)$. The costs on the fan-in tree itself are zero. A binary supply tree can give every input source the same initial distance. This keeps both degrees bounded.

When a copy appears at time $u$, the number of its testers for which $y_t$ appears later is a binomial variable with parameters $b,1-u$. Each tester is retained regardless of rejection. Exactly the testers with later independent sources activate their chain, apart from trials cut short by the size limit. If an independent source ran first, its complete private search was exhausted and discarded. Add a private cheap dummy chain to layer $i$ so its total cheap count, if uninterrupted, is

$$
k-h j_i+h\,\mathrm{Binomial}(b,1-u),
\qquad j_i=\lfloor b(1-i/(g+1))\rfloor.
$$

Choose a common $k=\Theta(bh)$ large enough that each dummy chain has positive length. The total includes the copy itself and every private tree vertex. Thus the copy either stops before its offer, touching only private vertices, or has at least $h$ places left and cannot stop on the common path. Independent sources appearing after a stopped copy may contact a private tree but cannot affect another copy.

By a binomial tail bound and a union bound over the copies, with high probability no layer reaches the common path before time $i/(g+1)-1/(5(g+1))$, and every copy after $i/(g+1)+1/(5(g+1))$ passes its private test. With the chosen multiplicity each layer has a copy in the following interval of width $1/(5(g+1))$, simultaneously with high probability. The first successful copy in each layer therefore strictly improves the offer at $v$. This yields $\Omega(g)$ records in a preparation whose size is polynomial in $g$. It refutes a uniform $O(\log |S|)$ estimate with arbitrary local parameters. It does not refute an $O(\log n)$ estimate when the top-level graph size $n$ is exponentially larger than the preparation.

## Proposed rule

Fix a call with input sources $S$, lower threshold $A$, upper bound $B$, limit $k$ and initial label snapshot $C$. Use the global outer context, where the true ordering is fixed. Consider the roots in random permutation order. Retain the connected components of **all** earlier searches within this preparation, including exhausted ones, counting each distinct retained endpoint once. Components are formed only by the first-retention edges. A current search unions with every component it touches. Call a component large once its size reaches $k$.

1. Skip a root already in a large component. Also skip a root previously accepted by an exhausted search if it is still in a small component. A previously rejected root in a small component still needs a search.
2. Otherwise perform the greedy local search. Retain the root and select minimum proposals to new non-low heads below $B$, retaining them even upon rejection. Activate accepted heads, including equal-signature acceptances. Stop immediately when the merged component reaches $k$ or when it touches an already large component. The union sizes count **previous** small-component vertices too.
3. At the end use the ordinary tree pieces in large components. Retire all sources in the final small components and return their activated vertices through $W$. A component with no source does not arise. Use just a spanning tree of the retained edges, discarding cycle-closing edges.

Inactive low slots can be treated as absent throughout the preparation, because labels newly written by it extend a witness at least $A$. The set of heads below $A$ is fixed within the preparation. For generality assume all permanently deleted slots from earlier calls are excluded from the fixed graph here.

Every ordinary activation is legitimate. Every retained vertex has fixed true rank in the call interval by the same argument as the ordinary forest. Every final small component consists only of exhausted searches and contains fewer than $k$ vertices. A complete root there either searched to exhaustion or was accepted with a complete witness by an earlier exhausting search. Starting from that root, every canonical descendant below $B$ was reached with a complete witness in the component. This follows by induction along its canonical path, since each next canonical proposal is valid and the greedy order cannot visit that head first with a worse proposal. These facts give the DFS interface (A1)–(A4). Representing components efficiently is an additional implementation question.

## Immutable footprints and decreasing eligibility

For each input root $x$, define a hypothetical footprint $R_x$ from its **entry** label $C(x)$. Include the vertices of all continuations that respect the entry caps at each prefix and stay below $B$. Also include all non-low one-edge endpoints below $B$ from these continuations, even if the endpoint would reject the offer. These sets are proof objects. They need not be computed.

For a pending root not previously activated or in a large component, join $R_x$ to every previous component meeting it. Say the root is eligible if the resulting union has fewer than $k$ vertices. Eligibility only decreases under unions and the consumption of roots.

* Every actual reached vertex belongs to $R_x$, since the starting label has not changed and all current caps are at most the entry caps. Eligibility therefore implies exhaustion.
* Conversely, after an exhaustion, every vertex in $R_x$ belongs to the resulting component. In a small component, an activated vertex has a latest accepted label that was expanded in an exhausted search. For every outgoing non-low offer below $B$ from that label, its head belongs to the component, and the head label is at most the offer. Indeed the greedy search either considered this head or visited it by an earlier no-worse offer. If a threshold-qualified offer to a head is strictly better than its entry cap, that head now has an activation in this component. On equality it also has an activation when the offer is accepted. Along any entry-feasible path, induction therefore supplies activated prefixes with no-worse labels. This captures the rejected one-edge fringe as well. A large component could not have been met in an exhaustion. Thus exhaustion implies eligibility.

Stopping searches can activate any one vertex at most once in total during this preparation. After such a search that vertex is in a large component and no later search can activate it before stopping. Count the last contact as a retention rather than an activation.

## Record argument for an individual vertex

Fix $v$. For a root with an entry-feasible path to $v$, let $f_x$ be its minimum **full** entry-feasible witness to $v$. Order these witnesses lexicographically as in GZ. When two full walks are identical, order their roots by increasing inherited prefix length. Distinct such roots occupy different positions on that walk.

At any point let the candidates be the eligible unconsumed roots with $f_x$ no worse than the current full witness to $v$. This set only shrinks. A selected candidate activates $v$ with witness $f_x$. To see this, take its best entry-feasible path. If an earlier expansion had provided a strictly better label at any prefix, propagation through the suffix in the intersecting small component would have provided a strictly better witness at $v$, contradicting candidacy. If a different proposal wins within the current search, it cannot be a strictly better feasible route. The greedy first-deviation argument therefore allows every prefix, including an equal proposal. Conversely a root that exhausts and activates $v$ must have been a candidate.

After the activation, all worse full offers are ineligible for a record. Every equal offer with a deeper root is consumed too, since the successful route passed through that deeper root and activated it. Thus, given $q$ candidates just before an actual permutation step, conditional on selecting a candidate now, its rank is uniform among them and at most the strictly earlier ranks can remain. With potential $H_q=\sum_{j=1}^q 1/j$ the expected decrease conditional on a hit is at least one, since

$$
H_q-\frac1q\sum_{j=0}^{q-1}H_j=1.
$$

Other steps never increase this potential. The expected number of exhausted activations of $v$ is at most $H_{|S|}$, in addition to at most one stopping activation. No independence between previous decisions and the current candidate set is needed, only a uniform next element conditional on the revealed prefix.

## Aggregate over full calls

There is a smaller logarithm when summing the potential over vertices. Write $q_v$ for the initial number of candidates of $v$ and $R$ for the number of true ranks in the handled interval of a full call. Each initially eligible root has a footprint of fewer than $k$ vertices. Its entry-feasible endpoints lie in the call interval. Thus $\sum_v q_v\le k|S|$. Concavity of the logarithm, $H_q\le 2\log(1+q)$ with natural logarithms, and $|S|\le R$ imply

$$
\sum_v H_{q_v} \le 2R\log(1+k|S|/R) \le 2R\log(1+k).
$$

The extra stopping activations cost at most $R$. To avoid conditioning on a random return type, apply this estimate only when the number of canonical targets at entry is below the output quota $H_j$. These calls are guaranteed to be full by the recursion contract. Their handled intervals at one level are disjoint. In all other calls either a full or a partial return has at least $H_j$ outputs, so the deterministic bound $k|S|\le H_j$ pays for all visits. Conditioning only on the history up to call entry and then summing gives an $O(N\log(1+k))$ expected total for accepted activations at a level. This argument does not require $k$ to be a power of the logarithm.

## Remaining gap

This is an argument for accepted activations. It does not bound all retained endpoints by a logarithmic multiplicity. Many rejected neighbors can be inspected with each activation, and this can cost a factor of the degree. Moreover the harmonic factor per call can be much larger than the desired local coefficient. Additional work would be needed on the cost of component unions, the effect on partial calls and the charging of worklist operations. No improved exponent for unrestricted SSSP follows here.
