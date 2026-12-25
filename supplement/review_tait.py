"""Third calculation of the main table using explicit sets and color constraints."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import prod
from review_model import G, I, M, bits, coverage, flat, load, pairs, renamed, shape, universe
from review_small import matchings

perfect = sorted(matchings((1,) * 6))
assert len(perfect) == 15


def families():
    # Choose the missing pairs first. Generate only subsets of perfect matchings
    # on their complement, and require every complement edge to occur >= 2 times.
    for covered in product(bits, repeat=6):
        for Z in matchings(covered):
            V = [i for i, P in enumerate(perfect) if set(P).isdisjoint(Z)]
            for n in range(1 + len(V)):
                if n * 3 < 2 * (15 - len(Z)):
                    continue
                for H in combinations(V, n):
                    c = Counter(e for i in H for e in perfect[i])
                    if min(c.values()) >= 2 and len(c) == 15 - len(Z):
                        yield frozenset(Z), frozenset(H)


supports = list(families())
assert len(supports) == len(set(supports)) == 267


def structural(L, side=-1, cut=()):
    # Tarjan low-link values, traversing by edge ID to retain parallel edges.
    N = 6 + len(L)
    A = [[] for _ in range(N + int(side >= 0))]
    E = list(M)
    for j, X in enumerate(L):
        for idx, v in enumerate(X):
            E.append((v, N if side == j and idx in cut else 6 + j))
    if side >= 0:
        E.append((6 + side, N))
    for eid, (a, b) in enumerate(E):
        A[a].append((eid, b))
        A[b].append((eid, a))
    order = {}
    ok = True

    def dfs(v, skip):
        nonlocal ok
        order[v] = low = len(order)
        for i, w in A[v]:
            if i == skip:
                continue
            if w not in order:
                l = dfs(w, i)
                if l > order[v]:
                    ok = False
            else:
                l = order[w]
            low = min(low, l)
        return low

    dfs(0, -1)
    return ok and len(order) == len(A)


def route(L, H):
    # One color variable per equal-slot pair or triple port.
    # Solve the inequality graph on these variables by backtracking, without
    # trying the 64 endpoint bit choices or permuting local color strings.
    domains = []
    edges = [[] for _ in I]
    family = iter(H)
    groups = []
    for X in L:
        parts = perfect[next(family)] if len(X) == 6 else tuple((i,) for i in range(3))
        groups.append(list(range(len(domains), len(domains) + 3)))
        for part in parts:
            incident = [X[i] for i in part]
            if len(set(incident)) < len(incident):
                return False
            for v in incident:
                edges[v].append(len(domains))
            domains.append({0, 1, 2} - {v // 2 for v in incident})
    assert all(len(group) == 2 for group in edges)
    adj = [set() for _ in domains]
    for group in groups + edges:
        for i, j in combinations(group, 2):
            adj[i].add(j)
            adj[j].add(i)

    def solve(D):
        if not D:
            return True
        i = min(D, key=lambda z: len(D[z]))
        for q in D[i]:
            B = {j: d - {q} if j in adj[i] else d for j, d in D.items() if j != i}
            if solve(B):
                return True
        return False

    return solve(dict(enumerate(domains)))


def exclusion(L):
    valid = structural(L)
    masks = []
    for j, X in enumerate(L):
        if len(X) != 6:
            continue
        good = {e for e in pairs if X[e[0]] != X[e[1]] and structural(L, j, e)}
        masks.append([(Z, F) for Z, F in supports if Z <= good])
    routes = [r for r in product(range(15), repeat=len(masks)) if route(L, r)]

    @cache
    def reason(P):
        if not valid:
            return "structural"
        choices = [[F for Z, F in mask if set(Pi) <= Z] for Pi, mask in zip(P, masks)]
        if not all(choices):
            return "structural"
        for F in product(*choices):
            if not any(all(index in S for index, S in zip(r, F)) for r in routes):
                return None
        return "Tait"

    return reason


def main():
    print(
        "admissible families",
        len(supports),
        "by missing-pair count",
        dict(Counter(len(z) for z, h in supports)),
    )
    totals = Counter()
    for k in (2, 3, 4):
        pool = universe(k)
        files = load("cases%d" % k)
        ct = Counter()
        for name, (tables, rows) in files.items():
            L = tuple(tuple(map(int, z)) for z in name.split("-"))
            assert len(L) == len(tables) == k
            orbit = {renamed(L, g) for g in G}
            assert orbit <= pool
            pool -= orbit
            for X, T in zip(L, tables):
                shape(X, T)
            exc, n = coverage(L, tables, rows)
            ct.update(
                {
                    "layouts": 1,
                    "tuples": prod(map(len, tables)),
                    "local": n,
                    "rectangles": len(rows),
                    "residual": len(exc),
                }
            )
            reason = exclusion(L)
            for row in exc:
                big = [(X, q) for X, q in zip(L, row) if len(X) == 6]
                smallblock = [(X, q) for X, q in zip(L, row) if len(X) == 3]
                kind = reason(tuple(q[0] for X, q in big))
                if kind is None:
                    if len(big) == 2:
                        assert all(set(X) == set(I) and q[1] == 0 for X, q in big)
                        common = [{(X[i], X[j]) for i, j in q[0]} for X, q in big]
                        assert set(M).intersection(*common)
                        kind = "diamond"
                    else:
                        ((X, q),) = big
                        assert q[0] == () and q[1] == 0 and len(smallblock) == 2
                        assert all(u == 2 and X in product(*M) for X, u in smallblock)
                        assert set(flat(s[0] for s in smallblock)) == set(I)
                        kind = "switch"
                ct[kind] += 1
            print(name, "orbit", len(orbit), "residual", len(exc), "local", n, flush=True)
        assert not pool
        print("subtotal", k, dict(ct))
        totals.update(ct)
    print("total", dict(totals), "direct", totals["tuples"] - totals["residual"])
    assert (
        totals["local"] == 1383418 and totals["rectangles"] == 6235 and totals["layouts"] == 28
    )
    assert totals["tuples"] == 3552572 and totals["residual"] == 5775
    assert [totals[x] for x in ("structural", "Tait", "diamond", "switch")] == [
        1569,
        3921,
        270,
        15,
    ]


if __name__ == "__main__":
    main()
