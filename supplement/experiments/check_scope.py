"""Independent checks for the scope examples. Standard library, no manuscript imports."""

from itertools import combinations, product

if not __debug__:
    raise SystemExit("Enable assertions")


def edge(x, y):
    return tuple(sorted((x, y)))


def cubic(edges):
    V = set().union(*edges)
    A = {x: set() for x in V}
    for x, y in edges:
        A[x].add(y)
        A[y].add(x)
    assert all(len(N) == 3 for N in A.values())
    assert all(x != y and not A[x] & A[y] for x, y in edges)

    def connected(F):
        todo = [min(V)]
        seen = set(todo)
        for x in todo:
            for y in A[x] - seen:
                if edge(x, y) not in F:
                    todo.append(y)
                    seen.add(y)
        return seen == V

    assert all(connected({e}) for e in edges)
    return A, sum(not connected(F) for F in combinations(edges, 2))


def taits(E):
    V = set().union(*E)
    free = {x: {0, 1, 2} for x in V}

    def visit(edges):
        if not edges:
            return 1
        x, y = min(edges, key=lambda e: (len(free[e[0]] & free[e[1]]), e))
        count = 0
        for c in free[x] & free[y]:
            free[x].remove(c)
            free[y].remove(c)
            count += visit(edges - {(x, y)})
            free[x].add(c)
            free[y].add(c)
        return count

    return visit(E)


def edge_index_three(E, side):
    A, cuts2 = cubic(E)
    uncut = sorted(e for e in E if len(set(e) & side) != 1)
    assert len(uncut) == 3

    # Search for a bipartite graph after deleting two edges.
    def bipartite(F):
        bits = {}
        for v in A.keys() - bits.keys():
            if v in bits:
                continue
            bits[v] = 0
            todo = [v]
            for x in todo:
                for y in A[x]:
                    if edge(x, y) in F:
                        continue
                    if y in bits and bits[x] == bits[y]:
                        return False
                    if y not in bits:
                        bits[y] = 1 - bits[x]
                        todo.append(y)
        return True

    assert not any(bipartite(F) for F in combinations(E, 2))
    assert not taits(E)
    print(
        "n", len(A), "m", len(E), "two-edge cuts", cuts2, "b=3, no Tait coloring, uncut", uncut
    )


def insert_K23(E, side):
    # Replace one vertex of an independent side by the 3 terminals of K_(2,3).
    x = min(side)
    N = sorted(y for e in E if x in e for y in e if y != x)
    a = max(max(e) for e in E) + 1
    X = (x, a, a + 1)
    Y = (a + 2, a + 3)
    inside = {edge(i, j) for i, j in product(X, Y)}
    outside = {edge(i, j) for i, j in zip(X, N)}
    return {e for e in E if x not in e} | inside | outside, side | set(X)


pairs = list(combinations(range(1, 6), 2))
P = {edge(x, y) for x, y in combinations(range(10), 2) if not set(pairs[x]) & set(pairs[y])}
X = {x for x in range(10) if 1 in pairs[x]}
edge_index_three(P, X)
G, S = P, X
for _ in range(5):
    G, S = insert_K23(G, S)
edge_index_three(G, S)

# Join the Petersen graph to the even prism of length 10 along two deleted edges.
C = {edge(10 + a + i, 10 + a + ((i + 1) % 10)) for a in (0, 10) for i in range(10)}
C |= {(10 + i, 20 + i) for i in range(10)}
x, y = min(e for e in P if e[0] in X)
G = (P | C) - {(x, y), (10, 20)} | {edge(x, 10), edge(y, 20)}
S = X | {10 + i for i in range(1, 10, 2)} | {20 + i for i in range(0, 10, 2)}
edge_index_three(G, S)

# Disconnected-convention caveat: the pentagonal prism is bridgeless and not 2-LIEC.
D = {edge(a + i, a + ((i + 1) % 5)) for a in (0, 5) for i in range(5)}
D |= {(i, 5 + i) for i in range(5)}
A, _ = cubic(D)
assert taits(D)
successes = 0
for labels in product(range(2), repeat=len(D)):
    d = [0] * 10
    for (x, y), c in zip(D, labels):
        d[x] += c
        d[y] += c
    successes += all(d[x] != d[y] for x, y in D)
assert successes == 0
print("Pentagonal prism: no valid labeling among", 2 ** len(D), "assignments")
