# Proof map for Theorem 1

[Paper](../paper/IndexThree.pdf) · [Source](../paper/IndexThree.tex) · [Verification guide](../REPRODUCTION.md)

Arrows indicate selected inputs to an argument. Read the numbered statements in the paper for their exact hypotheses.

## From a maximum cut to the last switch

```mermaid
flowchart TD
    A["Lemma 2 · two-terminal transfer"] --> C["Lemma 4 · reduction and restoration"]
    B["Lemma 3 · parallel edges"] --> C
    C --> R["Section 3 · reduced graph and twelve exits"]
    R --> F["Sections 4–6 · at most six exits per component"]
    R --> N["Section 7 · nine and three exits"]
    R --> D["Sections 8–10 · connected remainder"]
    H["Lemma 10 · rank criterion"] --> D
    F --> L["Lemma 9 · exceptional layout"]
    L --> S["Section 11 · last switch"]
    N --> S
    D --> S
    S --> T["Theorem 1 · bipartite index three"]
    C --> T
```

The final argument supposes that no assignment works. After the connected and nine-exit cases are excluded, Lemma 9 restricts every maximum cut to a particular layout. Switching one star gives a new maximum cut to which the same lemma applies. Lemma 4 restores the suppressed pieces.

## Where to audit the computation

| Part of the argument | Certificate input in the supplement |
|---|---|
| Section 6, finite cover | [cases2](../supplement/cases2.json), [cases3](../supplement/cases3.json), [cases4](../supplement/cases4.json) |
| Section 7, nine exits | [nine](../supplement/nine.json) |
| Connected case and six-edge piece | [open](../supplement/open.json), [outside](../supplement/outside.json) |

The [checker](../supplement/verify_cases.py) reconstructs the finite tests. The proof that these tests suffice for arbitrary order remains a manuscript argument. The general conjecture beyond index three is outside Theorem 1.
