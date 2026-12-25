"""Search for 9+3 certificates with one protected single endpoint."""

from itertools import product
from functools import lru_cache

if not __debug__:
    raise SystemExit("Enable assertions")


@lru_cache(None)
def pairings(S):
    if not S:
        return ((),)
    a = S[0]
    ret = list(pairings(S[1:]))
    for i, b in enumerate(S[1:], 1):
        if a // 2 == b // 2:
            continue
        ret.extend(((a, b),) + p for p in pairings(S[1:i] + S[i + 1 :]))
    return tuple(sorted(set(ret)))


def gen(labels, types):
    for b in product((0, 1), repeat=14):
        b = (0,) + b
        d = [b[i // 2] for i in range(6)]
        for x, t in zip(labels, b[3:]):
            d[x] += t
        if all(d[i] != d[i + 1] for i in (0, 2, 4)):
            if types == "u" and any(sum(b[3:6]) == d[i] for i in labels[:3]):
                continue
            yield b[3:], tuple(d), "".join(map(str, b))


def runs():
    X = (0, 2, 4)
    S = (0, 1, 1, 2, 3, 3, 4, 5, 5)
    ps = sorted(
        {
            tuple(sorted(a))
            for a in pairings(S)
            if len(set(sum(a, ())) & set(X)) >= 2 and all(i % 2 + j % 2 != 0 for i, j in a)
        }
    )
    keep = []
    answers = []
    for ls in ps:
        s = list(S)
        for i, j in ls:
            s.remove(i)
            s.remove(j)
        if any(i % 2 == 0 for i in s):
            bad = [next(i for i in s if i % 2 == 0)]
        else:
            bad = sorted(set(s))
        if not bad:
            bad = [-1]
        F = set(bad)
        slots = X + sum(ls, ()) + tuple(s)
        for b, d, word in gen(slots, "u"):
            for r in (0, 1):
                pin = [i for i, j in enumerate(s) if d[j] % 2 == r]
                if len(pin) > 1:
                    continue
                if pin:
                    index = pin[0] + len(b) - len(s)
                    if b[index] != r or slots[index] in F and len(F) == 1:
                        continue
                par = sum(b[3 + len(ls) * 2 :]) % 2
                for k, (i, j) in enumerate(ls):
                    z = sum(b[3 + 2 * k : 5 + 2 * k])
                    t = r ^ z % 2
                    if z + t in (d[i], d[j]):
                        break
                    par ^= t
                else:
                    if par != (r * len(ls) + (1 - r)) % 2:
                        continue
                    for x in sorted(F):
                        if pin and x == slots[index]:
                            continue
                        answers.append([ls, x, word, r])
                        F.remove(x)
                    if not F:
                        break
            if not F:
                break
        if F:
            print("fail", ls, s, F)
            keep.append(ls)
    print("all", len(ps), "fails", len(keep))
    assert not keep
    from pathlib import Path
    import json

    Path(__file__).with_name("nine.json").write_text(json.dumps(answers))


if __name__ == "__main__":
    runs()
