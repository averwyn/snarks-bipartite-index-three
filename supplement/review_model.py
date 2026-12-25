"""Alternative finite model for the bipartite-index-three theorem.
No imports from the generators, verify_cases.py or audit_table.py.
"""

from itertools import product, combinations, permutations, combinations_with_replacement
from functools import cache
from collections import Counter, defaultdict
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Use a non-optimized Python runtime")
I = tuple(range(6))
pairs = tuple(combinations(I, 2))
bits = (0, 1)
M = ((0, 1), (2, 3), (4, 5))


def obj(arr):
    ans = dict(arr)
    assert len(arr) == len(ans)
    return ans


def load(name):
    def disallow(x):
        raise ValueError(x)

    data = json.loads(
        Path(__file__).with_name(name + ".json").read_text("ascii"),
        parse_float=disallow,
        object_pairs_hook=obj,
        parse_constant=disallow,
    )

    def cast(x):
        if type(x) is list:
            return tuple(map(cast, x))
        if type(x) is dict:
            return {k: cast(v) for k, v in x.items()}
        assert type(x) in (int, str) or x is None
        return x

    return cast(data)


def readbits(s, n):
    assert type(s) is str and len(s) == n and all(b in "01" for b in s)
    return tuple(int(b) for b in s)


def flat(X):
    return tuple(v for U in X for v in U)


def renamed(L, g):
    return tuple(sorted(tuple(sorted(g[x] for x in B)) for B in L))


G = [flat(y) for p in permutations(M) for y in product(*[(e, e[::-1]) for e in p])]
assert len(set(G)) == 48


def universe(k):
    # Allocate the two stubs of *each endpoint*, independently.
    sizes = {2: (6, 6), 3: (3, 3, 6), 4: (3, 3, 3, 3)}[k]
    dst = [
        (i, j)
        for i, j in combinations_with_replacement(range(k), 2)
        if i != j or sizes[i] == 6
    ]
    answer = set()
    nraw = 0
    for spec in product(dst, repeat=6):
        if tuple(flat(spec).count(j) for j in range(k)) != sizes:
            continue
        if k == 2:
            # Flip component zero, then try each explicit transversal of M.
            # Exit to it becomes uncut iff its endpoint did not move.
            if any(
                sum((x in moved) != (v == 0) for x, T in enumerate(spec) for v in T) < 3
                for moved in product(*M)
            ):
                continue
        nraw += 1
        answer.add(
            tuple(tuple(x for x, T in enumerate(spec) for v in T if v == j) for j in range(k))
        )
    print("ordered allocations", k, nraw)
    return set(tuple(sorted(L)) for L in answer)


def shape(X, table):
    assert len(set(table)) == len(table)
    if len(X) == 3:
        assert set(table) == {0, 1, 2} and len(set(X)) == 3
        return
    assert len(X) == 6
    # Independent cardinality by inclusion-exclusion on double-occurrences of an endpoint.
    B = sum(t == 2 for t in Counter(X).values())
    from math import factorial as fac, comb

    def count(n, f):
        return 0 if f < 0 else fac(n) // (fac(n - 2 * f) * 2**f * fac(f))

    def allowed(f):
        return sum((-1) ** z * comb(B, z) * count(6 - 2 * z, f - z) for z in range(B + 1))

    assert len(table) == sum(weight * allowed(f) for f, weight in enumerate((30, 24, 10, 3)))
    for P, p, H in table:
        f = len(P)
        assert P == tuple(sorted(P)) and len(set(flat(P))) == 2 * f
        assert all(e in pairs and X[e[0]] != X[e[1]] for e in P)
        assert p in ((0, 1, 2) if f == 3 else bits)
        S = tuple(i for i in I if i not in flat(P))
        if f == 3:
            assert H == ()
        elif f == 2:
            assert H is None or H in tuple(product(bits, bits))
        elif len(H) == 1:
            assert H[0] in tuple(combinations(S, 2))
        else:
            assert f == 1 and len(H) == 2 and H[0] in S[1:] and H[1] in bits


def contacts(E, word):
    # Build the incident bit multiset of each matching endpoint before comparing.
    m = max(flat(E)) + 1
    adj = [[] for _ in range(m)]
    for (a, b), v in zip(E, word):
        adj[a].append(v)
        if b >= 0:
            adj[b].append(v)
    assert all(len(T) == 3 for T in adj)
    degrees = tuple(map(sum, adj))
    assert all(degrees[i] != degrees[j] for i, j in E if j >= 0)
    return tuple((v, degrees[i]) for (i, j), v in zip(E, word) if j < 0)


def terminals(X, b):
    assert len(b) == 15 and sorted(X) == sorted(I * 2)
    return contacts(M + tuple((x, -1) for x in X), b)


@cache
def lock(port, r):
    c, d = port
    assert c in bits and c <= d <= c + 2
    # Enumerate all possibilities on the two internal edges separately.
    par = {(u, v) for u, v in product(bits, bits) if (u + v + c) % 2 == r}
    ok = {(u, v) for u, v in par if u + v + c != d}
    assert ok
    if ok == par:
        return -1
    assert len(ok) == 1
    u, v = next(iter(ok))
    assert u == v
    return u


@cache
def small(mu, U):
    b = sum(x[0] for x in U)
    assert len(U) == 3
    if mu == 2:
        assert all(d != b for _, d in U)
    else:
        (r,) = [r for r in bits if ((mu + 1) * r + mu * (1 - r) - b) % 2 == 0]
        assert sum(lock(z, r) >= 0 for z in U) <= 2


@cache
def local(q, E, answer):
    if len(E) == 3:
        assert answer == "-"
        return small(q, E)
    P, p, H = q
    f = len(P)
    S = {i: u for i, u in enumerate(E) if i not in flat(P)}
    special = f == 3 or H is None or (f == 1 and len(H) > 1)
    a = readbits(answer, 3 if special else 1 + f)
    leaves = {}
    for z, (i, j) in enumerate(P):
        c = a[z + int(not special)]
        n = E[i][0] + E[j][0] + c
        assert n not in (E[i][1], E[j][1])
        leaves[z] = (c, n)
    if f == 3:
        return small({0: 1, 1: 0, 2: 2}[p], tuple(leaves.values()))
    if special:
        d = sum(a)
        assert all(v != d for _, v in leaves.values())
        if H is None:
            return small(1 - p, tuple(S.values()) + ((a[2], d),))
        v, m = H
        A = (min(S), v)
        for t, mu, T in ((a[1], m, A), (a[2], (p - 3 - m) % 2, tuple(set(S) - set(A)))):
            small(mu, tuple(S[i] for i in T) + ((t, d),))
        return
    r = a[0]
    # Use sample class counts of the required parity and difference.
    R, L = 20 + p - f, 18 + p
    assert (
        sum(y for y, _ in list(leaves.values()) + list(S.values())) - r * R - (1 - r) * L
    ) % 2 == 0
    pins = [
        (part, i, lock(port, r ^ part))
        for part, ports in enumerate((S, leaves))
        for i, port in ports.items()
        if lock(port, r ^ part) >= 0
    ]
    assert len(pins) <= 2
    if len(pins) < 2:
        return
    (a, i, u), (b, j, v) = pins
    if a != b:
        assert u == v
    elif f < 2:
        assert (i, j) != H[0]
    else:
        smaller = 10 + H[a]
        target = smaller * (r ^ a) + (smaller + 1) * (1 - (r ^ a))
        bit = next(iter((S if a else leaves).values()))[0]
        assert (u + v + bit - target) % 2 == 0


def coverage(L, table, rect):
    # No big-int index mapping or word intersections. Store actual suffix sets for each
    # used prefix in the product, joining via ordinary set.update.
    seen = defaultdict(set)
    n = 0
    for s, A in rect:
        assert len(A) == len(L)
        B = terminals(flat(L), readbits(s, 15))
        target = []
        for X, C, D in zip(L, table, A):
            u, B = B[: len(X)], B[len(X) :]
            use = set()
            for k, v in D.items():
                j = int(k)
                assert str(j) == k and 0 <= j < len(C)
                local(C[j], u, v)
                n += 1
                use.add(j)
            target.append(use)
        assert not B
        for head in product(*target[:-1]):
            seen[head].update(target[-1])
    local.cache_clear()
    result = []
    for head in product(*(range(len(q)) for q in table[:-1])):
        for j in set(range(len(table[-1]))) - seen[head]:
            result.append(tuple(C[z] for C, z in zip(table, head + (j,))))
    return result, n
