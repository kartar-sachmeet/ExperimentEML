# Track 3: `R2_Log8_z127` / `Log4_z7` radiation-hard RTL, SEU shootout, and the Tiny Tapeout IHP 27a PIO+DMA kit

- **Date:** 2026-12-28. **Spend:** $0.
- **Status:** corrected after the cross-family audit in [AUDIT_R2_TRACK3_CLAUDE.md](AUDIT_R2_TRACK3_CLAUDE.md). All numbers below were regenerated from the fixed RTL and kit.
- **Ledger:** [R2_RADHARD_RTL_AND_TT_PIO.json](R2_RADHARD_RTL_AND_TT_PIO.json)
- **Code:** [`experiments/r2_radhard_rtl/`](../../experiments/r2_radhard_rtl/), [`pio_bringup/`](../../hardware/tt_r1_log8_reuse/host/pio_bringup/), [tests](../../tests/test_r2_radhard_rtl.py)

## Gate

> Does `R2_Log8_z127` + scale ECC still beat `INT8_SM` + scale ECC at 90% sparsity once IHP SG13G2 130 nm area, energy and full-state upsets are charged?

**Verdict: `PARTIAL_AREA_AND_SPARSE_WEIGHT_SEU_ONLY`** (was `CONDITIONAL_PASS_NEEDS_ACC_ECC`).

| Leg | Result |
|---|---|
| Area | **Yes.** -13.95% vs INT8 (about -12% vs INT8 built with `-booth`, which suits INT8 better here) |
| 90%-sparse weight upsets, BER 1e-2 | **Yes.** INT8 has 1.32x the NRMSE (95% CI 1.28 to 1.36, 40,000 trials). The 1.57x seen in the 1,000-trial RTL run was a favourable draw |
| Power at 90% sparsity | **No.** With real operand activity R2 draws **+11.6%** vs INT8. The -6.15% result assumes every net toggles at 0.2 |
| Full state | **No.** Upsets in the unprotected `acc_reg` crash about 13% of trials on every tile |
| Dense weights | **No.** INT8 has 12% lower NRMSE, and the shortest critical path |

**Against FP8-E4M3 (saturating), R2 has no area, power or SEU advantage.** Area is a tie, the sparse weight NRMSE ratio is 1.004 (CI 0.999 to 1.009), and R2 draws 11.6% more power at 90% sparsity and 13% more when dense. "Zero multipliers" is true of the netlist but buys nothing measurable against a 4x4 multiplier here.

## Part A: RTL and silicon estimates

Each tile has 16 lanes, two 16-weight banks, one activation register stage, a 32-bit accumulator and an FP16 scale protected by Hamming(22,16).

**ECC behaviour (exhaustive in iverilog).** 22/22 single upsets corrected and 231/231 double upsets detected, on 8 data patterns. On an uncorrectable error the decoder now outputs scale 0. Of 1,540 triple upsets, 488 are flagged and 1,052 miscorrect silently, which SEC-DED cannot prevent.

**Clean parity.** 0 mismatches in 256 trials on all 6 tiles.

### IHP SG13G2 130 nm, post-global-route estimates

Yosys 0.69 and OpenROAD: floorplan, placement, CTS and **global route only**. There was no detailed route, DRC, LVS, power grid or hold check. Typical corner, 50 MHz. Power uses a uniform 0.2 toggle rate.

| Module | 0 `$mul` | Cells (FFs) | Synth area (um²) | Routed-estimate area (um²) | Critical period (ns) | Power (mW) |
|---|:---:|---:|---:|---:|---:|---:|
| `tile_r2_log4_z7` | yes | 5,560 (313) | 71,256 | 75,492 | 11.62 | 2.083 |
| `tile_r2_log8_z127` | yes | 5,938 (441) | 81,234 | 86,131 | 12.17 | 2.518 |
| `tile_fp8_sat_ecc` | no | 6,379 (441) | 82,075 | 86,596 | 11.79 | 2.502 |
| `tile_int8_sm_ecc` | no | 7,627 (441) | 95,474 | 100,093 | 10.68 | 2.683 |
| `tile_r2_log8_z127_noecc` | yes | 5,742 (435) | 78,890 | 83,834 | 11.07 | 2.462 |
| `hamming22_16_unit` | yes | 252 (22) | 3,565 | 3,803 | 5.21 | 0.123 |

Scale ECC adds +2,297 um² (2.74%), +6 FFs and +0.057 mW in the tile.

**Noise floor.** Reading one extra unused source file moved area by up to 0.5% and the critical period by up to 3%. Differences of that size, including every R2 vs FP8 area and Fmax gap, are ties.

### Synthesis fairness checks

| Variant | FFs | Area (um²) | Power (mW) | Critical period (ns) |
|---|---:|---:|---:|---:|
| `int8_base` | 441 | 100,583 | 2.687 | 10.60 |
| `int8_tight` | 441 | 100,316 | 2.682 | 10.17 |
| `int8_booth` | 441 | 98,077 | 2.643 | 10.87 |
| `int8_tight_booth` | 441 | 97,872 | 2.650 | 11.08 |
| `r2_base` | 441 | 86,389 | 2.518 | 11.79 |
| `r2_tight` | 441 | 85,808 | 2.508 | 11.90 |
| `r2_accecc` | 448 | 89,766 | 2.571 | 12.04 |
| `fp8_base` | 441 | 86,676 | 2.490 | 11.80 |
| `fp8_booth` | 441 | 90,450 | 2.558 | 12.80 |

`tight` trims lane and adder-tree widths to what each format needs. `r2_accecc` stores the accumulator as a Hamming(39,32) word.

### Power with real operands, and 40,000-trial SEU

Gate-level zero-delay VCD on the synthesized netlist, every pin annotated, three seeds that agree within 0.7%. It omits glitches and the clock tree. SEU columns are weight-only NRMSE at BER 1e-2.

| Format | Dense (mW) | 90% sparse (mW) | Sparse NRMSE | Dense NRMSE |
|---|---:|---:|---:|---:|
| `r2_log8_z127` | 2.429 | 1.946 | 0.2583 | 0.2743 |
| `fp8_sat` | 2.151 | 1.744 | 0.2593 | 0.2774 |
| `int8_sm` | 2.449 | 1.744 | 0.3408 | 0.2416 |
| `r2_log4_z7` | 1.987 | 1.575 | 0.3058 | 0.2415 |

R2 costs more on sparse weights because its zero code is all ones: a zero weight still drives the `mx + mw` adder and the coefficient mux, and only the final mask removes the result. Gating the lane inputs on zero is the obvious next experiment.

`Log4_z7` draws the least power, but it stores 4-bit weights and has the largest clean quantization error (0.057 vs 0.006 for INT8), so it is not an equal-precision comparison.

### Why FP8 ties: largest weight reachable from the zero code, as a fraction of peak

| Format | 1 flip | 2 flips | 3 flips |
|---|---:|---:|---:|
| `r2_log8_z127` | 0.00421 | 0.06812 | 0.27258 |
| `fp8_sat` | 0.00446 | 0.07143 | 0.28571 |
| `int8_sm` | 0.50394 | 0.75591 | 0.88189 |
| `r2_log4_z7` | 0.42041 | 0.70709 | 1.0 |

FP8's `0x00` has the same small-exponent protection as `0x7F` in Log8. Moving the zero code fixes legacy Log8 (`z0`), and it does not beat FP8.

### RTL fault injection (1,000 trials per point)

Flips are XORed into `w_bank0/1`, the scale register and `acc_reg`. "Full state" means those registers, 310 of 441 FFs. The 128 activation and 3 control FFs are not hit in this run; the audit probe covers `x_s` and finds the same ranking pattern as dense weights, with INT8 best. Each bit has equal BER, so `Log4` sees half as many weight upsets. A crash is an error above 5x the clean RMS.

| Weights | Scope @ BER | Tile | NRMSE | NRMSE (non-crash) | Median | p99 | Crash |
|---|---|---|---:|---:|---:|---:|---:|
| sparse_90 | weights_only @ 1e-03 | `tile_r2_log8_z127` | 0.01795 | 0.018 | 0.00000 | 0.04872 | 0.0% |
| sparse_90 | weights_only @ 1e-03 | `tile_fp8_sat_ecc` | 0.01895 | 0.019 | 0.00000 | 0.05227 | 0.0% |
| sparse_90 | weights_only @ 1e-03 | `tile_r2_log4_z7` | 0.1386 | 0.139 | 0.00000 | 0.4009 | 0.0% |
| sparse_90 | weights_only @ 1e-03 | `tile_int8_sm_ecc` | 0.1031 | 0.103 | 0.00000 | 0.4895 | 0.0% |
| sparse_90 | weights_only @ 1e-03 | `tile_r2_log8_z127_noecc` | 0.01795 | 0.018 | 0.00000 | 0.04872 | 0.0% |
| sparse_90 | weights_only @ 1e-03 | `tile_r2_log8_z0_ecc` | 0.2858 | 0.286 | 0.00000 | 1.194 | 0.0% |
| sparse_90 | weights_only @ 1e-02 | `tile_r2_log8_z127` | 0.2204 | 0.220 | 0.00007 | 1.075 | 0.0% |
| sparse_90 | weights_only @ 1e-02 | `tile_fp8_sat_ecc` | 0.222 | 0.222 | 0.00011 | 1.138 | 0.0% |
| sparse_90 | weights_only @ 1e-02 | `tile_r2_log4_z7` | 0.3359 | 0.282 | 0.03766 | 1.158 | 0.1% |
| sparse_90 | weights_only @ 1e-02 | `tile_int8_sm_ecc` | 0.3456 | 0.346 | 0.07147 | 1.588 | 0.0% |
| sparse_90 | weights_only @ 1e-02 | `tile_r2_log8_z127_noecc` | 0.2204 | 0.220 | 0.00007 | 1.075 | 0.0% |
| sparse_90 | weights_only @ 1e-02 | `tile_r2_log8_z0_ecc` | 0.7847 | 0.763 | 0.24706 | 2.801 | 0.1% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_r2_log8_z127` | 0.338 | 0.279 | 0.00003 | 1.406 | 0.1% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_fp8_sat_ecc` | 0.3375 | 0.278 | 0.00008 | 1.416 | 0.1% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_r2_log4_z7` | 0.3792 | 0.343 | 0.03895 | 1.576 | 0.1% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_int8_sm_ecc` | 0.429 | 0.381 | 0.06315 | 1.443 | 0.1% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_r2_log8_z127_noecc` | 1,876 | 0.340 | 0.00017 | 15.12 | 1.4% |
| sparse_90 | weights_and_scale @ 1e-02 | `tile_r2_log8_z0_ecc` | 0.7759 | 0.750 | 0.26912 | 2.815 | 0.1% |
| sparse_90 | full_state @ 1e-02 | `tile_r2_log8_z127` | 2.762e+04 | 0.539 | 0.00162 | 1.438e+05 | 13.1% |
| sparse_90 | full_state @ 1e-02 | `tile_fp8_sat_ecc` | 9,019 | 0.410 | 0.00141 | 4.695e+04 | 12.4% |
| sparse_90 | full_state @ 1e-02 | `tile_r2_log4_z7` | 2.75e+04 | 0.545 | 0.08868 | 1.431e+05 | 13.3% |
| sparse_90 | full_state @ 1e-02 | `tile_int8_sm_ecc` | 2.807e+04 | 0.608 | 0.11313 | 1.461e+05 | 13.1% |
| sparse_90 | full_state @ 1e-02 | `tile_r2_log8_z127_noecc` | 2.885e+04 | 0.571 | 0.00354 | 2.313e+05 | 14.5% |
| sparse_90 | full_state @ 1e-02 | `tile_r2_log8_z0_ecc` | 2.762e+04 | 0.842 | 0.39637 | 1.438e+05 | 13.4% |
| dense | weights_only @ 1e-02 | `tile_r2_log8_z127` | 0.2629 | 0.263 | 0.08229 | 0.9717 | 0.0% |
| dense | weights_only @ 1e-02 | `tile_fp8_sat_ecc` | 0.2646 | 0.265 | 0.08389 | 0.9815 | 0.0% |
| dense | weights_only @ 1e-02 | `tile_r2_log4_z7` | 0.2469 | 0.247 | 0.05326 | 1.07 | 0.0% |
| dense | weights_only @ 1e-02 | `tile_int8_sm_ecc` | 0.2191 | 0.219 | 0.05520 | 0.8571 | 0.0% |
| dense | weights_only @ 1e-02 | `tile_r2_log8_z127_noecc` | 0.2629 | 0.263 | 0.08229 | 0.9717 | 0.0% |
| dense | weights_only @ 1e-02 | `tile_r2_log8_z0_ecc` | 0.2682 | 0.268 | 0.08118 | 0.9801 | 0.0% |

The full-state medians favour R2 over INT8 by about 70x only because most sparse trials never touch a nonzero weight. FP8's median is lower still.

**Accumulator ECC is needed and is not free.** It costs +7 FFs but **+3.9% area and +2.1% power** (measured), because the code must be decoded and re-encoded every cycle. The earlier "<1%" was an estimate.

## Part B: Tiny Tapeout IHP 27a PIO+DMA bring-up kit

The kit has **not run on a physical board**. As first written it could not have worked. These defects are fixed:

1. It failed to import on MicroPython (`from __future__`, then `int.bit_length`).
2. `selftest_pio` fed the clock state machine first, so the ASIC sampled stale opcodes. The real RTL returns `(0, 0)` for that waveform.
3. It targeted the RP2040 board used for TT04 to TT08. TT09+ shuttles use the ETR board with an **RP2350B**, whose pins and DMA registers differ. The old preset would have driven the project-mux enable line.

| Item | Value |
|---|---|
| Clock | `sys_clk` 100 MHz, divider 1, 2 PIO instructions per ASIC cycle = 50 MHz. 125 or 150 MHz would need a fractional divider (jitter) |
| Program size | 4 of 32 instructions resident in each mode (two 2-instruction programs) |
| Pins (`tt_dbv3_rp2350`) | clk 16, rst_n 14, ui_in 17-24, uio_in 25-32 (PIO GPIO base 16) |
| Pins (`tt_dbv2_rp2040`) | clk 0, rst_n 1, ui_in 9-12 and 17-20, uio_in 21-28 |
| DMA | 4 chained pairs through `rp2.DMA`, 40% of one bus transfer per clock |

Simulated against the submitted RTL in iverilog, with autopull and side-set modelled from the RP2040 datasheet:

| Mode | Result |
|---|---|
| Selftest, actual driver code on both board maps | `(38001, 38976)`, bit-exact |
| Active loop, 200 windows | 50 MHz, 800/1,000 MAC cycles (80%), 0 window mismatches, 0 underruns |
| Idle baseline | 0 MAC cycles |

Setup and hold are nominal 10 ns at the chip pins. Pad slew, board skew and the Tiny Tapeout mux delay are not modelled. Active minus idle power also includes input toggling and control logic, so it is an upper bound on MAC power.
