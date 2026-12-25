"""Fault injection for the published checkers. No certificate is written.
The first three fixtures reproduce the failures in the pre-submission audit.
An exception for the wrong reason is a failed test.
"""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from unittest.mock import patch
import audit_table as second
import verify_cases as first
import review_small as small

if not __debug__:
    raise SystemExit("Run with assertions enabled.")

raw_read = Path.read_text
root = Path(__file__).resolve().parent


def rejected(filename, text, check, reason):
    def fake(p, *args, **kwargs):
        return text if p.name == filename else raw_read(p, *args, **kwargs)

    with patch.object(Path, "read_text", fake), redirect_stdout(StringIO()):
        try:
            check()
        except AssertionError as exc:
            if str(exc) != reason:
                raise AssertionError(f"Unexpected failure {exc!s}, expected {reason}") from exc
        else:
            raise AssertionError(f"Accepted an invalid {filename} ({reason})")


def faults():
    # Inject each fault via the actual file reader, never by changing the verdict.
    data = json.loads((root / "cases2.json").read_text("ascii"))
    T, R = data["001124-233455"]
    word, parts = R[0]
    assert len(word) == 15 and parts[1]["0"] == "0" and T[0][0] != T[0][1]
    old = T[0][0]
    parts[1]["0"] = "2"
    yield "nonbinary local parity", json.dumps(data), "invalid binary word"
    parts[1]["0"] = "0"
    T[0][0] = T[0][1]
    yield "duplicate and missing profile", json.dumps(data), "profile table"
    T[0][0] = old
    R[0][0] = word + "0"
    yield "overlong common word", json.dumps(data), "invalid binary word"
    R[0][0] = word[:-1]
    yield "truncated common word", json.dumps(data), "invalid binary word"
    R[0][0] = "0" * 15
    yield "well-formed word failing the matching", json.dumps(data), "matching comparison"
    R[0][0] = word
    parts[0][str(len(T[0]))] = "0"
    yield "out-of-range profile", json.dumps(data), "invalid profile index"
    del parts[0][str(len(T[0]))]
    parts[1]["0"] = "00"
    yield "overlong local word", json.dumps(data), "invalid binary word"
    parts[1]["0"] = "0"
    T[0][0][1] = True
    yield (
        "boolean in numeric field",
        json.dumps(data),
        ("unexpected JSON scalar", "invalid JSON scalar"),
    )
    yield "repeated JSON key", '{"same":1,"same":2}', "duplicate JSON key"


def main():
    n = 0
    for desc, raw, reason in faults():
        n += 1
        a, b = (reason, reason) if type(reason) is str else reason
        rejected("cases2.json", raw, lambda: first.verify(2), a)
        rejected("cases2.json", raw, second.main, b)
        print("both rejected", desc, flush=True)
    data = json.loads((root / "cases4.json").read_text("ascii"))
    del data[next(iter(data))]
    for call in (lambda: first.verify(4), lambda: second.inputs(4)):
        rejected("cases4.json", json.dumps(data), call, "missing layout")
    print("both rejected missing layout")
    n += 1
    extra = [
        ("nine.json", first.nine, small.nine_table, "wrong number of nine-exit records"),
        (
            "open.json",
            first.open_lists,
            small.open_table,
            "wrong number of open configurations",
        ),
        ("outside.json", first.arms, small.outside, "wrong number of outer records"),
    ]
    for filename, primary, secondary, message in extra:
        a = json.loads((root / filename).read_text("ascii"))
        for func in (primary, secondary):
            rejected(filename, json.dumps(a[:-1]), func, message)
        print("both rejected truncated", filename)
        n += 1
    a = json.loads((root / "open.json").read_text("ascii"))
    a[0] = {key: None for key in a[0]}
    for func in (first.open_lists, small.open_table):
        rejected("open.json", json.dumps(a), func, "invalid open word pair")
    print("both rejected object instead of open word pair")
    n += 1
    assert n == 14
    print("Regression tests passed.", 2 * n, "expected rejections.")


if __name__ == "__main__":
    main()
