# R3 Pillar 6: Unified Zero-Multiplier TPU-Style R3 Chip & Deterministic VLIW Compiler (Master 6-Pillar Scorecard vs OCP FP8 E4M3)

**Status:** End-to-end verified in Icarus Verilog (`9,224` fused outputs across all 5 pillars, `0` differing bits), synthesized and timed as a single unified chip (`r3_chip_top`) on Nangate45 (`ghcr.io/librelane/librelane:3.0.17`, `--network none`) with strict `select -assert-none t:$mul t:$macc` across the **entire 5-pillar chip**.  
**Primary Baseline:** Synthesized **`OCP FP8 E4M3`** (normal + subnormal support).  
**Key Artifacts:**
- Unified 5-pillar chip RTL: [r3_chip_top.sv](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r3_tpu_vliw/r3_chip_top.sv)
- Deterministic Pallas-style static VLIW compiler & hazard verifier: [vliw_compiler.py](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r3_tpu_vliw/vliw_compiler.py)
- End-to-end unified VLIW testbench: [tb_r3_chip.sv](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r3_tpu_vliw/tb_r3_chip.sv)
- Synthesis & verification runner: [run_pillar6.sh](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r3_tpu_vliw/run_pillar6.sh)
- Machine-readable master scorecard: [R3_PILLAR6_UNIFIED_CHIP.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/docs/research/R3_PILLAR6_UNIFIED_CHIP.json)

---

## 1. Architectural Synthesis: Why Deterministic VLIW Completes R3

Following Google TPU's design principle of eliminating hardware branch predictors, out-of-order scoreboards, and cache-miss stall logic in favor of **static compiler scheduling**, `r3_chip_top` unifies all five zero-multiplier R3 hardware pillars under a single **5-slot VLIW instruction bundle per cycle**:

| VLIW Slot | Hardware Module | Pillar | Role per Cycle |
|---|---|---|---|
| **Slot 0 (DMA)** | `r3_dma_unpack16` | Pillar 3 | Streams 64-bit `MX-Log4` (`0.531 B/wt`) or 128-bit `RAW-Log8` (`1.0 B/wt`) into MXU ping-pong weight bank 0 or 1 |
| **Slot 1 (MXU)** | `r3_mxu` (`FORMAT=0`) | Pillar 1 | `16×16` weight-stationary ping-pong systolic Log8 array (`fanout = 1`, exact 32-bit Q14 South drain) |
| **Slot 2 (ICI)** | `r3_ici_router` (`512b`) | Pillar 4 | In-link 32-bit exact `ICI_REDUCE_ADD` / `ICI_PEAK_MAX` / `ICI_BYPASS` on `mxu_south`; 1-cycle balance reg `mxu_south_d1` aligns local bypass |
| **Slot 3 (VPU)** | `16 × r3_vpu_lane` | Pillar 2 | 7-stage zero-multiplier radix-16 Q14→Q16 rescaler + `RESCALE_ADD`/`CENTER8`/`RELU_ADD` + direct Q16→Log8 re-encoder |
| **Slot 4 (SparseCore)** | `r3_sparsecore` | Pillar 5 | Concurrent streaming MoE Top-8 priority sorter + 16-chip EP load histogram + capacity-guard dense scatter-DMA emitter |

### Exact Static Ping-Pong Theorem Enforced by `vliw_compiler.py`

In a 2-bank weight-stationary `N × N` systolic array with global row-shift enables, Tile `k` finishes reading `PE(N-1, N-1)` at cycle `g_start(k) + 2(N-1) + (B-1)`, while Tile `k+2` must begin shifting `bank (k mod 2)` at `g_start(k) + 2B - N` to avoid West-edge bubbles. Avoiding bank-overwrite hazards across arbitrarily many tiles (`>= 3`) requires:

$$B \ge 3N - 2$$

For `N = 16`, `B >= 46` (we schedule **`B = 48`**). `vliw_compiler.py` statically verifies this invariant (raising `VLIWHazardError` on any violation), proves zero VPU lane structural hazards between ICI-reduced and local-bypass tiles, and emits cycle-exact microcode with **`100.0%` West-edge MXU utilization (0 bubbles)**.

---

## 2. Bit-Exact End-to-End Unified Verification (`tb_r3_chip.sv`)

Compiled kernel: **6 back-to-back `16×48` Transformer tiles** (even tiles: `MX-Log4 DMA → Log8 MXU → ICI_REDUCE_ADD → VPU RESCALE_ADD + Log8`; odd tiles: `RAW-Log8 DMA → Log8 MXU → Local Bypass + ICI_PEAK_MAX → VPU CENTER8 + Log8`) executed **simultaneously** with a **256-expert DeepSeek-V3 MoE Top-8 routing pass** on `SparseCore`:

| Metric | Static Compiler Prediction | RTL Hardware Counter (`tb_r3_chip.sv`) | Status |
|---|---|---|---|
| Dense Fused Q16 Outputs | `4,608` | `4,608` (`0` differing bits) | **PASS** |
| Dense Fused Log8 Outputs | `4,608` | `4,608` (`0` differing bits) | **PASS** |
| Concurrent SparseCore MoE Descriptors | `8` (incl. lowest-ID tie-break) | `8` (`0` differing bits) | **PASS** |
| HBM Weight Bytes Fetched | `1,152 B` (`-25.0%` vs `1,536 B`) | `1,152 B` | **EXACT MATCH** |
| MXU / VPU / ICI / SparseCore Active Cycles | `318 / 303 / 303 / 264` | `318 / 303 / 303 / 264` | **EXACT MATCH** |
| Multi-Issue Cycles (`>= 3` VLIW slots concurrent) | `302 / 344` (`87.79%`) | `302` cycles | **EXACT MATCH** |
| SparseCore Latency Hidden Behind Dense Compute | `100%` (finishes at `g=265` vs VPU `g=343`) | `100%` hidden | **PASS** |

---

## 3. Measured Nangate45 Silicon: Unified 5-Pillar `r3_chip_top` & Scaled `128×128` Core vs OCP FP8 E4M3

Synthesized as a **single unified hierarchy** in Nangate45 (`/p/cells.lib`, `10 ns` clock) with strict `select -assert-none t:$mul t:$macc`:

### 3.1 Measured `16×16` Unified 5-Pillar Die (`r3_chip_top`)

| Subsystem / Metric | Measured Nangate45 | Share of `16×16` Die | Notes |
|---|---|---|---|
| Pillar 1: `r3_mxu` (`16×16` Log8, zero-mul) | `0.224308 mm²` | `52.54%` | `-15.63%` area, `-24.84%` power vs FP8 E4M3 MXU |
| Pillar 2: `16 × r3_vpu_lane` (7-stage zero-mul) | `0.177344 mm²` | `41.54%` | $O(N)$ scaling — drops to `8.88%` on `128×128` |
| Pillar 3: `r3_dma_unpack16` (MX-Log4/RAW8) | `0.002439 mm²` | `0.57%` | `1,802.8 MHz`, `0.28 mW` |
| Pillar 4: `r3_ici_router` (`512b`/clk torus) | `0.013357 mm²` | `3.13%` | `749.0 MHz`, `1.53 mW`, `47.94 GB/s`/slice |
| Pillar 5: `r3_sparsecore` (MoE top-8 + hist) | `0.004378 mm²` | `1.03%` | `942.6 MHz`, `0.49 mW` |
| Pillar 6: VLIW balance reg + telemetry glue | `0.005090 mm²` | `1.19%` | Zero dynamic scheduler / zero branch predictor |
| **Measured Unified `r3_chip_top` Total** | **`0.426916 mm²`** | **`100.0%`** | **`3.1544 ns` (`317.02 MHz`), `+6.8122 ns` slack, `49.76 mW` (`9.54 mW` leak), `0` `$mul`/`$macc`** |
| Equivalent `16×16` OCP FP8 E4M3 Tile | `0.468455 mm²` | — | `60.58 mW` → R3 saves **`-8.87%` area, `-17.85%` power** even at tiny `16×16` |

### 3.2 Scaled TPU-Class `128×128` Core Logic (`16,384` PEs + 128 VPU + 128 DMA + 10× 512b ICI + 2× SparseCore)

*(Pure compute + uncore logic die projection at Nangate45; VMEM SRAM macros and HBM/UCIe PHYs are identical at matched capacity.)*

| Core Logic Configuration | Total Logic Area (`mm²`) | Total Logic Power (`W`) | MXU Share | VPU Share | DMA+ICI+SC+VLIW Share |
|---|---:|---:|---:|---:|---:|
| **R3 Unified Zero-Mul Log8 Core (`128×128`)** | **`15.977 mm²`** | **`2.273 W`** | `89.85%` | `8.88%` | **`1.27%`** (`0.203 mm²`) |
| **OCP FP8 E4M3 Core (`128×128`, Primary Baseline)** | `18.636 mm²` | `2.965 W` | `91.30%` | `7.61%` | `1.09%` |
| **R3 Advantage vs OCP FP8 E4M3** | **`-14.27%`** | **`-23.34%`** | — | — | All uncore pillars fit in `1.27%` |

---

## 4. Complete 6-Pillar R3 Master Scorecard vs `OCP FP8 E4M3`

| Dimension | Pillar | **R3 Zero-Multiplier Log8** | **OCP FP8 E4M3 (Baseline)** | **R3 Delta** | Evidence Tier |
|---|---|---|---|---|---|
| **MXU Silicon Area (`16×16`)** | P1 | **`0.2243 mm²`** (`876 µm²/PE`) | `0.2658 mm²` (`1,038 µm²/PE`) | **`-15.63%`** | Measured Nangate45 Yosys |
| **MXU Max Clock (`Fmax`)** | P1 | **`626.72 MHz`** (`1.596 ns`) | `516.45 MHz` (`1.936 ns`) | **`+21.35%`** | Measured Nangate45 OpenSTA |
| **MXU Power (`10 ns`)** | P1 | **`32.71 mW`** (`5.19 mW` leak) | `43.52 mW` (`6.14 mW` leak) | **`-24.84%`** | Measured OpenSTA vectorless |
| **Multipliers Across Entire Chip** | P1–P6 | **`0`** (`$mul`/`$macc` asserted none) | `256` (`4×4` PE multipliers) | **`-100%`** | Yosys formal cell check |
| **Fused Drain Bandwidth** | P2 | **`16` results/clk** (`338.6 MHz`) | R2 baseline: `2` results/clk | **`8.0×`** | Verified RTL + OpenSTA |
| **1-Byte Weight SQNR (Gaussian / $t_4$)** | P3 | **`31.54 dB` / `31.80 dB`** | `31.13 dB` / `31.08 dB` | **`+0.41 / +0.72 dB`** | Monte Carlo (exact RTL decode) |
| **4-Bit Weight SQNR (Gaussian / $t_4$)** | P3 | `20.04 dB` / `18.67 dB` (`MX-Log4`) | `18.98 dB` / `19.37 dB` (`MXFP4`) | `+1.06 / -0.70 dB` | Monte Carlo (exact RTL decode) |
| **DeepSeek-1.5B Decode Energy (`B=1`)** | P3 | **`42.65 mJ/tok`** | `65.63 mJ/tok` | **`-35.02%`** | Analytic HBM2 + Nangate45 model |
| **Llama-3 70B TP8 Energy (`B=4, T=2048`)** | P3 | **`593.71 mJ/tok`** | `858.19 mJ/tok` | **`-30.82%`** | Analytic HBM3 + Nangate45 model |
| **Llama-3 70B TP8 Collective Latency** | P4 | **`0.341 ms`** (Board) / **`0.115 ms`** (UCIe) | `6.808 ms` (R2 NVLink4 `1,500 ns`) | **`19.96×` / `59.20×`** | Analytic 2D torus + 8-chip RTL |
| **Llama-3 70B TP8 Throughput (`B=4`)** | P3+P4 | **`43.30 – 43.41 tok/s`** | `27.45 tok/s` (R2 NVLink4) | **`+57.7% – +58.1%`** | Combined P3+P4 system model |
| **DeepSeek-V3 671B EP16 (`B=32`, balanced)** | P5 | **`2,046 tok/s`** (`15.64 ms`) | `971 tok/s` (`32.97 ms`) | **`2.11×`** | Monte Carlo routing + system model |
| **DeepSeek-V3 671B EP16 (`B=32`, Zipf $s=1$)** | P5 | **`1,747 tok/s`** (`18.31 ms`) | `846 tok/s` (`37.84 ms`) | **`2.07×`** | Monte Carlo skew + SparseCore RTL |
| **Unified `128×128` Core Logic (Area / Power)** | P6 | **`15.977 mm²` / `2.273 W`** | `18.636 mm²` / `2.965 W` | **`-14.27%` / `-23.34%`** | Scaled from measured Nangate45 RTL |

---

## 5. Honest Engineering Caveats & Next Gates

1. **Pre-Layout Synthesis & Vectorless Power:** All area (`mm²`), timing (`ns`/`MHz`), and power (`mW`/`W`) figures are pre-layout Nangate45 OpenSTA standard-cell measurements without clock-tree synthesis, global routing parasitics, VMEM SRAM macro area/leakage, or HBM/UCIe PHY power. Physical place-and-route (OpenROAD) on a `16×16` or `32×32` macro is the next silicon gate.
2. **System Throughput & Energy Models:** DeepSeek-1.5B, Llama-3 70B TP8, and DeepSeek-V3 671B EP16 energy and `tok/s` projections combine exact RTL byte/cycle counts and Nangate45 compute power with analytic HBM/ICI bandwidth-latency models and Monte Carlo Zipf routing, not full-chip cycle-accurate HBM controller traces.
3. **Checkpoint Perplexity Gate for `MX-Log4`:** While 1-byte `Log8` strictly beats `OCP FP8 E4M3` in SQNR on both Gaussian (`+0.41 dB`) and heavy-tailed $t_4$ (`+0.72 dB`), 4-bit `MX-Log4-G32` trails `OCP MXFP4` by `-0.70 dB` on heavy-tailed $t_4$ weights. Full checkpoint perplexity evaluation (e.g., Llama-3 / DeepSeek-V3 with per-layer mixed `MX-Log4` / `RAW-Log8` precision) is required to determine which sensitive layers should stay in 1-byte `RAW-Log8` (supported seamlessly on-the-fly by Pillar 3's `dma_mode` bit!).
