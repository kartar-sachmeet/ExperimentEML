# EML Core Architecture: Binary Trees, Hash-Consed DAGs & Gödel Cards (Rust-First Guide)

At its heart, **ExperimentEML** rests on three foundational layers:

1. **The Single-Operator Binary Tree (`Node = Leaf(id) | EML(L, R)`):** *Every* elementary constant and function ($e, -1, 2, i, \pi, e^x, \ln x, x+y, x \cdot y, \sin x, \dots$) is built from **one single binary operator**:
   $$\operatorname{eml}(a, b) = \exp(a) - \operatorname{Log}(b)$$
   over $\mathbb{C}$ (principal branch $\operatorname{Im}\operatorname{Log}(z) \in (-\pi, \pi]$), starting from the single constant leaf `1` and variables `x, y, z`.
2. **The Hash-Consed EML DAG (`DagArena`):** Raw trees duplicate shared subexpressions exponentially (`i` has **33** tree nodes and a **79,400-bit** Cantor tree Gödel integer; `π` has **48** tree nodes and a **1,270,375-bit** Cantor tree Gödel integer; physical kernels like the 1D Heat Kernel have **184** gates). By interning every unique `(left_id, right_id)` node once in a **topological Hash-Consed DAG**, `i` drops from 33 tree nodes to **24 DAG nodes** (`193` bits in **`23.0 µs`**) and `π` drops from 48 tree nodes to **28 DAG nodes** (`233` bits in **`18.1 µs`** — **5,452× smaller** and **4,427× faster**!).
3. **The Gödel Cards (`GodelCard`):** Many different trees and DAGs compute the *exact same mathematical function* (e.g. $\ln(\exp(x)) = x$). We evaluate every candidate through the **Gate-0 Cut-Exact Kernel** (tracking $\operatorname{Im}(v) = k\pi$ exactly on the negative-real branch cut), fingerprint it with **SplitMix64 relative-mantissa keys** (fixing the FNV-1a $f \leftrightarrow -f$ sign-bit collision), cluster equivalent expressions onto **one canonical Gödel Card**, and track its proof grade (`ProbeTrue` $\to$ `Derived(E-Graph)` $\to$ `LeanProved(rfl)`).

---

## 1. Master Flowchart: Trees $\longrightarrow$ Hash-Consed DAG $\longrightarrow$ Cut-Exact Gödel Cards

```mermaid
flowchart TD
    subgraph L1["1. Binary Tree & Macro Input (tree.rs)"]
        A["8 Pure Leaves (Base-8 Alphabet)<br/>0:'1' | 1:'x' | 2:'y' | 3:'z'<br/>4:'[START]' | 5:'[END]' | 6:'[EQ]' | 7:'[SEP]'"]
        M["Certified Macro Leaf 8:'i'<br/>( Expands to 33-tree / 24-DAG pure-EML gadget )"]
        T["Surface Binary Tree<br/>Node = Leaf(id) | EML(left, right)"]
        A --> T
        M -- "expand_macros()" --> T
    end

    subgraph L2["2. Hash-Consed DAG Arena (dag.rs)"]
        HC["O(1) Structural Hash-Consing<br/>Intern unique Leaf(k) & Eml(u, v) once<br/>Deduplicates shared subtrees automatically"]
        Topo["Canonical Postorder Topological Straight-Line Program<br/>r₀..r₇ = base leaves, r₈..r_{7+D} = (left < idx, right < idx)<br/>Example: 'i' → 24 DAG gates (193b), 'π' → 28 DAG gates (233b)"]
        T --> HC --> Topo
    end

    subgraph L3["3. O(D) Cut-Exact Evaluation & SplitMix64 Keying (exact_eval.rs)"]
        P["6 Domain Strata Probes<br/>generic | strip | right_half | pos_real | neg_real | imag_axis"]
        E["Gate-0 Cut-Exact DAG Evaluator (each shared node evaluated ONCE)<br/>Tracks exact phase Im(v) = k·π (k ∈ {0, ±1, UNK})<br/>Solves negative-real branch cut: L(-1) = -πi"]
        K["Relative-Mantissa SplitMix64 Key (value_keys)<br/>Shared max(|Re|,|Im|) exponent + SplitMix64 finalizer<br/>Eliminates FNV-1a MSB sign collision f(x) ≠ -f(x)"]
        Amb["Cut-Ambiguous Quarantine<br/>(|Im b| ≤ 10⁻¹⁰|b| on Re b < 0 with k = UNK)"]
        Topo --> E
        P --> E
        E -- "Unambiguous" --> K
        E -- "Unresolved Branch Cut" --> Amb
    end

    subgraph L4["4. DAG Equivalence Clustering & Dual Gödel Encoding (godel.rs & cards.rs)"]
        C["Equivalence Class Bucket<br/>Collision-checked against quantized probe payload"]
        Can["Canonical DAG Representative<br/>min by (dag_size, tree_node_count, canonical_dag_bytes)"]
        DG["Compact DAG Gödel ID (dag_godel_id)<br/>Mixed-radix straight-line index Π(8+k)²<br/>O(D log D) bits: 'i' = 193 bits, 'π' = 233 bits!"]
        TG["Legacy Tree Gödel ID (tree_godel_id)<br/>Catalan–Cantor pair(leaf_octal, shape_idx)<br/>Computed in O(D) via DAG DP (100% Exp 1–8 compatible)"]
        K --> C --> Can
        Can --> DG
        Can --> TG
    end

    subgraph L5["5. The Gödel Card (Persistent Token & Proof Passport)"]
        Card["GÖDEL CARD<br/>• dag_godel_id (compact O(D log D) bits) & tree_godel_id (Exp 1–8 compat)<br/>• dag_bytes (straight-line RPN/topological) & canonical_bytes (0xFF prefix)<br/>• metrics: dag_size (D) | tree_internals | depth | compression_ratio | class_size<br/>• semantics: probe signature | domain strata mask | cut_exact k·π phase<br/>• grade: ProbeTrue → Derived(E-Graph) → LeanProved(rfl)"]
        DG --> Card
        TG --> Card
        C -- "Emits candidate rewrite law: member_dag ──► canonical_dag" --> Card
    end
```

---

## 2. Why DAG Optimization Transforms Gödel Cards

Look at what happens to real mathematical constants and circuits when represented as a **Tree** versus a **Canonical Hash-Consed DAG**:

```mermaid
flowchart LR
    subgraph TreeView["Unfolded Binary Tree (Exponential Duplication)"]
        direction TB
        T_sub["subtract(a, b) = eml(L(a), eml(b, 1))"]
        T_note["Shared subtrees (-1, e, 2, -πi) are<br/>copied at every single call site!<br/>• i_compact_tree: 33 internals → 79,400-bit Cantor ID<br/>• Left-spine depth 25: > 33,000,000-bit Cantor ID"]
        T_sub --- T_note
    end

    subgraph DagView["Canonical Hash-Consed DAG (Linear Circuit)"]
        direction TB
        D0["r0 = 1"] --> D1["r8 = eml(r0, r0)  // e"]
        D1 --> D2["r9 = eml(r8, r0)  // e^e"]
        D1 --> D3["... shared once across entire expression!"]
        D_note["Every subexpression computed & stored ONCE:<br/>• i_compact_tree: 24 DAG gates → 193-bit DAG Gödel ID (23.0 µs)<br/>• pi_compact_tree: 28 DAG gates → 233-bit DAG Gödel ID (18.1 µs vs 1.27M tree bits!)"]
        D3 --- D_note
    end

    TreeView == "Hash-Consing + Postorder Canonicalization" ==> DagView
```

### Two Bijective Gödel Coordinates (Zero Compromise)

1. **`dag_godel_id` (Primary Compact Circuit ID — $O(D \log D)$ bits):**
   - Walk the DAG in deterministic left-to-right postorder DFS of first visit.
   - Base leaves occupy registers `0..7`. Each of the $D$ unique internal nodes $k \in \{0, \dots, D-1\}$ sits at register `8 + k` and references two strictly earlier registers `(l_k, r_k)` with $0 \le l_k, r_k < 8 + k$.
   - That pair packs into $p_k = l_k (8 + k) + r_k \in [0, (8+k)^2 - 1]$, and the sequence $(p_0, \dots, p_{D-1})$ packs via mixed-radix products $\prod_{k=0}^{D-1} (8+k)^2$ into a single compact `BigUint` (`dag_godel_id`) that **decodes losslessly** back into the exact DAG in $O(D)$!
2. **`tree_godel_id` (Legacy Exp 1–8 Compatibility ID):**
   - Preserves 100% compatibility with existing `registry.db` IDs (`0` for `1`, `1` for `x`, `2` for `eml(1,1)`, `46` for `eml(x,1)`):
     $$\operatorname{tree\_godel}(T) = \operatorname{pair}(\operatorname{leaf\_octal}(T), \operatorname{shape\_idx}(T))$$
   - Even when requested, Rust computes `tree_godel_id` **directly on the DAG in $O(D)$ operations** without unfolding the tree, using bit-shift composition:
     $$\operatorname{leaf\_octal}(\operatorname{eml}(L, R)) = \big(\operatorname{leaf\_octal}(L) \ll (3 \cdot \operatorname{leaves}(R))\big) \;\mid\; \operatorname{leaf\_octal}(R)$$

---

## 3. Anatomy of a DAG-Optimized Gödel Card

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│  GÖDEL CARD (DAG-OPTIMIZED)                               Grade: LEAN_PROVED │
├──────────────────────────────────────────────────────────────────────────────┤
│  Name:               i   (Imaginary Unit)                                    │
│  DAG Gödel ID:       59-digit BigUint (193 bits — encoded in 23.0 µs!)       │
│  Tree Gödel ID:      23,902-digit BigUint (79,400 bits — lazy/compat)        │
│  DAG Bytecode:       49 bytes straight-line topological                      │
│  Tree Prefix Bytes:  67 bytes (0xff... canonical prefix)                     │
├──────────────────────────────────────────────────────────────────────────────┤
│  STRUCTURAL & CIRCUIT METRICS                                                │
│  • DAG Circuit Size: 24 unique gates    • Tree Internals: 33 (1.38× sharing) │
│  • Depth:            17                 • Class Size:     1+                 │
├──────────────────────────────────────────────────────────────────────────────┤
│  CUT-EXACT SEMANTIC FINGERPRINT                                              │
│  • Value Key:        64-bit SplitMix64 (shared Re/Im exponent, 36/40-bit)    │
│  • Cut-Exact Eval:   0 + 1i  (L(-1) = -πi resolved with exact k = -1 phase!) │
│  • Ambiguous Sites:  0                                                       │
├──────────────────────────────────────────────────────────────────────────────┤
│  CERTIFICATION                                                               │
│  • Lean 4 Theorem:   EML.Compact.i_thirty_three  (sorry = 0, bound by rfl)   │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Pure-Rust Engine Layout (`eml-core-rs/src/`)

Zero external crate dependencies (`std`-only Rust, compiled with `-O3` / release profile into `libeml_core.so` + CLI benchmark binary):

| Module | What It Implements |
| :--- | :--- |
| `src/bigint.rs` | Pure-`std` arbitrary-precision `BigUint` (`Vec<u64>` limbs): `add`, `sub`, `mul`, `shl_bits`, `shr1`, exact `div_rem`, binary/Newton `isqrt`, Cantor `pair`/`unpair`, decimal & hex codecs |
| `src/dag.rs` | Hash-consed `DagArena`: $O(1)$ deduplicated `Leaf(u8)` & `Eml(NodeId, NodeId)`, certified macro `8 -> i_compact_tree` builder & expander, prefix-byte tree codec (`0xFF`), compact canonical DAG codec, `dag_size` / `tree_internals` / `depth` |
| `src/godel.rs` | Dual lossless Gödel codecs: compact `dag_godel_encode` / `dag_godel_decode` ($O(D \log D)$ bits) **and** Exp 1–8 exact `tree_godel_encode` / `tree_godel_decode` via $O(D)$ DAG dynamic programming |
| `src/exact_eval.rs` | Gate-0 branch-cut-exact DAG evaluator (`(re, im, k_pi, bad, amb)` per probe, `L(-1) = -πi` exact) + Python-exact SplitMix64 relative-mantissa `value_keys` (`bits=36` or `40`, eliminating FNV-1a $f \leftrightarrow -f$ sign collisions) |
| `src/cards.rs` | Multithreaded DAG-backed `GodelCardDeck` & equivalence-class miner (collision-safe quantized payload verification, canonical `(dag_size, tree_nodes, bytes)` card selection, automatic law pair emission, C FFI exports) |
| `src/eml_enum.rs` | Upgraded multi-probe frontier join using SplitMix64 relative keys + deterministic worker-independent row-major `max_out` selection |
