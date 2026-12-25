"""Optional certificate generator. Run in a fresh working directory beside the other three generators.
The outputs are checked independently by verify_cases.py.
"""

from itertools import combinations, combinations_with_replacement, product, permutations
from functools import lru_cache
from time import perf_counter
import json, sys
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions must be enabled")


def matchings(S):
    if not S:
        yield ()
        return
    yield from matchings(S[1:])
    for i in range(1, len(S)):
        for rest in matchings(S[1:i] + S[i + 1 :]):
            yield ((S[0], S[i]),) + rest


def orbit(cols):
    for p in permutations(range(3)):
        for flip in product((0, 1), repeat=3):
            h = [2 * p[i // 2] + (i % 2 ^ flip[i // 2]) for i in range(6)]
            yield tuple(sorted(tuple(sorted(h[i] for i in g)) for g in cols))


def layouts(k):
    # Six representatives are stored as search seeds. Each checker independently reconstructs the full orbit space.
    if k == 2:
        yield ((0, 0, 1, 1, 2, 4), (2, 3, 3, 4, 5, 5))
        yield ((0, 0, 1, 1, 2, 3), (2, 3, 4, 4, 5, 5))
        yield ((0, 0, 1, 1, 2, 2), (3, 3, 4, 4, 5, 5))
        yield ((0, 1, 2, 3, 4, 4), (0, 1, 2, 3, 5, 5))
        yield (tuple(range(6)),) * 2
        yield ((0, 2, 3, 4, 4, 5), (0, 1, 1, 2, 3, 5))
    else:
        for q in combinations_with_replacement(
            list(combinations(range(6), 3)), 4 if k == 4 else 2
        ):
            allv = sum(q, ())
            if any(allv.count(i) > 2 for i in range(6)):
                continue
            if q != min(orbit(q)):
                continue
            if k == 4:
                yield q
            else:
                rest = tuple(i for i in range(6) for _ in range(2 - allv.count(i)))
                yield q + (rest,)


def codes(X):
    if len(X) == 3:
        yield 2
        yield 0
        yield 1
        return
    for P in matchings(tuple(range(6))):
        if any(X[i] == X[j] for i, j in P):
            continue
        S = tuple(i for i in range(6) if i not in sum(P, ()))
        f = len(P)
        for p in (0, 1):
            if f == 0:
                for F in matchings(S):
                    if len(F) != 1:
                        continue
                    yield P, p, F
            if f == 1:
                for pair in combinations(S, 2):
                    yield P, p, (pair,)
                for a in S[1:]:
                    for mu in (0, 1):
                        yield P, p, (a, mu)
            if f == 2:
                for flags in product((0, 1), repeat=2):
                    yield P, p, flags
                yield P, p, None
            if f == 3:
                yield P, p, ()
        if f == 3:
            yield P, 2, ()


def norm(X):
    return "".join(map(str, X))


def words(cols):
    # A zero on the first matching edge suffices for this search. Coverage is checked afterwards.
    joined = sum(cols, ())
    for rest in product((0, 1), repeat=14):
        a = (0,) + rest
        d = [a[i // 2] for i in range(6)]
        for i, j in zip(joined, a[3:]):
            d[i] += j
        if any(d[i] == d[i + 1] for i in (0, 2, 4)):
            continue
        k = 3
        opts = []
        for X in cols:
            opts.append((a[k : k + len(X)], tuple(d[i] for i in X)))
            k += len(X)
        yield norm(a), opts


def small(mu, b, d):
    if mu == 2:
        return sum(b) not in d
    r = (sum(b) + mu) % 2
    pin = [i for i in range(3) if d[i] % 2 == r]
    return len(pin) <= 2 and all(b[i] == r for i in pin)


@lru_cache(None)
def opt(P, p, b, d):
    S = tuple(i for i in range(6) if i not in sum(P, ()))
    f = len(P)
    res = []
    for t in product((0, 1), repeat=f):
        ds = tuple(b[i] + b[j] + y for (i, j), y in zip(P, t))
        if any(a in (d[i], d[j]) for (i, j), a in zip(P, ds)):
            continue
        if f == 3:
            if small(2 if p == 2 else p ^ 1, t, ds):
                return [((), norm(t))]
            continue
        if f == 2:
            for w in range(2):
                v = sum(t) + w
                if v not in ds and small(
                    p ^ 1, tuple(b[i] for i in S) + (w,), tuple(d[i] for i in S) + (v,)
                ):
                    res.append((None, norm(t + (w,))))
                    break
        for r in range(2):
            if (sum(b[i] for i in S) + sum(t) + r * f) % 2 != p:
                continue
            y = [(b[i], d[i], i) for i in S if d[i] % 2 == r]
            z = [(c, a, 6 + i) for i, (c, a) in enumerate(zip(t, ds)) if a % 2 != r]
            if any(c != r for c, a, i in y) or any(c == r for c, a, i in z):
                continue
            if len(y) + len(z) > 2:
                continue
            if y and z and (y[0][1] < 2) != (z[0][1] < 2):
                continue
            cond = ()
            if len(y) == 2:
                if f == 2:
                    cond = ("r", (sum(a < 2 for c, a, i in y) + t[0] + 1 - r) % 2)
                else:
                    cond = tuple(i for c, a, i in y)
            if len(z) == 2:
                cond = ("l", (sum(a < 2 for c, a, i in z) + b[S[0]] + r) % 2)
            res.append((cond, norm((r,) + t)))
            if not cond and f != 2:
                return [res[-1]]
    return tuple(res)


@lru_cache(None)
def get(c, b, d):
    if len(b) == 3:
        return "-" if small(c, b, d) else None
    P, p, F = c
    if len(P) == 1 and len(F) == 2:
        S = tuple(i for i in range(6) if i not in P[0])
        l, r = P[0]
        A = (S[0], F[0])
        B = tuple(i for i in S if i not in A)
        for t, u, w in product((0, 1), repeat=3):
            v = sum((t, u, w))
            if b[l] + b[r] + t in (d[l], d[r], v):
                continue
            if all(
                small(mu, (b[i], b[j], y), (d[i], d[j], v))
                for (i, j), y, mu in ((A, u, F[1]), (B, w, F[1] ^ p ^ 1))
            ):
                return norm((t, u, w))
        return
    for q, v in opt(P, p, b, d):
        if q is None:
            if F is None:
                return v
        elif F is not None:
            if len(P) == 2:
                if not q or F[int(q[0] == "l")] == q[1]:
                    return v
            elif q not in F:
                return v


def run(cols):
    name = "-".join(map(norm, cols))
    order = [list(codes(X)) for X in cols]
    print(name, list(map(len, order)), end=" ", flush=True)
    if len(cols) == 2:
        N = len(order[1])
        tot = len(order[0]) * N
        need = (1 << tot) - 1
    else:
        required = set(product(*(range(len(C)) for C in order)))
        tot = len(required)
    rows = []
    seen = [{} for X in cols]
    size = tot
    for key, options in words(cols):
        if not size:
            break
        vals = []
        for i, ab in enumerate(options):
            if ab not in seen[i]:
                seen[i][ab] = {
                    j: v for j, c in enumerate(order[i]) if (v := get(c, *ab)) is not None
                }
            if not seen[i][ab]:
                break
            vals.append(seen[i][ab])
        else:
            if len(cols) == 2:
                mask = sum(1 << j for j in vals[1])
                rect = sum(mask << (i * N) for i in vals[0])
                if not need & rect:
                    continue
                need &= ~rect
                size = need.bit_count()
            else:
                old = size
                required.difference_update(product(*vals))
                size = len(required)
                if old == size:
                    continue
            rows.append([key, vals])
    print(size, "/", tot, len(rows), flush=True)
    opt.cache_clear()
    get.cache_clear()
    return name, rows, size


if __name__ == "__main__":
    t0 = perf_counter()
    for m in sys.argv[1:] or ["4", "3", "2"]:
        if m not in ("2", "3", "4"):
            raise SystemExit("Use 2, 3, or 4 for the number of pieces.")
        data = {}
        for X in layouts(int(m)):
            key, R, rem = run(X)
            data[key] = [[list(codes(col)) for col in X], R]
        Path(__file__).with_name("cases" + m + ".json").write_text(
            json.dumps(data, separators=(",", ":"))
        )
        print("time", perf_counter() - t0, flush=True)
