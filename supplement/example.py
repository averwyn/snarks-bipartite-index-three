"""A 20-vertex test with a two-edge cut having two nonbipartite sides.
Uses the four-leaf construction of Lemma 11 and the outside.json record.
"""

from itertools import combinations, product
from pathlib import Path
from collections import Counter
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled")


def edge(i, j):
    return min(i, j), max(i, j)


def side(h, step):
    # Outer pentagon minus h--(h+1), inner five-cycle and spokes.
    return (
        {edge(h + i, h + (i + 1) % 5) for i in range(1, 5)}
        | {edge(h + i + 5, h + (i + step) % 5 + 5) for i in range(5)}
        | {edge(h + i, h + i + 5) for i in range(5)}
    )


cut = {(0, 10), (1, 11)}
E = side(0, 2) | side(10, 1) | cut
V = set(range(20))
A = {0, 1, 3, 7, 8, 9, 12, 14, 15, 16, 18}
R = V - A
M = {(7, 9), (3, 8), (15, 16)}
B = {10, 11, 12, 13, 14, 17, 18, 19}


def components(edges):
    rem = V.copy()
    while rem:
        q = [rem.pop()]
        for x in q:
            for a, b in edges:
                if x == a and b in rem:
                    rem.remove(b)
                    q.append(b)
                if x == b and a in rem:
                    rem.remove(a)
                    q.append(a)
        yield set(q)


def tait(todo, masks):
    if not todo:
        return True
    a, b = min(todo, key=lambda ij: 3 - (masks[ij[0]] | masks[ij[1]]).bit_count())
    for c in (1, 2, 4):
        if c & (masks[a] | masks[b]):
            continue
        masks[a] += c
        masks[b] += c
        if tait(todo - {(a, b)}, masks):
            return True
        masks[a] -= c
        masks[b] -= c
    return False


def check_graph():
    assert len(E) == 30 and Counter(v for e in E for v in e) == Counter({v: 3 for v in V})
    assert all(
        (x, y) not in E or (x, z) not in E or (y, z) not in E
        for x, y, z in combinations(sorted(V), 3)
    )
    assert all(len(list(components(E - {e}))) == 1 for e in E)
    assert [set(z) for z in sorted(components(E - cut), key=min)] == [
        set(range(10)),
        set(range(10, 20)),
    ]
    for h, k in ((0, 2), (10, 1)):
        assert all(edge(h + 5 + i, h + 5 + (i + k) % 5) in E for i in range(5))
    assert all(
        frozenset(F) == cut or len(list(components(E - set(F)))) == 1
        for F in combinations(E, 2)
    )
    assert not tait(E, [0] * 20)
    assert {e for e in E if len(A.intersection(e)) != 1} == M
    # Every vertex bipartition up to global complementation.
    best = min(sum((v >> a & 1) == (v >> b & 1) for a, b in E) for v in range(1 << 19))
    assert best == 3
    print(
        "20 vertices, b =",
        best,
        "unique 2-edge cut, odd cycles on both sides, no Tait coloring",
    )


def label():
    record = json.loads(Path(__file__).with_name("outside.json").read_text("ascii"))
    fixed = {(0, 10): 0, (1, 11): 1, (15, 16): 0}
    for x, y in E - {(15, 16)}:
        if x in (15, 16) or y in (15, 16):
            fixed[x, y] = int(16 in (x, y))
    inside = sorted(e for e in E if set(e) <= B)
    for bits in product(range(2), repeat=len(inside)):
        data = fixed | dict(zip(inside, bits))
        deg = {v: sum(b for e, b in data.items() if v in e) for v in B}
        if all(deg[v] % 2 == int(v in R) for v in B):
            break
    else:
        raise AssertionError("No parity extension")
    assert deg[10] == 1 and deg[11] in (1, 3)
    # List 0, two singleton symbols, link record (0,1,1,d(11)).
    pos = (3 * 2 + 2) * 4 + (deg[11] == 3)
    word = record[pos]
    rest = [(3, 8), (7, 9)]
    for leaf, u, v, other in [(4, 3, 9, 0), (5, 8, 7, 0), (2, 3, 7, 1), (6, 8, 9, 1)]:
        rest.extend(edge(leaf, i) for i in (u, v, other))
    data.update(zip(rest, map(int, word)))
    assert set(data) == E and set(data.values()) == {0, 1}
    d = [sum(b for e, b in data.items() if v in e) for v in range(20)]
    assert all(d[x] != d[y] for x, y in E)
    print("outside record (zero-based)", pos, word)
    print("ones", sorted(e for e in data if data[e]))
    print("degrees", d)
    print("all 30 edges verified")


if __name__ == "__main__":
    check_graph()
    label()
