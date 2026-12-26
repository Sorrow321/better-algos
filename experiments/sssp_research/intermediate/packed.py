"""Packed common-head slot translation for the local forest prototype.

PackedTables(rows) accepts the same sorted (weight, head) rows as Tables.
translate(u, v, mask) moves selected outgoing slots of v to the slots of u
having the same heads. Translation depends only on the static rows. In
particular the caller remains responsible for intersecting with live slots.

One packed record contains r destination fields of w bits each. Field zero
denotes a missing match and field i+1 denotes destination bit i. Concatenate
the record with r selection bits to address a universal lookup table. Large
rows use multiple records with source and destination offsets. Only records
containing a match are stored. No array is indexed by a whole large row.

The table address budget is max(16, floor(log2(N)/8)) bits for N rows.
On usual Python platforms this means at most 65,536 table entries. Under
the asymptotic word-RAM interpretation, D = o(log N / log log N) implies
D * (D.bit_length() + 1) fits in this budget eventually. Then a whole
tail-pair map needs one lookup. The dictionary and arbitrary-width integers
are prototype conveniences. Python timing does not establish a RAM bound.

Run 'python -B packed.py' to check arbitrary orders, sparse maps, ties,
changing live masks and rows wider than the destination field range.
"""

from functools import lru_cache

if __package__:
    from .engine import Tables
else:
    from engine import Tables


@lru_cache(maxsize=8)
def _lookup(width, count):
    """Return translations for all codes, including unused non-injections."""
    selections = 1 << count
    field_mask = (1 << width) - 1
    bits = [0] + [1 << i for i in range(field_mask)]
    table = [0] * (1 << ((width + 1) * count))
    # Dropping the least selected source slot leaves an earlier selection.
    steps = [(mask ^ (mask & -mask), ((mask & -mask).bit_length() - 1) * width)
             for mask in range(1, selections)]
    for code in range(1 << (width * count)):
        base = code << count
        for selected, (prev, shift) in enumerate(steps, 1):
            target = (code >> shift) & field_mask
            table[base + selected] = table[base + prev] | bits[target]
    return tuple(table)


class PackedTables(Tables):
    """Drop-in Tables implementation with precompiled slot translations."""

    def __init__(self, rows, colors=None):
        super().__init__(rows, colors)
        degree = max((len(row) for row in rows), default=0)
        log_n = max(1, len(rows).bit_length() - 1)
        budget = max(16, log_n // 8)
        # Keep each lookup's answer to O(log N) bits, even for very wide
        # inputs. With budget=16, four 3-bit fields or two 7-bit fields fit.
        width = max(1, min(degree.bit_length(), max(7, log_n.bit_length())))
        count = max(1, min(degree, budget // (width + 1)))
        destination_span = (1 << width) - 1
        self._select = (1 << count) - 1
        self._table = _lookup(width, count) if self.translate_map else ()
        self._records = {}
        for pair, mapping in self.translate_map.items():
            codes = {}
            for j, i in mapping.items():
                source_offset = j - j % count
                target_offset = i - i % destination_span
                offsets = source_offset, target_offset
                field = i - target_offset + 1
                codes[offsets] = (codes.get(offsets, 0)
                                  | (field << ((j - source_offset) * width)))
            self._records[pair] = tuple(
                (src, dst, code << count) for (src, dst), code in codes.items()
            )

    def translate(self, u, v, mask):
        if u == v or not mask:
            return mask
        records = self._records.get((u, v))
        if not records:
            return 0
        table, select = self._table, self._select
        if len(records) == 1:
            src, dst, base = records[0]
            return table[base | ((mask >> src) & select)] << dst
        answer = 0
        for src, dst, base in records:
            answer |= table[base | ((mask >> src) & select)] << dst
        return answer


def _self_test():
    from random import Random

    rng = Random(260412)
    translations = comparisons = 0
    # The wide examples have only a few nonempty rows, keeping the input
    # sparse while exercising both the source and destination offsets.
    for degree in (0, 1, 2, 3, 4, 5, 7, 8, 12, 15, 16, 31, 32, 63, 64, 127,
                   128, 129, 256, 1025):
        n = 2 * degree + 6
        rows = [[] for _ in range(n)]
        for u in range(5):
            heads = list(range(6, degree + 6))
            if u >= 2:
                heads = rng.sample(range(6, n), degree * (u - 1) // 3)
            rng.shuffle(heads)
            rows[u] = sorted((rng.randrange(11), x) for x in heads)
        t = PackedTables(rows)
        assert len(t._table) <= 65536
        positions = [{head: i for i, (_, head) in enumerate(row)} for row in rows]
        for v in range(6):
            k = len(rows[v])
            masks = (range(1 << k) if k <= 12 else
                     [0, (1 << k) - 1, 1 << (k - 1)] + [rng.getrandbits(k) for _ in range(32)])
            for mask in masks:
                heads = {x for j, (_, x) in enumerate(rows[v]) if (mask >> j) & 1}
                for u in range(6):
                    expected = sum(1 << positions[u][x] for x in heads if x in positions[u])
                    assert t.translate(u, v, mask) == expected, (degree, u, v, mask)
                    translations += 1
        for _ in range(12):
            label = [(rng.randrange(4), rng.randrange(4), u, -1) for u in range(6)]
            for u in range(6):
                t.live[u] = rng.getrandbits(len(rows[u]))
            for u in range(6):
                for v in range(6):
                    if u == v:
                        continue
                    expected = 0
                    for i, (w, x) in enumerate(rows[u]):
                        j = positions[v].get(x)
                        if j is None or not ((t.live[v] >> j) & 1):
                            continue
                        a = (label[u][0] + w, label[u][1], u)
                        b = (label[v][0] + rows[v][j][0], label[v][1], v)
                        if a > b:
                            expected |= 1 << i
                    assert t.losers(u, v, label) == expected, (degree, u, v)
                    comparisons += 1
    print(f"Passed {translations} translations and {comparisons} losing-mask checks")


if __name__ == "__main__":
    _self_test()
