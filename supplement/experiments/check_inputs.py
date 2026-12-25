"""Check unpacked census input bytes in the current directory. Does not fetch files."""

from pathlib import Path
import json, hashlib

if not __debug__:
    raise SystemExit("Use assertions")
for record in json.loads(Path(__file__).with_name("input_files.json").read_text()):
    f = Path(record["file"])
    h = hashlib.sha256()
    n = 0
    with f.open("rb") as fh:
        while buf := fh.read(1 << 20):
            h.update(buf)
            n += buf.count(b"\n")
    assert n == record["lines"] and h.hexdigest() == record["unpacked_sha256"], (
        f,
        n,
        h.hexdigest(),
    )
    print(f, n, h.hexdigest())
