# Pre-Registration: Glitch-Honest 4-Bit Silicon Shootout (`R2 Log4` vs Fair Non-Booth `W4-INT4` & `W4-FP4-E2M1`, Raw + Routed `g=32` Group Scaling)

**Timestamp:** Pre-registered before running any Yosys synthesis, OpenROAD P&R, or gate-level SDF simulation.
**Directory:** `experiments/r2_4bit_sdf_shootout/`
**Spend:** `$0` (100% local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`, Nangate45 45 nm, `PERIOD_NS = 5.0` = `200 MHz`).

---

## 1. Scientific Question

In Shot 2 v2 (`docs/research/R2_4WAY_POST_ROUTE_SILICON.md`), zero-multiplier `tile16_r2_dual_m4` (`3.2590 pJ/MAC` extracted-SDF) beat `tile16_w4int4_a8int8` (`3.4665 pJ/MAC`) by `-6.0%`. However, the adversarial review identified two critical omissions:

1. **Missing fair 4-bit baselines:** `tile16_w4int4_a8int8` was synthesized *with* Yosys `-booth` (which inflates glitch power on small `4×8` multipliers, just as it handicapped `4×4` FP8 before audit fix F4), and **OCP `W4-FP4-E2M1 × A8-FP8-E4M3`** (only a `4b × 2b` unsigned mantissa multiplier, without `-booth`) was never synthesized or routed.
2. **Missing physically routed `g=32` group-scaling hardware:** None of the Shot 2 v2 tiles physically routed per-group (`g=32`) rescale-accumulate hardware.

This pre-registered shootout tests both omissions head-to-head on identical Nangate45 post-route silicon with OpenRCX SPEF extraction and `write_sdf` + `iverilog -gspecify -ginterconnect -Ttyp` glitch-accurate VCD power.

---

## 2. Experimental Matrix (14 Routed `4×4` = 16-PE, `B=4` Weight-Sharing Tiles @ 200 MHz)

All tiles process **ONE shared heavy-tail Student-`t(df=4)` physical stimulus stream** (`seed = 20261224`, `512` cycles = `16` groups of `32` cycles, true per-row `g=32` peak normalization), encoded bit-accurately into each format:
- `Log8` activations (`x_log8.hex`), `Log4-Opt` (`w_log4_opt.hex`, `w_log4_in8.hex`), `Log4-step4` (`w_log4_step4.hex`)
- `INT8` activations (`x_int8.hex`), signed `INT4` `[-7..7]` weights (`w_int4.hex`)
- OCP `FP8-E4M3` activations (`x_fp8.hex`, peak `1.0 -> 448.0`), OCP `FP4-E2M1` weights (`w_fp4.hex`, `±{0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0}`, peak `1.0 -> 6.0`, including subnormals `±0.5`)
- Per-group shared 16-bit unsigned fixed-point scales (`scale_g32.hex`, 16 groups × 4 rows, derived from actual unnormalized group peaks `w_peak[g,r] * mean_c(x_peak[g,c])`) and 8-bit OCP MX E8M0 shift scales (`scale_e8m0.hex`)

### Suite A — Raw 16-PE Tiles (32-bit Accumulators, Matched to Shot 2 v2)

| Tile | Inner Mul | Yosys Flag | Notes |
|---|---:|---|---|
| `t16_r2_dual_m4` | `0` (`select -assert-none t:$mul t:$macc`) | *(none)* | Dual Log8/Log4 tile run in `w4_mode=1` (`w4_mode` live port) |
| `t16_r2_log4_opt` | `0` (`select -assert-none t:$mul t:$macc`) | *(none)* | Dedicated 4b Log4-Opt × 8b Log8 |
| `t16_r2_log4_step4` | `0` (`select -assert-none t:$mul t:$macc`) | *(none)* | Dedicated 4b Log4-step4 × 8b Log8 |
| `t16_w4int4_booth` | `16` (`4×8`) | `-booth` | Shot 2 v2 anchor (reproducibility check) |
| `t16_w4int4_nobooth` | `16` (`4×8`) | *(none)* | Fair non-Booth `W4-INT4 × A8-INT8` baseline |
| `t16_w4fp4_a8fp8` | `16` (`4×2`) | *(none)* | Fair non-Booth OCP `W4-FP4-E2M1 × A8-FP8-E4M3` (`mag = {p, 9'd0} >> k`, Q14-aligned 15b mag) |

### Suite B — Physically Routed `g=32` Fixed-Point Group-Scaling Tiles (PRIMARY GATE)

All 5 competitors instantiate the **EXACT same** 4-row shared `g32_row_rescaler` block (1 per row, 4 shared `24b signed × 16b unsigned` pipelined multipliers per tile, 4-cycle context-multiplexed drain after `group_done`, accumulating `prod >>> 12` into 16 running 32-bit cross-group `outer_acc` registers; inner group PEs use signed 24-bit `g_sum` accumulators, completely overflow-free for all 5 formats at `g=32`):

| Tile | Inner PE `$mul` | Outer `g32` `$mul` | Yosys Flag |
|---|---:|---:|---|
| `t16_r2_dual_m4_g32` | **`0`** (asserted) | `4` (asserted) | *(none)* |
| `t16_r2_log4_opt_g32` | **`0`** (asserted) | `4` (asserted) | *(none)* |
| `t16_r2_log4_step4_g32` | **`0`** (asserted) | `4` (asserted) | *(none)* |
| `t16_w4int4_nobooth_g32` | `16` | `4` | *(none)* |
| `t16_w4fp4_a8fp8_g32` | `16` | `4` | *(none)* |

### Suite B-E8M0 — Secondary Sensitivity (OCP MX E8M0 Power-of-2 Shift Scaling, Does Not Override Primary Gate)

Same 4-cycle multiplexed outer group-rescale pipeline, replacing the 16-bit fixed-point multiplier with an 8-bit E8M0 arithmetic right-shift (`0` outer multipliers), so `t16_r2_dual_m4_e8m0` has **`0 $mul` across the entire tile**:
- `t16_r2_dual_m4_e8m0` (`0` total `$mul`)
- `t16_w4int4_nobooth_e8m0` (`16` inner, `0` outer `$mul`)
- `t16_w4fp4_a8fp8_e8m0` (`16` inner, `0` outer `$mul`)

---

## 3. Pre-Registered Decision Rule

Let:
- $E_{\text{best-R2, g32}} = \min\big(E_{\text{SDF}}(\text{t16\_r2\_dual\_m4\_g32}),\; E_{\text{SDF}}(\text{t16\_r2\_log4\_opt\_g32})\big)$ (extracted-parasitic SDF `pJ/MAC` at `200 MHz`)
- $E_{\text{best-baseline, g32}} = \min\big(E_{\text{SDF}}(\text{t16\_w4fp4\_a8fp8\_g32}),\; E_{\text{SDF}}(\text{t16\_w4int4\_nobooth\_g32})\big)$

### Verdict Criteria

- **`PASS_4BIT_SILICON_WEDGE`**:
  1. **Integrity & Signoff Gate (ALL Suite A + Suite B tiles):** `0` DRC violations, `0` antenna violations, `Fmax >= 200.0 MHz` (both register-to-register and including ports), `0` unannotated VCD pins (both ZD and SDF), and `EXACT` bit-for-bit `FINAL_HASH` parity across `PYTHON_GOLDEN == RTL == ZD_GATES == SDF_GATES`.
  2. **Multiplier Gate:** `0 $mul` and `0 $macc` in all Suite A R2 tiles; `0 $mul` inside the 16 inner-loop R2 PEs and exactly `4` shared outer-group `$mul` cells in all Suite B R2 tiles.
  3. **Energy Wedge Gate (`>= 5.0%` SDF advantage):** At least one of `t16_r2_dual_m4_g32` or `t16_r2_log4_opt_g32` beats **BOTH** `t16_w4fp4_a8fp8_g32` AND `t16_w4int4_nobooth_g32` by **`>= 5.0%`** on extracted-SDF `pJ/MAC`:
     $$E_{\text{best-R2, g32}} \le 0.95 \times E_{\text{best-baseline, g32}}$$

- **`STOP_4BIT_SILICON_WEDGE`**:
  - Triggered if the Energy Wedge Gate fails (even if R2 beats only one baseline, or beats both by `< 5.0%`, or loses to either baseline) or if any signoff/parity/timing/multiplier gate fails. Exact measured numbers, Suite A raw deltas, `t16_r2_log4_step4_g32`, and Suite B-E8M0 sensitivity numbers will be reported honestly regardless of outcome.
