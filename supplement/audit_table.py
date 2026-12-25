"""Standalone second verification of the main table. Python 3.10+.

Independently reconstruct the layouts and profiles. Check each dictionary entry using
local degree choices, intersect the sets of applicable word IDs for every
tuple, and classify every empty intersection. Compute Tait routes starting
from color words on components. Check bridges by enumerating cuts.
No imports from the generators or the primary verifier.
"""

from itertools import product, permutations, combinations
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json

if not __debug__:
    raise SystemExit("Assertions must be enabled")


def load_json(name):
    """Reject ambiguous keys, non-integral numbers and accidental JSON booleans."""

    def unique(entries):
        out = dict(entries)
        assert len(out) == len(entries), "duplicate JSON key"
        return out

    def reject(token):
        raise AssertionError(f"invalid number {token}")

    data = json.loads(
        Path(__file__).with_name(name).read_text("ascii"),
        object_pairs_hook=unique,
        parse_float=reject,
        parse_constant=reject,
    )

    def validate(x):
        if isinstance(x, dict):
            for v in x.values():
                validate(v)
        elif isinstance(x, list):
            for v in x:
                validate(v)
        else:
            assert x is None or type(x) in (str, int), "invalid JSON scalar"

    validate(data)
    return data


def binary(s, n):
    assert type(s) is str and len(s) == n and not (set(s) - {"0", "1"}), "invalid binary word"
    return list(map(int, s))


def layout_space(k):
    """Place each endpoint's two incidences into the prescribed components.
    Equal-size components are unordered. The matching symmetry is used later.
    """
    sizes = {2: (6, 6), 3: (3, 3, 6), 4: (3, 3, 3, 3)}[k]
    opts = [(i, j) for i in range(k) for j in range(i, k) if i != j or sizes[i] == 6]

    def allocate(i, used):
        if i == 6:
            if k == 2:
                # Recompute the minimum uncut cost by trying all eight choices.
                for flipped in product((0, 1), (2, 3), (4, 5)):
                    if (
                        sum((v in flipped) != (q == 0) for q, X in enumerate(used) for v in X)
                        < 3
                    ):
                        return
            yield tuple(sorted(used))
            return
        for a, b in opts:
            child = list(used)
            child[a] += (i,)
            child[b] += (i,)
            if all(len(X) <= n for X, n in zip(child, sizes)):
                yield from allocate(i + 1, child)

    return set(allocate(0, [()] * k))


def orbit(cols):
    for p in permutations(range(3)):
        for flips in product((0, 1), repeat=3):
            new = [2 * p[i // 2] + ((i % 2) ^ flips[i // 2]) for i in range(6)]
            yield tuple(sorted(tuple(sorted(new[i] for i in X)) for X in cols))


def leaf_sets(slots, X):
    # Enumerate every partial matching by the fate of its least remaining slot.
    if not slots:
        yield ()
        return
    i, *rest = slots
    yield from leaf_sets(rest, X)
    for j in rest:
        if X[i] != X[j]:
            for tail in leaf_sets([v for v in rest if v != j], X):
                yield ((i, j),) + tail


@lru_cache(None)
def complete_profiles(X):
    if len(X) == 3:
        return frozenset((0, 1, 2))
    assert len(X) == 6
    valid = set()
    for P in leaf_sets(list(range(6)), X):
        S = sorted(set(range(6)).difference(*P))
        f = len(P)
        if f in (0, 1):
            flags = [(a,) for a in combinations(S, 2)]
            if f == 1:
                flags.extend((j, b) for j in S[1:] for b in (0, 1))
        elif f == 2:
            flags = [None, (0, 0), (0, 1), (1, 0), (1, 1)]
        else:
            flags = [()]
            valid.add((P, 2, ()))
        valid.update((P, t, flag) for t in (0, 1) for flag in flags)
    return frozenset(valid)


def inputs(k):
    table = load_json(f"cases{k}.json")
    assert type(table) is dict and table, "invalid table"
    target = layout_space(k)
    data = []
    for name, obj in table.items():
        assert set(name) <= set("012345-") and type(obj) is list and len(obj) == 2, (
            "layout record"
        )
        cols = tuple(tuple(map(int, X)) for X in name.split("-"))
        assert len(cols) == k and all(X == tuple(sorted(X)) for X in cols), "layout order"
        equiv = set(orbit(cols))
        assert equiv <= target, "unexpected or duplicate layout"
        target -= equiv
        profiles, rows = obj
        assert type(profiles) is list and len(profiles) == k and type(rows) is list, (
            "component count"
        )
        profiles = deep(profiles)
        for X, T in zip(cols, profiles):
            assert (
                type(T) is tuple and len(T) == len(set(T)) and set(T) == complete_profiles(X)
            ), "profile table"
        assert rows, "missing product records"
        data.append((cols, profiles, rows))
    assert not target, "missing layout"
    return data


# Treat a port as (bit, exterior degree). Use '*' for a free terminal.
def status(port, parity):
    b, d = port
    assert b in (0, 1) and b <= d <= 2 + b
    if d % 2 != parity:
        return "*"
    candidates = [t for t in range(3) if (b + t) % 2 == parity and b + t != d]
    assert candidates in ([0], [2])
    return candidates[0] // 2


def check_three(smaller, ports):
    assert len(ports) == 3
    incoming = sum(b for b, d in ports)
    if smaller == 2:
        assert all(d != incoming for b, d in ports)
        return
    parity = (smaller + incoming) % 2
    assert "*" in [status(q, parity) for q in ports]


@lru_cache(None)
def local(profile, ports, code):
    if len(ports) == 3:
        assert code == "-"
        check_three(profile, ports)
        return
    pairs, p, tag = profile
    free = sorted(set(range(6)).difference(*pairs))
    f = len(pairs)
    center = (f == 2 and tag is None) or (f == 1 and len(tag) == 2)
    rest = binary(code, 3 if center or f == 3 else f + 1)
    if not center and f < 3:
        parity = rest.pop(0)
    tails = []
    for i, j in pairs:
        t = rest.pop(0)
        n = t + ports[i][0] + ports[j][0]
        assert n != ports[i][1] and n != ports[j][1]
        tails.append((t, n))
    if f == 3:
        assert not rest
        check_three(2 if p == 2 else p ^ 1, tails)
    elif center:
        m = sum(map(int, code))
        assert all(n != m for _, n in tails)
        if f == 2:
            assert len(rest) == 1
            check_three(p ^ 1, [ports[i] for i in free] + [(rest[0], m)])
        else:
            assert len(rest) == 2
            j, q = tag
            sel = {free[0], j}
            for s, a, b in [(sel, q, rest[0]), (set(free) - sel, p ^ 1 ^ q, rest[1])]:
                check_three(a, [ports[i] for i in s] + [(b, m)])
    else:
        assert not rest
        total = sum(ports[i][0] for i in free) + sum(x[0] for x in tails)
        assert total % 2 == (p ^ (parity & (f % 2)))
        reqR = {i: status(ports[i], parity) for i in free}
        reqL = {i: status(u, 1 - parity) for i, u in enumerate(tails)}
        a = {k: t for k, t in reqR.items() if t != "*"}
        b = {k: t for k, t in reqL.items() if t != "*"}
        assert len(a) + len(b) <= 2
        if a and b:
            assert list(a.values()) == list(b.values())
        if len(a) == 2:
            if f == 2:
                assert (sum(a.values()) + tails[0][0] + tag[0] + 1) % 2 == parity
            else:
                assert set(a) != set(tag[0])
        if len(b) == 2:
            assert (sum(b.values()) + ports[free[0]][0] + tag[1]) % 2 == parity


def deep(x):
    return tuple(map(deep, x)) if isinstance(x, list) else x


def uncovered(cols, profiles, rectangles):
    # At each profile store the set of IDs of the rectangles using it.
    ids = [[0] * len(P) for P in profiles]
    for rid, (line, parts) in enumerate(rectangles):
        bits = binary(line, 15)
        assert type(parts) is list and len(parts) == len(cols), (
            "wrong number of local dictionaries"
        )
        degree = [bits[i // 2] for i in range(6)]
        for v, c in zip(sum(cols, ()), bits[3:]):
            degree[v] += c
        assert all(degree[i] != degree[i ^ 1] for i in range(6)), "matching comparison"
        it = iter(bits[3:])
        for j, X in enumerate(cols):
            ports = tuple((next(it), degree[i]) for i in X)
            assert type(parts[j]) is dict and parts[j], "empty local dictionary"
            for key, code in parts[j].items():
                assert key.isascii() and key.isdecimal(), "invalid profile index"
                q = int(key)
                assert str(q) == key and 0 <= q < len(profiles[j]), "invalid profile index"
                assert type(code) is str, "local choice is not a string"
                local(profiles[j][q], ports, code)
                ids[j][q] |= 1 << rid
    local.cache_clear()
    for ix in product(*(range(len(x)) for x in profiles)):
        # Tuple membership is intersection of the individual ID sets.
        match = ids[0][ix[0]]
        for j in range(1, len(cols)):
            match &= ids[j][ix[j]]
        if not match:
            yield tuple(block[i] for block, i in zip(profiles, ix))


# Generate each perfect matching by permuting 001122 on six positions.
def colorful(a):
    return sorted(set(permutations(a)))


tricolor = colorful((0, 1, 2))
sixcolor = colorful((0, 0, 1, 1, 2, 2))


def pairs(a):
    return frozenset(tuple(i for i, c in enumerate(a) if c == v) for v in range(3))


full = sorted(set(map(pairs, sixcolor)), key=lambda v: sorted(v))
allpairs = frozenset(combinations(range(6), 2))


def possibilities():
    for size in range(1, len(full) + 1):
        for fam in combinations(full, size):
            counts = Counter(e for M in fam for e in M)
            if 1 in counts.values():
                continue
            holes = allpairs - set(counts)
            if len(set(u for e in holes for u in e)) == 2 * len(holes):
                yield frozenset(fam), holes


supports = tuple(possibilities())


def routes(cols):
    # Start by coloring every component's exits, then infer matching colors.
    for strings in product(*(tricolor if len(X) == 3 else sixcolor for X in cols)):
        miss = [{0, 1, 2} for i in range(6)]
        for i, c in zip(sum(cols, ()), sum(strings, ())):
            miss[i].discard(c)
        if any(len(t) != 1 for t in miss):
            continue
        if all(miss[i] == {i // 2} for i in range(6)):
            yield tuple(pairs(seq) for seq in strings if len(seq) == 6)


def small_cut(cols, separate=-1, sub=()):
    # Fix vertex 0 on side 0. Test every nontrivial bipartition.
    n = 6 + len(cols) + int(separate != -1)
    links = [(0, 1), (2, 3), (4, 5)]
    for i, X in enumerate(cols):
        for j, v in enumerate(X):
            to = n - 1 if i == separate and j in sub else i + 6
            links.append((v, to))
    if separate != -1:
        links.append((n - 1, 6 + separate))
    for mask in range(2, 1 << n, 2):
        if sum(((mask >> u) ^ (mask >> v)) & 1 for u, v in links) < 2:
            return True
    return False


def exclusions(cols):
    if small_cut(cols):
        return lambda leaves: "structural"
    choices = []
    for j, X in enumerate(cols):
        if len(X) == 3:
            continue
        possible = {e for e in allpairs if X[e[0]] != X[e[1]] and not small_cut(cols, j, e)}
        choices.append([(A, Z) for A, Z in supports if Z <= possible])
    R = set(routes(cols))
    feasible = set()
    survived = set()
    for selection in product(*choices):
        missing = tuple(Z for A, Z in selection)
        feasible.add(missing)
        if not any(all(t in A for t, (A, Z) in zip(route, selection)) for route in R):
            survived.add(missing)

    @lru_cache(None)
    def judge(leaves):
        def covers(options):
            return any(all(set(L) <= Z for L, Z in zip(leaves, entry)) for entry in options)

        if not covers(feasible):
            return "structural"
        if not covers(survived):
            return "Tait"
        return None

    return judge


def main():
    assert len(supports) == 267 and len(full) == 15
    expected = {
        2: (6, 3463805, 3557, 4177, 270, 0),
        3: (13, 88038, 2287, 1278, 0, 15),
        4: (9, 729, 391, 35, 0, 0),
    }
    result = Counter()
    for k in range(2, 5):
        table = inputs(k)
        missing = Counter()
        count = words = 0
        for cols, P, R in table:
            n = 1
            for block in P:
                n *= len(block)
            count += n
            words += len(R)
            judge = exclusions(cols)
            for row in uncovered(cols, P, R):
                T = [(X, p) for X, p in zip(cols, row) if len(X) == 3]
                W = [(X, p) for X, p in zip(cols, row) if len(X) == 6]
                kind = judge(tuple(p[0] for _, p in W))
                if kind is None:
                    if len(W) == 2:
                        hits = []
                        for X, (pairs, p, tag) in W:
                            assert p == 0 and len(set(X)) == 6
                            hits.append(
                                {X[i] // 2 for i, j in pairs if X[i] // 2 == X[j] // 2}
                            )
                        assert hits[0] & hits[1]
                        kind = "diamond"
                    else:
                        assert len(T) == 2 and len(W) == 1
                        assert all(p == 2 and {v // 2 for v in X} == {0, 1, 2} for X, p in T)
                        assert len(set(T[0][0] + T[1][0])) == 6
                        assert W[0][1][0] == () and W[0][1][1] == 0
                        kind = "switch"
                missing[kind] += 1
        summary = (
            len(table),
            count,
            words,
            missing["structural"] + missing["Tait"],
            missing["diamond"],
            missing["switch"],
        )
        assert summary == expected[k]
        result.update(missing)
        print("audit", k, summary, dict(missing))
    assert result == Counter(structural=1569, Tait=3921, diamond=270, switch=15)
    print("Audit passed. Residual tuples by reason", dict(result))


if __name__ == "__main__":
    main()
