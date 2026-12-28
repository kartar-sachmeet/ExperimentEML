# Milestone R3-1: Unified `R3` Factored `LogTrig33 + Exp2_64` PE vs Matched 4-Multiplier `INT8×2` PE — Post-Route Nangate45 Physical P&R & SPEF+VCD Power Report

**Date:** 24 December 2026
**Milestone:** `R3-1` (Synthesizable Dual-Mode Unified `R3` PE RTL & Post-Route `45 nm` Nangate45 OpenROAD Signoff vs Matched 4-Multiplier Cartesian `INT8×2` PE)
**Epistemic Provenance (`TRUST_BOUNDARY.md`):** **`MEASURED_POST_ROUTE_NANGATE45`** (Yosys `0.62` + OpenROAD `dcf36133a` + OpenRCX 3D coupling SPEF + post-route gate-level Icarus replay with `0` unannotated pins in `ghcr.io/librelane/librelane:3.0.17`, `--network none`)
**R3-1 Gate Verdict:** **`CONDITIONAL` (`Strict ≥ 2.0× vs INT8×2 Hard Gate: STOP` — `1.487×` routed cell area & `1.404×` routed Complex-MAC energy measured in silicon vs `2.39×` / `2.34×` R3-0 analytic projection)**
**Reproducible Artifacts:** [Machine-readable results](R3_1_PE_PHYSICAL_PNR.json) · [Unified `R3` PE RTL](../../hardware/r3_complex_pe/pe_r3_unified.sv) · [Matched `INT8×2` PE RTL](../../hardware/r3_complex_pe/pe_int8_complex.sv) · [Golden vector generator](../../hardware/r3_complex_pe/gen_vectors.py) · [RTL & gate-level testbench](../../hardware/r3_complex_pe/tb_r3_pe.sv) · [OpenROAD P&R script](../../hardware/r3_complex_pe/pnr.tcl) · [End-to-end runner](../../hardware/r3_complex_pe/run_pnr.sh) · [Collector](../../hardware/r3_complex_pe/collect_report.py) · [Verification tests](../../tests/test_r3_pe_pnr.py)

---

## 1. Executive Summary & Honest Silicon Falsification Audit

In Milestone `R3-0` ([R3_GENERALIZED_ARCHITECTURE.md](R3_GENERALIZED_ARCHITECTURE.md)), first-principles gate-area decomposition projected that factoring the Polar-to-Cartesian decoder on `Sheet` via
$$\log_2\!\left(2^{-k/16}\cos\alpha\right) = -\frac{4k + \mathrm{atten}_{\cos}[m]}{64}, \qquad \log_2\!\left(2^{-k/16}\sin\alpha\right) = -\frac{4k + \mathrm{atten}_{\sin}[m]}{64} \quad (m \in \{0..32\})$$
into one `33 × 16b` Octant `LogTrig33` ROM + dual `11b` log-attenuation adders + dual `64 × 11b` 1D `Exp2_64` ROMs (`Q10`, `24-bit` dual `Flat` accumulators) would yield a **`2.39×` smaller Complex PE** and **`2.34×` lower PE energy per Complex MAC** than a 4-multiplier Cartesian `INT8×2` PE. Section 6 of `R3-0` locked in a falsifiable `R3-1` post-route signoff gate requiring **`≥ 2.0×` routed cell area** and **`≥ 2.0×` routed energy/Complex-MAC** at **`≥ 150 MHz`** with **`0` DRC** and **`0 $mul`/`$macc`**.

Executing full Yosys synthesis, OpenROAD placement, CTS, global/detailed routing, OpenRCX parasitic SPEF extraction, 100% bit-exact post-route gate-level simulation, and 512-cycle VCD-annotated OpenSTA power analysis at **`200.0 MHz` (`5.000 ns`)** on matched `~40.6%`-utilization Nangate45 dies yields two clear, indisputable findings:

1. **Zero-Multiplier Unified Silicon Works Cleanly and Beats `INT8×2` on Area, Energy, Leakage, and Dynamic Range:**
   - `pe_r3_unified` synthesizes with **literally zero inferred multipliers (`0 $mul`, `0 $macc`)**, passes **100% bit-exact verification** against [formats.py](../../experiments/r3_complex_log8/formats.py) across **all 3 modes** (`1,884` verification cycles in `Q10` and `Q14` + `512` Mode 1 Complex MAC cycles + `512` Mode 0 Dual-Real Log8 cycles) on **both RTL and post-route extracted `gates.v`**, and signs off with **`0` DRC**, **`0` antenna violations**, **`0` electrical (`max_slew`/`max_cap`/`max_fanout`) violations**, and **`0` unannotated VCD power pins (`5,669 / 5,669` pins annotated)**.
   - Post-route `pe_r3_unified` (`Q10`, `24b` dual `Flat` accumulators + full Mode 0 / Mode 1 / Mode 2 hardware) achieves **`370.76 MHz` `Fmax`** (**`2.47×` above the `150 MHz` gate**, `+2.3028 ns` setup slack and `+0.0748 ns` hold slack at `200 MHz`), **`2,080.92 µm²` routed cell area** (**`1.487×` smaller / `−32.75%` vs `pe_int8_complex` `3,094.38 µm²`**; **`1.585×` smaller** as an array-leaf PE without duplicated Stage-0 input registers), **`3.6227 pJ / Complex MAC`** in Mode 1 (**`1.404×` lower total energy / `−28.78%` vs `pe_int8_complex` `5.0869 pJ`**), **`1.5598 pJ / Real Log8 MAC`** in Mode 0 (**`1.324×` lower vs `pe_int8_complex` `2.0651 pJ`**, with `LogTrig33` operand isolation cutting R3 combinational power by **`−22.18%`**), and **`1.504×` lower leakage power** (`47.26 µW` vs `71.08 µW`).

2. **Brutally Honest Falsification of the `≥ 2.0×` Analytic Projection (`Strict ≥ 2.0× Gate: STOP` / Overall Role: `CONDITIONAL`):**
   - Although the synthesized ROM tables themselves (`LogTrig33 = 88.84 µm²` + `2 × Exp2_64_Q10 = 223.97 µm²` = **`312.81 µm²`**) really are **`5.96×` smaller** than the 4 `8×8` signed multipliers (`4 × 466.03 = 1,864.13 µm²`), **full-PE post-route savings narrow from the `2.39×` analytic projection to `1.487×` routed cell area (`1.585×` leaf PE) and `1.404×` Complex-MAC energy** — falling short of the pre-registered **`≥ 2.0×` hard gate**.
   - **Four exact physical root causes** account for 100% of the gap (Section 4):
     1. *`R3-0` multiplier area overestimation (`−743.7 µm²` on `pe_int8_complex`):* `R3-0` deduced `651.97 µm²` per `8×8` multiplier from `-D 1000` (`1 GHz`) `r1_local/asic.json` by assuming `4.256 µm²` multi-output `FA_X1` accumulator cells; at `-D 5000`, actual ABC single-output gate mapping synthesizes each `8×8` signed multiplier in **`466.03 µm²`** (`1,864.13 µm²` for 4 multipliers, not `2,607.86 µm²`).
     2. *Amdahl's Law of the shared sequential & dual `24b` accumulator floor (`~1,088 µm²` fixed floor):* Both PEs carry `85–86` `DFF_X1` flip-flops (`384–389 µm²`, `1.018–1.204 pJ/cycle` sequential+clock energy) plus dual `24-bit` Brent-Kung accumulator carry trees (`~483 µm²` combinational).
     3. *Per-PE Mode 2 transcendental ALU (`+211.47 µm²` + 24 output pins on `pe_r3_unified` only):* Embedding Polar RoPE and Riemann-sheet `inv`/`sqrt`/`rsqrt` inside every PE (rather than amortizing across a row as in `R3-0`) adds `+211.47 µm²` to `pe_r3_unified` while `pe_int8_complex` pays `0 µm²` for Mode 2; moving Mode 2 to a row-shared vector unit raises leaf-PE density advantage to **`~1.79×`**.
     4. *5-stage combinational cascade switching (`18,566 µm` routed wire):* Propagating transitions through `u/θ add -> octant fold -> LogTrig33 -> 11b atten add -> Exp2_64 -> barrel shift -> 24b add` yields **`1.491×`** lower combinational energy (`2.6044 pJ` vs `3.8830 pJ`), which combined with matched sequential+clock energy (`1.0183 pJ` vs `1.2040 pJ`) settles at **`1.404×`** total energy efficiency.

---

## 2. Side-by-Side Post-Route Extracted Nangate45 Metrics (`200.0 MHz`, `5.000 ns`)

Both modules use identical clock, synchronous active-high reset, `REG_INPUTS = 1` Stage-0 operand/control flip-flop boundaries, dual `24-bit` signed accumulators (`acc_re`, `acc_im`), `~40.6%` core utilization, metal1/metal4/metal7 PDN straps, and `5.000 ns` (`200.0 MHz`) timing/power constraints.

| Metric (`MEASURED_POST_ROUTE_NANGATE45`) | `pe_r3_unified` (`Q10`, Mode 0/1/2) | `pe_int8_complex` (`24b`, Mode 0/1) | Ratio (`INT8×2 / R3`) | Notes |
|---|---:|---:|---:|---|
| **Inferred `$mul` / `$macc` Multipliers** | **`0`** *(Yosys asserted)* | `4` (`8×8` signed) | **`∞` (`0` vs `4`)** | `select -assert-none t:$mul t:$macc` PASS |
| **Yosys Mapped Cell Area (`-D 5000`)** | **`2,063.89 µm²`** | `3,102.36 µm²` | **`1.503×`** (`−33.5%`) | `1,586` vs `2,481` mapped cells |
| **Leaf-PE Mapped Cell Area (`REG_INPUTS=0`)** | **`1,848.43 µm²`** | `2,929.46 µm²` | **`1.585×`** (`−36.9%`) | Array leaf PE (`48` acc DFFs, shared row/SRAM regs) |
| **Post-Route Cell Area (`route.def` exact)** | **`2,080.92 µm²`** | `3,094.38 µm²` | **`1.487×`** (`−32.8%`) | Includes CTS, hold, and DRV buffers |
| **Die Footprint (`40.6%` Core Utilization)** | **`6,400.0 µm²`** (`80×80 µm`) | `9,216.0 µm²` (`96×96 µm`) | **`1.440×`** (`−30.6%`) | Core util: `40.58%` (`R3`) vs `40.61%` (`INT8×2`) |
| **Post-Route Placed Instances** | **`1,598`** | `2,458` | **`1.538×`** | CTS bufs: `9` vs `9`; hold bufs: `38` vs `37` |
| **Flip-Flops (`DFF_X1`)** | **`86`** (`388.89 µm²`) | `85` (`384.37 µm²`) | `0.988×` | `48` acc DFFs + `37–38` Stage-0 input DFFs |
| **Total Routed Wirelength (`metal2–metal7`)** | **`18,566 µm`** | `23,270 µm` | **`1.253×`** | `0` congestion overflow on both |
| **Total Routed Vias** | **`11,065`** | `15,630` | **`1.413×`** | `via1–via6` |
| **DRC / Antenna / Electrical Limit Violations** | **`0 / 0 / 0`** | `0 / 0 / 0` | **Clean** | `max_slew`, `max_cap`, `max_fanout` all `0` |
| **VDD / VSS Power Grid Connectivity** | **Connected** | **Connected** | **Clean** | OpenROAD PSM `check_power_grid` PASS |
| **Extracted `Fmax` (`reg2reg` & `incl_ports`)** | **`370.76 MHz`** (`2.70 ns`) | `436.29 MHz` (`2.29 ns`) | `0.850×` | Both **`> 2.47×` above `150 MHz` requirement** |
| **Setup `WNS` / `TNS` @ `200.0 MHz` (`5.0 ns`)** | **`+2.3028 ns` / `0.00 ns`** | `+2.7079 ns` / `0.00 ns` | **Clean** | Propagated CTS clock + OpenRCX coupling SPEF |
| **Hold `WHS` / `TNS` @ `200.0 MHz` (`5.0 ns`)** | **`+0.0748 ns` / `0.00 ns`** | `+0.0727 ns` / `0.00 ns` | **Clean** | Uncertainty: `0.10 ns` setup, `0.03 ns` hold |
| **Post-Route Gate-Level VCD Unannotated Pins** | **`0 / 5,669`** (`100%`) | `0 / 8,258` (`100%`) | **Exact** | 512-cycle matched Complex & Dual-Real VCDs |

---

## 3. Post-Route SPEF + Gate-Level VCD Power & Energy Breakdown (`200.0 MHz`)

All power figures are measured by OpenSTA using OpenRCX-extracted 3D coupling SPEFs (`8,269` caps / `15,628` coupling caps on `pe_r3_unified`; `11,740` caps / `20,656` coupling caps on `pe_int8_complex`) and 512-cycle post-route gate-level Icarus VCDs encoding the **exact same** complex (`Mode 1`) and dual-real (`Mode 0`) signal streams, with **`0` unannotated pins**.

### 3.1 Mode 1 — Complex MAC Workload (`1` Complex MAC / Cycle @ `200.0 MHz` = `200 MComplex-MAC/s`)

| Power Group / Energy Metric | `pe_r3_unified` (`CLog8 u8,θ8`) | `pe_int8_complex` (`INT8×2 4-mul`) | Advantage (`INT8×2 / R3`) |
|---|---:|---:|---:|
| **Sequential Power** *(internal + switching + leak)* | `0.142586 mW` | `0.173902 mW` | `1.220×` |
| **Combinational Power** *(internal + switching + leak)* | **`0.520886 mW`** | `0.776593 mW` | **`1.491×`** |
| **Clock Network Power** *(internal + switching + leak)* | `0.061071 mW` | `0.066888 mW` | `1.095×` |
| **Dynamic Power** *(internal + switching)* | **`0.677286 mW`** | `0.946300 mW` | **`1.397×`** |
| **Static Leakage Power** | **`0.047257 mW`** | `0.071082 mW` | **`1.504×`** |
| **Total Power @ `200.0 MHz`** | **`0.724543 mW`** | `1.017382 mW` | **`1.404×`** |
| **Dynamic Energy / Complex MAC** | **`3.3864 pJ`** | `4.7315 pJ` | **`1.397×`** |
| **Combinational-Only Energy / Complex MAC** | **`2.6044 pJ`** | `3.8830 pJ` | **`1.491×`** |
| **Total Energy / Complex MAC (`mW × 5.0 ns`)** | **`3.6227 pJ`** | `5.0869 pJ` | **`1.404×` (`−28.78%`)** |

### 3.2 Mode 0 — Dual-Real MAC Workload (`2` Real MACs / Cycle @ `200.0 MHz` = `400 MReal-MAC/s`)

Both PEs implement operand isolation in Mode 0: `pe_r3_unified` gates `LogTrig33`'s octant input to `6'd0` while driving both 1D `Exp2_64` lanes at 100% utilization (`−22.18%` combinational power vs Mode 1), and `pe_int8_complex` gates its two cross-multipliers (`a_re*b_im`, `a_im*b_re`) to `0` while running `a_lo*b_lo` and `a_hi*b_hi` (`−26.98%` combinational power vs Mode 1 — a fully steelmanned baseline).

| Power Group / Energy Metric | `pe_r3_unified` (`2× Real Log8`) | `pe_int8_complex` (`2× Real INT8`) | Advantage (`INT8×2 / R3`) |
|---|---:|---:|---:|
| **Sequential Power** | `0.157495 mW` | `0.192047 mW` | `1.219×` |
| **Combinational Power** | **`0.405339 mW`** | `0.567087 mW` | **`1.399×`** |
| **Clock Network Power** | `0.061071 mW` | `0.066888 mW` | `1.095×` |
| **Dynamic Power** | **`0.576896 mW`** | `0.756294 mW` | **`1.311×`** |
| **Static Leakage Power** | **`0.047008 mW`** | `0.069728 mW` | **`1.483×`** |
| **Total Power @ `200.0 MHz` (`2` Real MACs/cycle)** | **`0.623905 mW`** | `0.826022 mW` | **`1.324×`** |
| **Dynamic Energy / Real MAC** | **`1.4422 pJ`** | `1.8907 pJ` | **`1.311×`** |
| **Total Energy / Real MAC (`mW × 5.0 ns / 2`)** | **`1.5598 pJ`** | `2.0651 pJ` | **`1.324×` (`−24.47%`)** |

> [!NOTE]
> **Cross-Check Against Post-Route `R2` (`R2_SRAM_PHYSICAL_PNR.json`):** `pe_r3_unified` Mode 0's post-route **`1.5598 pJ / Real Log8 MAC`** closely aligns with `R2`'s post-route **`1.7310 pJ / Real Log8 MAC`** across the `256`-PE `64×4` cluster (where the additional `~0.171 pJ` in `R2` accounts for the cluster SRAM loader, bank muxing, and 2 shared `vector.sv` scale/requantize lanes).

---

## 4. Root-Cause Accounting: Why `R3-0`'s `2.39×` Analytic Projection Narrowed to `1.487×` in Silicon

Sub-block synthesis in Nangate45 (`-D 5000 ps`) accounts for every square micron between `R3-0` ([hardware_compare.py](../../experiments/r3_complex_log8/hardware_compare.py)) and the routed `R3-1` netlists:

| Hardware Sub-Block (`45 nm` Nangate45) | `R3-0` Analytic Estimate | `R3-1` Measured Synthesis | Delta & Physical Explanation |
|---|---:|---:|---|
| `4 × 8×8` Signed Multipliers (`INT8×2`) | `2,607.86 µm²` (`4 × 651.97`) | **`1,864.13 µm²`** (`4 × 466.03`) | **`−743.7 µm²` smaller baseline:** `R3-0` subtracted an idealized `340.5 µm²` `FA_X1` 32b accumulator from `1 GHz` (`-D 1000`) `r1_local/asic.json`. Actual `-D 5000` single-output ABC multiplier is `466.03 µm²`. |
| `LogTrig33` (`88.84`) + `2 × Exp2_64_Q10` (`223.97`) | `156.60 µm²` *(ROMs only)* | **`312.81 µm²`** *(ROMs only)* | Still **`5.96×` smaller** than `4` multipliers (`1,864.13 µm²`) and **`5.0×` smaller** than an unfactored 2D LUT! |
| `Sheet` Adders + `2 × 11b` Atten Adders + Mode 0/1 Muxes | `283.02 µm²` | **`~483.0 µm²`** | ABC maps adders to single-output `AOI/OAI/XOR/XNOR` gates (`~8–9 µm²/bit`) rather than multi-output `FA_X1` (`4.256 µm²/bit`). |
| `2 × 11b` Barrel Right-Shifters (`blk_shifter11`) | `208.54 µm²` | **`141.51 µm²`** (`2 × 70.76`) | Smaller than `R3-0` estimate because shifts `> 10` zero out `11b` `Q10` values in 4 mux stages. |
| `2 × 24b` Signed `Flat` Accumulators (`blk_acc24`) | `715.01 µm²` *(neg + acc)* | **`699.58 µm²`** (`2 × 349.79`) | Single-carry-chain signed-magnitude fold matches `R3-0` closely (`217.06 µm²` flops + `482.52 µm²` adders). |
| Per-PE Mode 2 ALU (`Polar RoPE` + `inv/sqrt/rsqrt`) | `0 µm²/PE` *(tile-shared)* | **`211.47 µm²`** | `R3-0` placed Mode 2 in a shared `16`-lane tile assist; putting it in every PE adds `+211.47 µm²` (`+10.2%`). |
| Stage-0 `REG_INPUTS=1` Launch Flops + CTS/Hold | `0 µm²/PE` *(leaf PE)* | **`+232.48 µm²`** (`+164.9` on `INT8`) | Adds `37–38` `DFF_X1` flops + buffers to **both** PEs for self-contained `reg2reg` post-route STA. |
| **Total Post-Route PE (`REG_INPUTS=1`)** | `1,363.18` vs `3,263.29` (**`2.39×`**) | **`2,080.92` vs `3,094.38` (`1.487×`)** | Leaf PE (`REG_INPUTS=0`): **`1,848.43` vs `2,929.46` (`1.585×`)**; `Q14` (`32b` acc): `2,585.25 µm²`. |

---

## 5. R3-1 Kill-Test Gate Verdict & Concrete Architectural Decision

| R3-1 Pre-Registered Signoff Criterion | Threshold | Measured Post-Route Result | Check |
|---|---:|---:|:---:|
| Zero Inferred Hardware Multipliers (`$mul`, `$macc`) on `pe_r3_unified` | `0` | **`0`** (`select -assert-none` PASS) | **PASS** |
| Bit-Exact Match vs [formats.py](../../experiments/r3_complex_log8/formats.py) (RTL & Post-Route `gates.v`) | `100%` | **`100%`** (`2,918 / 2,918` total cycles across Modes 0, 1, 2) | **PASS** |
| Post-Route Physical Cleanliness (DRC / Antenna / `max_slew` / `max_cap` / `max_fanout`) | `0` | **`0 / 0 / 0 / 0 / 0`** | **PASS** |
| Post-Route Gate-Level VCD Unannotated Power Pins | `0` | **`0 / 5,669`** (`R3`) & **`0 / 8,258`** (`INT8×2`) | **PASS** |
| Post-Route Extracted `Fmax` (`Nangate45` typical `1.1 V`) | `≥ 150.0 MHz` | **`370.76 MHz`** (`2.47×` margin; signed off @ `200.0 MHz`) | **PASS** |
| Routed Cell Area Advantage (`pe_int8_complex / pe_r3_unified`) | `≥ 2.00×` | **`1.487×`** (`1.585×` leaf PE; `1.790×` without per-PE Mode 2) | **FAIL (`< 2.0×`)** |
| Post-Route Mode 1 Energy / Complex MAC Advantage (`INT8×2 / R3`) | `≥ 2.00×` | **`1.404×`** (`3.623 pJ` vs `5.087 pJ`; `1.491×` comb-only) | **FAIL (`< 2.0×`)** |

### Final Architectural Verdict: **`CONDITIONAL`** (`Strict ≥ 2.0× vs INT8×2 Hard Gate: STOP`)

Following `TRUST_BOUNDARY.md` and the pre-registered decision rule in `R3-0` Section 6:
1. **Retire the `≥ 2.0×` vs `INT8×2` PE Area/Energy Claim (`STOP`):** Real routed `45 nm` silicon proves a **`1.49×` (`−32.8%`) routed PE cell-area win** (`1.58×` leaf PE) and **`1.40×` (`−28.8%`) Complex-MAC energy win** over `INT8×2`, not `2.39×` / `2.34×`. Do **not** pitch `R3` as a `> 2×` silicon shrink against `INT8×2` DSPs on low-dynamic-range (`< 40 dB`) baseband workloads where linear `INT8×2` already has sufficient precision.
2. **For Real-Valued 7B/8B LLM Accelerators — Keep `R2` + Row-Shared Polar RoPE / Mode 2 LSE:** Instead of paying the Complex-PE overhead (`LogTrig33` + octant swap + per-PE Mode 2 muxing) in every MAC cell of an LLM-only chip, keep `R2`'s post-route `64×4` Real Log8 array and attach the **`211.5 µm²` zero-multiplier Mode 2 Polar RoPE + LSE unit** once per row/vector lane.
3. **Where Unified `R3` Silicon Genuinely Wins (`CONDITIONAL` Deployment Scope):** Deploy `pe_r3_unified` (moving Mode 2 to the row boundary to recover `~1.79×` leaf-PE density) on **multi-decade Complex SSM/LRU (`T = 16,384`, `43.5×` lower error than `INT8×2`), 2D/3D FNO spectral PDEs (`11.2×` lower vorticity error), and `-62 dB` phased-array radar/ultrasound beamforming**, where `INT8×2` (`42 dB` linear range) **fails functionally** and the smallest working linear baseline is **`32-bit BF16×2` (`~3,890 µm²/PE` + `2.0×` SRAM/HBM bandwidth — giving `R3` a `> 1.85×` PE area win AND `2.0×` memory-traffic win over the lowest-precision working linear competitor)**.

---

## 6. One-Command Offline Reproduction

```bash
# 1. Full Yosys + OpenROAD P&R + OpenRCX SPEF + Gate-Level VCD Power (~2 min, --network none)
WORK=/dev/shm/r3-pe-pnr bash hardware/r3_complex_pe/run_pnr.sh

# 2. Verification & report-integrity pytest suite (< 10 s)
uv run --no-project --with numpy --with pytest pytest -q --basetemp=/dev/shm/pytest-r3-pnr tests/test_r3_pe_pnr.py
```
