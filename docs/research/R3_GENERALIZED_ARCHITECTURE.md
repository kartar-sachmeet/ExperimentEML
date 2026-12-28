# Generalized R3 `Sheet | Flat` Zero-Multiplier Chip Architecture & Milestone R3-0 Kill-Test Report

**Date:** 24 December 2026
**Milestone:** `R3-0` (Bit-Exact Arithmetic Simulator, 5-Workload Kill-Test Suite & First-Principles Silicon Trade-Off Study)
**Overall Gate Verdict:** **`PASS_TO_R3_1_WITH_FACTORED_LOGTRIG_PE`** (`4 PASS`, `1 CONDITIONAL`, `0 STOP`)
**Artifacts & Reproducible Code:** [Machine-readable results](R3_GENERALIZED_ARCHITECTURE.json) · [Unified `R3Tile` arithmetic](../../experiments/r3_complex_log8/formats.py) · [5-workload benchmarks](../../experiments/r3_complex_log8/benchmarks.py) · [Nangate45 hardware model](../../experiments/r3_complex_log8/hardware_compare.py) · [Unit tests](../../tests/test_r3_complex_log8.py)
**Foundational Anchors:** [Lean covering core](../../lean/EML/Covering.lean) · [Python covering evaluator](../../eml/covering.py) · [Lawbook lift](COVERING_LAWBOOK_LIFT.md) · [R3 roadmap](R3_COMPLEX_LOG8_COVERING_MILESTONE.md) · [R2 post-route SRAM P&R](R2_SRAM_PHYSICAL_PNR.md) · [Graphics kill-test](GRAPHICS_KILLTEST.md)

---

## 1. Epistemic Provenance (`TRUST_BOUNDARY.md`)

Every claim and metric in this report carries an explicit epistemic tag separating machine-checked theorems, post-route physical layouts, bit-exact software simulations, and first-principles analytic projections:

| Epistemic Tag | Scope in This Study | Source of Truth |
|---|---|---|
| **`PROVED_LEAN4`** | Two-sorted `Sheet(u + iθ) \| Flat(z)` universal-covering algebra, cut-free `Sheet` multiplication/inversion/logarithm, and `evalR_proj_eq_eval` (`0` `sorry`) | [lean/EML/Covering.lean](../../lean/EML/Covering.lean) |
| **`MEASURED_POST_ROUTE_NANGATE45`** | `R2` `64×4` (`256` Real Log8 PEs + `16 × 4 KiB` SRAM macros) routed DEF + SPEF + gate-VCD power (`159.19 MHz`, `0` DRC, `0` `$mul`/`$macc`, `1.731 pJ/MAC` logic+clock) & `R1` single-PE cell areas (`698.78 µm²` Log8 vs `992.45 µm²` INT8) | [R2_SRAM_PHYSICAL_PNR.json](R2_SRAM_PHYSICAL_PNR.json) · [r1_local/asic.json](r1_local/asic.json) |
| **`SIMULATED_BITEXACT`** | Integer-accurate `R3Tile` unified `Mode 0 / Mode 1 / Mode 2` datapath vs `INT8×2`, `FP8-E4M3×2`, `BF16×2`, `FP32×2`, and `FP64` oracle across 5 workloads | [experiments/r3_complex_log8/](../../experiments/r3_complex_log8/) |
| **`ANALYTIC_PROJECTION_ANCHORED_TO_NANGATE45`** | Gate-level Nangate45 cell-area and pJ/op decomposition of the R3 Unified Complex PE (`Q10` and `Q14`), LUT vs 4-multiplier trade-off, and `128-Complex / 256-Real` R3 tile | [hardware_compare.py](../../experiments/r3_complex_log8/hardware_compare.py) |
| **`PUBLISHED_VENDOR_SPEC`** | Commercial 4 nm–5 nm CPU (`AVX-512` / `ARMv9 SVE2`) and GPU (`RTX 4090` / `H100`) architectural comparison (explicitly separated from 45 nm physical numbers) | Section 5 competitive matrix |

---

## 2. Executive Summary & Two Key Engineering Discoveries

Lifting $\mathbb{C}^\times$ onto its universal cover $\widetilde{\mathbb{C}^\times} \cong \mathbb{R}_{>0} \times \mathbb{R}$ (`Sheet(u + iθ)`) while keeping linear accumulation in the additive plane $\mathbb{C}$ (`Flat(z)`) turns **Real Log8 (`R1`/`R2`) into the $\mathbb{Z}/2\mathbb{Z}$ (`θ ∈ {0, π}`) special case of a single generalized zero-multiplier processor (`R3Tile`)**. Rather than building a narrow LLM-only or complex-only accelerator, one physical PE array executes **real LLM inference (`Mode 0`)**, **complex spectral/DSP/SSM compute (`Mode 1`)**, and **exact Polar RoPE, algebraic transcendentals, and underflow-free log-probability / Bayesian inference (`Mode 2`)** with **literally zero hardware multipliers (`0 $mul`)**.

Executing Milestone `R3-0` before writing RTL uncovered **two decisive findings**:

1. **Critical Silicon Discovery — Factored Log-Trig LUT vs Naive 2D LUT (Preventing an R3-1 Area Trap):**
   - Eliminating `4` real `8×8` multipliers (`4 × 651.97 = 2,607.86 µm²`) plus `2` cross-adders (`144.70 µm²`) removes **`2,752.57 µm²`** of multiplier logic per Complex PE in Nangate45.
   - **However**, placing a naive unfactored 2D joint `(frac4, octant_m)` ROM (`16 × 33 × 30b = 15,840 bits`) inside every PE costs **`~1,560.66 µm²/PE`**, inflating the `Q14` R3 Complex PE to **`2,960.35 µm²`** vs **`3,433.53 µm²`** for 4-multiplier Cartesian `INT8×2` — a mere **`1.16×`** saving that **would FAIL the `≥ 2.0×` R3-1 kill-test gate**.
   - Applying the `Sheet` logarithm law *inside* the Polar-to-Cartesian decoder:
     $$2^{-k/16}\cos\alpha = 2^{-(4k + \mathrm{atten}_{\cos}[m])/64}, \qquad 2^{-k/16}\sin\alpha = 2^{-(4k + \mathrm{atten}_{\sin}[m])/64} \quad (\alpha \in [0, \tfrac{\pi}{4}],\; m \in \{0..32\})$$
     factors the 2D table into **one `33 × 16b` (`528`-bit) Octant `LogTrig` ROM** + **two `11`-bit log-attenuation adders** + **two `64 × 11b/15b` 1D `2^{-f/64}` ROMs** (`1,936` total ROM bits in `Q10`; `2,448` bits in `Q14` — **`6.5×–8.2×` smaller**). Total Polar-to-Cartesian decoder cost drops to **`291.2 µm²` (`Q10`) / `327.0 µm²` (`Q14`)** (**`9.45×` smaller** than the eliminated 4-multiplier core), yielding a **`1,363.18 µm²` (`Q10`) Complex PE (`2.39×–2.52×` smaller and `2.34×` lower PE energy than `INT8×2`)** with only **`+0.0032%` (`Q14`) / `+0.0136%` (`Q10`)** GEMM L2 difference from the unfactored 2D ROM — and **both 1D `2^{-f/64}` ROMs run at 100% utilization as two independent Real Log8 lanes in Mode 0**.

2. **Honest Workload Boundaries Across All 5 Kill-Tests (Wins & Disclosed Losses):**
   - **Where `R3` wins decisively (`PASS` on 4/5 workloads):**
     - **Long-Horizon Complex SSM / LRU ($T = 16{,}384$):** `CLog8 (u8, θ8)` achieves **`1.60%`** long-horizon (`lag ≥ 2,048`) error (**`43.5×` lower than `INT8×2` `69.68%`**, **`1.98×` lower than `FP8-E4M3×2` `3.17%`**), while `Sheet` log-increment eigenvalue powering explodes **`0/32` modes** (`0.69 dB` drift) vs **`9/32` exploded in `INT8×2`**, **`17/32` in `FP8-E4M3×2`**, and **`5/32` in 32-bit `BF16×2`**.
     - **2D FFT / FNO Turbulence Convolution (`5.21`-decade spectrum):** `CLog8` beats **both** `INT8×2` and `FP8-E4M3×2` on spatial reconstruction (`1.32%` vs `1.89%` and `2.53%`) and wins by **`11.2×` over `INT8×2`** (which wipes out `100%` of `|k| ≥ 8` modes) and **`1.87×` over `FP8-E4M3×2`** on fine-scale vorticity/gradient fields.
     - **64-Element Phased-Array RF / Ultrasound Beamforming (`-62 dB` target in `0 dB` clutter):** `CLog8` detects the `-62 dB` target cleanly at **`1.70%` error (`36.63 dB` post-beam SINR, matching `BF16×2` `36.60 dB` and beating `FP8-E4M3×2` by `2.13×` with `4.4 dB` lower clutter sidelobes)**, whereas **`INT8×2` misses the target completely (`100%` error, blind below `-42 dB`)**.
     - **Log-Domain Bayesian / HMM Forward & Viterbi ($T = 2{,}048$, $P \approx 10^{-2072.5}$):** Unscaled `FP16`, `BF16`, `FP32`, and `FP64` all underflow to zero at steps **`7`, `38`, `42`, and `326`**; division-rescaled `INT8` still crashes at step **`78`** on rare tail emissions. `R3` Mode 2 (`0` muls, `0` divs) survives all `2,048` steps with **`100.0%` MAP filtering agreement**, **`99.85%` Viterbi agreement**, and **`0.032%` log-likelihood error (`8.31×` more accurate than division-rescaled `FP8-E4M3`)**.
   - **Where `R3` is `CONDITIONAL` or loses (disclosed prominently):**
     - **Static Outlier-Dominated LLM `QK^T` (`Workload 4B`, `CONDITIONAL`):** While `R3` Mode 2 Polar RoPE eliminates `100%` of RoPE multipliers with **`0.00%` norm drift** over `16,384` streaming steps (where `FP8` and `BF16` explode to `Inf` / `6.2×10¹¹`) and beats `FP8-E4M3×2` by **`1.54×`** on static `p = 16,384` `QK^T` scores (`1.83%` vs `2.83%`, `100%` top-1 agreement), **linear `INT8×2` achieves `3.46×` lower static `QK^T` score L2 (`0.53%` vs `1.83%`)** when `25×` outlier channels dominate top-octave dot-product variance. Similarly, on `0 dB` top-octave radar clutter bins alone, `INT8×2` has `3.03×` lower clutter L2 (`0.65%` vs `1.98%`). Keep `R2`'s selectable `center8+k2` real-Log8 flow for LLM KV-caches and add the zero-multiplier **Polar RoPE unit** upstream rather than widening real LLM weights to complex `CLog8`.
     - **Compact 12-bit `CLog8-12b (u7, θ5)`:** Viable for coarse SSM/FNO weight compression (`6.66%`–`7.94%` L2 at `1.5 B/complex`), **STOP** for LLM attention KV (`KL = 6.34`, `75%` top-1) and low-sidelobe radar (`-29.7 dB` sidelobes vs `-39.9 dB` for `θ8`).

---

## 3. Unified Generalized R3 `Sheet | Flat` Microarchitecture & ISA

### 3.1 One Shared Zero-Multiplier Datapath Across Three Modes

```mermaid
flowchart LR
    subgraph Inputs["16-bit Dual-Mode Operands (A, W)"]
        IN["Mode 0: 2x Real Log8 (x0,w0 | x1,w1)\nMode 1: 1x CLog8 (u8, theta8) or (u7, theta5<<3)\nMode 2: Polar RoPE / Sheet (u, theta, K) / Log-Prob"]
    end

    subgraph SheetStage["Sheet Stage (Multiplicative Covering C~*, 0 Multipliers)"]
        UADD["Dual 9b Integer Add/Sub\nk = (u_a - 1) + (u_w - 1) - k_min"]
        TADD["8b Modular Phase Add/Sub + Floor Carry\ntheta = (theta_a +/- theta_w + dtheta_rope) mod 256"]
        LTROM["Octant LogTrig ROM (33 x 16b = 528 bits)\natten_cos64[m], atten_sin64[m]\n(Clock-gated OFF in Mode 0 & Mode 2 HMM)"]
    end

    subgraph Boundary["Sheet -> Flat Decoder (0 Multipliers)"]
        LADD["Dual 11b Log-Atten Adders + Octant Swap\nk_re = 4k + atten_re, k_im = 4k + atten_im"]
        EXPROM["Dual 1D Exp2_64 ROMs (2 x 64 x 11b/15b)\n100% utilized in BOTH Mode 0 (2 lanes) & Mode 1 (Re/Im)"]
        SHIFT["Dual Barrel Right-Shifters + 2's-Comp Negators"]
    end

    subgraph FlatStage["Flat Stage (Additive Plane C)"]
        ACC["Dual Signed Accumulators (Q10 24b or Q14 32b)\nMode 0: (Acc_Lane0, Acc_Lane1)\nMode 1: (Acc_Re, Acc_Im)\nMode 2: Max-Shifted LSE Sum"]
        REENC["Row-Shared Flat -> Sheet Re-Encoder\nPriority-Encoder + 512x9b log2 LUT + Common-Factor Restore"]
    end

    IN --> UADD & TADD
    TADD --> LTROM
    UADD & LTROM --> LADD --> EXPROM --> SHIFT --> ACC --> REENC
```

### 3.2 Unified Mode & Instruction Summary (`128` Dual-Mode Complex PEs = `256` Real Log8 Lanes)

| Mode | Operand Encoding | Active Datapath per Dual-Mode PE | Throughput per `128-PE` Tile | Hardware Multipliers | Primary Workloads |
|---|---|---|---|---:|---|
| **Mode 0: Real `Log8`** | `2 × 8b` `(sign1, u7)` (`1/8`-oct, exact `R1`/`R2` compatibility) | Both 9b `u` adders + both 1D `Exp2` ROMs + both shifters + `(Acc_0, Acc_1)`; `LogTrig33` clock-gated OFF | **`256` Real MACs/cycle** (`40.75 GMAC/s` @ `159.19 MHz`) | **`0`** | LLM linear projections (`Qwen2.5`, `Llama-3`, `DeepSeek`), real CNN/MLP |
| **Mode 1: Complex `CLog8`** | `16b` `(u8, θ8)` (`1/16`-oct fine or `1/8`-oct wide) or `12b` `(u7, θ5<<3)` | `k = u_a + u_w - 2`, `θ = θ_a ± θ_w`, `LogTrig33` + dual `Exp2` + `(Acc_Re, Acc_Im)` + Common-Factor Max-Shift | **`128` Complex MACs/cycle** (`= 512` real-mul-eq + `256` real-add-eq/cycle) | **`0`** | Complex SSM/LRU, 2D/3D FFT & FNO PDEs, RF/radar/ultrasound/MRI beamforming |
| **Mode 2A: Polar RoPE & `Sheet` Unary** | `(u, θ, floor_K)` + 32b NCO `dθ` counter | `θ' = (θ + p·ω_m) mod 256` (`1` add); `inv=(-u,-Θ)`, `sqrt=(u>>1, Θ>>1)`, `rsqrt=(-(u>>1),-(Θ>>1))` | **`128` Rotary Pairs/cycle** (`256` real dims/cycle) | **`0`** | Long-context Transformer RoPE (`0%` norm drift), RMSNorm `rsqrt`, symbolic EML |
| **Mode 2B: Log-Prob / Bayesian LSE** | `Q9` signed `log2` state + `8b` `Log8` transition/emission | `cand = α + log_A` (`Sheet` add), row `max`, `2^{-dk}` via `Exp2` ROM (`θ=0`) -> `Flat` sum -> `int_log2_q9` (`Viterbi` = pure `max+add`) | **`256` Log-Transitions/cycle** (`0` rescaling dividers) | **`0`** | Long-horizon HMMs, particle filters, genomics profile-HMMs, CTC speech decoding |

### 3.3 Fixing the `law_63 / law_114 / law_115 / lawi_1172` Additive Cut Defect in Silicon

In [COVERING_LAWBOOK_LIFT.md](COVERING_LAWBOOK_LIFT.md), `668/675` (`98.96%`) non-global EML laws hold on every covering probe (corrected in [E-007](../../ERRATA.md)). The failures come from `Flat` values re-entering `Log`, as in the one-parameter difference-of-exponentials family $e^{w_1} - e^{w_2}$ where flat subtraction loses the common dominant sheet factor $w_{\mathrm{ref}} = u_{\max} + i(\theta_{\mathrm{ref}} + 2\pi K_{\mathrm{ref}})$ before re-entering `Log`. `R3Tile.sheet_sum_to_flat` and `flat_to_sheet_lse` pull out `(k_min, θ_ref, floor_ref)` across each vector reduction **before** querying the `Exp2` LUT:
$$\sum_j 2^{-k_j/\text{sub}} e^{i(\theta_j + 2\pi K_j)} = 2^{-k_{\min}/\text{sub}} e^{i(\theta_{\mathrm{ref}} + 2\pi K_{\mathrm{ref}})} \sum_j 2^{-(k_j - k_{\min})/\text{sub}} e^{i(\theta_j - \theta_{\mathrm{ref}})}$$
This simultaneously eliminates `Q10`/`Q14` intermediate underflow (verified down to $2^{-25}$ and $10^{-2072.5}$ in `tests/test_r3_complex_log8.py`) and preserves the exact unwinding floor $K_{\mathrm{ref}} \in \mathbb{Z}$.

---

## 4. Bit-Exact R3-0 Numerical Kill-Test Results (`SIMULATED_BITEXACT`)

All numbers below are emitted deterministically by `uv run --no-project --with numpy python3 -m experiments.r3_complex_log8.hardware_compare --out docs/research/R3_GENERALIZED_ARCHITECTURE.json` using the Factored Octant Log-Trig R3 datapath against an `FP64` (`complex128` / `float64`) oracle.

### 4.1 Workload 1: Long-Range Complex SSM / LRU Recurrence ($T = 16{,}384$, $M = 32$ modes) — **Verdict: `PASS`**

**Part 1A — Iterated Eigenvalue Powering $\lambda_m^t$ ($t = 1 \dots 16{,}384$, $|\lambda_m| \in [0.99551, 0.999955]$):**

| Format | Bits / Eigenvalue | Real Muls / Step | Modes Exploded (`/32`) | Terminal Amp Drift (`dB`) | Terminal Phase RMS (`rad`) | Full Trajectory Rel $L_2$ |
|---|---:|---:|---:|---:|---:|---:|
| **`R3 Sheet-NCO (du8, dθ16)`** | **`24`** | **`0`** | **`0 / 32`** | **`0.689 dB`** | **`0.1047`** | **`0.0549`** |
| **`R3 Sheet-LRU (du8, dθ8)`** | **`16`** | **`0`** | **`0 / 32`** | **`0.686 dB`** | `1.7081` *(8b freq dephases >1k steps)* | `1.3441` |
| `R3 Sheet-LRU-12b (du7, dθ5)` | `12` | `0` | `0 / 32` | `1.640 dB` | `1.7081` | `1.4234` |
| `CLog8 Naive Raw-Lambda (u8, θ8)` *(disclosed trap)* | `16` | `0` | `0 / 32` | `137.31 dB` *(snaps $\|\lambda\|\to 1$)* | `1.7081` | `2.1768` |
| `Cartesian INT8×2` *(step-quantized)* | `16` | `4` | `0 / 32` | `137.35 dB` *(collapses/clips)* | `1.9422` | `2.0575` |
| `Cartesian INT8×2` *(eigenvalue-only)* | `16` | `4` | **`9 / 32` EXPLODED** | `253.92 dB` | `1.9543` | `1.41 × 10⁶` |
| `Cartesian FP8-E4M3×2` *(eigenvalue-only)* | `16` | `4` | **`17 / 32` EXPLODED** | `2,867.96 dB` | `1.9888` | `2.66 × 10⁶` |
| `Cartesian BF16×2` *(32-bit step-quantized)* | `32` | `4` | **`5 / 32` EXPLODED** | `131.13 dB` | `1.7635` | `6.72 × 10⁵` |
| `Cartesian FP32×2` *(64-bit step-quantized)* | `64` | `4` | `0 / 32` | `0.0022 dB` | `0.0002` | `0.00013` |

**Part 1B — Multi-Frequency Complex SSM Impulse Convolution ($T = 16{,}384$, `6.06`-decade kernel tail):**

| Format | Bits / Complex | Real Muls / MAC | Full-Horizon Rel $L_2$ | Long-Horizon (`lag ≥ 2,048`) Rel $L_2$ | Long-Horizon SNR (`dB`) | vs `CLog8 (u8, θ8)` |
|---|---:|---:|---:|---:|---:|---|
| **`CLog8 (u8, θ8, 1/16-oct)`** | **`16`** | **`0`** | **`0.0165`** (`1.65%`) | **`0.0160`** (`1.60%`) | **`35.90 dB`** | **Baseline (`1.00×`)** |
| `CLog8-12b (u7, θ5, 1/8-oct)` | `12` | `0` | `0.0666` (`6.66%`) | `0.0825` (`8.25%`) | `21.67 dB` | `5.15×` higher err (`25%` fewer bits) |
| `Cartesian FP8-E4M3×2` | `16` | `4` | `0.0382` (`3.82%`) | `0.0317` (`3.17%`) | `29.97 dB` | **`1.98×` higher error + `4` muls** |
| `Cartesian INT8×2` | `16` | `4` | `0.0731` (`7.31%`) | **`0.6968`** (`69.68%`) | **`3.14 dB`** | **`43.48×` higher error + `4` muls** |
| `Cartesian BF16×2` | `32` | `4` | `0.00138` (`0.14%`) | `0.00201` (`0.20%`) | `53.92 dB` | `2.0×` memory bandwidth + `4` muls |

### 4.2 Workload 2: 2D FFT / FNO Turbulence Spectral Convolution (`64×64` grid, `20×20` modes, `8→8` ch, `5.21` decades) — **Verdict: `PASS`**

| Format | Bits / Complex | Real Muls / MAC | Spatial Reconstruction Rel $L_2$ | Spatial SNR (`dB`) | Vorticity / Gradient (`∇u`) Rel $L_2$ | High-Mode (`\|k\| ≥ 8`) Rel $L_2$ | High-Mode Nonzero Survival |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`CLog8 (u8, θ8, 1/16-oct)`** | **`16`** | **`0`** | **`0.0132`** (`1.32%`) | **`37.61 dB`** | **`0.0192`** (`1.92%`) | **`0.0262`** (`2.62%`) | **`99.1%`** |
| `CLog8-Wide (u8, θ8, 1/8-oct)` | `16` | `0` | `0.0254` (`2.54%`) | `31.92 dB` | `0.0418` (`4.18%`) | `0.0337` (`3.37%`) | **`100.0%`** |
| `CLog8-12b (u7, θ5)` | `12` | `0` | `0.0794` (`7.94%`) | `22.00 dB` | `0.0970` (`9.70%`) | `0.0866` (`8.66%`) | `98.8%` |
| `Cartesian FP8-E4M3×2` | `16` | `4` | `0.0253` (`2.53%`) | `31.92 dB` | `0.0360` (`3.60%`) | `0.0384` (`3.84%`) | `100.0%` |
| `Cartesian INT8×2` | `16` | `4` | `0.0189` (`1.89%`) | `34.49 dB` | **`0.2148`** (`21.48%`) | **`1.0000`** (`100%` lost) | **`0.0%`** |
| `Cartesian BF16×2` | `32` | `4` | `0.00240` (`0.24%`) | `52.40 dB` | `0.00326` (`0.33%`) | `0.00241` (`0.24%`) | `100.0%` |

### 4.3 Workload 3: 64-Element Phased-Array RF / Ultrasound Beamforming (`0 dB` clutter, `-34 dB` & `-62 dB` targets) — **Verdict: `PASS`**

| Format | Bits / Complex | Real Muls / MAC | Clutter-Dominated Full Map Rel $L_2$ | Medium Target (`-34 dB`) Rel $L_2$ | Weak Target (`-62 dB`) Rel $L_2$ | `-62 dB` Target Detected? | Post-Beam `-62 dB` SINR | Clutter Peak Sidelobe (`PSLR`) |
|---|---:|---:|---:|---:|---:|:---:|---:|---:|
| **`CLog8 (u8, θ8, 1/16-oct)`** | **`16`** | **`0`** | `0.0198` *(INT8 wins top oct)* | **`0.0228`** | **`0.0170`** (`1.70%`) | **YES** | **`36.63 dB`** | **`-39.94 dB`** |
| `CLog8-Wide (u8, θ8, 1/8-oct)` | `16` | `0` | `0.0355` | `0.0348` | `0.0324` (`3.24%`) | **YES** | `36.26 dB` | `-38.79 dB` |
| `CLog8-12b (u7, θ5)` | `12` | `0` | `0.0843` | `0.0723` | `0.0836` (`8.36%`) | **YES** | `34.00 dB` | `-29.74 dB` *(+10 dB sidelobe loss)* |
| `Cartesian FP8-E4M3×2` | `16` | `4` | `0.0365` | `0.0360` | `0.0361` (`3.61%`) | **YES** | `36.08 dB` | `-35.55 dB` *(4.4 dB worse than CLog8)* |
| `Cartesian INT8×2` | `16` | `4` | **`0.0065`** *(best on 0 dB clutter)* | `0.1924` (`19.2%`) | **`1.0000`** (`100%` lost) | **NO (BLIND)** | **`-100.0 dB`** | `-42.71 dB` |
| `Cartesian BF16×2` | `32` | `4` | `0.00237` | `0.00262` | `0.00209` (`0.21%`) | **YES** | `36.60 dB` | `-42.57 dB` |

### 4.4 Workload 4: Polar RoPE Rotation Fidelity (`1,024`–`16,384` positions, `head_dim = 128`, `25×` channel outliers) — **Verdict: `CONDITIONAL`**

**Part 4A — Streaming / Autoregressive Incremental RoPE Cache Rollout ($p = 1{,}024 \dots 16{,}384$):**

| Format | RoPE Muls / Pair | $p = 1{,}024$ Rel $L_2$ | $p = 4{,}096$ Rel $L_2$ | $p = 16{,}384$ Rel $L_2$ | $p = 16{,}384$ Relative Norm Drift |
|---|---:|---:|---:|---:|---:|
| **`R3 Polar RoPE + CLog8 (32b NCO -> θ8)`** | **`0`** | **`0.0148`** (`1.48%`) | **`0.0125`** (`1.25%`) | **`0.0118`** (`1.18%`) | **`7.96 × 10⁻¹⁷` (`0.000%`)** |
| `R3 Polar RoPE + CLog8 (narrow 16b NCO -> θ8)` | `0` | `0.0293` (`2.93%`) | `0.1062` (`10.6%`) | `0.4144` *(16b freq drift)* | **`3.72 × 10⁻¹⁷` (`0.000%`)** |
| `Cartesian INT8×2` *(step-rotated)* | `4` | `1.1939` (`119.4%`) | `1.4402` (`144.0%`) | `0.9779` (`97.8%`) | `0.2348` (`23.5%` collapse) |
| `Cartesian FP8-E4M3×2` *(step-rotated)* | `4` | `8.77 × 10¹⁰` | `2.17 × 10⁵⁰` | **`Infinity` (DIVERGED)** | **`2.26 × 10²⁰⁷`** |
| `Cartesian BF16×2` *(32-bit step-rotated)* | `4` | `2.7028` (`270.3%`) | `397.60` | **`6.22 × 10¹¹` (DIVERGED)** | **`4.94 × 10¹¹`** |

**Part 4B — Static Long-Context Attention `QK^T` Scores at $p_q = 16{,}384$ (`25×` Outlier Channels — Disclosed `INT8` Advantage):**

| Format | Bits / Pair | RoPE Muls | QK Muls | Score Rel $L_2$ | Softmax KL Divergence | Top-1 Key Agreement | Honest Interpretation |
|---|---:|---:|---:|---:|---:|---:|---|
| **`R3 Polar RoPE + CLog8 (u8, θ8)`** | **`16`** | **`0`** | **`0`** | `0.0183` (`1.83%`) | `0.00303` | **`100.0%`** | **Beats `FP8-E4M3×2` by `1.54×` L2 (`2.20×` KL) with `0` muls** |
| `Cartesian RoPE + FP8-E4M3×2 KV` | `16` | `4` | `2` | `0.0283` (`2.83%`) | `0.00665` | `100.0%` | Worse than `CLog8` despite `6` muls/pair |
| **`Cartesian RoPE + INT8×2 KV`** | `16` | `4` | `2` | **`0.0053`** (`0.53%`) | **`0.00061`** | **`100.0%`** | **Wins static outlier `QK^T` by `3.46×` over `CLog8`** |
| `R3 Polar RoPE + CLog8-12b (u7, θ5)` | `12` | `0` | `0` | `0.1129` (`11.29%`) | **`6.3430`** | `75.0%` | **`STOP`: 5-bit phase (`11.25°`) too coarse for attention KV** |
| `Cartesian RoPE + BF16×2 KV` | `32` | `4` | `2` | `0.0022` (`0.22%`) | `0.00043` | `100.0%` | `2.0×` KV HBM bandwidth |

### 4.5 Workload 5: Log-Domain Bayesian / HMM Forward & Viterbi ($T = 2{,}048$, $S = 32$, $V = 64$, Oracle $\ln P = -4{,}772.18\;\text{nats} \approx 10^{-2072.5}$) — **Verdict: `PASS`**

| Format | Param Bits | Muls / Edge | Rescale Divs / Step | Survived `T = 2,048`? | Exact Underflow Crash Step | Log-Likelihood (`nats`) | Abs Error (`nats`) | Rel Error | Filtering MAP Agreement |
|---|---:|---:|---:|:---:|---:|---:|---:|---:|---:|
| **`R3 Mode 2 Log8 (1/16-oct, 0 muls)`** | **`8`** | **`0`** | **`0`** | **YES** | **None (`∞` range)** | **`-4,773.70`** | **`1.52`** | **`0.0319%`** | **`100.0%`** *(Viterbi `99.85%`)* |
| `R3 Mode 2 Log8-Wide (1/8-oct, 0 muls)` | `8` | `0` | `0` | **YES** | **None (`∞` range)** | `-4,784.45` | `12.27` | `0.2570%` | **`100.0%`** |
| `Linear FP16` *(unscaled)* | `16` | `1` | `0` | **NO** | **Step `7`** | `-inf` | `∞` | `∞` | Failed |
| `Linear BF16` *(unscaled)* | `16` | `1` | `0` | **NO** | **Step `38`** | `-inf` | `∞` | `∞` | Failed |
| `Linear FP32` *(unscaled)* | `32` | `1` | `0` | **NO** | **Step `42`** | `-inf` | `∞` | `∞` | Failed |
| `Linear FP64` *(unscaled)* | `64` | `1` | `0` | **NO** | **Step `326`** | `-inf` | `∞` | `∞` | Failed |
| `Linear INT8` *(per-step div rescaled)* | `8` | `1` | `1` | **NO** | **Step `78`** *(rare tail=0)* | `-inf` | `∞` | `∞` | `96.15%` *(before crash)* |
| `Linear FP8-E4M3` *(per-step div rescaled)* | `8` | `1` | `1` | **YES** | None *(needs div/step)* | `-4,784.84` | `12.66` | `0.2654%` | `100.0%` |
| `Linear BF16` *(per-step div rescaled)* | `16` | `1` | `1` | **YES** | None *(needs div/step)* | `-4,771.81` | `0.37` | `0.0077%` | `100.0%` |

---

## 5. First-Principles Silicon Trade-Off & Cross-Platform Competitive Matrix

### 5.1 Single Complex PE Breakdown in `45 nm` Nangate45 (`ANALYTIC_PROJECTION_ANCHORED_TO_NANGATE45`)

Anchored directly to `docs/research/r1_local/asic.json` (`Real Log8 = 698.782 µm²`, `Real INT8 = 992.446 µm²`, `32b Q14 acc = 340.480 µm²`, deduced single `8×8` signed multiplier = **`651.966 µm²`**) and `docs/research/R2_SRAM_PHYSICAL_PNR.json` (`1.731 pJ / real Log8 MAC` post-route SPEF+VCD at `100 MHz`):

| Single Complex MAC PE (`45 nm` Nangate45) | Hardware Multipliers | Total ROM Bits | Decoder / Multiplier Core (`µm²`) | Total PE Area (`µm²`) | PE Area Advantage vs `INT8×2` | PE Core Energy (`pJ / Complex MAC`) | Tile Energy (`pJ / Complex MAC`) | R3-1 Gate Projection |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`R3 Unified Factored Log-Trig (Q10, 24b acc)`** | **`0`** | **`1,936`** | **`291.2`** | **`1,363.18`** | **`2.39×` (vs 24b) / `2.52×` (vs 32b)** | **`2.071 pJ`** (**`2.34×` lower**) | **`3.337 pJ`** | **CLEARS `≥ 2.0×` GATE** |
| **`R3 Unified Factored Log-Trig (Q14, 32b acc)`** | **`0`** | **`2,448`** | **`327.0`** | **`1,726.69`** | **`1.99×`** *(+19.5% vs 2× R2 Real PEs)* | **`2.623 pJ`** (**`1.85×` lower**) | **`3.889 pJ`** | Borderline `2.0×` (high-headroom option) |
| `R3 Naive Unfactored 2D Joint LUT (Q14, 32b)` | `0` | `15,840` | `1,560.7` | `2,960.35` | `1.16×` | `~4.49 pJ` | `~5.76 pJ` | **`STOP / REJECTED` (`< 2.0×`)** |
| `Cartesian INT8×2` (`4 × 8×8` mul, `32b` acc) | `4` | `0` | `2,752.6` | `3,433.53` | `1.00×` (baseline) | `4.852 pJ` | `6.118 pJ` | 42 dB linear range limit |
| `Cartesian FP8-E4M3×2` (`4` mul, `FP32` acc) | `4` | `0` | `~1,260 + 2×FP32 acc` | `3,140.00` *(2,387 fixed)* | `1.09×` | `~4.4–5.3 pJ` | `~5.7–6.6 pJ` | Explodes on iterated SSM/RoPE |
| `Cartesian BF16×2` (`4` mul, `Q14` acc) | `4` | `0` | `3,209.0` | `3,889.98` | `0.88×` (`2.85×` > R3 Q10) | `~8.14 pJ` | `9.402 pJ` | `2×` HBM/SRAM bandwidth |

### 5.2 Honest Cross-Platform Competitive Matrix: `CPU` vs `GPU` vs `DSP/NPU` vs `R2` vs `R3`

> [!IMPORTANT]
> `R2`, `R3`, and the matched `INT8×2` DSP/NPU tile are evaluated at the **exact same `45 nm` Nangate45 `1.1 V` node** (isolating circuit topology from foundry scaling). Commercial CPUs and GPUs use `4 nm–5 nm` TSMC FinFET (`~8×–12×` lower switching capacitance and `~15×–25×` higher density than planar `45 nm`); porting `R3` (`1,363 µm²/PE` @ 45 nm) to a commercial `5 nm–7 nm` node projects to `< 80 µm²/Complex PE` and `~0.20–0.35 pJ/Complex MAC`.

| Architecture | Process & Evidence Grade | Multipliers in Tile | Area (`Cell + 64 KiB SRAM`) | Throughput / Cycle | Energy / Complex MAC | Best Workloads | Honest Weaknesses |
|---|---|---|---|---|---|---|---|
| **`R2` (`64×4` Real Log8)** | `45 nm` (`MEASURED_POST_ROUTE`) | **`0`** | **`0.5685 mm²`** (`1.5376 mm²` die) | `256` Real MACs (`64` Complex via 4-pass) | `1.731 pJ` (real) / `6.924 pJ` (4-pass cplx) | Real-valued 7B/8B LLM decode (`−42.4%` to `−47.5%` mJ/tok vs BF16) | 4-pass overhead for complex FFT/SSM/radar; external scalar RoPE muls |
| **`R3` Unified `Sheet \| Flat` (`Q10` / `Q14`)** | `45 nm` (`ANALYTIC_ANCHORED`) | **`0`** | **`0.5725 mm²` (`Q10`)** / `0.6190 mm²` (`Q14`, `+8.9%` vs R2) | **`256` Real** (Mode 0) OR **`128` Complex** (Mode 1) OR **`128` Polar RoPE** (Mode 2) | **`2.071 pJ` PE** / **`3.337 pJ` tile** (`Q10`) | **Joint Real LLM + Complex SSM/LRU, 2D/3D FFT/FNO, `-62 dB` Radar/Ultrasound, Long-Horizon Bayesian/HMM** | Not for FP64 stiff solvers, 3D raster graphics, or dense BF16 pre-training |
| **Matched `INT8×2` DSP / NPU Array** | `45 nm` (`ANALYTIC_ANCHORED`) | `512` (`4/PE`) | `0.8230 mm²` (`+43.8%` vs R3 Q10) | `128` Complex MACs | `4.852 pJ` PE / `6.118 pJ` tile | Uniform top-octave baseband signals (`< 40 dB` range), static outlier dot products | Blind below `-42 dB`; wipes out `|k| ≥ 8` FFT modes & `T ≥ 2,048` SSM tails; crashes on rare HMM events |
| **x86 `AVX-512` / ARM `SVE2` CPU** | `4–5 nm` (`PUBLISHED_SPEC`) | `64` FP32/core | Multi-mm² OoO core + L1/L2/L3 | `16` FP32 Complex MACs/cycle/core | `~25–80 pJ` (fetch/decode/RF dominated) | Irregular control flow, OS/DB, **exact IEEE FP64 sparse/stiff LU & Cholesky** | `8–24` cycle SIMD polynomial latency on `log/exp/sin/cos`; poor GOPS/W |
| **GPU (`RTX 4090` / `H100` Tensor + CUDA)** | `4 nm` (`PUBLISHED_SPEC`) | Thousands (`FP8/BF16/FP32`) | `609–814 mm²` reticle die | High real Tensor Core; **no native complex Tensor Core** (`4×` real GEMM split); `1/4–1/8×` SFU | `~1.8–6.5 pJ` (4 nm TC split) / `12–35 pJ` (CUDA/SFU) | **Dense BF16/FP8 LLM training, 3D raster/raytracing graphics, massive batch HBM3 GEMMs** | `2×` HBM traffic in `BF16×2`; `FP8` diverges on iterated complex recurrences; SFU bottleneck on log/trig |

### 5.3 Where R3 Explicitly **Loses** (Hard Scope Boundaries)

Per `TRUST_BOUNDARY.md`, `R3` **must not** be pitched or deployed on workloads outside `Sheet | Flat` algebra's natural strengths:
1. **3D Rasterization & Gaussian Splatting Graphics (`STOP` — see [GRAPHICS_KILLTEST.md](GRAPHICS_KILLTEST.md)):** Direct GPU shaders beat EML evaluation by `4.5×–50×` at higher PSNR (`0.219×` best paired ratio). Dedicated GPU raster/RT hardware wins unconditionally.
2. **Stiff / Ill-Conditioned FP64 Scientific Linear Algebra (Direct LU, QR, Cholesky, Conjugate Gradient with $\kappa > 10^6$):** Cancellation across nearly equal opposite-sign numbers lives purely in `Flat` and requires `53`-bit IEEE `FP64` mantissas on CPUs/GPUs.
3. **Large-Scale Dense BF16 LLM Pre-Training:** Gradient accumulation across thousands of GPUs with high-bandwidth NVLink/HBM3 favors native `BF16/FP8` Tensor Cores; `R3` targets energy/area-constrained **inference, streaming state-space adaptation, edge/aerospace DSP, and scientific PDE/Bayesian filtering**.
4. **Top-Octave Uniform Linear Signals Without Dynamic-Range Tails:** When 99% of signal energy sits within `[0.5, 1.0]` (`0` to `-6 dB`), linear `INT8` has `5.4×` finer step spacing than `1/16`-octave `CLog8` (observed directly in Workload 3 clutter L2 and Workload 4B outlier `QK^T`).

---

## 6. Milestone R3-1 Go/No-Go Decision & Concrete RTL Next Steps

### Verdict: **GO FOR MILESTONE `R3-1` (`hardware/r3_complex_pe/`)**

All R3-0 prerequisites are satisfied with concrete architectural constraints locked in before writing SystemVerilog:

1. **Mandatory PE Microarchitecture (`hardware/r3_complex_pe/pe_r3_unified.sv`):**
   - Implement the **Factored Octant Log-Trig + Dual 1D `Exp2_64` Unified PE** (`Mode 0`: `2× Real Log8`, `Mode 1`: `1× Complex CLog8 (u8, θ8)`, `Mode 2`: `Polar RoPE` + `Max-Shifted LSE`), parameterizable for `ACC_FRAC = 10` (`24-bit` `Q10` primary density target) and `ACC_FRAC = 14` (`32-bit` `Q14` high-headroom target).
   - **Do NOT** implement the unfactored `16 × 33 × 30b` 2D LUT per PE (`1.16×` area rejected in R3-0).
   - Enforce Yosys `check -assert` **`0 $mul` and `0 $macc`** across all three modes, plus ICG clock-gating on `LogTrig33` whenever `mode == MODE0_REAL_LOG8` or `mode == MODE2_LOG_LSE`.
2. **Plug-In Zero-Multiplier Polar RoPE Unit for `R2` (`hardware/r2_tile/`):**
   - Add a `32-bit` NCO phase counter + `8-bit` modular phase adder upstream of `R2`'s `center8+k2` real KV-cache path, eliminating the last `4` multipliers per rotary pair while preserving `R2`'s top-octave real `QK^T` precision.
3. **Falsifiable R3-1 Post-Route Sign-Off Gate (Local Docker LibreLane / OpenROAD Nangate45):**
   - Synthesize, place, CTS, route, and SPEF+VCD power-profile `pe_r3_unified` (and a `16-PE` / `128-PE` sub-tile) head-to-head against a matched 4-multiplier Cartesian `INT8×2` Complex PE under identical `10 ns` (`≥ 150 MHz` `Fmax`) Nangate45 rules.
   - **Hard R3-1 Gate:** Post-route SPEF+VCD `R3` (`Q10`) must confirm **`≥ 2.0×` lower routed PE area** and **`≥ 2.0×` lower dynamic energy per Complex MAC** with **`0` DRC**. If routed wiring or combinational glitching in the `LogTrig33 + Exp2_64` cascade erodes savings below `2.0×`, **STOP** full complex array tapeout and ship only the zero-multiplier Polar RoPE + Mode 2 LSE extension on `R2`.

### Quick Reproduction (`< 15 s`, `$0`, Offline)

```bash
uv run --no-project --with numpy --with pytest pytest -q --basetemp=/dev/shm/pytest-r3 tests/test_r3_complex_log8.py
uv run --no-project --with numpy python3 -m experiments.r3_complex_log8.hardware_compare --out docs/research/R3_GENERALIZED_ARCHITECTURE.json
```
