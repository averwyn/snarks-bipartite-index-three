# Locally irregular two-colorings of triangle-free snarks of bipartite index three

Computational supplement. All paths below are relative to the extracted archive. The primary verification uses only the Python standard library and the six JSON files in this directory. No compiler, external graph collection, network connection, or search for a new certificate is required to check the finite claims.

## Start here

Use Python 3.10 or newer with assertions enabled. The reference run used CPython 3.12.10. Do not use -O, -OO or PYTHONOPTIMIZE. A failed assertion or a nonzero exit code is a failure. Run **one** of these commands.

| Command | Work performed |
| --- | --- |
| `python -B verify_cases.py` | Standalone proof checker. Reads all six certificates, reconstructs the required cases and checks the witnesses. |
| `python -B run_checks.py --quick` | Verifies SHA256SUMS.txt first, then runs the standalone checker. |
| `python -B run_checks.py` | Verifies the manifest and runs all eight checks below in separate processes. |
| `python -B run_checks.py --rebuild` | Runs the full suite, copies only the four generators to a temporary directory, regenerates all six certificates and checks byte equality against the distribution. |

The final line of the standalone run should be `Certificate verification passed.` The combined runner should end with `All requested checks passed.` Regeneration is slower. Keep the extracted files byte-for-byte intact for the manifest check. Checksums detect accidental file changes. The mathematical checks operate on the contents independently of the checksums. For an intentionally modified file use the individual checker directly in a separate copy.

## Reproducing Table 1

| Layout type | Layouts | Tuples | Products | Structural | Tait | Diamond | Switch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 + 6 | 6 | 3,463,805 | 3,557 | 1,484 | 2,693 | 270 | 0 |
| 6 + 3 + 3 | 13 | 88,038 | 2,287 | 84 | 1,194 | 0 | 15 |
| 3 + 3 + 3 + 3 | 9 | 729 | 391 | 1 | 34 | 0 | 0 |
| Total | 28 | 3,552,572 | 6,235 | 1,569 | 3,921 | 270 | 15 |

The products contain 1,383,418 local dictionary entries. Their union covers 3,546,797 distinct tuples. The last four columns partition the 5,775 other tuples. The first two of these columns together give “Excluded” in Table 1. A structural exclusion rules out a layout or every admissible choice of missing pairs. A Tait exclusion means every surviving choice yields a proper three-edge-coloring, contradicting the snark hypothesis. Sections 6 and 11 give the diamond construction and the final switch argument respectively. The switch test requires disjoint singleton neighborhoods **and** a contact with every matching pair in each neighborhood.

### Programs run by default

1. `verify_cases.py` uses a mixed-radix bit mask for the Cartesian products. It enumerates all 267 candidate Tait families and checks the supplementary tables as well.
2. `audit_table.py` reconstructs the main layouts by assigning the two contacts of each endpoint, generates the profiles recursively and intersects sets of applicable product indices. It enumerates cuts of the contracted graphs and uses component color words for Tait compatibility. This standalone checker imports neither the first checker nor any generator.
3. `review_tait.py` uses `review_model.py` and the small-table matching enumerator. It uses explicit sets, bridge detection and a backtracking solver on an inequality graph for the Tait test.
4. `review_small.py` checks the three additional tables by a second enumeration. It keeps individual slots in the nine-exit analysis before collapsing equivalent choices.
5. `test_rejections.py` substitutes malformed data at the file-reading boundary in memory. It checks rejection for the expected reason. Ten main-table faults are each tested against both main readers. Four further faults are each tested against both small-table readers. All 28 rejections are required. The files on disk are unchanged.
6. `structural_independent.py` searches directly on 22 small three-edge-connected cubic bipartite graphs of orders 6 through 14, testing 9,936 edge and record combinations, with further checks of the change of center.
7. `transfer.py` exercises the constructive expansion of Section 2 on five graphs in 4,464 cases and tests the parallel pair on all 24 records.
8. `example.py` reconstructs the graph in Figure 1, checks its hypotheses and verifies the degrees on all 30 edges from record 33 of outside.json.

The final three programs are consistency tests on explicit graphs. The unbounded-order arguments are in the paper. None of these computations constitutes a formal verification of those arguments.

## Data format

The files are ASCII JSON. A bit word is a string over 0 and 1 of exactly the prescribed length, including leading zeroes. Indices start at zero. The matching on the six endpoint labels is 01, 23, 45. Repeated endpoint labels in a layout denote distinct slots. The mathematical tests that use this encoding are given in Sections 3–9.

### Main files

Each of `cases2.json`, `cases3.json`, `cases4.json` is an object mapping a layout name such as `001124-233455` to `[tables, products]`. The number in the file name counts the components. Hyphens separate the sorted slot lists for these components. There is one layout per orbit. The order of the components and of their slots in the key governs all data for that layout.

* `tables[j]` lists every profile of component j exactly once. For three exits a profile is 0 or 1 for the parameter mu, or 2 for a singleton.
* A six-exit profile is `[P,p,F]`. P is a sorted list of disjoint pairs of **slot indices**. Each pair represents a leaf. Write f for the number of pairs and S for the remaining slots in order. Normally p is the parity of the number of R-vertices in the component.
* For f = 0 or 1, an ordinary tag `[[i,j]]` excludes the simultaneous fixing of two slots in S. For f = 1 a split instead uses `[a,mu]`, where a is the companion of the first slot in S.
* For f = 2 the tag is `[alpha,beta]` or JSON null for a common L-neighbor. For f = 3 it is an empty array and p = 2 is reserved for a singleton remainder.
* Each product is `[word,parts]`. The first three bits of the 15-bit word label the matching. The other twelve label the contacts in layout order. Each nonempty dictionary `parts[j]` maps canonical decimal indices into `tables[j]` to local answers. Every combination of these indices is covered by this product.
* For a triple the answer is the literal string `"-"`. For an ordinary six-exit profile it consists of the target parity r followed by f leaf-link bits. For a split, common neighbor or three leaves it has three bits, first the leaf-link bits in pair order and then the remaining links of the center, with the group of the first single slot first. Fixed terminals in opposite classes always require the same internal bit.

### Supplementary files

| File | Contents and order |
| --- | --- |
| `nine.json` | 84 records `[pairs,mark,word,r]` on 74 lists. Pairs here contain endpoint labels. The 15 bits are the matching, three singleton contacts in order 0,2,4, leaf contacts in pair order, and remaining contacts in sorted order. Neither occurrence of a repeated protected label can be fixed. |
| `open.json` | 40 lexicographically ordered multisets of six leaf pairs. Each record is an array of two 21-bit words for even and odd link sum, in that order. Each word labels three matching edges, twelve contacts and six links. |
| `outside.json` | 72 words of 14 bits. The outer pattern, left parameter, right parameter and link record vary in the order specified in Section 9, with the link record varying fastest. The two matching bits precede four groups of three bits, one group per leaf. |

### Regeneration and reference output

The optional generators are `generate_cases.py`, `generate_nine.py`, `generate_open.py` and `generate_arms.py`. They write beside their source files. Use the runner's `--rebuild` option to protect the supplied tables. Reference output is in `results/`. Dictionary ordering in printed diagnostics and timings can vary. The rebuild comparison is exact, including line endings.

## Additional experiments

These tests are optional and use separate denominators. Run the commands from the supplement root in a writable copy. The C++20 code was tested with g++ 14.2.0. Keep assertions enabled and omit -DNDEBUG. The compiled programs and generated inputs are excluded from the archive.

### Scope and local tests

```sh
python -B experiments/check_scope.py
python -B experiments/review_pieces.py
python -B experiments/port_instances.py
g++ -std=c++20 -O3 experiments/port_check.cpp -o ports.exe
./ports.exe test_ports.txt
```

The first script checks the Petersen graph, two order-30 examples and a separate test on the pentagonal prism. The next scripts enumerate bounded six-exit pieces with at most seven L-vertices. They form compatible exterior queries from the main files, allowing for symmetries and arbitrary choices of unused flags. The C++ search uses the internal graph and exterior bits and degrees, without the proposed local answers. It tests 8,240,611 compatible combinations on 2,051 pieces. It checks existence of an extension. This does not require it to reproduce the prescribed construction.

### Whole-graph screen and expansion tests

Only this experiment uses external inputs. The [House of Graphs cubic census](https://houseofgraphs.org/meta-directory/cubic) is not redistributed. The nine URLs, file names, line counts and SHA-256 digests are in `experiments/input_files.json`. Save the raw graph6 files under the specified names in the root, decompressing the order-22 file first. Preserve line endings. The input checker reads the unpacked files. The screen writes `pieces.g6` and `cores.g6`.

```sh
python -B experiments/check_inputs.py
g++ -std=c++20 -O3 experiments/screen.cpp -o screen.exe
./screen.exe c6.g6 c8.g6 c10.g6 c12.g6 c14.g6 c16.g6 c18.g6 c20.g6 c22.g6
python -B experiments/stress_transfer.py
```

The screen reads 7,875,917 connected cubic graph records. Of these, 834 meet the theorem's hypotheses, including 180 with a two-edge cut. The 13,619 tested graph and marking combinations include the 834 ordinary cases and additional reduced graphs with marked edges meeting the triangles. The column `tf_nonbip_both_only` requires a two-edge cut and excludes graphs with any bipartite side of such a cut. A zero in `failed` means the direct solver found an assignment in every tested case of that order.

The last script uses three-edge-connected bipartite graphs from `pieces.g6`. It retains orders up to 20 and the order-22 graphs with a separating closed neighborhood. It tests 2,694,528 expansions on 1,794 graphs and independently recalculates the degree comparisons. The census results depend on the specified input files. The paper's proof does not assume completeness of the census.
