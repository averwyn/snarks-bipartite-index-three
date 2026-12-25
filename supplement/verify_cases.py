"""Standalone verifier for the bipartite-index-three theorem. Python 3.10+.
Uses the supplied bits and never searches for a labeling. No generator imports.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product, permutations
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled.")


def read(name):
    def unique(pairs):
        d = dict(pairs)
        assert len(d) == len(pairs), "duplicate JSON key"
        return d

    def exact_json(x):
        if type(x) is list:
            for item in x:
                exact_json(item)
        elif type(x) is dict:
            for item in x.values():
                exact_json(item)
        else:
            assert type(x) in (int, str) or x is None, "unexpected JSON scalar"

    obj = json.loads(
        Path(__file__).with_name(name).read_text("ascii"), object_pairs_hook=unique
    )
    exact_json(obj)
    return obj


def freeze(x):
    return tuple(map(freeze, x)) if isinstance(x, list) else x


def word(s, n):
    assert type(s) is str and len(s) == n and set(s) <= set("01"), "invalid binary word"
    return tuple(map(int, s))


def degrees(X, b):
    assert len(X) == 12 and sorted(X) == sorted(list(range(6)) * 2)
    d = [b[j // 2] for j in range(6)]
    for i, u in enumerate(X):
        d[u] += b[3 + i]
    assert all(d[i] != d[i + 1] for i in range(0, 6, 2)), "matching comparison"
    return tuple(d[i] for i in X)


# Enumerate layouts independently by distributing the endpoint multiset.
def canonical(cols):
    def transform(p):
        return tuple(sorted(tuple(sorted(p[i] for i in col)) for col in cols))

    return min(
        transform(pi)
        for pi in permutations(range(6))
        if all(pi[i] // 2 == pi[i + 1] // 2 for i in (0, 2, 4))
    )


def layouts(k):
    if k == 2:
        for a in product(range(3), repeat=6):
            if sum(a) != 6:
                continue
            # Minimum number of misses after switching the first component
            # with one chosen end of each matching edge.
            if sum(2 - abs(a[i] - a[i + 1]) for i in (0, 2, 4)) < 3:
                continue
            yield tuple(
                tuple(i for i in range(6) for _ in range(abs(a[i] - v))) for v in (0, 2)
            )
    else:

        def fill(blocks, remain):
            if len(blocks) == k - 1:
                if k == 4 and len(set(remain)) != 3:
                    return
                yield blocks + (remain,)
                return
            for c in combinations(sorted(set(remain)), 3):
                if blocks and blocks[-1] > c:
                    continue
                left = list(remain)
                for i in c:
                    left.remove(i)
                yield from fill(blocks + (c,), tuple(left))

        yield from fill((), (0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5))


def pairsets(S, k):
    for m in combinations(combinations(S, 2), k):
        if len(set(sum(m, ()))) == 2 * k:
            yield m


def profiles(X):
    if len(X) == 3:
        yield 0
        yield 1
        yield 2
        return
    for f in range(4):
        for P in pairsets(range(6), f):
            if any(X[i] == X[j] for i, j in P):
                continue
            S = sorted(set(range(6)) - set(sum(P, ())))
            options = []
            if f == 0:
                options = list(pairsets(S, 1))
            elif f == 1:
                options = [(a,) for a in combinations(S, 2)] + list(product(S[1:], range(2)))
            elif f == 2:
                options = [None] + list(product(range(2), repeat=2))
            else:
                options = [()]
                yield P, 2, ()
            for p, flag in product(range(2), options):
                yield P, p, flag


def forced(c, d, r):
    """Return both internal edge bits, or None when no comparison has to be fixed."""
    if d % 2 != r:
        return None
    good = [t for t in (0, 1) if (2 * t + c) % 2 == r and 2 * t + c != d]
    assert len(good) == 1
    return good[0]


def triple(mu, b, d):
    if mu == 2:
        assert sum(b) not in d
    else:
        r = (mu + sum(b)) % 2
        assert sum(forced(c, a, r) != None for c, a in zip(b, d)) <= 2


@lru_cache(None)
def check_side(profile, b, d, answer):
    if len(b) == 3:
        assert answer == "-"
        triple(profile, b, d)
        return
    P, p, F = profile
    f = len(P)
    S = sorted(set(range(6)) - set(sum(P, ())))
    split = f == 1 and len(F) == 2
    collision = f == 2 and F is None
    if split or collision or f == 3:
        codes = word(answer, 3)
        tails = codes[:f]
    else:
        r, *tails = word(answer, 1 + f)
    ds = tuple(b[i] + b[j] + c for (i, j), c in zip(P, tails))
    for (i, j), v in zip(P, ds):
        assert v != d[i] and v != d[j]
    if f == 3:
        triple(2 if p == 2 else 1 - p, tails, ds)
        return
    if collision or split:
        center = sum(codes)
        assert center not in ds
        if collision:
            groups = [(S, 1 - p)]
        else:
            a, mu = F
            groups = [([S[0], a], mu), ([i for i in S[1:] if i != a], (p + 1 + mu) % 2)]
        for (ab, mu), c in zip(groups, codes[f:]):
            i, j = ab
            triple(mu, (b[i], b[j], c), (d[i], d[j], center))
        return
    assert (sum(tails) + sum(b[i] for i in S) - (p - f) * r - (p - 2) * (1 - r)) % 2 == 0
    pins = {}
    for i in S:
        pins[i] = forced(b[i], d[i], r)
    for j, c in enumerate(tails):
        pins[6 + j] = forced(c, ds[j], 1 - r)
    cuts = [i for i in pins if pins[i] != None]
    assert len(cuts) <= 2
    if len(cuts) < 2:
        return
    i, j = cuts
    if i < 6 <= j:
        # Opposite classes always require agreement. The profile has no adjacency bit.
        assert pins[i] == pins[j]
    elif f < 2:
        assert j < 6 and (i, j) not in F
    elif j < 6:
        # The first old L terminal determines the first piece.
        assert (pins[i] + pins[j] + tails[0]) % 2 == (F[0] + 1 - r) % 2
    else:
        assert (pins[i] + pins[j] + b[S[0]]) % 2 == (F[1] + r) % 2


# Tait exclusions. All slot matchings and all nonempty subsets of them.
MATCHES = tuple(pairsets(range(6), 3))


def families():
    assert len(MATCHES) == 15
    incidence = {
        ij: sum(1 << i for i, H in enumerate(MATCHES) if ij in H)
        for ij in combinations(range(6), 2)
    }
    for A in range(1, 1 << 15):
        if any((A & mask).bit_count() == 1 for mask in incidence.values()):
            continue
        absent = tuple(ij for ij, mask in incidence.items() if not A & mask)
        if len(set(sum(absent, ()))) == 2 * len(absent):
            yield A, absent


FAMILIES = list(families())


# Contract every component to a node. Optionally split off one
# three-boundary end corresponding to an absent pair. Keep multiedges.
def skeleton(cols, split=None):
    edges = [(0, 1), (2, 3), (4, 5)]
    end = 6 + len(cols)
    for k, X in enumerate(cols):
        for i, d in enumerate(X):
            if split and split[0] == k and i in split[1]:
                edges.append((d, end))
            else:
                edges.append((d, 6 + k))
    if split:
        edges.append((end, 6 + split[0]))
    return edges


def has_bridge(edges):
    n = max(max(x) for x in edges) + 1
    for k in range(len(edges)):
        adj = [set() for i in range(n)]
        for j, (u, v) in enumerate(edges):
            if k != j:
                adj[u].add(v)
                adj[v].add(u)
        q = [0]
        seen = {0}
        for i in q:
            q.extend(adj[i] - seen)
            seen |= adj[i]
        if len(q) < n:
            return True
    return False


def routes(cols):
    """Choose the three distinct colors on M. List the necessary
    six-slot matchings for successful routings through D and all triples."""
    slots = sum(cols, ())
    choices = []
    for x in range(6):
        pos = [j for j, t in enumerate(slots) if t == x]
        assert len(pos) == 2
        choices.append(
            [list(zip(pos, cd)) for cd in permutations(sorted({0, 1, 2} - {x // 2}))]
        )
    for trial in product(*choices):
        c = dict(sum(trial, []))
        j = 0
        indices = []
        for X in cols:
            vals = [c[t] for t in range(j, j + len(X))]
            j += len(X)
            if any(vals.count(color) != len(X) // 3 for color in range(3)):
                break
            if len(X) == 6:
                M = tuple(ij for ij in combinations(range(6), 2) if vals[ij[0]] == vals[ij[1]])
                indices.append(MATCHES.index(M))
        else:
            yield tuple(indices)


@lru_cache(None)
def surviving(cols):
    """Overestimate the missing-pair sets possible in a bridgeless snark."""
    if has_bridge(skeleton(cols)):
        return set()
    allowed = []
    for j, X in enumerate(cols):
        if len(X) != 6:
            continue
        bad = {
            ij
            for ij in combinations(range(6), 2)
            if X[ij[0]] == X[ij[1]] or has_bridge(skeleton(cols, (j, ij)))
        }
        allowed.append([(A, F) for A, F in FAMILIES if not set(F) & bad])
    R = set(routes(cols))
    out = set()
    for fs in product(*allowed):
        if any(all(A >> i & 1 for (A, F), i in zip(fs, r)) for r in R):
            continue
        out.add(tuple(F for A, F in fs))
    return out


@lru_cache(None)
def excluded(cols, leaves):
    return not any(all(set(L) <= set(F) for L, F in zip(leaves, fs)) for fs in surviving(cols))


def classify(cols, row):
    leaves = tuple(r[0] for X, r in zip(cols, row) if len(X) == 6)
    if excluded(cols, leaves):
        return "bridge-or-Tait"
    if len(cols) == 3:
        assert row[:2] == (2, 2) and row[2][0] == ()
        assert all(len({v // 2 for v in X}) == 3 for X in cols[:2])
        assert not set(cols[0]) & set(cols[1]) and row[2][1] == 0
        return "switch"
    assert cols == (tuple(range(6)),) * 2
    assert row[0][1] == row[1][1] == 0
    assert set(leaves[0]) & set(leaves[1]) & {(0, 1), (2, 3), (4, 5)}
    return "diamond"


def verify(k):
    records = read("cases%d.json" % k)
    assert type(records) is dict and records, "invalid main table"
    expected = {canonical(cols) for cols in layouts(k)}
    tot = nr = entries = 0
    exc = Counter()
    for name, (tables, rows) in records.items():
        assert set(name) <= set("012345-"), "invalid layout name"
        cols = tuple(tuple(map(int, g)) for g in name.split("-"))
        assert len(cols) == k and all(g == tuple(sorted(g)) for g in cols), "layout order"
        assert sorted(sum(cols, ())) == sorted(tuple(range(6)) * 2), "invalid endpoint counts"
        key = canonical(cols)
        assert key in expected, "unexpected or duplicate layout"
        expected.remove(key)
        assert type(tables) is list and type(rows) is list and rows, "missing product records"
        assert len(tables) == len(cols) == k
        T = freeze(tables)
        for X, C in zip(cols, T):
            assert type(C) is tuple and len(C) == len(set(C)) and set(C) == set(profiles(X)), (
                "profile table"
            )
        n = 1
        for C in T:
            n *= len(C)
        remaining = (1 << n) - 1
        nr += len(rows)
        for common, parts in rows:
            assert type(parts) is list and len(parts) == k, (
                "wrong number of local dictionaries"
            )
            b = word(common, 15)
            d = degrees(sum(cols, ()), b)
            j = 0
            ids = []
            for X, C, A in zip(cols, T, parts):
                m = len(X)
                ids.append([])
                assert type(A) is dict and A, "empty local dictionary"
                entries += len(A)
                for i, a in A.items():
                    assert i.isascii() and i.isdecimal(), "invalid profile index"
                    idx = int(i)
                    assert str(idx) == i and 0 <= idx < len(C), "invalid profile index"
                    assert type(a) is str, "invalid local choice"
                    check_side(C[idx], b[3 + j : 3 + j + m], d[j : j + m], a)
                    ids[-1].append(idx)
                j += m
            # Mixed-radix addressing, last block varies fastest.
            mask = 1
            shift = 1
            for c, block in zip(reversed(ids), reversed(T)):
                mask = sum(mask << (i * shift) for i in c)
                shift *= len(block)
            remaining &= ~mask
        tot += n
        print(name, n, len(rows), remaining.bit_count())
        while remaining:
            least = remaining & -remaining
            index = least.bit_length() - 1
            remaining ^= least
            rev = []
            for table in reversed(T):
                index, pos = divmod(index, len(table))
                rev.append(table[pos])
            assert index == 0
            exc[classify(cols, tuple(reversed(rev)))] += 1
        check_side.cache_clear()
    assert not expected, "missing layout"
    expected_counts = {
        2: (6, 3463805, 3557, 4177, 270, 0),
        3: (13, 88038, 2287, 1278, 0, 15),
        4: (9, 729, 391, 35, 0, 0),
    }
    assert (
        len(records),
        tot,
        nr,
        exc["bridge-or-Tait"],
        exc["diamond"],
        exc["switch"],
    ) == expected_counts[k]
    print("total", k, tot, "products", nr, "exceptions", dict(exc))
    return tot, nr, exc, entries


def nine():
    X = (0, 2, 4)
    W = (0, 1, 1, 2, 3, 3, 4, 5, 5)
    required = set()
    types = set()
    # Match the nine individual slots, then forget which copy of each odd endpoint was used.
    for f in (2, 3, 4):
        for pairs in pairsets(range(9), f):
            P = tuple(sorted((W[i], W[j]) for i, j in pairs))
            if any(i // 2 == j // 2 or (i in X and j in X) for i, j in P):
                continue
            S = tuple(W[i] for i in range(9) if i not in sum(pairs, ()))
            if len(set(S) & set(X)) >= 2:
                continue
            types.add(P)
            for bad in set(S) & set(X) or set(S):
                required.add((P, bad))
    assert len(types) == 74 and len(required) == 84
    print("nine-exit patterns", len(types), "marked cases", len(required))
    entries = freeze(read("nine.json"))
    assert type(entries) is tuple and len(entries) == 84, "wrong number of nine-exit records"
    for P, bad, labels, r in entries:
        key = tuple(sorted(P)), bad
        assert key in required, "unexpected nine-exit record"
        required.remove(key)
        assert r in (0, 1)
        S = list(W)
        for i in sum(P, ()):
            S.remove(i)
        terminals = X + sum(P, ()) + tuple(S)
        a = word(labels, 15)
        d = degrees(terminals, a)
        assert sum(a[3:6]) not in d[:3]
        outside = []
        for j in range(3, 3 + 2 * len(P), 2):
            x = a[3 + j] + a[4 + j]
            tail = (x + r) % 2
            assert x + tail not in d[j : j + 2]
            outside.append(tail)
        pins = []
        for j in range(12 - len(S), 12):
            c = a[3 + j]
            outside.append(c)
            if forced(c, d[j], r) != None:
                pins.append(terminals[j])
        assert len(pins) <= 1 and bad not in pins
        assert (sum(outside) - r * (0 - len(P)) - (1 - r) * (0 - 3)) % 2 == 0
    assert not required


def open_lists():
    # Six two-slot vertices in C and one link per vertex.
    # Enumerate multisets, without using a generator.
    pairs = [(a, b) for a, b in combinations(range(6), 2) if a // 2 != b // 2]
    configs = [
        P
        for P in combinations_with_replacement(pairs, 6)
        if sorted(sum(P, ())) == sorted(tuple(range(6)) * 2)
    ]
    data = read("open.json")
    assert type(data) is list and len(configs) == len(data) == 40, (
        "wrong number of open configurations"
    )
    for P, row in zip(configs, data):
        assert type(row) is list and len(row) == 2, "invalid open word pair"
        even, odd = row
        for target, s in enumerate((even, odd)):
            b = word(s, 21)
            d = degrees(sum(P, ()), b[:15])
            assert sum(b[15:]) % 2 == target
            for j in range(6):
                dj = b[3 + 2 * j] + b[4 + 2 * j] + b[15 + j]
                assert dj % 2 and dj not in d[2 * j : 2 * j + 2]
    print("open configurations", len(configs), "both parities")


def arms():
    data = read("outside.json")
    assert type(data) is list and len(data) == 72, "wrong number of outer records"
    n = 0
    for cross in [True, False]:
        edges = [(0, 2), (1, 3), (0, 3), (1, 2)] if cross else [(0, 2), (0, 3), (1, 2), (1, 3)]
        for left, right in product(range(3), repeat=2):
            for i, j, da, db in ((0, 1, 1, 1), (0, 1, 1, 3), (1, 0, 1, 1), (1, 0, 3, 1)):
                b = word(data[n], 14)
                n += 1
                d = [b[0], b[0], b[1], b[1]]
                for z, (x, y) in enumerate(edges):
                    d[x] += b[2 + 3 * z]
                    d[y] += b[3 + 3 * z]
                assert d[0] != d[1] and d[2] != d[3]
                e = []
                for z, (x, y) in enumerate(edges):
                    v = sum(b[2 + 3 * z : 5 + 3 * z])
                    assert v not in [d[x], d[y]]
                    e.append(v)
                triple(left, (i, b[4], b[7]), (da, e[0], e[1]))
                triple(right, (j, b[10], b[13]), (db, e[2], e[3]))
    print("four-exit arms", n)


def main():
    assert len(FAMILIES) == 267
    print("possible six-exit Tait families", len(FAMILIES))
    arms()
    open_lists()
    nine()
    vals = [verify(k) for k in (2, 3, 4)]
    total = sum(t[0] for t in vals)
    exc = sum((t[2] for t in vals), Counter())
    assert total == 3552572 and sum(t[1] for t in vals) == 6235
    assert exc == Counter({"bridge-or-Tait": 5490, "diamond": 270, "switch": 15})
    local = sum(t[3] for t in vals)
    assert local == 1383418, "wrong number of local entries"
    print("local entries", local)
    print("tuples", total, "products", sum(t[1] for t in vals))
    print("direct coverage", total - sum(exc.values()), "other cases", dict(exc))
    print("Certificate verification passed.")


if __name__ == "__main__":
    main()
