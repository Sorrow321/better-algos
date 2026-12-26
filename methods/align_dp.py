def _masks(s):
    # For large alphabets keep positions, avoiding quadratic space.
    if len(set(s)) > 64:
        positions = {}
        for i, x in enumerate(s):
            positions.setdefault(x, []).append(i)

        def get(x):
            if x not in positions:
                return 0
            bits = bytearray((len(s) + 7) // 8)
            for i in positions[x]:
                bits[i // 8] |= 1 << (i % 8)
            return int.from_bytes(bits, 'little')
        return get
    arrays = {x: bytearray((len(s) + 7) // 8) for x in set(s)}
    for i, x in enumerate(s):
        arrays[x][i // 8] |= 1 << (i % 8)
    masks = {x: int.from_bytes(bits, 'little') for x, bits in arrays.items()}
    return lambda c: masks.get(c, 0)


def lcs_lengths(a, b):
    occurrence = _masks(b)
    row = 0
    for x in a:
        possible = row | occurrence(x)
        row = possible & ~(possible - ((row << 1) | 1))
    data = row.to_bytes((len(b) + 7) // 8, "little")
    lengths = [0]
    for j in range(len(b)):
        lengths.append(lengths[-1] + ((data[j // 8] >> (j % 8)) & 1))
    return lengths


def hirschberg(a, b):
    out = []
    work = [(a, b)]
    while work:
        x, y = work.pop()
        if len(x) <= 1 or len(y) <= 1:
            out.append(x if x in y else y if y in x else "")
            continue
        mid = len(x) // 2
        l = lcs_lengths(x[:mid], y)
        r = lcs_lengths(x[mid:][::-1], y[::-1])
        cut = max(range(len(y) + 1), key=lambda i: l[i] + r[len(y) - i])
        work.extend([(x[mid:], y[cut:]), (x[:mid], y[:cut])])
    return "".join(out)


def _myers(a, b, trace):
    if not b:
        return len(a)
    matches = _masks(b)
    m = len(b)
    pos, neg = (1 << m) - 1, 0
    score = m
    end = 1 << (m - 1)
    for x in a:
        equal = matches(x)
        vertical = equal | neg
        horizontal = (((equal & pos) + pos) ^ pos) | equal
        vp = neg | ~(horizontal | pos)
        vn = pos & horizontal
        score += bool(vp & end) - bool(vn & end)
        shifted = (vp << 1) | 1
        pos = ((vn << 1) | ~(vertical | shifted)) & (2 * end - 1)
        neg = shifted & vertical
        if trace is not None:
            # Positive vertical and horizontal differences only.
            size = (m + 7) // 8
            trace.append(((vp & (2 * end - 1)).to_bytes(size, "little"),
                          pos.to_bytes(size, "little")))
    return score


def edit_distance(a, b):
    return _myers(a, b, None)


def edit_operations(a, b):
    rows = []
    _myers(a, b, rows)
    i, j = len(a), len(b)
    out = []
    while i or j:
        byte, bit = divmod(j - 1, 8)
        if i and j and a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif not j or (i and (rows[i - 1][0][byte] >> bit) & 1):
            i -= 1
            out.append(("delete", i, a[i]))
        elif not i or (rows[i - 1][1][byte] >> bit) & 1:
            j -= 1
            out.append(("insert", i, b[j]))
        else:
            i, j = i - 1, j - 1
            out.append(("replace", i, b[j]))
    return out
