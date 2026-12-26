# Locally irregular two-colorings of triangle-free snarks of bipartite index three

[![Verify research artifacts](https://github.com/averwyn/snarks-bipartite-index-three/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/averwyn/snarks-bipartite-index-three/actions/workflows/verify.yml)

[中文导读](README.zh-CN.md) · [Proof dependencies](docs/proof-map.md) · [Reproduction](REPRODUCTION.md) · [Citation](#citation-and-reuse) · [Changes](CHANGELOG.md)

[Read the paper (PDF)](paper/IndexThree.pdf) · [LaTeX source](paper/IndexThree.tex) · [Verification guide](supplement/README.md) · [Download version 1.0.0](https://github.com/averwyn/snarks-bipartite-index-three/releases/tag/v1.0.0)

**Status** — Working paper, version 1.0.0. The manuscript has not undergone journal peer review.

A locally irregular edge-coloring requires the endpoints of each edge to have different degrees in the color of that edge. The paper gives a proof that every triangle-free snark of bipartite index three admits a locally irregular edge-coloring with two colors. The bipartite index is the fewest edges whose deletion makes a graph bipartite.

This treats the minimum possible bipartite index in [Conjecture 2 of Botler and Lomenha](https://arxiv.org/pdf/2612.37965#page=15). The argument allows arbitrary two-edge cuts. The conjecture for higher bipartite indices remains outside the scope of the paper.

## Check the finite cases

Run these commands from the repository root with Python 3.10 or later and assertions enabled. The proof checker uses only the standard library.

```sh
cd supplement
python -B verify_cases.py
```

The final line should read `Certificate verification passed.` The main tables cover 3,552,572 profile tuples. Three additional files supply 236 witnesses. The paper proves the structural reduction to these cases.

For independent cross-checks, fault-injection tests and byte-for-byte regeneration of all six certificates, run the following command from `supplement/`.

```sh
python -B run_checks.py --rebuild
```

The [supplementary guide](supplement/README.md) describes the encoding, the verification algorithms and optional experiments on explicit graphs. The mathematical arguments for graphs of arbitrary order have not been formally verified.

## Use of generative AI

OpenAI Codex developed the proof arguments, prepared the manuscript and wrote and ran the verification programs. Separate sessions of the same model were used to check the arguments and code. Section 14 of the paper describes the scope of the computations.

## Citation and reuse

For the verification software, see [CITATION.cff](CITATION.cff). Cite the mathematical result separately, for example,

> *Locally irregular two-colorings of triangle-free snarks of bipartite index three*, Theorem 1, working paper, [version 1.0.0](https://github.com/averwyn/snarks-bipartite-index-three/blob/v1.0.0/paper/IndexThree.pdf).

Original Python and C++ sources in the supplement are covered by the [MIT License](LICENSE-MIT), including identical copies in the release. The paper, independent documentation, data and separate certificates are excluded. See [license scope](LICENSE).

[Report a discrepancy](https://github.com/averwyn/snarks-bipartite-index-three/issues) · [Download v1.0.0](https://github.com/averwyn/snarks-bipartite-index-three/releases/tag/v1.0.0) · [Related snark research](https://github.com/averwyn/snark-coloring-notes)
