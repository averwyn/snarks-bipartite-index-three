"""Prepare tests of actual internal feasibility on small six-exit pieces.
Run from the supplementary root. Only the profile description, outside bits and outside
degrees are extracted. Local certificate answers and parity pins are ignored.
"""

from collections import defaultdict, deque
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from review_model import load
from review_pieces import unlabeled, boundary


def pair_order(T):
    P, p, H = T
    f = len(P)
    leaves = sum(P, ())
    S = tuple(i for i in range(6) if i not in leaves)
    if f == 3:
        return ("star", p), leaves
    if f == 2:
        key = ("joint", p) if H is None else ("double", p, *H)
        return key, leaves + S
    if f == 1 and len(H) == 2:
        j, mu = H
        A = (S[0], j)
        B = tuple(i for i in S if i not in A)
        nu = (1 + p + mu) % 2
        if mu > nu:
            mu, nu, A, B = nu, mu, B, A
        return ("split", p, mu, nu), leaves + A + B
    (A,) = H
    return ("normal", p, f), leaves + A + tuple(i for i in S if i not in A)


def requests():
    out = defaultdict(set)
    for k in [2, 3]:
        for name, (tables, records) in load("cases%d" % k).items():
            C = [tuple(map(int, X)) for X in name.split("-")]
            index = [
                list(map(pair_order, T)) if len(X) == 6 else [] for X, T in zip(C, tables)
            ]
            slots = sum(C, ())
            for bits, parts in records:
                b = tuple(map(int, bits))
                d = [
                    b[j // 2] + sum(b[i + 3] for i, t in enumerate(slots) if t == j)
                    for j in range(6)
                ]
                j = 3
                for X, D, ix in zip(C, parts, index):
                    if len(X) == 6:
                        # 0..5 encodes bit and degree-minus-bit of the outside endpoint.
                        record = tuple(
                            2 * (d[v] - b[j + i]) + b[j + i] for i, v in enumerate(X)
                        )
                        for i in D:
                            key, order = ix[int(i)]
                            out[key].add(tuple(record[a] for a in order))
                    j += len(X)
    return out


def rearrange(key, q):
    # Generate relabelings by elementary swaps, including the change of
    # reference piece in alpha/beta when its position changes.
    t, p, *rest = key

    def flip(i, j):
        a = list(q)
        a[i], a[j] = a[j], a[i]
        return tuple(a)

    if t in ("normal", "free"):
        (f,) = rest
        if f:
            yield key, flip(0, 1)
        for j in range(2 * f + 1, 6):
            if t == "free" or j != 2 * f + 2:
                yield key, flip(j, j - 1)
    elif t == "split":
        for i in (0, 2, 4):
            yield key, flip(i, i + 1)
        if rest[0] == rest[1]:
            yield key, q[:2] + q[4:] + q[2:4]
    elif t in ("joint", "star", "double"):
        for i in (0, 2):
            yield key, flip(i, i + 1)
        if t == "double":
            x, y = rest
            yield (t, p, x ^ p, y), q[2:4] + q[:2] + q[4:]
            yield (t, p, x, y ^ p), flip(4, 5)
        else:
            yield key, q[2:4] + q[:2] + q[4:]
            yield key, flip(4, 5)
            if t == "star":
                yield key, q[:2] + q[4:] + q[2:4]
    else:
        raise ValueError(key)


def close(out):
    for key in list(out):
        if key[0] == "normal":
            out["free", *key[1:]] = set(out[key])
    todo = deque((k, q) for k in out for q in out[k])
    while todo:
        for h, r in rearrange(*todo.popleft()):
            if r not in out[h]:
                out[h].add(r)
                todo.append((h, r))
    for p in (0, 1):
        for x, y in product((-1, 0, 1), repeat=2):
            if min(x, y) >= 0:
                continue
            for i, j in product((0, 1), repeat=2):
                if x in (-1, i) and y in (-1, j):
                    out["double", p, x, y] |= out["double", p, i, j]
    return out


def shape_of(n, A):
    m = n + 2
    V = set(range(n + m))
    R = set(range(m))
    L = V - R
    adj = {i: set() for i in V}
    edges = []
    for i, mask in enumerate(A):
        for j in range(n):
            if mask & (1 << j):
                adj[i].add(m + j)
                adj[m + j].add(i)
                edges.extend([i, m + j])

    def cc(U):
        rem = set(U)
        pieces = []
        while rem:
            seen = {rem.pop()}
            q = list(seen)
            for z in q:
                nxt = adj[z] & rem
                rem -= nxt
                seen |= nxt
                q.extend(nxt)
            pieces.append(seen)
        return pieces

    if len(cc(V)) != 1:
        return
    T = sorted(i for i in R if len(adj[i]) == 1)
    S = sorted(i for i in R if len(adj[i]) == 2)
    U = [next(iter(adj[v])) for v in T]
    B = V - set(T)
    f = len(T)
    p = m % 2
    if f == 3:
        key = ("star", 2 if len(B) == 1 else p)
    elif f == 2:
        if U[0] == U[1]:
            key = ("joint", p)
        else:

            def ref(drop, v, cls):
                groups = cc(B - set(drop))
                if len(groups) == 1:
                    return -1
                return len(next(g for g in groups if v in g) & cls) % 2

            key = ("double", p, ref(S, U[0], R), ref(U, S[0], L))
    elif f == 1 and len(cc(B - {U[0]})) == 2:
        groups = sorted((len(g & L) % 2, sorted(g & set(S))) for g in cc(B - {U[0]}))
        (x, a), (y, b) = groups
        S = a + b
        key = ("split", p, x, y)
    else:
        bad = [ab for ab in combinations(S, 2) if len(cc(B - set(ab))) > 1]
        assert len(bad) <= 1
        if bad:
            a, b = bad[0]
            S = [a, b] + [i for i in S if i not in (a, b)]
        key = ("normal" if bad else "free", p, f)
    slots = [v for i in T for v in (i, i)] + S
    assert len(slots) == 6
    return key, [n + m, len(edges) // 2] + edges + slots


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    tests = close(requests())
    graphs = defaultdict(list)
    for n in range(1, 8):
        for A in unlabeled(n):
            if not boundary(n, A):
                continue
            rec = shape_of(n, A)
            if rec:
                graphs[rec[0]].append(rec[1])
    assert sum(map(len, graphs.values())) == 2051
    with open("test_ports.txt", "w", encoding="ascii") as file:
        for key in sorted(graphs):
            W = graphs[key]
            Q = tests[key]
            assert Q
            print(key, len(W), len(Q))
            print(len(W), len(Q), file=file)
            for row in W:
                print(*row, file=file)
            for q in sorted(Q):
                print(*q, file=file)
    print("queries", sum(len(graphs[key]) * len(tests[key]) for key in graphs))
