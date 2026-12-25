"""Finite certificates for the bipartite-index-three argument. Python 3.10+."""

from itertools import combinations, combinations_with_replacement, product
from collections import Counter
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Run with assertions enabled")

MATCH = ((0, 1), (2, 3), (4, 5))
TWO = tuple(e for e in combinations(range(6), 2) if e not in MATCH)
THREE = tuple(product(*MATCH))


def lists(a, b):
    """Unordered contacts for a singletons and b two-exit leaves."""
    for t in combinations_with_replacement(THREE, a):
        counts = Counter(v for e in t for v in e)
        if max(counts.values(), default=0) > 2:
            continue
        for d in combinations_with_replacement(TWO, b):
            c = counts.copy()
            c.update(v for e in d for v in e)
            if all(c[i] == 2 for i in range(6)):
                yield t + d


def edges(q):
    return list(MATCH) + [(i + 6, v) for i, e in enumerate(q) for v in e]


def incidence(n, E):
    rows = [[] for _ in range(n)]
    for i, (v, w) in enumerate(E):
        rows[v].append(i)
        rows[w].append(i)
    return rows


def find_open(E):
    g = incidence(12, E)
    masks = [sum(1 << j for j in row) for row in g]
    ans = {}
    for b in range(1 << 15):
        d = [(b & m).bit_count() for m in masks]
        if any(d[v] == d[w] for v, w in MATCH):
            continue
        c = [1 - x % 2 for x in d[6:]]
        for i, x in enumerate(c):
            d[6 + i] += x
        if all(d[v] != d[w] for v, w in E):
            ans[sum(c) % 2] = format(b, "015b")[::-1] + "".join(map(str, c))
            if len(ans) == 2:
                return (ans[0], ans[1])
    raise AssertionError(E)


if __name__ == "__main__":
    res = [find_open(edges(L)) for L in lists(0, 6)]
    assert len(res) == 40
    Path(__file__).with_name("open.json").write_text(
        json.dumps(res, indent=1), encoding="ascii", newline="\r\n"
    )
    print(len(res), "lists, two words each")
