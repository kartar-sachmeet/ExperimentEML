# Wave Direction

- **Date:** 25 December 2026
- **Status:** Research specification, Direction 4 local `$0` prototype, and pre-registered experimental plan (Directions 1–3 doc-only; Direction 4 local `$0` CPU verified)
- **Related Records:** [Geometric Spinor Networks (Direction 4)](GEOMETRIC_SPINOR_NETWORKS.md) · [R3-2 Complex LM Kill-Test](R3_COMPLEX_LM_KILLTEST.md) · [R3-1b Silicon & Applications Debate](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md) · [Covering Lawbook Lift](COVERING_LAWBOOK_LIFT.md) · [EML Chat](EML_CHAT.md) · [LM Leverage](LM_LEVERAGE.md) · [Recurrent Memory](RECURRENT_MEMORY.md) · [Trust Boundary](../../TRUST_BOUNDARY.md) · [Errata](../../ERRATA.md) · [Research Tangents Audit](RESEARCH_TANGENTS.md)

---

## 1. Core Research Question

Can **digital continuous wave dynamics** — continuous phase evolution, oscillatory basis factorization, and damped complex recurrence built on top of `EML(a, b) = exp(a) − Log(b)` — reduce any of four concrete resources **at matched held-out task quality**:

1. **Independent learned parameters** (training-time degrees of freedom),
2. **Stored deployed bytes** (complete model footprint: weights, frequencies, phases, scales, buffers, embeddings, norms),
3. **Repeated operations** (per-token MACs, exponentials, trig/phase evaluations, and `Sheet ↔ Flat` conversions), or
4. **Sequence memory** (per-token KV-cache / recurrent-state bytes and memory traffic at long context)?

This document defines the mathematical link from `EML` to wave representations, records existing baselines and diagnostics honestly, explains **exactly what changes** relative to the failed complex-linear LM kill-test ([R3_COMPLEX_LM_KILLTEST.md](R3_COMPLEX_LM_KILLTEST.md)), and sets pre-registered `100K`-parameter multi-seed decision gates that must pass before any scaling or new hardware work.

---

## 2. Mathematical Spine, Silicon Costs & Epistemic Boundaries

Every claim along this direction spans three strictly separate layers of evidence ([TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md)): **exact mathematical identities**, **simulated finite precision**, and **physical hardware**. They must never be conflated.

| Layer | Representation / Identity | Verified Repo Source | What Is Established | What Is *Not* Established |
|---|---|---|---|---|
| **Exact math (`PROVED_LEAN4`)** | $\mathrm{EML}(i\theta, 1) = e^{i\theta} - \mathrm{Log}(1) = e^{i\theta}$; universal covering `Lifted := sheet w \| flat z` with `emlR a (.sheet 0) = .sheet a.proj` and global `log_exp_global`, `log_mul_global` | [Basic.lean](../../lean/EML/Basic.lean#L10-L22), [EulerTrig.lean](../../lean/EML/EulerTrig.lean#L10-L87), [Covering.lean](../../lean/EML/Covering.lean#L37-L283), [CATEGORY_THEORY_AND_ALGEBRAS.md](../CATEGORY_THEORY_AND_ALGEBRAS.md#L515-L592) | Exact algebraic identities over $\mathbb{C}$ and its universal cover $\widetilde{\mathbb{C}^\times}$ (`0 sorry`, standard axioms). `668/675` (`98.96%`) non-global laws probe-true on the cover ([COVERING_LAWBOOK_LIFT.md](COVERING_LAWBOOK_LIFT.md), [E-007](../../ERRATA.md)). | Does **not** bound floating-point, fixed-point, or table-quantized rounding error, nor prove hardware efficiency. |
| **Signed real Log8 ($\theta \in \{0, \pi\}$)** | `Mode 0`: 7-bit log-magnitude `u` + 1-bit sign ($\mathbb{Z}/2\mathbb{Z}$ phase restriction, $\theta \in \{0,\pi\}$, multiplication = exponent add + sign XOR `a[7] ^ b[7]`) | [formats.py](../../experiments/r3_complex_log8/formats.py#L8-L16), [r3_1b_rows.sv](../../hardware/r3_complex_pe/r3_1b_rows.sv#L124-L125), [R1_DIRECT32_LOG8_V2_B2.md](R1_DIRECT32_LOG8_V2_B2.md), [LOG8_7B_GAPS_RESOLUTION.md](LOG8_7B_GAPS_RESOLUTION.md) | **Physical FPGA (`B=2` AWS F2)**, **post-route 45 nm ASIC (`R2` Shot 2 v2)**, **TT IHP 27a tapeout**, and **H100 7B/8B accuracy** (`Qwen2.5-7B` GSM8K `251/300` vs BF16 `250/300`). | Real-only (`2` phases); cannot represent continuous phase rotations without explicit Cartesian pairs or polar extensions. |
| **R3 Complex Log8 `(u8, θ8)` (`Sheet \| Flat`)** | `Mode 1`: 8-bit log-magnitude `u` + 8-bit phase $\theta$ ($1.4^\circ$ step, 16 bits/complex). Pure phase rotation/scaling stays on `Sheet` (`u` add, `θ` add mod $2\pi$); addition forces `Sheet → Flat` Cartesian accumulation and optional `Flat → Sheet` re-encoding. | [r3_1b_rows.sv](../../hardware/r3_complex_pe/r3_1b_rows.sv#L14-L226), [r3_1b_rows.sv](../../hardware/r3_complex_pe/r3_1b_rows.sv#L529-L678), [R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.md#L28-L44), [E-008](../../ERRATA.md) | **Post-route 45 nm Nangate45 (`0` DRC, `0` unannotated VCD pins, `200 MHz`)**: `row8_r3_q10_24b` (`3.652 pJ/CMAC`) beats `INT8×2 Booth` (`5.615 pJ`, `1.538×`) and ties `FP8×2 Q10` (`3.757 pJ`); `row8_r3_q14_32b` (`4.678 pJ`) ties `FP8×2 Q14` (`4.475 pJ`) and beats `BF16×2` (`8.076 pJ`, `1.726× + 2× BW`). Zero-mul `flat_to_sheet_reenc`: **`1,670 µm²`, `311.13 MHz`, `3.308 pJ/conv`**. | **No physical ASIC or FPGA run** for R3. Conversion overhead scales as `3.308 / K` pJ/MAC: negligible at long dots ($K=64 \Rightarrow +0.052\text{ pJ/MAC}$, `+1.1–1.4%`), **punitive at short recurrences/butterflies** ($K=2 \Rightarrow +1.654\text{ pJ/MAC}$, `+35–45%`, losing to `FP8×2`). Closed-loop RTL re-encoding added **`+0.00215` to `+0.00322` nats** in `R3-2`. |
| **Simulated wave-phase & split-step EML** | 1D harmonic spring chain (`wave_chain.py`), 4-lane Arty RTL phase advance (`wave_phase_eml.py`), hybrid nonlinear ring (`nonlinear_wave_eml.py`) | [wave_chain.py](../../experiments/wave_chain.py), [wave_phase_eml.py](../../experiments/wave_phase_eml.py), [wave_phase_eml_result.json](../../experiments/wave_phase_eml_result.json#L69-L119), [nonlinear_wave_eml.py](../../experiments/nonlinear_wave_eml.py) | **Simulated finite precision:** On 4-lane EML RTL (`64` modes, `steps=4096`), `wrapped_phase_exp` (`exp(i · rem(4096a, 2π))`, **1 EML gate/mode**) ran in `115` cycles with max error **`1.364e-7`** vs `repeated_square` (`85` gates, `3,379` cycles, **`1.119e-3`**) and unwrapped `scale_phase_exp` (`5` gates, `371` cycles, **`2.538e-4`**). | Proves **phase-wrapping precision & gate count** for analytical linear wave propagation only; **zero neural-network LM evidence** exists for wave-basis weights or damped-wave recurrence yet. |

**Key structural takeaway on `Sheet / Flat` conversion:** Any neural architecture that mixes multiplicative/rotational wave evolution (cheap on `Sheet`: two additions, zero multipliers) with additive injection or mixing (`z_new = r e^{i\omega} z + B x`, or dense linear summation $\sum_j W_{ij} x_j$) **must pay `Sheet → Flat` at every addition and `Flat → Sheet` before the next polar multiply/rotate**. When an operator does only 1–2 complex operations per state update before an addition, `flat_to_sheet_reenc` (`3.31 pJ/conv` + `+0.0022` to `+0.0032` nats quantization drift) can easily wipe out any multiplier-free `Sheet` arithmetic advantage.

---

## 3. Why This Is Not a Repeat of the Failed `R3-2` Complex-Linear LM

Per [START_HERE.md](../../START_HERE.md#L95), before proposing any new complex/wave LM experiment, we must state explicitly what failed in [R3_COMPLEX_LM_KILLTEST.md](R3_COMPLEX_LM_KILLTEST.md) (`STOP_COMPLEX_LM_PATH`) and what changes here.

### What `R3-2` actually tested and falsified
- `R3-2` replaced real dense Transformer linear projections with **static complex-linear matrices** $W = A + iB$ (`complex_eq_width` = `0.500×` real linear scalars = `884,736` scalars, `991,680 B` deployed; `complex_eq_params` = `1.000×` = `1,769,472` scalars, `1,912,832 B` deployed) across 3 paired seeds on `b3_corpus_ctx128.npz`.
- **Three decisive failures:**
  1. **No free `2×` compression (G2 & G4 FAIL):** `complex_eq_width` lost by **`+0.11785` nats** in BF16 (`2.04230` vs `1.92446`) on 3/3 seeds, and lost by **`+0.11689` nats** to equal-byte `Real Grouped INT4` (`1.097 MB`, `1.92519`).
  2. **No equal-parameter resource win:** `complex_eq_params` achieved slightly lower mean NLL (`1.90986 ± 0.01198` vs `1.92446 ± 0.09401`), proving complex structure is a viable inductive bias *at matched parameter count*, **not** a compression mechanism — it increased KV cache `1.33×` (`4,096` vs `3,072 B/tok`) and compute energy `2.19×`.
  3. **No dynamic-range format win (G3 FAIL):** Real trained activations spanned only `0.18–0.19` static / `0.78–0.80` dynamic decades with slightly positive `corr(log|X|, log|W|) = +0.10..+0.17`, so plain `INT8×2` tied `R3 Q14` within `0.0002` nats (`1.5%` `B=1` energy diff), and RTL `flat_to_sheet_reenc` added `+0.0022–0.0032` nats.

### What specifically changes in Wave Direction
Wave Direction **retires** the falsified static complex-matrix `0.5×` compression claim and tests three **different** mechanisms — decoupled from dedicated `R3 CLog8` silicon unless a real arithmetic advantage later appears:

1. **Direction A (Existing Inference Baseline):** Folding redundant `exp(W+) − exp(W−)` pairs in native `LogMuP_Sinh2` layers once at inference — pure deployment algebra, zero claim of training compression.
2. **Direction B (Shared Spectral Weight Generation vs Low-Rank):** Instead of tying real/imag blocks into $2\times 2$ complex rotations (`W = A + iB`), test whether generating weights from a shared oscillatory basis $W_{ij} = \sum_k A_{ik}\cos(\omega_k j + \phi_{ik})$ with **learned frequencies and channel ordering** beats **matched-byte unconstrained low-rank ($U V^T$)** and **matched-byte `Real Grouped INT4`** — and whether compiler cross-output CSE can share the carrier projections automatically.
3. **Direction C (Temporal Damped-Wave Recurrence):** Instead of complex static weights inside quadratic-KV self-attention, move phase dynamics into **time** via $z(t+1) = r e^{i\omega} z(t) + B x(t)$ (plus selective-attention hybrid), targeting **sequence memory ($O(1)$ per recurrent layer vs $O(T)$ KV cache) and long-range retrieval**, compared directly against **real-only damped recurrence** ($z(t+1) = r z(t) + B x(t)$) and standard attention!

---

## 4. Testable Directions

### Direction 1 — Existing Baseline: Inference Folding of Native `LogMuP_Sinh2` Pairs (`eml_chat.prepare`)

- **Mechanism (`experiments/eml_lm_scaling/models.py:L166-202`, `eml_chat.py:L12-41`):**
  - During training, `LogMuP_Sinh2` stores paired log-weights `(W+, W−)` of shape `(2, 2, dout//2, din//2)` and evaluates `w = weights.clamp(-10.0, 3.3)` and `w_eff = exp(w[0]) - exp(w[1])` on every forward pass (`models.py:L194-202`), which lowers to multiplier-free atomic `eml` gates in `compile_logmup_slice_to_pure_eml_dag` (`models.py:L379-398`).
  - At inference, `eml_chat.prepare(model)` (`eml_chat.py:L31-41`) freezes evaluation copies by replacing every `LogMuP_Sinh2` module with `FrozenProjection`, precomputing the folded buffer once:
    $$W_{\text{eff}} = \exp(\operatorname{clamp}(W^+, -10.0, 3.3)) - \exp(\operatorname{clamp}(W^-, -10.0, 3.3))$$
    and storing `effective` and `bias` as non-trainable buffers while retaining `2 sinh(eml_squash(x))` on the input side (`tests/test_eml_chat.py:L11-24` verifies exact `torch.equal` parity and idempotence).
- **Recorded Existing Evidence:**
  - **100M assistant scalar-folding probe (user-reported audit of `results_campaign3_100m_assistant`):** `100,000,064` FP32 scalars before folding vs **`50,141,824`** FP32 scalars after folding (including buffers, `1.994×` scalar reduction), with **identical logits** on `torch.arange(256).reshape(4, 64)`.
  - **Paired CPU wall-clock benchmark ([EML_CHAT.md](EML_CHAT.md#L27), [eml_chat.json](eml_chat.json#L146-L161)):** On the local 100M assistant checkpoint (`3` CPU threads, `4` alternating warmed pairs, prompt `"hi"`, `143` generated bytes), median decode latency dropped from `27.19 s` to **`7.94 s`** (**`3.42×`** speedup over our own unfolded CPU decoder; one-time `prepare()` took `0.16 s`, bit-identical output and confidence `0.9902`).
- **Strict Scope Boundary:**
  - **This is an inference-time algebraic folding baseline — NOT a training-size reduction and NOT an equal-byte quality win.** The `2×` scalar drop only removes the training-time `(W+, W−)` over-parameterization that `LogMuP_Sinh2` paid relative to a conventional dense matrix in the first place (note `RECURRENT_MEMORY.md:L28-34` already tested a single-parameter-per-connection full-width EML projection `(exp(w+z) - exp(w-z) - exp(-w+z) + exp(-w-z))/8` as an alternative without doubling weight storage).
  - Use the folded `LogMuP_Sinh2` scalar/byte count (`50.14M` for 100M, or `~0.5×` of unfolded `LogMuP_Sinh2` linear weights) as the **honest deployed-byte baseline** for native EML models in all downstream comparisons.

---

### Direction 2 — Spectral / Oscillatory Weight Generation & Compiler Cross-Output Factoring

- **Parameterization:**
  Generate an output-by-input weight matrix $W \in \mathbb{R}^{d_{\text{out}} \times d_{\text{in}}}$ from $K$ continuous frequency components:
  $$W_{ij} = \sum_{k=1}^{K} A_{ik} \cos(\omega_k j + \phi_{ik})$$
  (or equivalently in Cartesian carrier coordinates $u_{ik} = A_{ik}\cos\phi_{ik}$, $v_{ik} = -A_{ik}\sin\phi_{ik}$, avoiding trig at inference except in the carrier basis):
  $$y_i = \sum_{j=0}^{d_{\text{in}}-1} W_{ij} x_j = \sum_{k=1}^{K} \Bigl[ u_{ik} \underbrace{\sum_{j=0}^{d_{\text{in}}-1} \cos(\omega_k j)\, x_j}_{c_k(x)} + v_{ik} \underbrace{\sum_{j=0}^{d_{\text{in}}-1} \sin(\omega_k j)\, x_j}_{s_k(x)} \Bigr]$$
- **Automatic compiler factoring across outputs:**
  - In naive row-by-row lowering, evaluating $W_{ij} x_j$ repeats the cosine/sine carrier terms across all $d_{\text{out}}$ outputs ($O(d_{\text{out}} d_{\text{in}} K)$ ops).
  - After trig angle-sum expansion, the $2K$ carrier projections $c_k(x), s_k(x)$ depend **only** on $(\omega_k, x)$, reducing evaluation to $O(K (d_{\text{in}} + d_{\text{out}}))$ ops — identical in structure to rank-$2K$ factorization, but with the right factor constrained to $K$ frequencies $\omega_k$ instead of $2K d_{\text{in}}$ unconstrained parameters.
  - **Existing compiler infrastructure & exact gap:** `eml/math_ir.py:L428-460` (`PortGraphIR.lower`) and `eml/circuit.py:L25-75` already perform automatic cross-output DAG CSE (`_unique` hash-consing across all output ports), and `eml/compiler_pipeline.py:L249-336` (`compile_and_mine_suite`) optimizes all ports jointly before wavefront scheduling. **However:**
    1. `eml/verified_rewrites.py` currently audits only 4–8 flat `EML.Basic` rules and has **no trigonometric angle-sum / Euler factoring rules** to automatically discover $\cos(\omega_k j + \phi_{ik}) \mapsto \cos\phi_{ik}\cos(\omega_k j) - \sin\phi_{ik}\sin(\omega_k j)$ from an unfactored graph.
    2. `eml/math_ir.py:L497-500` lowers `COS`/`SIN` through large `i_compact_tree()` + `cosh_tree`/`sinh_tree` gadgets rather than `Sheet`-native `EML(iθ, 1)` ops.
    - Therefore, compiler auto-factoring should be verified as a **dedicated algebraic/compiler deliverable** (adding Lean-verified angle-sum / distributive factoring rules and confirming CSE recovers $O(K(d_{\text{in}} + d_{\text{out}}))$ shared nodes on joint multi-output graphs), separate from ML quality testing!
- **Existing Exploratory Diagnostic (Not Accuracy):**
  - A row-wise real FFT diagnostic across `73` folded projections of the trained 100M EML assistant retained:
    - **`~25.75%`** of squared weight energy in the **lowest quarter** of frequency bins (essentially flat/white: a uniform spectrum puts `25.0%` in any quarter!), and
    - **`~58.74%`** of squared weight energy in each row's **strongest quarter** of bins (indicating moderate per-row spectral sparsity, *not* universal low-pass smoothness).
  - **Why this diagnostic does not prove or disprove learnability:** Standard MLP/attention channels have **permutation symmetry** — there is no reason for arbitrary index $j$ and $j+1$ in a post-hoc dense weight matrix to be correlated, so a post-hoc low-frequency FFT naturally lands near `25%`.
- **What Must Be Tested (Learned Bases, Channel Ordering & Mandatory Low-Rank Control):**
  - **Learned frequencies & multi-basis variants:** Compare fixed Fourier grid vs learned continuous frequencies $\omega_k$ vs learned real-basis (DCT / Chebyshev / phase-shifted Gabor) — both shared $\omega_k$ across rows (rank-$2K$ structured) and grouped/block-shared $\omega_k$.
  - **Channel ordering:** Either learn a differentiable/periodic channel permutation (or spectral seriation ordering of input features) or **train end-to-end from scratch** with the wave parameterization so the optimizer self-organizes channels along the continuous coordinate $j$.
  - **Mandatory Low-Rank & INT4 Baselines:** Because a shared-frequency $K$-component wave layer computes a **strict subspace of rank-$2K$ matrices**, it has **fewer parameters** than unconstrained rank-$2K$ ($2K d_{\text{out}} + K$ vs $2K(d_{\text{out}} + d_{\text{in}})$) **at equal compute ($2K(d_{\text{in}} + d_{\text{out}})$ MACs)**. Therefore, the decisive comparison is:
    1. **Equal-parameter / equal-deployed-byte** comparison against unconstrained low-rank $U V^T$ (rank $r_{\text{eq}}$ matching total bytes) AND against `Real Grouped INT4` (`g32`) dense weights;
    2. **Equal-FLOP** comparison against unconstrained rank-$2K$ $U V^T$ (testing how much accuracy is lost by constraining the right basis to $\cos(\omega_k j), \sin(\omega_k j)$).
    - If unconstrained low-rank $U V^T$ beats or ties wave weights at matched deployed bytes *and* matched FLOPs, wave weight generation is **stopped**.

---

### Direction 3 — Damped Recurrent Wave States (`z(t+1) = r exp(iω) z(t) + B x(t)`) & Selective-Attention Hybrid

- **Dynamics:**
  Maintain a complex state vector $z(t) \in \mathbb{C}^{N}$ evolving under diagonal damped oscillation, projected to real outputs and passed through EML/real nonlinearities:
  $$z(t+1) = r \odot e^{i\omega} \odot z(t) + B x(t), \qquad y(t) = \operatorname{Re}(C z(t+1)) + D x(t)$$
  with stability enforced by construction via $r_m = \exp(-\exp(\nu_m)) \in (0, 1)$ (note $\exp(-\exp(\nu))$ is itself a 2-gate EML composition!) and continuous phase increment $\omega_m \in [-\pi, \pi)$ (or log-spaced bands covering timescales $1 \dots T_{\max}$).
- **Selective-Attention Hybrid:**
  Combine damped-wave recurrent layers (constant $O(N)$ state per layer, zero KV-cache growth with sequence length $T$) with **selective / sparse attention layers** (e.g., 1 attention layer per 3 wave layers, or sliding-window attention + wave state) to test whether wave recurrence captures smooth/periodic/medium-range context while selective attention handles exact symbolic lookup and scope inversion.
- **Prior Repo Lessons We Must Explicitly Confront:**
  - **Long-horizon numerical stability (`R3-0`):** In [R3_GENERALIZED_ARCHITECTURE.md](R3_GENERALIZED_ARCHITECTURE.md#L103-L160), a 32-mode complex LRU over $T=16,384$ steps exploded `0/32` modes in polar `R3 Sheet` (`0.69 dB` drift) vs `9/32` (`INT8×2`), `17/32` (`FP8×2`), and `5/32` (`BF16×2`) in Cartesian formats — demonstrating why polar magnitude/phase is attractive for *pure state evolution*. **Caveat ([E-008](../../ERRATA.md)):** `R3-0` did not charge per-step `Flat → Sheet` re-encoding on forced input injection $B x(t)$!
  - **Prior EML memory & retrieval failures ([ADAPTIVE_VERDICT.md](ADAPTIVE_VERDICT.md), [MEMORY_READER.md](MEMORY_READER.md), [PARALLEL_MEMORY.md](PARALLEL_MEMORY.md), [RECURRENT_MEMORY.md](RECURRENT_MEMORY.md)):**
    - `AdaptiveLM` solved 3- and 5-step synthetic symbolic chains (`50/50`) without even using its causal backbone, yet failed prose transfer (`1–5/50`) and counting (`0/50`).
    - `memory_reader.py` achieved `170–180/180` literal copying but **provably failed scope inversion** (`ignore A=3 ... accept A=8` vs `accept A=3 ... ignore A=8`).
    - `RECURRENT_MEMORY.md` solved 1-hop (`49–50/50`) but `0/100` full 2-/3-hop chains.
    - `LogMuP_PureEML_LM` uses a fixed $-\log(1+\text{lag})$ attention bias (`1/1,024` weight at lag `1,023`), crippling long-range retrieval ([LM_LEVERAGE.md](LM_LEVERAGE.md#L25-L27)).
  - Therefore, Direction 3 **must** be tested on BOTH real language modeling (`b3_corpus_ctx128.npz` + longer-context windows) AND **long-range retrieval with scope inversion and multi-hop bindings**, never synthetic 1-hop copying alone!
- **Full Cost Accounting (Every Real Hardware Cost Charged):**
  Every recurrence variant must explicitly account for and report:
  1. **Input injection cost:** $B x(t)$ matrix-vector product (real-to-complex projection, MACs + weight bytes).
  2. **State accumulation cost:** Complex state update $r e^{i\omega} z(t) + B x(t)$ — in Cartesian `Flat` arithmetic this is 4 real muls + 4 adds per mode (or 2 real muls if using normalized rotation + real scale); in polar `Sheet` arithmetic the rotation is 2 adds (`u + log r`, `θ + ω`), **but adding `B x(t)` requires `Sheet → Flat` followed by `Flat → Sheet` at EVERY timestep `t`!**
  3. **Phase quantization cost:** Effect of quantizing $\omega$ and $\arg(z)$ (e.g., `FP32` vs `16`-bit phase vs `R3` `8`-bit `1.4°` phase, where cumulative phase error over $T$ steps causes frequency detuning $\Delta\omega \cdot T$!).
  4. **`Sheet ↔ Flat` conversion cost:** Explicitly charge **`3.308 pJ/conv`** and **`+0.0022` to `+0.0032` nats** per RTL `flat_to_sheet_reenc` boundary (from `R3-1b`/`R3-2`) whenever a design claims polar `Sheet` state execution; conversely, if the recurrent state stays in Cartesian `FP16`/`BF16`/`FP8`/`INT8` or real-only decay, charge standard Cartesian ops with zero `Sheet` conversion!
  5. **Memory traffic & actual state/cache growth:** Measure exact bytes read/written per token:
     - Pure wave layer: $2 N \cdot b_{\text{state}}$ bytes read + $2 N \cdot b_{\text{state}}$ bytes written per token (constant in $T$).
     - Hybrid layer: exact sum of recurrent state bytes + remaining attention layers' KV-cache bytes ($2 L_{\text{attn}} d_{\text{kv}} T \cdot b_{\text{kv}}$), comparing total memory traffic vs full-attention KV cache across $T \in \{128, 512, 2048, 8192\}$.

### Direction 4 — Geometric Spinor Networks (`Cl(3,0)^+` / `Spin(3)` / Relativistic `Cl(1,3)` EML to Software & Chip)

- **Detailed Specification & Prototype Ledger:** [GEOMETRIC_SPINOR_NETWORKS.md](GEOMETRIC_SPINOR_NETWORKS.md) · [GEOMETRIC_SPINOR_NETWORKS.json](GEOMETRIC_SPINOR_NETWORKS.json) · [test_geometric_spinor_networks.py](../../tests/test_geometric_spinor_networks.py) (`10/10` passing, `$0` local CPU)
- **Certified Foundation (`CERTIFIED_ARB_256B`):**
  - Exact zero-sign-flip Pauli ↔ `Cl(3,0)^+` isomorphism $\psi = (a+ib, c+id)^T \leftrightarrow \Psi = a + b e_{12} + c e_{13} + d e_{23}$ (`iψ ↔ Ψ e12`, `σ_k ψ ↔ e_k Ψ e_3`, `Ψ e_3 ~Ψ = (<σ_x>, <σ_y>, <σ_z>)` to `< 2.52e-71`). Reproduces witness `(2/3, 0, 1/3, 2/3) → (4/9, 8/9, -1/9)` (`<= 6.09e-72`) in a combined 6-output EML circuit of **exact `985` unique gates** (`depth 55`).
  - Explicitly separates (1) one-sided spinor state $R\Psi$ ($2\pi$ sign flip, $4\pi$ return, relative-phase interference `4.0 → 0.0`) vs two-sided observable $R v \widetilde{R}$ ($2\pi$ and global-phase invariant), (2) abelian planar cover $\pi_1(\mathrm{SO}(2))=\mathbb{Z}$ vs non-abelian $\mathrm{Spin}(3)\cong\mathrm{SU}(2)$ ($\|R_x R_y - R_y R_x\|=1.0$), and (3) Euclidean Pauli (`Cl(3,0)^+`) vs relativistic 4-complex Dirac (`Cl(1,3)`: $\gamma^\mu, \gamma^5, P_{L,R}$, parity, Lorentz boosts preserving $\bar{\psi}\psi$ while changing $\psi^\dagger\psi$).
- **Software, Compiler & Chip Findings:**
  - **No free compute speedup from weight tying:** A `256×256` `QuaternionLinear` layer (`0.25×` params) still executes `1.0×` scalar MACs (`65,536`). Unchanged `R1`/`R2` requires host expansion (`1.0×` deployed bytes); realizing `0.25×` weight bytes needs new 4-way sign/permute fetch RTL whose `253.2 nJ` (45 nm SDF + analytic SRAM) merely ties unchanged `R2 W4-Log4-g32` (`254.5 nJ`). `quat_8mult` increases total-real EML gates (`1,083` vs `970`, `depth 101` vs `53`) and breaks Log8 encoding (rejected for Log8 chips; keep in ZK/R1CS). `R3 CLog8` Cayley–Dickson remains frozen at `$0` (ZD-only, `flat_to_sheet_reenc` overhead).
  - **Where it wins vs where it stops (`$0` 3-seed CPU):**
    - **STOP for generic text LM compression:** On `b3_corpus_ctx128.npz` (`100K` anchor), `0.25×` `QuaternionLinear` beats low-rank (`-0.12` nats), but dense `B0` overtakes it by step 600 (`+0.021` nats and widening), compounding `R3-2`'s `+0.118`-nat `0.5×` complex failure; equal-param widening inflates KV cache `1.93×` and FLOPs `~3.8×`.
    - **PURSUE (`$0` software) for true 3D non-abelian $\mathrm{Spin}(3)$ equivariance & rotor fusion:** On 3D kinematics with unseen OOD hemispheres, `QuaternionLinear + GELU` fails (`0.341` OOD MSE), whereas true equivariant `Spin3RotorComposeNet` (`16` params, `356×` smaller than dense) hits **`9.91e-12` OOD MSE (`cos = 1.0000`)**, collapses $L=4$ sequential EML sandwiches **`4.89×` in gates (`7,084 → 1,450`)**, and cuts `L=128` `R2 Log8` quantization drift **`21.0×`**.
- **Pre-Registered Next Steps (`$0`):** Run a 3-seed noisy 6-DoF IMU/rigid-body equivariance benchmark (`Gate G4-GEO`) + 1M converged byte-LM stop check (`Gate G4-LM`); defer any 4-way sign/permute Nangate45 SDF wrapper experiment (`Gate G4-CHIP`) until `Gate G4-GEO` passes.

---

## 5. Matched-Budget Experimental Plan (Starting at `100K`, Multi-Seed)

All Phase-1 experiments are **`$0` local CPU/GPU**, built directly on the repo's pinned, decontaminated byte-level corpus **`experiments/eml_lm_scaling/b3_corpus_ctx128.npz`** (`vocab=256`, `ctx=128`, `63`-byte cross-split decontamination; `frames_train` `58,222×129`, `frames_val` `3,885×129`, `frames_test` `5,274×129`; `frame_hash` verified) plus a **diagnostic long-range / scope-inversion retrieval split** (`ctx ∈ {128, 512}`, strictly held-out templates and reversed-scope pairs).

### 5.1 Rung 0 Architecture Anchor (`~100K` Parameters)
Reuse `Shape(width=60, hidden=164, layers=2, heads=4)` from `experiments/eml_lm_scaling/models.py:L32-41` (`100,064` total params, `84,704` non-embedding params), trained with **≥3 independent paired seeds** (`101, 202, 303`), identical token order, identical token budget (e.g., `1.0M–2.0M` bytes/seed), and per-family LR tuning strictly on `frames_val` (never on `frames_test`, following [LM_LEVERAGE.md](LM_LEVERAGE.md#L67-L72) and [GPU_GAPS_PREREGISTRATION.md](GPU_GAPS_PREREGISTRATION.md)).

### 5.2 Mandatory Matched-Budget Arms

| Arm ID | Family | Role in Study | Matched Budget Axis |
|---|---|---|---|
| **B0** | `StandardTransformerLM_MuP` (Dense Real, BF16/FP32) | Primary dense reference | `~100K` params (`~200 KB` BF16 deployed) |
| **B1** | Dense Real + `Real Grouped INT4 (g32)` post-quant | **Mandatory equal-byte compression bar** (the bar that defeated `R3-2`!) | `~55–65 KB` deployed bytes |
| **B2** | `LogMuP_PureEML_LM` (2-group `LogMuP_Sinh2`, folded via `eml_chat.prepare`) | Native grouped EML baseline | Report **both** training params (`2×` linear pairs) and folded deployed bytes |
| **B3** | Full-width 1-param native EML (`RECURRENT_MEMORY.md` readout/proj) | Native ungrouped EML baseline | `~100K` params |
| **B4** | **Matched Unconstrained Low-Rank ($U V^T$)** (2 variants: equal-byte & equal-FLOP) | **Mandatory control for Direction 2** (wave weights) | Equal deployed bytes & equal MACs to W1/W2 |
| **B5** | **Matched Real-Diagonal Damped Recurrence** ($z(t+1)=r z(t) + B x(t)$, $r \in (0,1)$) | **Mandatory control for Direction 3** (isolates complex phase $e^{i\omega}$ vs real decay $r$) | Equal state bytes, params & MACs to W3/W4 |
| **W1** | Wave-Basis Weights (Fixed Fourier / DCT, shared $\omega_k$) | Tests unlearned spectral weight compression | Equal deployed bytes to B1 & B4-byte |
| **W2** | Wave-Basis Weights (Learned $\omega_k$ + end-to-end channel ordering) | Main Direction 2 test | Equal deployed bytes to B1 & B4-byte; also matched to B4-flop |
| **W3** | Pure Damped-Wave Recurrence ($z(t+1)=r e^{i\omega} z(t)+B x(t)$, real readout + EML nonlin) | Main Direction 3 pure-recurrence test | Equal params & total deployed bytes to B0 & B5; constant $O(N)$ state |
| **W4** | Wave + Selective-Attention Hybrid (1 wave layer + 1 attn layer at `L=2`; 3:1 at `L=4`) | Main Direction 3 hybrid test (long-range + scope inversion) | Equal params to B0; `50%` (at `L=2`) or `75%` (at `L=4`) lower KV cache |

### 5.3 Strict Five-Axis Accounting Template (Required for Every Report)

No result table may collapse these five axes into a single number:

| Axis | Exact Quantities Required | Forbidden Conflations |
|---|---|---|
| **1. Training Parameters** | Total trainable scalars (`non-embedding` and `total`), noting paired `(W+, W−)` vs single-parameter encodings | Never call post-folding buffer size "training parameter count" |
| **2. Deployed Bytes** | Weights + frequencies + phases + per-row/group scales + buffers + embeddings + norms + **runtime state/KV bytes at $T=128, 512, 2048$** | Never compare 8-bit/4-bit wave weights against uncompressed BF16 dense weights without an equal-byte `INT4-g32` / low-rank control |
| **3. Operations / Token** | Real MACs, `exp`/`log`, `sin`/`cos`, **and explicit `Sheet ↔ Flat` conversion counts** (both naive and compiler-factored) | Never report `Sheet` rotation adds alone while omitting $B x(t)$ injection or `Flat → Sheet` re-encoding |
| **4. Task Loss & Retrieval** | Mean ± std & paired 95% bootstrap CI on untouched `frames_test` (nats/byte) + held-out long-range & scope-inversion accuracy (exact match, not 1-hop only) | Never report row-FFT energy retention or training loss as task accuracy |
| **5. Hardware Evidence Grade** | Separate tags: `PROVED_LEAN4` · `SIMULATED_FLOAT` · `SIMULATED_BITEXACT_FIXED` · `POST_ROUTE_45NM` · `PHYSICAL_SILICON` | Never extrapolate software PyTorch speed or zero-delay estimates to physical silicon claims |

---

## 6. Pre-Registered Decision Criteria (Before Scaling Past `100K`)

Scaling to `1M` / `10M` parameters, writing new RTL, or spending any GPU/AWS budget is **gated** on passing the applicable `100K` criteria across ≥3 paired seeds on untouched `frames_test` and held-out retrieval:

### Gate D2 (Spectral / Wave-Basis Weights: `W1`, `W2`)
- **PASS (proceed to `1M` + compiler Lean angle-sum factoring rules):**
  1. `W2` beats **matched-byte unconstrained low-rank (`B4-byte`)** by `≤ -0.015` nats/byte on `frames_test` (95% paired CI `< 0`, winning on 3/3 seeds), **AND**
  2. `W2` stays within `≤ +0.020` nats/byte of **equal-byte `Real Grouped INT4` (`B1`)** (or beats `B1` at strictly fewer deployed bytes / MACs), **AND**
  3. Factored operation count (including carrier projection $c_k, s_k$ and any trig/quantization overhead) is `≤ 1.0×` of the matched dense/low-rank baseline.
- **STOP (close wave-weight path at `$0`):**
  - `W2` fails to beat matched-byte low-rank `B4-byte` on 3/3 seeds, **OR** trails equal-byte `Real Grouped INT4` (`B1`) by `> +0.030` nats/byte (mirroring `R3-2`'s G4 failure).

### Gate D3 (Damped Recurrent Wave States & Hybrid: `W3`, `W4`)
- **PASS (proceed to `1M` + `ctx=512–2048` + finite-precision phase-quantization study):**
  1. **Oscillation beats real decay:** `W3` or `W4` beats matched real-diagonal recurrence (`B5`) on `frames_test` (`≤ -0.010` nats/byte, 3/3 seeds) **OR** beats `B5` by `≥ +10 pp` on held-out long-range / periodic / scope-inversion retrieval at equal state size, **AND**
  2. **Competitive with dense Transformer:** `W4` (hybrid) lands within `≤ +0.015` nats/byte of `B0` (`StandardTransformerLM_MuP`) on `frames_test` while cutting runtime KV/state bytes by **`≥ 40%`** at `ctx=512` and maintaining `≥ 90%` of `B0`'s held-out scope-inversion retrieval accuracy, **AND**
  3. **Finite-precision stability:** Quantizing state/phase (including realistic `Sheet ↔ Flat` re-encoding if polar hardware is proposed, or `FP8`/`INT8` Cartesian if standard hardware is used) degrades `frames_test` NLL by `≤ +0.010` nats/byte with **`0` unstable/diverging modes** over `T = 4,096` rollout steps.
- **CONDITIONAL (software-only hybrid, no custom wave silicon):**
  - `W4` passes (1) and (2) in standard Cartesian `BF16`/`FP8`/`INT8` arithmetic, but polar `Sheet` execution loses its advantage once `flat_to_sheet_reenc` (`3.31 pJ/conv` + `+0.0022–0.0032` nats) is charged. In that case, keep the architecture on standard/R2 real hardware and do **not** revive complex `R3` silicon.
- **STOP (close damped-wave LM path at `$0`):**
  - Neither `W3` nor `W4` beats real-diagonal recurrence `B5`, **OR** both lose `> +0.030` nats/byte to `B0` / collapse on scope-inversion retrieval.

---

## 7. Open Engineering & Compiler Prerequisites (If Any Gate Passes)

1. **Compiler (`eml/verified_rewrites.py`, `eml/math_ir.py`):** Add Lean-proved trigonometric angle-sum / carrier-sharing rewrite templates and `EML.Covering`-aware `Sheet | Flat` site tags so multi-output wave projections factor automatically into shared carrier DAG nodes without expanding through large `i_compact_tree()` gadgets.
2. **Phase-wrapping discipline:** Enforce exact `rem(ω·t, 2π)` wrapping (following `experiments/wave_phase_eml.py`, where wrapping cut 4-lane RTL complex error `1,860×` from `2.538e-4` to `1.364e-7`) for any long-horizon phase accumulation.
3. **Zero hardware hype before Gate D2/D3:** Until a `100K → 1M` software architecture clears Gate D2 or D3 against `Real Grouped INT4`, unconstrained low-rank, and real-diagonal recurrence, **no new wave-silicon RTL or cloud spend is justified**.
