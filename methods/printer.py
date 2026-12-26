"""Exact adaptive Strange Printer. See notes/adaptive.md for proof and scope."""

from collections import Counter
from itertools import groupby

if __package__:
    from .printer_core import strange_printer as four_russians
else:
    from printer_core import strange_printer as four_russians


def decompose(s):
    """Return (offset, cores) satisfying C(s) = offset + sum(C(t) for t in cores)."""
    letters = [c for c, _ in groupby(s)]
    next_pos = [-1] * len(letters)
    last = {}
    for i, c in enumerate(letters):
        if c in last:
            next_pos[last[c]] = i
        last[c] = i

    last.clear()
    stack, tokens, cores = [], [], []
    offset = 0
    for i, c in enumerate(letters):
        tokens.append(c)
        if c in last:
            left = last[c]
            end = i
            # An earlier arc now connects all frames that started after it.
            while stack[-1][0] > left:
                _, upper, _ = stack.pop()
                end = max(end, upper)
            pos, upper, base = stack.pop()
            end = max(end, upper)
            if end > i:
                stack.append((pos, end, base))
            else:
                # All letters communicating with the outside use an endpoint.
                block = tokens[base:]
                counts = Counter(block)
                offset += sum(f == 1 for f in counts.values())
                present = (ch for ch in block if counts[ch] > 1)
                core = "".join(ch for ch, _ in groupby(present))
                if core:
                    cores.append(core)
                keep = [block[0], c] if c != block[0] else [c]
                offset -= len(keep)
                tokens[base:] = keep

        last[c] = i
        if next_pos[i] >= 0:
            stack.append((i, next_pos[i], len(tokens) - 1))

    # No two remaining tokens have the same letter.
    assert len(set(tokens)) == len(tokens)
    return offset + len(tokens), cores


def strange_printer(s: str, solve_core=four_russians) -> int:
    offset, cores = decompose(s)
    return offset + sum(solve_core(t) for t in cores)
