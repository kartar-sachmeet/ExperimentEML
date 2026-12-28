# Glitch-Honest 4-Bit Silicon Shootout (`R2 Log4` vs Fair Non-Booth `W4-INT4` & `W4-FP4-E2M1`, Raw + Routed `g=32` Group Scaling)

**Date:** 2026-12-25 · **Spend:** **`$0`** (100% local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`, Nangate45 45 nm, `200 MHz`)
**Pre-Registered Verdict:** **`STOP_4BIT_SILICON_WEDGE`**
**Artifacts:** [Pre-Registration](../../experiments/r2_4bit_sdf_shootout/PREREGISTRATION.md) · [Machine-Readable Ledger](R2_4BIT_SDF_SHOOTOUT.json) · [RTL](../../experiments/r2_4bit_sdf_shootout/tiles_4bit.sv) · [Golden Model](../../experiments/r2_4bit_sdf_shootout/model.py) · [Runner](../../experiments/r2_4bit_sdf_shootout/run_shootout.sh)

---

## 1. Pre-Registered Decision Gate Evaluation

- **Verdict:** **`STOP_4BIT_SILICON_WEDGE`**
- **Best R2 (`g=32`) candidate** (`Dual-Log4` / `Log4-Opt`): `t16_r2_log4_opt_g32` = **`4.3627 pJ/MAC`** (extracted-SDF)
- **Best fair 4-bit baseline (`g=32`)**: `t16_w4fp4_a8fp8_g32` = **`3.4912 pJ/MAC`** (extracted-SDF)
- **Pre-registered `>= 5.0%` threshold:** `<= 3.3167 pJ/MAC`
- **Measured delta vs best baseline (`g=32`):** **`+24.96%`** (`+24.96%` vs `W4-FP4-E2M1 × A8-FP8`, `+13.75%` vs non-Booth `W4-INT4 × A8-INT8`)
- **Signoff gates:** Integrity=`True` (`0` DRC, `0` antenna, `0` unannotated VCD pins, `EXACT` Python==RTL==ZD==SDF), Timing `>=200 MHz`=`True`, Multiplier assertions=`True`, Energy wedge `>=5%`=`False`.

---

## 2. Suite A — Raw 16-PE Tiles (32-bit Accumulators, `200 MHz`, Nangate45)

| Tile | Yosys Opt | `$mul` | Area (`µm²`) | Area/PE | FFs | `Fmax` (`MHz`) | ZD `pJ/MAC` | **SDF `pJ/MAC`** | Glitch `×` | vs Non-Booth INT4 (SDF) | vs FP4×FP8 (SDF) | Signoff |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `t16_r2_dual_m4` | `none` | `0` | `13,113` | `819.6` | `599` | `397.86` | `1.4831` | **`3.2427`** | `2.19×` | `+11.62%` | `+33.00%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_r2_log4_opt` | `none` | `0` | `12,909` | `806.8` | `570` | `441.54` | `1.4843` | **`3.4171`** | `2.30×` | `+17.63%` | `+40.15%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_r2_log4_step4` | `none` | `0` | `12,738` | `796.1` | `562` | `423.58` | `1.4427` | **`3.5081`** | `2.43×` | `+20.76%` | `+43.89%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4int4_booth` | `-booth` | `16` | `11,806` | `737.9` | `562` | `447.21` | `1.2762` | **`3.3978`** | `2.66×` | `+16.96%` | `+39.36%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4int4_nobooth` | `none` | `16` | `11,982` | `748.9` | `562` | `433.79` | `1.2660` | **`2.9050`** | `2.29×` | `+0.00%` | `+19.15%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4fp4_a8fp8` | `none` | `16` | `11,401` | `712.6` | `562` | `451.22` | `1.1652` | **`2.4381`** | `2.09×` | `-16.07%` | `+0.00%` | `DRC=0, ANT=0, EXACT, unann=0` |

### Suite A Key Findings
- **Booth vs Non-Booth `W4-INT4 × A8-INT8`:** Removing `-booth` changes `W4-INT4` SDF energy from `3.3978` to **`2.9050 pJ/MAC`** (`-14.50%`), ZD from `1.2762` to `1.2660 pJ/MAC`, and area from `11,806` to `11,982 µm²`.
- **Fair OCP `W4-FP4-E2M1 × A8-FP8-E4M3` (no `-booth`):** `11,401 µm²`, `451.22 MHz`, ZD `1.1652`, SDF **`2.4381 pJ/MAC`** (`2.09×`).
- **R2 4-bit raw SDF deltas:** `t16_r2_dual_m4` is `+11.62%` vs non-Booth INT4 and `+33.00%` vs FP4×FP8; `t16_r2_log4_opt` is `+17.63%` vs non-Booth INT4 and `+40.15%` vs FP4×FP8; `t16_r2_log4_step4` is `+20.76%` vs non-Booth INT4 and `+43.89%` vs FP4×FP8.

---

## 3. Suite B — Physically Routed `g=32` Group-Scaling Tiles (PRIMARY GATE, 16-bit Fixed-Point Shared Row Rescalers)

Every tile in Suite B routes the **exact same** 4-row shared `g32_row_rescaler` (1 shared `24b×16b` pipelined multiplier per row = `4` outer `$mul` cells total, 4-cycle multiplexed drain per 32-cycle group into 16 running 32-bit cross-group `outer_acc` registers). Inner PEs use overflow-free signed 24-bit `g_sum` accumulators (`0` inner `$mul` asserted in all three R2 tiles).

| Tile | Inner+Outer `$mul` | Area (`µm²`) | Area/PE | FFs | `Fmax` (`MHz`) | ZD `pJ/MAC` | **SDF `pJ/MAC`** | Exact Active SDF `pJ/MAC`† | Glitch `×` | vs Non-Booth INT4 `g32` | vs FP4×FP8 `g32` | Signoff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `t16_r2_dual_m4_g32` | `0 + 4` | `34,939` | `2183.7` | `1701` | `419.36` | `2.3188` | **`4.5303`** | `4.6630` | `1.95×` | `+18.12%` | `+29.76%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_r2_log4_opt_g32` | `0 + 4` | `34,445` | `2152.8` | `1672` | `442.93` | `2.2710` | **`4.3627`** | `4.4905` | `1.92×` | `+13.75%` | `+24.96%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_r2_log4_step4_g32` | `0 + 4` | `34,546` | `2159.1` | `1664` | `452.54` | `2.2919` | **`4.6284`** | `4.7640` | `2.02×` | `+20.68%` | `+32.57%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4int4_nobooth_g32` | `16 + 4` | `33,708` | `2106.8` | `1664` | `453.61` | `2.1121` | **`3.8354`** | `3.9477` | `1.82×` | `+0.00%` | `+9.86%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4fp4_a8fp8_g32` | `16 + 4` | `33,055` | `2065.9` | `1664` | `436.87` | `1.9912` | **`3.4912`** | `3.5935` | `1.75×` | `-8.97%` | `+0.00%` | `DRC=0, ANT=0, EXACT, unann=0` |

*†`Exact Active SDF pJ/MAC = (P_W * T_sim_s * 1e12) / 8192` divides total simulation energy across the exact `512 × 16 = 8,192` MACs (removing any idle flush-cycle dilution when comparing Suite B vs Suite A). Relative `%` deltas within Suite B are identical under both definitions.*

### Suite B Group-Scaling Hardware Overhead (`*_g32` vs Suite A Raw, Exact Active SDF `pJ/MAC`)
- `t16_r2_dual_m4_g32` vs `t16_r2_dual_m4`: area `+21,826 µm²` (`+166.45%`), exact active SDF `+1.3633 pJ/MAC` (`+41.32%`).
- `t16_w4int4_nobooth_g32` vs `t16_w4int4_nobooth`: area `+21,726 µm²` (`+181.32%`), exact active SDF `+0.9916 pJ/MAC` (`+33.54%`).
- `t16_w4fp4_a8fp8_g32` vs `t16_w4fp4_a8fp8`: area `+21,654 µm²` (`+189.93%`), exact active SDF `+1.1125 pJ/MAC` (`+44.84%`).

---

## 4. Suite B-E8M0 — Secondary Sensitivity (OCP MX E8M0 Power-of-2 Shift Scaling, `0` Outer Multipliers)

Replacing the 4 shared 16-bit fixed-point rescale multipliers with 8-bit E8M0 shift-scalers keeps `t16_r2_dual_m4_e8m0` **100% multiplier-free (`0 $mul` total)** across the entire routed tile (secondary sensitivity; does not override the primary Suite B verdict):

| Tile | Total `$mul` | Area (`µm²`) | FFs | `Fmax` (`MHz`) | ZD `pJ/MAC` | **SDF `pJ/MAC`** | Glitch `×` | vs Non-Booth INT4 E8M0 | vs FP4×FP8 E8M0 | Signoff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `t16_r2_dual_m4_e8m0` | `0` | `23,712` | `1585` | `430.13` | `2.0788` | **`3.9489`** | `1.90×` | `+22.44%` | `+36.58%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4int4_nobooth_e8m0` | `16` | `22,401` | `1548` | `504.97` | `1.8676` | **`3.2251`** | `1.73×` | `+0.00%` | `+11.55%` | `DRC=0, ANT=0, EXACT, unann=0` |
| `t16_w4fp4_a8fp8_e8m0` | `16` | `21,803` | `1548` | `485.66` | `1.7654` | **`2.8912`** | `1.64×` | `-10.35%` | `+0.00%` | `DRC=0, ANT=0, EXACT, unann=0` |

- **E8M0 sensitivity deltas:** `t16_r2_dual_m4_e8m0` (`0 $mul` total) is `+22.44%` vs `t16_w4int4_nobooth_e8m0` and `+36.58%` vs `t16_w4fp4_a8fp8_e8m0`.

---

## 5. Physical Root-Cause Diagnosis & Honest Engineering Takeaway

1. **Shot 2 v2's apparent `-6.0%` 4-bit SDF win was a `-booth` artifact:** Removing Yosys `-booth` from the small `4×8` multiplier (`t16_w4int4_nobooth`) cuts extracted-SDF energy by **`-14.50%`** (`3.3978 -> 2.9050 pJ/MAC`), flipping non-Booth `W4-INT4 × A8-INT8` cleanly ahead of all three R2 4-bit tiles (`R2` is `+11.62%` to `+20.76%` higher raw, and `+13.75%` to `+20.68%` higher with `g=32` scaling).
2. **OCP `W4-FP4-E2M1 × A8-FP8-E4M3` (no `-booth`) dominates every 4-bit silicon metric across all three suites:** A `4b × 2b` unsigned mantissa multiply reduces to a single 5-bit partial-product add (`mw[0]*mx + (mw[1]*mx)<<1`), and shifting its 6-bit product into Q14 is smaller and glitches less (`2.09×` raw / `1.75×` `g32` / `1.64×` `E8M0`) than R2's 7-bit log-sum adder + 8-entry 15-bit `2^(-k/8)` LUT + 15-bit barrel shifter. Consequently, `W4-FP4-E2M1 × A8-FP8` beats the best R2 4-bit tile by **`-24.8%`** raw (`2.4381` vs `3.2427`), **`-20.0%`** with `g=32` fixed-point rescalers (`3.4912` vs `4.3627`, i.e., R2 is **`+24.96%` worse**), and **`-26.8%`** with OCP MX E8M0 shift-scalers (`2.8912` vs `3.9489`, i.e., R2 is **`+36.58%` worse**).
3. **Routed `g=32` group-scaling cost is uniform and material:** Adding real `g=32` fixed-point rescale hardware adds `~21.7k µm²` (`+166%–190%` at 16-PE tile scale, dominated by `16×24b` capture FFs, `16×32b` outer accumulators, and `4×(24b×16b)` row multipliers) and `+0.99–1.36 pJ/MAC` active SDF energy across all formats. Switching to E8M0 shift-scaling cuts that overhead roughly in half (`~10.5k µm²`, `+0.49–0.75 pJ/MAC`) and keeps `t16_r2_dual_m4_e8m0` at `0 $mul` total, yet `W4-FP4-E2M1 × A8-FP8` remains the decisive winner.
4. **Pre-registered conclusion (`STOP_4BIT_SILICON_WEDGE`):** Do **not** pitch standalone 4-bit `R2 Log4` as a lower-energy or smaller 4-bit silicon MAC than `W4-FP4-E2M1 × A8-FP8` or non-Booth `W4-INT4 × A8-INT8`. Any case for `R2 Log4` must rest on its separate **7B/8B quantization accuracy** (`docs/research/R2_7B_LOG4_HELDOUT.md`), **NASA SEU resilience** (`docs/research/R2_SPACEX_SEU_AND_EDGE_BENCH.md`), or **dual-mode reuse** on an 8-bit `R2 Log8` core — not standalone 4-bit compute pJ/MAC.

---

## 6. Methodology & Reproducibility Verification

- **Technology & Tools:** Nangate45 45 nm (`$HOME/.local/share/r1-array/20261219-eco3`), Docker `ghcr.io/librelane/librelane:3.0.17` (`--network none`), Yosys + ABC (`-D 5000`), OpenROAD full P&R (`hardware/r3_complex_pe/pnr.tcl`, `PERIOD_NS=5.0`), OpenRCX SPEF extraction, `write_sdf -divider / -include_typ`, `iverilog -gspecify -ginterconnect -Ttyp`, OpenROAD `report_power -digits 6`.
- **Parity & Annotation:** Every single tile verified `EXACT` across Python golden model == RTL == post-route zero-delay gates == post-route extracted-SDF gates, with `0` DRC violations, `0` antenna violations, and `0` unannotated VCD pins.
- **Disclosure (matching Shot 2 v2):** 100% of extracted cell `IOPATH` delays back-annotated cleanly via `cells_specify.v`; Icarus Verilog VPI skips some multi-fanout `INTERCONNECT` arcs (same SDF methodology across all 14 tiles).

### Shot 2 v2 Reproducibility Anchor Check (Suite A)

| Tile | Shot 2 v2 Area (`µm²`) | Our Area (`µm²`) | Shot 2 v2 ZD (`pJ`) | Our ZD (`pJ`) | Shot 2 v2 SDF (`pJ`) | Our SDF (`pJ`) |
|---|---:|---:|---:|---:|---:|---:|
| `t16_r2_dual_m4` | `13,283` | `13,113` | `1.4994` | `1.4831` | `3.2590` | `3.2427` |
| `t16_r2_log4_opt` | `13,181` | `12,909` | `1.4971` | `1.4843` | `3.4618` | `3.4171` |
| `t16_r2_log4_step4` | `12,898` | `12,738` | `1.4555` | `1.4427` | `3.4119` | `3.5081` |
| `t16_w4int4_booth` | `11,750` | `11,806` | `1.2670` | `1.2762` | `3.4664` | `3.3978` |
