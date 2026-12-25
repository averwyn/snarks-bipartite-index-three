"""Optional regeneration for the two four-exit arms."""

from generate_cases import small, norm
from itertools import product
from pathlib import Path
import json


def exterior(E):
    result = {p: {} for p in product(range(3), repeat=2)}
    # 0,1 on first pair, 2,3 second, leaves 02 13 03 12
    for bits in product((0, 1), repeat=14):
        d = [bits[0]] * 2 + [bits[1]] * 2
        w = []
        for k, (x, y) in enumerate(E):
            j = 2 + k * 3
            d[x] += bits[j]
            d[y] += bits[j + 1]
            w.append(sum(bits[j : j + 3]))
        if d[0] == d[1] or d[2] == d[3] or any(z in (d[x], d[y]) for z, (x, y) in zip(w, E)):
            continue
        for i, j in product(range(2), repeat=2):
            for a, b in product(range(i, 3 + i), range(j, 3 + j)):
                for p, q in result:
                    if small(p, (bits[4], bits[7], i), (w[0], w[1], a)) and small(
                        q, (bits[10], bits[13], j), (w[2], w[3], b)
                    ):
                        result[p, q][i, j, a, b] = norm(bits)
    return result


if __name__ == "__main__":
    data = []
    for E in (((0, 2), (1, 3), (0, 3), (1, 2)), ((0, 2), (0, 3), (1, 2), (1, 3))):
        table = exterior(E)
        for u, v in product(range(3), repeat=2):
            for i, j, a, b in ((0, 1, 1, 1), (0, 1, 1, 3), (1, 0, 1, 1), (1, 0, 3, 1)):
                data.append(table[u, v][i, j, a, b])
    print(len(data), "arm words")
    Path(__file__).with_name("outside.json").write_text(
        json.dumps(data, indent=1), encoding="ascii", newline="\r\n"
    )
