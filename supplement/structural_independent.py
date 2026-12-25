"""Independent direct search in small cubic bipartite graphs.
No imports from paper. Generate I+P+Q, using Konig and normalizing P by cycle type.
Classify preserving the ordered bipartition. Test connectivity by deleting every edge pair.
Search all bit strings for H-st by bit-parallel truth tables, with external bits prescribed.
"""

from itertools import permutations, product, combinations
from collections import Counter
from functools import lru_cache
from time import perf_counter

if not __debug__:
    raise RuntimeError("need assertions")


def types(n, minimum=2):
    if not n:
        yield ()
    for k in range(minimum, n + 1):
        for rest in types(n - k, k):
            yield (k,) + rest


def matrices(n):
    seen = set()
    for shape in types(n):
        p = []
        for k in shape:
            start = len(p)
            p.extend(list(range(start + 1, start + k)) + [start])
        for q in permutations(range(n)):
            if any(q[i] == i or q[i] == p[i] for i in range(n)):
                continue
            rows = [(i, p[i], q[i]) for i in range(n)]
            key = tuple(sorted(sum(1 << a for a in row) for row in rows))
            if key in seen:
                continue
            for f in permutations([1 << j for j in range(n)]):
                seen.add(tuple(sorted(f[i] + f[j] + f[k] for i, j, k in rows)))
            yield [(i, n + j) for i, row in enumerate(rows) for j in row]


def parts(adj, S):
    todo = set(S)
    while todo:
        v = todo.pop()
        q = [v]
        for x in q:
            new = adj[x] & todo
            q.extend(new)
            todo -= new
        yield set(q)


def topology(n, E, cnt):
    V = set(range(2 * n))
    adj = [set() for v in V]
    for a, b in E:
        adj[a].add(b)
        adj[b].add(a)
    assert all(len(a) == 3 for a in adj)
    if len(list(parts(adj, V))) > 1:
        cnt["disconnected"] += 1
        return False
    for pair in combinations(E, 2):
        for a, b in pair:
            adj[a].remove(b)
            adj[b].remove(a)
        if len(list(parts(adj, V))) > 1:
            cnt["edgecut2"] += 1
            return False
        for a, b in pair:
            adj[a].add(b)
            adj[b].add(a)
    cnt["3ec"] += 1
    for center in V:
        stones = list(parts(adj, V - {center} - adj[center]))
        assert 1 <= len(stones) <= 2
        if len(stones) == 1:
            continue
        cnt["split"] += 1
        if any(len(P) == 1 for P in stones):
            cnt["split_singleton"] += 1
        for P in stones:
            tips = []
            for a in adj[center]:
                (w,) = adj[a] & P
                tips.append(w)
                if len(P) > 1:
                    assert len(list(parts(adj, V - {w} - adj[w]))) == 1
                    assert len(list(parts(adj, V - {center, w} - adj[w]))) == 1
                    cnt["alternate"] += 1
            assert len(set(tips)) == (1 if len(P) == 1 else 3)
    return True


@lru_cache(maxsize=2)
def truths(k):
    N = 1 << k
    U = (1 << N) - 1
    small = [int.from_bytes(bytes([z]) * (N // 8), "little") for z in [170, 204, 240]]
    large = [
        int.from_bytes(
            (bytes(1 << (j - 3)) + bytes([255]) * (1 << (j - 3))) * (N >> (j + 1)), "little"
        )
        for j in range(3, k)
    ]
    return U, small + large


def records():
    base = {(0, 0, i, j) for i, j in product(range(3), repeat=2) if i != j or i == j == 2}
    base.update((0, 1, 0, j) for j in [1, 2, 3])
    base |= {(e, c, j, i) for c, e, i, j in base}
    base |= {(1 - c, 1 - e, 3 - i, 3 - j) for c, e, i, j in base}
    assert len(base) == 24
    return sorted(base)


def search(n, E, cnt):
    U, flags = truths(len(E) - 1)
    A = records()
    for pos, (s, t) in enumerate(E):
        F = E[:pos] + E[pos + 1 :]
        entries = [[] for v in range(2 * n)]
        for (v, w), mask in zip(F, flags):
            entries[v].append(mask)
            entries[w].append(mask)
        D = []
        for bits in entries:
            if len(bits) == 2:
                a, b = bits
                D.append((U ^ (a | b), a ^ b, a & b, 0))
            else:
                a, b, c = bits
                d0 = U ^ (a | b | c)
                d3 = a & b & c
                d1 = a ^ b ^ c ^ d3
                D.append((d0, d1, U ^ d0 ^ d1 ^ d3, d3))
        T = U
        for v, w in F:
            if v != s and w != t:
                for g, h in zip(D[v], D[w]):
                    T &= ~(g & h)
        ok = {}
        for vertex in (s, t):
            for e in [0, 1]:
                M = T
                for v, w in F:
                    if vertex in (v, w):
                        other = w if vertex == v else v
                        for g, h in zip(D[vertex], D[other][e:]):
                            M &= ~(g & h)
                ok[vertex, e] = M
        for c, e, i, j in A:
            B = ok[s, c] & ok[t, e] & ~(D[s][i - c] | D[t][j - e])
            assert B
            # Explicitly reconstruct a witness and check every degree to confirm mask indexing.
            index = B.bit_length() - 1
            d = Counter({s: c, t: e})
            for z, (v, w) in enumerate(F):
                d[v] += (index >> z) & 1
                d[w] += (index >> z) & 1
            assert d[s] != i and d[t] != j and all(d[v] != d[w] for v, w in F)
            cnt["records"] += 1
        cnt["edges"] += 1


def graft(n1, n2):
    # Remove the last column of two small cubic bipartite graphs, then join the tips
    # to the three neighbors of a fresh center. Use K33 and the cube.
    n = n1 + n2 + 1
    E = [(0, n + i) for i in range(3)]
    start = 1
    col = n + 3
    for m in (n1, n2):
        for i in range(m):
            for j in range(m):
                if m == 4 and i == j:
                    continue
                E.append((start + i, n + i if j == m - 1 else col + j))
        start += m
        col += m - 1
    return n, E


def main():
    start = perf_counter()
    total = Counter()
    for n in range(3, 8):
        count = Counter()
        for E in matrices(n):
            if topology(n, E, count):
                search(n, E, count)
        print("m", n, dict(count), round(perf_counter() - start, 2), flush=True)
        total.update(count)
    print("all m=3..7", dict(total), flush=True)
    for a, b in [(3, 4), (4, 4)]:
        count = Counter()
        n, E = graft(a, b)
        assert topology(n, E, count)
        print("additional center test", n, dict(count), flush=True)


if __name__ == "__main__":
    main()
