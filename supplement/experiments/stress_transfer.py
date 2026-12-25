"""Recompute records of each marked-edge expansion on small bipartite graphs.
Use with original unmodified transfer.py in the parent folder and pieces.g6 in this directory.
"""

import sys
from pathlib import Path
from itertools import product
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import transfer


def decode(line):
    n = ord(line[0]) - 63
    bits = iter(int(k) for a in line[1:] for k in f"{ord(a) - 63:06b}")
    E = {(u, v) for v in range(n) for u in range(v) if next(bits)}
    assert Counter(i for e in E for i in e) == Counter({i: 3 for i in range(n)})
    return n, E


def split(n, E):
    a = [set() for _ in range(n)]
    for i, j in E:
        a[i].add(j)
        a[j].add(i)
    for x in range(n):
        left = set(range(n)) - a[x] - {x}
        q = [left.pop()]
        for v in q:
            q.extend(a[v] & left)
            left.difference_update(a[v])
        if left:
            return True
    return False


def allowed(c, e, i, j):
    if c == e:
        return i != j or (i == j == 2 - c)
    if c == 0:
        return i == 0 or j == 3
    return i == 3 or j == 0


def check():
    assert __debug__
    states = {
        (c, e, x + c, y + e)
        for c, e in product(range(2), repeat=2)
        for x, y in product(range(3), repeat=2)
        if allowed(c, e, x + c, y + e)
    }
    assert len(states) == 24 and states == transfer.ALL
    count = Counter()
    seen = Counter()
    types = Counter()
    for line in Path("pieces.g6").read_text().splitlines():
        n, E = decode(line.strip())
        if n > 20 and not split(n, E):
            continue
        seen[n] += 1
        for edge in E:
            H = E - {edge}
            for s, t in (edge, edge[::-1]):
                for c, e, x, y in states:
                    labeling, mode = transfer.expand(E, s, t, c, e, x, y)
                    assert set(labeling) == H
                    d = [0] * n
                    d[s], d[t] = c, e
                    for (i, j), z in labeling.items():
                        assert z == 0 or z == 1
                        d[i] += z
                        d[j] += z
                    assert d[s] != x and d[t] != y
                    assert all(d[i] != d[j] for i, j in H)
                    count[n] += 1
                    types[mode] += 1
        if sum(seen.values()) % 200 == 0:
            print("processed", sum(seen.values()), sum(count.values()), flush=True)
    for n in sorted(seen):
        assert count[n] == seen[n] * n * 72
        print(n, seen[n], count[n])
    print("total", sum(seen.values()), sum(count.values()), "branches", len(types))
    print(sorted(types.items()))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
