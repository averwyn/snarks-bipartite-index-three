"""A second check of the three small tables, using the alternative finite model."""

from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from review_model import I, M, bits, contacts, flat, load, lock, readbits, small, terminals


@cache
def matchings(deg):
    """All loopless multigraphs with a *given labelled degree sequence*."""
    if not any(deg):
        return {()}
    a = next(i for i, x in enumerate(deg) if x)
    result = set()
    for b in range(a + 1, len(deg)):
        if not deg[b]:
            continue
        d = list(deg)
        d[a] -= 1
        d[b] -= 1
        result.update(tuple(sorted(((a, b),) + rest)) for rest in matchings(tuple(d)))
    return result


def open_table():
    cfg = sorted(T for T in matchings((2,) * 6) if set(T).isdisjoint(M))
    table = load("open")
    assert type(table) is tuple and len(cfg) == len(table) == 40, (
        "wrong number of open configurations"
    )
    for T, R in zip(cfg, table):
        assert type(R) is tuple and len(R) == 2, "invalid open word pair"
        for required, s in enumerate(R):
            b = readbits(s, 21)
            E = (
                M
                + tuple((a, 6 + j) for j, P in enumerate(T) for a in P)
                + tuple((6 + j, -1) for j in I)
            )
            U = contacts(E, b)
            assert all(n in (1, 3) for c, n in U)
            assert sum(c for c, n in U) % 2 == required
    print("open.json:", len(cfg), "distinct leaf multisets, 80 labels")


def nine_table():
    X = (0, 2, 4)
    D = (1, 2, 1, 2, 1, 2)
    universe = defaultdict(set)
    tally = Counter()
    # Enumerate every possible set of single-port multiplicities, mark one
    # individual single slot or none, then filter out the analytic reductions.
    for sd in product(*(range(v + 1) for v in D)):
        S = tuple(i for i in I for _ in range(sd[i]))
        for P in matchings(tuple(D[i] - sd[i] for i in I)):
            for mark in range(-1, len(S)):
                tally["all"] += 1
                any_easy = any(
                    (x in S and (mark < 0 or S[mark] != x))
                    or any(x in e and (x ^ 1 in e or len(set(e) & set(X)) == 2) for e in P)
                    for x in X
                )
                if any_easy:
                    continue
                tally["remaining"] += 1
                universe[P].add(None if mark < 0 else S[mark])
    assert len(universe) == 74
    need = {(P, z) for P, Z in universe.items() for z in Z if z is not None}
    assert len(need) == 84
    used = set()
    rows = load("nine")
    assert type(rows) is tuple and len(rows) == len(need), "wrong number of nine-exit records"
    for P, mark, s, r in rows:
        key = tuple(sorted(P)), mark
        need.remove(key)
        used.add(key[0])
        S = tuple(i for i in I for _ in range(D[i] - flat(P).count(i)))
        assert mark in S and r in bits
        b = readbits(s, 15)
        Q = terminals(X + flat(P) + S, b)
        small(2, Q[:3])
        tails = []
        for j in range(len(P)):
            ((c, d), (v, w)) = Q[3 + 2 * j : 5 + 2 * j]
            choices = [z for z in bits if (z + c + v) % 2 == r and z + c + v not in (d, w)]
            (t,) = choices
            tails.append(t)
        singles = Q[-len(S) :]
        assert len(S) > 0
        pin = [i for i, U in enumerate(singles) if lock(U, r) >= 0]
        assert len(pin) <= 1 and all(S[i] != mark for i in pin)
        # Any class sizes of the stated parity suffice.
        assert (
            sum(tails) + sum(c for c, d in singles) - (20 - len(P)) * r - 17 * (1 - r)
        ) % 2 == 0
    assert not need and used == set(universe)
    print(
        "nine.json:",
        dict(tally),
        "including unmarked and separate slots, collapsed to 74 lists / 84 records",
    )


@cache
def brute3(mu, ports):
    small(mu, ports)
    if mu == 2:
        return
    # Actual tiny 3-boundary pieces for the two nonsingleton classes:
    # K(3,2) and K(4,3) minus a matching of size 3.
    n = mu + 3
    E = tuple((a, b) for a in range(n) for b in range(n, 2 * n - 1) if not (mu and b == a + n))
    for u in product(bits, repeat=len(E)):
        d = [c for c, z in ports] + [0] * (2 * n - 4)
        for (a, b), v in zip(E, u):
            d[a] += v
            d[b] += v
        if any(d[j] == z for j, (c, z) in enumerate(ports)):
            continue
        if all(d[a] % 2 != d[b] % 2 for a, b in E):
            return
    raise AssertionError((mu, ports))


def outside():
    cross = tuple(product((0, 1), (2, 3)))
    patterns = (((0, 2), (1, 3), (0, 3), (1, 2)), ((0, 2), (0, 3), (1, 2), (1, 3)))
    perms = [p for p in permutations(range(4)) if p[0] // 2 == p[1] // 2]

    def norm(T):
        return tuple(sorted(T[:2]) + sorted(T[2:]))

    all_cfg = {norm(t) for t in permutations(cross)}
    sizes = []
    for T in patterns:
        orb = {norm(tuple(tuple(sorted((p[a], p[b]))) for a, b in T)) for p in perms}
        assert orb <= all_cfg
        sizes.append(len(orb))
        all_cfg -= orb
    assert not all_cfg and sizes == [2, 4]
    records = sorted(
        (x, y, a, b)
        for x, y in product(bits, bits)
        if x != y
        for a in range(x, x + 3)
        for b in range(y, y + 3)
        if a % 2 and b % 2
    )
    assert len(records) == 4
    table = load("outside")
    assert type(table) is tuple and len(table) == 72, "wrong number of outer records"
    req = list(product(patterns, range(3), range(3), records))
    for (T, m, n, (x, y, a, b)), s in zip(req, table):
        # Check every edge locally instead of deriving eight separate comparisons.
        E = M[:2] + tuple(
            pair
            for j, w in enumerate(T)
            for pair in ((w[0], 4 + j), (w[1], 4 + j), (4 + j, -1))
        )
        U = contacts(E, readbits(s, 14))
        brute3(m, U[:2] + ((x, a),))
        brute3(n, U[2:] + ((y, b),))
    print(
        "outside.json: 24 ordered assignments, 6 leaf sets, orbits",
        sizes,
        "and all 72 records, explicit test pieces for all three parity types",
    )


if __name__ == "__main__":
    open_table()
    nine_table()
    outside()
