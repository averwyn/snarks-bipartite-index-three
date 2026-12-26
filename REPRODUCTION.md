# Reproducing the paper

Use Python 3.10 or later with assertions enabled. The Python checks use the standard library. From the repository root, enter `supplement/` before running these commands. Use `python3` if needed.

| Command | Evidence |
|---|---|
| `python -B run_checks.py --quick` | Check the manifest and all six JSON certificates |
| `python -B run_checks.py` | Add independent checks and rejection tests |
| `python -B run_checks.py --rebuild` | Also regenerate the six certificates in a temporary directory and compare their bytes |

The table check accounts for 3,552,572 tuples. Of these, 3,546,797 are covered directly, 5,490 by bridge or Tait exclusions, 270 by the diamond argument and 15 by a switch. The three additional files supply 236 witnesses. Look for `Certificate verification passed.` followed by `All requested checks passed.`

The [verification guide](supplement/README.md) separates the optional graph experiments from the proof checks. The structural reduction for graphs of arbitrary order is a mathematical argument in the [paper](paper/IndexThree.pdf).

## Automated checks

The [workflow](https://github.com/averwyn/snarks-bipartite-index-three/actions/workflows/verify.yml) runs quick mode on pushes to main and pull requests. For the full suite, choose **Run workflow**, select a revision and enable the **full** option. A successful default run does not certify the optional checks.

For a discrepancy, report the commit, command, tool versions and first failing check in an [issue](https://github.com/averwyn/snarks-bipartite-index-three/issues). For a proof question include the result number and step in the [proof map](docs/proof-map.md).
