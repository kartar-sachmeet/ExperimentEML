# Zero-Multiplier Log8 Transformers: From Lean 4 Proofs and Multi-Family Validation to 10 W Physical FPGA Silicon and Multi-Chip R2 ASIC Scaling

Sachmeet Singh Bhatia · Kartar AI Labs Pvt Ltd

*Preprint draft, 23 December 2026. Not peer reviewed. LaTeX version: [main.tex](main.tex). Number check: [verify_log8_paper_numbers.py](verify_log8_paper_numbers.py).*

## Abstract

Decoding with a large language model spends most of its energy moving weights and multiplying them. In a signed logarithmic number system, the product of two nonzero magnitudes becomes an integer addition followed by an eight-entry table lookup and a shift. We follow one such format, a one-byte signed logarithm with 1/8-octave steps (Log8), from formal mathematics to physical hardware. Every number carries the grade of evidence it actually has.

**Formal methods (`PROVED_LEAN4`).** The surrounding mathematics library compiles 167 Lean 4 modules with 5,262 user-facing declarations and zero axiom violations, including all 13 bilinear kernel identities. The Log8 processing element is verified by simulation against an independent integer reference, not by Lean.

**Model quality (CPU 24,576-Token Eval & `HELDOUT_REAL` 7B/8B).** We first scored 8,192 teacher-forced targets on each of DeepSeek-R1-Distill-Qwen-1.5B, SmolLM2-360M and Pythia-410m. Log8-Q14 projections had lower loss than INT8-Q14 on all three, by −0.05370, −0.04875 and −0.02374 nats/token. Moving attention into one-byte Log8 cost a DeepSeek pilot +0.50774 nats/token; centering post-RoPE keys and adding a second key byte (center8+k2) recovered most of that loss, leaving +0.019492 nats/token over BF16 on DeepSeek against +0.137449 for full INT8. In a pre-registered held-out GPU study on 96 disjoint documents (12,288 targets per model across Wiki, Code and GSM8K Math), zero-shot 1-byte `center8` (`k2 = 0%`, zero multipliers) beat matched `INT8-full` on both Llama-3.1-8B (+0.017718 vs +0.064821 nats/token, 3.66× smaller gap, −0.39 pp top-1 accuracy, 99.30% of BF16) and Qwen2.5-7B (+0.052741 vs +0.113295, 2.15×), while initial `k_proj`-only QAT returned Gate T1-2 `STOP` (0/12). In a follow-up on the identical frozen corpus, pure offline diagonal channel smoothing (`0` grad steps, `0` HW ops) cut Qwen2.5-7B 2.58× to +0.020471, and adding Cosine Rank-16 LoRA QAT pushed Qwen2.5-7B `qat-center8` (1-byte `k2 = 0%`) to **+0.003061** nats/token (`[-0.006572, +0.012744]`, +0.31% PPL, **37.0×** better than `INT8-full`), clearing the joint `m = 12` Holm bar at **+0.017386** (`p = 0.00040`, Gate T1-2 **`PASS`**); Llama-3.1-8B pure Cosine Rank-16 LoRA reached **+0.014970** (4.33× better than `INT8-full`, Holm upper +0.024245).

**Physical measurement & routed B=2 FPGA.** A decoder with no DSP blocks ran on an AWS F2 VU47P. It decoded a two-decision DeepSeek fixture correctly in 3/3 fresh-reload runs, with exact tokens 692 151649. The median launch-to-done time was 244.411 ms at an average of 10 W on the Vccint rail (4.68× slower than an RTX 4090 baseline). The routed B=1 image closes every user timing constraint with zero CDC and zero clock findings in our R1 logic; every remaining finding is in the vendor's encrypted shell. A dual-context B=2 variant (`direct32_log8_v2_b2`) achieves 1.9997× decisions/clock in system RTL (1.940× ATG) on identical weight beats and routed on VU47P at 545,066 total LUTs (41.81%) with 0 R1 DSPs, clean R1 core (+0.038 ns) and CDC (`r1_scope.critical_cdc = 0`). Both `SSI_SpreadLogic_high` (−0.027 ns, cut to −0.012 ns via post-route `phys_opt_design`) and `--place SSI_ExtraTimingOpt` (−0.027 ns, 0 logic levels, 3.584 ns pure route delay into unused `CL_ILA` trace BRAM) confirm that 73.26% BRAM congestion (while 748/960 URAM288s sit unused) is the sole AWS shell bottleneck before B=2 AFI packaging.

**Pre-layout, physical SRAM P&R and analytic models.** Synthesized pre-layout gate-VCD activity feeds a scenario model of a 64×4 R2 ASIC tile. Pipelining its vector drain cuts modeled idle leakage from 2.411222 to 0.325366 mJ/token (−86.51%). At batch 4 on HBM2, center8+k2 costs 18.0703 mJ/token (45.46% below BF16-input, 0.85% above INT8), while 1-byte `center8` (`k2 = 0%`, validated at 8B) drops to 17.3382 mJ/token (−3.23% below INT8, −47.67% below BF16). Physical OpenROAD P&R of the R2 64×4 tile with 16 synchronous `fakeram45_512x64` macros (64 KiB) on 1,240 × 1,240 µm (1.5376 mm²) closes with 0 DRC, 0 antenna, +3.7181 ns setup / +0.0541 ns hold at 10 ns (159.19 MHz extracted `Fmax`, 1 residual internal max-cap violation down from 28 pre-ECO), and 19.078 mJ/token under 45 nm low-power foundry SRAM leakage (+5.58% vs analytic proxy, −42.4% vs BF16), while raw un-sleeped `fakeram45` leakage (59.377 mJ/token) confirms low-leakage or sleep-gated foundry SRAM is mandatory. An analytic multi-chip model puts Llama 3 70B on eight chips at 27.45 tokens/s and 844.50 mJ/token (−45.29% vs BF16, −1.60% vs an INT8/FP8 proxy, at lower throughput). Sharded Q10 arithmetic is bit-exact on 18,432 real-weight outputs at TP = 2, 4 and 8.

**Official Tiny Tapeout shuttle CI & IHP 27a submission.** The 2×4 zero-multiplier (`0 $mul`) tile passed official Tiny Tapeout GitHub Actions hardening, gate-level simulation (`gl_test`) and foundry precheck on both IHP 27a (`tt_um_kartar_r1_log8`, `ihp-sg13cmos5l`, 50 MHz, +5.121 ns setup, +0.142 ns hold, 0 slew/cap/lint, 3,169 cells, 77.83% util, 0.460 mW, 10/10 KLayout SG13CMOS5L DRC) and SKY130 (`tt_um_r1_log8_reuse`, 25 MHz, +6.973 ns setup, +0.120 ns hold, 2,490 cells, 0.264 mW, 19/19 precheck). Tile space is assigned and the revision is submitted on Tiny Tapeout IHP 27a; fabrication and RP2040 bring-up await shuttle delivery.

**Negative results.** A graphics kill-test, a cutoff-PE kill-test, translinear analog, an inconclusive bug-finding study and six errata are reported alongside the results.

---

## 1 Introduction

### 1.1 The energy and bandwidth wall

In autoregressive decoding at small batch, every weight is read once per generated token. Reads from off-chip DRAM cost orders of magnitude more energy than an integer addition [horowitz2014]. Arithmetic still matters on chip, where a multiplier array occupies area, leaks and switches. There are two levers: send fewer bytes per weight, and make each product cheaper. One-byte formats take the first. Logarithmic formats take both, because multiplying two log-coded magnitudes reduces to adding their codes [mitchell1962; swartzlander1975].

Three practical difficulties follow:

1. **Accumulation.** The sum of products must return to linear form, so a log format needs an exponentiation table or approximation after the add. This is the origin of LNS conversion cost [lns; johnson2018].
2. **Dynamic range.** One byte holds about 16 octaves at 1/8-octave resolution. Activations with large shared components can waste that range.
3. **Verification.** A new number format must give the same bits in every implementation: Python mirror, C++ checker, RTL, FPGA image and ASIC netlist. Otherwise quality measured in one place does not transfer to another.

### 1.2 What this paper reports

We report one evidence chain across six layers:

1. Lean 4 proofs for the mathematics library and bilinear kernels.
2. A matched three-model CPU evaluation and a pre-registered held-out 7B/8B GPU validation.
3. A bit-exact RTL decoder, a routed and physically run AWS F2 B=1 image, and a routed dual-context B=2 image.
4. A pre-layout ASIC tile with a scenario system model, physical Nangate45 + synchronous SRAM macro P&R, and a multi-chip analytic model.
5. A 2×4 zero-multiplier tile hardened through official Tiny Tapeout shuttle CI on SKY130 and IHP 27a, with revision submitted on IHP 27a.

Negative results are part of the record.

### 1.3 Trust-boundary discipline

Following the repository's [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md), each result is tagged with exactly one grade (Table 1). We add three auxiliary grades, *Vendor Routed Report*, *RTL Simulation* and *Software Bit-Exact Check*. Without them those results would have to be filed under a stronger grade. No grade is inferred from a weaker one: an RTL simulation is not a board measurement, a pre-layout gate VCD is not a silicon measurement, and an analytic model is not a run.

**Table 1. Evidence grades used in this paper.**

| Grade | What is trusted | What is not claimed |
|---|---|---|
| **Physical Measurement** | AWS F2 `f2.6xlarge` board runs: status registers, token IDs, beat counters, host wall-clock times, and Vccint rail power from `fpga-describe-local-image -S 0 -H -M` | Board energy per token. Sustained decode. Any model other than the fixture. |
| **Vendor Routed Report** | Vivado 2025.2 post-route timing, utilization and DRC reports, and the repository's `direct32_signoff.py` audit | Silicon behavior beyond static timing |
| **`PROVED_LEAN4`** | Lean 4.19.0 kernel, pinned Mathlib, and only the axioms `{propext, Classical.choice, Quot.sound}` | Anything outside the stated theorem and its hypotheses. In particular, the Log8 PE is not Lean-proved. |
| **CPU 24,576-Token Eval** | Teacher-forced next-token NLL on 3 × 8,192 targets (64 documents × 128 targets per model), with a paired document bootstrap | Independent holdout. Multiplicity correction. Generation quality. Larger models. |
| **`HELDOUT_REAL`** | Pre-registered GPU evaluation on 96 disjoint documents (12,288 targets per model across Wiki, Code, GSM8K Math) on Llama-3.1-8B and Qwen2.5-7B, bit-exact CUDA verified 8/8 against C++ Q14/Q18 reference, `m = 12` Holm step-down | Generation quality. Parity with SmoothQuant/AWQ/FP8 (baseline is matched full-integer `INT8-full`). |
| **RTL Simulation** | Verilator, Icarus and cocotb runs, bit-exact against independent integer or C++ references | Timing, power or board behavior |
| **Synthesized Pre-Layout Gate VCD** | Yosys 0.62 / Nangate45 mapped netlists, OpenROAD zero-delay power on replayed activity | Placement, CTS, parasitics, glitches, SRAM macros, silicon |
| **Post-Route Extracted P&R (FakeRAM45)** | OpenROAD Nangate45 routed layout, SPEF parasitics, CTS, zero-delay gate VCD with 16 abstract `fakeram45_512x64` macros | Proprietary commercial foundry SRAM compiler. Multi-corner signoff. Silicon. |
| **Analytic Multi-Chip Model** | The `system_energy.py` and `r2_fabric/simulator.py` equations and their stated constants | Measured throughput, contention, switches, retries, thermal feasibility |
| **Software Bit-Exact Check** | Integer arithmetic on real checkpoint weights, compared bit for bit | Equivalence to the existing Q14 RTL |
| **Official Shuttle CI** | Official Tiny Tapeout GitHub Actions hardening, multi-corner STA, gate-level simulation (`gl_test`) and foundry KLayout/Magic precheck on `ihp-sg13cmos5l` and `sky130A` | Physical silicon fabrication and RP2040 board bring-up (pending shuttle delivery) |

---

## 2 Mathematical foundation and formal verification

### 2.1 The EML operator

The project began with the single binary operator [odrzywolek2026]

$$
\mathrm{eml}(a,b) = \exp(a) - \operatorname{Log}(b),
$$

which, together with the constant 1, generates the elementary functions. Its laws, branch-cut discipline (`Log(−1) = πi`, principal branch) and Gödel-indexed trees are the subject of the repository's earlier experiments. For hardware, the useful consequence is narrow. In log space, a product becomes a sum, and `exp`/`Log` become table lookups at the boundaries of a linear accumulation.

### 2.2 The Log8 Q14 processing element

The PE in [hardware/r1_local/pe.sv](../../hardware/r1_local/pe.sv) uses a signed logarithmic byte. Bit 7 is the sign and bits 6:0 are a magnitude code $m$. Code $m=0$ means zero. Otherwise

$$
v(s,m) = (-1)^{s}\, 2^{(1-m)/8}, \qquad m \in \{1,\dots,127\}.
$$

For an activation code $(s_x,m_x)$ and a weight code $(s_w,m_w)$, both nonzero, set $k = m_x + m_w - 2$. Then

$$
|v_x v_w| = 2^{-k/8} = 2^{-(k \bmod 8)/8}\cdot 2^{-\lfloor k/8 \rfloor},
$$

and the Q14 term emitted by the PE is

$$
t = (-1)^{s_x \oplus s_w}\,\big(C[k \bmod 8] \gg \lfloor k/8 \rfloor\big),
\quad C = [16384, 15024, 13777, 12634, 11585, 10624, 9742, 8933],
$$

where $C[j] = \operatorname{round}(2^{14}\cdot 2^{-j/8})$. The PE therefore has one 8-bit adder, an eight-entry coefficient table, a barrel shifter, a conditional negation and a signed 32-bit accumulator. It has **no multiplier**. Each term has magnitude at most $2^{14} = 16{,}384$. At the largest DeepSeek-1.5B depth, 8,960, the absolute sum is bounded by 146,800,640, well inside int32.

Activations and weight rows are encoded relative to their absolute-maximum peaks. The peaks (Q18 logs in the FPGA datapath) are applied once per output after the integer dot. Addition modulo $2^{32}$ is associative, so splitting a dot across lanes, cores, tiles or chips preserves every bit, provided each final sum is scaled and rounded exactly once. Sections 4–6 depend on this property.

### 2.3 What Lean 4 proves (`PROVED_LEAN4`)

- **Library audit.** All 167 modules imported by [lean/EML.lean](../../lean/EML.lean) compile. The compiled audit [lean/scripts/AxiomAudit.lean](../../lean/scripts/AxiomAudit.lean), also run in CI, counts **5,262 user-facing declarations** (4,793 theorems, 469 definitions) with **0 violations**. No declaration depends on `sorryAx`, on `native_decide` (`Lean.ofReduceBool`), or on any axiom outside `{propext, Classical.choice, Quot.sound}`. About 72% of the user-facing declarations are machine-generated EML rewrite identities. We report that share rather than presenting the total as hand-written mathematics.
- **Bilinear kernels.** [lean/EML/BilinearKernels.lean](../../lean/EML/BilinearKernels.lean) proves all **13/13** depth-1 bilinear multiplication schemes (commit `3954548`) over any commutative ring by clearing denominators and closing with `ring`. Together they use 197 products where the schoolbook methods use 335 (−41.19%). Examples include Clifford Cl(3,0) with 21 multiplies, the quaternion product with 8, Sym₄ matrix products with 44 and the 3×3×3 matrix product with 23. Most schemes are classical (Strassen-, Winograd- and Laderman-type) [strassen1969; winograd1980; laderman1976]. The contribution is proof and code generation, not new algorithms.

### 2.4 Formal boundaries

The Lean results do **not** cover the Log8 PE, the transformer datapaths, the FPGA image or the ASIC tile. Those are checked by RTL simulation against independent references (Sections 4–7). A Lean model of the Log8 PE and its associativity argument is open work (Section 8.6).

---

## 3 Multi-family LLM evaluation and attention co-design

Sections 3.1–3.6 are **CPU 24,576-Token Eval**. Section 3.7 is **`HELDOUT_REAL`**.

### 3.1 Protocol

Each checkpoint scores the same 48 WikiText test articles and 16 Python files. Every opening resets context and scores 128 next tokens, giving 8,192 targets per model and 24,576 in total. Parameters are rounded once to BF16 and computed in FP32. The reference row labeled "BF16" means BF16 parameters with FP32 computation. Both Q14 modes encode activations and weight rows with absolute-maximum scales. They compute signed integer dots with an AVX2 kernel that matches `pe.sv` ([r1_q14_kernel.cpp](../../experiments/eml_lm_scaling/r1_q14_kernel.cpp)).

Intervals come from 10,000 paired bootstrap draws of whole documents within each domain (NumPy seed 20261219). They are pointwise 95% percentile intervals with no multiplicity correction. The models are DeepSeek-R1-Distill-Qwen-1.5B (Qwen2 blocks, 197 projections) [deepseekr1; qwen2], SmolLM2-360M (Llama blocks, 225 projections) [smollm2] and Pythia-410m (GPT-NeoX, 97 projections) [pythia].

### 3.2 Projection-only fidelity

**Table 2. Projection arithmetic only. NLL in nats/token over 8,192 targets per model** ([R1_Q14_MULTI_MODEL.md](../research/R1_Q14_MULTI_MODEL.md)).

| Model | BF16 | INT8-Q14 | Log8-Q14 | Log8 − INT8 [95% CI] | Log8 − BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| DeepSeek-1.5B | 4.568220 | 4.622694 | 4.568994 | −0.05370 [−0.06920, −0.03745] | +0.00077 [−0.00684, +0.00844] |
| SmolLM2-360M | 2.933903 | 3.035197 | 2.986444 | −0.04875 [−0.05890, −0.03883] | +0.05254 [+0.04549, +0.05974] |
| Pythia-410m | 3.287741 | 3.322895 | 3.299153 | −0.02374 [−0.03157, −0.01627] | +0.01141 [+0.00648, +0.01628] |

Log8-Q14 beat INT8-Q14 on pooled loss for all three checkpoints. DeepSeek's near-match to BF16 did not repeat: SmolLM2 and Pythia show a measurable Log8 penalty. Pythia's Log8 advantage over INT8 came from WikiText. On Python the difference is +0.00168 [−0.01335, +0.01635], an interval that spans zero. INT8 scored more than twice as many targets per second on the CPU in all three runs. This study shows nothing about CPU speed in Log8's favor.

### 3.3 The attention cliff and its diagnosis

Projection fidelity did not predict full-block quality. In the four-opening DeepSeek pilot ([R1_FULL_BLOCK_LOG8.md](../research/R1_FULL_BLOCK_LOG8.md), 512 targets), moving attention into one-byte Log8 cost **+0.50774** [+0.32734, +0.68815] nats/token relative to the previous ladder rung. Pythia lost +0.87290 [+0.81219, +0.93361] at the same step.

The ablation located the loss in the encoding of post-RoPE keys in $QK^\top$:

- One extra Log8 byte for **Q** alone left +0.43467.
- One extra byte for **K** alone gave −0.00728 [−0.02171, +0.00716].
- Centering the keys with a single byte gave +0.02135.

**Interpretation, not separately measured.** Log coding has bounded *relative* error per component, about ±4.4% at half a 1/8-octave step. If post-RoPE keys share a large component across positions, that component carries a large absolute error into every score. Yet in exact arithmetic it cannot change the attention weights. For a fixed query $q$ and a fixed reference key $k_0$,

$$
\operatorname{softmax}_t\!\big(q\cdot k_t\big) = \operatorname{softmax}_t\!\big(q\cdot(k_t - k_0)\big),
$$

because $q\cdot k_0$ shifts every score by the same constant. Subtracting a reference key therefore costs nothing in exact arithmetic. It removes the shared component before quantization.

### 3.4 center8, k2 and center8+k2

Two corrections follow from the diagnosis ([R1_FULL_BLOCK_LOG8_64DOC.md](../research/R1_FULL_BLOCK_LOG8_64DOC.md)):

- **center8.** Retain the first post-RoPE Q20 key per sequence and KV head, $k_0$, and encode $k_t - k_0$ in one byte.
- **k2.** Encode the primary byte $\hat k = D(E(k))$. Then encode the residual $k - \hat k$ with its own peak and sum two separately drained QK dots: $q\cdot k \approx q\cdot \hat k + q\cdot D(E(k-\hat k))$.

**center8+k2** applies both. PV and all projections stay single-pass.

**Table 3. Full Log8 blocks at Q20 residuals. Δ NLL versus BF16 in nats/token over 8,192 targets per model, 95% CI.**

| Model | Log8-Q14 (proj. only) | center8 | k2 | center8+k2 | INT8-full |
|---|---:|---:|---:|---:|---:|
| DeepSeek | +0.000773 | +0.033999 | +0.021277 | **+0.019492** [+0.009066, +0.029474] | +0.137449 [+0.115313, +0.160092] |
| SmolLM2 | +0.052541 | +0.078783 | +0.076980 | **+0.076487** [+0.067482, +0.085581] | +0.136272 [+0.123608, +0.148421] |
| Pythia | +0.011414 | +0.057571 | +0.090078 | **+0.030920** [+0.022467, +0.039305] | +0.159764 [+0.145644, +0.173254] |

center8+k2 had the lowest Q20 NLL of the three fixes on every checkpoint. Its excess loss over BF16 is smaller than full INT8's by a factor of **7.05×** on DeepSeek, **1.78×** on SmolLM2 and **5.17×** on Pythia. With 8-bit residuals, the DeepSeek factor is **12.2×** (+0.011251 [+0.001069, +0.021009]).

**Correction to an internal summary.** The repository handoff describes this range as "2×–12×". The SmolLM2 ratio is 1.78×, so the measured range is **1.78×–12.2×**. The 12.2× point was selected on the same corpus it is evaluated on.

For SmolLM2 the combined fix is *worse* than projections alone (+0.076487 versus +0.052541). On all three checkpoints, the paired loss increase for center8+k2 was larger on Python than on WikiText.

### 3.5 Residual precision: the 25-bit signed Q10 register

Residual writes store a signed code for a Q20 integer $x$ with $b$ fractional bits:

$$
c = \left\lfloor \frac{x + 2^{19-b}}{2^{20-b}} \right\rfloor \quad (b<20),
\qquad
\text{width}_{\min} = 1 + \operatorname{bitlen}\!\big(\max(-\ell-1,\; h,\; 0)\big),
$$

where $[\ell,h]$ is the observed code range.

**Table 4. center8+k2 residual sweep. Δ versus Q20 in nats/token, with the measured minimum signed width.**

| Fraction bits | DeepSeek Δ | bits | SmolLM2 Δ | bits | Pythia Δ | bits |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | −0.008241 | 21 | −0.002931 | 23 | +0.004065 | 19 |
| 10 | −0.003504 | 23 | −0.007272 | 25 | −0.000952 | 21 |
| 12 | +0.001005 | 25 | −0.002383 | 27 | −0.000113 | 23 |
| 16 | +0.000997 | 29 | −0.004812 | 31 | −0.000218 | 27 |
| 20 | 0 | 33 | 0 | 35 | 0 | 31 |

A common **25-bit signed register with 10 fractional bits** can replay all three Q10 traces. The shared minimum widths for the combined traces at Q8/10/12/14/16/20 are 23/25/27/29/31/35 bits. Q8 is the narrowest DeepSeek point pass and needs 21 signed bits. The data show no monotone threshold. These extrema come from wide intermediates without simulated saturation. They bound the observed codes only.

### 3.6 The +0.02 nats/token boundary

Our pre-stated budget was +0.02 nats/token over BF16. **Only DeepSeek came in under it, and only by point estimate.** No tested configuration had a 95% upper endpoint below +0.02. The best upper endpoint was DeepSeek center8+k2@8 at +0.021009.

DeepSeek k2 moved from −0.00728 on the four pilot openings to +0.021277 on 64 documents. Pilot optimism of this size is a warning against selecting configurations on small samples. Equal quality to BF16 is **not established**.

### 3.7 Pre-registered held-out 7B/8B validation (`HELDOUT_REAL`)

To test whether full-block Log8 generalizes to 7B–8B checkpoints on fresh documents, we ran a pre-registered GPU study on NVIDIA H100 80GB HBM3 ([LOG8_7B_HELDOUT_RESULTS.md](../research/LOG8_7B_HELDOUT_RESULTS.md), Protocol v1.1 `f8622d0`, frozen manifest SHA-256 `9ace2507cc915574a13e09c942e0a23206ad69ceaa62b2a398406dbfb83b0c0d`). Each model scored 96 disjoint held-out documents (12,288 targets: 48 Wiki, 24 Code, 24 GSM8K Math) separated by within-split and cross-split 13-gram deduplication from a 128-document calibration split. Prior to evaluating any real checkpoint, the CUDA kernels passed an 8/8 bit-exact self-test against the C++ Q14/Q18 reference.

**Table 4b. Pre-registered held-out 7B/8B results (96 disjoint docs / 12,288 targets per model).**

| Model | Mode | NLL | PPL (vs BF16) | Top-1 Acc | Δ Acc | % BF16 | ΔNLL vs BF16 | Holm Upper (`m=12`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Llama-3.1-8B | `BF16` | 2.170554 | 8.7631 (+0.00%) | 55.79% | 0.00 pp | 100.00% | 0 | — |
| Llama-3.1-8B | `INT8-full` | 2.235374 | 9.3500 (+6.70%) | 54.61% | −1.17 pp | 97.90% | +0.064821 | — |
| Llama-3.1-8B | `center8` | 2.188272 | 8.9198 (+1.79%) | 55.40% | −0.39 pp | 99.30% | **+0.017718** | — |
| Llama-3.1-8B | `center8-k2@10` | 2.187625 | 8.9140 (+1.72%) | 55.51% | −0.28 pp | 99.50% | **+0.017071** | +0.025094 |
| Llama-3.1-8B | `qat-center8` | 2.190058 | 8.9357 (+1.97%) | 54.82% | −0.97 pp | 98.26% | +0.019504 | +0.036519 |
| Qwen2.5-7B | `BF16` | 2.128295 | 8.4005 (+0.00%) | 57.15% | 0.00 pp | 100.00% | 0 | — |
| Qwen2.5-7B | `INT8-full` | 2.241590 | 9.4083 (+12.00%) | 56.08% | −1.07 pp | 98.12% | +0.113295 | — |
| Qwen2.5-7B | `center8` | 2.181036 | 8.8555 (+5.42%) | 56.70% | −0.46 pp | 99.20% | +0.052741 | — |
| Qwen2.5-7B | `center8-k2@10` | 2.185223 | 8.8926 (+5.86%) | 56.88% | −0.27 pp | 99.53% | +0.056928 | +0.065538 |
| Qwen2.5-7B | `qat-center8` (`k_proj`, Run 1) | 2.156658 | 8.6422 (+2.88%) | 56.51% | −0.64 pp | 98.88% | +0.028363 | +0.043359 |
| Qwen2.5-7B | `smooth-only` (`alpha=0.5`, 0 steps, Run 2) | 2.148766 | 8.5743 (+2.07%) | 56.49% | — | — | +0.020471 | — |
| Qwen2.5-7B | **`Smooth + Cosine LoRA`** (`qat-center8`, Run 2) | **2.131356** | **8.4263 (+0.31%)** | 56.59% | — | — | **+0.003061** | **+0.017386 (PASS)** |
| Llama-3.1-8B | `smooth-only` (`alpha=0.5`, 0 steps, Run 2) | 2.192374 | 8.9565 (+2.21%) | 55.44% | — | — | +0.021820 | — |
| Llama-3.1-8B | **`Cosine LoRA`** (`alpha=0.0`, `qat-center8`, Run 2) | **2.185523** | **8.8953 (+1.51%)** | 55.20% | — | — | **+0.014970** | +0.024245 |

Three findings stand out:

1. **Zero-shot 1-byte Log8 beats matched `INT8-full` at 7B/8B.** On Llama-3.1-8B, zero-shot `center8` (`k2 = 0%`) lands at **+0.017718** `[+0.012806, +0.022764]` nats/token (**3.66×** smaller NLL gap than `INT8-full`, −0.39 pp top-1, 99.30% of BF16, and +0.001773 on GSM8K Math). Zero-shot `center8-k2@10` reaches **+0.017071** `[+0.011659, +0.022416]` (−0.28 pp, 99.50% of BF16). On Qwen2.5-7B, zero-shot `center8` is **2.15×** better than `INT8-full` (+0.052741 vs +0.113295), and initial `k_proj`-only QAT (`qat-center8`, 56 tensors) reached +0.028363 (3.99× better than `INT8-full`), with Run 1 Gate T1-2 returning `STOP` (0/12).
2. **Offline channel smoothing + Cosine Rank-16 LoRA clears Gate T1-2 (`PASS`, Run 2).** On the identical frozen corpus (`9ace2507...`), exact diagonal channel smoothing (`smooth-only`, 0 gradient steps, 0 hardware ops) cut Qwen2.5-7B 2.58× to **+0.020471** (`5.53×` better than `INT8-full`, Math +0.003528). Adding domain-shuffled Cosine Rank-16 LoRA QAT across all 7 projections pushed **Qwen2.5-7B `qat-center8`** (1-byte `center8`, `k2 = 0%`) to **+0.003061** `[-0.006572, +0.012744]` (+0.31% PPL, **37.0×** better than `INT8-full`), clearing the joint `m = 12` Holm step-down test at **+0.017386** (`p = 0.00040`, `Holm p = 0.00480` → **`PASS`**, `literal_decision: PASS`). On Llama-3.1-8B (fewer activation outliers; `smooth-only` was +0.021820), pure Cosine Rank-16 LoRA (`--smooth-alpha 0.0`) reached **+0.014970** `[+0.008732, +0.021297]` (**4.33×** better than `INT8-full`, Wiki +0.022805, Code +0.018072, Math −0.003804; joint Holm upper +0.024245). **Scope disclosure:** Run 2 is an exploratory follow-up on the same frozen held-out split after Run 1 returned `STOP`; on Qwen2.5-7B, calibration-split LoRA drove Math to −0.047244 while Wiki reached parity (+0.012230) and Code stayed +0.035030; and `INT8-full` is our matched full-integer-block symmetric baseline rather than SmoothQuant, AWQ or FP8.
3. **Eliminating `k2` flips the R2 `B=4` energy crossover.** Because 1-byte `center8` (`k2 = 0%`) matches `center8-k2@10` on Llama-3.1-8B within 0.000647 nats and passes Gate T1-2 on Qwen2.5-7B via `qat-center8`, modeled R2 `B=4` HBM2 energy drops from 18.0703 to **17.3382 mJ/token** (**−3.23% vs INT8**, **−47.67% vs BF16**; Table 8).

### 3.8 Head-to-head vs SmoothQuant-INT8, FP8-E4M3, fresh split and GSM8K (`HELDOUT_REAL`)

To test generalization beyond the frozen 96-document split and compare against standard 8-bit baselines, we evaluated `BF16`, `INT8-full`, `SmoothQuant-INT8` (exact same `alpha=0.5` offline diagonal channel smoothing, 0 grad steps), per-vector IEEE `FP8-E4M3`, zero-shot `Log8-center8`, `SmoothLog8` (`alpha=0.5`, 0 grad steps) and `Log8-LoRA` (1-byte `center8`, `k2 = 0%`, 0 multipliers) on both `heldout_96` and a brand-new strictly disjoint **48-document fresh split** (`fresh_untouched_48`, 6,144 targets: 24 WikiText-2 validation + 24 GSM8K test, 0% 13-gram overlap with all calibration and held-out documents, SHA-256 `506b7e1e7f03...`), plus **50 untouched 4-shot greedy GSM8K test problems** ([LOG8_7B_BASELINES_AND_FRESH_EVAL.md](../research/LOG8_7B_BASELINES_AND_FRESH_EVAL.md)):

- **Brand-new `fresh_untouched_48` (`Llama-3.1-8B`).** **`Log8-LoRA` (0 multipliers)** reached **+0.004738** `[-0.002306, +0.012181]` nats/token (`PPL 6.8092` vs un-tuned BF16 `6.7770`, +0.48%) — **2.84×** smaller NLL gap than `FP8-E4M3` (+0.013449 `[+0.006510, +0.020822]`), **10.47×** smaller than `INT8-full` (+0.049604) and **13.16×** smaller than `SmoothQuant-INT8` (+0.062361). *(Control caveat: compared against un-tuned `BF16`; until a matched `BF16+LoRA` control runs on fresh documents, part of `Log8-LoRA`'s gain may come from the extra calibration-split training.)* Even zero-shot `Log8-center8` beat `FP8-E4M3` on `heldout_96` (+0.017718 vs +0.018759) and tied `FP8-E4M3` on `fresh_untouched_48` (+0.013762 vs +0.013449) with 0 multipliers.
- **Brand-new `fresh_untouched_48` (`Qwen2.5-7B`).** **`Log8-LoRA` (0 multipliers)** reached **+0.003265** `[-0.010792, +0.016288]` (`PPL 6.3916` vs un-tuned BF16 `6.3707`, +0.33%, matching `heldout_96`'s +0.003061; same `BF16+LoRA` control caveat applies) — **25.1×** smaller gap than `SmoothQuant-INT8` (+0.081871) and **33.7×** smaller than `INT8-full` (+0.109977). Zero-grad `SmoothLog8` (+0.020225) beat `SmoothQuant-INT8` by **4.05×** on `fresh_untouched_48` and **4.11×** on `heldout_96` (+0.020471 vs +0.084247).
- **4-shot GSM8K generation (50 problems).** On `Llama-3.1-8B` (working head-to-head), `SmoothLog8` (0 grad steps, 0 multipliers) scored **34/50 (68.0%)**, tying `SmoothQuant-INT8` (34/50), matching `BF16` (33/50, 66.0%) and beating `FP8-E4M3` (27/50, 54.0%) by +14.0 pp; zero-shot `Log8-center8` scored **31/50 (62.0%)** and `Log8-LoRA` scored **30/50 (60.0%)**. On `Qwen2.5-7B`, Log8 solved **42/50–44/50 (84.0%–88.0%)** (`Log8-center8` 42/50, `SmoothLog8` 44/50, `Log8-LoRA` 43/50), while preservation relative to base `Qwen2.5-7B` is **untested** because the `BF16` reference on this harness was broken (7/50). **Mandatory disclosure:** on `Qwen2.5-7B`, uncentered `bfloat16` eager generation broke `BF16` (7/50), `SmoothQuant-INT8` (9/50) and naive uncentered `FP8-E4M3` (`PPL 53.4`, 0/50) on extreme attention-sink outliers; all head-to-head `Log8 vs FP8-E4M3` and GSM8K claims are therefore anchored strictly to the `Llama-3.1-8B` comparison.

---

## 4 Physical AWS F2 FPGA silicon

### 4.1 Direct32 Log8 v2 architecture (RTL Simulation)

Thirty-two independent AXI readers feed 16 HBM banks ([R1_DIRECT32_LOG8_V2.md](../research/R1_DIRECT32_LOG8_V2.md)). Three changes distinguish v2 from v1.

**F1, two columns per clock.** One FIFO pop reads a 68-bit activation pair and both 256-bit weight halves, so each bank consumes **64 Log8 weights per clock**. A pair core runs two copies of the original 32-lane core, each accumulating alternate terms through the unchanged `pe.sv`. The two partial dots are added before the single scale and round, so every bit is preserved. The 16 banks issue up to 1,024 products per clock.

**F2, streamed vectors.** The vector unit caches 1,536 signed Q18 logs.

- *RMSNorm* scans once for the peak and replays the cached logs through EXP.
- *RoPE* streams cosine and sine coefficients against the cached partner at index XOR 64.
- *SwiGLU→DOWN fusion* sends each rounded SwiGLU result through the LOG pipeline during single-row decode, so DOWN starts with all 8,960 logs resident.

**Table 5. Simulated system clocks for the two-decision fixture.**

| Bucket | v1 | v2 | Saved |
|---|---:|---:|---:|
| Bank states | 8,403,296 | 5,328,592 | 3,074,704 |
| Activation preload | 1,024,474 | 522,210 | 502,264 |
| RMSNorm incl. final | 10,694,007 | 539,828 | 10,154,179 |
| RoPE | 4,528,851 | 315,224 | 4,213,627 |
| SwiGLU | 2,509,696 | 2,509,920 | −224 |
| Other | 3,565,396 | 3,565,405 | −9 |
| **Total** | **30,725,720** | **12,781,179** | **17,944,541 (2.404×)** |

ATG clocks fell from 32,296,041 to 14,639,573 (2.206×). Physical weight beats stayed at 96,672,352, against 169,027,168 for the 14-bit Direct32 control. Both Verilator benches selected tokens **692 then 151649**. The system trace matched an independent integer reference on all 56 layer hashes and both full 151,936-logit hashes. ATG rejected injected ROM and weight faults.

**Combo 1 timing closure and clean-CDC reset guards.** The physical image reported below (commit `6c10387`) adds two registers to this datapath: a `PIPE=1` activation-encode stage in `hardware/r1_f2/log8/core.sv` and an `R1_SCRATCH_L2` final 64-bit output register after the 309-bank scratch mux. It also routes shell resets through shared-capture reset guards (`hardware/r1_f2/reset_candidate/`). A local replay matched the archived trace byte for byte at 13,465,465 system clocks (+684,286, +5.35%) and 15,322,210 ATG clocks (+682,637, +4.66%).

### 4.2 Routed implementation (Vendor Routed Report)

The Vivado 2025.2 checkpoint is `cl_mem_perf.2026_12_22-103717.post_route.dcp` (SHA-256 `8b353ac3a98036365cea82b1f3165072d27a42e37f261199c78bed069f1dd649`, recipes A1/B2/C0/H0). Its reports, also confirmed in the AWS AFI `timing_summary.rpt`, give:

- **Routing.** 643,598 / 643,598 nets routed with 0 errors.
- **Setup.** WNS **+0.042 ns**, TNS 0.000 ns, 0 of 864,607 endpoints failing.
- **Hold.** WHS **+0.010 ns**, THS 0.000 ns, 0 of 863,125 endpoints failing.
- **Pulse width.** WPWS 0.000 ns, 0 of 363,158 endpoints failing.
- **Per-domain worst setup.** `core_setup` (100 MHz) **+0.848 ns**, with the worst path touching R1 at **+1.264 ns**; `main_setup` (250 MHz) +0.042 ns; `hbm_setup` (450 MHz) +0.091 ns.
- **Resources.** The R1 inference shell (`CL_DRAM_HBM_DMA_AXI_MSTR`) uses **236,992 LUTs (18.18% of VU47P)**, 129,409 FFs, 638 RAMB36, 170 URAM288 and **0 DSPs**. `CL_HBM` uses 13,859 LUTs, 31,210 FFs, 4 RAMB36 and 0 DSPs. That leaves 81.82% of the device's LUTs unused.

The archived predecessor, Baseline 1 (`cl_mem_perf.2026_12_21-111440.post_route.dcp`, 21 December), routed with WNS +0.017 ns and WHS +0.004 ns over 641,169 nets and used 240,156 LUTs; Combo 1 uses 3,164 fewer.

### 4.3 Board runs (Physical Measurement)

The image is private AFI `afi-0cdbcc68eb52d40b3` / `agfi-0d3124de1dfde29ed`, run on 22 December 2026 on `f2.6xlarge` with prompt 151646 and `R1_HBM32=1 R1_DIRECT32=1 R1_LOG8=1 R1_LOG8_V2=1`.

**Table 6. Three fresh-reload board runs.** Every run returned status `0x2f` (`R1 PASS`), tokens `692 151649`, exactly 96,672,352 weight beats and zero protocol or timeout errors. Ports 0–15 delivered 3,107,636 beats each, ports 16–23 delivered 2,935,156 and ports 24–31 delivered 2,933,616.

| Run | HW cycles (100 MHz) | `upload_ms` | `verify_ms` | `launch_to_done_ms` |
|---:|---:|---:|---:|---:|
| 1 | 24,417,501 | 4,215.40 | 4,318.40 | **244.314** |
| 2 | 24,419,262 | 3,765.28 | 4,409.88 | **244.502** |
| 3 | 24,419,891 | 3,718.64 | 4,442.69 | **244.411** |

The median launch-to-done time of **244.411 ms** is about 122.2 ms per decision, or about 8.18 decisions/s:

- **46.52× faster** than our earlier 50 MHz F2 single-stream diagnostic (11,371 ms), which failed acceptance on a denied command;
- **4.68× slower** than the RTX 4090 baseline (52.277 ms) on the same fixture;
- **+2.70%** against Baseline 1 (237.985 ms median, 21 December), inside the pre-registered 244–246 ms expectation for the two added pipeline registers.

Vccint rail power averaged **10 W** (10 W last, 12 W maximum), read with `fpga-describe-local-image -S 0 -H -M`. Hardware took 24.42M cycles against 15.32M ideal-memory Combo 1 ATG cycles, a real-memory wait factor of 1.594×.

**We do not report joules per token.** The 10 W is one FPGA rail during a two-decision fixture, not board or wall power during sustained decoding.

### 4.4 Signoff disclosure

The strict [`direct32_signoff.py`](../../hardware/r1_cloud/direct32_signoff.py) audit cleared all four R1 design blockers:

- `overridden_dpo = 0`;
- 10,785/10,785 FIFO payload endpoints positive, worst **+0.504 ns**;
- `REQP-1773 = 0` (`wide = 618`);
- `log8_v2 = {pairs: 16, vectors: 1, R1_DSPs: 0}`, `physical = true`.

**`r1_scope` is clean:** `critical_cdc = 0` and `clock = {no_clock: 0, constant_clock: 0, unconstrained_internal_endpoints: 0}`.

**The script still returned `verdict = "FAIL"`**, solely on `aws_shell_scope`: `critical_cdc = 26`, `no_clock = 35`, `constant_clock = 0` and `unconstrained_internal_endpoints = 883`, overlapping 883 constant-clock exclusions. Of these, `fully_hidden_in_shell = {critical_cdc: 4, no_clock: 35, unconstrained_internal_endpoints: 779}`.

**From Baseline 1 to Combo 1.** Baseline 1 reported `critical_cdc = 34`: 26 shell findings plus 8 R1 `CDC-11` fanout warnings, where single-bit shell resets or steady-state `hbm_ready` fed two XPM synchronizers. The shared-capture reset guards cleared all eight, and the two pipeline registers raised 100 MHz core setup slack from +0.017 ns to **+0.848 ns**.

We publish the counter as reported. We do not publish a filtered "PASS".

The signoff history is part of the result:

- The December 18 drain build missed 100 MHz core setup by 1.864 ns.
- A uniform FIFO stress test found 340 negative paths on a diagnostic copy.
- A routed review found 362 ignored data delays over budget.
- Baseline 1 (21 December) closed with WNS +0.017 ns and WHS +0.004 ns and passed 3/3 board runs at a 237.985 ms median and 11 W Vccint, with 8 R1 `CDC-11` warnings.
- A clean-CDC route without the Combo 1 registers (22 December) reached `r1_scope.critical_cdc = 0` but missed 100 MHz setup (WNS −0.133 ns, 305 failing endpoints) and was stopped before packaging.

Board release stayed on hold until these were resolved ([R1_DIRECT32.md](../research/R1_DIRECT32.md)).

### 4.5 Weight sharing across contexts (RTL Simulation & Routed B=2)

A single-bank bench feeds two or four independent contexts from one DMA pair, one FIFO and one header decoder. At depth 1,536 (977 clocks) and depth 8,960 (5,079 clocks), B=1, B=2 and B=4 consume identical clocks and identical weight beats while dots rise from 32 to 64 and 128.

We wired the full dual-context system `direct32_log8_v2_b2` (OCL `0x4c384433`, two lockstep executors with isolated KV apertures, [R1_DIRECT32_LOG8_V2_B2.md](../research/R1_DIRECT32_LOG8_V2_B2.md)):

- **Sustained RTL simulation.** Two contexts decoded 2 tokens each in 13,467,348 clocks (vs 13,465,465 for B=1) on the same 96,672,352 weight beats, and 8 consecutive autoregressive steps each (16 decisions) in 54,722,873 clocks (vs 54,715,279 for B=1) on the same 386,689,408 beats — **1.9997×** decisions per clock at 1× weight traffic, matching B=1 bit for bit across all 28 layers and every 151,936-logit vector. Behind the shared-DDR F2 ATG memory model, B=2 achieved **1.940×** decisions per clock (15,792,775 clocks for 4 decisions vs 15,322,210 for 2).
- **VU47P routed builds, URAM288 timing closure (`ROUTED`), and physical `f2.6xlarge` 3/3 board runs (`PHYS`).** Initial Vivado 2025.2 routes of `direct32_log8_v2_b2` using duplicated 618-BRAM scratchpads (`1,477 / 2,016` = 73.26% RAMB36, 545,066 LUTs, 212 URAM, 0 R1 DSPs) passed every R1 gate (`core_setup +0.038 ns`, `payload +0.327 ns`, `WHS +0.006 ns`, `r1_scope.critical_cdc = 0`) but hit a −0.027 ns shell `clk_main_a0` ceiling (−0.012 ns after post-route `phys_opt_design`; `SSI_ExtraTimingOpt` confirmed 3.584 ns pure route delay into `CL_ILA` trace BRAM). **Migrating B=2 scratchpad storage to `R1_ULTRA_SCRATCH` (`78 + 78 = 156` URAM288s, commit `a131c9c`, 24 December 2026)** cut VU47P RAMB36 utilization **6.13×** from 1,477 (73.26%) down to **241 (11.95%)**, reduced LUTs to **535,278 (41.06%)** (383,656 FFs, 368 URAM = 38.33%, **0 R1 DSPs**), routed all **887,157 / 887,157** nets with 0 errors, and **closed global timing cleanly**: **`WNS = +0.038 ns`, `TNS = 0.000 ns` (0 of 971,123 failing)**, **`WHS = +0.006 ns`, `THS = 0.000 ns` (0 of 969,641 failing)**, **`WPWS = 0.000 ns` (0 of 438,412 failing)**, `core_setup +0.038 ns`, `payload +0.362 ns` (10,785/10,785 positive), `REQP-1773 = 0`, `r1_scope.critical_cdc = 0` and `r1_scope.clock = 0/0/0` (checkpoint SHA-256 `11bfaa8cedd12ef75f213d1230dc1cf932c4672861434f41c67161ea0c1fe46b`).
- **Physical `f2.6xlarge` B=2 board run (`agfi-047528b7765ee181a` / `afi-0ce7db6bc73b6413c`, Physical Measurement, 24 December 2026):** Across **3/3 fresh AFI clear-and-reload runs** (`R1_BATCH=2`), the board returned `R1 PASS`, status `0x2f`, exact Context 0 tokens `692 151649`, exact Context 1 tokens `92 609` (**4 total decisions**), exact `96,672,352` HBM2 weight beats across all 32 ports (identical to B=1), and 0 PCIe/DMA/AXI/timeout errors. Wall-clock `launch_to_done_ms` was 335.412, **335.676** (median, **33,507,980** HW cycles @ 100 MHz), and 335.938 ms — **`83.9 ms/decision`** (**`11.92 decisions/s`**), delivering a **`1.46×` (`1.456×`, −31.33% latency/decision)** physical throughput gain over B=1 Combo 1 (`122.2 ms/decision`, `8.18 decisions/s`) on 1× weight traffic and narrowing the per-decision gap against the BF16 RTX 4090 B=1 fixture (`26.139 ms/decision`) from **4.68× to 3.21×**, at **`9 W` average / `13 W` max Vccint** (one rail, not full board J/token). Total cycles scaled `1.372×` for 2× decisions because weight reads are shared 1× while KV-cache DDR0 traffic (`134,225,007` writes / `134,707,477` reads) and vector/attention phases scale with batch size. Global signoff verdict remains `FAIL` solely on `aws_shell_scope` (26 CDC, 35 `no_clock`, 883 unconstrained endpoints).

---

## 5 R2 log-native ASIC tile and pipelined drain

The R2 numbers in this section are **Synthesized Pre-Layout Gate VCD** (power and area) feeding an **Analytic Multi-Chip Model** scenario (energy per token). The quality pilot is a CPU evaluation with RTL-sampled arithmetic ([R2_SILICON_ARCHITECTURE.md](../research/R2_SILICON_ARCHITECTURE.md)).

### 5.1 Tile

Each tile instantiates 256 direct v1 PEs: 64 rows times 4 contexts. One selected SRAM bank supplies 64 weights per clock, shared across the four contexts. Every Q14 term is kept, without the v2 cutoff (Section 8.2). The v2 cluster uses 138 integrated clock gates (ICGs). Within the tile, each row gates its accumulator and capture clocks independently, and two more gates qualify the read/write counters.

The vector unit uses signed Q16 linear values, Q9 log2 values, a 48-bit reduction, one 512-entry log table and **one shared 9-bit-address exp2 ROM**. Natural-unit conversion uses $\log_2 e \approx 739/512$.

Scalar op 6 implements the Section 3.5 residual register directly. It returns the signed 25-bit code

$$
\mathrm{clamp}_{25}\big((a+b+32) \gg 6\big)
$$

and is applied on embeddings and on every residual write.

**Table 7. Matched mapped activity, v1 serial drain** (Nangate45, ideal 10 ns clock, zero-delay gate VCD, ICG on).

| Format | Area mm² | mW | pJ per length-16 dot | ICG saving |
|---|---:|---:|---:|---:|
| Log8 v1 | 0.245921 | 30.3279 | 29.9133 | 11.2771% |
| INT8 | 0.299921 | 34.7868 | 34.3112 | 10.0013% |
| BF16-input Q14 | 0.348541 | 46.2291 | 45.5971 | 7.6991% |

### 5.2 v1 serial drain: leakage dominates

In the v1 scenario (B=4, T=2,048, HBM2, 45 nm SRAM), k2 used 41.75% less energy than BF16-input Q14 but **3.26% more than INT8**. Center8 saved 4.24% against INT8. The serial vector drain serialized behind the tile, and the model charged **2.411222 mJ/token** to idle logic alone for k2.

### 5.3 v2 pipelined drain

Cluster v2 reads two adjacent rows from the saved quartet each clock while the next quartet accumulates. Each scaler applies the exp2 ROM through four-bit shift-add stages. The resulting modeled changes:

- **Idle leakage** for B=4 k2 falls from **2.411222 to 0.325366 mJ/token**, −2.085856 mJ/token or **−86.51%**. This figure combines overlap, faster scaling, new mapped cells and a different schedule. Overlap alone accounts for 0.081015 mJ/token of leakage.
- **Throughput** for k2 rises from 1.763 to **7.794 tokens/s (4.42×)**.

**Table 8. v2 energy (mJ/token, T=2,048, 45 nm SRAM). Percentages are savings relative to each control; negative means higher energy.**

| B | Memory | center8 | k2 | center8+k2 | INT8 | BF16-in Q14 | c8+k2 vs INT8 | c8+k2 vs BF16 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | HBM2 | 63.7138 | 64.4443 | 64.4459 | 65.6284 | 122.7610 | **+1.80** | **+47.50** |
| 1 | LPDDR5 | 96.9076 | 97.9560 | 97.9582 | 98.8216 | 189.0486 | +0.87 | +48.18 |
| 4 | HBM2 | 17.3382 | 18.0687 | **18.0703** | 17.9175 | 33.1306 | **−0.85** | **+45.46** |
| 4 | LPDDR5 | 26.1150 | 27.1634 | 27.1656 | 26.6937 | 50.6437 | −1.77 | +46.36 |
| 8 | HBM2 | 10.9490 | 11.6795 | 11.6810 | 11.5274 | 20.3703 | −1.33 | +42.66 |
| 32 | HBM2 | 6.1570 | 6.8875 | 6.8891 | 6.7348 | 10.8000 | −2.29 | +36.21 |

At B=1 the combined mode beats **both** INT8 and BF16-input Q14. At B=4 it is 45.46% below BF16 and **0.85% above INT8**, about 0.15 mJ/token. At larger batches the gap to INT8 widens. That gap comes from the second key byte: at B=4, k2 spends 0.481 mJ/token more than INT8 on DRAM alone. Single-byte center8 is below INT8 at every batch in Table 8. However, its quality is worse than center8+k2 on all three models (Table 3).

**Table 9. v2 integrated tile plus two lanes (138 ICGs, Nangate45).**

| Cluster | Area mm² | Issue mW | Overlap mW | Issue leakage mW |
|---|---:|---:|---:|---:|
| Log8 v1 PE | 0.267190 | 35.5850 | 38.2605 | 5.7347 |
| INT8 | 0.320741 | 42.9437 | 45.5308 | 7.0415 |
| BF16-input Q14 | 0.369537 | 54.8783 | 57.6389 | 8.5740 |

Yosys `check -assert` rejected inferred multiplier and MACC cells in the Log8 cluster and scalar unit. All numbers are pre-layout and zero-delay. The small gap to INT8 may change with routed clocks, glitches, real SRAM macros or different activity.

### 5.4 RTL-matched quality pilot

The [Python mirror](../../hardware/r2_tile/quality.py) reproduces the v2 datapath arithmetic: centering, two-pass k2 with separate scales, the Q9 exp2 ROM and 25-bit Q10 residuals. It ran on four DeepSeek openings: 512 next tokens through all 197 projections.

| Metric | Value |
|---|---|
| BF16-parameter FP32 reference | 4.891385 nats/token |
| center8+k2 mirror | 4.896742 nats/token, **Δ = +0.005357** |
| Correct predictions | 144 (mirror) vs 143 (reference); 456 matching |
| Per-opening Δ | WikiText −0.004405, +0.025493; Python −0.070422, +0.070763 |
| Residual codes | −3,862,326 to 3,749,835; no clipping |

The point estimate is below +0.02, but **two of the four openings exceeded it**. Equal quality remains unresolved.

**RTL Simulation.** Icarus matched 4,096 expanded fixture dots per format, 6,734 scalar cycles and 1,056 synthetic centered QK passes. A second run reproduced the same scores and captured **28,672 real QK passes**: 28 layers × 4 openings × 128 keys × 2 passes, for head zero and the final query. Icarus matched every sampled scale, base and result transaction with zero overflow.

**Scope.** The decoder itself ran in software. These checks sample the arithmetic. They do not simulate an entire decoder in RTL.

### 5.5 Physical P&R with synchronous SRAM macros (Post-Route Extracted P&R)

To replace the analytic 45 nm SRAM proxy with post-layout physical evidence, we placed and routed the Log8 v2 64×4 tile (`FORMAT=0`, 256 PEs, 138 ICGs) together with two 32 KiB weight banks (16 open-source ORFS Nangate45 `fakeram45_512x64` macros, 64 KiB total) through OpenROAD with SPEF parasitic extraction and zero-delay post-route gate VCD replay ([R2_SRAM_PHYSICAL_PNR.md](../research/R2_SRAM_PHYSICAL_PNR.md)). An Icarus bit-exact replay matched all 4,608 retired 32-bit outputs (plus 768 depth-one outputs) against the combinational baseline and integer oracle.

- **Physical layout & timing (`route.spef`, TT 1.1 V 25 °C).** On a **1,240 × 1,240 µm** (`1.5376 mm²`) die, the routed design contains 191,195 components (17,184 FFs, 138 ICGs, 2,328 CTS buffers, **0 `$mul`/`$macc`**), 291,658.9 µm² logic+CTS and 276,823.0 µm² across the 16 SRAM macros (568,481.9 µm², 38% utilization). Detailed routing closed 3,771,791 µm of wire and 1,200,336 vias with **0 DRC**, **0 antenna**, **3,264 / 3,264** SRAM M3 pin access and 100% VDD/VSS connectivity. Extracted timing at 10 ns met setup at **+3.7181 ns** and hold at **+0.0541 ns** (**159.19 MHz** extracted `Fmax`, `period_min = 6.28 ns`), with **1** residual internal max-capacitance violation (`_162045_/ZN`, −3.04 fF, down from 28 pre-ECO after post-`global_route` `repair_design` + `repair_timing` + re-`global_route`; 0 slew, 0 fanout, 0 clock-tree violations).
- **SPEF + VCD power (`630,690` pins annotated, `0` unannotated).** Total tile power is **76.908 mW** in issue (`44.313 mW` logic+clock + `19.424 mW` macro dynamic + `13.172 mW` macro leakage) and **75.128 mW** in overlap (`44.818 mW` logic+clock + `17.135 mW` macro dynamic + `13.172 mW` macro leakage). Post-route logic+clock power (`44.313 mW`) is +24.5% above pre-layout synthesis (`35.585 mW`), reflecting real CTS buffers and routed wire capacitance.
- **Full-decoder sensitivity (`center8+k2`, B=4, T=2,048, HBM2, 100 MHz).** Scaling the routed tile to 1,564,672 bytes of SRAM (`6.909 mm²`, +6.91% vs the 6.462 mm² analytic proxy) gives **19.078 mJ/token** (+5.58% vs 18.070 mJ/token, **−42.4% vs BF16** 33.131 mJ/token) using 45 nm low-power foundry SRAM standby leakage (0.55 mW / 1.56 MB), or **19.008 mJ/token** (+5.19%, −42.6% vs BF16) using 40 nm backup SRAM leakage (0.009 mW). Leaving raw un-sleeped `fakeram45` Liberty leakage on all 382 equivalent macros (314.5 mW) raises energy to **59.377 mJ/token** (+228.59%), demonstrating why low-leakage or sleep-gated commercial foundry SRAM is mandatory. Multi-corner timing, foundry DRC/LVS, IR drop and EM remain open.

---

## 6 Multi-chip R2 fabric scaling to 70B and 671B

Everything here is an **Analytic Multi-Chip Model**, except Section 6.4, which is a **Software Bit-Exact Check**. There is no routed multi-chip system, no measured inference rate and no equal-quality result ([R2_MULTI_CHIP_FABRIC.md](../research/R2_MULTI_CHIP_FABRIC.md)).

### 6.1 Fabric and schedules

**On die.** A 2D mesh (4×4 up to 16×16) uses Garnet-style one router plus one link cycle per hop [garnet2009], 16 B/cycle and 0.06 pJ/bit/hop. Each tile holds 64 complete output rows for four contexts. **There are zero inter-tile partial sums.**

**Between dies**, four interfaces are modeled:

| Interface | Send rate | Startup | Energy | Basis |
|---|---:|---:|---:|---|
| UCIe | 500 GB/s | 2 ns | 0.5 pJ/bit | Short-reach comparison |
| NVLink4 | 450 GB/s | 1,500 ns | 3 pJ/bit | Assumed startup |
| NVLink5 | 900 GB/s | 1,500 ns | 3 pJ/bit | Assumed startup |
| InfiniBand NDR | 50 GB/s | 3,000 ns | 10 pJ/bit | Assumed startup |

Each path costs rounds × α + critical bytes / bandwidth. The model includes no contention, framing, switches or retries.

**Parallelism schedules** [megatron2019; gpipe2019; gshard2020; ringattention2023]:

- **Tensor parallel (TP).** O and DOWN each need a linear Q10 4N-byte AllReduce, implemented as a ring (2(P−1) rounds) or a binary tree (2⌈log₂P⌉ rounds).
- **Pipeline parallel (PP).** Log8 sends a 1-byte hidden vector plus a 4-byte peak, H+4 bytes against BF16's 2H. That is 49.95% less payload at H = 4,096.
- **Expert parallel (EP).** Pairwise All-to-All dispatch and return carry the same 1-byte vectors.
- **Context parallel (CP).** Ring KV circulation uses 1, 1.5 or 2 B/component for center8, center8+k2 and BF16.

### 6.2 Decode throughput

**Table 10. Aggregate tokens/s (NVLink4 ring, center8+k2, B=4, T=2,048, 64 tiles/die). A dash means insufficient HBM at 80 GB/die.**

| Model | 1 | 4 | 8 | 16 | 64 | Min chips |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek-R1-Distill-Qwen-1.5B | 82.47 | 152.85 | 170.90 | 176.96 | 106.16 | 1 |
| Llama 3 8B | 34.74 | 97.72 | 96.36 | 108.51 | 78.59 | 1 |
| Llama 3 70B | 6.00 | 18.25 | **27.45** | 26.57 | 24.07 | 1 |
| DeepSeek-V3 671B | — | — | — | 5.90 | 5.07 | **10** |

For 70B at eight chips, a binary tree gives 28.16 tokens/s. Doubling ring bandwidth at fixed startup gives 27.46, so bandwidth is not the binding constraint in this scenario.

For V3 at 16 chips, balanced EP gives 13.90 tokens/s, against 5.90 for TP and 2.98 for single-batch PP. Pure CP cannot hold the replicated weights.

### 6.3 Energy per token

**Table 11. mJ per decoded token across all chips** (8 chips; V3 at 64 chips so that BF16 fits).

| Model | Compute | SRAM | HBM | Mesh | Fabric | **center8+k2** | center8 | INT8/FP8 proxy | BF16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 1.5B | 20.82 | 1.74 | 18.98 | 0.093 | 0.116 | 41.75 | 37.16 | 40.75 | 62.95 |
| Llama 3 8B | 43.53 | 5.88 | 66.36 | 0.249 | 0.353 | 116.37 | 108.86 | 115.91 | 195.34 |
| Llama 3 70B | 223.00 | 49.31 | 569.18 | 1.243 | 1.762 | **844.50** | 823.65 | 858.19 | 1543.62 |
| DeepSeek-V3 | 4915.53 | 145.43 | 1590.57 | 17.98 | 50.92 | **6720.43** | 6570.84 | 7586.04 | 9566.04 |

The center8+k2 differences relative to the controls, computed from [R2_MULTI_CHIP_FABRIC.json](../research/R2_MULTI_CHIP_FABRIC.json):

| Model | vs INT8/FP8 proxy | vs BF16 |
|---|---:|---:|
| Llama 3 70B | **−1.60%** | **−45.29%** |
| DeepSeek-V3 671B | **−11.41%** | **−29.75%** |
| R1 1.5B | +2.45% | −33.68% |
| Llama 3 8B | +0.40% | −40.43% |

center8+k2 costs slightly more than INT8 on the two smaller models.

**Throughput comes at a cost the energy figures do not show.** At eight chips, 70B center8+k2 delivers 27.45 tokens/s, against 30.70 for INT8 and 29.20 for BF16. At 64 chips V3 delivers 5.07 against 5.10 for INT8 and 5.93 for BF16.

**Capacity.** V3 center8+k2 fits in a minimum of **10 chips** under TP. INT8 and center8 fit in **9** and BF16 needs **18**. The second key byte costs one chip of capacity against INT8.

FP8 is an INT8-layout proxy, because no FP8 tile trace exists. V3 caches expanded heads, not compressed MLA, which could change the capacity ranking [deepseekv3].

### 6.4 Bit-exact sharded Q10 verification (Software Bit-Exact Check)

The fabric's TP arithmetic truncates each unsigned Q14 magnitude by four bits to Q10. A term is then bounded by 1,024, and at depth 8,960 the absolute sum is bounded by 9,175,040. That fits signed 25 bits at every partial subset, so no shard ever rounds a partial sum.

The [verifier](../../hardware/r2_fabric/verify_sharded.py) applies this to real DeepSeek layer-14 Q, O and MLP-DOWN weights with four seeded inputs each (seed 20261222). All **18,432 outputs** at each of **TP = 2, 4 and 8** matched the unsharded result on every replica, with **zero differing bits** in sums, Log8 bytes and float32 peaks. The maximum absolute Q10 codes were 11,566, 14,645 and 21,947.

**Scope.** This establishes partition invariance for the *proposed* Q10 arithmetic. It does not establish numerical equivalence to the existing Q14 RTL. Q10 *products* also have no quality evaluation: the 64-document study tested Q10 *residuals* with Q14 products.

---

## 7 130 nm test chip and Tiny Tapeout shuttle submission

### 7.1 Local SKY130 P&R study (`tt_um_r1_log8_reuse`)

The wrapper holds **2 lanes × 4 resident weights** and uses the direct `pe.sv` Log8 path ([R1_CHIP_LOG8_REUSE.md](../research/R1_CHIP_LOG8_REUSE.md)).

**Synthesis.** Yosys mapped 914 cells and 109 flops in 7,981.4048 µm², 52.17% of an assumed 15,300 µm² core.

**Physical results:**

- Routed cells occupy 9,303 µm² (61% utilization) before 4,775 well and substrate ties, within the 161 × 111.52 µm outline.
- Detailed routing and post-fill antenna checks found zero violations.
- KLayout LVS matched.
- Expanded flat and hierarchical FEOL/BEOL DRC each reported **zero violations**.

**Table 12. Local SKY130 post-fill timing at 25 MHz (40 ns period).**

| Liberty corner | Setup slack ns | Hold slack ns |
|---|---:|---:|
| tt_025C_1v80 | +24.5670 | +0.4218 |
| ss_100C_1v60 | +12.5320 | +0.9283 |
| ff_n40C_1v95 | +29.2278 | +0.1551 |

**Energy.** A post-fill gate replay matched the host model on all 1,933 cycles. It gave 288.044423 µW, or **347.99367 pJ/dot**. That is +41.97% against the original Log8-only layout (245.11549 pJ), −7.46% against paired Log8 and −17.53% against paired INT8 (421.95216 pJ).

Reuse saved 22.59% of clocks (1,933 against 2,497) but **cost energy** against the Log8-only control.

### 7.2 Official shuttle CI & IHP 27a submission (Official Shuttle CI)

Both standalone shuttle packages passed pin-level verification (RTL Simulation: seed-730 micro-LLM with all 64 packed binary64 logits identical and greedy IDs 6, 4, 1, 2; DeepSeek `model.layers.0.self_attn.q_proj.weight` 8×128 slice over 2,084 clocks with **0 differing output bits**; 60-edge cocotb protocol test) and then passed **100% green** on official Tiny Tapeout GitHub Actions (`gds`, `gl_test`, `precheck`, `docs`, `test`, `viewer`) with **`0 $mul`** ([TT_IHP27A_SUBMISSION.md](../research/TT_IHP27A_SUBMISSION.md), [TT_SKY130_SUBMISSION.md](../research/TT_SKY130_SUBMISSION.md)):

**Table 13. Official Tiny Tapeout shuttle CI results (23 December 2026).**

| Field | Tiny Tapeout IHP 27a (`ttihp27a`, submitted) | Tiny Tapeout SKY 27a (`ttsky27a`, CI-verified) |
|---|---|---|
| Process / top module | `ihp-sg13cmos5l` / `tt_um_kartar_r1_log8` (`ef1e859`) | `sky130A` / `tt_um_r1_log8_reuse` (`5f6ad2f`) |
| Tile footprint / clock | 1×1 (202 × 155 µm) / **50 MHz (20 ns)** | 1×1 (161 × 111.52 µm) / **25 MHz (40 ns)** |
| Official `gds` CI run | `51332103349` (**PASS**) | `51289819399` (**PASS**) |
| Worst-corner setup / hold | **+5.121 ns** (67.2 MHz ceiling) / **+0.142 ns** | **+6.973 ns** / **+0.120 ns** |
| Slew / cap / lint / latches | **0 / 0 / 0 / 0** | 493 / 1 / 0 / 0 |
| Cells / area / util | 3,169 cells / 28,941.5 µm² core / **77.83%** | 2,490 cells / 16,493.3 µm² cell area |
| Post-layout power / multipliers | **0.460 mW** (0.57 µW leakage, ~217 GOPS/W) / **0 `$mul`** | **0.264 mW** (17.4 nW leakage) / **0 `$mul`** |
| Gate-level sim / precheck | `gl_test` PASS (50 MHz) / **10/10** KLayout SG13CMOS5L DRC | `gl_test` PASS (25 MHz) / **19/19** Magic+KLayout DRC/LVS |

On IHP `ihp-sg13cmos5l`, taller standard cells (3.78 µm; 48.99 µm² flip-flop) initially overflowed placement at 106.74% utilization; switching to `SYNTH_STRATEGY = "AREA 3"` and `PL_TARGET_DENSITY_PCT = 80` closed at 77.83% utilization with zero electrical violations and 50 MHz timing margin (doubling peak rate to 100 MOPS). Tile space has been assigned and the revision PR submitted on Tiny Tapeout IHP 27a (closing 8 March 2027).

**Pending.** Physical silicon fabrication, packaging and RP2040 demo-board bring-up remain pending shuttle completion and chip delivery.

---

## 8 Negative results, kill-tests, errata and limitations

### 8.1 Graphics renderer kill-test (stopped)

An EML Gaussian preview renderer on Vulkan FP32 was compared with an independent direct FP32 OpenGL shader on the same Radeon (NAVI14) across 380 frame pairs ([GRAPHICS_KILLTEST.md](../research/GRAPHICS_KILLTEST.md)). Direct had lower p95 latency in **every** trajectory. The best median paired ratio was 0.2194×, below parity.

At 1920×1080 with 4,096 primitives, direct took 699.314 and 824.464 ms against 34962.069 and 37040.486 ms for EML. At larger primitive counts EML's worst error rounded to 1.0. The renderer was stopped.

### 8.2 Log8 v2 cutoff PE kill-test (stopped)

A cutoff/octave-bucket PE was supposed to save 20–30% area and at least 25% energy against INT8 ([R1_ARRAY_V2_LOG_NATIVE.md](../research/R1_ARRAY_V2_LOG_NATIVE.md)). It saved only 7.168% area. It used **+1.653% more energy than INT8 on the real DeepSeek tile**, though −3.143% on uniform data. All four designs failed pre-layout timing at 5 ns, and cutoff 80 raised projection loss on all three checkpoints. The R2 tile keeps the v1 PE.

### 8.3 Other stopped or inconclusive lines

- **Translinear analog.** A direct one-cell-per-gate translinear implementation lost to digital on all four comparisons. Hardware spending is paused ([COMMERCIAL_PORTFOLIO.md](../../EML-based%20Products/COMMERCIAL_PORTFOLIO.md)).
- **Phase 0 bug-finding study.** The study returned **INSUFFICIENT_EVIDENCE**. Only 3 of 35 bug/fix pairs and 1 of 34 controls were admitted, against 10 and 5 required. We make **no** recall or false-positive claim.
- **Paired small chip.** On the paired SKY130 chip, Log8 used **+2.18%** more energy than INT8. A larger Nangate45 256-row array estimate reversed the ranking (89.37 against 96.58 pJ/dot). Rankings depend on scale and activity.

### 8.4 Errata

[ERRATA.md](../../ERRATA.md) keeps six public corrections:

- **E-001.** QSVT polynomial rounding exceeded 1.0.
- **E-002.** Surface-code hook-fault timing.
- **E-003.** so(3) product rank 9 against bracket rank 5.
- **E-004.** Point-probe certification does not prove universal identities.
- **E-005.** Constant overflow and DEM distance.
- **E-006.** "EML-4S 21.9% fewer forces" was a step-grid artifact.
- **E-007.** Covering lawbook lift (`COVERING_LAWBOOK_LIFT.md`) initially reported 671/675 from 10 fixed probes; adding 600 seeded probes confirmed 7 counterexamples (`668/675` = 98.96% probe-true; `EML.Covering` Lean theorems unaffected).

This paper adds two documentation corrections:

1. The "2×–12×" summary in Section 3.4 is really 1.78×–12.2×.
2. Some README text still says "11" bilinear kernels. The proof file and commit `3954548` cover 13.

### 8.5 Limitations

- **Corpus, statistics and baselines.** Run 2 cleared Gate T1-2 (`PASS`) on `Qwen2.5-7B|qat-center8` (+0.003061, Holm upper +0.017386) after Run 1 returned `STOP` (0/12), and Section 3.8 reports `fresh_untouched_48` (+0.003265 on Qwen2.5-7B; +0.004738 on Llama-3.1-8B, vs `FP8-E4M3` +0.013449) plus `Llama-3.1-8B` GSM8K generation (`SmoothLog8` 34/50 vs `FP8-E4M3` 27/50). Open disclosures: `Log8-LoRA` / `qat-center8` is compared against un-tuned `BF16` (until a matched `BF16+LoRA` control runs on fresh data, part of the gain may come from extra calibration-split training); on `Qwen2.5-7B`, uncentered `bfloat16` eager generation broke `BF16` (7/50) and naive `FP8-E4M3` (0/50), so Qwen GSM8K preservation is untested and `Log8 vs FP8` claims rest strictly on `Llama-3.1-8B`; and AWQ/W4A16 remains untested.
- **Pre-layout, FakeRAM45 and fabricated silicon.** While Section 5.5 adds post-route Nangate45 + 16 × `fakeram45_512x64` P&R with SPEF extraction, it is single-corner, omits commercial foundry SRAM compilation, leaves 1 residual internal max-cap pin after ECO (down from 28), and depends on low-leakage or sleep-gated foundry SRAM to avoid raw `fakeram45` leakage (59.377 mJ/token). Tiny Tapeout IHP 27a passed official shuttle CI and is submitted, but fabricated silicon has not yet returned for bench measurement.
- **The FPGA run is narrow.** The physical board run in Section 4.3 is a two-decision fixture at B=1 (4.68× slower than an RTX 4090, no board energy per token). Its R1 scope is clean, but the global signoff verdict remains FAIL on the vendor shell. B=2 URAM288 (`a131c9c`) closed global timing cleanly (`WNS +0.038 ns`, `WHS +0.006 ns`, `r1_scope.critical_cdc = 0`) and physical `f2.6xlarge` verification is now running.
- **Multi-chip results are analytic.** Collectives are ideal, FP8 is a proxy and Q10 products are untested for quality.
- **Novelty is unchecked.** We claim no novelty for key centering or residual key bytes until a literature check is complete. Related outlier and offset handling exists in LLM quantization [dettmers2022; xiao2023].

### 8.6 Open work and R3 outlook

1. Complete physical `f2.6xlarge` verification of the timing-closed B=2 URAM288 build (`WNS +0.038 ns`) and measure sustained multi-token decode and board power on F2.
2. Re-evaluate Qwen2.5-7B `FP8-E4M3` with SDPA/FlashAttention + per-channel smoothing and extend held-out comparisons to AWQ and 70B checkpoints.
3. Full-decoder RTL replay and multi-corner commercial foundry SRAM compilation for the R2 v2 datapath.
4. Physical RP2040 bench bring-up of the submitted Tiny Tapeout IHP 27a chip upon shuttle delivery.
5. **Generalized R3 (`Sheet | Flat`) complex silicon & formal covering:** `lean/EML/Covering.lean` (compiled, 0 `sorry`) formalizes two-sorted universal-covering EML semantics, and Milestone R3-1 ([R3_1_PE_PHYSICAL_PNR.md](../research/R3_1_PE_PHYSICAL_PNR.md)) routed a unified multiplier-free Complex/Real PE (`pe_r3_unified.sv`, factored `LogTrig33` + dual `Exp2_64`, **370.76 MHz**, 0 DRC, 0 `$mul`) in 45 nm Nangate45 at **1.487× smaller area** (2,080.92 vs 3,094.38 µm²) and **1.404× lower Complex-MAC energy** (3.6227 vs 5.0869 pJ) than a matched 4-multiplier `INT8×2` PE (marked `CONDITIONAL` against the pre-registered 2.0× gate due to the shared flip-flop/accumulator floor), with companion kill-tests confirming wins on 16k-step Complex SSMs, 2D FNO turbulence, −62 dB radar, Beer–Lambert volumetric rendering (8-bit R3 beating 16-bit FP16 2.17×) and thin-film wave optics while confirming `FP32` stays required for triangle rasterization ([R3_GENERALIZED_ARCHITECTURE.md](../research/R3_GENERALIZED_ARCHITECTURE.md), [R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md](../research/R3_GRAPHICS_WAVE_OPTICS_KILLTEST.md)). A Lean model of the Log8 PE and sharding remains open.

---

## 9 Reproducibility and artifact index

All commands run from the repository root. Pinned dependencies are listed in each source report.

**Table 14. Artifact index.**

| Claim | Report | Machine-readable | Code |
|---|---|---|---|
| Lean audit | [README §4](../../README.md) | CI `axiom-audit.json` | `lean/scripts/AxiomAudit.lean` |
| Bilinear 13/13 | — | — | `lean/EML/BilinearKernels.lean` |
| Projection fidelity | `R1_Q14_MULTI_MODEL.md` | `R1_Q14_{FULL,SMOLLM2,PYTHIA}.json` | `experiments/eml_lm_scaling/r1_q14_multi_model.py` |
| Full blocks | `R1_FULL_BLOCK_LOG8_64DOC.md` | `R1_FULL_BLOCK_LOG8_64DOC_{FULL,SMOLLM2,PYTHIA}.json` | `experiments/eml_lm_scaling/r1_full_block_log8.py` |
| 7B/8B held-out | `LOG8_7B_HELDOUT_RESULTS.md` | `LOG8_7B_HELDOUT_RESULTS.json` | `experiments/eml_lm_scaling/log8_7b_heldout.py` |
| FPGA v2 + board | `R1_DIRECT32_LOG8_V2.md` | `R1_DIRECT32_LOG8_V2.json` | `hardware/r1_f2/log8/`, `hardware/r1_cloud/` |
| FPGA B=2 route | `R1_DIRECT32_LOG8_V2_B2.md` | `R1_DIRECT32_LOG8_V2_B2_ROUTED_SIGNOFF.json` | `hardware/r1_system/dual.sv`, `hardware/r1_f2/log8/` |
| R2 tile v1/v2 | `R2_SILICON_ARCHITECTURE.md` | `R2_SILICON_ARCHITECTURE.json` (`v2` key) | `hardware/r2_tile/` |
| R2 SRAM P&R | `R2_SRAM_PHYSICAL_PNR.md` | `R2_SRAM_PHYSICAL_PNR.json` | `hardware/r2_tile/run_sram_pnr.sh` |
| Multi-chip | `R2_MULTI_CHIP_FABRIC.md` | `R2_MULTI_CHIP_FABRIC.json` | `hardware/r2_fabric/` |
| SKY130 / IHP 27a | `TT_IHP27A_SUBMISSION.md`, `TT_SKY130_SUBMISSION.md` | `TT_IHP27A_SUBMISSION.json`, `R1_CHIP_LOG8_REUSE.json` | `hardware/tt_r1_log8_reuse/`, `hardware/r1_chip/` |
| Graphics kill-test | `GRAPHICS_KILLTEST.md` | `experiments/graphics_results/*.json` | `experiments/benchmark_graphics_killtest.py` |

Reports are in `docs/research/` unless a path is given.

```bash
# Lean 4 audit (PROVED_LEAN4)
(cd lean && lake build EML && lake env lean --run scripts/AxiomAudit.lean)

# Projection fidelity (CPU eval); checkpoints pinned by revision in the report
python -m experiments.eml_lm_scaling.r1_q14_multi_model /tmp/smol --projections 225 \
    --progress /tmp/smol-progress.json --output /tmp/smol-report.json
python -m experiments.eml_lm_scaling.r1_q14_multi_model /tmp/pythia --projections 97 \
    --progress /tmp/pythia-progress.json --output /tmp/pythia-report.json

# Full-block validation (CPU eval)
.venv/bin/python -m experiments.eml_lm_scaling.r1_full_block_log8 \
    /tmp/r1-timing.DRR1XM/model FULL /tmp/R1_FULL_BLOCK_LOG8_64DOC_FULL.json --pairs 0 --validation

# Direct32 Log8 v2 (RTL simulation) and local overlay checks
src=hardware/r1_f2/log8
for mode in system atg; do
    R1_LOG8_V2=1 bash "$src/wide.sh" "$work/$mode" "$ports" "$constants" "$mode"
done
python -m pytest -q tests/test_r1_direct32{,_log8,_log8_v2,_signoff}.py

# R2 v2 tile, quality mirror and system model (pre-layout + analytic)
python -m hardware.r2_tile.fixture "$R2_FIXTURES" "$work"
bash hardware/r2_tile/flow.sh "$work" verify_v2
bash hardware/r2_tile/flow.sh "$work" measure_v2 c0 c1 c2 scalar
python -m hardware.r2_tile.quality /tmp/r1-timing.DRR1XM/model "$work"
bash hardware/r2_tile/flow.sh "$work" verify_nll
python -m hardware.r2_tile.system_energy --v2
python -m pytest -q tests/test_r2_tile.py

# Multi-chip fabric (analytic) and sharded Q10 check (software bit-exact)
python -m hardware.r2_fabric.verify_sharded /tmp/r1-timing.DRR1XM/model
python -m hardware.r2_fabric.report /tmp/r1-timing.DRR1XM/model
python -m pytest -q tests/test_r2_fabric.py

# SKY130 tile and Tiny Tapeout package
python3 -m pytest -qs tests/test_r1_chip_reuse.py tests/test_r1_chip_host.py tests/test_r1_chip_replay.py
CONTROLS=/tmp bash hardware/r1_chip/run_reuse_pnr.sh
python3 -m pytest -q tests/test_tt_submission.py
(cd hardware/tt_r1_log8_reuse && test/run_icarus.sh --verilator \
    && python3 host/run_tiny_llm.py && python3 host/verify_deepseek_slice.py)

# Numbers in this paper
python3 docs/paper/verify_log8_paper_numbers.py
```

The F2 board run requires the approved AFI and `hardware/r1_cloud/board.sh`. It incurs AWS charges and is **not** part of the offline reproduction. The acceptance criteria are status `0x2f`, tokens 692 151649, 96,672,352 beats and all 32 port counters.

---

## Related work

**Logarithmic number systems.** Mitchell approximated binary logarithms for multiplication [mitchell1962]. Swartzlander and Alexopoulos defined the sign/logarithm number system [swartzlander1975]. In deep learning, Miyashita et al. used log-quantized CNNs [miyashita2016]; Johnson's ELMA combined log multiplication with linear accumulation [johnson2018]; and LNS-Madam co-designed an LNS with a multiplicative update [lns]. Our PE is a small instance of the ELMA-style split: log-domain products, linear Q14 accumulation.

**Multiplier-free and low-bit networks.** AdderNet replaces the similarity function [addernet2020]. BitNet b1.58 uses ternary weights [bitnet2024]. We keep continuous log-coded weights.

**LLM quantization.** LLM.int8() and SmoothQuant document activation outliers and migrate them before quantization [dettmers2022; xiao2023]. Our key centering exploits softmax shift invariance after RoPE [su2021]. We make no novelty claim pending a dedicated literature check.

**Parallelism.** Megatron-LM tensor parallelism [megatron2019], GPipe pipelining [gpipe2019], GShard expert parallelism [gshard2020] and ring attention [ringattention2023] supply the schedules in Section 6.

**Energy.** Horowitz's per-operation energies [horowitz2014] and fine-grained DRAM [oconnor2017] motivate the byte-centric accounting.

**Tools.** Lean 4 [lean4] with Mathlib [mathlib2020]; OpenROAD [openroad2019]; Tiny Tapeout [tinytapeout].

## References

Full BibTeX entries are in [references.bib](references.bib). Keys: `horowitz2014`, `mitchell1962`, `swartzlander1975`, `johnson2018`, `lns`, `miyashita2016`, `addernet2020`, `bitnet2024`, `odrzywolek2026`, `strassen1969`, `winograd1980`, `laderman1976`, `deepseekr1`, `qwen2`, `smollm2`, `pythia`, `su2021`, `dettmers2022`, `xiao2023`, `megatron2019`, `gpipe2019`, `gshard2020`, `ringattention2023`, `deepseekv3`, `llama3`, `garnet2009`, `oconnor2017`, `lean4`, `mathlib2020`, `openroad2019`, `tinytapeout`.
