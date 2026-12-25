"""Enumerate bounded six-exit bipartite pieces, then directly test Lemmas 7 and 8.
This is a falsification test in a limited size range only. No imports of paper code."""

from itertools import combinations, permutations, product
from collections import Counter
from functools import cache

if not __debug__:
    raise SystemExit("Do not disable assertions")


@cache
def tr(n):
    # Relabel an L-neighborhood by all permutations of L.
    return [
        tuple(sum(1 << j for i, j in enumerate(pi) if z >> i & 1) for z in range(1 << n))
        for pi in permutations(range(n))
    ]


def unlabeled(n):
    # Add L vertices, each adjacent to a triple of R vertices. Sort the R masks,
    # then take one candidate in each orbit under renaming of the L vertices.
    m = n + 2
    A = {(0,) * m}
    for j in range(n):
        B = set()
        for a in A:
            for T in combinations((i for i, b in enumerate(a) if b.bit_count() < 3), 3):
                b = list(a)
                for i in T:
                    b[i] |= 1 << j
                if b.count(0) <= 3 * (n - j - 1):
                    B.add(tuple(sorted(b)))
        A = set()
        while B:
            v = B.pop()
            A.add(v)
            for perm in tr(j + 1):
                B.discard(tuple(sorted(perm[z] for z in v)))
    return A


def boundary(n, A):
    # For a fixed nonempty subset of L, minimize 3|U|-2|E(U)| by optimizing
    # the decision to include each R vertex independently. R-only sets cost >=3.
    for S in range(1, 1 << n):
        val = 3 * S.bit_count() + sum(min(0, 3 - 2 * (S & z).bit_count()) for z in A)
        if val < 3:
            return False
    return True


def brute_tait(rows, slots):
    result = set()
    col = [set() for i in range(len(rows) + 2)]

    def dfs(i):
        if i == len(rows):
            ports = [tuple(z for z, t in enumerate(slots) if v == t) for v in range(len(col))]
            for perm in product(*(permutations({0, 1, 2} - q) for q in col)):
                assigned = [[] for _ in range(3)]
                for v, cs in enumerate(perm):
                    assert len(cs) == len(ports[v])
                    for z, c in zip(ports[v], cs):
                        assigned[c].append(z)
                assert all(len(X) == 2 for X in assigned)
                result.add(tuple(sorted(tuple(sorted(X)) for X in assigned)))
            return
        for P in [(0, 1, 2)] if i == 0 else permutations(range(3)):
            if any(c in col[v] for c, v in zip(P, rows[i])):
                continue
            for c, v in zip(P, rows[i]):
                col[v].add(c)
            dfs(i + 1)
            for c, v in zip(P, rows[i]):
                col[v].remove(c)

    dfs(0)
    assert result
    return result


def inspect(n, A, hist):
    if not boundary(n, A):
        return 0
    m = n + 2
    V = set(range(n + m))
    R = set(range(m))
    rows = [tuple(i for i, x in enumerate(A) if x >> j & 1) for j in range(n)]
    edges = [(w, m + j) for j, S in enumerate(rows) for w in S]
    adj = {v: set() for v in V}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    slots = [i for i, z in enumerate(A) for _ in range(3 - z.bit_count())]
    assert len(slots) == 6 and all(len(T) == 3 for T in rows)

    def pieces(U, remove=()):
        todo = set(U)
        groups = []
        while todo:
            q = [todo.pop()]
            for v in q:
                for w in adj[v] & todo:
                    if (v, w) == remove or (w, v) == remove:
                        continue
                    q.append(w)
                    todo.remove(w)
            groups.append(set(q))
        return groups

    if len(pieces(V)) != 1:
        return 0
    # Lemma 8: derive families from all colorings of the piece directly.
    family = brute_tait(rows, slots)
    freq = Counter(e for H in family for e in H)
    assert set(freq.values()) <= {2, 3}
    Z = set(combinations(range(6), 2)) - set(freq)
    assert len(set(v for p in Z for v in p)) == 2 * len(Z)
    carried = set()
    for e in edges:
        for side in pieces(V, e):
            ids = tuple(i for i, v in enumerate(slots) if v in side)
            if len(ids) == 2:
                carried.add(ids)
    assert carried == Z
    assert all((i, j) in Z for i, j in combinations(range(6), 2) if slots[i] == slots[j])
    hist["family", len(family), len(Z)] += 1
    # Lemmas 6, 7 and the special terminals.
    leaves = {v for v in R if len(adj[v]) == 1}
    singles = {v for v in R if len(adj[v]) == 2}
    assert all(len(pieces(V - {v})) == 1 for v in singles)
    B = V - leaves
    t = [next(iter(adj[v])) for v in leaves]
    f = len(t)
    assert len(pieces(B)) == 1
    if f == 3:
        assert len(B) == 1 or len(set(t)) == 3
        hist["three leaves"] += 1
    elif f == 2 and t[0] == t[1]:
        assert len(pieces(B - {t[0]})) == 1 and len(B) > 2
        hist["common"] += 1
    elif f == 1 and len(pieces(B - {t[0]})) > 1:
        parts = pieces(B - {t[0]})
        assert len(parts) == 2 and all(
            len(W & singles) == 2 and len(W & adj[t[0]]) == 1 for W in parts
        )
        hist["split"] += 1
    else:
        T = singles | set(t)
        assert all(len(pieces(B - {v})) == 1 for v in T)
        bad = []
        for a, b in combinations(T, 2):
            split = pieces(B - {a, b})
            if len(split) <= 1:
                continue
            assert len(split) == 2 and ((a in R) == (b in R))
            assert all(len(W & adj[v]) == 1 for W in split for v in (a, b))
            if f == 2:
                assert all(len(W & T) == 1 for W in split)
            bad.append((a, b))
        assert f == 2 or len(bad) <= 1
        hist["ordinary", f, len(bad)] += 1
    return 1


def main():
    hist = Counter()
    total = 0
    for n in range(1, 8):
        U = unlabeled(n)
        count = sum(inspect(n, A, hist) for A in U)
        print("L", n, "candidates", len(U), "admissible", count, flush=True)
        total += count
    print("total", total, dict(hist))


if __name__ == "__main__":
    main()
