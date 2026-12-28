# Milestone R3-1b: Adversarial Audit, Fair 4-Way Post-Route `8×1` Silicon Optimization, and Cross-Model Real-World Applications Debate (`Claude` vs `Codex` vs `Gemini`)

**Date:** 24 December 2026 · **Spend:** **`$0`** (100% local OpenROAD Nangate45 Docker `--network none` + local CPU)
**Verdict:** **Freeze Complex `R3` at `$0` Research · Prioritize `R2` Real-Log8 & `EML Certify` · Spend `$0` on R3 Tapeout/F2/Cloud**
**Artifacts:** [Machine-readable ledger](R3_1B_OPTIMIZATION_AND_APPLICATIONS_DEBATE.json) · [R3-1b `8×1` Broadcast Rows & Re-Encoder RTL](../../hardware/r3_complex_pe/r3_1b_rows.sv) · [Offline P&R Runner](../../hardware/r3_complex_pe/run_r3_1b_pnr.sh) · [Intra-Block & Complex-LLM Kill-Test](../../experiments/r3_complex_log8/r3_1b_killtest.py) · [Regression Tests](../../tests/test_r3_1b_optimization.py) · [Erratum E-008](../../ERRATA.md)

---

## 1. Executive Summary

Following Milestone `R3-1` ([R3_1_PE_PHYSICAL_PNR.md](R3_1_PE_PHYSICAL_PNR.md)), we ran a three-stage falsification-first review across three model families (**Claude**, **Codex**, and **Gemini**):

1. **Cold Adversarial Review (`Claude`, `$0`, 7 new Nangate45 PEs routed):** Caught four substantive blockers in `R3-0` / `R3-1` (logged transparently in [Erratum E-008](../../ERRATA.md)):
   - **Simulated vs routed mismatch:** `R3-0` accuracy ran `Q14 + per-output max-shift`, while routed `pe_r3_unified.sv` was `Q10` with no max-shift (`Q10` no-shift misses the `-62 dB` radar target completely and drops FNO `|k| ≥ 8` to `100%` error).
   - **Global-scaled `INT8×2` strawman:** Standard block floating point (1 exponent per range bin / mode / lag block) lets `INT8×2` pass all 3 workloads and beat `CLog8` by `1.7×–3.0×` (`0.63%` vs `1.83%` radar, `0.60%` vs `1.78%` FNO, `0.86%` vs `1.45%` SSM).
   - **Unoptimized `INT8×2` baseline:** Yosys `-booth` shrinks `pe_int8_complex.sv` 18% (`3,094 → 2,543 µm²`, `5.09 → 4.58 pJ`), cutting `R3-1`'s single-PE advantage from `1.49× / 1.40×` to `1.22× / 1.27×`.
   - **Missing `FP8-E4M3×2` baseline:** A routed 16-bit `FP8-E4M3×2` PE (`2,016 µm²`, `3.57 pJ`, `448 MHz`) ties committed `pe_r3_unified` (`2,081 µm²`, `3.60 pJ`, `371 MHz`).
   - **RTL format bug:** `pe_r3_unified.sv` Mode 2 unary ops used signed `u` incompatible with Mode 1 unsigned `u` (`inv(0) = 0`), and `gen_vectors.py` stepped angles by 3 (`86/256`).
2. **`R3-1b` Fair 4-Way Post-Route `8×1` Silicon Optimization (`$0` local OpenROAD Nangate45):** Implemented lean PEs (`pe_r3_lean`), moved fixed unsigned-`u` `mode2_row_unit` (`1` per 8-PE row), completed operand isolation, priced a zero-multiplier Cartesian-to-Polar re-encoder (`flat_to_sheet_reenc`), and routed all **8 designs** at `200 MHz` with **`0` DRC**, **`EXACT` gate parity**, and **`0` unannotated VCD pins**.
3. **Cross-Model Real-World Applications Debate (`Claude` vs `Codex` vs `Gemini`):** Both Claude and Codex independently wrote executable counterexamples proving that **static power-of-two channel equalization rescues `INT8×2` to `0.70%–1.29%`** (reversing `R3 Q14`'s `1.96%–2.77%` lead), while Codex's randomized dynamic-channel counterexample proved `R3 Q14` still beats grouped `INT8×2` (`block=32`) by **`6.25×–13.88×`** and `FP8 Q14` by **`1.63×–1.78×`** when opposing scales move dynamically per sample. Both models unanimously converged on **`$0` R3 tapeout/F2/GPU spend** and keeping **`R2` Real-Log8 + `EML Certify`** as Kartar AI Labs' primary commercial path.

---

## 2. `R3-1b` Fair 4-Way Post-Route `8×1` Broadcast-Row Silicon (`MEASURED_POST_ROUTE_NANGATE45`)

All `8×1` rows share Stage-0 broadcast operand `a` and control registers across 8 PEs. R3 rows include `1` row-shared fixed-format `mode2_row_unit` and pass `select -assert-none t:$mul t:$macc` (`0` multipliers). `row8_int8_booth` uses Yosys `-booth`. All 8 designs passed `0` DRC, `EXACT` post-route Icarus parity, and `0` unannotated pins under matched active 4-octave `[2^-4, 1.0]` Mode 1 complex VCD stimuli at `200 MHz` (`5.0 ns`).

| Post-Route 45 nm Block (`0` DRC, `0` unannotated) | Multipliers | Total Area (`µm²`) | Area / PE (`µm²`) | `Fmax` (`MHz`) | Power @ `200 MHz` (`mW`) | Energy / Complex MAC (`pJ`) |
|---|---:|---:|---:|---:|---:|---:|
| **`row8_r3_q10_20b`** (`20b` acc, 511-term) | **`0`** | **`14,023`** | `1,752.9` | `343.11` | `5.621` | **`3.513`** |
| **`row8_r3_q10_24b`** (`24b` acc, 8191-term) | **`0`** | **`14,764`** | `1,845.5` | `317.46` | `5.843` | **`3.652`** |
| `row8_fp8_q10` (`FP8-E4M3×2`, `24b` acc) | `32` (`4b×4b`) | `15,580` | `1,947.5` | `424.98` | `6.012` | `3.757` |
| `row8_int8_booth` (`INT8×2`, `24b` acc, `-booth`) | `32` (`8b×8b`) | `19,971` | `2,496.4` | `383.83` | `8.985` | `5.615` |
| **`row8_r3_q14_32b`** (`32b` acc, 4.2-dec) | **`0`** | **`18,551`** | `2,318.9` | `291.52` | `7.484` | **`4.678`** |
| `row8_fp8_q14` (`FP8-E4M3×2`, `32b` acc) | `32` (`4b×4b`) | `18,817` | `2,352.1` | `345.92` | `7.160` | `4.475` |
| `row8_bf16_q14` (`BF16×2`, `32b` acc, `2×` bits) | `32` (`8b×8b`) | `32,988` | `4,123.5` | `295.13` | `12.921` | `8.076` |
| **`flat_to_sheet_reenc`** (Cartesian `24b` → `CLog8`) | **`0`** | **`1,670`** | `208.8` (`/8`) | `311.13` | `0.662` | **`3.308 pJ / conv`** |

### Exact Silicon Ratios (Baseline ÷ R3) & Re-Encoder Amortization
- **vs `INT8×2 Booth`:** `R3 Q10/24b` wins **`1.353×` area / `1.538×` energy** (`Q10/20b`: **`1.424×` / `1.598×`**; `Q14/32b`: `1.077×` / `1.200×`). Adding `1` `flat_to_sheet_reenc` per 8-PE row yields `1.215×` (`Q10/24b`) and `0.988×` (`Q14/32b`).
- **vs `FP8-E4M3×2`:** Silicon tie — `1.055×` area / `1.029×` energy at `Q10/24b` (`0.948×` area w/ `reenc`), and `1.014×` area / `0.957×` energy at `Q14/32b` (and `FP8 Q14` clocks `18.7%` faster).
- **vs `BF16×2` (`Q14`):** `R3 Q14/32b` wins **`1.778×` area (`1.631×` w/ `reenc`), `1.726×` energy**, plus **`2.0×` lower SRAM/HBM operand bandwidth** (`16b` vs `32b`).
- **Re-encoder boundary law (`3.308 pJ / conversion`):** Negligible for long reductions (`K = 64`: `+0.052 pJ/MAC = +1.1–1.4%`), but lethal for radix-2 FFT butterflies (`K = 2`: `+1.654 pJ/MAC = +35–45%`, causing R3 to lose to FP8 by **`~0.80×–0.81×`** on SRAM-resident FFTs!).
- **Gate Verdict (`FAIL` on single-config 4-item gate):** No single routed configuration passes all four items — `Q10` passes the silicon margin vs `INT8×2 Booth` (`1.35× / 1.54×`) but lacks 4-decade accuracy; `Q14` gets the 4–5 decade dynamic range but drops to `1.077× / 1.200×` vs `INT8×2 Booth` and `0.957×` energy vs `FP8×2 Q14`.

---

## 3. Adversarial Accuracy Findings (`SIMULATED_BITEXACT`)

| Workload (All formats block-scaled fairly; NO per-output `k_min`) | `R3 Q10` | `R3 Q14` | `INT8×2` (1 block) | `INT8×2` (Equalized / Group-32) | `FP8×2 Q14` | `BF16×2` | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| Radar same range bin (`0 dB` clutter + `-40 dB` target) | `50.5%` | `50.8%` | **`11.0%`** | **`11.0%`** | `34.5%` *(FP32 acc)* | `3.9%` | **INT8 wins `4.6×`** |
| Static 4-decade whitening (one exponent vs pow2 equalizer) | `10.9%` | `1.96%` | `16.5%` | **`0.74%–0.85%`** | `3.93%` | `0.22%` | **Equalized INT8 wins** |
| Static 5-decade whitening (one exponent vs pow2 equalizer) | `31.0%` | `2.77%` | `53.0%` | **`0.70%–0.77%`** | `4.88%` | `0.22%` | **Equalized INT8 wins** |
| **Dynamic randomized opposing 4-dec (Codex counterexample)** | — | **`1.99%`** | `15.96%` | `12.46%` *(blk-32)* | `3.56%` | `0.20%` | **`R3 Q14` wins (`6.25×` < INT8, `1.78×` < FP8)** |
| **Dynamic randomized opposing 5-dec (Codex counterexample)** | — | **`2.78%`** | `47.28%` | `38.54%` *(blk-32)* | `4.53%` | `0.25%` | **`R3 Q14` wins (`13.88×` < INT8, `1.63×` < FP8)** |
| Native Complex-Linear (`4b`/eff real, 3-dec static outliers) | `5.08%` | `2.06%` | `6.90%` | **`1.06%–1.29%`** | `3.66%` | `0.24%` | **Equalized INT8 wins (static); dynamic open** |
| Exhaustive `256 × 256` (`65,536`-pair) decoder RMS vs 2D LUT | `0.00052` | `0.00047` | — | — | — | — | **Verified across all 256 angles** |

---

## 4. Cross-Model Real-World Applications Debate (`Claude` vs `Codex` vs `Gemini`)

| # | Application | Claude (Gatekeeper) | Codex (Strategist) | Falsification-Weighted Synthesis & Exact Rationale |
|---:|---|---|---|---|
| **1** | **Real-Valued LLMs (`R2` Mode 0 + Polar RoPE)** | **PURSUE (`R2` only)** | **PURSUE (`R2` only)** | **PRIMARY COMMERCIAL PATH (`R2` only; `STOP` Polar RoPE).** Best real-model evidence (`+0.003`–`+0.005` on 7B/8B, physical F2 `B=1` & `B=2`, IHP 27a submitted). RoPE is `<0.01%–2%` of energy and polar Q10 KL (`0.73`) lost to INT8 (`0.010`). Must next close same-die Log8 vs INT8 pJ/dot and matched LoRA-tuned FP8/INT8 + 4-bit-weight controls. |
| **2** | **Native Complex-Valued LLMs / Hybrid SSM-Transformers (`4b`/eff real)** | **NICHE_ONLY (`$0`)** | **PURSUE (`$0` falsification)** | **TOP `$0` RESEARCH FALSIFICATION TEST (ZERO SILICON SPEND).** `2×` weight-byte compression vs real Log8 is mathematically real at fixed width, *but* complex INT8×2, FP8×2, and dense INT4 share the same byte budget and static equalization rescues INT8. Next `$0` gate: train a 1–5M equal-byte complex LM against real BF16/Log8/INT4 and equalized complex INT8/FP8; if complex BF16 loses at equal bytes, **STOP** permanently. |
| **3** | **Edge Radar / Automotive / 6G Beamforming** | **STOP** | **STOP** *(conv.)* / NICHE *(STAP)* | **`STOP`.** Failed both separate-bin (`1.83%` vs `0.63%`) and same-bin (`50.8%` vs `11.0%`) vs block-scaled INT8×2; FFTs lose `0.81×` vs FP8 due to re-encoder; automotive qual & TI AWR2944 / AMD RFSoC incumbents crush pre-seed entry. |
| **4** | **Always-On Edge Audio / Speech / Complex SSMs** | **NICHE_ONLY** | **NICHE_ONLY** | **PARK (`NICHE_ONLY`).** Best SRAM energy case (`1.29×` vs INT8, `1.01×` vs FP8), but per-step recurrence hits `K=2` re-encoder wall and ADC/mic/leakage dilute compute savings to `< 9%` against Syntiant NDP120 / Qualcomm Hexagon. |
| **5** | **Edge Ultrasound & MRI Reconstruction** | **STOP** | **STOP** | **`STOP`.** FFT-heavy (`0.80×–0.81×` vs FP8), `544 mW` TI AFE5932 analog front-end untouched, 12–16b clinical dynamic range + FDA revalidation barrier. |
| **6** | **AR/VR Holographic CGH + Volumetric 3DGS/NeRF Beer–Lambert** | **STOP (CGH)** / NICHE (Vol.) | NICHE (CGH) / **PURSUE (Vol.)** | **`STOP` CGH · DOCUMENT VOLUMETRIC `Mode 0` AS R2 IP NOTE.** CGH is FFT-bound (`INT8` beat R3 by `0.26 dB`). Volumetric Beer–Lambert (`2.47%` vs `5.36%` multiplicative FP16 at 1,024 steps) uses `Mode 0` (R2 real arithmetic, not complex R3) and must be benchmarked against `FP16 log-sum + exp` (`1.58%`) and full-frame Amdahl profiling before any hardware build. |
| **7** | **Scientific FNO / Static Whitening / Deconvolution** | **STOP** | **NICHE_ONLY** *(dynamic only)* | **`STOP` STATIC FNO/WHITENING · PARK DYNAMIC NICHE.** Per-mode INT8 (`0.60%`) beats R3 (`1.78%`) on FNO and power-of-two equalization (`0.70%–0.85%`) beats R3 (`1.96%–2.77%`) on static whitening. Only dynamically shifting opposing-scale reductions (`6.25×–13.88×` over grouped INT8) survive — wait for a partner's real recorded trace. |

---

## 5. Spend Discipline & Resource Allocation for Kartar AI Labs

- **Spend on R3 right now:** **`$0`** (unanimous across Claude, Codex, and Gemini — no R3 Tiny Tapeout, no R3 AWS F2, no R3 cloud GPU).
- **Primary focus (75%):** **`EML Certify`** (immediate revenue wedge, zero chip risk) + **`R2` Real-Log8** (same-die Log8 vs INT8 silicon power measurement + fair matched-LoRA FP8/INT8 and 4-bit-weight 7B/8B controls).
- **Bounded `$0` R3 research (25%):** Keep `R3-1b` frozen as a clean publishable Pareto benchmark (FP8-class routed silicon with `0` multipliers, `1.78×` area / `1.73×` energy / `2×` bandwidth vs `BF16×2`), run the `$0` small equal-byte complex-linear LM falsification test, and document Mode 0 Beer–Lambert volumetric transmittance as a short R2 IP note.
