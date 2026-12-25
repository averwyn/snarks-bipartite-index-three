"""Reproduce the finite proof, with an optional clean regeneration."""

import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CHECKS = (
    "verify_cases",
    "audit_table",
    "review_tait",
    "review_small",
    "test_rejections",
    "structural_independent",
    "transfer",
    "example",
)
GENERATORS = ("generate_cases", "generate_nine", "generate_open", "generate_arms")
DATA = ("cases2", "cases3", "cases4", "nine", "open", "outside")


def integrity():
    # Check a pristine distribution before executing any of the other scripts.
    expected = set()
    for row in (ROOT / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines():
        digest, name = row.split("  ", 1)
        path = (ROOT / name).resolve()
        if name in expected or not path.is_relative_to(ROOT) or not path.is_file():
            raise SystemExit(f"Invalid, duplicate or missing manifest entry: {name}")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Checksum mismatch: {name}")
        expected.add(name)
    required = {f"{k}.py" for k in (*CHECKS, *GENERATORS, "run_checks", "review_model")}
    required.update(f"{k}.json" for k in DATA)
    if required - expected:
        raise SystemExit(f"Missing checksums: {sorted(required - expected)}")
    print(f"Verified {len(expected)} file checksums.", flush=True)


def execute(folder, name, *args):
    print(f"\n--- {name}.py {' '.join(args)} ---", flush=True)
    subprocess.run([sys.executable, "-B", f"{name}.py", *args], cwd=folder, check=True)


def rebuild():
    # Copy only generator sources. No access to the old tables is needed.
    with TemporaryDirectory(prefix="snark-regenerate-") as folder:
        scratch = Path(folder)
        for name in GENERATORS:
            shutil.copyfile(ROOT / f"{name}.py", scratch / f"{name}.py")
        for name in GENERATORS:
            execute(scratch, name)
        for stem in DATA:
            file = stem + ".json"
            if (scratch / file).read_bytes() != (ROOT / file).read_bytes():
                raise SystemExit(f"Regenerated file differs: {file}")
            print(f"Identical: {file}", flush=True)


def main():
    if sys.version_info < (3, 10) or not __debug__:
        raise SystemExit("Use Python 3.10 or later with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--quick", action="store_true", help="run only the primary verifier")
    group.add_argument("--rebuild", action="store_true", help="also regenerate all six files")
    args = parser.parse_args()
    integrity()
    for name in CHECKS[:1] if args.quick else CHECKS:
        execute(ROOT, name)
    if args.rebuild:
        rebuild()
    print("\nAll requested checks passed.")


if __name__ == "__main__":
    main()
