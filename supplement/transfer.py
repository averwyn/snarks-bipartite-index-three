"""Executable marked-edge expansion and tests for Section 2.
E consists of increasing integer vertex pairs. The construction assumes
a simple 3-edge-connected cubic bipartite H and a designated edge st.
"""

from itertools import combinations, product
from collections import Counter

if not __debug__:
    raise SystemExit("Use assertions")


def edge(x, y):
    return min(x, y), max(x, y)


def components(G, S):
    todo = set(S)
    while todo:
        start = todo.pop()
        order = [start]
        for v in order:
            block = G[v] & todo
            order.extend(sorted(block))
            todo.difference_update(block)
        yield set(order)


def states():
    standard = [(0, 0, i, j) for i, j in product(range(3), repeat=2) if i != j or i == j == 2]
    standard.extend((0, 1, 0, j) for j in (1, 2, 3))
    for a, b, x, y in standard:
        for c, e, i, j in ((a, b, x, y), (b, a, y, x)):
            yield c, e, i, j
            yield 1 - c, 1 - e, 3 - i, 3 - j


ALL = set(states())


def expand(E, s, t, c, e, dx, dy):
    """Outside degrees dx and dy already include the two link bits c,e.
    Return the internal bits of H-st and a branch name."""
    assert (c, e, dx, dy) in ALL
    if c == 1:
        labels, mode = expand(E, s, t, 0, 1 - e, 3 - dx, 3 - dy)
        return {k: 1 - v for k, v in labels.items()}, mode
    if e and dx:
        labels, mode = expand(E, t, s, 0, 1, 3 - dy, 3 - dx)
        return {k: 1 - v for k, v in labels.items()}, mode
    assert edge(s, t) in E
    G = {i: set() for e in E for i in e}
    for x, y in E:
        G[x].add(y)
        G[y].add(x)
    assert all(len(G[i]) == 3 and i not in G[i] for i in G)
    m = len(G) // 2
    if not e and (
        (m % 2 == 0 and dy == 1) or (m % 2 == 1 and (dx == 0 or (dy == 2 and dx == 1)))
    ):
        s, t, dx, dy = t, s, dy, dx
    order = [s]
    P = {s: 0}
    for i in order:
        for j in G[i]:
            if j not in P:
                P[j] = 1 - P[i]
                order.append(j)
            assert P[i] != P[j]
    assert len(P) == 2 * m
    R = {i for i in G if P[i] == 0}
    labels = {edge(s, t): 0}

    def assign(i, j, c):
        assert labels.setdefault(edge(i, j), c) == c

    def fix(i, c, skip):
        for j in G[i] - {skip}:
            assign(i, j, c)

    if e and m % 2:
        if dy == 2:
            mode = "unequal odd, pin"
            fix(s, 1, t)
            todo = set(G) - {s}
        else:
            mode = "unequal odd"
            P = {v: 1 - a for v, a in P.items()}
            todo = set(G)
    elif e and dy != 3:
        mode = "unequal even, center t"
        P = {v: 1 - a for v, a in P.items()}
        P[t] = 1
        fix(t, 1, s)
        for a in G[t] - {s}:
            fix(a, 0, t)
        todo = set(G) - {t} - G[t]
        parts = list(components(G, todo))
        u, v = sorted(G[s] - {t})
        bit = 0
        if len(parts) == 2:
            mode += " split"
            bit = len(next(U for U in parts if u in U) & R) % 2
        assign(s, u, bit)
        assign(s, v, 1 - bit)
    elif e:
        mode = "unequal even, center w"
        w = min(G[t] - {s})
        todo = set(G) - {w} - G[w]
        parts = list(components(G, todo))
        if len(parts) == 2 and len(next(U for U in parts if s in U) & R) % 2:
            (w,) = G[t] - {s, w}
            mode += " alternate"
            todo = set(G) - {w} - G[w]
            assert len(list(components(G, todo))) == 1
        P = {v: 1 - a for v, a in P.items()}
        P[w] = 0
        for u in G[w]:
            assign(u, w, 0)
            for v in G[u] - {w}:
                if edge(u, v) != edge(s, t):
                    assign(u, v, 1)
    elif m % 2 == 0:
        mode = "equal even"
        fix(s, int(dx == 0), t)
        todo = set(G) - {s}
    else:
        a, b = sorted(G[s] - {t})
        todo = set(G) - {s, t, a, b}
        parts = list(components(G, todo))
        assert len(parts) in (1, 2)
        lam = int(dy == 0) if len(parts) == 1 else len(parts[0] & R) % 2
        if lam * 2 != dy:
            mode = "equal odd split" if len(parts) == 2 else "equal odd connected"
            P = {i: 1 - P[i] for i in P}
            fix(s, 0, t)
            for v in (a, b):
                fix(v, 1, s)
            fix(t, lam, s)
        elif max(map(len, parts)) == 1:
            mode = "equal K33"
            z = min(R - {s})
            return {uv: int(z in uv) for uv in E - {edge(s, t)}}, mode
        else:
            mode = "equal odd split, new center"
            (w,) = G[t] & max(parts, key=len)
            P[w] = 1
            for j in G[w]:
                assign(w, j, 1)
                fix(j, 0, w)
            fix(s, 0, t)
            todo = set(G) - {s, w} - G[w]
    # The placeholder st contributes zero internally. Count the real t link.
    P[t] ^= e
    G[s].remove(t)
    G[t].remove(s)
    for block in components(G, todo):
        root = min(block)
        q = [root]
        parent = {root: None}
        for v in q:
            for u in sorted(G[v] & block):
                if u not in parent:
                    q.append(u)
                    parent[u] = v
        for v in reversed(q):
            parity = P[v]
            for u in G[v] - {parent[v]}:
                parity ^= labels.setdefault(edge(u, v), 0)
            if v != root:
                assign(v, parent[v], parity)
            else:
                assert parity == 0
    assert set(labels) == E and labels[edge(s, t)] == 0
    deg = {v: sum(labels[edge(v, u)] for u in G[v]) for v in G}
    deg[t] += e
    assert dx != deg[s] and dy != deg[t]
    labels.pop(edge(s, t))
    assert all(deg[x] != deg[y] for x, y in labels)
    return labels, mode


def graphs():
    yield "K33", {(i, j) for i in range(3) for j in range(3, 6)}
    cube = {edge(i, i ^ b) for i in range(8) for b in (1, 2, 4)}
    yield "cube", cube
    yield "Heawood", {(i, 7 + (i + j) % 7) for i in range(7) for j in (0, 1, 3)}
    # A center, its three neighbors, and two cubes with one vertex removed.
    H = {(0, i) for i in (1, 2, 3)}
    for offset in (3, 10):
        H.update((offset + i, offset + j) for i, j in cube if i != 0)
        H.update((i, offset + j) for i, j in zip((1, 2, 3), (1, 2, 4)))
    yield "double cube extension", H

    # One punctured cube and one punctured K33.
    H = {(0, i) for i in (1, 2, 3)}
    H.update((3 + i, 3 + j) for i, j in cube if i)
    H.update((i, 3 + j) for i, j in zip((1, 2, 3), (1, 2, 4)))
    H.update((i, j) for i in (11, 12, 13) for j in (14, 15))
    H.update((i, i + 10) for i in (1, 2, 3))
    yield "mixed star", H


def test():
    count = Counter()
    for name, E in graphs():
        vertices = set(sum(tuple(E), ()))
        for deleted in combinations(E, 2):
            G = {i: set() for i in vertices}
            for i, j in E - set(deleted):
                G[i].add(j)
                G[j].add(i)
            assert len(list(components(G, vertices))) == 1
        for s, t in sorted(E | {(b, a) for a, b in E}):
            for c, e, x, y in sorted(ALL):
                bits, mode = expand(E, s, t, c, e, x, y)
                assert set(bits) == E - {edge(s, t)}
                assert set(bits.values()) <= {0, 1}
                d = Counter({s: c, t: e})
                for (v, w), z in bits.items():
                    d[v] += z
                    d[w] += z
                assert d[s] != x and d[t] != y and all(d[v] != d[w] for v, w in bits)
                count[mode] += 1
        print(name, 2 * len(E) * len(ALL))
    print("edge records", len(ALL), "total expansions", sum(count.values()))
    print(dict(count))
    assert count["unequal even, center w alternate"] > 0
    for c, e, x, y in sorted(ALL):

        def possible():
            for ordinary, a, b in product(range(2), repeat=3):
                u = c + ordinary + a
                v = e + ordinary + b
                if u != x and v != y and u != v and (a, b, u, v) in ALL:
                    return True
            return False

        assert possible()
    print("parallel pair verified for all records")


if __name__ == "__main__":
    test()
