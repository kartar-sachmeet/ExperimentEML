# Prior-Art Gate: `Spin(3)` / Quaternionic Parallel-Scan Non-Abelian State-Tracking SSMs

- **Date:** 26 December 2026
- **Gate Verdict:** **`STOP_PATH2_PRIOR_ART_SCOOPED`** (`$0` gate — stopped **before** building a redundant `Spin(3)`-vs-`DeltaProduct` LM prototype)
- **Trigger:** Path 2 pre-build prior-art check after [MEMORY_VS_GRU_KILLTEST.md](MEMORY_VS_GRU_KILLTEST.md) (`A_5` `99.94%–100.0%` vs `GRU` `26.3%` / `GDN` `2.0%`) and [SPIN3_IMU_KT4.md](SPIN3_IMU_KT4.md) (`STOP_CLASSICAL_INEKF_WINS` on real BROAD IMU flights).

---

## 1. Summary Verdict

**Do NOT invest in building or pitching a `Spin(3)` / quaternionic parallel-scan SSM for `A_5` state tracking or language modeling as a novel architecture.**

The exact architectural niche — overcoming diagonal SSM commutativity using unit-quaternion (`SU(2)` / `SO(4)`) non-commutative parallel scans to length-generalize on `A_5`, track `SO(3)`/`SO(4)`, and beat Mamba / Gated DeltaNet / DeltaProduct in language modeling — is **already occupied by late-2025/2026 literature, including a 500M–3B parameter model**.

---

## 2. Verified Prior Art (Web Search, 26 December 2026)

| Work | Venue / ID | Core Mechanism | What It Already Covers (Overlap with Our `Spin(3)` Wedge) |
|---|---|---|---|
| ***Non-Abelian State Tracking with Quaternionic State Space Models* ("Icosian")** | ICLR 2027 submission `#46254` (OpenReview) | Non-commutative parallel-scan SSM using input-dependent 4D rotations in $\mathrm{SO}(4)$ parameterized via pairs of unit quaternions $\pm(l, r) \in S^3 \times S^3$ ($\mathrm{SU}(2) \times \mathrm{SU}(2)$), native Hamilton-product arithmetic without explicit $4\times 4$ matrices. | **Direct superset of `F_su2_spinor`.** Already demonstrates single-layer length generalization on **`A_5`**, continuous **`SO(3)` / `SO(4)`** tracking, and **500M–3B language modeling** outperforming **Mamba-3, Gated DeltaNet, and Gated DeltaProduct** at `~3%` overhead at 3B scale. |
| ***Non-Commutative Lie-Algebraic State-Space Models: Finite-Division Variety Laws, Semidirect Cascades, and Gradient Saddle Escape* ("Lie-SSMs")** | `arXiv:2610.00329` (Oct 2026) | Parameterizes non-commutative SSM transitions on Lie algebra tangent spaces via matrix exponential; analyzes contracting $\mathrm{SO}(3)$ and $\mathrm{SU}(2)$ heads and depth-2 semidirect / Schreier $2$-cocycle cascades. | **Direct theoretical & IMU overlap.** Proves finite-division variety laws for $\mathrm{SO}(3)$/$\mathrm{SU}(2)$, sharp thresholds $d^*(S_5)=d^*(A_6)=5$ in $\mathrm{SO}(5)$, solves $S_5$, $2I \cong \mathrm{SL}_2(\mathbb{F}_5)$, $D_{16}$, $\mathrm{SE}_2(3)$ odometry, and 3D IMU benchmarks (`HAR`, `HAPT-PT`, `REALDISP`) in $O(\log T)$ depth. |
| ***DeltaProduct: Improving State-Tracking in Linear RNNs via Householder Products*** (Siems, Carstensen, Zela, Hutter, Pontil, Grazzi) | NeurIPS 2025 / `arXiv:2502.10297` | Diagonal-plus-rank-$n_h$ transitions formed as products of $n_h$ generalized Householder reflections per token. | Solves $S_3, S_4, A_5, S_5$ state tracking (including $S_5$, which cannot embed in $\mathrm{SO}(3)$ alone) and language modeling at scale. |
| ***PaTH Attention: Position Encoding via Accumulating Householder Transformations*** (Yang, Shen, Wen, Tan, Mishra, Ren, Panda, Kim) | `arXiv:2505.16381` (2025) | Data-dependent accumulating Householder products inside FlashAttention-style blockwise softmax attention. | Solves $S_5$/$A_5$ state tracking and length generalization directly inside Transformer attention. |
| ***Bringing Back State to State-Space Models* ("PHC")** | `arXiv:2612.41031` (Dec 2026) | Parallelized Hierarchical Connectome (multi-transmission loop with synaptic delay over diagonal SSMs). | Extrapolates `A_5` to $2\times$–$64\times$ training length plus quadrotor flight rotation tracking. |

*(Search-coverage caveat: Summaries were retrieved via web search of OpenReview/arXiv metadata and abstracts on 26 Dec 2026; full PDFs of Icosian `#46254`, `arXiv:2610.00329`, and `arXiv:2612.41031` were not downloaded end-to-end. Even from their abstracts alone, the core architecture, `A_5` / `SO(3)` / `SO(4)` state-tracking claims, and 500M–3B LM scaling are unmistakably established prior art.)*

---

## 3. Group-Theoretic & Engineering Reality Check

1. **Why our `Spin(3)` layer is strictly a special case of Icosian:**
   - Our `F_su2_spinor` uses one unit quaternion $q \in \mathrm{SU}(2) \cong \mathrm{Spin}(3)$ (`SO(3)` rotations, covering $C_n, D_n, A_4, S_4, A_5$ — notably **not** $S_5$, since $S_5 \not\hookrightarrow \mathrm{SO}(3)$).
   - Icosian uses a pair of unit quaternions $(l, r) \in \mathrm{SU}(2) \times \mathrm{SU}(2)$ (`SO(4)` rotations) and already scaled it to **3B-parameter LMs** beating Mamba-3 and Gated DeltaProduct.
2. **Are any residual sub-angles worth building a prototype around?**
   - *Explicit absorbing reset monoid (`Spin(3) × {0,1}`):* Too narrow for a standalone architecture or startup moat; selective SSMs already soft-reset via input-dependent decay gates, and our own [MEMORY_VS_GRU_KILLTEST.md](MEMORY_VS_GRU_KILLTEST.md) showed hard gating still failed text scope-inversion distractors (`0/6` slices).
   - *8-bit `Log8` hardware for Icosian:* Already ruled out as a standalone ASIC moat by [R2_ACCUM_AND_ADDER_TREE_STUDY.md](R2_ACCUM_AND_ADDER_TREE_STUDY.md) (`FP8-31b` uses `-15.1%` less 45 nm SDF MAC energy than `Log8-29b`), and Icosian's own compute overhead at 3B on standard GPUs is already only `~3%`.
   - *3D IMU attitude:* Already killed by [SPIN3_IMU_KT4.md](SPIN3_IMU_KT4.md) (`Madgwick` and `InEKF` beat `Spin3` across all `5/5` real BROAD hardware regimes).

---

## 4. Decision

**`STOP_PATH2_PRIOR_ART_SCOOPED`.** Do **not** build `KT-5` (`Spin(3)` vs `DeltaProduct` micro-LM) or spend any GPU budget on quaternionic SSMs. The prior-art gate worked exactly as designed — catching a 3B-parameter scoop at `$0` before writing a single line of experiment code.
